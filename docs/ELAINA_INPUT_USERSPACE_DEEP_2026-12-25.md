# 伊蕾娜补线结论落盘：输入用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。触控 L0 OUT、L1 预备不变，不改 UKI v4 绑定、不阻塞真机三步。本文与既有触控、显示/触控、图形用户态深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）输入用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 793 条目版为基准核对；只核查、未提交任何东西。已补传感器、电源用户态深查两线，与相机用户态维持三线并行。

## 1. 结论先行

- 【已验证（转达）】libinput 触摸板有 pinch/swipe/hold 与掌拒，触摸屏不做手势透传，边缘手势归合成器。
- 【已验证（转达）】掌拒靠固件 `MT_TOOL_PALM`、压力与尺寸信号，握持误触无用户态兜底。
- 【推断（转达）】输入用户态与 SoC 无关，风险在 IC 驱动与坐标矩阵；IC 转达侧【查不到】（本地已定，见本地对照）。
- 【推断（转达）】Phosh/phoc 为基线，中文输入走 Plasma 路线，GNOME 移动分支滞后于 fork。
- 【已验证（转达）】480 采样、2560 瞬时 ≠ 报点率；【推断（转达）】不作硬指标。
- 【查不到（转达）】IC、总线、GPIO、固件、palm 面积/压力、边缘、笔。
- 本地对照：触控本地已定 **NT38771 SPI + Xiaomi THP**（QUPv3 SE4 GPI-only、19.2 MHz、18×39 dtbo 证实），不得称 IC 未知；flashless 双供 tm/csot 选名只看 GPIO27、电平一采即定，strap 未知、禁止试错。主线无 NT38771/THP 驱动，93 件闭包已备、运行时零验证，L0 OUT/L1 预备不变。转达「IC 查不到」不覆盖本地定版。

## 2. libinput

- 【已验证（转达）】Type B slot、tracking -1 语义；【推断（转达）】最小 XY、伪造压力会误导上层。
- 【已验证（转达）】DIRECT vs POINTER 分类错则全错。
- 【已验证（转达）】触摸板手势在 libinput，触摸屏 tap 不在。
- 【已验证（转达）】掌拒 PALM、压力、尺寸、边缘、DWT、stylus 仲裁靠硬件信号。
- 【推断（转达）】链路分工：固件 → 驱动忠实上报 → libinput → 合成器过滤。
- 【已验证（转达）】stylus 通路完整；【推断（转达）】报普通触点时 tilt 丢失、无法补。
- 【已验证（转达）】OnePlus 6 Works、8T 补丁、Pad 6 close 先例；upstream stylus 掌拒【查不到】。
- 【推断（转达）】每代触控协议不兼容，onyx 按新写/大改预算。
- 本地对照：本地 NT38771 经 THP 上报的 evdev 契约（slot、palm、压力/尺寸字段）未采集，SE4 GPI-only 写 FIFO 与固件冲突、未上时钟触碰复位整机，FIFO 兜底须逐 SE 核 bAllowFifo、不得默认全 SE 可兜底。转达分工只登记，触控驱动未立项、L1 预备不变。

## 3. 手势与键盘

- 【已验证（转达）】Phosh 底滑 overview、顶滑设置、长按键盘；左右返回【查不到】。
- 【已验证（转达）】Plasma drawer 导航，KWin effect 触边不可调、须实测。
- 【已验证（转达）】GNOME 2D 手势好但移动分支滞后。
- 【源码依据（转达）】phoc 支持 text-input v3 + input-method v2 + virtual-keyboard v1，KWin 无 vk fake，mutter 无 im2/vk 走 IBus，v4【查不到】。
- 【已验证（转达）】squeekboard 预测为 TODO，Stevia preedit 中文【查不到】；【推断（转达）】fcitx 须验证。
- 【已验证（转达）】plasma-keyboard 带 libpinyin CJK；【源码依据（转达）】打包须核对。
- 【已验证（转达）】蓝牙 HID 通用；【推断（转达）】风险在控制器、锁屏 PIN，物理键盘抑制 OSK。
- 【已验证（转达）】IIO → iio-sensor-proxy → transform，hwdb 矩阵，xinput 无效；Duo 社区方案非保证。
- 本地对照：本地合成器/键盘未定版（图形线推断 phoc/Phosh 首选、KWin 二合一），中文输入路线只登记；传感器 SSC 链 H-PD-2 BLOCKED、proxy 四类（accel/ALS/proximity/compass）gyro 无 D-Bus，transform 链断点在本地未验。指纹排除不立项，锁屏 PIN 路线不变。

## 4. 迁移与验收

- 【查不到（转达）】IC 可靠记录；【源码依据（转达）】MiCode/PixelOS 分支节点未命中（转达侧未读本地样本，本地 NT38771 定版优先）。
- 【推断（转达）】双面板触控随供应商变体分组，sysfs 记录契约。
- 【已验证（转达）】Wet Touch 标注层级未公开，边缘握持【查不到】，口袋模式不迁移。
- 【推断（转达）】边缘仲裁：固件 → 合成器 → 控件避边，只丢起始误杀。
- 【已验证（转达）】120 刷新、480 采样、2560 瞬时；【推断（转达）】验收中位/p95 ≥120、平滑，480 只观察。
- 【推断（转达）】验收链 evdev → libinput 旋转矩阵 → 手势边缘 → 键盘中文，失败查原始事件。
- 【推断（转达）】非目标：Wet Touch、2560、口袋双击、480 硬指标、笔、指纹、DDIC。
- 明确查不到（转达）：IC 总线固件变体、palm 边缘笔、Phosh 返回、中文 v4、stylus 掌拒。下一步 MiCode 节点、PixelOS 条目。栈现成，成败在 evdev 契约与边缘信号。
- 本地对照：本地面板已闭合 `mdss_dsi_o10u_42_02_0a_dsc_vid`/`panel_id=1`、42 变体不硬编码，选供 ABL cmdline 决定、找不到不回退；tm/csot 待 GPIO27 一采。验收链只登记不定版，显示不作探针判据、触控 L0 OUT 不变。
- 来源（转达，未本地复核原文）：wayland.freedesktop.org libinput gestures/palm-detection、mi.com POCO F7 规格、docs.kernel.org multi-touch-protocol、lwn.net、phosh.mobi、github.com/KDE/plasma-keyboard、manpages.debian.org phosh-osk-stub、github.com/MiCode/kernel_devicetree、github.com/PixelOS-Devices/android_device_xiaomi_onyx、mi.com FAQ。
