#!/usr/bin/env python3
import struct, sys, hashlib
data=open(sys.argv[1],'rb').read()
bps=struct.unpack_from('<H',data,11)[0]; spc=data[13]; rsvd=struct.unpack_from('<H',data,14)[0]
nfats=data[16]; root_entries=struct.unpack_from('<H',data,17)[0]; spf=struct.unpack_from('<H',data,22)[0]
print(f"# bps={bps} spc={spc} rsvd={rsvd} nfats={nfats} root_entries={root_entries} spf={spf} size={len(data)}")
fat_off=rsvd*bps; root_off=(rsvd+nfats*spf)*bps; root_bytes=root_entries*32
data_off=root_off+root_bytes; cluster_bytes=spc*bps
def fat_next(c):
    return struct.unpack_from('<H',data,fat_off+c*2)[0]
def read_chain(start,size):
    out=bytearray(); c=start; seen=set()
    while c>=2 and c<0xFFF8 and c not in seen and len(out)<size:
        seen.add(c); off=data_off+(c-2)*cluster_bytes; out+=data[off:off+cluster_bytes]; c=fat_next(c)
    return bytes(out[:size])
def walk(off,nbytes,prefix):
    lfn=''
    for i in range(nbytes//32):
        e=data[off+i*32:off+(i+1)*32]
        if e[0]==0x00: break
        if e[0]==0xE5: lfn=''; continue
        attr=e[11]
        if attr==0x0F:
            chars=e[1:11]+e[14:26]+e[28:32]
            lfn=chars.decode('utf-16le','ignore').split('\x00')[0]+lfn; continue
        name=lfn or (e[:8].decode('ascii','ignore').strip()+('.'+e[8:11].decode('ascii','ignore').strip() if e[8:11].strip() else ''))
        lfn=''
        if name in ('.','..'): continue
        cluster=struct.unpack_from('<H',e,26)[0]; size=struct.unpack_from('<I',e,28)[0]
        path=prefix+name
        if attr&0x10:
            print(f"d\t0\t{path}")
            sub=read_chain(cluster,cluster_bytes*64)
            # walk subdir from bytes: temporarily via recursive parse
            walk_bytes(sub,path+'/')
        else:
            content=read_chain(cluster,size) if size else b''
            print(f"f\t{size}\t{path}\t{hashlib.sha256(content).hexdigest()}")
def walk_bytes(buf,prefix):
    lfn=''
    for i in range(len(buf)//32):
        e=buf[i*32:(i+1)*32]
        if e[0]==0x00: break
        if e[0]==0xE5: lfn=''; continue
        attr=e[11]
        if attr==0x0F:
            chars=e[1:11]+e[14:26]+e[28:32]
            lfn=chars.decode('utf-16le','ignore').split('\x00')[0]+lfn; continue
        name=lfn or (e[:8].decode('ascii','ignore').strip()+('.'+e[8:11].decode('ascii','ignore').strip() if e[8:11].strip() else ''))
        lfn=''
        if name in ('.','..'): continue
        cluster=struct.unpack_from('<H',e,26)[0]; size=struct.unpack_from('<I',e,28)[0]
        path=prefix+name
        if attr&0x10:
            print(f"d\t0\t{path}"); walk_bytes(read_chain(cluster,cluster_bytes*64),path+'/')
        else:
            content=read_chain(cluster,size) if size else b''
            print(f"f\t{size}\t{path}\t{hashlib.sha256(content).hexdigest()}")
walk(root_off,root_bytes,'')
