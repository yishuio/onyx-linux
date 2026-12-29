#!/usr/bin/env python3
"""Read-only Android super (liblp) metadata parser + selective logical partition extractor.
Format: geometry at 4096 (magic 0x616c4467 'gDla'), header at 4096+4096 (magic 0x414c5030 '0PLA').
Tables follow header. Extents: num_sectors u64, target_type u32, target_data u64, target_source u32.
Partition: name 36s, attributes u32, first_extent_index u32, num_extents u32, group_index u32.
Sector = 512 bytes. Only reads input; writes extracted partitions to out dir.
"""
import struct, sys, os, json, hashlib

def parse(path):
    with open(path,'rb') as f:
        f.seek(4096); geo=f.read(4096)
        magic,struct_size,cksum,metadata_max,metadata_slots,logical_block=struct.unpack_from('<II32sIII',geo,0)
        assert magic==0x616c4467, hex(magic)
        hdr_off=4096+4096+4096
        f.seek(hdr_off); hdr=f.read(4096)
        magic,major,minor,header_size,header_cksum,tables_size,tables_cksum=struct.unpack_from('<IHHI32sI32s',hdr,0)
        assert magic==0x414c5030, hex(magic)
        # table descriptors after fixed part: partitions, extents, groups, block_devices each (offset u32,num_entries u32,entry_size u32)
        desc_off=struct.calcsize('<IHHI32sI32s')
        descs=[]
        for i in range(4):
            descs.append(struct.unpack_from('<III',hdr,desc_off+i*12))
        tables_base=hdr_off+header_size
        def table(idx):
            off,num,esz=descs[idx]
            f.seek(tables_base+off); data=f.read(num*esz)
            return [data[i*esz:(i+1)*esz] for i in range(num)]
        parts=[]
        for e in table(0):
            name=e[:36].split(b'\0')[0].decode()
            attrs,first,num_ext,group=struct.unpack_from('<IIII',e,36)
            parts.append(dict(name=name,attributes=attrs,first_extent=first,num_extents=num_ext,group=group))
        extents=[]
        for e in table(1):
            ns,tt,td,ts=struct.unpack_from('<QIQI',e,0)
            extents.append(dict(num_sectors=ns,target_type=tt,target_data=td,target_source=ts))
        groups=[]
        for e in table(2):
            name=e[:36].split(b'\0')[0].decode(); flags,maxsz=struct.unpack_from('<IQ',e,36)
            groups.append(dict(name=name,flags=flags,maximum_size=maxsz))
        for p in parts:
            p['size']=sum(extents[p['first_extent']+i]['num_sectors'] for i in range(p['num_extents']))*512
        return dict(metadata_max_size=metadata_max,metadata_slots=metadata_slots,logical_block_size=logical_block,
                    header=dict(major=major,minor=minor),partitions=parts,extents=extents,groups=groups)

def extract(path,meta,name,out):
    p=next(x for x in meta['partitions'] if x['name']==name)
    h=hashlib.sha256()
    with open(path,'rb') as f, open(out,'wb') as o:
        for i in range(p['num_extents']):
            e=meta['extents'][p['first_extent']+i]
            assert e['target_type']==0, f"non-linear extent {e}"
            f.seek(e['target_data']*512); left=e['num_sectors']*512
            while left:
                chunk=f.read(min(left,1<<20)); assert chunk
                o.write(chunk); h.update(chunk); left-=len(chunk)
    return p['size'],h.hexdigest()

if __name__=='__main__':
    super_img=sys.argv[1]
    meta=parse(super_img)
    print(json.dumps({k:v for k,v in meta.items() if k!='extents'},indent=1))
    if len(sys.argv)>3 and sys.argv[2]=='extract':
        outdir=sys.argv[3]; os.makedirs(outdir,exist_ok=True)
        for name in sys.argv[4:]:
            out=os.path.join(outdir,name+'.img')
            size,sha=extract(super_img,meta,name,out)
            print(f"{name} {size} {sha} -> {out}")
