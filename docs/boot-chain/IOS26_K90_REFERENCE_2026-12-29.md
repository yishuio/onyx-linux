# iOS26 onyx / K90 HackiOS 参考评估（2026-12-29）

来源：酷安帖 https://www.coolapk1s.com/feed/75832031 （正文链接
https://github.com/CPAht/onyx-ios26 ，已打开正文与正文链接；K90 仓
https://github.com/iola1999/hackios-redmi-k90-annibale 亦已打开）。
onyx-ios26 已 shallow 克隆只读到 `research/onyx-ios26/`（HEAD 6d62c342，
31 commits），未运行其任何脚本。零真机。

## 定性：哪条线

- 帖子标签 #UniXNU# #Hackios#，实际主体是 **HackiOS 线**：XNU
  12377.121.6 + 未修改 iOS 26.6.2 (23G90) 用户态。UniXNU 只贡献
  NativeMetal GPU 驱动上游（本地分支 onyx-a825-ios26），不是启动主体。
- onyx 版主线按 **K90 v0.3.9 全源码逆向 / GP GPU 路线**推进；
  K90（annibale，SM8750/Adreno 830）是主要参考实现，656 commits、
  28 releases、双系统持久化已完成。
- 指纹解锁跑通的是 **K90**（v0.3.6，QFS4008 超声波，Touch ID
  桥接，Qualcomm TrustZone `fingerpr_ann` 匹配，无 SEP 硬件隔离，
  只护 UI 不护离线数据）。onyx 指纹（Goodix 短焦）仅 B5 ABI 对齐 +
  QTEE UID 122 / `gfonyx` 取证，`mesa_onyx=1` 臂 0 字节未验收。
  帖子标题把 K90 成果与 onyx 进度并列，易误读，须分开记。

## 做到什么程度（证据等级）

onyx-ios26（作者自述 + 仓内日志结论，B 级公开仓可核、未独立复现）：

- 真机 RAM-only `fastboot boot` 进 iOS 26：SpringBoard、桌面、
  BootUI 退出、Metal 分配执行、触摸上报；diag35/diag36g PASS。
- 未验收：第三方 App、持久启动、无线、音频、基带、相机、传感器；
  B2/B3 无运行态验收，B4/B5/B7 合并臂 0 字节。
- 分区 darwin 16GiB/darwin_var 240GiB/darwin_nvram 32MiB 已建，
  双系统部署仍只 RAM-only 验证；B 槽持久启动与开机菜单未完成。
- 历史手册（docs/plan/uboot-boot-shell.md，2026-12-17）记录另一台
  onyx 上 b 槽刷入 HakiOS + vbmeta 关校验 + set_active b 的永久部署
  与回退——与我们 B 槽当前不可用/未定性、flags=3 禁区、RAM-only
  边界冲突，只作形态参考，不照搬。

K90（B 级，release + 多家媒体转述）：双系统开机菜单、120Hz、
指纹、5G/VoNR、WiFi/蓝牙、相机、传感器基本齐；App Store/FairPlay
不支持，单机 256GB 全测，1TB 部分不能启动。

## 对 ONYX NixOS 可借鉴点

### 启动链（形态可借，实现自研）

- 同族打包：Android boot v1 + gzip 载荷 + 尾追加 DTB，RAM-only
  一步启动；与我们 header v1 + gzip(U-Boot) + HKUB 同构，互为印证。
- 两条入口并存：Mu-Silicium UEFI（onyxPkg）+ xnuloader，或
  U-Boot 壳（hakios.patch + EFI_QCOM_USB_DEVICE）绕 K90 FD 不兼容。
  印证我们「U-Boot 先行、UEFI 接口为最终形态」判读。
- 容器终止符须完整 24 字节全 0 且正好结束在声明 body 末尾、
  条目按自身长度补齐 16 字节——自有容器设计时对照自查。
- hypervisor watchdog：loader 武装虚拟看门狗，内核须周期喂狗
  （hv_wdt_pet=1，每 10s smc）。我们 Linux 侧若长驻无响应重启，
  先查此机制，不要误判 panic。Gunyah 看门狗上限约 32s 与
  android-mainline-port 纪律同向。
- 槽位 retry 语义：非 Android 系统不 markBootSuccessful，
  retry 递减归零 flip 回 a 槽——常驻双系统设计必须处理。

### USB 枚举（最有价值）

- **onyx 上 DWC3 gadget 枚举已被 XNU 侧实证**：U-Boot 壳手册记录
  XNU 接管后 USB 枚举为 XiaoMi Webcam 0x5471 并持续 120s；
  当前主线 USBCDC 调试串口 + SXNU1 控制通道可用
  （qcom-usb-debug=1 / qcom-usb-control=1），usbmux/原生设备模式未做。
  说明 SM8735 DWC3 + PHY + repeater 硬件链在固件/UEFI 初始化后
  能枚举，我们卡点在 Linux 侧初始化/投票，不在硬件本身。
- 差异点：他们经 Mu UEFI 或 U-Boot EFI_QCOM_USB_DEVICE 先初始化
  USB 再交 XNU；我们 U-Boot 阶段不碰 USB、Linux 冷启动 DWC3。
  若 V42–V46 仍未知，候选新变量：让 U-Boot 先拉起 USB gadget
  再 booti 交接（固件遗留状态对照），或对照其 UEFI USB 初始化
  顺序补 Linux 侧时钟/电源步序。只作判读候选，不改直发 V42。
- 其 usbcdc 补丁只做控制通道泵（poll 无调用方修复），不含
  DWC3 时钟/repeater 初始化序列；仓内无 gcc USB CBCR/RCG 序列
  可抄。时钟电源初始化顺序仍靠我们 V42–V45 原文链。

### 指纹/器件（远期）

- K90 指纹路径：iOS Touch ID 框架 → libBKDM1 + /arm-io/mesa →
  Qualcomm TrustZone TA 匹配。onyx Goodix 短焦 + QTEE UID 122
  取证可作我们远期 libfprint/TA 阶段的器件真值线索，L0 不涉及。
- 器件真值已离线落地：AW8697（iOS 侧 I2C NACK，Android 5-005a
  正常，待供电取证）、NT38771 触摸上报、BT UART GPIO40–43、
  WCN7750 未移植（ath12k 不支持，与我们判断一致）、背光量程
  0x0f–0x3fff。远期器件阶段可对照其 docs/analysis 真值表，
  逐项按 live 原文复核，不直接采信。
- GPU：Adreno 825 A8XX 描述符、16KB 页与 4KB BO 对齐冲突、
  GMU 固件别名——Mesa M0 后图形阶段对照，证据为作者日志级。

### 纪律

- diagN 单变量 + 日志判据 + check_capture 零容忍项，与我们
  V 版纪律同构；外部 API 只读分析 + 本地改，落盘 docs/external-api。
- 不分发 IPSW/固件/成品镜像，只放脚本补丁日志校验——与我们
  firmware 不分发纪律一致。

## 结论

能借鉴，且 USB 一条是真新增量：同机 DWC3 枚举在 XNU/UEFI 链
已通，卡点定位更确信在 Linux 初始化面；U-Boot 先拉 USB 交接
列为 V42–V46 后的候选变量。其余为形态与远期器件真值参考。
不改变 31 日直发 V42 顺序，不照搬 B 槽刷入/vbmeta 关校验。
