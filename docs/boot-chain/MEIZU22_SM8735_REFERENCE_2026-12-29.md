# 魅族 22（M2582 / SM8735）mainline 移植对 ONYX-LINUX 的参考评估

日期：2026-12-29。来源：GitHub 组织 `MEIZU-22-SM8735-Development` 公开仓（linux / .github / tools / initramfs / rootfs / UniXNU-UEFI-MEIZU-22 等），内核分支 `Linux-7.2-MEIZU_22-M2582` 头提交 `6d5bcf4962dc459683613de0a610c1a653b621b9`（2026-11-27）原文。证据等级：A=源码/DT 原文，B=作者实机自述（无第三方复现、无公开日志包复核），C=推断。未下载大文件、未运行其任何代码。

## 结论先行

1. **Perplexity 的说法要拆开：Linux 7.2 + Arch/KDE 属实（B 级），但 Linux 路线不用 UEFI。** 魅族 22 的 mainline Linux 是原厂 ABL 直接加载刷入 `boot_a/boot_b` 的 header v4 镜像（自有内核 + 内嵌 initramfs + 内嵌 DTB，借原厂 boot.img 的 AVB 头尾、须关校验），initramfs 把 `userdata` 改名 `linux` 并格式化为 Arch root。文档明说：无双系统、无保数据回安卓之路。UEFI 是组织内另一条 UniXNU 线（Mu-Silicium/EDK2 overlay，目标 iOS/macOS），与 Linux 桌面无关。把两条线拼成「UEFI + Arch/KDE」是误读。
2. **它确实是目前最完整的一手 SM8735 mainline 参考，且 USB gadget 已打通（B 级）**：configfs 复合 gadget（CDC ACM 串口 + NCM 网卡，宿主见 `1d6b:0104`、`/dev/ttyACM0`、`usb0 192.168.42.1/24`），SuperSpeed + DP Alt Mode 亦在进度表内。进度自评 38/59（64%）：Boot/Bus/Storage、CPU/DVFS/Thermal、Display/Touch/Type-C、GPU/Video 四组全满，无线 3/10、电源/音频/传感器 1/10、相机/指纹/NPU 0/5。
3. **对 onyx V42 卡点最有价值的是 `tuna-usb.dtsi` 的排障注释（A 级）**：多条注释逐字对应我们 V33–V36 的症状（event buffer 写被丢、EP0 无真实事件、SET_ADDRESS 处枚举死、LPM 后挂起不答地址）。其中 iommus/SMMU 一条与我们 event 0 刷屏 + 未知设备的形态最贴合，值得在 V42 判读时并列核查；但 onyx 当前内核未启用 SMMU 编程，两机条件不同，只能作候选不能定因（C 级）。

## 一、实际进展核实

- 组织 11 个公开仓。Linux 线六仓：linux（7.2 分支，基线 `Linux-7.2`，非上游合入）、firmware（vendor blob + sha256 清单）、tools（构建/打包/串口/USB 网络）、initramfs（PID 1、救援 shell、gadget 组装）、rootfs（Arch Linux ARM + KDE 流水线）、mesa（`meizu22-26.2.6`，Adreno 825 三提交）。UniXNU 线四仓与 Linux 无关。
- 桌面：Arch Linux ARM + systemd + KDE Plasma，Mesa 自建后 renderer 为 freedreno / Adreno 825，触控跟手、WiFi 关联、蓝牙 hci0、DP 外显、Iris 硬解与软解逐字节一致——均为作者在 quickstart/validation 中的验收口径（B 级）。validation.md 是给第三方复现用的 clean-room 清单，并记录了 2026-11-28 首次从零安装实机发现的 5 个 bug 及修复，这是「真在实机上装过」的较强自述证据，但无第三方复现、无 Release、无 issue 讨论（各仓 releases/issues 均为 0，linux 仓 2 星）。
- 代价形态与 onyx 目标相反：刷双槽 boot、改 GPT、格式化 userdata、关 AVB 校验、单系统替换安卓。我们要的是与 HyperOS 共存、RAM-only 先行；其安装法整体不可照搬，只能借驱动/DT/排障结论。
- UEFI 线：`UniXNU-UEFI-MEIZU-22` 是叠在 Mu-Silicium `uefi-sheng` 上的 overlay（非 fork），FV 3 MiB @ `0xA7100000`、framebuffer `0xFC800000`、GIC `0x17100000/0x17180000` stride `0x40000`，与 onyx live 采集同值（同 SoC 互印，A 级）。目标是 UniXNU，不提供 Linux 常驻载体实证。

## 二、USB dwc3 peripheral/gadget 对照（重点）

形态：vendor wrapper `usb@a600000`（`qcom,dwc-usb3-msm`，1 MiB 窗口含 DBM）+ 子节点 `dwc3@a600000`（`snps,dwc3`，SPI 133），与 onyx 原厂 DT 同构；不同于 yupei 的主线 glue 单节点。`dr_mode="otg"` + usb-role-switch，`maximum-speed="super-speed-plus"`。gadget 由 initramfs configfs 组装：ACM + NCM 默认复合，bcdUSB 0x0200，等 UDC 出现后绑定——与我们 HELLO 规划的 ACM 先行同路，但它直接复合且已实机通（B 级）。

排障注释逐条对照 onyx 症状（A 级原文，括号内为 onyx 对应）：

1. **iommus 缺失 → event buffer 写被丢**：子节点带 `iommus = <&apps_smmu 0x40 0x0>` + `qcom,iommu-dma="atomic"`。注释明说：原厂带 SID 0x40 与 IOVA 预留；在 SMMU bypass 默认关 + DMA strict 下，无 iommus 的控制器事件缓冲写入被丢、EP0 永远看不到真实事件。（onyx V33/V34 `unknown endpoint event 0` 刷屏 + 描述符失败，形态吻合；但 onyx 诊断内核 ARM_SMMU 未启用、ABL 遗留 SMMU 状态未知，条件不同，列候选不升格。`dma-coherent` 两节点均保留，与 onyx V35 删 dma 后刷屏消失并存，不可互推。）
2. **vdd_refgen 第三路供电**：eUSB2 PHY 除 vdd/vdda12 外还有 `vdd_refgen-supply`（0.88 V 参考发生器），主线驱动不认识、从未使能则数据通路无参考。（onyx 侧是否缺这路未核，V43/V44 读数判读时可加查 regulator 状态。）
3. **param-override-seq = <0x00 0x58>**：eUSB2 HPG v1.0.2 更新，缺失则 CONNECT_DONE 后 HS 掉回全速、枚举死在 SET_ADDRESS。（onyx V34 已带 HPG 参数覆盖仍刷屏，说明单这一项不是 onyx 全部病因，或覆盖值/时机不同。）
4. **EUD 三段寄存器**：HS PHY reg 三段（`0x88e3000/0x154`、`0x88e2000/0x4` eud_enable、`0xc278000/0x4` eud_detect），只映射第一段则 APB 访问窗不开、写 APB_ACCESS_CMD 读回 0。（onyx DT 是否三段齐全待零变量核查。）
5. **双 PHY 必须同时挂**：dwc3 phys 同时引用 HS + QMP USB3 PHY；只挂 HS 时 pipe_clk enable_cnt=0，DWC_usb32 的 DCTL.CSFTRST 完不成。（与我们 pipe_clk/RCG 候选同方向；V42 force-enable 判读可对照。）
6. **QMP PHY cfg_ahb 时钟**：clocks 九路含 `cfg_ahb = GCC_USB3_PRIM_PHY_AUX_CLK_SRC`，缺失则 PHY 寄存器写不锁存、PLL 不锁。aux/com_aux/pipe/pipe_mux/ext_src/ref 全参与 bulk enable。
7. **LPM 与 SUSPHY quirks**：`snps,usb2-gadget-lpm-disable`（注释：LPM_CAP 置位时主机可把链路放进 L1 后挂起不答地址，HS 附着但永不接受地址）、`snps,dis_u2_susphy_quirk` + `dis_u3_susphy_quirk`（SUSPHY 置位则核心看不到 connect）、`disable-clk-gating`、`has-lpm-erratum`、`hird-threshold=0`、`is-utmi-l1-suspend`、`dis-u1/u2-entry`、`ssp-u3-u0-quirk`。（onyx V36 已补原厂 LPM quirks 仍未知设备；此清单可逐项核对缺项。）
8. **repeater**：PMIH010X 上 `qcom,pmih010x-eusb2-repeater@fd00`，vdd18+vdd3 双供电，HS PHY `phys = <&usb_repeater>`。（与 onyx SPMI 补采的 repeater 参数序列同族；V37 起已补真节点，未上机。）
9. **时钟/GDSC**：wrapper 五路时钟（master/iface/bus_aggr/mock_utmi/sleep，assigned mock_utmi 19.2 MHz、master 200 MHz），core-clk-rate 200M/HS 66.7M/断开 133.3M；dwc3 子节点 power-domains 同时挂 `GCC_USB30_PRIM_GDSC` + `GCC_USB3_PHY_GDSC` 靠 genpd runtime PM 激活。HS ref 为 38.4 MHz fixed-clock（选 PHY 调谐表），USB3 ref 19.2 MHz fixed-clock 绕开受保护 TCSR（注释：ABL 已使能）。

## 三、gcc/寄存器对照

`drivers/clk/qcom/gcc-tuna.c`（A 级）与 onyx 已实证/yupei 对照表互印：

| 项 | 魅族 22 gcc-tuna.c | onyx 已实证 |
|---|---|---|
| phy_aux CBCR | 0x39064，父 `gcc_usb3_prim_phy_aux_clk_src` cmd_rcgr 0x39074 | CBCR 0x39064、父源 0x39074、CFG 0x39078，一致 |
| phy_com_aux CBCR | 0x39068（同父源） | 未单独实证，可入 V43/V44 对照 |
| phy_pipe CBCR | 0x3906c，父 mux reg 0x39070 | 未单独实证 |
| USB30 GDSC | gdscr 0x39004，POLL_CFG_GDSCR \| RETAIN_FF_ENABLE | 与 yupei 0x39004 一致；onyx V36 读数 GDSC 本来就开 |
| USB3 PHY GDSC | gdscr 0x50018 | 与 yupei 一致 |
| master RCG | cmd_rcgr 0x39030，频表 66.7/133.3/200/240 MHz | 与 yupei 一致 |
| mock_utmi RCG | cmd_rcgr 0x39048 | 与 yupei 一致 |
| sleep CBCR | 0x39028 | 与 yupei 一致 |
| cfg_noc / aggre CBCR | 0x39090 / 0x39094，均 BRANCH_HALT_VOTED | 投票链判读对照（iface/bus_aggr VOTED 已知） |

即三家同 SoC 项目（yupei、魅族 22、onyx 本地实证）的 gcc USB 寄存器图完全一致，偏移表可信度再升一档；分歧只在使能路径与遗留状态，不在地址。

## 四、可借与不可借

可借：
- `tuna-usb.dtsi` 全文作 onyx DT 逐项核对表（EUD 三段、vdd_refgen、双 PHY phys、九路 QMP 时钟、quirks 全清单、core-clk-rate 三档），零变量回填时逐项打勾。
- iommus/SID 0x40 候选：V42 若仍未知且时钟链读数正常，下一候选优先核 SMMU 遗留状态与 event buffer DMA 路径（与 Perplexity 的 GEVNTADR 线索同族）。
- configfs 复合 gadget 组装法（ACM+NCM、等 UDC 绑定、固定 MAC）作 HELLO 达成后的通道参考；其 initramfs 救援 shell + USB 网络装系统的形态可借纪律不借分区动作。
- Mesa 26.2.6 Adreno 825 三提交与我们 Mesa M0（26.3.3 + 825 补丁）对照；Iris/DP/WiFi 的 DTS 与驱动为远期阶段参考。
- validation clean-room 清单的证据纪律（每步留命令与输出、build stamp 对照）。

不可借：
- 安装形态整体：刷双槽 boot、改 GPT、格式化 userdata、关校验、单系统——与 onyx 共存目标及逐步授权纪律冲突，禁止照搬。
- 机型件：面板/触控/PMIC 供电轨（PMXR2230 等）/repeater 标定/固件 blob 均为魅族 22 专属，不入 onyx。
- 内核基线 7.2 out-of-tree 全树：只能摘读结论与 DT 形态，不能整树套用；其结论为同 SoC 实证（B 级自述），不升格为 onyx 实机验证。
- UniXNU UEFI 线不作 Linux 常驻载体证据。

## 五、对当前顺序的影响

不改变 2026-12-31 直发 V42。新增动作均为零变量/判读层：V42 结果判读表加 iommus-SMMU 与 vdd_refgen 两行候选；V43/V44 读数对照表补 com_aux 0x39068、pipe 0x3906c 两偏移。V45 顺序不变。
