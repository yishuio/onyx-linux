# 合成采集表端到端干跑 + 布局验算工具（2026-12-26）

> 主机侧，未上机未刷机，全部产物 SYNTHETIC + UNVERIFIED 禁刷，
> 探针 NO-GO、三门不变。承接伊蕾娜合成干跑与布局验算工具
> 设计（转达）：真实组装只换采集表输入，流程 bug 提前暴露。
> 合成值全部虚构（不用 SM8750/onyx 真值），合成目录与正式
> 分离、文件名带 SYNTHETIC、禁入正式清单；只证工具链流程通，
> 不证真机值、落点与启动。合成段数与真实不同，布局结论不可
> 迁移，须真实值重跑。

## 干跑中抓到两个真 bug（已修）

1. **HKUB 内核间距**：原 `hkub-pack.py` 紧凑打包，initrd 偏移
   0x335000 落在 kernel `image_size`（0x380000，含 bss/页表）
   展开区内，booti 原地执行清 bss 会踩 initrd 头。改为 kernel
   槽位预留 `max(文件大小, image_size)`，initrd 偏移
   0x381000（展开区末端贴边，零余量按设计）。自测新增
   `kernel-slot-reserves-image-size`，**46/46 PASS**。
2. **dtb-gen gen 退出码**：`gen` 打印 DTS 后未 return，落到
   print_help 返回 2。补 `return 0`；自测仍 15/15（带 dtc）。

## 新工具

- `scripts/layout-check.py`：输入只来自 HKUB 条目表、Image 头
  （text_offset/image_size）、采集表（reserved/memory），唯一
  手工输入是候选落点基址。规则：容器整区间不交 reserved 且
  落 memory 并集内；kernel 按 image_size 展开不交 initrd/DTB/
  reserved；booti 重定位目标（2 MiB 对齐 + text_offset）展开
  不交 initrd/DTB/reserved；贴边判安全标零余量。输出逐候选
  判读 + 最近冲突距离、扫描安全区间、输入 sha256。五自测
  （安全/ reserved 重叠/展开踩 initrd/重定位踩 reserved/
  贴边零余量）**5/5 PASS**。
- `scripts/firstboot-dryrun.py`：组装流水线驱动。采集表 →
  dtb-gen gen → 反读 verify → dtc → HKUB 四条目（env 同源、
  bootargs 断言）→ `gzip(u-boot.bin)`+拼接 u-boot.dtb +
  HKUB ramdisk → boot header v1（page 2048、cmdline 空、
  second_size=0、recovery_dtbo=0、header_size=1648）→ 静态
  验收回解析 → layout-check 候选 + 扫描 → 哈希清单。
  `--synthetic` 时文件名全带 SYNTHETIC、清单标 SYNTHETIC；
  无 dtc 直接失败不跳过。

## 干跑结果（合成采集表，真实 kernel/initrd/u-boot 件）

合成采集表 `artifacts/synthetic-dryrun-UNVERIFIED/collection-SYNTHETIC.json`
（memory 0x80000000+4 GiB、cont-splash 0xF0000000、3 段
reserved、4 核，均为虚构）；kernel 为现最小 Image
（`2629eb45…a7fa`）、initrd 为分页 50 行诊断包
（`f2856e92…021`）、u-boot.bin `561400d1…a29`。

| 件 | 大小 | SHA256 |
|---|---|---|
| firstboot-SYNTHETIC.dtb | 1,710 B | `9e1ad19c…a0c` |
| payload-SYNTHETIC.hkub | 4,538,368 B | `1465bf32…f56` |
| boot-SYNTHETIC.img | 5,089,280 B | `c72b1a49…830` |

- dtb-gen gen/verify OK，dtc 零警告；HKUB verify 全 PASS，
  env 偏移 kernel 0x1000 / initrd 0x381000 / dtb 0x452000，
  bootargs 定版全串逐字。
- 静态验收 **19/19 PASS**：header v1 回解析、kernel/ramdisk
  大小对账、cmdline 空、gzip 解压回 u-boot.bin 逐字、拼接
  DTB totalsize 等于剩余长度无尾随、ramdisk 即容器、预算
  5,089,280 B 占实测上限 768 MiB 的 0.63%。
- 布局验算：候选 0x90000000、0xA8000000 均 SAFE（kernel
  展开贴边 initrd 零余量，为间距设计本身）；扫描
  0x80100000..0xEFF00000（步长 1 MiB）得两段安全基址区间
  0x80200000..0xDFB00000、0xE0400000..0xEFB00000（合成
  reserved 口径，不可迁移真机）。
- 合成二进制（.img/.hkub/.dtb）不进研究包，只入采集表/DTS/
  清单/验算日志文本件。

## 未关闭

- 硬缺口仍两项：live tree 节点值与 ABL ramdisk 落点；
  门禁仍 no-go。真实组装换采集表后全链重跑，布局以真实
  reserved/落点单点复核为准。
- boot header 地址字段用 mkbootimg 默认值（base 0x10000000），
  ABL 是否遵守未实测，不据此指挥落点。
