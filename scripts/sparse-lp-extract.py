#!/usr/bin/env python3
"""Selective logical-partition extraction directly from a sparse super.img.

Host-side read-only on input; writes only the requested partition images.
Avoids materialising the full raw super (11.8 GB for onyx). Parses the
Android sparse chunk map, then liblp geometry/header/tables through a
sparse-aware random-access reader, then streams each requested extent.

Usage: sparse-lp-extract.py <super_sparse.img> <out_dir> <part> [part...]
Prints: name size sha256 out_path   (one line per partition)
"""
import hashlib
import os
import struct
import sys

SPARSE_MAGIC = 0xED26FF3A
CHUNK_RAW, CHUNK_FILL, CHUNK_DONT_CARE, CHUNK_CRC = 0xCAC1, 0xCAC2, 0xCAC3, 0xCAC4


class SparseReader:
    def __init__(self, path):
        self.f = open(path, "rb")
        hdr = self.f.read(28)
        (magic, _maj, _min, file_hdr, chunk_hdr, self.blk,
         self.total_blks, total_chunks, _ck) = struct.unpack("<IHHHHIIII", hdr)
        assert magic == SPARSE_MAGIC, hex(magic)
        assert file_hdr == 28 and chunk_hdr == 12
        self.chunks = []  # (raw_block_start, num_blocks, type, file_off, fill_bytes)
        self.f.seek(file_hdr)
        raw_blk = 0
        for _ in range(total_chunks):
            ctype, _res, chunk_blks, total_sz = struct.unpack("<HHII", self.f.read(12))
            data_off = self.f.tell()
            data_sz = total_sz - 12
            fill = None
            if ctype == CHUNK_FILL:
                fill = self.f.read(4)
            if ctype != CHUNK_CRC:
                self.chunks.append((raw_blk, chunk_blks, ctype, data_off, fill))
                raw_blk += chunk_blks
            self.f.seek(data_off + data_sz)
        assert raw_blk == self.total_blks, (raw_blk, self.total_blks)
        self.size = self.total_blks * self.blk

    def read_at(self, off, length):
        out = bytearray()
        while length > 0:
            blk = off // self.blk
            within = off % self.blk
            # linear scan is fine: chunk count is small; cache last index
            chunk = None
            for c in self.chunks:
                if c[0] <= blk < c[0] + c[1]:
                    chunk = c
                    break
            assert chunk is not None, f"raw block {blk} not mapped"
            start, num, ctype, data_off, fill = chunk
            avail = (start + num) * self.blk - off
            take = min(length, avail)
            if ctype == CHUNK_RAW:
                self.f.seek(data_off + (blk - start) * self.blk + within)
                data = self.f.read(take)
                assert len(data) == take
                out += data
            elif ctype == CHUNK_FILL:
                pat = fill * (self.blk // 4)
                pos = within
                while take > 0:
                    piece = pat[pos:pos + take]
                    out += piece
                    take -= len(piece)
                    pos = 0
                take = 0
            elif ctype == CHUNK_DONT_CARE:
                out += b"\0" * take
            else:
                raise ValueError(hex(ctype))
            off += len(out) - (len(out) - take) if False else 0
            # advance by amount appended this iteration
            appended = take if ctype != CHUNK_FILL else None
            if ctype == CHUNK_FILL:
                # recompute: we consumed min(original length, avail)
                consumed = min(length, avail)
            else:
                consumed = take
            off += consumed
            length -= consumed
        return bytes(out)


def parse_lp(reader):
    geo = reader.read_at(4096, 4096)
    magic, _ss, _ck, meta_max, meta_slots, logical = struct.unpack_from("<II32sIII", geo, 0)
    assert magic == 0x616C4467, hex(magic)
    hdr_off = 4096 + 4096 + 4096
    hdr = reader.read_at(hdr_off, 4096)
    magic, major, minor, header_size, _hc, _ts, _tc = struct.unpack_from("<IHHI32sI32s", hdr, 0)
    assert magic == 0x414C5030, hex(magic)
    desc_off = struct.calcsize("<IHHI32sI32s")
    descs = [struct.unpack_from("<III", hdr, desc_off + i * 12) for i in range(4)]
    tables_base = hdr_off + header_size

    def table(idx):
        off, num, esz = descs[idx]
        data = reader.read_at(tables_base + off, num * esz)
        return [data[i * esz:(i + 1) * esz] for i in range(num)]

    parts = []
    for e in table(0):
        name = e[:36].split(b"\0")[0].decode()
        attrs, first, num_ext, group = struct.unpack_from("<IIII", e, 36)
        parts.append(dict(name=name, attributes=attrs, first_extent=first,
                          num_extents=num_ext, group=group))
    extents = []
    for e in table(1):
        ns, tt, td, ts = struct.unpack_from("<QIQI", e, 0)
        extents.append(dict(num_sectors=ns, target_type=tt, target_data=td,
                            target_source=ts))
    for p in parts:
        p["size"] = sum(extents[p["first_extent"] + i]["num_sectors"]
                        for i in range(p["num_extents"])) * 512
    return dict(metadata_max_size=meta_max, metadata_slots=meta_slots,
                logical_block_size=logical, major=major, minor=minor,
                partitions=parts, extents=extents)


def extract(reader, meta, name, out_path):
    p = next(x for x in meta["partitions"] if x["name"] == name)
    h = hashlib.sha256()
    with open(out_path, "wb") as o:
        for i in range(p["num_extents"]):
            e = meta["extents"][p["first_extent"] + i]
            assert e["target_type"] == 0, f"non-linear extent {e}"
            off, left = e["target_data"] * 512, e["num_sectors"] * 512
            while left:
                chunk = reader.read_at(off, min(left, 1 << 20))
                o.write(chunk)
                h.update(chunk)
                off += len(chunk)
                left -= len(chunk)
    return p["size"], h.hexdigest()


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    super_img, out_dir, names = sys.argv[1], sys.argv[2], sys.argv[3:]
    os.makedirs(out_dir, exist_ok=True)
    reader = SparseReader(super_img)
    meta = parse_lp(reader)
    print(f"# sparse raw_size={reader.size} lp={meta['major']}.{meta['minor']} "
          f"partitions={len(meta['partitions'])}", file=sys.stderr)
    for name in names:
        out = os.path.join(out_dir, name + ".img")
        size, sha = extract(reader, meta, name, out)
        print(f"{name} {size} {sha} {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
