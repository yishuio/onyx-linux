# V20 UTMI pipe clock 单变量版：构建（2026-12-26）

> 主机侧构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认。
> 三禁不变：原镜像/V0–V19 不重试、不切 B 槽、
> 不进 fastbootd；vbmeta flags=3 禁区不变。
> 目标始终 NixOS，hakios 仅借启动入口。
> 输入：V19 21:41:12 发送 OKAY，屏幕控制台
> 上屏，电脑侧 90 秒仍无 USB 枚举。
> dr_mode=peripheral 已改。

## 审计：phy 链（live vs DTB vs 6.6 驱动）

- live hsphy@88e3000 `qcom,usb-snps-eusb2-phy`
  reg 三段（0x88e3000+0x154 / 0x88e2000+0x4 /
  0xc278000+0x4）+ reg-names、ref_clk_src/ref_clk、
  phy_reset 0x10（USB2_PLAN 转录）；
  eusb2-repeater@pm7550ba 存在（LIVE_COLLECT3）。
  本版 DTB hsphy 只有 compatible/reg/reg-names/
  #phy-cells/phandle，无 clocks/resets/supplies/phys。
- ACK 6.6 `phy-qcom-snps-eusb2.c` match 表只有
  `qcom,sm8550-snps-eusb2-phy`。probe 硬前提
  （源码实查，顺序）：`devm_reset_control_get_exclusive`
  （无 resets 属性即 -ENOENT 失败）→
  `devm_clk_get("ref")` → regulator bulk
  vdd/vdda12（无 supply 属性走 dummy，可过）→
  `devm_of_phy_get_by_index(0)` repeater（无 phys
  即失败）。init 还要 ref clk 频率 ∈
  {19.2, 24, 38.4, 48 MHz} 做 FSEL。
- provider 全缺：内核 `CONFIG_COMMON_CLK_QCOM`
  未开（无 tuna-gcc clk/reset provider）、
  `CONFIG_PHY_QCOM_EUSB2_REPEATER` 未开（repeater
  在 pm7550ba SPMI，无节点无驱动）、无 reset
  provider 编译进来（RESET_SIMPLE 等全关）。
  fixed-clock 可造 ref clk，但 reset/repeater
  DTB-only 造不出。
- **phy 整类修复现在不可补（坐实）**：单改
  compatible 只会 probe 失败（dwc3 不受影响、
  无可观测差异）；再补 dwc3 `phys=<hsphy>` +
  `phy-names="usb2-phy"` 会让 dwc3 core
  `devm_phy_get` 返回 -EPROBE_DEFER 永久挂，
  UDC 都建不出，比 V19 更差。整类须先有
  tuna-gcc clk/reset + repeater 驱动/config，
  单独立项。
- dwc3 现状：`usb-phy=<hsphy nop>` legacy 路径，
  PHYLIB/NOP_USB_XCEIV 均未开，usb2_phy=NULL，
  phy_init 空转，靠 ABL/U-Boot 遗留状态；
  glue vbus override 已使能（mode != host）。
- 剩余 phy 类可补项：ssphy 未初始化时 dwc3
  pipe clock 无来源，core 可能等 PHYSTATUS。
  glue 提供 `qcom,select-utmi-as-pipe-clk`
  （dwc3-qcom.c dwc3_qcom_select_utmi_clk：
  QSCRATCH_GENERAL_CFG 置 PIPE_UTMI_CLK_SEL +
  PIPE3_PHYSTATUS_SW），binding 明示
  “HS/FS/LS only、无 SSPHY 时用”，与本机
  maximum-speed=high-speed 口径一致。

## V20 设计（相对 V19 单变量）

- 唯一实质变量：DTB `/ssusb@a600000` 新增
  boolean `qcom,select-utmi-as-pipe-clk`
  （struct +12 B、strings +29 B，
  DTB 4,394->4,435 B）。
- 其余全同 V19：all-merge 内核逐字节同、
  configfs initrd（仅横幅 V19->V20）、
  bootargs、HKUB padding（initrd offset
  0xd91000）、壳（标记 V19->V20）。
- stride uint64、qcom,dwc3、peripheral 保留。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v20-utmi-pipe-clk-UNVERIFIED.img | 16,601,088 B | `8a5a5680c5c873c9a86eb5a4a493f3cae2c4abc8cbc8f5e949de4871f5aba43a` |
| ramdisk HKUB | 15,093,760 B | `1757547f982e0443eab574d5fddb22132e1f8a63191ba429ad80ba581de9e5d4` |
| HKUB dtb（utmi pipe clk） | 4,435 B | `0bebffd7cb225ece900095dbf9f62b5cc736a10165204246e1314934fa6e41e9` |

路径
`artifacts/v20-utmi-pipe-clk-20261226-UNVERIFIED/`
（镜像、build-v20.py、build.log、manifest.json、
段文件、hkub-env-v20.txt、firstboot-v20.dtb、
initramfs-v20.cpio.gz）。静态验收 20/20；
`scripts/hkub-pack.py --verify` 独立验容器
全 PASS。静态验收只证组装自洽。

## 判读表（RAM-only 一次，手机保持插电脑）

发送后 30–90 s 电脑侧监视枚举，用户看横幅
与 fail= 行。

| 现象 | 判读 | 下一步 |
|---|---|---|
| 枚举 COM（1d6b/0104）/未知 USB/网络适配器 | **gadget 通**，pipe clk 即卡点 | 开串口读心跳 fail=；ECM ping 10.42.0.2 |
| 横幅 ALIVE fail= 空、无枚举 | UDC 已绑，phy 遗留状态未通 | tuna-gcc clk/reset + repeater 整类立项（config+节点） |
| 横幅 fail=no-udc | core 未建 UDC | 查 glue 绑定/qscratch 时钟遗留状态 |
| 小字停、无横幅 | probe 挂/新崩点 | 记录时长与最后行 |
| 秒重启 | 新崩点 | 记录不重试；回 V19 基线 |

研究包攒批带本篇（镜像本体不入包）。
