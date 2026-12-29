# U-Boot 首启主线主机侧准备（2026-12-26）

> 用户 2026-12-26 确认 HakiOS onyx 按真机已复现成功对待
> （用户侧有人复现），U-Boot 路线升为首启主线，EDK2 保留常驻形态。
> 公开证据仍自述级（本地+伊蕾娜独立核查一致：无原始日志/视频、
> 无第三方公开实证），本文件不把用户确认写成公开实证。
> 主机侧，未上机未刷机，产物 UNVERIFIED 禁刷，探针 NO-GO、三门不变。

## 1. 定版

DECISION_LOG 已 append「2026-12-26 U-Boot 升首启主线定版」：
双轨不变、优先级翻转——首启入口以 U-Boot booti 为主线，
Mu-Silicium EDK2 保留常驻双系统形态，不押注替代、不停线。

## 2. U-Boot 构建：本轮未完成（执行风险检查拦截）

- 源码已克隆隔离目录 `backups/uboot-mainline-2026-12-26/src/`：
  oosexgang/hakios-uefi @ `93e98ee8f8b9ca42f43dbbfd91b10566ba8d328c`、
  defixoff/hakios-onyx-16.5 @ `706cc69177dd76b4e8ca2ef833cf26101b913f7b`
  （2026-12-26 浅克隆，GPL-2.0 / BSD-3 DTS，见路线评估）。
- 克隆内容未通过执行风险检查：按纪律不构建、不运行、不 apply
  其脚本，未做静态验收。构建须用户明确批准后在隔离环境进行，
  并记录工具链来源版本哈希；本机无 aarch64-linux-gnu-gcc，
  只有 host gcc 13.3.0 与 clang，交叉工具链亦待定。
- 因此本轮无 U-Boot 二进制产物，无哈希可登记，不宣称构建成功。

## 3. booti 打包草案（静态，未生成可刷镜像）

候选三件套（本地既有产物，哈希实算 2026-12-26）：

| 件 | 文件 | 大小 | SHA256 |
|---|---|---|---|
| Image | artifacts/probe-image-fragment-r510928-v4-lsm-UNVERIFIED/Image-fragment-r510928-UNVERIFIED | 36,125,184 B（image_size 0x2310000） | `53299cab…87e7c9` |
| initrd | 同目录 initrd-probe-v4-lsm-UNVERIFIED.cpio.gz | 4,580,758 B | `4c6dd6b6…f548` |
| FDT | 运行时 FDT（x0 转交，待自研） | 846,401 B（登记口径） | 运行时取得，无静态哈希 |

推荐布局 Kernel 区（避开 payload 窗 trust_ui 重叠，见 host prep）：

```
booti 0xA8000000 0xAA400000:0x45E596 0xAAA00000
# Image  0xA8000000-0xAA310000 (image_size)
# initrd 0xAA400000-0xAA85E596
# FDT    0xAAA00000-0xAAACEA41 (846,401 B 口径)
```

打包形态草案：沿用 HakiOS 已复现形态——Android boot image
header v1、kernel 段 gzip(U-Boot)+appended DTB、ramdisk 段装
Image+initrd，U-Boot env bootcmd 改 booti 上表地址；
FDT 优先 x0 运行时转交（自研补丁设计见 host prep §2），
静态 DTB 仅作对照不作首选。cmdline 沿用 UKI v4 口径
（lsm=bpf、pstore 双 guard），panic= 秒数真机步前再定。
本草案不生成镜像文件；生成须 U-Boot 构建批准后一并静态验收。

## 4. 静态验收实跑

`scripts/check-uboot-booti-pack.py --selftest`：**14/14 PASS**
（reserved 45 项、payload 窗重叠检出、两方案三件套零交集、
Image 头正反例、2MiB 对齐、FDT magic），2026-12-26 实跑 rc=0。
布局输出与 host prep 一致：Kernel 区三件套零 reserved 交集。

## 未关闭

- U-Boot 构建+静态验收：等用户批准构建第三方源码（隔离环境）。
- x0 运行时 FDT 转交补丁：设计稿未实现。
- ABL 接受性：用户确认复现，公开证据自述级，自有真机证据仍缺；
  真机步须单独授权，NO-GO/UNVERIFIED 禁刷不变。
