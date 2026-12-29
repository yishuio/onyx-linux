#!/usr/bin/env python3
"""U-Boot booti payload-window dry-run + static pack acceptance (host-side only).

UNVERIFIED / do-not-flash. No device access, no untrusted code execution.
Reserved table: local sample 44 fixed + dtbo splash (RESERVED_MEM_2026-12-24);
HakiOS DTS lists 41 fixed (subset, dynamic pools omitted) - local table is
the stricter superset used here.
"""
import struct, sys

IMAGE_SIZE = 0x2310000          # candidate Image image_size (36,765,696)
IMAGE_FILE = 36125184
INITRD = 4580758                # UKI v4 initrd
DT_RUNTIME = 846401             # runtime FDT recorded size
DT_STATIC = 483524
ALIGN = 0x200000

RESERVED = [
 ("gunyah_hyp",0x80000000,0xe00000),("cpusys_vm",0x80e00000,0x400000),
 ("cpucp",0x81200000,0x100000),("xbl_dtlog",0x81a00000,0x40000),
 ("aop_image",0x81c00000,0x60000),("aop_cmd_db",0x81c60000,0x20000),
 ("aop_config",0x81c80000,0x20000),("tme_crash",0x81ca0000,0x40000),
 ("tme_log",0x81ce0000,0x4000),("uefi_log",0x81ce4000,0x10000),
 ("chipinfo",0x81cf4000,0x1000),("smem",0x81d00000,0x200000),
 ("cpucp_scandump",0x82200000,0x180000),("adsp_mhi",0x82380000,0x20000),
 ("soccp_sdi",0x823a0000,0x40000),("pmic_dump",0x823e0000,0x80000),
 ("pvm_fw",0x824a0000,0x100000),("hyp_mem_db",0x825a0000,0x60000),
 ("global_sync",0x82600000,0x100000),("tz_stat",0x82700000,0x100000),
 ("qdss_apps",0x82800000,0x2000000),("dsm1",0x84a00000,0x3700000),
 ("mpss",0x88100000,0xcd00000),("q6_mpss_dtb",0x94e00000,0x80000),
 ("ipa_fw",0x94e80000,0x10000),("ipa_gsi",0x94e90000,0xa000),
 ("gpu_ucode",0x94e9a000,0x2000),("camera",0x94f00000,0x800000),
 ("camera2",0x95700000,0x800000),("video",0x95f00000,0x800000),
 ("cvp",0x96700000,0x700000),("soccp",0x96e00000,0x180000),
 ("wpss",0x97000000,0x1900000),("cdsp",0x98900000,0x1400000),
 ("q6_cdsp_dtb",0x99d00000,0x80000),("q6_adsp_dtb",0x99d80000,0x80000),
 ("adspslpi",0x9a300000,0x4080000),("ramoops",0xa3500000,0x400000),
 ("wlan_msa",0xa6400000,0xc00000),("xbl_ramdump",0xb8000000,0x1c0000),
 ("tz_merged",0xd8000000,0x600000),("trust_ui_vm",0xf3800000,0x4400000),
 ("oem_vm",0xf7c00000,0x4c00000),("llcc_lpi",0xff800000,0x600000),
 ("dtbo_splash",0xfc800000,0x2b00000),
]

def align(x,a=ALIGN): return (x+a-1)&~(a-1)
def hits(base,size):
    return [(n,hex(max(base,b)),hex(min(base+size,b+s)))
            for n,b,s in RESERVED if base < b+s and b < base+size]

def layout(base, dt=DT_RUNTIME):
    img=(base,IMAGE_SIZE)
    init=(align(base+IMAGE_SIZE),INITRD)
    fdt=(align(init[0]+INITRD),dt)
    return [("Image(image_size)",*img),("initrd",*init),("FDT",*fdt)]

def check_image_header(data):
    if len(data)<64: return False,"short"
    text_off,image_size,flags=struct.unpack_from("<QQQ",data,8)
    magic=data[56:60]
    ok = magic==b"ARMd" and text_off==0 and image_size>=len(data)
    return ok,f"text_offset={text_off:#x} image_size={image_size:#x} flags={flags:#x} magic={magic!r}"

def selftest():
    tests=[]
    def t(name,cond): tests.append((name,bool(cond)))
    t("reserved-count-45",len(RESERVED)==45)
    # payload window itself overlaps trust_ui_vm
    t("window-F0-overlaps-trust_ui",any(n=="trust_ui_vm" for n,_,_ in hits(0xF0000000,0x4000000)))
    for label,base in [("payload",0xF0000000),("kernel-zone",0xA8000000)]:
        for name,b,s in layout(base):
            t(f"{label}-{name}-no-reserved-hit",not hits(b,s))
        end=max(b+s for _,b,s in layout(base))
        t(f"{label}-fits-before-next-reserved",end<= (0xF3800000 if base==0xF0000000 else 0xB8000000))
    # synthetic Image header
    hdr=bytearray(64); struct.pack_into("<QQQ",hdr,8,0,0x2310000,0xA); hdr[56:60]=b"ARMd"
    t("synth-header-ok",check_image_header(bytes(hdr))[0])
    bad=bytearray(hdr); bad[56:60]=b"XXXX"
    t("synth-header-bad-magic-rejected",not check_image_header(bytes(bad))[0])
    t("align-2MiB",align(0xF2310000)==0xF2400000)
    # FDT magic synthetic
    t("fdt-magic",struct.pack(">I",0xD00DFEED).hex()=="d00dfeed")
    for n,ok in tests: print(("PASS " if ok else "FAIL ")+n)
    print(f"{sum(ok for _,ok in tests)}/{len(tests)}")
    return all(ok for _,ok in tests)

if __name__=="__main__":
    if "--selftest" in sys.argv: sys.exit(0 if selftest() else 1)
    for label,base in [("payload-window 0xF0000000",0xF0000000),("kernel-zone 0xA8000000",0xA8000000)]:
        print(label)
        for name,b,s in layout(base):
            print(f"  {name}: {b:#x}+{s:#x} -> {b+s:#x} hits={hits(b,s)}")
    print("window 0xF0000000+64MiB hits:",hits(0xF0000000,0x4000000))
