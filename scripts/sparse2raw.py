#!/usr/bin/env python3
import struct,sys
inp,out=sys.argv[1],sys.argv[2]
with open(inp,'rb') as f, open(out,'wb') as o:
    hdr=f.read(28)
    magic,maj,minor,file_hdr,chunk_hdr,blk,total_blks,total_chunks,cksum=struct.unpack('<IHHHHIIII',hdr)
    assert magic==0xed26ff3a and file_hdr==28 and chunk_hdr==12,(hex(magic),file_hdr,chunk_hdr)
    f.seek(file_hdr)
    written=0
    for i in range(total_chunks):
        ctype,res,chunk_blks,total_sz=struct.unpack('<HHII',f.read(12))
        data_sz=total_sz-12
        if ctype==0xCAC1: # raw
            left=chunk_blks*blk
            while left:
                d=f.read(min(left,1<<20)); assert d; o.write(d); left-=len(d)
        elif ctype==0xCAC2: # fill
            fill=f.read(4); o.write(fill*(chunk_blks*blk//4))
        elif ctype==0xCAC3: # don't care
            o.seek(chunk_blks*blk,1)
        elif ctype==0xCAC4: # crc32
            f.read(data_sz); continue
        else: raise ValueError(hex(ctype))
        written+=chunk_blks
    o.truncate(total_blks*blk)
    print(f"blocks {written}/{total_blks} size {total_blks*blk}")
