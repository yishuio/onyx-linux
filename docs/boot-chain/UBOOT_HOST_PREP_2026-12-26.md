# U-Boot 双轨主机侧推进（2026-12-26）

> 主机侧静态/合成验证，未上机、未刷机、未运行不可信代码。
> 依据 [UBOOT_ROUTE_EVAL_2026-12-26.md](UBOOT_ROUTE_EVAL_2026-12-26.md)、
> [HAKIOS_ONYX_RESEARCH_2026-12-26.md](HAKIOS_ONYX_RESEARCH_2026-12-26.md)。
> 产物 UNVERIFIED 禁刷，探针 NO-GO、三门不变。真机声称仍自述级。

## 1. payload 窗 dry-run（脚本实跑）

脚本 `scripts/check-uboot-booti-pack.py`（SHA256
`7f39d12593c826068e14df07f99f46abe8a6ec804a3bfda8433f8f2c2957374d`），
reserved 表取本地样本 44 固定项 + dtbo splash 共 45 项（HakiOS DTS
41 项为其子集、省动态池，本地表更严）。候选尺寸：Image
`image_size=0x2310000`、initrd 4,580,758 B、运行时 FDT 846,401 B，
initrd/FDT 按 2 MiB 对齐排布。

| 方案 | Image | initrd | FDT | reserved 交集 |
|---|---|---|---|---|
| payload 窗 `0xF0000000` | `0xF0000000–0xF2310000` | `0xF2400000–0xF285E596` | `0xF2A00000–0xF2ACEA41` | **无**，距 `trust_ui_vm@0xF3800000` 余约 5.2 MiB |
| Kernel 区 `0xA8000000` | `0xA8000000–0xAA310000` | `0xAA400000–0xAA85E596` | `0xAAA00000–0xAAACEA41` | **无**，区内余量大 |

**新发现（须修正口径）**：HakiOS 自留窗 `0xF0000000+64MiB` 本身与
`trust_ui_vm_region@0xF3800000+68MiB` 重叠 12 MiB
（`0xF3800000–0xF4000000`）。实际三件套只用到 `0xF2ACEA41`、未踩线，
但窗声明不安全：payload 增长（更大 initrd/DT）会先撞 trust_ui。
推荐口径：payload 窗有效上限按 `0xF3800000` 计（56 MiB），或直接用
Kernel 区 `0xA8000000+256MiB`（与 EDK2 静态表同区、零交集、余量足）。
动态池 11 项运行时落位仍未知，dry-run 不关闭该项。

## 2. ABL x0 运行时 FDT 转交核查（源码级）

- U-Boot 通用机制存在：arm64 入口把 x0 存入 `rom_pointer`，板级可经
  `board_fdt_blob_setup()` 校验 FDT magic 后作为 `gd->fdt_blob`；
  `booti <Image> <initrd:size> <fdt>` 接受显式 FDT 地址，`fdt_addr`
  为默认查找地址（U-Boot 官方 booti 文档）。
- **HakiOS onyx 现实现未见转交**：其 U-Boot 用自带 DTS
  （sm8735-onyx.dts，BSD-3）作控制 DT，boot image 拼接的 prebuilt
  DTB 是给 ABL 的；公开源码面未见保存 x0、校验运行时 FDT、或把
  运行时 FDT 传给下一级。评估文档「可直传」是机制可行性，非现成实现。
- 自研路径（主机侧设计，未实现）：入口保存 x0 → 校验 magic
  `0xD00DFEED` 与 totalsize → 拷贝到 payload/Kernel 区 FDT 槽 →
  fixup `/chosen`（bootargs、initrd-start/end）与 `/memory` →
  `booti` 显式传该地址。风险：ABL x0 是否指向合并 dtbo 的运行时
  FDT 未证（本地定版假设，零真机证据）；U-Boot 自身重定位/堆不得
  覆盖 FDT 原址；fixup 不得破坏 reserved-memory 节点。
- 结论：**能做、未现成**。这是 U-Boot 轨相对 EDK2 的真实潜在优势，
  但须自研 + 真机证据，两者都未关闭。

## 3. booti 打包静态验收

`scripts/check-uboot-booti-pack.py --selftest` 合成测试 **14/14 PASS**：
reserved 45 项计数、payload 窗重叠检出、两方案三件套零交集与
边界、合成 Image 头（ARMd/text_offset/image_size）正反例、
2 MiB 对齐、FDT magic。脚本只做布局与头字段静态验收，
不打包 boot image、不生成可刷产物。

## 未关闭

- ABL 接受 gzip(U-Boot)+appended DTB+header v1：自述级，无自有证据。
- x0 运行时 FDT 存在性/内容、动态池落位、U-Boot 重定位落位：未知。
- payload 窗 64 MiB 声明与 trust_ui 重叠：口径已修正为 56 MiB 上限，
  HakiOS 侧是否踩线取决于其 payload 实际大小，未核。
- NO-GO / UNVERIFIED 禁刷不变；下一步仍主机侧（x0 转交补丁设计稿
  或 Kernel 区打包草案），真机步须单独授权且不在探针已停范围外。
