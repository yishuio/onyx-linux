# V7 header v1 构建（2026-12-26）

> 主机侧构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认，由主会话协调。
> 三禁不变：原镜像/V0–V6 不重试、不切 B 槽、不进
> fastbootd；vbmeta flags=3 禁区不变。
> 输入：`V6_OBSERVATION_2026-12-26.md`（19:22:03 发送
> OKAY 0.416s，用户报告 logo 显示约 10 秒后重启、
> 有 LOGO 还有一些小字，后补充小字“很长很多行”、
> 未拍照；且用户只有电脑、拍不清小字，后续诊断
> 不得依赖拍照读字）。

## V6 结果判读（含“很多行小字”）

约 10 秒 logo→reset 落在 V6 判读表 10–20s 档 =
`V6-LOAD-FAIL`（sleep 10 后 reset）：`hakios load`
失败，即 /chosen 无 initrd-start/end、ramdisk 非
HKUB、条目 CRC 坏或 env 导入失败四者之一。与
V6 文档假设①（ABL 在 header v4 下未写
linux,initrd-start/end）最吻合（真机时序+源码，
推断）。

“很长很多行”与 LOAD-FAIL 不冲突，反而互证：
V6 bootcmd 自身 echo 只有数行，多出的行只能是
U-Boot 控制台日志上屏——banner/DRAM、scsi scan
设备枚举、hakios load 的报错打印等（推断，内容
未拍照、未知）。这说明 V6 的
`setenv stdout/stderr vidconsole` 已生效（V4/V5
只有 logo、无字；V6 首次见字，真机实测）。若已
跳内核，日志会持续滚动且不会在约 10 秒整点
reset；10 秒与 sleep 10 精确对应，排除内核已启
（时序推断）。用户拍不清字，故 V7 起判读只依赖
**时长 + 大概行数/颜色**，不依赖读字。

## 单变量与对照基线

对照基线选 **V6**（不是 V5）：保留 V6 诊断
bootcmd 的失败逻辑与 15 秒档位间隔，V7 与 V6
上机结果可直接对照。相对 V6 唯一实质变量：
**boot header v4/page4096 → v1/page2048**，
验证假设①（ABL 对 v1 链写 initrd-start/end、
对 v4 不写；HakiOS 原链即 v1）。

bootcmd 仅做呈现层调整，失败逻辑不变：
(1) 每失败点标记重复 3 次
`===ONYX-V7-LOAD-FAIL===` 等，少行、醒目，
用户数行数即可（末尾三行相同标记）；
(2) 每失败 sleep **统一 +30 秒**留拍照/观察窗：
10/25/40/55/70/85 → **40/55/70/85/100/115**，
档位间隔仍 15 秒，判读表同步 +30（见下）；
(3) 为塞进固定 1,202 B env blob，用短别名
k/n/d/p/a/b/c 在 hakios load 后快照同一批值、
prevbl 空/0 合并为 `test -z "${p}" -o "${p}" = 0`
（cmd/test.c 支持 -o，源码依据），语义等价。
相对 V5 则多一层 bootcmd 诊断差异，已在 V6
定版，不重复计为新变量。

其余不变：未压缩 U-Boot（text_offset=0 实测、
ARM64 magic、image_size 0x2afc78、flags 0xa）、
拼接原厂 vendor_boot DTB 段、HKUB ramdisk
逐字节不变、os_version=0、cmdline 空。
**不改 gzip**（另一变量，见下节排序）。

v1 头字段（按 v1 规格核）：header_size=1648、
page_size=2048、kernel_addr=0x10008000、
ramdisk_addr=0x11000000、second_addr=0x10f00000、
tags_addr=0x10000100（四地址与 V0/原链逐字
相同，mkbootimg 默认 base 0x10000000 口径）、
second_size=0、recovery_dtbo_size/offset=0、
name/cmdline/extra_cmdline 全零、id 为 mkbootimg
v1 规格 SHA1（kernel/ramdisk/second/dtbo 段+
LE 长度）。v4 独有的 signature_size 4096 零段
在 v1 布局不存在（世代派生，非主动变量）。
布局：kernel@2048（2,374,198 B）、
ramdisk@2,377,728（4,538,368 B），总长
6,916,096 B（V6 为 6,922,240 B）。

交叉验证：同 kernel/ramdisk 段喂本地
`research/Mu-Silicium/Resources/Scripts/mkbootimg.py
--header_version 1 --pagesize 2048`，产物同大小，
仅差 2 字节（偏移 30–31，second_addr 高位：
本构建取 V0/原链 0x10f00000，mkbootimg 无
second 段时写 0；id SHA1 两边一致）。取原链值
是为与 HakiOS/V0 链逐字对齐（主机实测）。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v7-header-v1-UNVERIFIED.img | 6,916,096 B | `f0786f09a1d0df29b9f22482c187def911e6773dd6807e37243fd6a7f3dde12a` |
| kernel 段（U-Boot+原厂 DTB） | 2,374,198 B | `4fb25b63fb8427803028579fb249f65fb199be67f120da02ba64832d19d8f22f` |
| u-boot-v7-header-v1.bin | 1,407,936 B | `ea5dadc8364ae856f5f2885a70f8be57e7f30c3b44a8f6e018bd24a84e806b5a` |
| ramdisk HKUB（不变） | 4,538,368 B | `f523cde381bec220bf63caccbb59fc60d90a65f1917045f7deb536ec398e18f9` |

路径 `artifacts/v7-header-v1-20261226-UNVERIFIED/`
（镜像、build-v7.py、build.log、manifest.json、
hakios-onyx-v7.env、kernel/ramdisk 段、
u-boot-v7-header-v1.bin）。静态验收 19/19
（v1 口径：header-version-1、header-size-1648、
page-2048-layout、addr-fields-v0-identical、
kernel-seg-diff-env-blob-only 等，明细在
manifest.json）。与 V6 的段级 diff：header 世代+
段偏移/对齐、signature 零段消失、env blob 内
bootcmd 呈现；kernel 段除 env blob 外逐字节
相同、ramdisk 逐字节相同。静态验收只证组装
自洽，不证 ABL 接受。

## 上机判读表（RAM-only 一次，掐表，不需拍照）

记录发送、logo 出现、reset 三时刻，以
**logo→reset** 为主判据。用户只需报时长、
大概行数（多/少）、末尾是否三行相同标记、
有无颜色变化。V7 档 = V6 档 + 30 秒。

| logo→reset | 判读 | 说明 |
|---|---|---|
| 约 40–50 s | `ONYX-V7-LOAD-FAIL` | v1 下 hakios load 仍失败：假设①（header 世代）降级，转下节变量序 |
| 约 55–65 s | `ONYX-V7-KOFF0` | load 成功、kernel_offset=0：/chosen 已写、env 导入异常 |
| 约 70–80 s | `ONYX-V7-IOFF0` | initrd_offset=0（同上） |
| 约 85–95 s | `ONYX-V7-DOFF0` | dtb_offset=0（同上） |
| 约 100–110 s | `ONYX-V7-PREVBL-EMPTY-OR-0` | offsets 已导入、prevbl 单独缺失：patch U-Boot 导出 ramdisk 地址 |
| 约 115–125 s | `ONYX-V7-BOOTI-RETURNED` | 四重全过、booti 返回：查 LMB/reserved 重叠 |
| >150 s 不 reset / 行数暴增持续滚动 | booti 已跳内核 | 内核运行或挂死，转内核阶段；手动重启恢复 |
| 无 logo / 远小于 40 s 回落 | v1 链新现象 | ABL 对 v1+未压缩组合处理不同（如拒载），记录时序原文，不重试同哈希 |

小字行数辅助判读：很多行+约 40 秒 reset =
U-Boot 日志+LOAD-FAIL（同 V6）；行数明显
变多且时长进更高档 = load 已过、卡点后移；
持续滚动不停 = 内核日志。颜色：本版未加
ANSI 染色（保持基线），颜色变化若出现属
U-Boot/内核自身输出，记录即可。

## 若 V7 仍 LOAD-FAIL：下一变量序

HakiOS 原链是 v1+gzip+拼接小 DTB（U-Boot
自有 8,544 B），V7 是 v1+未压缩+原厂大 DTB，
仍差两个变量。排序：

1. **V8 gzip**：kernel 段改 gzip(U-Boot)+原厂
   DTB 拼接，其余不变。理由：最接近已述成立
   的原链；ABL 解压路径可能正是写
   initrd-start 的那条。注意原链当年失败是
   解压后 ARM64 头 text_offset 下溢，现
   U-Boot 本体已修 0，gzip 内装的是修复版，
   不重蹈（源码+主机实测）。
2. **V9 小 DTB**：拼接段换回 U-Boot 自有小
   DTB（8,544 B），其余同 V8。理由：原厂大
   DTB 段含两棵拼接 FDT，ABL 选树/合并行为
   未知，可能影响 /chosen 生成；但换小 DTB
   同时动 U-Boot 入口 FDT 来源，排在 gzip 后。
3. **绕开 /chosen（载体或源码）**：HKUB 拼进
   kernel 段尾、fastboot stage，或 patch
   U-Boot 按 magic 扫描内存找 HKUB/导出
   ramdisk 地址。确定性最高但改动最大
   （载体或重编译），前两步排除后再上；
   一旦重编译，与下节 USB 串口候选合并一版。

## 日志捕获路径核查（不改 V7 基线，候选变量）

主机侧核查本构建 config
（`backups/uboot-mainline-2026-12-26/build/out/.config`）
与 onyx DTS，证据等级：config/源码依据，
均未 onyx 真机验证。

- **USB 串口控制台（ACM）**：当前
  `CONFIG_USB_FUNCTION_ACM` **未开**，故本
  构建无 usbtty，env 改 stdout 也无此设备。
  底座在：DM_USB_GADGET、USB_DWC3_GADGET、
  USB_FUNCTION_FASTBOOT/MASS_STORAGE 已开，
  DTS dwc3@a600000 dr_mode=peripheral、
  maximum-speed=high-speed，PHY
  QUSB2/eUSB2 已编。候选做法：重编译开
  USB_FUNCTION_ACM（Kconfig 明言可作 stdio
  设备、兼容 Windows cdc-acm），bootcmd 里
  stdout/stderr 加 usbtty，电脑端串口捕获
  全日志——最彻底解决拍不清字。风险：DTS
  无 phys 属性、PHY/role 初始化是否靠 ABL
  遗留状态，未知；属 config+env 双改，单独
  一版候选变量，建议与第 3 步重编译合并。
- **字体放大**：已是最大档
  `CONFIG_VIDEO_FONT_16X32=y`（4x6/8x16/
  SUN12X22 均关），1280×2772 下约 80 列×86
  行，故字小。源码未见 font scale 类配置
  （drivers/video/Kconfig、video_console.h
  无 scale 项，主机检索）；CONSOLE_TRUETYPE
  未开，开它需带字体文件、改动大。不推荐。
- **BMP 大字**：`CONFIG_CMD_BMP=y`、
  VIDEO_BMP_RLE8=y，`bmp display` 可画
  预渲染大字图；但 BMP 须先载入内存
  （HKUB 加条目或拼段），属载体改动，
  且每标记一张图维护成本高。列为备选，
  优先级低于 USB 串口。
- **ANSI 染色（env 级）**：`CONFIG_VIDEO_ANSI=y`，
  下一版 bootcmd 可给标记行加 ESC 颜色码，
  用户只报颜色即可分档，与时长双编码；
  改动最小，建议 V8 起呈现层带上（V7
  已冻结不回改）。

研究包攒批带本篇（镜像本体不入包，沿既有
排除口径）。
