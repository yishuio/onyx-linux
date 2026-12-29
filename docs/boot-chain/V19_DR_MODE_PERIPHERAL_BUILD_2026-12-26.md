# V19 dr_mode=peripheral 单变量版：构建（2026-12-26）

> 主机侧构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认。
> 三禁不变：原镜像/V0–V18 不重试、不切 B 槽、
> 不进 fastbootd；vbmeta flags=3 禁区不变。
> 目标始终 NixOS，hakios 仅借启动入口。
> 输入：V18 21:21:40 发送 OKAY，屏幕控制台
> 上屏（内核活），电脑侧 90 秒仍无 USB
> gadget 枚举。V18 已换父 compatible
> `qcom,dwc3`。

## 审计：DTB 节点 vs live tree vs 驱动前提

V18 DTB 实读（FDT 全解析）：

- `/hsphy@88e3000` `qcom,usb-snps-eusb2-phy`，
  reg 三段（0x88e3000+0x154 / 0x88e2000+0x4 /
  0xc278000+0x4）+ reg-names、#phy-cells=0。
  **无 clocks/resets/regulator supplies/
  phys(repeater)**。
- `/ssusb@a600000` `qcom,dwc3`（V18），
  reg 0xa600000+0x100000、ranges 空。
  **无 clocks/clock-names/resets/
  power-domains/interconnects/regulators/
  interrupts**。live 另有第二 reg
  0x1fc6000+0x4（tcsr_dyn_en_dis）、clocks
  指向 tuna-gcc（core 0x82/iface 0x10/
  bus_aggr 0x8/utmi 0x84/sleep 0x87）、
  core_reset 0x14、USB3_GDSC-supply ->
  gdsc@139004、interrupts SPI130+PDC 三线
  （USB2_PLAN 实测转录）。
- `/ssusb@a600000/dwc3@a600000` `snps,dwc3`，
  reg +0xd93c、SPI 133、dr_mode=otg、
  maximum-speed=high-speed、
  usb-phy=<hsphy nop>、dma-coherent。
  **无 phys/phy-names、extcon、
  usb-role-switch、iommus**（live iommus
  SID 0x40、extcon->msm-eud、port endpoint
  ->ucsi connector）。

驱动前提（ACK 6.6 源码实查
research/ack-kmi/kernel-common）：

1. **dwc3-qcom glue probe 容忍缺失**：
   resets optional、clocks count=0 直接
   返回 0（dwc3_qcom_clk_init）、interconnect
   无属性不失败。补 clocks 反而有害：
   内核 `CONFIG_COMMON_CLK_QCOM` 未开、无
   tuna-gcc provider，写 clocks 引用只会
   -EPROBE_DEFER 永久挂。GDSC 同理无
   provider。**clocks/power 类现在不能补。**
2. **core dr_mode=otg 是死路（坐实）**：
   无 extcon、无 `usb-role-switch` 属性时，
   dwc3_drd_init 走 OTG block 等 ID 事件
   （drd.c），gadget 永不初始化、无 UDC，
   init 只能报 no-udc。仅当控制器版本
   >=3.30a 时 core 才自动强制 peripheral
   （core.c dwc3_get_dr_mode），版本未知
   不可依赖。V17/V18 两版无枚举与此吻合。
3. **phy 未接线（下一嫌疑）**：core 只认
   `phys`+`phy-names=usb2-phy/usb3-phy`
   generic phy 或 legacy usb-phy 的
   usb_phy；现 usb-phy 指向 hsphy（generic
   provider 非 usb_phy，取不到置 NULL）+
   nop，phy_init 实际不跑。且 hsphy
   compatible `qcom,usb-snps-eusb2-phy`
   不在 6.6 驱动 match 表（只有
   `qcom,sm8550-snps-eusb2-phy`），其 probe
   还硬要 ref clk、phy_reset、regulators、
   repeater——单改 compatible 只会 probe
   失败，补 phys 引用会 defer。phy 类须
   整类（compatible+clk/reset/supply/
   repeater 来源）定版后单独立项，现靠
   ABL/U-Boot 遗留状态。

排序结论：dr_mode 类第一（唯一现在能补、
且源码坐实阻断 gadget 初始化）；phy 类
第二（须整类定版）；clocks/GDSC 类最后
（须先有 tuna-gcc 驱动+config）。

## V19 设计（相对 V18 单变量）

- 唯一实质变量：DTB
  `/ssusb@a600000/dwc3@a600000` dr_mode
  `otg` -> `peripheral`（属性 4->11 B，
  DTB 4,386->4,394 B，totalsize +8）。
  peripheral 强制 dwc3_gadget_init +
  PRTCAP_DEVICE，glue 侧 vbus override
  已有（mode != host 时使能）。
- 其余全同 V18：all-merge 内核逐字节同、
  configfs initrd（仅横幅 V18->V19）、
  bootargs、HKUB padding（initrd offset
  0xd91000）、壳（标记 V18->V19）。
- stride uint64、qcom,dwc3 修复保留。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v19-dr-mode-peripheral-UNVERIFIED.img | 16,601,088 B | `abe9f1fd10324ebe547fec45605f1d9f59eeccb04620c913c55244ee37019136` |
| ramdisk HKUB | 15,093,760 B | `8d37c5711f997553826404c7c7edcab248b82e6cbc2eaaaf53da1fec7e0c201c` |
| HKUB dtb（dr_mode 修复） | 4,394 B | `43d1be46c129037bcc62cdcdaf899290b3a613d68c3b0492f4a8f1463b55cb2a` |

路径
`artifacts/v19-dr-mode-peripheral-20261226-UNVERIFIED/`
（镜像、build-v19.py、build.log、manifest.json、
段文件、hkub-env-v19.txt、firstboot-v19.dtb、
initramfs-v19.cpio.gz）。静态验收 20/20；
`scripts/hkub-pack.py --verify` 独立验容器
全 PASS。静态验收只证组装自洽。

## 判读表（RAM-only 一次，手机保持插电脑）

发送后 30–90 s 电脑侧监视枚举，用户看横幅
与 fail= 行。

| 现象 | 判读 | 下一步 |
|---|---|---|
| 枚举 COM（1d6b/0104）/未知 USB/网络适配器 | **gadget 通** | 开串口读心跳 fail=；ECM ping 10.42.0.2 |
| 横幅 ALIVE fail= 空、无枚举 | UDC 已绑但 phy/遗留状态未通 | phy 类整类定版（compatible+ref clk/reset/supply/repeater） |
| 横幅 fail=no-udc | core 仍未建 UDC | 查 glue 是否绑定（qscratch MMIO 时钟遗留状态） |
| 小字停、无横幅 | probe 挂/新崩点 | 记录时长与最后行；panic=30 是否重启 |
| 秒重启 | 新崩点 | 记录不重试；回 V18 基线 |

研究包攒批带本篇（镜像本体不入包）。
