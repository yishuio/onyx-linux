# HakiOS onyx 公开研究（2026-12-26）

> 只读公开源码/文档，未运行、未构建其代码，未碰设备。
> 来源：github.com/defixoff/hakios-onyx-16.5、defixoff/hakios-onyx、
> oosexgang/hakios-uefi（2026-12-26 抓取）。
> 关键文件 SHA256：tools/mkubootimg.py
> `067dd4c5f8c6f28b51ee2c9bf32b01b0cfaff9336065febd86ae4870014a51dc`；
> hakios-uefi/u-boot/pack.py
> `645b4d028966c6860ff8fc86fb9dd377f45275a1881bb3782db560ebd16c9754`；
> devices/onyx/README.md
> `05c357c6677f13b4b6168b59135ea455b5eec1a3e0fe02d2858d7fd2bac0ff0a`。

## 1. 启动链（源码依据）

- ABL `fastboot boot` RAM-only 启动 Android boot image，**header_version=1**
  （tools/mkubootimg.py:114；hakios-uefi pack.py 同为 v1、page 2048、
  base 0x10000000）。
- **kernel 段 = `gzip(u-boot.bin)` + 拼接手机 Android DTB**，原文注释：
  "what ABL expects, as for Silicium's image"（mkubootimg.py:7,109）。
  U-Boot 带 arm64 Linux image header（`ARM\x64` magic 校验，:80）。
- ramdisk 段 = 自有 "HKUB" 容器，内含 xnuloader 的 `loader.efi`
  （UEFI 应用）+ XNUP payload（XNU 内核+root.apfs）。
- 链：ABL → U-Boot（EFI 环境/控制台/USB fastboot 传输）→ loader.efi
  → XNU 8796 → launchd/backboardd/SpringBoard。UEFI 在这里是
  U-Boot 提供的 EFI 运行时，不是 Mu-Silicium EDK2 FD；hakios-uefi
  仓库明说尚无 device profile，onyx profile 在设备仓。
- 与 #2236 gzip 问题的关系：**直接相关但不闭合**。若其真机声称
  为真，onyx ABL 接受 gzip 压缩 kernel 段 + appended DTB，
  Mu-Silicium onyx.toml `kernel_compression="gzip"`+`append_dtb=true`
  与之一致，本地"须 none"的第三方 fork 口径存疑。但差异：
  载荷是 U-Boot 而非 EDK2 FD、header v1 而非 v4、DTB 为其
  prebuilt/device-tree.dtb（845,864 B）而非运行时 FDT。
  不能据此断言 Mu 镜像可启动。

## 2. 真机声称证据强度：自述级，未独立核实

- devices/onyx/README 称 verified on live hardware
  （2026-12-06 v17；仓首页称 2026-12-17 v58–v59），给出大量
  具体数值（FPS、IRQ 计数、延迟）。
- 仓内未见原始串口/fastboot 日志、视频链接；公开搜索未见第三方
  佐证（7 stars/2 forks，2026-12-25 更新）。
- 代码完整度高（驱动、U-Boot DTS、打包工具齐全，细节自洽），
  提高可信度，但数值与"verified"均为作者自述，证据等级：
  源码依据 + 自述，未达可核实真机证据。

## 3. 对 ONYX-LINUX 可用信息（引用须标来源、本地复核）

- ABL 约束线索：gzip kernel + appended DTB + header v1 被声称
  接受（见上，与本地 v4/none 口径冲突，待真机证据裁决）。
- SoC 地址图 soc.args（IPA/GSI/IPCC/AOSS/RSC/SMMU/cmd_db/
  MPSS/SMEM/IMEM 等，称提取自 DT）；U-Boot DTS
  sm8735-onyx.dts；compatible `qcom,tuna*` 与本地 tuna 口径一致。
- 触控：NT38771 QUPv3 SE4 SPI、THP 18×39、**CSOT 固件**、
  TE/GPIO78——与本地 tm/csot 待 GPIO27 一采相关，提示至少
  存在 CSOT 样本，不证明本机为 CSOT。
- GPU：Adreno 825 gen8_6_0、chip ID 0x44030000、1150 MHz、
  gen80600_gmu.bin 等固件清单，与本地一致。
- 按键：PMK8550 PON + PMXR2230 GPIO6、SPMI arbiter v7。
- 不可信/不可直接用：全部性能数值、"0 panic/fault"、
  iOS 用户态声称；其驱动为 XNU 专用，不可移植 Linux；
  prebuilt DTB 来源不明，不得当运行时 DT。

## 4. 是否回复 #2236 提及

不建议。维护者已关闭并要求真机日志、不用 AI 写消息；
HakiOS 为第三方自述、无日志，提及不满足其证据标准，
反而可能损害信誉。等有自有真机证据再回复。

## 结论

HakiOS 是目前公开侧最接近"onyx RAM-only 非 Android 启动"的
项目，启动链设计与 Mu-Silicium gzip 口径方向一致，值得跟踪
与交叉核对地址/触控/GPU 数据；真机声称仍为自述级，
不改变探针 NO-GO、产物 UNVERIFIED 禁刷。
