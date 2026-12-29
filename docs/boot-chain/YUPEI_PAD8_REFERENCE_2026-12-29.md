# 小米平板 8（yupei / SM8735P）公开移植对 ONYX-LINUX 的参考评估

日期：2026-12-29。来源：GitHub `Denverzzq/xiaomi-pad8-ubuntu`（Release v1.0.2，2026-12-26 发布）仓库正文、docs/ 全阶段规格、patches/kernel/ 0001–0024 补丁原文，及小米 SM8735 devicetrees 仓 `tuna-usb.dtsi`。证据等级：A=补丁/源码原文，B=作者实机验收自述（日志未公开复核），C=推断。

## 结论先行

1. **没有 U-Boot。** yupei 启动链是原厂 ABL 直接加载 boot image v4（主线内核进 `boot_a`、initramfs 进 `init_boot_a`、隔离 DTB 进 `vendor_boot_a`），双系统切换靠 Skyward Recovery（Rust 写的第三方 Recovery，驻留 `recovery_a`）做单 A 槽三分区原子轮换 + userdata Pinned Extents。仓库全文无 U-Boot/EDK2。我们的 U-Boot 入口与它无关；可借的是常驻形态与分区纪律，不是启动器。
2. **同 SoC USB 实证是目前最强的外部证据。** yupei Stage 1 即以 USB2 peripheral + NCM gadget 实机跑通（`udc a600000.usb` 注册、宿主机识别、telnet 通，B 级），Stage 3b 升到 SuperSpeed `state=configured`（B 级）。其 DTS/gcc 补丁原文（A 级）给出了 SM8735 完整的 dwc3/eUSB2/QMP PHY/repeater/gcc 时钟定义，可逐项对照 onyx 当前枚举卡点。
3. **SM8735 主线支持是该项目自建的，未合入上游。** `sm8735.dtsi`、`gcc-sm8735.c`（compatible `qcom,sm8735-gcc`，注意不是 vendor 的 `qcom,tuna-gcc`）、dispcc、camcc 等均为补丁新增，基线是 8 Pro 的 `yzddmr6/linux-sm8750` 分支（Linux 7.4-rc2）。上游 tuna DTS 仍不存在；vendor 侧有 `tuna-usb.dtsi`（ACK 形态，`qcom,dwc-usb3-msm` wrapper + 子节点 dwc3）。

## 一、启动链

- ABL → boot image v4 三分区：`boot_a`（96 MiB，主线内核）+ `init_boot_a`（8 MiB，精简 initramfs + Skyward `/skyward/map`）+ `vendor_boot_a`（96 MiB，`prepare-boot-dtb-yupei.py` 隔离后的主线 DTB + bootconfig）。切换时三镜像同槽进退，写入顺序 `init_boot → vendor_boot → boot`，逐分区读回 SHA-256 校验，断电可续传（`stage6b-skyward-dualboot-spec.md`，B 级）。
- Skyward Recovery：kirklin/skyward，Rust 从零写的 Recovery，基于原厂 recovery 镜像替换程序本体、保留原厂 KeyMint/Gatekeeper/Weaver 解密服务；每机型一份 TOML 配置。yupei 适配在其 fork `skyward-pad8-main`，把原生 2 分区轮换扩展为 3 分区，并为重建的 init_boot 自动补无签名 AVB 1.0 哈希尾（alg=0）以满足 ABL 解锁态 footer 校验（B 级）。
- rootfs：userdata F2FS 内 Pinned Extents 文件（pin_file + FIEMAP + immutable + 魔数头），initramfs 经 dm-linear 映射 `ubuntu.img`；零改 GPT、不清安卓数据；`dtbo_a`/`vbmeta_a`/`persist`/全部 `_b` 槽零改写（其纪律与我们一致）。
- 开发期全程 `fastboot boot` 纯 RAM 镜像 + USB NCM 调试生命线，与我们的 RAM-only 纪律同构。

## 二、USB 原文要点（A 级，补丁 0001/0004）

- 控制器：`usb@a600000`，compatible `qcom,sm8650-dwc3`, `qcom,snps-dwc3`（主线 glue 形态，无 vendor wrapper 节点），reg size `0xfc100`，中断 SPI 133（dwc_usb3）+ 130（pwr_event）+ PDC 14/15/17。`iommus = <&apps_smmu 0x40 0x0>`，`dma-coherent` 存在。
- clocks 五路：`cfg_noc`（GCC_CFG_NOC_USB3_PRIM_AXI_CLK）、`core`（GCC_USB30_PRIM_MASTER_CLK）、`iface`（GCC_AGGRE_USB3_PRIM_AXI_CLK）、`mock_utmi`（GCC_USB30_PRIM_MOCK_UTMI_CLK）、`sleep`（GCC_USB30_PRIM_SLEEP_CLK）；assigned rates：mock_utmi 19.2 MHz、master 200 MHz。resets GCC_USB30_PRIM_BCR（0x39000），power-domains GCC_USB30_PRIM_GDSC（gdscr 0x39004，PWRSTS_RET_ON）。
- gcc USB 时钟寄存器图（gcc-sm8735.c）：master CBCR 0x39018（父 RCG cmd_rcgr 0x39030，频表含 200 MHz=GPLL0_MAIN/3）、sleep CBCR 0x39028、mock_utmi CBCR 0x3902c（父 RCG 0x39048）、phy_aux CBCR 0x39064（父 RCG 0x39074）、atb CBCR 0x3908c（BRANCH_HALT_VOTED）。与 onyx 本地已实证的 phy_aux 0x39064、父源 0x39074 一致，互为印证；其余偏移为 onyx 判读提供同 SoC 对照表。
- HS PHY：`phy@88e3000`，compatible `qcom,sm8650-snps-eusb2-phy`, `qcom,sm8550-snps-eusb2-phy`，reg size 0x154，ref 时钟 TCSR_USB2_CLKREF_EN，reset GCC_QUSB2PHY_PRIM_BCR（0x12000）；板级 `phys = <&pm7550ba_eusb2_repeater>`，repeater 在 PMIC pm7550ba 上（`eusb2-repeater@fd00`），供电 vdd18 1.8V + vdd3 3.0V。CONFIG_PHY_QCOM_EUSB2_REPEATER=y、CONFIG_PHY_SNPS_EUSB2=y。
- SS PHY：`phy@88e8000`，compatible `qcom,sm8735-qmp-usb3-dp-phy`（数据用 sm8650 的 4nm QMP v6 cfg，reg size 0x3000；作者明确勘误：不是 SM8750 的 3nm v8），clocks aux/ref/com_aux/usb3_pipe，resets phy+common，power-domains GCC_USB3_PHY_GDSC（0x50018）。
- quirks：`snps,dis_u2_susphy_quirk`、`snps,dis_enblslpm_quirk`、`snps,usb2-gadget-lpm-disable`、`snps,has-lpm-erratum`、`snps,hird-threshold=0`，Stage 3b 增 `dis-u1/u2-entry`、`is-utmi-l1-suspend`、`usb2-lpm-disable`、`resume-hs-terminations`、`tx-fifo-resize`。
- 角色：Stage 1 `dr_mode="peripheral"` + `maximum-speed="high-speed"` 先通 NCM；Stage 3b 才 `dr_mode="otg"` + super-speed + usb-role-switch（默认 peripheral）+ pmic-glink orientation GPIO122。先 HS 后 SS 的分阶段纪律与我们 V35 锁 HS 方向一致。

对 onyx 卡点的含义（C 级推断，须真机验证）：同 SoC 在主线 glue + 上述五路时钟 + GDSC + repeater phys 引用齐全时 gadget 枚举成立；onyx 当前未知设备更可能出在时钟使能/投票、repeater 节点或 phys 引用缺失、而非 dwc3 本体。V42（RCG force-enable）与 V43/V44（phy_aux 只读/快照）判读可直接用上表偏移对照。注意 yupei 有 `dma-coherent` 且枚举成立，与 onyx V35 删 dma-coherent 后刷屏消失并存——两机 SMMU/ABL 遗留状态不同，不可直接互推。

## 三、SM8735 主线现状

- 上游：无 tuna/sm8735 DTS、无 gcc-sm8735 驱动合入（以该项目自建补丁为据，A 级）。linux-msm 状态页 SM8735 条目此前未见。
- 该项目补丁覆盖：gcc/tcsrcc/pinctrl、icc、dispcc+DPU 12.3、Adreno 825 GPU（Mesa 26.2.6）、UFS（持久化 DTS）、WCN7750 WiFi/BT（ath12k 集成支持）、音频、相机 Titan 975、充电。均为 out-of-tree，未见上游提交记录。
- vendor 侧：`android_kernel_xiaomi_sm8735-devicetrees` 有 `tuna-usb.dtsi`（wrapper `ssusb@a600000` + `dwc3@a600000` 子节点、iommus SID 0x40、USB3_GDSC-supply），与 onyx 原厂 DT 形态一致，可作 vendor 对照。

## 四、可借与不可照搬

可借（形态/纪律）：Skyward 三分区轮换 + Pinned Extents 常驻形态（与 SunUEFI 合体 BOOT 并列为常驻候选，Skyward 路线零改 GPT 更贴合我们 B 槽不可用现状）；先 HS peripheral 通 gadget 再升 SS 的分阶段；DTBO 离线隔离脚本思路；init_boot 无签名 AVB footer 补法（解锁态）。
不可照搬：其镜像/DTB/标定数据（机型不同，作者明示严禁与 8 Pro 混用，同理不可用于 onyx）；recovery_a 刷入与三分区轮换属写分区操作，onyx 须用户逐步授权且 B 槽当前不可用、AVB flags=1 只关一半的现状与 yupei 不同；其内核基线 7.4-rc2 与我们 ACK 6.6 诊断内核不同，补丁只能作参考重写、不能直接套用；USB 结论为同 SoC 实证而非 onyx 实机验证，证据等级封顶 B/A（原文），不升格。

## 出处

- https://github.com/Denverzzq/xiaomi-pad8-ubuntu （README、docs/stage1-bringup-spec.md、docs/stage3b-adsp-power-sensors-spec.md、docs/stage6b-skyward-dualboot-spec.md、patches/kernel/0001、0004）
- https://github.com/Denverzzq/xiaomi-pad8-ubuntu/releases/tag/v1.0.2
- https://zenin.crwnd.dev/xiaomi-sm8735-dev/android_kernel_xiaomi_sm8735-devicetrees/src/branch/lineage-24.0/qcom/tuna-usb.dtsi
