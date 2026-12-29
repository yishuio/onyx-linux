# USB 参考其他设备：SM8550/8650/8750 主线写法 vs onyx（2026-12-26）

> 主机侧研究，零真机操作。输入：V19 dr_mode=peripheral
> 后仍无 USB 枚举，phy/clocks/GDSC 缺失。
> 证据等级：[主线] lore/kernel.org 补丁与 binding；
> [ACK] 本地 ACK 6.6 源码实读；[社区] postmarketOS 等；
> [推断] 类比 onyx，未真机验证。同 SoC/同地址不等于
> onyx 兼容，套用须单变量上机。

## 一句话结论

onyx 的 USB 地址布局与 SM8550/8650/8750 主线
**逐项对齐**：hsphy@88e3000、dwc3@a600000、
SPI 133、iommus SID 0x40。主线三代的共同骨架是
glue(qcom,dwc3，2025 后 flatten 为 qcom,snps-dwc3)
+ 子节点 snps,dwc3 + phys/phy-names + gcc 五时钟
+ GDSC + eusb2 phy(clocks=tcsr ref、resets=gcc BCR、
vdd/vdda12 supplies、phys=repeater)。
onyx 现 DTB 缺的正是后半套 provider 引用；
但**无 tuna-gcc/tcsr/rpmh regulator provider 时，
照抄引用只会 -EPROBE_DEFER**，不能直接套。

## 三代对照表

| 项 | SM8550 [主线] | SM8650 [主线] | SM8750 [主线] | onyx 现 DTB |
|---|---|---|---|---|
| glue compatible | qcom,sm8550-dwc3, qcom,dwc3 → flatten 后 qcom,snps-dwc3 | qcom,sm8650-dwc3, qcom,dwc3 → 同上 | qcom,sm8750-dwc3（flatten 版 usb@a600000 reg 0xfc100） | qcom,dwc3（V18） |
| glue reg | 0xa6f8800+0x400（QSCRATCH） | 同 | 同（旧版） | 0xa600000+0x100000（合并式） |
| core | snps,dwc3 reg 0xa600000+0xcd00 SPI133 | 同 | 同族 | snps,dwc3 SPI133 |
| hsphy | phy@88e3000 qcom,sm8550-snps-eusb2-phy reg+0x154 | qcom,sm8650-snps-eusb2-phy, qcom,sm8550-… reg+0x154 | phy@88e3000 qcom,sm8750-m31-eusb2-phy reg+0x29c | qcom,usb-snps-eusb2-phy reg 0x88e3000+0x154（另两段） |
| hsphy clocks | tcsr TCSR_USB2_CLKREF_EN, clock-names ref | 同 | tcsrcc TCSR_USB2_CLKREF_EN ref | 无 |
| hsphy resets | gcc GCC_QUSB2PHY_PRIM_BCR | 同 | 同 | 无 |
| hsphy supplies | vdd 0.88V + vdda12 1.2V（板级） | 同族 | vdd/vdda12（板级） | 无 |
| repeater | phys=<&pm8550b_eusb2_repeater>（板级，PMIC） | 同族 | M31 配 repeater（PMIH0108 类） | 无 |
| core phys | phys=<hsphy>,<qmpphy QMP_USB43DP_USB3_PHY>; phy-names usb2-phy,usb3-phy | 同 | 同族 | 无（只有 legacy usb-phy） |
| glue clocks | gcc CFG_NOC/USB30_MASTER/AGGRE/SLEEP/MOCK_UTMI + tcsr USB3_CLKREF；assigned 19.2M/200M | 同族 | 同（flatten 版去 tcsr 一项） | 无 |
| GDSC | power-domains gcc USB30_PRIM_GDSC + required-opps rpmhpd_opp_nom | 同 | 同 | 无（live USB3_GDSC-supply gdsc@139004） |
| resets | gcc GCC_USB30_PRIM_BCR | 同 | 同 | 无 |
| interrupts | SPI130 pwr_event/131 hs_phy/PDC14,15 dp,dm/17（+133 dwc_usb3 flatten） | 同 | 同 | 无（live SPI130+PDC） |
| dr_mode | 板级 otg+usb-role-switch+connector port | MTP/QRD/HDK otg+usb-role-switch | 板级 otg+role-switch | peripheral（V19） |
| quirks | dis_u2_susphy/dis_enblslpm/dis-u1/u2-entry/is-utmi-l1-suspend/usb3_lpm/usb2-lpm-disable/has-lpm-erratum/hird 0/tx-fifo-resize/usb2-gadget-lpm-disable | 同 | 同族 | 无 |

来源：SM8550 初始节点与 flatten 补丁、SM8650
flatten 补丁、SM8750 USB 系列 v3–v11 与
qcom,m31-eusb2-phy / qcom,dwc3 binding（lore）。

## 关键判读

1. **onyx phy 是 SNPS 代不是 M31 代 [推断，强]**：
   reg 大小 0x154 与 SM8550/8650 SNPS 一致，
   SM8750 M31 为 0x29c。vendor 名
   qcom,usb-snps-eusb2-phy 亦与 SM8650 vendor
   树同名（社区 shennong 记录）。故参考系应以
   SM8550/8650 为主，SM8750 只借骨架不借 phy 名。
2. **ACK 6.6 只有旧骨架 [ACK]**：dwc3-qcom
   match 只有 qcom,dwc3（无 qcom,snps-dwc3
   flatten 驱动）；eusb2 驱动 match 只有
   qcom,sm8550-snps-eusb2-phy，probe 硬要
   ref clk + reset + vdd/vdda12 bulk regulator，
   repeater 可选（phy_init 前判空路径见源码）。
   主线 2025 flatten 写法**不能**套到 6.6 内核。
3. **phys 引用是双刃 [ACK]**：dwc3_core_get_phy
   对 devm_phy_get 失败只容忍 -ENOSYS/-ENODEV，
   provider 节点存在但未 probe 会返回
   -EPROBE_DEFER 并整核 defer。即：只加
   phys/phy-names 而 hsphy 不 probe = 比现在更糟
   （UDC 都不建）。加 phys 必须与 hsphy 能 probe
   同版，或 hsphy compatible 保持不匹配且不加 phys。
4. **dr_mode 参考 [主线/社区]**：主线手机/板卡
   全是 otg+usb-role-switch+Type-C connector；
   peripheral-only 是社区 bring-up 常用降级
   （sdm845/sdm670 postmarketOS 早期、talos
   peripheral dtso），与 V19 选择一致，不是问题源。
5. **社区实证 [社区]**：SM8550 postmarketOS
   （Galaxy Tab S9 Ultra，主线 7.2-rc）USB
   gadget/host 实测通，靠完整主线骨架
   （gcc/tcsr/rpmh/connector 全在）。无
   “缺 clocks/GDSC 靠遗留状态枚举”的社区案例
   可援引；遗留状态路线在参考系里不存在。

## 可套模板 A：现在能写（无 provider 引用）

仅 quirks 类纯属性，不引用任何 provider，
单变量可试 [推断]：

```dts
dwc3@a600000 {
	compatible = "snps,dwc3";
	dr_mode = "peripheral";
	maximum-speed = "high-speed";
	snps,dis_u2_susphy_quirk;
	snps,dis_enblslpm_quirk;
	snps,usb2-gadget-lpm-disable;
	snps,usb2-lpm-disable;
	tx-fifo-resize;
	dma-coherent;
	/* 不加 phys/phy-names（见判读 3） */
};
```

注：maximum-speed=high-speed 时 usb3 phy
不参与，qmpphy 一侧可整体不写。

## 可套模板 B：provider 齐了才能写（目标形态）

前提：tuna-gcc clock/reset/GDSC provider +
tcsr clkref + rpmh regulator + repeater 节点
全部进 DTB 且驱动开。届时按 SM8650 骨架：

```dts
hsphy: phy@88e3000 {
	compatible = "qcom,sm8550-snps-eusb2-phy";
	reg = <0 0x88e3000 0 0x154>;
	clocks = <&tcsr TCSR_USB2_CLKREF_EN>;
	clock-names = "ref";
	resets = <&gcc GCC_QUSB2PHY_PRIM_BCR>;
	vdd-supply = <&vreg_0p88>;
	vdda12-supply = <&vreg_1p2>;
	phys = <&eusb2_repeater>;
	#phy-cells = <0>;
};
ssusb: usb@a6f8800 {
	compatible = "qcom,dwc3";
	reg = <0 0xa6f8800 0 0x400>;
	clocks = <&gcc CFG_NOC>, <&gcc MASTER>,
		 <&gcc AGGRE>, <&gcc SLEEP>,
		 <&gcc MOCK_UTMI>, <&tcsr USB3_CLKREF>;
	assigned-clocks = <&gcc MOCK_UTMI>, <&gcc MASTER>;
	assigned-clock-rates = <19200000>, <200000000>;
	power-domains = <&gcc USB30_PRIM_GDSC>;
	required-opps = <&rpmhpd_opp_nom>;
	resets = <&gcc GCC_USB30_PRIM_BCR>;
	interrupts-extended = <&intc 130>, <&intc 131>,
			      <&pdc 14>, <&pdc 15>, <&pdc 17>;
	#address-cells = <2>; #size-cells = <2>; ranges;
	dwc3: usb@a600000 {
		compatible = "snps,dwc3";
		reg = <0 0xa600000 0 0xcd00>;
		interrupts = <133>;
		phys = <&hsphy>;
		phy-names = "usb2-phy";
		dr_mode = "peripheral";
		maximum-speed = "high-speed";
		/* quirks 同模板 A */
	};
};
```

时钟 ID 数值须以 onyx live 转录为准
（core 0x82/iface 0x10/bus_aggr 0x8/utmi 0x84/
sleep 0x87，见 V19 文档），不抄 SM8650 ID。

## 不能写的引用清单（当前）

| 引用 | 原因 |
|---|---|
| ssusb clocks/resets/power-domains | 无 tuna-gcc provider，-EPROBE_DEFER 永久挂 |
| hsphy clocks/resets | 无 tcsr/gcc provider，同上 |
| hsphy vdd/vdda12-supply | 无 rpmh regulator provider（dummy regulator 行为未证，不赌） |
| dwc3 phys/phy-names | hsphy 未 probe 时整核 defer（判读 3） |
| iommus | 无 apps_smmu 节点/驱动，同 defer 风险 |
| interconnects | 无 icc provider |
| usb-role-switch/connector | 无 Type-C/ucsi 链，peripheral 下不需要 |

## 建议排序（给 V20+）

1. 模板 A quirks 单变量（唯一现在能补的参考系项）。
2. 若仍无枚举：问题不在 DT 骨架而在
   clocks/GDSC/phy 遗留状态未被 ABL/U-Boot
   留下，参考系无解，须进 tuna-gcc/tcsr
   provider 立项（模板 B 前提），或查
   U-Boot 侧 USB 初始化遗留。
3. 不要单改 hsphy compatible 为 sm8550 名
   而不给 clk/reset/supply：probe 必失败，
   且若同版加 phys 会拖死 dwc3。

## 来源

- SM8550 USB 节点/flatten、SM8650 flatten：
  lore.kernel.org linux-arm-msm 2025-07-29
  Neil Armstrong 系列；SM8550 初始 2023-01
  Abel Vesa 系列。
- SM8750 USB/M31：lore 2025-01 至 2025-11
  Melody Olvera / Krishna Kurapati 系列；
  kernel.org qcom,m31-eusb2-phy.yaml、
  qcom,dwc3.yaml binding。
- ACK 6.6：research/ack-kmi/kernel-common
  drivers/usb/dwc3/{core,dwc3-qcom}.c、
  drivers/phy/qualcomm/phy-qcom-snps-eusb2.c
  本地实读。
- 社区：postmarketOS SM8550 Tab S9 Ultra
  移植 README（gadget 实测）；sdm845/670
  peripheral-only 先例（lore phone-devel）。
