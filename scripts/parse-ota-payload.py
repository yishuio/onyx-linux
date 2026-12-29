#!/usr/bin/env python3
# ONYX-LINUX OTA payload write-set parser (UNVERIFIED, host-side only).
#
# Implements sec.7 of docs/recovery/OTA_PAYLOAD_2026-12-24.md
# (parallel DC), the L-006 closing-path design from
# docs/recovery/OTA_RISK_2026-12-24.md sec.5.
#
# What this script does:
#   * Reads ONLY the payload header (24 B, CrAU v2) and the
#     DeltaArchiveManifest protobuf that follows it, from either
#     a local OTA zip (--zip, tier B_FULL_PACKAGE), a local
#     payload.bin (--payload, tier B_PAYLOAD_FILE), or a head
#     segment file (--payload-head, tier A_RANGE_ONLY).
#   * Decodes protobuf wire format by hand (pure stdlib, no
#     protoc / payload-extractor). Field numbers follow AOSP
#     update_engine update_metadata.proto (android-12.1 baseline
#     checked 2026-12-24); newer/unknown fields are counted and
#     preserved in the report, never silently dropped.
#   * Classifies partitions W1 (non-dynamic, whole-partition) /
#     W2 (dynamic-group snapshot) with W3 postinstall flagged,
#     reports the seven-name negative control (W4), lists the
#     off-manifest mechanisms (W5, theory only), sums
#     estimate_cow_size, and optionally diffs the write set
#     against caller-supplied reference partition lists.
#
# What it never does: read/decompress data blobs, rebuild images,
# execute postinstall or any package script, verify signatures
# (signature_verified is always false), contact a device, or
# close L-006 / satisfy PL-04. A parsed manifest proves only
# "this sample payload lists these partitions"; absence of a
# name does NOT prove OTA never touches it at runtime (DC sec.0.3).
#
# Fail-closed: bad magic, major != 2, oversize/truncated
# manifest, malformed wire format, duplicate partition names,
# minor_version > 0 (delta sample), payload_properties mismatch,
# or incremental-type operations in a full payload all stop the
# run with a reason code and no write-set conclusion.
#
# Exit codes: 0 = parsed full-sample candidate,
#             1 = parsed but STOP_REVIEW / INCOMPLETE anomaly,
#             2 = input/sample rejected or usage error.
#
# Self-test:  parse-ota-payload.py --self-test

import argparse
import hashlib
import io
import json
import struct
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

SCHEMA = "onyx-ota-write-set/1"
MAGIC = b"CrAU"
HEADER_SIZE = 24

# Fail-closed limits (DC sec.7 placeholders; revise per sample).
MAX_MANIFEST_SIZE = 16 * 1024 * 1024
MAX_PARTITIONS = 256
MAX_OPS_PER_PARTITION = 65536
MAX_TOTAL_OPS = 262144
MAX_GROUPS = 64
MAX_GROUP_MEMBERS = 256
MAX_APEX = 4096
MAX_FIELDS_PER_MESSAGE = 300000
MAX_SMALL_MEMBER = 1024 * 1024        # properties/metadata/care_map.txt
MAX_COMPAT_MEMBER = 16 * 1024 * 1024  # compatibility.zip listing only

NEGATIVE_CONTROL = ["linux", "linux-boot", "esp", "userdata",
                    "persist", "metadata", "misc"]

# InstallOperation.Type (update_metadata.proto). Types past the
# android-12.1 baseline are named only where widely documented;
# anything else stays UNKNOWN_<n> and triggers STOP_REVIEW.
OP_TYPES = {
    0: "REPLACE", 1: "REPLACE_BZ", 2: "MOVE", 3: "BSDIFF",
    4: "SOURCE_COPY", 5: "SOURCE_BSDIFF", 6: "ZERO",
    7: "DISCARD", 8: "REPLACE_XZ", 9: "PUFFDIFF",
    10: "BROTLI_BSDIFF", 11: "ZUCCHINI", 12: "LZ4DIFF",
    13: "REPLACE_ZSTD",
}
# Operations that read from the source partition: their presence
# means the payload is not a plain full payload.
INCREMENTAL_OPS = {"MOVE", "BSDIFF", "SOURCE_COPY", "SOURCE_BSDIFF",
                   "PUFFDIFF", "BROTLI_BSDIFF", "ZUCCHINI", "LZ4DIFF"}

W5_OFF_MANIFEST = [
    "slot switch marker (misc/boot control)",
    "snapshot state written to metadata partition",
    "COW device created inside userdata free space",
    "snapshot merge writing back into super",
    "bootloader-side firmware update outside payload (unknown)",
]


class Reject(Exception):
    """Input/sample rejected; no write-set conclusion may be drawn."""
    def __init__(self, code, detail=""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code
        self.detail = detail


# ------------------------------------------------------------------
# Protobuf wire decoding (hand-written, fail-closed)
# ------------------------------------------------------------------

def _read_varint(data, pos):
    result = 0
    shift = 0
    for _ in range(10):
        if pos >= len(data):
            raise Reject("WIRE_TRUNCATED_VARINT")
        b = data[pos]
        pos += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result, pos
        shift += 7
    raise Reject("WIRE_VARINT_TOO_LONG")


def iter_fields(data):
    """Yield (field_no, wire_type, value). value: int for wire 0,
    bytes for wire 1/2/5. Groups (3/4) and reserved types reject."""
    pos = 0
    count = 0
    while pos < len(data):
        count += 1
        if count > MAX_FIELDS_PER_MESSAGE:
            raise Reject("WIRE_TOO_MANY_FIELDS", str(count))
        tag, pos = _read_varint(data, pos)
        field_no, wire = tag >> 3, tag & 7
        if field_no == 0:
            raise Reject("WIRE_FIELD_ZERO")
        if wire == 0:
            value, pos = _read_varint(data, pos)
        elif wire == 1:
            if pos + 8 > len(data):
                raise Reject("WIRE_TRUNCATED_FIXED64")
            value, pos = data[pos:pos + 8], pos + 8
        elif wire == 5:
            if pos + 4 > len(data):
                raise Reject("WIRE_TRUNCATED_FIXED32")
            value, pos = data[pos:pos + 4], pos + 4
        elif wire == 2:
            length, pos = _read_varint(data, pos)
            if length > len(data) - pos:
                raise Reject("WIRE_LENGTH_OVERRUN",
                             f"field {field_no} len {length}")
            value, pos = data[pos:pos + length], pos + length
        else:
            raise Reject("WIRE_TYPE_UNSUPPORTED", str(wire))
        yield field_no, wire, value


def _expect(field_no, wire, want, ctx):
    if wire != want:
        raise Reject("WIRE_TYPE_MISMATCH",
                     f"{ctx} field {field_no} wire {wire} != {want}")


def _as_str(raw, ctx):
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise Reject("STRING_NOT_UTF8", ctx)


def _signed64(v):
    return v - (1 << 64) if v >= (1 << 63) else v


class UnknownCounter:
    def __init__(self):
        self.counts = Counter()

    def hit(self, ctx, field_no):
        self.counts[f"{ctx}.{field_no}"] += 1

    def as_dict(self):
        return dict(sorted(self.counts.items()))

    @property
    def total(self):
        return sum(self.counts.values())


# ------------------------------------------------------------------
# Manifest sub-messages
# ------------------------------------------------------------------

def parse_partition_info(data, unknown, ctx):
    info = {"size": None, "hash_hex": None}
    for num, wire, val in iter_fields(data):
        if num == 1:
            _expect(num, wire, 0, ctx); info["size"] = val
        elif num == 2:
            _expect(num, wire, 2, ctx); info["hash_hex"] = val.hex()
        else:
            unknown.hit(ctx, num)
    return info


def parse_operation(data, unknown):
    op = {"type": None, "data_length": None}
    for num, wire, val in iter_fields(data):
        if num == 1:
            _expect(num, wire, 0, "operation"); op["type"] = val
        elif num == 3:
            _expect(num, wire, 0, "operation"); op["data_length"] = val
        elif num in (2, 5, 7):        # data_offset/src_length/dst_length
            _expect(num, wire, 0, "operation")
        elif num in (4, 6, 8, 9):     # extents/hashes: counted, not read
            _expect(num, wire, 2, "operation")
        else:
            unknown.hit("operation", num)
    if op["type"] is None:
        raise Reject("OPERATION_MISSING_TYPE")
    return op


def parse_partition_update(data, unknown):
    p = {"partition_name": None, "run_postinstall": False,
         "postinstall_path": None, "filesystem_type": None,
         "postinstall_optional": None, "old_partition_info": None,
         "new_partition_info": None, "operations": [],
         "version": None, "merge_operations_count": 0,
         "estimate_cow_size": None}
    for num, wire, val in iter_fields(data):
        if num == 1:
            _expect(num, wire, 2, "partition")
            p["partition_name"] = _as_str(val, "partition_name")
        elif num == 2:
            _expect(num, wire, 0, "partition")
            p["run_postinstall"] = bool(val)
        elif num == 3:
            _expect(num, wire, 2, "partition")
            p["postinstall_path"] = _as_str(val, "postinstall_path")
        elif num == 4:
            _expect(num, wire, 2, "partition")
            p["filesystem_type"] = _as_str(val, "filesystem_type")
        elif num == 5:                # new_partition_signature: count only
            _expect(num, wire, 2, "partition")
            unknown.hit("partition.signature_blob", num)
        elif num == 6:
            _expect(num, wire, 2, "partition")
            p["old_partition_info"] = parse_partition_info(
                val, unknown, "old_partition_info")
        elif num == 7:
            _expect(num, wire, 2, "partition")
            p["new_partition_info"] = parse_partition_info(
                val, unknown, "new_partition_info")
        elif num == 8:
            _expect(num, wire, 2, "partition")
            if len(p["operations"]) >= MAX_OPS_PER_PARTITION:
                raise Reject("TOO_MANY_OPS_PER_PARTITION",
                             p["partition_name"] or "?")
            p["operations"].append(parse_operation(val, unknown))
        elif num == 9:
            _expect(num, wire, 0, "partition")
            p["postinstall_optional"] = bool(val)
        elif num in (10, 11, 14, 15):  # verity/FEC extents
            _expect(num, wire, 2, "partition")
        elif num in (12,):             # hash_tree_algorithm
            _expect(num, wire, 2, "partition")
        elif num in (13,):             # hash_tree_salt
            _expect(num, wire, 2, "partition")
        elif num == 16:                # fec_roots
            _expect(num, wire, 0, "partition")
        elif num == 17:
            _expect(num, wire, 2, "partition")
            p["version"] = _as_str(val, "partition.version")
        elif num == 18:
            _expect(num, wire, 2, "partition")
            p["merge_operations_count"] += 1
            # validate inner wire shape without interpreting extents
            for n2, w2, _v2 in iter_fields(val):
                if n2 not in (1, 2, 3, 4, 5):
                    unknown.hit("merge_operation", n2)
        elif num == 19:
            _expect(num, wire, 0, "partition")
            p["estimate_cow_size"] = val
        else:
            unknown.hit("partition", num)
    if not p["partition_name"]:
        raise Reject("PARTITION_MISSING_NAME")
    return p


def parse_dynamic_metadata(data, unknown):
    dyn = {"groups": [], "snapshot_enabled": None, "vabc_enabled": None,
           "vabc_compression_param": None, "cow_version": None}
    for num, wire, val in iter_fields(data):
        if num == 1:
            _expect(num, wire, 2, "dynamic")
            if len(dyn["groups"]) >= MAX_GROUPS:
                raise Reject("TOO_MANY_GROUPS")
            group = {"name": None, "size": None, "partition_names": []}
            for n2, w2, v2 in iter_fields(val):
                if n2 == 1:
                    _expect(n2, w2, 2, "group")
                    group["name"] = _as_str(v2, "group.name")
                elif n2 == 2:
                    _expect(n2, w2, 0, "group"); group["size"] = v2
                elif n2 == 3:
                    _expect(n2, w2, 2, "group")
                    if len(group["partition_names"]) >= MAX_GROUP_MEMBERS:
                        raise Reject("TOO_MANY_GROUP_MEMBERS")
                    group["partition_names"].append(
                        _as_str(v2, "group.partition_names"))
                else:
                    unknown.hit("group", n2)
            if not group["name"]:
                raise Reject("GROUP_MISSING_NAME")
            dyn["groups"].append(group)
        elif num == 2:
            _expect(num, wire, 0, "dynamic")
            dyn["snapshot_enabled"] = bool(val)
        elif num == 3:
            _expect(num, wire, 0, "dynamic")
            dyn["vabc_enabled"] = bool(val)
        elif num == 4:
            _expect(num, wire, 2, "dynamic")
            dyn["vabc_compression_param"] = _as_str(
                val, "vabc_compression_param")
        elif num == 5:
            _expect(num, wire, 0, "dynamic"); dyn["cow_version"] = val
        else:
            # e.g. vabc_feature_set / compression_factor /
            # cow_compression_algorithm in newer protos: counted,
            # not interpreted against the 12.1 baseline.
            unknown.hit("dynamic", num)
    return dyn


def parse_apex_info(data, unknown, ctx="apex_info"):
    apex = {"package_name": None, "version": None,
            "is_compressed": None, "decompressed_size": None}
    for num, wire, val in iter_fields(data):
        if num == 1:
            _expect(num, wire, 2, ctx)
            apex["package_name"] = _as_str(val, "apex.package_name")
        elif num == 2:
            _expect(num, wire, 0, ctx); apex["version"] = _signed64(val)
        elif num == 3:
            _expect(num, wire, 0, ctx); apex["is_compressed"] = bool(val)
        elif num == 4:
            _expect(num, wire, 0, ctx)
            apex["decompressed_size"] = _signed64(val)
        else:
            unknown.hit(ctx, num)
    return apex


def parse_manifest(data):
    unknown = UnknownCounter()
    m = {"block_size": 4096, "signatures_offset": None,
         "signatures_size": None, "minor_version": 0,
         "partitions": [], "max_timestamp": None,
         "dynamic_partition_metadata": None, "partial_update": None,
         "apex_info": [], "security_patch_level": None}
    for num, wire, val in iter_fields(data):
        if num in (1, 2):             # deprecated v1 operation lists
            _expect(num, wire, 2, "manifest")
            unknown.hit("manifest.deprecated_v1_ops", num)
        elif num == 3:
            _expect(num, wire, 0, "manifest"); m["block_size"] = val
        elif num == 4:
            _expect(num, wire, 0, "manifest")
            m["signatures_offset"] = val
        elif num == 5:
            _expect(num, wire, 0, "manifest"); m["signatures_size"] = val
        elif num in (6, 7, 8, 9, 10, 11):  # deprecated v1 infos
            _expect(num, wire, 2, "manifest")
            unknown.hit("manifest.deprecated_v1_info", num)
        elif num == 12:
            _expect(num, wire, 0, "manifest"); m["minor_version"] = val
        elif num == 13:
            _expect(num, wire, 2, "manifest")
            if len(m["partitions"]) >= MAX_PARTITIONS:
                raise Reject("TOO_MANY_PARTITIONS")
            m["partitions"].append(parse_partition_update(val, unknown))
        elif num == 14:
            _expect(num, wire, 0, "manifest")
            m["max_timestamp"] = _signed64(val)
        elif num == 15:
            _expect(num, wire, 2, "manifest")
            m["dynamic_partition_metadata"] = parse_dynamic_metadata(
                val, unknown)
        elif num == 16:
            _expect(num, wire, 0, "manifest")
            m["partial_update"] = bool(val)
        elif num == 17:
            _expect(num, wire, 2, "manifest")
            if len(m["apex_info"]) >= MAX_APEX:
                raise Reject("TOO_MANY_APEX")
            m["apex_info"].append(parse_apex_info(val, unknown))
        elif num == 18:
            # security_patch_level in newer protos; only accept
            # the string wire shape, otherwise count as unknown.
            if wire == 2:
                m["security_patch_level"] = _as_str(
                    val, "security_patch_level")
            else:
                unknown.hit("manifest", num)
        else:
            unknown.hit("manifest", num)
    total_ops = sum(len(p["operations"]) for p in m["partitions"])
    if total_ops > MAX_TOTAL_OPS:
        raise Reject("TOO_MANY_TOTAL_OPS", str(total_ops))
    m["_unknown"] = unknown
    return m


# ------------------------------------------------------------------
# Payload header / input tiers
# ------------------------------------------------------------------

def parse_payload_head(head_bytes, available_total=None):
    """head_bytes must contain header+manifest. Returns
    (header_dict, manifest_bytes). Blob bytes are never required
    and never read beyond the manifest."""
    if len(head_bytes) < HEADER_SIZE:
        raise Reject("PAYLOAD_HEAD_TOO_SHORT", str(len(head_bytes)))
    if head_bytes[:4] != MAGIC:
        raise Reject("BAD_MAGIC", head_bytes[:4].hex())
    major, manifest_size = struct.unpack(">QQ", head_bytes[4:20])
    (metadata_sig_size,) = struct.unpack(">I", head_bytes[20:24])
    if major != 2:
        raise Reject("MAJOR_VERSION_NOT_2", str(major))
    if manifest_size == 0 or manifest_size > MAX_MANIFEST_SIZE:
        raise Reject("MANIFEST_SIZE_OUT_OF_RANGE", str(manifest_size))
    end = HEADER_SIZE + manifest_size
    if len(head_bytes) < end:
        raise Reject("MANIFEST_TRUNCATED",
                     f"declared {manifest_size} readable "
                     f"{len(head_bytes) - HEADER_SIZE}")
    header = {"major_version": major, "manifest_size": manifest_size,
              "metadata_signature_size": metadata_sig_size,
              "metadata_total_size": end + metadata_sig_size,
              "manifest_sha256": hashlib.sha256(
                  head_bytes[HEADER_SIZE:end]).hexdigest()}
    if available_total is not None:
        header["payload_total_size"] = available_total
        if available_total < end + metadata_sig_size:
            raise Reject("PAYLOAD_SHORTER_THAN_METADATA",
                         str(available_total))
    return header, head_bytes[HEADER_SIZE:end]


def _read_exact(stream, n, what):
    data = stream.read(n)
    if len(data) < n:
        raise Reject("TRUNCATED_READ", what)
    return data


def read_payload_stream(stream, total_size):
    """Read header, then exactly manifest_size bytes. The blob
    region is never touched."""
    head = _read_exact(stream, HEADER_SIZE, "header")
    if head[:4] != MAGIC:
        raise Reject("BAD_MAGIC", head[:4].hex())
    major, manifest_size = struct.unpack(">QQ", head[4:20])
    if major != 2:
        raise Reject("MAJOR_VERSION_NOT_2", str(major))
    if manifest_size == 0 or manifest_size > MAX_MANIFEST_SIZE:
        raise Reject("MANIFEST_SIZE_OUT_OF_RANGE", str(manifest_size))
    manifest = _read_exact(stream, manifest_size, "manifest")
    return parse_payload_head(head + manifest, available_total=total_size)


def load_payload_file(path):
    p = Path(path)
    total = p.stat().st_size
    with p.open("rb") as fh:
        return read_payload_stream(fh, total)


def load_payload_head_file(path):
    p = Path(path)
    # A-tier segment: cap the read; a head segment larger than
    # header+max manifest+signature slack is not a head segment.
    cap = HEADER_SIZE + MAX_MANIFEST_SIZE + 1024 * 1024
    with p.open("rb") as fh:
        data = fh.read(cap + 1)
    if len(data) > cap:
        raise Reject("HEAD_SEGMENT_TOO_LARGE", str(len(data)))
    header, manifest = parse_payload_head(data)
    header["head_segment_size"] = len(data)
    header["head_segment_sha256"] = hashlib.sha256(data).hexdigest()
    return header, manifest


# ------------------------------------------------------------------
# Zip layer (tier B): member registry + small-member cross-checks
# ------------------------------------------------------------------

EXPECTED_MEMBERS = ["payload.bin", "payload_properties.txt",
                    "care_map.pb", "care_map.txt", "compatibility.zip",
                    "META-INF/com/android/metadata",
                    "META-INF/com/android/metadata.pb", "apex_info.pb"]


def _parse_kv_text(raw, ctx):
    out = {}
    for line in raw.decode("utf-8", errors="strict").splitlines():
        line = line.strip()
        if not line or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def load_zip(path):
    p = Path(path)
    zip_info = {"zip_size": p.stat().st_size, "members": [],
                "expected_members_present": [],
                "expected_members_absent": [],
                "payload_properties": None, "metadata": None,
                "care_map_txt_partitions": None,
                "compatibility_members": None,
                "apex_info_pb_count": None}
    try:
        zf = zipfile.ZipFile(p)
    except zipfile.BadZipFile as exc:
        raise Reject("BAD_ZIP", str(exc))
    with zf:
        infos = zf.infolist()
        names = [i.filename for i in infos]
        if len(names) != len(set(names)):
            raise Reject("ZIP_DUPLICATE_MEMBER")
        for i in infos:
            zip_info["members"].append({
                "name": i.filename, "size": i.file_size,
                "compressed_size": i.compress_size,
                "compress_type": i.compress_type})
        for name in EXPECTED_MEMBERS:
            key = ("expected_members_present" if name in names
                   else "expected_members_absent")
            zip_info[key].append(name)
        if "payload.bin" not in names:
            raise Reject("ZIP_MISSING_PAYLOAD_BIN")
        payload_info = zf.getinfo("payload.bin")
        zip_info["payload_compress_type"] = payload_info.compress_type
        zip_info["payload_stored"] = (
            payload_info.compress_type == zipfile.ZIP_STORED)

        def read_small(name, cap=MAX_SMALL_MEMBER):
            info = zf.getinfo(name)
            if info.file_size > cap:
                raise Reject("SMALL_MEMBER_TOO_LARGE", name)
            return zf.read(name)

        if "payload_properties.txt" in names:
            zip_info["payload_properties"] = _parse_kv_text(
                read_small("payload_properties.txt"),
                "payload_properties")
        if "META-INF/com/android/metadata" in names:
            meta = _parse_kv_text(
                read_small("META-INF/com/android/metadata"), "metadata")
            # Whitelist binding fields; never echo arbitrary content.
            keep = ("ota-type", "post-build", "post-build-incremental",
                    "post-sdk-level", "post-security-patch-level",
                    "post-timestamp", "pre-build", "pre-device",
                    "ota-required-cache", "ota-streaming-property-files")
            zip_info["metadata"] = {k: meta[k] for k in keep if k in meta}
            if "pre-build" in meta:
                raise Reject("METADATA_INCREMENTAL_SAMPLE",
                             "pre-build present")
        if "care_map.txt" in names:
            raw = read_small("care_map.txt").decode(
                "utf-8", errors="strict")
            parts = []
            for line in raw.splitlines():
                tok = line.strip().split()
                if tok:
                    parts.append(tok[0])
            zip_info["care_map_txt_partitions"] = parts
        if "compatibility.zip" in names:
            raw = read_small("compatibility.zip", MAX_COMPAT_MEMBER)
            try:
                with zipfile.ZipFile(io.BytesIO(raw)) as cz:
                    zip_info["compatibility_members"] = cz.namelist()
            except zipfile.BadZipFile:
                zip_info["compatibility_members"] = "UNPARSEABLE"
        if "apex_info.pb" in names:
            raw = read_small("apex_info.pb", MAX_COMPAT_MEMBER)
            unknown = UnknownCounter()
            count = 0
            for num, wire, val in iter_fields(raw):
                if num == 1:
                    _expect(num, wire, 2, "apex_metadata")
                    parse_apex_info(val, unknown, "apex_info_pb")
                    count += 1
                else:
                    unknown.hit("apex_metadata", num)
            zip_info["apex_info_pb_count"] = count

        with zf.open("payload.bin") as stream:
            header, manifest = read_payload_stream(
                stream, payload_info.file_size)

    # payload_properties cross-check (DC sec.2.1): mismatch stops.
    props = zip_info["payload_properties"] or {}
    if "FILE_SIZE" in props:
        try:
            declared = int(props["FILE_SIZE"])
        except ValueError:
            raise Reject("PROPERTIES_FILE_SIZE_NOT_INT")
        if declared != header["payload_total_size"]:
            raise Reject("PROPERTIES_FILE_SIZE_MISMATCH",
                         f"{declared} != {header['payload_total_size']}")
    if "METADATA_SIZE" in props:
        try:
            declared = int(props["METADATA_SIZE"])
        except ValueError:
            raise Reject("PROPERTIES_METADATA_SIZE_NOT_INT")
        if declared != header["metadata_total_size"]:
            raise Reject("PROPERTIES_METADATA_SIZE_MISMATCH",
                         f"{declared} != {header['metadata_total_size']}")
    return header, manifest, zip_info


# ------------------------------------------------------------------
# Write-set analysis
# ------------------------------------------------------------------

def analyze(header, manifest_bytes, tier, zip_info=None,
            references=None):
    m = parse_manifest(manifest_bytes)
    unknown = m.pop("_unknown")
    warnings, anomalies = [], []

    if m["minor_version"] != 0:
        raise Reject("DELTA_SAMPLE_MINOR_VERSION",
                     str(m["minor_version"]))
    if not m["partitions"]:
        raise Reject("NO_PARTITIONS")

    names = [p["partition_name"] for p in m["partitions"]]
    dupes = [n for n, c in Counter(names).items() if c > 1]
    if dupes:
        raise Reject("DUPLICATE_PARTITION", ",".join(sorted(dupes)))
    name_set = set(names)

    dyn = m["dynamic_partition_metadata"] or {
        "groups": [], "snapshot_enabled": None, "vabc_enabled": None,
        "vabc_compression_param": None, "cow_version": None}
    group_of = {}
    for group in dyn["groups"]:
        for member in group["partition_names"]:
            if member not in name_set:
                anomalies.append(
                    f"dynamic group {group['name']} member {member} "
                    "not in partitions[]")
            if member in group_of:
                anomalies.append(
                    f"partition {member} in multiple dynamic groups")
            group_of[member] = group["name"]

    rows = []
    cow_total = 0
    cow_missing = []
    for p in m["partitions"]:
        op_counts = Counter()
        blob_total = 0
        for op in p["operations"]:
            label = OP_TYPES.get(op["type"], f"UNKNOWN_{op['type']}")
            op_counts[label] += 1
            if label.startswith("UNKNOWN_"):
                anomalies.append(
                    f"{p['partition_name']}: unknown op type "
                    f"{op['type']}")
            if label in INCREMENTAL_OPS:
                anomalies.append(
                    f"{p['partition_name']}: incremental op {label} "
                    "in minor_version=0 payload")
            if op["data_length"]:
                blob_total += op["data_length"]
        new = p["new_partition_info"] or {}
        if new.get("size") is None or not new.get("hash_hex"):
            warnings.append(
                f"{p['partition_name']}: new_partition_info "
                "missing size/hash")
        if p["old_partition_info"] is not None:
            warnings.append(
                f"{p['partition_name']}: old_partition_info present "
                "in full payload")
        if p["estimate_cow_size"] is None:
            cow_missing.append(p["partition_name"])
        else:
            cow_total += p["estimate_cow_size"]
        rows.append({
            "partition": p["partition_name"],
            "class": "W2" if p["partition_name"] in group_of else "W1",
            "dynamic_group": group_of.get(p["partition_name"]),
            "new_size": new.get("size"),
            "new_sha256": new.get("hash_hex"),
            "version": p["version"],
            "ops_total": len(p["operations"]),
            "ops_by_type": dict(sorted(op_counts.items())),
            "blob_bytes_declared": blob_total,
            "merge_operations_count": p["merge_operations_count"],
            "estimate_cow_size": p["estimate_cow_size"],
            "postinstall": {
                "run": p["run_postinstall"],
                "path": p["postinstall_path"],
                "filesystem_type": p["filesystem_type"],
                "optional": p["postinstall_optional"]},
        })

    # Seven-name negative control (DC sec.4): partition names,
    # group names/members, postinstall path components.
    neg_hits = {}
    haystack_names = set(names) | set(group_of) | {
        g["name"] for g in dyn["groups"]}
    path_tokens = set()
    for p in m["partitions"]:
        if p["postinstall_path"]:
            path_tokens.update(
                t for t in p["postinstall_path"].split("/") if t)
    for target in NEGATIVE_CONTROL:
        hits = int(target in haystack_names) + int(target in path_tokens)
        neg_hits[target] = hits
        if hits:
            anomalies.append(
                f"negative control hit: {target} x{hits} (stop-review)")

    care = (zip_info or {}).get("care_map_txt_partitions")
    care_diff = None
    if care is not None:
        care_diff = {"care_only": sorted(set(care) - name_set),
                     "manifest_only": sorted(name_set - set(care))}

    ref_diffs = {}
    for label, ref_names in (references or {}).items():
        ref_set = set(ref_names)
        ref_diffs[label] = {
            "reference_count": len(ref_set),
            "in_both": sorted(name_set & ref_set),
            "payload_only": sorted(name_set - ref_set),
            "reference_only": sorted(ref_set - name_set)}

    if anomalies:
        verdict = "STOP_REVIEW"
    elif warnings:
        verdict = "INCOMPLETE_WARNINGS"
    else:
        verdict = "PARSED_FULL_SAMPLE_CANDIDATE"

    return {
        "schema": SCHEMA,
        "tier": tier,
        "verdict": verdict,
        "l006_closed": False,
        "pl04_satisfied": False,
        "signature_verified": False,
        "blob_bytes_read": 0,
        "note": ("Manifest-declared write set for this sample only. "
                 "Absence of a name does not prove runtime OTA "
                 "never touches it; see w5_off_manifest."),
        "header": header,
        "global": {
            "block_size": m["block_size"],
            "minor_version": m["minor_version"],
            "max_timestamp": m["max_timestamp"],
            "partial_update": m["partial_update"],
            "security_patch_level": m["security_patch_level"],
            "signatures_offset": m["signatures_offset"],
            "signatures_size": m["signatures_size"],
            "apex_info_count": len(m["apex_info"]),
            "apex_packages": [a["package_name"]
                              for a in m["apex_info"]],
        },
        "dynamic_partition_metadata": dyn,
        "partitions": rows,
        "w1_partitions": [r["partition"] for r in rows
                          if r["class"] == "W1"],
        "w2_partitions": [r["partition"] for r in rows
                          if r["class"] == "W2"],
        "w3_postinstall": [r["partition"] for r in rows
                           if r["postinstall"]["run"]],
        "w4_negative_control_hits": neg_hits,
        "w5_off_manifest": W5_OFF_MANIFEST,
        "estimate_cow_size_total": cow_total,
        "estimate_cow_size_missing": cow_missing,
        "care_map_diff": care_diff,
        "reference_diffs": ref_diffs,
        "unknown_fields": unknown.as_dict(),
        "unknown_fields_total": unknown.total,
        "warnings": warnings,
        "anomalies": anomalies,
        "zip": zip_info,
    }


# ------------------------------------------------------------------
# Outputs
# ------------------------------------------------------------------

def render_tsv(report):
    lines = ["partition\tclass\tnew_size\tnew_sha256\tops\t"
             "postinstall\testimate_cow_size\tdynamic_group"]
    for r in report["partitions"]:
        ops = ",".join(f"{k}:{v}" for k, v in r["ops_by_type"].items())
        post = ""
        if r["postinstall"]["run"]:
            post = r["postinstall"]["path"] or "postinst(default)"
            if r["postinstall"]["optional"]:
                post += " (optional)"
        lines.append("\t".join([
            r["partition"], r["class"],
            "" if r["new_size"] is None else str(r["new_size"]),
            r["new_sha256"] or "", ops, post,
            "" if r["estimate_cow_size"] is None
            else str(r["estimate_cow_size"]),
            r["dynamic_group"] or ""]))
    return "\n".join(lines) + "\n"


def render_md(report):
    g = report["global"]
    out = [
        "# OTA payload write set (manifest-declared, sample-bound)",
        "",
        f"- tier: `{report['tier']}`  verdict: `{report['verdict']}`",
        f"- minor_version: {g['minor_version']}  block_size: "
        f"{g['block_size']}  max_timestamp: {g['max_timestamp']}  "
        f"security_patch_level: {g['security_patch_level']}",
        f"- estimate_cow_size total (offline input only, not a "
        f"peak measurement): {report['estimate_cow_size_total']}",
        "- signature_verified: false; blob bytes read: 0; "
        "L-006 closed: false; PL-04 satisfied: false.",
        "",
        "## W1 non-dynamic / W2 dynamic-snapshot / W3 postinstall",
        "",
        "| partition | class | new_size | ops | postinstall | cow |",
        "|---|---|---|---|---|---|",
    ]
    for r in report["partitions"]:
        ops = ",".join(f"{k}:{v}" for k, v in r["ops_by_type"].items())
        out.append(
            f"| {r['partition']} | {r['class']} | {r['new_size']} "
            f"| {ops} | {r['postinstall']['run']} "
            f"| {r['estimate_cow_size']} |")
    out += ["", "## W4 negative control (must be 0)", ""]
    for name, hits in report["w4_negative_control_hits"].items():
        out.append(f"- {name}: {hits}")
    out += ["", "## W5 off-manifest mechanisms (theory only)", ""]
    out += [f"- {item}" for item in report["w5_off_manifest"]]
    if report["reference_diffs"]:
        out += ["", "## Reference diffs", ""]
        for label, d in report["reference_diffs"].items():
            out.append(f"### {label}")
            out.append(f"- payload_only: {d['payload_only']}")
            out.append(f"- reference_only: {d['reference_only']}")
    if report["warnings"]:
        out += ["", "## Warnings", ""]
        out += [f"- {w}" for w in report["warnings"]]
    if report["anomalies"]:
        out += ["", "## Anomalies (stop-review)", ""]
        out += [f"- {a}" for a in report["anomalies"]]
    out += ["",
            "Absence from this manifest does not prove runtime OTA "
            "never touches a partition (DC sec.0.3).", ""]
    return "\n".join(out)


# ------------------------------------------------------------------
# Synthetic encoder + self-test (DC sec.7)
# ------------------------------------------------------------------

def _enc_varint(v):
    out = bytearray()
    while True:
        b = v & 0x7F
        v >>= 7
        if v:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def _enc_field(num, wire, payload):
    return _enc_varint((num << 3) | wire) + payload


def _f_varint(num, v):
    return _enc_field(num, 0, _enc_varint(v))


def _f_bytes(num, data):
    return _enc_field(num, 2, _enc_varint(len(data)) + data)


def _f_str(num, s):
    return _f_bytes(num, s.encode())


def _synth_partition(name, ops=(0,), cow=None, postinstall=False,
                     with_info=True, dynamic=False):
    body = _f_str(1, name)
    if postinstall:
        body += _f_varint(2, 1) + _f_str(3, "bin/postinst") \
            + _f_str(4, "ext4") + _f_varint(9, 1)
    if with_info:
        info = _f_varint(1, 4096 * 10) + _f_bytes(2, bytes(range(32)))
        body += _f_bytes(7, info)
    for op_type in ops:
        op = _f_varint(1, op_type) + _f_varint(3, 1234)
        body += _f_bytes(8, op)
    body += _f_str(17, "1700000000")
    if cow is not None:
        body += _f_varint(19, cow)
    return body


def _synth_manifest(partitions, minor=0, groups=None, extra=b""):
    body = _f_varint(3, 4096) + _f_varint(12, minor)
    for p in partitions:
        body += _f_bytes(13, p)
    body += _f_varint(14, 1700000000)
    if groups is not None:
        dyn = b""
        for gname, gsize, members in groups:
            grp = _f_str(1, gname) + _f_varint(2, gsize)
            for member in members:
                grp += _f_str(3, member)
            dyn += _f_bytes(1, grp)
        dyn += _f_varint(2, 1) + _f_varint(3, 1) \
            + _f_str(4, "brotli") + _f_varint(5, 2)
        body += _f_bytes(15, dyn)
    body += _f_varint(16, 0)
    body += extra
    return body


def _synth_payload(manifest, major=2, magic=MAGIC, sig_size=16,
                   declared_manifest_size=None):
    size = (len(manifest) if declared_manifest_size is None
            else declared_manifest_size)
    head = magic + struct.pack(">QQI", major, size, sig_size)
    return head + manifest + bytes(sig_size) + b"BLOB-BYTES-NOT-READ"


def _synth_full():
    parts = [
        _synth_partition("boot", ops=(0, 8)),
        _synth_partition("vbmeta", ops=(0,)),
        _synth_partition("system", ops=(0, 6), cow=1000,
                         postinstall=True),
        _synth_partition("vendor", ops=(0,), cow=2000),
    ]
    manifest = _synth_manifest(
        parts, groups=[("qti_dynamic_partitions", 1 << 33,
                        ["system", "vendor"])])
    return _synth_payload(manifest)


def self_test():
    results = []

    def check(name, fn):
        try:
            fn()
            results.append((name, True, ""))
        except Exception as exc:  # noqa: BLE001 - report, keep going
            results.append((name, False, f"{type(exc).__name__}: {exc}"))

    def expect_reject(code, fn):
        try:
            fn()
        except Reject as exc:
            assert exc.code == code, f"{exc.code} != {code}"
            return
        raise AssertionError(f"expected Reject {code}")

    def analyze_payload(payload, tier="B_PAYLOAD_FILE", **kw):
        header, manifest = parse_payload_head(payload,
                                             available_total=len(payload))
        return analyze(header, manifest, tier, **kw)

    def t_full():
        r = analyze_payload(_synth_full())
        assert r["verdict"] == "PARSED_FULL_SAMPLE_CANDIDATE", r
        assert r["w1_partitions"] == ["boot", "vbmeta"]
        assert r["w2_partitions"] == ["system", "vendor"]
        assert r["w3_postinstall"] == ["system"]
        assert r["estimate_cow_size_total"] == 3000
        assert all(v == 0 for v in r["w4_negative_control_hits"].values())
        assert r["l006_closed"] is False
        assert r["signature_verified"] is False
        assert r["blob_bytes_read"] == 0
    check("full-normal-w1w2w3-cow-negative", t_full)

    def t_minor():
        m = _synth_manifest([_synth_partition("boot")], minor=3)
        expect_reject("DELTA_SAMPLE_MINOR_VERSION",
                      lambda: analyze_payload(_synth_payload(m)))
    check("minor-positive-rejected", t_minor)

    check("bad-magic", lambda: expect_reject(
        "BAD_MAGIC",
        lambda: parse_payload_head(_synth_payload(b"x", magic=b"XXXX"))))
    check("major-not-2", lambda: expect_reject(
        "MAJOR_VERSION_NOT_2",
        lambda: parse_payload_head(_synth_payload(b"x", major=1))))

    def t_truncated():
        payload = _synth_full()
        expect_reject("MANIFEST_TRUNCATED",
                      lambda: parse_payload_head(payload[:40]))
    check("manifest-truncated", t_truncated)

    def t_oversize():
        payload = _synth_payload(b"x", declared_manifest_size=(
            MAX_MANIFEST_SIZE + 1))
        expect_reject("MANIFEST_SIZE_OUT_OF_RANGE",
                      lambda: parse_payload_head(payload))
    check("manifest-oversize-claim", t_oversize)

    def t_dupe():
        m = _synth_manifest([_synth_partition("boot"),
                             _synth_partition("boot")])
        expect_reject("DUPLICATE_PARTITION",
                      lambda: analyze_payload(_synth_payload(m)))
    check("duplicate-partition", t_dupe)

    def t_group_extra():
        m = _synth_manifest(
            [_synth_partition("system")],
            groups=[("g", 100, ["system", "odm"])])
        r = analyze_payload(_synth_payload(m))
        assert r["verdict"] == "STOP_REVIEW", r["anomalies"]
        assert any("odm" in a for a in r["anomalies"])
    check("dynamic-group-extra-member-stop", t_group_extra)

    def t_negative_hit():
        m = _synth_manifest([_synth_partition("boot"),
                             _synth_partition("linux")])
        r = analyze_payload(_synth_payload(m))
        assert r["verdict"] == "STOP_REVIEW"
        assert r["w4_negative_control_hits"]["linux"] == 1
    check("negative-control-hit-linux", t_negative_hit)

    def t_unknown_field():
        extra = _f_varint(99, 7) + _f_str(100, "future")
        m = _synth_manifest([_synth_partition("boot")], extra=extra)
        r = analyze_payload(_synth_payload(m))
        assert r["unknown_fields_total"] == 2, r["unknown_fields"]
        assert r["verdict"] == "PARSED_FULL_SAMPLE_CANDIDATE"
    check("unknown-fields-counted", t_unknown_field)

    def t_incremental_op():
        m = _synth_manifest([_synth_partition("boot", ops=(4,))])
        r = analyze_payload(_synth_payload(m))
        assert r["verdict"] == "STOP_REVIEW"
        assert any("SOURCE_COPY" in a for a in r["anomalies"])
    check("incremental-op-in-full-stop", t_incremental_op)

    def t_unknown_op():
        m = _synth_manifest([_synth_partition("boot", ops=(77,))])
        r = analyze_payload(_synth_payload(m))
        assert r["verdict"] == "STOP_REVIEW"
    check("unknown-op-type-stop", t_unknown_op)

    def t_missing_info():
        m = _synth_manifest([_synth_partition("boot", with_info=False)])
        r = analyze_payload(_synth_payload(m))
        assert r["verdict"] == "INCOMPLETE_WARNINGS"
        assert r["warnings"]
    check("missing-new-info-warning", t_missing_info)

    def t_wire_garbage():
        expect_reject("WIRE_TRUNCATED_VARINT",
                      lambda: list(iter_fields(b"\x80")))
        expect_reject("WIRE_TYPE_UNSUPPORTED",
                      lambda: list(iter_fields(b"\x0b\x00")))  # field1 grp
        expect_reject("WIRE_LENGTH_OVERRUN",
                      lambda: list(iter_fields(b"\x0a\x05ab")))
    check("wire-garbage-rejected", t_wire_garbage)

    def t_partition_limit():
        parts = [_synth_partition(f"p{i}")
                 for i in range(MAX_PARTITIONS + 1)]
        m = _synth_manifest(parts)
        expect_reject("TOO_MANY_PARTITIONS",
                      lambda: analyze_payload(_synth_payload(m)))
    check("partition-count-limit", t_partition_limit)

    def t_reference_diff():
        r = analyze_payload(
            _synth_full(),
            references={"fastboot": ["boot", "system", "super"]})
        d = r["reference_diffs"]["fastboot"]
        assert d["payload_only"] == ["vbmeta", "vendor"], d
        assert d["reference_only"] == ["super"], d
    check("reference-diff", t_reference_diff)

    def _make_zip(path, payload, props=None, metadata=None):
        with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as zf:
            zf.writestr("payload.bin", payload)
            if props is not None:
                zf.writestr("payload_properties.txt", props)
            if metadata is not None:
                zf.writestr("META-INF/com/android/metadata", metadata)
            zf.writestr("care_map.txt", "system 0,1\nvendor 0,1\n")

    def t_zip_ok():
        payload = _synth_full()
        # metadata_total = 24 + manifest + 16-byte sig; recover
        # manifest size from the header the same way a reader would.
        _major, msize = struct.unpack(">QQ", payload[4:20])
        props = (f"FILE_SIZE={len(payload)}\n"
                 f"METADATA_SIZE={24 + msize + 16}\n")
        with tempfile.TemporaryDirectory() as td:
            zp = Path(td) / "ota.zip"
            _make_zip(zp, payload, props=props,
                      metadata="ota-type=AB\npost-build=synthetic\n")
            header, manifest, zip_info = load_zip(zp)
            r = analyze(header, manifest, "B_FULL_PACKAGE",
                        zip_info=zip_info)
            assert r["verdict"] == "PARSED_FULL_SAMPLE_CANDIDATE", r
            assert zip_info["payload_stored"] is True
            assert r["care_map_diff"] == {
                "care_only": [], "manifest_only": ["boot", "vbmeta"]}
    check("zip-tier-b-ok-properties-caremap", t_zip_ok)

    def t_zip_props_mismatch():
        payload = _synth_full()
        with tempfile.TemporaryDirectory() as td:
            zp = Path(td) / "ota.zip"
            _make_zip(zp, payload, props="FILE_SIZE=1\n")
            expect_reject("PROPERTIES_FILE_SIZE_MISMATCH",
                          lambda: load_zip(zp))
    check("zip-properties-mismatch-stop", t_zip_props_mismatch)

    def t_zip_incremental_metadata():
        with tempfile.TemporaryDirectory() as td:
            zp = Path(td) / "ota.zip"
            _make_zip(zp, _synth_full(),
                      metadata="ota-type=AB\npre-build=old\n")
            expect_reject("METADATA_INCREMENTAL_SAMPLE",
                          lambda: load_zip(zp))
    check("zip-metadata-incremental-rejected",
          t_zip_incremental_metadata)

    def t_zip_missing_payload():
        with tempfile.TemporaryDirectory() as td:
            zp = Path(td) / "ota.zip"
            with zipfile.ZipFile(zp, "w") as zf:
                zf.writestr("payload_properties.txt", "FILE_SIZE=1\n")
            expect_reject("ZIP_MISSING_PAYLOAD_BIN",
                          lambda: load_zip(zp))
    check("zip-missing-payload-rejected", t_zip_missing_payload)

    def t_head_tier():
        payload = _synth_full()
        _major, msize = struct.unpack(">QQ", payload[4:20])
        with tempfile.TemporaryDirectory() as td:
            hp = Path(td) / "head.bin"
            hp.write_bytes(payload[:24 + msize + 16])
            header, manifest = load_payload_head_file(hp)
            r = analyze(header, manifest, "A_RANGE_ONLY")
            assert r["tier"] == "A_RANGE_ONLY"
            assert "head_segment_sha256" in header
    check("payload-head-tier-a-label", t_head_tier)

    def t_outputs():
        r = analyze_payload(_synth_full())
        tsv = render_tsv(r)
        assert tsv.splitlines()[0].startswith("partition\tclass")
        assert "\nsystem\tW2\t" in tsv
        md = render_md(r)
        assert "W4 negative control" in md
        assert "L-006 closed: false" in md
        json.dumps(r)  # must be JSON-serialisable
    check("tsv-md-json-outputs", t_outputs)

    passed = sum(1 for _n, ok, _e in results if ok)
    for name, ok, err in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}"
              + (f" :: {err}" if err else ""))
    print(f"self-test: {passed}/{len(results)} PASS")
    return 0 if passed == len(results) else 1


# ------------------------------------------------------------------
# CLI
# ------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Parse OTA payload manifest write set "
                    "(host-side, read-only, no blob reads).")
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--zip", help="OTA zip (tier B_FULL_PACKAGE)")
    src.add_argument("--payload", help="payload.bin (tier B_PAYLOAD_FILE)")
    src.add_argument("--payload-head",
                     help="head segment file (tier A_RANGE_ONLY)")
    ap.add_argument("--out-dir",
                    help="write ota-write-set.tsv/.json/.md here")
    ap.add_argument("--reference", action="append", default=[],
                    metavar="LABEL=FILE",
                    help="reference partition list, one name per "
                         "line (repeatable)")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)

    if args.self_test:
        return self_test()
    if not (args.zip or args.payload or args.payload_head):
        ap.print_usage(sys.stderr)
        return 2

    references = {}
    for item in args.reference:
        if "=" not in item:
            print(f"REJECT BAD_REFERENCE {item}", file=sys.stderr)
            return 2
        label, fname = item.split("=", 1)
        references[label] = [
            line.strip() for line in Path(fname).read_text(
                encoding="utf-8").splitlines() if line.strip()]

    try:
        zip_info = None
        if args.zip:
            header, manifest, zip_info = load_zip(args.zip)
            tier = "B_FULL_PACKAGE"
        elif args.payload:
            header, manifest = load_payload_file(args.payload)
            tier = "B_PAYLOAD_FILE"
        else:
            header, manifest = load_payload_head_file(args.payload_head)
            tier = "A_RANGE_ONLY"
        report = analyze(header, manifest, tier, zip_info=zip_info,
                         references=references)
    except Reject as exc:
        print(json.dumps({"schema": SCHEMA, "verdict": "REJECTED",
                          "reason_code": exc.code,
                          "detail": exc.detail,
                          "l006_closed": False}, indent=2))
        return 2
    except OSError as exc:
        print(f"REJECT IO_ERROR {exc}", file=sys.stderr)
        return 2

    if args.out_dir:
        out = Path(args.out_dir)
        out.mkdir(parents=True, exist_ok=True)
        (out / "ota-write-set.tsv").write_text(
            render_tsv(report), encoding="utf-8")
        (out / "ota-write-set.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")
        (out / "ota-write-set.md").write_text(
            render_md(report), encoding="utf-8")
        print(f"verdict={report['verdict']} tier={tier} "
              f"partitions={len(report['partitions'])} "
              f"out={out}")
    else:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["verdict"] == "PARSED_FULL_SAMPLE_CANDIDATE" else 1


if __name__ == "__main__":
    sys.exit(main())
