#!/usr/bin/env python3
"""Read-only offline parser: onyx dtbo + vendor_boot DTB audio/charging nodes.
Usage: parse-dtbo-audio-charging.py <dtbo.img> [vendor_boot.img]
JSON summary; proprietary blobs only length+sha256. Stdlib only."""
import hashlib, json, struct, sys, re

def parse_fdt(data, base=0):
    magic,total,off_s,off_str,_r,ver,_c,_cpu,sz_str,sz_s=struct.unpack_from(">10I",data,base)
    if magic!=0xD00DFEED: raise ValueError(hex(magic))
    strings=data[base+off_str:base+off_str+sz_str]
    def s(o):
        e=strings.find(b"\x00",o); return strings[o:e].decode("utf-8","replace")
    nodes=[];stack=[];pos=base+off_s;end=pos+sz_s
    while pos<end:
        tok,=struct.unpack_from(">I",data,pos);pos+=4
        if tok==1:
            e=data.find(b"\x00",pos);name=data[pos:e].decode("utf-8","replace");pos=(e+4)&~3
            path="/"+"/".join(x for x in stack+[name] if x)
            nodes.append({"path":path if path!="/" else "/","props":{}});stack.append(name)
        elif tok==2:
            if stack: stack.pop()
        elif tok==3:
            ln,no=struct.unpack_from(">II",data,pos);pos+=8
            nodes[-1]["props"][s(no)]=data[pos:pos+ln];pos+=(ln+3)&~3
        elif tok==9: break
        elif tok!=4: raise ValueError(tok)
    return total,nodes

def fmt(v):
    if not v: return None
    # printable string(s)
    try:
        t=v.decode("utf-8")
        if v[0]!=0 and b"\x00" in v and all(32<=ord(c)<127 or c in "\x00\n\t" for c in t):
            parts=[p for p in t.split("\x00") if p]
            if parts: return parts[0] if len(parts)==1 else parts
    except Exception: pass
    if len(v)%4==0 and len(v)<=256:
        return list(struct.unpack(">%dI"%(len(v)//4),v))
    return {"bytes":len(v),"sha256":hashlib.sha256(v).hexdigest()}

KEYS=re.compile(r"(aw882|sia91|si_pa|sipa|wcd93|wsa|codec|sound|audio|lpass|spf|q6|machine|bq27|sc8581|sc8541|hl7603|mca|charg|battery|fuel|jeita|pd_|typec|ucsi|pmic_glink|wireless|buck|cp_|thermal|vbat|ibat|bcl)",re.I)
# props to always keep (small); skip huge blobs via fmt
def extract(nodes,label):
    out=[]
    for n in nodes:
        p=n["path"]; props=n["props"]
        comp=fmt(props.get("compatible",b"")) if "compatible" in props else None
        hay=p+" "+str(comp or "")
        if KEYS.search(hay) and "__local_fixups__" not in p and "__fixups__" not in p:
            out.append({"src":label,"path":p,"compatible":comp,
                        "status":fmt(props.get("status",b"")),
                        "reg":fmt(props.get("reg",b"")),
                        "props":{k:fmt(v) for k,v in props.items()}})
    return out

def main():
    dtbo=open(sys.argv[1],"rb").read() if sys.argv[1]!="-" else b""
    cnt=0
    if dtbo:
        magic,total,hdr,esz,cnt,eoff,page,ver=struct.unpack_from(">8I",dtbo,0)
        assert magic==0xD7B7AB1E
    result={"dtbo":{"bytes":len(dtbo),"sha256":hashlib.sha256(dtbo).hexdigest() if dtbo else None,"entries":cnt},"nodes":[]}
    for i in range(cnt):
        size,off,dt_id,rev=struct.unpack_from(">4I",dtbo,eoff+i*esz)
        blob=dtbo[off:off+size]; t,nodes=parse_fdt(blob)
        result["nodes"]+=extract(nodes,f"dtbo[{i}]")
        result["dtbo"]["overlay_bytes"]=size;result["dtbo"]["overlay_sha256"]=hashlib.sha256(blob).hexdigest();result["dtbo"]["node_count"]=len(nodes)
    if len(sys.argv)>2:
        vb=open(sys.argv[2],"rb").read()
        # vendor_boot v4 header: magic 8, version,page,kernel_addr,ramdisk_addr,ramdisk_size,cmdline2048,tags_addr,name16,header_size,dtb_size,dtb_addr
        assert vb[:8]==b"VNDRBOOT", vb[:8]
        hdr_size,dtb_size=struct.unpack_from("<II",vb,8+4*4+2048+4+16)
        # dtb offset = page-aligned header+vendor_ramdisk... parse properly:
        version,page_sz=struct.unpack_from("<II",vb,8)
        ramdisk_size,=struct.unpack_from("<I",vb,8+12)
        def align(x): return (x+page_sz-1)//page_sz*page_sz
        dtb_off=align(hdr_size)+align(ramdisk_size)
        # vendor_boot v4 has vendor ramdisk table after ramdisk; dtb after table. Search FDT magics instead.
        result["vendor_boot"]={"bytes":len(vb),"sha256":hashlib.sha256(vb).hexdigest(),"version":version,"page":page_sz,"header_size":hdr_size,"dtb_size_field":dtb_size}
        # find all FDT magics, try parse, keep plausible
        idx=0;found=[]
        while True:
            j=vb.find(b"\xd0\x0d\xfe\xed",idx)
            if j<0: break
            idx=j+4
            try:
                t,nodes=parse_fdt(vb,j)
                if 10000<t<2000000 and len(nodes)>50:
                    found.append((j,t,nodes))
            except Exception: pass
        result["vendor_boot"]["fdt_found"]=[{"offset":j,"total":t,"nodes":len(n),"model":fmt(n[0]["props"].get("model",b""))} for j,t,n in found]
        for j,t,nodes in found:
            result["nodes"]+=extract(nodes,f"vendor_boot_dtb@{j}")
    print(json.dumps(result,indent=1,ensure_ascii=False))

if __name__=="__main__": main()
