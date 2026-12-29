# 小米平板 8（yupei）Arch 仓评估 — KoryoSony/arch-xiaomi-pad8

日期：2026-12-29。来源：https://github.com/KoryoSony/arch-xiaomi-pad8 （master 623f982，156 文件约 1.1 MB，浅克隆全文核：README、docs/PORTING.md 40 条 bring-up 教训、build/flash/mkimages/check-kmi 脚本、kernel fragment、initramfs/init、tools、rootfs overlay 服务）。
定位：ACK GKI 6.6 路线（与 Denverzzq 主线 7.4 路线互补），同 SoC SM8735、Adreno 825、WCN7750。证据等级：A=代码可核，B=作者实机自述（细节具体、多处与 onyx 实测互印），C=推断。

## 结论先行

这是目前与 onyx 内核路线最接近的同 SoC 成品：GKI 6.6 + 原厂 vendor 模块 + 原厂 DTB，桌面全通（GNOME/GPU/WiFi/蓝牙/触控/音频/传感器，README 表，B 级）。对 onyx 价值分三层：USB 角色机制（解释力有限，见下）、常驻形态纪律（vbmeta/槽位/ramdisk 格式，三条与 onyx 实测互印）、桌面期配方库（GPU/WiFi/蓝牙/音频/触控，L0 之后用）。不可照搬：刷 userdata 清安卓、刷 boot/init_boot/vbmeta、依赖原厂 vendor 模块与 super 内容——与 onyx 共存目标和逐步授权纪律冲突。

## USB 单列（对枚举卡点的解释力）

- 机制（A，initramfs/init 与 usb-gadget/usb-role 脚本原文）：vendor dwc3-msm 只在 device mode 建 UDC，角色正常来自 ADSP 上 pmic_glink/UCSI 的 USB-C 角色报告；他们强制写 `/sys/devices/platform/soc/*.ssusb/mode=peripheral` 与 usb_role role=device，轮询等 UDC 出现（100×0.2s），再 configfs 建 NCM gadget 绑 UDC。initramfs 阶段即起 USB telnet shell（172.16.42.1），bring-up 全程靠它。
- 与 onyx 的关系：onyx 走主线 glue（qcom,snps-dwc3，dr_mode peripheral 已定），UDC 已注册（V36 大字页驱动全绑、STATE DEFAULT），卡点在 EP0 应答/事件环，不是角色未定、不是 UDC 未建。ADSP 角色依赖是 vendor wrapper 的行为，主线 glue 不经 pmic_glink 决定建 UDC。**结论：此机制不解释 onyx 当前卡点**，不改变 V42 直发；但它证明同 SoC 上 vendor 路线 USB device mode 完整可通，若主线路线长期不通，dwc3-msm + 原厂模块是保底备选（代价见不可照搬）。
- 附带可借：USB shell 先行、等 UDC 轮询、NCM 固定地址的 initramfs 调试形态，与我们 ACM 首读阶梯同构，可作枚举通后自动化形态参考（A）。

## 启动链与常驻纪律（三条互印）

1. vbmeta 关校验被拒（B）：OS4 ABL 在 vbmeta verification disabled 时拒 boot 镜像，报错与 onyx flags=3 实测同文；解锁状态下原厂 vbmeta 接受未签名镜像。互印 onyx 结论：flags=3 禁区、保持原厂 vbmeta。注：其 flash.sh 仍刷原厂 vbmeta 本体（非改 flags），onyx 不需要也不应刷。
2. fastboot boot 忽略 ramdisk（B）：ABL 恒取 init_boot 分区 ramdisk，RAM 启动只换内核。他们 --test 因此只能验内核。我们 U-Boot 容器路线绕开了这条（initrd 在容器内），是现有方案的实际优势；若将来走 ABL 直启常驻，init_boot 必须自有、且 recovery 的 /init 会被顶掉（教训 7，B）。
3. 槽位 7 次尝试（B）：ABL 每槽 7 次尝试，不标记成功则 slot-unbootable、停 fastboot；他们每 boot 跑 qbootctl -m 标记。onyx 常驻形态必须内建 boot-success 标记服务；RAM-only 调试期不触发（不写槽元数据），但 31 日上机后若见 slot-unbootable 先查此项。B 槽当前不可用未定性，标记只对当前槽。
4. ramdisk 压缩格式（B）：vendor ramdisk 为 lz4-legacy，自有段必须同格式，gzip 段被静默跳过。onyx 若拼 vendor ramdisk 须遵守；当前容器路线不涉及。
5. 模块加载序（A/B）：modules.load 非依赖序，须按 modules.dep 闭包深先加载 + softdep + cmdline 参数 + 跳 blocklist，否则 UFS 不 probe 卡 logo。走 vendor 模块路线时的硬配方。

## KMI 纪律对照

他们：MODVERSIONS CRC 全等，check-kmi.py 读全部原厂 .ko 的 __versions 与 Module.symvers 比对，不等停构建；fragment 只开布局中性项（DEVTMPFS/FHANDLE/tmpfs ACL/AUTOFS/AF_ALG），明确不开 USER_NS/SYSVIPC/POSIX_MQUEUE/NF_TABLES/VT 等改布局项（A，fragment 原文）。852 个模块全过（B）。
对照 onyx：我们 (a) 保留表定版同理——签名/KMI 残余未验是三道门之一。他们的 fragment 清单可直接作 onyx systemd 化时的布局中性白名单起点；check-kmi.py 的做法（构建门禁而非事后查）值得借为纪律。差异：我们目标 NixOS 自有内核不依赖原厂模块长期共存，KMI 约束是过渡期而非终态。

## 桌面期配方库（L0 之后，B 级为主）

- GPU：Adreno 825 KGSL chip id 0x44030000，与 onyx 已知一致；Mesa main Turnip KGSL 后端 + Zink，freedreno_devices.py 加 825 条目（4 CCU/2 slices，GMEM 2432 KiB），575fps 像素校验（B）。与我们 Mesa M0 A 方案（26.3.3+825 补丁）互印，KGSL 后端是 msm DRM 之外的现成通路。
- WiFi WCN7750：icnss2 启 WPSS（非 remoteproc 直启）、qca_cld3_wcn7750、MAC 从 persist wlan_mac.bin、WCNSS_qcom_cfg.ini 依赖、失败 probe 后 rmmod 会崩内核（B）。onyx 同无线芯片，配方可移植性高。
- 蓝牙 WCN7750 Orne：btattach + hci_qca 补丁（qca_soc=wcn7850 借协议、bdaddr 注入、关 IBS/memdump）、固件 orn*10 命名链接、UART runtime suspend 坑（A/B，kernel/patches 两件可核）。与 onyx 蓝牙方案（bt_tuna）对照。
- 显示：双 DSI+DSC 须双 plane 分半 scanout，单 plane underrun；mutter 三补丁（split plane/8bpc/背光曲线）在仓可核（A）。onyx 面板单屏 1280x2772 DSC，形态不同，underrun 判读方法可借。
- 触控 THP：NT36532 原始电容帧自解码（yupei-touchd，ioctl 协议全记录，A）。onyx NT38771 SPI/THP 同族，协议对照价值高。
- 音频：ADSP audio PD 须 pd-mapper + adsprpcd audiopd 先行，AudioReach 全栈自建（B）。onyx WCD9378 路线不同，PD 启动顺序可借。
- 电池安全：MCA 驱动只发 critical 信号无人执行曾放电至 2.5V，自建 battery-guard 3.3V 关机（B）。onyx battery-guard 未标定不接线，此为前车之鉴：常驻前必须有低电保护执行者。
- 功耗：GKI 默认 performance governor + sleep_disabled 待机 1.3A，搬原厂 post_boot 调优脚本降至灭屏 40mA（B）。

## 仓库结构与脚本评估

- build.sh/config.sh/flash.sh/restore-android.sh：构建-刷写-恢复闭环，flash 当前槽 boot/init_boot/vbmeta/userdata（清安卓）。纪律可借（恢复脚本与刷写同仓、--test 先行），动作不可借。
- tools/mkimages.sh、probe-init.sh/mkimages-probe.sh/run-probe.sh：无屏定位 hang 的 reboot-loop checkpoint 探针，与我们彩带/大字页同思路（A）。
- tools/check-kmi.py、extract-stock.sh、sparse-split.py：KMI 门禁、原厂件提取、sparse 切分（A）。
- initramfs/init：模块闭包加载、USB shell、trace/dmesg 落盘 recorder、switch_root（A）。形态可借，内容绑定 vendor 模块。
- kernel/build-kernel.sh：stub 缺失路径（hwid/mca 符号链接）使 gki_defconfig 可配（A）。MiCode 源码不完整、KGSL 无源码、vendor 模块不可重建（B）——onyx 同样面对，印证自有内核路线必要性。
- rootfs overlay：systemd 服务群（usb-role/gadget、boot-success、battery-guard、dsp/pd-mapper、wifi/bluetooth/touchd/power-tuning）为桌面期服务清单模板（A）。

## 不可照搬项

刷 userdata 清安卓（与共存目标冲突）、刷 boot/init_boot/vbmeta（写分区须逐步授权且形态不同）、依赖原厂 vendor 模块+super 内容拷贝（KMI 锁死、闭源不可重建、与 NixOS 自有闭包冲突）、TWRP 顶替类操作、persist 改写类（他们只读+overlay，纪律可借动作不借）。全部结论封顶同 SoC 参考，不升格 onyx 验证；不改变 31 日直发 V42。
