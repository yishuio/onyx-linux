# V10 可观测版构建（2026-12-26）

> 主机侧构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认。
> 三禁不变：原镜像/V0–V9 不重试、不切 B 槽、不进
> fastbootd；vbmeta flags=3 禁区不变。目标始终
> NixOS，hakios 仅借启动入口解包命令名。
> 输入：V9 上机实证——19:44:49 发送 OKAY，照片
> 绿色 Loading Ramdisk/Device Tree、最后一行
> `Starting kernel ...`，无 overlaps；用户报告
> 已过 120 s 卡在该屏，无横幅/滚动。

## V9 卡死分析：真挂 vs 活着没显示

已成立（真机实测+照片）：booti 交接完成、
U-Boot 跳入内核入口。此后无任何新输出。

主机实测（V9 三件套逐项核）：

- tiny 内核 config（514 =y）：`DRM_SIMPLEDRM=y`、
  `DRM_FBDEV_EMULATION=y`、`FRAMEBUFFER_CONSOLE=y`、
  `FB=y`、`VT_CONSOLE=y`；`ARM_GIC_V3=y`、
  `ARM_ARCH_TIMER=y`、`ARM_PSCI_FW=y`。
  无 USB、无串口驱动（NET/USB_SUPPORT 关），
  `console=tty0` 是唯一输出口。
- 生成 DTB（3,718 B）：`chosen{}` 空（U-Boot
  booti 回填 bootargs/initrd）、psci smc、8 核、
  22 段 memory（内核落点 0xb7c00000 在
  memory@a7000000 段内）、GICD 0x17100000/
  GICR 0x17180000 stride 0x40000、arch timer、
  `framebuffer@fc800000` simple-framebuffer
  1280×2772/stride 5120/a8r8g8b8（地址实测
  splash 区，格式借用未证）；无 stdout-path。
  注意 reserved-memory `cont-splash@fc800000`
  0x2b00000 no-map 与 framebuffer 节点重叠。
- initramfs init：首行 echo 横幅、分页循环
  永不 exit。只要 init 跑到且 tty0 有 fbcon，
  屏幕必然变化。

两种可能，现有证据分不开：

1. **内核活着、没显示**（推断，嫌疑不低）：
   simpledrm probe 失败（reserved 重叠/格式
   不对）或写进了 DPU 未扫描的缓冲（U-Boot
   绘图缓冲与 splash 区 fc800000 未证同址；
   live tree 无 simple-framebuffer 节点、
   HyperOS 无 fbdev，格式全是借用值）。此时
   init 横幅打进无 fb 的 tty0，屏幕停在
   U-Boot 最后一帧，与观察完全一致。
2. **内核早期真挂**（推断）：DTB memory/
   reserved、GIC/timer、PSCI（maxcpus=1
   次核不拉起，嫌疑低）、earlycon 缺失使
   挂点不可见。panic=0 不重启、120 s 不动
   与真挂一致，也与活着一致。

结论：V9 形态下再等/再拍都分不开，必须换
可观测通道。earlycon 需 SM8735 UART 地址与
驱动（未确认）；改 simplefb 参数是猜。选
USB gadget：电脑枚举本身就是内核活到 init
的硬信号，不依赖屏幕。

## V10 设计：换现成 configfs 套件

评估已有变体：configfs-gadget 变体三件套
现成且自洽——all-merge 内核（1079 =y，
`ARCH_QCOM/USB_DWC3_QCOM/PHY_QCOM_SNPS_EUSB2/
USB_CONFIGFS_ACM/ECM/DRM_SIMPLEDRM/FBCON`
全 =y，主机实测 config）、configfs initramfs
（ACM ttyGS0 + ECM usb0 10.42.0.2/24，QEMU
串口日志实证 init 跑通）、configfs DTB
（4,390 B = V9 DTB + hsphy/ssusb dwc3 节点，
memory/GIC/timer/framebuffer 不变）。
其旧 boot.img 是 V9 前布局（无 padding，
必重演 overlaps），不可直接上机；三件套
换入 V9 壳重算布局即可，不必重编内核。

相对 V9 的变化（壳不变、内容换套，明确
不是单变量——目的是可观测，不是定位
V9 挂点）：

- 不变：header v1/page2048、地址字段、
  gzip(U-Boot text_offset=0)+原厂 DTB 拼接、
  bootcmd 逻辑与时长编码（40/55/70/85/100/
  115、标记×3、红/绿 ANSI），标记 V9→V10
  （env pad 吸收 +10 B，env 段等长）。
- HKUB kernel：tiny Image → all-merge Image
  10,659,848 B，image_size 0x380000→0xa90000。
- HKUB initrd：诊断横幅版 → configfs 版
  853,494 B；init 仅改一行：alive 循环每
  25 s 同时 echo 心跳到 /dev/ttyGS0，电脑
  晚打开串口也能捕获（原版只 echo tty0，
  READY 行错过即无）。
- HKUB dtb：3,718 → 4,390 B（+USB 节点）。
- bootargs：同 V9 + `onyx.usb_role=gadget`。
- padding 按新 image_size 重算：initrd
  offset = 0x1000+0xa90000+0x300000 =
  0xd91000，RD−OS 终点余量 >1MiB（同 V9
  公式，任意 ABL 放置成立）。

已知未知（不掩盖）：USB 依赖 ABL/U-Boot
遗留时钟/电源状态（DTB 未转录 gcc/smmu/
power-domain refs，SM8735 无驱动数据）；
all-merge 多驱动 probe 本身可能挂。V10
无枚举不能反推 V9 内核真挂，只能说此
通道未通。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v10-observable-UNVERIFIED.img | 16,601,088 B | `980309407578cf669239ed8a4c098cef20e26b6a4af5c91bf4871f72dd81233c` |
| ramdisk HKUB | 15,093,760 B | `e0ae7caeadc94dcd9e06c4e519b34ee05f69a3031593fab691f3684bc39aefb5` |
| HKUB kernel（all-merge） | 10,659,848 B | `99f1f3bb694855a161085ffaed202975f88e830ce08aad0988812b068dc37960` |
| HKUB initrd（configfs+心跳） | 853,494 B | `12b071b379d7af47c8b3213bcb7d9321fcafc43a2824a93f0bd26fa5266f51e2` |
| HKUB dtb（configfs） | 4,390 B | `d4b06ce46f7d27994094492da8e623d52d644c355203a28a7c1e0a4b2419a400` |

路径 `artifacts/v10-observable-20261226-UNVERIFIED/`
（镜像、build-v10.py、build.log、manifest.json、
段文件、initramfs-v10.cpio.gz）。静态验收
19/19；另以 `scripts/hkub-pack.py --verify`
独立验容器全 PASS。静态验收只证组装自洽，
不证内核/USB 能跑。

## 电脑端捕获步骤（Windows）

上机前：手机插电脑（同一根线，fastboot
发送后不要拔）。发送后约 30–90 s 内看：

1. 设备管理器：出现新 COM 口（USB 串行
   设备，VID 1d6b/PID 0104）= ACM 枚举
   成功；或出现未知 USB 设备/网络适配器
   = ECM 枚举（Windows 无 ECM 驱动时显示
   未知设备，同样算枚举成功）。
2. 串口工具（PuTTY/串口助手）打开该 COM，
   115200 8N1：每 25 s 一行
   `ONYX-GADGET-ALIVE fail=` = 内核+init
   活着；`fail=` 后有值把原文记下。
3. 若 ECM 有驱动：给电脑网卡配 10.42.0.1/24
   后 `ping 10.42.0.2` 通 = 网络通。
4. 屏幕同时看：横幅/滚动/`ONYX-GADGET-
   READY` 出现 = fbcon 这次通了。

## 上机判读表（RAM-only 一次）

| 现象 | 判读 |
|---|---|
| 电脑枚举 COM/未知设备，或串口心跳 | **内核活到 init**，V9 大概率也是活着没显示；转 USB 通道阶段 |
| 屏幕横幅/滚动、无枚举 | 内核活、fbcon 通、USB 未通（遗留状态嫌疑） |
| Starting kernel 后 >120 s 无枚举无横幅 | 此通道未通；不能区分真挂/USB 遗留/all-merge probe 挂，下一步回 tiny 内核补 ACM 重编或查 earlycon |
| 红标记约 115 s BOOTI-RETURNED | booti 返回新错误，拍关键词 |
| 约 40–110 s 红 | LOAD/offset/prevbl 新现象（ramdisk 变大影响 ABL？），记录不重试 |

研究包攒批带本篇（镜像本体不入包）。
