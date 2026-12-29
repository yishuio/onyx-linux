# HKUB 打包工具（2026-12-26）

> 主机侧工具，合成数据验收，未碰真机，产物 UNVERIFIED 禁刷；
> 探针 NO-GO、三门不变。规格依据伊蕾娜 HKUB 核查结论（转达，
> 2026-12-26）：容器头 16 B、条目 32 B、条目体 4 KiB 对齐、
> CRC=zlib.crc32 只覆盖数据、count 上限 16、Linux 载荷 4 条。

## 工具

`scripts/hkub-pack.py` SHA256
`6aa2be34107b5d8e7343ccf959c976de9e42b5c4eb9ee1641304eefe5ef0c3f1`

- 打包：`hkub-pack.py --kernel Image --initrd initrd --dtb linux.dtb
  [--ramdisk-base 0x...] [--bootargs ...] -o payload.hkub`
- 验收：`hkub-pack.py --verify payload.hkub`（解析/CRC/env 一致/
  magic/sha256 清单，JSON 输出）
- 自测：`hkub-pack.py --selftest`

布局：头 `HKUB/version=1/count=4/header_size=144`，条目表
`name[16]/offset/size/crc32/reserved`（小端 u32，**字段宽度与字节序
为假设，真机使用前须对 hakios load 源码核实**），条目顺序
kernel/initrd/dtb/env，条目体 4 KiB 对齐，尾部填充至 4 KiB。

env 条目同源生成（禁止手写）：六个 `linux_{kernel,initrd,dtb}_{offset,size}`
由同一布局计算写入；给 `--ramdisk-base` 时另生成 booti board env
消费的 `onyx_kernel_addr/onyx_initrd_addr/onyx_initrd_size/onyx_fdt_addr`
绝对地址（base+偏移，同源派生，见 UBOOT_BOOTI_ENV_PATCH_2026-12-26）。
不给 base 时不写 onyx_*，board env 默认 0 安全失败 reset 兜底不变。
`bootargs` 可选注入，不写死 earlycon。

打包前 magic 门：kernel 须 ARM64 Image `ARMd`@56；initrd 须
gzip/zstd/xz/lzma/cpio magic；dtb 须 FDT magic 且 totalsize==文件大小。

## 合成验收（实跑）

`--selftest` **35/35 PASS**：容器解析、count/header_size、四条目
bounds/4 KiB 对齐/CRC32/reserved=0、载荷 magic、env 六值与条目表
逐项一致、onyx_* 地址与 base 一致、sha256 清单、CRC 检出单字节
损坏、无 base 不写 onyx_*、坏 kernel/坏 dtb 打包期拒绝。
`check-uboot-booti-pack.py --selftest` 回归 14/14。

## 未关闭

- 条目字段宽度/字节序、version 取值未对 hakios load 源码核实
  （伊蕾娜规格未含此项）；核实前不得上机。
- ABL ramdisk/fastboot 大小上限未知，只能真机实测（须单独授权）。
- 自带 Linux DTB 来源未定（伊蕾娜 DTB 设计线在跑）。
- 真实载荷打包未做；本工具只证明容器格式自洽。

> **Supersede（2026-12-26）**：本文「ABL ramdisk 上限未知」句已被真机实测取代——fastboot `max-download-size:805306368`（768 MiB，ABL 模式，2026-12-26 只读采集）。见 `SMALL_ITEMS_CLOSE_2026-12-26.md` 与 `LIVE_PROBE_ANALYSIS_2026-12-26.md`。落点可用量仍待实测，不等同上限。
