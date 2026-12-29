# V17 USB gadget 枚举版：构建（2026-12-26）

> 主机侧构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认。
> 三禁不变：原镜像/V0–V16 不重试、不切 B 槽、
> 不进 fastbootd；vbmeta flags=3 禁区不变。
> 目标始终 NixOS，hakios 仅借启动入口。
> 输入：V16 20:55:54 发送 OKAY，用户报告“全过！”，
> 照片显示内核控制台小字页面（fbcon/simpledrm
> 上屏）。GIC redistributor-stride uint64 修复
> 即崩因坐实，内核走完 12 阶段。

## 审计：V10/configfs DTB 同病

configfs DTB（4,390 B，V10 用）FDT 实读：
redistributor-stride len=4 一 cell `<0x40000>`，
与 V9–V15 同病——V10 无枚举的第一嫌疑由此
成立（内核大概率同样死在 irqchip_init，
USB 根本没机会枚举）。本版拓宽 uint64
`<0 0x40000>`（4,390→4,394 B），复解析
len=8 值 0x40000。

源头修复：`scripts/dtb-gen.py` stride 生成
改 uint64 两 cell，verify() 加 uint64 检查；
`--selftest` 14/14 PASS（dtc 缺失 SKIP 一项）。

其余：all-merge config 实读 ARCH_QCOM/
USB_DWC3_QCOM/PHY_QCOM_SNPS_EUSB2/
USB_CONFIGFS_ACM/ECM/DRM_SIMPLEDRM/FBCON/
ARM_GIC_V3 全 =y；无 PSTORE（pstore 空为
预期，不作判读）。DTB USB 节点：hsphy
qcom,usb-snps-eusb2-phy、ssusb
qcom,dwc-usb3-msm、dwc3 snps,dwc3 SPI133
dr_mode=otg maximum-speed=high-speed
（伊蕾娜 UDC U1 单属性修复稿未采纳，
本版先原样验证枚举，失败再走 U1）。

## V17 设计

壳 = V16（header v1/page2048、gzip(U-Boot
text_offset=0)+原厂 DTB、bootcmd 逻辑不变、
标记 V16→V17）。HKUB 内容换 V10 configfs 套件：

- kernel：all-merge Image 10,659,848 B，
  image_size 0xa90000。
- initrd：configfs 版 853,550 B（ACM ttyGS0
  心跳每 25 s + ECM usb0 10.42.0.2/24），
  init 加大字 ASCII 横幅框
  `ONYX V17 USB GADGET ALIVE`（fbcon 字体
  上限 8x16，无更大字体，用横幅框+重复
  ALIVE 行保证可辨认）。
- dtb：configfs DTB + stride uint64 修复。
- bootargs：`console=tty0 console=ttyGS0
  loglevel=8 maxcpus=1 panic=30 earlyprintk
  ignore_loglevel printk.devkmsg=on
  onyx.usb_role=gadget`。
- padding 按 V10：initrd offset 0xd91000
  （0x1000+0xa90000+0x300000），RD−OS
  余量 >1 MiB。
- 面包屑去除：all-merge 内核无面包屑补丁，
  阶段证明已完成，屏幕横幅+USB 枚举即信号。

已知未知：USB 依赖 ABL/U-Boot 遗留时钟/电源
状态（DTB 未转录 gcc/smmu/power-domain）；
all-merge 多驱动 probe 可能挂；UDC 父
compatible vendor 形态（U1 稿）未改。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v17-usb-gadget-UNVERIFIED.img | 16,601,088 B | `013aa9d2007503deed0d1b23e9caa462136131e34dc2d17983fbc466e7a04b68` |
| ramdisk HKUB | 15,093,760 B | `1226e9c6e63443121a4fda2c98a552b28f9b4ae7dd3fd680439659a97bb2be91` |
| HKUB kernel（all-merge） | 10,659,848 B | `99f1f3bb694855a161085ffaed202975f88e830ce08aad0988812b068dc37960` |
| HKUB initrd（configfs+横幅） | 853,550 B | `fe1f28e61ee6aa0e94dea8672e304a1ff5deb2ff6d7c04abc425b65cde493522` |
| HKUB dtb（stride 修复） | 4,394 B | `58be98e1d28aa73dc5475942af8c3728fe5293a5c4fe08742c6331e269d09ce4` |

路径 `artifacts/v17-usb-gadget-20261226-UNVERIFIED/`
（镜像、build-v17.py、build.log、manifest.json、
段文件、hkub-env-v17.txt、firstboot-v17.dtb、
initramfs-v17.cpio.gz）。静态验收 20/20；
`scripts/hkub-pack.py --verify` 独立验容器
全 PASS。静态验收只证组装自洽。

## 判读表（RAM-only 一次，手机保持插电脑）

发送后 30–90 s 内，电脑侧由 Muse 监视
Ports/网络适配器，用户看屏幕横幅框。

| 现象 | 判读 | 下一步 |
|---|---|---|
| 电脑枚举 COM 口（VID 1d6b/PID 0104）或未知 USB/网络适配器 | **USB gadget 通**，ACM/ECM 至少一通 | 开串口读心跳 fail= 值；ECM 配 10.42.0.1 ping 10.42.0.2 |
| 屏幕横幅框+ALIVE 重复、无枚举 | 内核+init 活、USB 未通 | 查 fail= 行（no-udc/udc-bind-failed）；走 UDC U1 单属性版 |
| 屏幕小字滚动后停、无横幅无枚举 | init 前挂或 init 早期挂 | 拍最后几行关键词；panic=30 是否重启 |
| 秒重启 | all-merge 新崩点 | 记录时长；回 tiny+stride 基线细分 |
| 红标记 LOAD/BOOTI 失败 | 壳/布局新现象 | 记录不重试 |

研究包攒批带本篇（镜像本体不入包）。
