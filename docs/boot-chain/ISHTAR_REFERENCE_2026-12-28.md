# 小米 13 Ultra（ishtar）主线 Linux 对 ONYX 的参考评估（2026-12-28）

只读评估，零真机。来源：酷安帖（feed/75780561，作者自述）、`lesser-panda/ishtar-kernel` 与 `lesser-panda/ishtar-packages` 公开仓（GitHub 连接器读 README/series/补丁原文，HEAD 86dac308）、lore 上游 ishtar DTS 系列（2026-12-04）。

## 证据口径先行：帖子与仓库不一致

- 帖子称：U-Boot 刷入 recovery_a 双启动、面板触屏 120Hz、WiFi/蓝牙、s2idle、USB 3.2 DP 4K60 + 3440×1440@100、外接屏下 OTG 5Gbps；未适配 modem/相机。
- 仓库 README（较新口径）称：**Early，RAM 启动（fastboot boot）单机验证，尚未安装到存储**；无相机/modem/NFC/指纹。ishtar-packages 亦称安装路径（bootloader 集成、分区）未完成、不要装。
- 结论：recovery_a 常驻与 s2idle 细节在公开仓无对应实现可核，按作者自述级处理；可核的是 17 个补丁的补丁系列本身。

## 它是什么

- ishtar = SM8550（8 Gen 2）。主线 v7.4 + 17 补丁，多数源自小米 13（fuxi）主线移植（ilovecnxx），本项目补 ishtar DTS、面板、pm8008、battmgr 等。
- 上游地基已厚：lore DTS 系列证明仅加 DTS、驱动全用上游现成的，UFS、pmic_glink USB-C 双角色、按键、ADSP、GPU、WCN7850 WiFi/蓝牙、bootloader framebuffer 即可工作。补丁系列是在此之上补面板/触控/音频/DP 细节。
- 固件不分发：ADSP/GPU 签名固件留在手机运行时取用；蓝牙地址运行时设置。这一纪律与我们一致。

## 重点四件

### 1. U-Boot 刷 recovery_a 双启动
公开仓无 U-Boot 源码/镜像/刷写说明；ishtar-config 提到「U-Boot boot menu 与已装内核同步（kernel-install 插件）」与内核测试「下次启动一次、失败回默认」机制，但安装路径自称未完成。对 ONYX：形态可参考（recovery 分区放启动器、菜单、一次试启动回退），实现不可借；且 onyx 是 Android 16 boot 拆分 + 官改 vbmeta flags=1，recovery_a 是否存在/可刷/AVB 如何处理均未核，刷分区属真机不可逆、须单独授权，不因先例成立。

### 2. SM8550 主线成熟度 vs SM8735
差距是代际性的：SM8550 有完整主线 SoC 支持（gcc/dwc3/qmpphy/pmic_glink/ath12k/msm DRM），ishtar 只需板级 DTS + 少量修复；SM8735 主线基本空白，我们走 ACK 6.6 + 自写 gcc provider 逐环打通。ishtar 的「基本完美当小主机」不可外推到 onyx 时间线；可借的是方法：补丁按子系统分组、标注来源、真机验证后才进主仓、测试内核一次试启动——与我们单变量/判读纪律同构。

### 3. USB/DP 与修的 bug（与当前卡点最相关）
- DP alt mode 本体靠上游 pmic_glink_altmode + qmp combo phy + msm DP，补丁 0005 修的是 DSI command mode 与 DP 共存：command mode encoder disable 时 DSC/CTL 残留导致 DP underflow/黑屏、CTL/LM 色彩管理切换黑屏、DP 音频 suspend 后冻结。属显示管线 bug，非 USB 枚举。
- **补丁 0011 eUSB2 repeater**：fuxi 原厂 host 模式 tuning 序列（param-override-seq-host）写死进驱动，注释明说主线默认使 USB2 host 不可靠（EPROTO、setup address 无响应、uas reset）；并保存/恢复 init tune 值。这与我们 repeater param-override-seq 逐字带入是同一机制、不同模式（它 host、我们 peripheral）——佐证「原厂 seq 必须生效、默认值不够」，但不给 peripheral 枚举的新答案。
- **补丁 0012 USB GDSC retention**：usb30_prim/usb3_phy GDSC pwrsts OFF_ON→RET_ON，使 USB host 在 system suspend 后存活。对我们：GDSC 已实测 ALREADY-ON，当前卡点不在 retention；远期 s2idle/投票撤回判读时可对照「GDSC 关断策略影响 USB 存活」这一类机制。
- 无 dwc3 gadget 枚举修复补丁——它的 USB 从上游地基就是通的，帮不上 V42 枚举卡点。

### 4. 面板/触控/WiFi/蓝牙/s2idle 来源
- 面板：补丁 0004 自有 DSC AMOLED panel 驱动（fuxi+ishtar）；触控：0006 ST FTM5 驱动。onyx 面板 CSOT、触控 NT38771，不同器件，代码不可借，只证明「面板+触控需自写驱动」是主线常态。
- WiFi：ath12k WCN7850 上游驱动 + 0008 rfkill quirk；蓝牙：上游 + 0009 地址跨电源周期保持。onyx WCN7750 集成式，无对应上游支持，借不了。
- s2idle：仓内可核的只有 USB wakeup 源 DT（dock 键盘唤醒）、GDSC retention、DP 音频恢复等碎片；无 suspend 专项补丁，帖子「可睡眠唤醒」按自述级。onyx L0 范围本就不含 suspend。

## 与 ONYX 路线差异小结

| 面 | ishtar | onyx |
|---|---|---|
| SoC 主线 | SM8550 完整 | SM8735 空白，走 ACK 6.6 |
| 启动 | 自述 U-Boot@recovery_a；仓内 RAM 启动 | U-Boot 容器 RAM-only 已实证，常驻未定 |
| USB | 上游即通，补 tuning/retention | gadget 枚举未通，卡 repeater/GDSC/RCG 投票链 |
| 显示 | msm DRM + 自写 panel，DP 4K60 | fbcon，GPU/DP 未入 L0 |
| 系统 | Fedora RPM + dnf 仓 | NixOS，generation 回滚 |

## 分级结论

- **现在可借**：无直接代码；0011 佐证原厂 repeater seq 必须生效（已在做），0012 提示 GDSC 关断策略一类机制（远期判读对照）。
- **远期可借**：补丁系列组织与真机验证门禁、测试内核一次试启动回退、固件不分发运行时取用、recovery 分区启动器形态（须先核 onyx 分区/AVB）。
- **不可借**：全部驱动代码（SoC/器件不同）、DP/面板/触控/WiFi 实现、recovery_a 刷写路径照搬。
- 不改变当前主线：直发 V42，备选 V43/V44。
