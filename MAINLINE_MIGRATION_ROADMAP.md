# ONYX-LINUX 主线迁移路线图（MAINLINE_MIGRATION_ROADMAP）

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735 / `tuna` / `sun`，Adreno 825，16 GB，HyperOS 3 / Android 16，6.6.77 Android GKI）
- 日期：2026-12-24（Asia/Shanghai）；公开来源访问日期同日
- 范围：主机侧只读研究。**未接触设备，未 adb/fastboot，未刷写/写分区，未运行第三方代码。** 方法：既有报告复核、`git ls-remote`、主线稀疏树纯文本核对、公开网页/邮件列表搜索。
- 前置：`RESEARCH_INDEX.md`、`docs/hardware/DRIVER_FEASIBILITY_PHASE2.md`、`docs/hardware/PANEL_TOUCH_DEEPDIVE.md`、`docs/hardware/AUDIO_CHARGING_DEEPDIVE.md`、`docs/kernel/KERNEL_REUSE_FEASIBILITY.md`。
- 证据分级：`已验证（本项目）`=交接包 onyx 只读枚举（枚举≠功能验证）；`已验证（第三方）`=公开真机记录、本项目未复现；`源码依据`=2026-12-24 核对的公开源码/commit；`理论兼容`=同核/同协议推导；`未知`=无足够证据。
- 红线：**同 SoC ≠ onyx 实机**（yupei 同 SM8735 但面板/触摸/音频/充电/相机/DTB/固件均不同）；不机械移植他机驱动/DT 数值；UEFI/GOP 识别 ≠ Linux 驱动可用；厂商 `.ko` 不能与主线内核混搭（KMI/CRC 绑定 ACK 世代）。

## 0. 结论先行

1. **近期交付只能走厂商路线**：ACK 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor 模块 + 原厂 DTB/dtbo（路线 A，见 KERNEL_REUSE 报告）。主线当前**缺整个 SM8735 平台层**，不能作首发/桌面路线。
2. **主线是长期上游化项目，不是移植收尾**：需从 SoC DTS/时钟/pinctrl/电源域/互连/SMMU/remoteproc 起步，再逐外围。量级为独立 SoC bring-up（月级、需真机迭代），且 WLAN（WCN7750）、相机、调制解调器、快充策略在主线无现成路径，可能长期保留厂商内核作双启动回退。
3. **“混合”只能是双轨混合，不能是单内核混搭**：① 厂商内核轨承担可用系统，用户态尽量上游（Mesa Turnip、BlueZ、PipeWire、libssc、NetworkManager）；② 主线轨并行 bring-up，逐子系统验收后才切换默认启动项。把主线驱动塞进 GKI、或把 vendor `.ko` 加载到主线内核，都会被 KMI/CRC/符号/DT binding 三重否定，禁止作为方案前提。
4. **可先行上游的低风险件存在**：蓝牙 orne 的 `hci_qca` soc 条目、bq27z561 compatible 适配、Adreno 825 的 drm/msm catalog 条目（参数待实测）、WCD9378 mobile 系列跟踪——但每件都需真机验证后才能提交，见 §5 清单标注。

## 1. SM8735 主线支持现状（2026-12-24 公开核查）

### 1.1 核查方法与基准

- 主线基准：torvalds/linux HEAD `82b2a2eebcde98efd5791b269cb9b037b57da4f9`（2026-12-24 `git ls-remote` + 稀疏树文本核对；既有报告基准 `204d9a62039b78714199e4e77b03d07618af1f3e` 结论不变）。
- 稀疏范围：`arch/arm64/boot/dts/qcom`、`drivers/{clk,pinctrl,interconnect}/qcom`、`drivers/gpu/drm/msm`、`include/dt-bindings` 等目录内 grep `sm8735` / `qcom,tuna` / `0x44030000`：**零命中**（`源码依据`）。对照组同目录存在 sm8550/sm8650/sm8750/eliza/glymur/kaanapali/milos 的 DTS 与平台件。
- 邮件列表搜索（2026-12-24）未检索到 SM8735/tuna 的主线 DTS/时钟/pinctrl 系列；相近平台 SM8750/kaanapali/eliza/glymur 的系列持续活跃（时钟 CX 电源域、videocc、UFS、GPU a8xx 等）。“未检索到”只证明公开渠道无可见系列，不证明无人私下开发（`未知`）。

### 1.2 平台层逐项现状

| 平台件 | 主线现状（2026-12-24） | onyx/厂商侧线索 | 缺口判定 |
|---|---|---|---|
| SoC DTS（`sm8735.dtsi`）/板级 DTS | **无**。`arch/arm64/boot/dts/qcom/` 无 sm8735/tuna/sun 文件 | 运行时 FDT 约 846 KB、downstream compatible（如 `qcom,adreno-gpu-gen8-6-0`、`novatek,NVT-ts-spi`、`qcom,wcn7750-bt`，`已验证（本项目）`枚举） | 须新写 SoC dtsi + onyx 板级 dts；downstream DT 不可搬运（binding 不兼容） |
| 时钟（GCC/TCSRCC/dispcc/gpucc/videocc/camcc/evacc/debugcc） | 无 tuna 驱动；sm8750/kaanapali/eliza/glymur 有对应驱动与 CX 电源域系列 | MiCode `onyx-v-oss` 与社区 onyx 树含 `drivers/clk/qcom/{gcc,dispcc,gpucc,videocc,camcc,evacc,debugcc,tcsrcc,cambistmclkcc}-tuna.c`（`源码依据`，PANEL_TOUCH 报告核对） | 有下游源码作寄存器/时钟表来源，但须按主线 clk 框架重写并实测；不得整文件机械移植（下游含 vendor hook/私有 binding） |
| pinctrl（TLMM） | 无 tuna 条目；kaanapali/sm8750 TLMM 在主线 | 下游树含 `drivers/pinctrl/qcom/pinctrl-tuna.c`（`源码依据`） | pin 功能表/GPIO 数/特殊引脚须从下游提取后重写 + 实测 |
| 电源域（GDSC/RPMh PD/CX） | 无 tuna 描述；主线有 rpmhpd 框架与各 SoC 的 CX 绑定系列 | 原厂 DT 有 GDSC/RPMh 节点（downstream 形态，细节未全量枚举，`未知`） | 须新写 rpmhpd 数据表 + GDSC 描述；错误电源域可致外围 probe 失败或踩踏固件区 |
| 互连（interconnect/NoC） | 无 tuna 驱动；kaanapali/sm8750 有 RPMh interconnect | 下游树含 `drivers/interconnect/qcom/tuna.c`（`源码依据`） | NoC 节点/带宽表须重建；显示/GPU/UFS 带宽投票错误表现为 underrun/超时，须实测 |
| SMMU / IOMMU | 主线 arm-smmu-v3 + qcom 适配在；无 tuna SMMU 描述 | FDT 有 `qcom,qsmmu-v500`（GPU）、APPS SMMU 等（枚举） | 须写 SMMU 节点/stream ID 映射；与 GPU/显示/相机耦合 |
| remoteproc / PAS / PD 映射 | 主线 qcom PAS remoteproc、pd-mapper、PDR 框架在；无 tuna 的 ADSP/CDSP/MPSS 描述 | ADSP 承载 audiopd/charger_pd/sensorspd（共享单点，AUDIO_CHARGING 报告）；固件清单未全量枚举 | 须逐核写 remoteproc 节点+固件名+内存 carveout；签名/PAS 认证链须实测 |
| SPMI / PMIC / regulator | 主线 spmi-pmic-arb、qcom regulator 框架在；onyx PMIC 型号仅有 `pm7550ba` 热区线索（`理论兼容`，未确认） | 热区 45 个、bq27z561/sc8581/hl7603/MCA 拓扑（枚举） | PMIC 型号/轨表/充电 buck 本体`未知`，是平台层第一信息缺口 |
| GENI QUP（I2C/SPI/UART） | 主线 geni 驱动在；无 tuna QUP 描述 | 触摸在 QUPv3 SE SPI `0xa90000`（FDT 枚举；第三方 XNU 记录一致，仍属第三方） | 须写 QUP 节点+时钟/GPI DMA；GPI 时钟未就绪时触碰串行引擎有整机复位风险（第三方警告，Linux 侧须复核） |
| 热管理（TSENS） | 主线 qcom-tsens 在；无 tuna 描述 | 45 个 thermal zone（枚举，阈值未知） | 须写 TSENS 节点+trip/cooling；与充电 JEITA 输入可信度耦合 |
| CPU / cpufreq / idle | 主线 arm64/PSCI/cpufreq-dt、qcom cpufreq hw 框架在；无 SM8735 OPP 表 | CPU 构成 7×0xd81+1×0xd82（枚举）；SVE 状态`未知`（yupei 有 SVE 禁用坑，同 SoC 不同构成，不得照抄） | OPP/电压表须从下游 DT 提取并实测；首发主线轨可固定频率、禁深 idle |

### 1.3 外围驱动主线现状（摘要，详见 DRIVER_MATRIX.md）

- GPU：a8xx 框架已合并（810/829/830/840/845/850/X2-85），**无 Adreno 825（`0x44030000`）catalog 条目**；Mesa 主线已有 825 设备定义（`0xffff44030000`，drm/msm 风格 id）。drm-msm-next 2026-12-08 pull 含 a829/a753，无 825（`源码依据`，邮件列表）。
- 显示：DPU catalog 至 kaanapali（13.0），DSI PHY 至 sm8750/kaanapali，**无 tuna**；无 AU655 面板驱动，DDIC 型号`未知`。
- 触摸：`novatek-nvt-ts` 仅 NT11205/NT36672A（I2C）；NT38771 为 SPI+THP 原始帧，主线无驱动、无解码。
- UFS：`ufs-qcom` 有通用 `qcom,ufshc`；QMP UFS PHY 至 sm8750，**无 niobe PHY**（onyx 为 `qcom,ufs-phy-qmp-v4-niobe`）。
- WiFi：ath12k 无 WCN7750（QCN9274/WCN7850/QCC2072 等）；原厂 qca_cld3 固件布局与 ath12k 不兼容，不得假设可互换。第三方 Retroid（Eliza）记录称 WCN7750 Wi-Fi/BT 在其 7.3 分支工作（`已验证（第三方）`记录、本项目未核其源码）——只作“可能有下游 ath12k 适配”的线索，**不等于主线支持、不等于 onyx 可用**。
- 蓝牙：`hci_qca` 有 WCN7850 全套；orne（WCN7750 BT 核）同 HCI/TLV 协议族（yupei 实证以 `qca_soc=wcn7850` 驱动），linux-firmware 已收 WCN7750 BT 固件（Maili 平台，`ornbtfw10.tlv`/`ornnv10.bin`，2026-09 合并记录，`源码依据`）。主线缺 orne soc 条目/compatible/固件命名映射。
- 音频：WCD9378 仅 SDCA 形态合并；mobile 形态 v3 系列（2026-11-27）未合并（MBHC/EAR 未实现）；AW882xx/SIA91xx 无驱动；无 tuna 声卡。
- 电源/充电：bq27z561 有主线 `bq27xxx`（compatible `ti,bq27z561`，onyx FDT 为 `ti,bq27z561_master` 不匹配）；sc8581/hl7603/MCA 无主线对应。hl7603 实为升压转换器（非充电 IC），禁止改写（AUDIO_CHARGING 报告）。
- USB：dwc3、ucsi_glink、pmic_glink 在主线；QMP combo PHY 至 sm8750，无 tuna PHY 表；DP altmode 原厂 ssphy disabled，原因`未知`。
- 传感器：无内核 SSC/IIO；libssc 用户态经 QRTR QMI 访问 ADSP 是可行路径（sheng/yupei 双实证，方法级）。
- 相机：camss 至 sm8650/kaanapali 资源；onyx 传感器型号`未知`；主线仅 RAW 路径，ISP/3A 闭源。
- 调制解调器：remoteproc/QRTR/rmnet/IPA 框架在；无 tuna MPSS 描述；ModemManager 集成式路径长期 WIP；语音/IMS 远期。

## 2. 上游社区与已有移植项目

| 项目 | URL / HEAD（2026-12-24） | 路线与状态 | 对 onyx 的价值与边界 |
|---|---|---|---|
| torvalds/linux | https://github.com/torvalds/linux @ `82b2a2eebcde98efd5791b269cb9b037b57da4f9` | 主线；SM8735 零支持（§1） | 上游化目标树；sm8750/kaanapali/eliza 为模板（结构参考，数值禁止照抄） |
| Mesa | https://gitlab.freedesktop.org/mesa/mesa @ `01ab6fbb3dc1a23cc10868b960edb4bbb7e9111a`（既有报告 ls-remote） | Turnip/Freedreno 已有 825 定义 | GPU 用户态已就绪大半；KGSL id 覆盖待验证 |
| KoryoSony/arch-xiaomi-pad8（yupei） | https://github.com/KoryoSony/arch-xiaomi-pad8 @ `623f98275210b5e65109da1f2cb65686551eaf56` | 同 SM8735 平板厂商路线完整桌面（显示/GPU/触摸/WiFi/BT/音频/传感器/USB/充电 ✅，相机/挂起 ❌，`已验证（第三方）`） | 证明方法+同核子系统；面板/触摸/音频/充电配置不可套 onyx |
| DotRedstone/nixos-sheng + linux-sheng | https://github.com/DotRedstone/nixos-sheng @ `aa082a774b258997f7a8e2ca80be10e26ea19556`；https://github.com/DotRedstone/linux-sheng @ `3ad46e68109dedfde324dbbce55dbafe7631a649` | SM8550 主线 NixOS（显示/触摸 THP 服务化/SSC/USB-C PD 链/RAW 相机，`已验证（第三方）`） | 主线 bring-up 方法与 NixOS 服务化形态参考；SM8550 参数与 onyx 无关 |
| postmarketOS/pmaports | https://gitlab.com/postmarketOS/pmaports @ `817ed870e92a64963d926354fb74c75090811fcc` | 无 onyx/yupei/sheng 设备包（既有报告 API 目录枚举；`device-oneplus-onyx` 为另一设备） | 未来主线轨成熟后可提交 device 包；当前无现成支持可引用 |
| MiCode/Xiaomi_Kernel_OpenSource | https://github.com/MiCode/Xiaomi_Kernel_OpenSource `onyx-v-oss` @ `58e48d87fdc02f1e2978547f75ea524962217cc5` | Android 15 世代、6.6.56、含 tuna 时钟/pinctrl/互连；不完整（无 KGSL、DT 外置、hwid/mca 缺失，yupei 实证同构） | 平台层寄存器表来源；不可重建 vendor 模块集；无 `onyx-w-oss` |
| xiaomi-onyx-dev/android_kernel_xiaomi_sm8735 | https://github.com/xiaomi-onyx-dev/android_kernel_xiaomi_sm8735 `lineage-24.0` @ `17f13b4bd0bec2c2682c05b345213a14b8f2a025` | 社区 Android 内核 6.6.144 | 参考与 config 来源；与国行机型/出厂模块 CRC 关系`未知` |
| defixoff/hakios-onyx | https://github.com/defixoff/hakios-onyx @ `f8ec093db874ff0a0e41bc307a34e4c1609fffa2`（既有报告） | onyx 本机 XNU 移植（显示 120 Hz、NT38771 THP 18×39 几何等第三方记录） | 参数线索（须 Linux 侧复核）；**非 Linux 证据** |
| Qualcomm 上游团队（邮件列表） | lore.kernel.org（drm/msm、linux-arm-msm、linux-clk 等） | sm8750/kaanapali/eliza/glymur 持续上游化；a8xx、WCD9378、pmic_glink 等系列活跃 | SM8735 若由 Qualcomm 提交将大幅降本；当前无可见系列，须持续跟踪而非等待 |
| Retroid Pocket（Eliza）主线分支 | 第三方站点记录（2026-12 搜索）：kernel 分支 `retroidpocket/v7.3`，称 WCN7750 WiFi/BT 工作 | Eliza 平台下游分支（本项目未核源码） | WCN7750 主线化线索；Eliza≠SM8735，固件/总线形态可能不同，引用前须核源码 |

## 3. 迁移总策略：双轨、逐子系统、厂商轨兜底

```
轨 A（可用系统，厂商路线）          轨 B（主线路线，并行）
ACK GKI + fragment + vendor .ko     主线内核 + 新写 sm8735.dtsi/onyx.dts
原厂 DTB/dtbo + 闭源用户态件        主线驱动 + Mesa/BlueZ/libssc 等上游用户态
        │                                    │
        └─ 双启动共存（独立启动项/槽位策略另行决策）─┘
                     │
        子系统逐项在轨 B 验收 → 才允许把该子系统计入主线可用清单
        轨 B 未达桌面门禁前，默认启动项保持轨 A
```

原则：

1. **不混搭**：单内核内不混 vendor `.ko` 与主线驱动；“混合”指双启动 + 用户态上游化 + 固件/配置资产共享（固件文件、THP 解码器、battery-guard、ACDB 判别结论等跨轨复用）。
2. **用户态先上游**：轨 A 期间就用 Mesa Turnip（KGSL backend）、BlueZ、PipeWire、libssc、NetworkManager，避免轨 B 切换时用户态重做；闭源件（AudioReach PAL/AGM、qca_cld3 配套、THP 原厂 HAL）隔离在明确目录并标注，轨 B 不依赖它们。
3. **数据面先行**：DT 参数、固件清单、模块闭包、THP 帧录制、充电曲线等离线资产在轨 A 阶段积累，直接喂给轨 B 的 DTS/驱动参数；没有数据不写驱动数值。
4. **每阶段可回退**：轨 B 任一阶段失败不影响轨 A 启动；主线 DTB 与原厂 DTB 分开存放、启动项显式选择，禁止自动覆盖。
5. **安全项不迁移实验**：充电快充、电荷泵、hl7603 改写、persist/modemst 写入在两轨都禁止（见 AUDIO_CHARGING 门禁 G-C）；主线轨充电只做电量计只读+守护。

## 4. 分阶段迁移方案与门禁

阶段命名用 M0–M7（主线轨），与既有 S0–S8/L0–L2 不冲突；M 阶段与轨 A 里程碑的对应关系在每行标注。**所有上机步骤均需用户单独授权**，本路线图不授权任何设备操作；门禁未过默认 NO-GO 下一阶段。

| 阶段 | 内容 | 前置（轨 A/离线） | 门禁（全部满足才进下一阶段） | 失败回退 |
|---|---|---|---|---|
| M0 资产冻结 | 离线解包原厂 DTB/dtbo、vendor_boot；全量 FDT/模块/固件清单；KMI/CRC 基线；面板 timing/DSC/命令流、THP ini、ACDB/mixer、电池身份判别 | 固件样本来源落实（FIRMWARE_SAMPLE_SOURCES） | 资产清单落盘+哈希；未知项显式登记；无资产不写 DTS 数值 | 停留在轨 A 研究 |
| M1 平台骨架 | 新写 `sm8735.dtsi` 骨架：CPU/PSCI/GIC/timer、GCC/TCSRCC 时钟、TLMM pinctrl、rpmhpd/GDSC、interconnect、SMMU、SPMI/PMIC、GENI QUP、TSENS；onyx 板级 dts 最小集（按键、UFS、USB gadget） | M0；UEFI DT 发布或 Android boot 链传 DT 的方式定版（二选一，见 DT_ACPI 设计） | 主线内核 RAM-only 启动到 initramfs shell（USB gadget/SSH 或 ramoops 日志）；时钟/pinctrl probe 无报错；内存 carveout 与 FDT 一致；连续冷启动可复现 | 回轨 A；保留日志定位，不改分区 |
| M2 存储与调试通道 | UFS（niobe PHY 表）、USB dwc3+PHY（gadget NCM/ACM）、电量计 bq27z561 只读、battery-guard 移植 | M1；UFS PHY 参数来源（下游 DT/驱动提取） | rootfs 在 UFS 读写+校验；SSH over USB 稳定；电量/电压/温度遥测与 Android 对照标定；低电守护实测触发 | 回轨 A；UFS 只读挂载排查 |
| M3 显示与 GPU | DPU catalog（tuna）、DSI PHY、AU655 面板驱动（DDIC 确认后）、Adreno 825 catalog 条目、Mesa Turnip msm backend | M1/M2；面板参数全集（M0）；DDIC 型号确认 | KMS modeset 1280×2772 无 underrun；背光可调；DPMS 循环恢复；GPU 渲染像素校验；simpledrm 接管顺序明确 | simpledrm/软件渲染降级；回轨 A 桌面 |
| M4 输入与无线 | NT38771 SPI 驱动或 THP 帧接口+解码守护进程主线化；蓝牙 orne `hci_qca` 条目；WiFi 评估 ath12k WCN7750 可行性（先核 Retroid 分支与固件形态） | M3（触摸与 panel notifier 联动）；THP 帧录制数据 | 多点触摸轨迹/双指独立实测；蓝牙配对+A2DP；WiFi 若不可行则明确记录并保留轨 A 联网（不阻塞 M5） | USB 键鼠/SSH 操作；蓝牙替代音频先行 |
| M5 音频与传感器 | WCD9378 mobile（待上游合并或本地系列）、AW882xx PID 判别后适配、SIA91xx 新驱动、tuna 声卡+UCM；SSC/libssc 传感器 | M1（ADSP remoteproc）；ACDB/mixer 判别（M0）；功放分工确认 | 扬声器低增益单通道起步验收（G-A 门禁同等适用）；麦克风/耳机；加速度计+光线经 iio-sensor-proxy | 蓝牙音频替代；无声桌面可交付 |
| M6 电源与热 | cpufreq OPP、idle、thermal trip/cooling、充电只读+标准 PD 固定档评估、suspend 可行性评估（默认禁用） | M2/M5；电池曲线标定 | 长时运行温度/电量曲线无异常；熄屏 idle 功耗实测；suspend 未全链验证前保持禁用 | 固定频率+DPMS off idle（yupei/sheng 同策略） |
| M7 完整性与上游化 | 相机 RAW（传感器型号确认后）、modem 数据连接评估、指纹/NFC 评估；补丁系列整理提交、pmaports device 包、NixOS 主线配置定版 | M3–M6 稳定；传感器/相机型号枚举 | 每项独立门禁、独立立项；相机/modem 不达标不阻塞主线桌面定版；默认启动项切换需用户决策 | 轨 A 保留为相机/modem/快充的专用启动项（长期双系统） |

工时量级（单人、含真机迭代、非承诺）：M1–M2 为平台 bring-up 主体（月级）；M3–M5 各为子系统级（周–月级）；M7 相机/modem 可能长期无解。轨 A 先行把 NixOS 跑起来是 M 轨的保险，不应因主线愿景推迟轨 A。

## 5. 可提交补丁清单（注明真机验证项）

提交纪律：无真机验证的补丁只可作 RFC/WIP 并在 cover letter 明示未测；数值参数（时钟表、PHY 表、面板时序、OPP）禁止从他机照抄后声称 onyx 已测。`需真机`列：●=必须 onyx 实机验证后才能正式提交；○=可先以他机/框架验证、onyx 验证后补 Tested-by；—=纯文档/绑定可先行。

| # | 补丁/系列 | 目标树 | 内容要点 | 需真机 | 前置资产 |
|---|---|---|---|---|---|
| P1 | dt-bindings: qcom SM8735 时钟/pinctrl/互连/电源域 compatible | linux | 新增 `qcom,sm8735-*`/`qcom,tuna-*` binding（命名与维护者确认，sun/tuna/sm8735 取舍先问 linux-arm-msm） | — | M0 资产；命名共识 |
| P2 | clk: qcom: gcc/tcsrcc/dispcc/gpucc/videocc/camcc/evacc/debugcc-tuna | linux | 从下游 tuna 时钟驱动提取寄存器表，按主线框架重写 | ● | 下游源码提取+时钟树核对 |
| P3 | pinctrl: qcom: tuna TLMM | linux | pin 功能/GPIO 表重写 | ● | 下游 pinctrl-tuna 提取 |
| P4 | interconnect: qcom: tuna RPMh | linux | NoC 节点/带宽表 | ● | 下游 tuna.c 提取 |
| P5 | soc: qcom: rpmhpd tuna 数据表 + GDSC 描述 | linux | 电源域表 | ● | 原厂 DT 电源域枚举 |
| P6 | arm64: dts: qcom: sm8735.dtsi + xiaomi-onyx.dts（骨架） | linux | CPU/GIC/时钟/pinctrl/UFS/USB/按键最小集 | ● | M1 门禁 |
| P7 | phy: qcom: QMP UFS niobe 初始化表 | linux | `qcom,sm8735-qmp-ufs-phy`（命名待定）serdes/tx/rx/pcs 表 | ● | 下游 PHY 参数；HS 速率实测 |
| P8 | phy: qcom: QMP combo / eUSB2 tuna 表 | linux | USB3/DP PHY（DP 是否启用待确认） | ● | ssphy disabled 原因确认 |
| P9 | drm/msm: Adreno 825 catalog 条目 | linux | chip id `0x44030000`、GMU chipid、zap 固件、protect/nonctxt 表、speedbin | ● | GMU/zap 参数来源；禁止照抄 829 |
| P10 | drm/msm: tuna DPU catalog + DSI PHY 配置 | linux | DPU 版本确认（第三方“v10”线索须复核）、catalog/ PHY 表 | ● | 显示参数全集 |
| P11 | drm/panel: AU655 板级面板驱动 | linux | mode/DSC/初始化序列/电源/背光（DDIC 确认后选模板） | ● | DDIC 型号；dtbo 解包 |
| P12 | input: NT38771 SPI THP 接口（驱动或 uapi） | linux | 固件下载、帧读取、模式切换；解码留用户态守护进程 | ● | 帧格式/几何复核；ini 语义 |
| P13 | Bluetooth: hci_qca orne（WCN7750）soc 条目 | linux | soc 类型、compatible `qcom,wcn7750-bt`、固件命名 `ornbtfw10/ornnv10` 映射、serdev 节点 | ● | UART 路径/波特率/MAC 来源实测；禁用 hmt*20 |
| P14 | power: bq27xxx 适配 onyx | linux | compatible 处理（`ti,bq27z561_master` 是否加 fallback 须与维护者讨论）、属性语义核对 | ● | current_now 符号/capacity 语义标定 |
| P15 | ASoC: WCD9378 mobile 跟踪/补 MBHC-EAR | linux | 跟踪 v3 系列合并；缺项补丁需 Fairphone/eliza 形态对照 | ○→● | 上游系列状态；onyx 熔丝确认 |
| P16 | ASoC: AW882xx PID 适配 / SIA91xx 新驱动 / tuna 声卡+UCM | linux + alsa-ucm-conf | PID 判别后决定加 PID 或新驱动；SIA91xx 寄存器表来源是硬门槛 | ● | PID/分工/ACF 判别 |
| P17 | wifi: ath12k WCN7750 可行性 RFC | linux | 先核固件形态/总线/Retroid 分支；无固件配合不承诺 | ● | 固件布局判别；Qualcomm 态度 |
| P18 | media: camss SM8735 资源 + 传感器驱动 | linux | 传感器型号确认后逐颗；仅 RAW 预期 | ● | 传感器枚举 |
| P19 | remoteproc: tuna ADSP/CDSP/MPSS 描述 | linux | 固件名/carveout/PAS 序列 | ● | 固件清单；modem 单独立项 |
| P20 | Mesa: 825 KGSL id 覆盖确认/补丁 | mesa | 确认 `0xffff44030000` 对 KGSL backend 匹配；必要时加裸 id 条目 | ● | 轨 A Turnip 实测 |
| P21 | postmarketOS: device-xiaomi-onyx 包 | pmaports | M3 后提交 testing 包（内核/固件/deviceinfo） | ● | 主线桌面门禁 |
| P22 | linux-firmware: onyx 固件清单核对 | linux-firmware | BT 固件已有 WCN7750 条目；GPU zap/ADSP 等可再分发性逐项确认 | ○ | 固件再分发许可确认 |

## 6. 风险与未解

1. **平台参数来源单薄**：时钟/PHY/电源域/OPP 数值只能从下游源码与原厂 DT 提取，无 datasheet 公开证据；提取错误表现为 probe 失败或硬件异常，须逐项实测。
2. **PMIC/电池身份未知**：充电 buck 本体、电池型号/曲线未确认前，主线轨电源工作只能只读。
3. **WLAN/相机/modem 可能永久缺席主线**：三者都依赖闭源栈或未公开固件形态；长期双系统（轨 A 承担三者）是现实预期，不是失败。
4. **ADSP 共享单点**：audiopd/charger_pd/sensorspd 同核，主线轨 remoteproc bring-up 一次影响音频/PD/传感器，须整体验收。
5. **双供硬件**：面板 42_02_0a/36_02_0b、触摸 tm/csot 本机组合未知；主线 DTS/驱动须支持双供识别，不能写死一供。
6. **上游命名与维护者共识**：sun/tuna/sm8735 命名、compatible 形式须先与 linux-arm-msm 沟通，避免整系列返工。
7. **固件再分发**：zap/ADSP/WLAN 固件的 linux-firmware 收录许可未知，影响 pmaports/NixOS 分发形态。

## 7. 下一步（主机侧优先）

1. M0 资产：落实同版本固件样本来源，离线解包 DTB/dtbo/vendor_boot，产出参数资产清单（面板/THP/ACDB/电池/PMIC 判别）。
2. 跟踪上游：SM8735/tuna 系列、WCD9378 mobile 合并、ath12k WCN7750、drm/msm 825 条目、Retroid Eliza 分支源码核对。
3. 轨 A 先行：KMI/CRC 全量比对与 L0 最小系统（既有路线），为主线轨积累帧录制/曲线/遥测数据。
4. 命名预沟通材料准备（P1 binding 草案），真机验证前只作 RFC。

## 8. 来源清单（URL + commit + 访问日期 2026-12-24）

- 本项目：`RESEARCH_INDEX.md`；`docs/hardware/DRIVER_FEASIBILITY_PHASE2.md`（主线 HEAD `204d9a62…` 稀疏核对、yupei/sheng/MiCode/pmaports commit 表）；`docs/hardware/PANEL_TOUCH_DEEPDIVE.md`（tuna 时钟/pinctrl/互连下游源码、hakios 参数线索）；`docs/hardware/AUDIO_CHARGING_DEEPDIVE.md`（WCD9378 mobile v3、hl7603 定性、G-A/G-C 门禁）；`docs/kernel/KERNEL_REUSE_FEASIBILITY.md`（ACK 基线 `8d05d8f2439f6a6659b324db458b27fb2f53bb50`、KMI 结论）。
- 主线：https://github.com/torvalds/linux @ `82b2a2eebcde98efd5791b269cb9b037b57da4f9`（2026-12-24 ls-remote + 稀疏树 grep，范围见 §1.1）。
- yupei：https://github.com/KoryoSony/arch-xiaomi-pad8 @ `623f98275210b5e65109da1f2cb65686551eaf56`（ls-remote 复核未变）。
- sheng：https://github.com/DotRedstone/nixos-sheng @ `aa082a774b258997f7a8e2ca80be10e26ea19556`；https://github.com/DotRedstone/linux-sheng @ `3ad46e68109dedfde324dbbce55dbafe7631a649`（ls-remote 复核未变）。
- pmaports：https://gitlab.com/postmarketOS/pmaports @ `817ed870e92a64963d926354fb74c75090811fcc`（ls-remote 复核未变；设备目录结论引既有报告 API 枚举）。
- MiCode：https://github.com/MiCode/Xiaomi_Kernel_OpenSource `onyx-v-oss` @ `58e48d87fdc02f1e2978547f75ea524962217cc5`（引既有报告）。
- 邮件列表/第三方（2026-12-24 搜索）：drm-msm-next pull（a829/a753、无 825）https://lore.kernel.org/linux-arm-msm/CACSVV00d6_s2AJV3DEySSA2h5U0brp8mFmrM_41rfYdU2J-vug@mail.gmail.com/T/ ；WCN7750 BT 固件合并 https://lore.kernel.org/all/e2681e20-cfda-469a-94df-8f80f4cf56fc@oss.qualcomm.com/T/ ；Retroid Eliza WCN7750 记录 https://www.onyxretrocorner.com/retroid-mainline-linux-7-3 （第三方站点，未核源码）；hakios-onyx https://github.com/defixoff/hakios-onyx （XNU，非 Linux 证据）。

> 本路线图为云端只读研究，未接触设备、未执行任何刷写/分区操作。onyx 本机 Linux 功能验证为零；M 阶段门禁逐项通过前，不得声称主线已支持 onyx 任一子系统。

## 9. V4 追加（2026-12-24 约 12:06 Asia/Shanghai，append-only）

> 本节承接 §0–§8 与 [STAGE_REPORT_V4_2026-12-24.md](docs/STAGE_REPORT_V4_2026-12-24.md)、[DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md) 口径。历史正文未改写；与上文冲突处以本节为准。主机侧离线/静态/合成证据不折算为 M 阶段门禁进度：onyx 本机 Linux 功能验证仍为零，探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。本节不授权任何设备动作。

### 9.1 路线与门禁不变，关键路径仍无结果

- 双轨策略（§3）、M0–M7 阶段与门禁（§4）、不混搭纪律、L0 冻结均不变。轨 A 仍是近期唯一交付路线，轨 B 仍是长期上游化项目；工具/设计专题完成度不得折算为 KMI/供给/恢复/探针门禁进度。
- 本节时点实查：`artifacts/kmi-candidate-2026-12-24/` 仍为空（无候选 symvers/protected 两表，不预称 KMI 通过，签名三选一不得默认）；`firmware/vendor-odm-manifest.tsv` 仍不存在（供给未闭包 R-070）。三道未跨之门不变：① 候选 symvers+protected 交集 ② ★备份+异地 ③ 绑哈希探针授权；决策队列五步顺序不变，② 为当前唯一需用户拍板项。
- 用户 11:59 说明本机为官改系统（改动很少、底层与官方通用）：官方同版本样本继续作离线分析基线合理，但不证明 U1 逐字节等同，super 3.5 GiB 尾部仍禁用、R-004 不整体关闭、OTA 单独评估、★门禁不豁免（见 [SUPER_CAUSE_2026-12-24.md](docs/hardware/SUPER_CAUSE_2026-12-24.md) §8）。主线 DTS/参数资产源自官方样本与只读采集，引用时须带此口径。

### 9.2 M0 资产冻结：离线层大部推进，未整体关闭

- 样本侧资产已大幅落盘：同版本官方 Fastboot 包核验、925 条 `.ko` 清单、KMI 样本侧 CRC 全等（候选 symvers 待构建）、dtbo 面板/触摸/热区/reserved-memory 全扫、vbmeta 链与启动链区段冻结表。M0 仍未关闭：候选构建、vendor/odm 供给 manifest、hashtree 仍 2/8（执行准备完成 ≠ 执行）、本机区段哈希采集未授权。
- 固件需求侧已定版、供给侧未闭包：632 canonical `.ko`、369 个固件文件名 token、`.mdt` 分段契约与对账脚本就绪，但解包树内固件文件为零、真实供给对账待 manifest（[FIRMWARE_CLOSURE_2026-12-24.md](docs/hardware/FIRMWARE_CLOSURE_2026-12-24.md)、[VENDOR_SUPPLY_2026-12-24.md](docs/hardware/VENDOR_SUPPLY_2026-12-24.md)、[MDT_SEGMENTS_2026-12-24.md](docs/hardware/MDT_SEGMENTS_2026-12-24.md)）。P19/P22 的固件名/carveout/再分发清单在供给闭包前不得写死。
- reserved-memory 离线子项关闭：dtbo 合并后固定 46 项约 664.3 MiB，含 `shm@fb400000` 4 MiB、qseecom 池 20→200 MiB 修正、splash 43 MiB，与 FD/内核/initrd 无重叠；运行时合并仍未证，M1 carveout 验收不因此免除（[RESERVED_DTBO_2026-12-24.md](docs/hardware/RESERVED_DTBO_2026-12-24.md)）。
- 热管理离线子项关闭：合并 87 个 thermal zone，板级 NTC 12 区全为 125 °C 占位 trip 且无 cooling-maps，`batt_therm`≠`charger_therm`，无 skin zone。§1.2「45 个 thermal zone」为早期枚举口径，以本节为准；占位 trip 禁作电池温度/标定依据，battery-guard 须自有阈值且 overlay 丢失时 fail-closed（[THERMAL_DTBO_2026-12-24.md](docs/hardware/THERMAL_DTBO_2026-12-24.md)）。

### 9.3 平台/外围增量（修正 §1、§5、§6 相应表述）

- **主线骨架已落草案、未编译**：`docs/kernel/mainline/sm8735.dtsi`（16 节点全 disabled、27 TODO）+ `xiaomi-onyx.dts` 骨架 + 面板/触摸草案（6 节点 disabled、36 TODO，未被板级 DTS 引用），P1–P22 明细见 [MAINLINE_PATCH_SERIES_DETAIL.md](docs/kernel/MAINLINE_PATCH_SERIES_DETAIL.md)。无 dtc 编译、无真机验证，不得称 M1 已启动验收；数值仍禁止照抄他机。
- **面板身份本机闭合、双供纪律不变**：本机为 `mdss_dsi_o10u_42_02_0a_dsc_vid`（42 供应商、4316 B on-command 变体），三重佐证；不得写死 42 为全机型事实，DDIC、tm/csot 映射、strap 电平仍未知，P11 前置未解除（[PANEL_IDENTITY_2026-12-24.md](docs/hardware/PANEL_IDENTITY_2026-12-24.md)、[DTBO_PANEL_TOUCH_2026-12-24.md](docs/hardware/DTBO_PANEL_TOUCH_2026-12-24.md)）。§6.5「本机组合未知」收窄为本机已定、双供识别仍须支持。
- **GPU/Mesa 表述收窄**：裸 chipid `0x44030000` 与 Mesa 主线 825 条目经 fuse 通配匹配，yupei 一行补丁对主线不再必需（源码依据，非真机）；但 pin nixpkgs 的 Mesa 26.3.3 无 825 条目，回移草案 checker 9/0 未应用/未构建，M0 路径 A 回移 vs B 整 pin 升级待决。P20 须带版本范围引用。Gallium 上游无 KGSL backend，GL 只能走 Zink→Turnip（[TURNIP_ID_2026-12-24.md](docs/hardware/TURNIP_ID_2026-12-24.md)、[MESA_PIN_2026-12-24.md](docs/nixos/MESA_PIN_2026-12-24.md)、[GALLIUM_ID_2026-12-24.md](docs/hardware/GALLIUM_ID_2026-12-24.md)、[ZINK_ROUTE_2026-12-24.md](docs/hardware/ZINK_ROUTE_2026-12-24.md)）。`gen80600_gmu.bin` 本体未定位、zap reserved 区须保留，P9 前置未解除（[GPU_OFFLINE_2026-12-24.md](docs/hardware/GPU_OFFLINE_2026-12-24.md)）。
- **ADSP/传感器/音频**：内核侧链样本侧可组装，但 dspso/NON-HLOS/pd-mapper/adsprpcd/rfsa/reserved-memory/UEFI 交接态使 H-PD-2 BLOCKED，§6.4 共享单点不变（[ADSP_CHAIN_2026-12-24.md](docs/hardware/ADSP_CHAIN_2026-12-24.md)）。AP 侧传感器节点零命中、SSC 推断加强；haptics 双件、NFC 型号、指纹节点已枚举（[SENSORS_OFFLINE_2026-12-24.md](docs/hardware/SENSORS_OFFLINE_2026-12-24.md)）。SIA9187 定版、AW882xx 配对、无线充电未装、hl7603 倾向面板 HBM boost（[AUDIO_CHARGING_OFFLINE_2026-12-24.md](docs/hardware/AUDIO_CHARGING_OFFLINE_2026-12-24.md)）；P15/P16 仍需真机。
- **UFS/USB/其余外围**：UFS PHY 变体 `phy-qcom-ufs-qmp-v4-niobe` 须手动加入、`ufs_ffu` 排除 L0，P7 不变（[UFS_OFFLINE_2026-12-24.md](docs/hardware/UFS_OFFLINE_2026-12-24.md)）。USB 角色/PD 四轴分离、L0 仅 peripheral+sink+被动 5V（[USB_ROLE_PD_2026-12-24.md](docs/hardware/USB_ROLE_PD_2026-12-24.md)）。IR/LED 为 L2 only（[IR_LED_2026-12-24.md](docs/hardware/IR_LED_2026-12-24.md)）；相机/modem 排除 L0/L1、L2 单独立项，负验收已定（[CAMERA_MODEM_EXCLUSION_2026-12-24.md](docs/hardware/CAMERA_MODEM_EXCLUSION_2026-12-24.md)），§6.3 长期双系统预期不变。
- **电池身份部分闭合**：本机电池型号 `O10U_7550mah_90w`、设计 7550 mAh、双供 atl/lwn；供应商未知，`charge_full`/循环/健康度不自洽，不得宣称衰减或据此标定 battery-guard。§6.2 收窄为 PMIC/充电 buck 本体与曲线标定仍未知，主线轨电源仍只读+守护。
- **上游沟通未发送**：[UPSTREAM_DRAFT_2026-12-24.md](docs/UPSTREAM_DRAFT_2026-12-24.md)（U-01..U-18、三份英文草案）为草案 only，发送须用户逐项批准账号/目标/文本/公开范围；P1 命名预沟通未发生，不得称已与维护者达成共识。

### 9.4 下一步（主机侧优先，承 §7）

1. 等候选构建结果：stock/fragment symvers 分别核验 + protected 交集归档后，才谈 KMI 关闭与签名三选一；失败/OOM/CRC 不符如实登记，不静默换基线。
2. 供给闭包：vendor/odm manifest 落盘后跑 mdt/固件对账；hashtree 全六分区仅 exit 0 `PASS_STATIC_ONLY` 才记 8/8，FEC 仍未验。
3. 主线骨架仅作草案维护：补 dtc 编译检查前不扩节点数值；P1 命名材料保持 RFC，未经批准不外发。
4. 轨 A 资产继续喂轨 B：THP 帧录制/校准、充电曲线、遥测对照均待探针授权后积累，合成证据不替代真机数据。

## 10. V5 追加（2026-12-24 约 12:09 Asia/Shanghai，append-only）

> 本节承接 §9 V4 与 [STAGE_REPORT_V5_2026-12-24.md](docs/STAGE_REPORT_V5_2026-12-24.md)、[BRIEFING_V5_2026-12-24.md](docs/BRIEFING_V5_2026-12-24.md)、[CONSISTENCY_V5_2026-12-24.md](docs/audit/CONSISTENCY_V5_2026-12-24.md) 口径。历史正文未改写；冲突处以本节为准。主机侧离线/静态/合成证据不折算为 M 阶段门禁进度：onyx 本机 Linux 功能验证仍为零，探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。本节不授权任何设备动作。

### 10.1 路线与门禁不变，关键路径仍无结果

- 双轨策略（§3）、M0–M7 门禁（§4）、不混搭纪律、L0 冻结均不变；轨 A 仍是近期唯一交付路线，轨 B 仍是长期上游化项目。V4 后增量为文档集成 / 判据机检化 / 决策材料层，无新增二进制物料、无门禁跨越。
- 本节时点实查（约 12:09 CST）：`artifacts/kmi-candidate-2026-12-24/` 仍为空（无候选 symvers/protected 两表，不预称 KMI，签名三选一不得默认）；`firmware/vendor-odm-manifest.tsv` 仍不存在（供给未闭包 R-070）。三道未跨之门与决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。
- 官改口径承 §9.1：官方同版本样本继续作离线基线，不证明 U1 逐字节等同，super 3.5 GiB 尾部禁用、R-004 不整体关闭、OTA 单独评估、★门禁不豁免；主线 DTS/参数资产引用须带此口径。

### 10.2 M0 资产增量（未关闭项不变）

- M0 仍未整体关闭：候选构建、vendor/odm 全量供给 manifest、hashtree 8/8、本机区段哈希采集（未授权）仍开放；固件需求侧定版（369 token、mdt 契约）而供给侧未闭包，P19/P22 固件名/carveout/再分发清单在供给闭包前不得写死。
- vendor/odm 音频清单已落盘（[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)，370 行、提取链自校验、odm Fluence 双套 ACDB、AW+SIA 双功放同路径协同），为供给侧部分资产，不替代全量 manifest、不关闭 R-070；ACDB 禁跨机型/跨套混用，P15/P16 仍需真机，L0 音频 OUT 不变。
- dtbo reserved-memory / thermal 判据已机检化并接回归（自测 9/9、11/11，真实样本 SKIP），battery-guard 阈值登记与合成模型一致；离线子项关闭口径承 §9.2，运行时合并、热区可读性与阈值标定不免除，占位 trip 禁作标定依据。
- hashtree 真实六分区执行中（`firmware/scratch-hashtree/super.img` 约 12:09 CST 约 2.9 GB 仍增长、未出结果），仍记 **2/8**；部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，FEC 仍未验，G-D5 未关闭。

### 10.3 平台/外围口径维持 §9.3

- 主线骨架草案未编译（16 节点 disabled/27 TODO + 面板触摸草案），不称 M1 验收，数值禁止照抄他机；本机面板 `o10u_42_02_0a` 闭合但双供识别纪律、DDIC 未知不变。
- GPU/Mesa 版本范围引用不变：主线含 825 条目、pin 26.3.3 无，回移草案 checker 9/0 待 M0 定版，GL 只能 Zink→Turnip，`gen80600_gmu.bin` 未定位、zap 区保留。
- ADSP H-PD-2 BLOCKED、传感器 SSC 推断、SIA9187 定版、UFS niobe PHY 手动加入、IR/LED L2、相机/modem 排除 L0/L1、电池供应商/曲线标定未知、上游草案未发送（P1 命名未沟通）均不变。
- 计数带时点：回归 DV 约 12:07 CST 实跑 80/0/9、证据哈希 55/0/1，研究包 299 条目 `3658d883…8100` 同卷不满足异地；登记漂移 R-072 不关闭。

### 10.4 下一步（承 §9.4）

1. 等候选构建结果并归档 symvers/protected 交集后，才谈 KMI 关闭与签名三选一；失败/OOM/CRC 不符如实登记。
2. 全量 manifest 落盘后跑固件/mdt 对账；hashtree 以全六 `PASS_STATIC_ONLY` 为唯一 8/8 判据。
3. 主线骨架仅作草案维护，补 dtc 编译检查前不扩节点数值；上游材料保持 RFC，未经用户逐项批准不外发。
4. 轨 A 真机资产（THP 帧/充电曲线/遥测对照）待探针授权后积累，合成证据不替代。

## 11. V6 追加（2026-12-24 约 12:12 Asia/Shanghai，并行 GJ，append-only）

> 本节承接 §10 V5 与 [STAGE_REPORT_V6_2026-12-24.md](docs/STAGE_REPORT_V6_2026-12-24.md)、[BRIEFING_V6_2026-12-24.md](docs/BRIEFING_V6_2026-12-24.md)、[CONSISTENCY_V6_2026-12-24.md](docs/audit/CONSISTENCY_V6_2026-12-24.md) 口径。历史正文未改写；冲突处以本节为准。主机侧离线/静态/合成证据不折算为 M 阶段门禁进度：onyx 本机 Linux 功能验证仍为零，探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。本节不授权任何设备动作。

### 11.1 路线与门禁不变，关键路径仍无结果

- 双轨策略（§3）、M0–M7 门禁（§4）、不混搭纪律、L0 冻结均不变；轨 A 仍是近期唯一交付路线，轨 B 仍是长期上游化项目。V5 后增量为看板回填/报告简报/一致性审计与 dropbear EQ-1 主机侧执行，无主线门禁跨越。
- 本节时点实查（约 12:12 CST）：`artifacts/kmi-candidate-2026-12-24/` 仍为空（无候选 symvers/protected 两表，不预称 KMI，签名三选一不得默认）；`firmware/vendor-odm-manifest.tsv` 仍不存在（供给未闭包 R-070）。三道未跨之门与决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。
- 官改口径承 §9.1/§10.1：官方同版本样本继续作离线基线，不证明 U1 逐字节等同，super 3.5 GiB 尾部禁用、R-004 不整体关闭、OTA 单独评估、★门禁不豁免；主线 DTS/参数资产引用须带此口径。

### 11.2 M0 资产增量（未关闭项不变）

- M0 仍未整体关闭：候选构建、vendor/odm 全量供给 manifest、hashtree 8/8、本机区段哈希采集（未授权）仍开放；固件需求侧定版（369 token、mdt 契约）而供给侧未闭包，P19/P22 固件名/carveout/再分发清单在供给闭包前不得写死。
- vendor/odm 音频清单定版承 §10.2（370 行、odm Fluence 双套 ACDB 选套未知、vendor 参考 SKU 禁混用、`aw882xx_acf.bin`/`sipa.bin` 定版、AW PID 未知、AW+SIA 双功放同路径协同、ADSP 固件本体不在 vendor/odm 故 H-PD-2 仍 BLOCKED，见 [VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）；为供给侧部分资产，不替代全量 manifest、不关闭 R-070，P15/P16 仍需真机，L0 音频 OUT 不变。
- dtbo reserved/thermal 判据机检化、battery-guard 阈值登记承 §10.2；运行时合并、热区可读性与阈值标定不免除，占位 trip 禁作标定依据。
- hashtree 真实六分区仍执行中（`firmware/scratch-hashtree/super.img` 约 12:12 CST 约 4.4 GB 仍增长、未出结果），仍记 **2/8**；部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，FEC 仍未验，G-D5 未关闭。

### 11.3 平台/外围口径维持 §9.3 / §10.3

- 主线骨架草案未编译（16 节点 disabled/27 TODO + 面板触摸草案），不称 M1 验收，数值禁止照抄他机；本机面板 `o10u_42_02_0a` 闭合但双供识别纪律、DDIC 未知不变。
- GPU/Mesa 版本范围引用不变：主线含 825 条目、pin 26.3.3 无，回移草案 checker 9/0 待 M0 定版，GL 只能 Zink→Turnip，`gen80600_gmu.bin` 未定位、zap 区保留。
- ADSP H-PD-2 BLOCKED、传感器 SSC 推断、SIA9187 定版、UFS niobe PHY 手动加入、IR/LED L2、相机/modem 排除 L0/L1、电池供应商/曲线标定未知、上游草案未发送（P1 命名未沟通）均不变。
- 计数带时点：回归 80/0/9 已多跑实测（约 12:07–12:08 CST，9 SKIP 不折入）、证据哈希同步窗口 55/0/1；研究包持续滚动（FT 304 条目后又续增），指针以登记处现行口径为准，同卷不满足异地；登记漂移 R-072 不关闭。

### 11.4 下一步（承 §10.4）

1. 等候选构建结果并归档 symvers/protected 交集后，才谈 KMI 关闭与签名三选一；失败/OOM/CRC 不符如实登记。
2. 全量 manifest 落盘后跑固件/mdt 对账；hashtree 以全六 `PASS_STATIC_ONLY` 为唯一 8/8 判据。
3. 主线骨架仅作草案维护，补 dtc 编译检查前不扩节点数值；上游材料保持 RFC，未经用户逐项批准不外发。
4. 轨 A 真机资产（THP 帧/充电曲线/遥测对照）待探针授权后积累，合成证据不替代。

## 12. V7 追加（2026-12-24 约 12:14 Asia/Shanghai，并行 GV，append-only）

> 本节承接 §11 V6 与 [STAGE_REPORT_V7_2026-12-24.md](docs/STAGE_REPORT_V7_2026-12-24.md)、[BRIEFING_V7_2026-12-24.md](docs/BRIEFING_V7_2026-12-24.md)、[CONSISTENCY_V7_2026-12-24.md](docs/audit/CONSISTENCY_V7_2026-12-24.md) 口径。历史正文未改写；冲突处以本节为准。主机侧离线/静态/合成证据不折算为 M 阶段门禁进度：onyx 本机 Linux 功能验证仍为零，探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。本节不授权任何设备动作。

### 12.1 路线与门禁不变，关键路径仍无结果

- 双轨策略（§3）、M0–M7 门禁（§4）、不混搭纪律、L0 冻结均不变；轨 A 仍是近期唯一交付路线，轨 B 仍是长期上游化项目。V6 后增量为看板 V7 回填/报告简报/一致性审计与登记同步，无主线门禁跨越。
- 本节时点实查（约 12:14 CST）：`artifacts/kmi-candidate-2026-12-24/` 仍为空（无候选 symvers/protected 两表，不预称 KMI，签名三选一不得默认）；`firmware/vendor-odm-manifest.tsv` 仍不存在（供给未闭包 R-070）。三道未跨之门与决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。
- 官改口径承 §9.1/§10.1/§11.1：官方同版本样本继续作离线基线，不证明 U1 逐字节等同，super 3.5 GiB 尾部禁用、R-004 不整体关闭、OTA 单独评估、★门禁不豁免；主线 DTS/参数资产引用须带此口径。

### 12.2 M0 资产增量（未关闭项不变）

- M0 仍未整体关闭：候选构建、vendor/odm 全量供给 manifest、hashtree 8/8、本机区段哈希采集（未授权）仍开放；固件需求侧定版（369 token、mdt 契约）而供给侧未闭包，P19/P22 固件名/carveout/再分发清单在供给闭包前不得写死。
- vendor/odm 音频清单定版承 §11.2（370 行、odm Fluence 双套 ACDB 选套未知、vendor 参考 SKU 禁混用、`aw882xx_acf.bin`/`sipa.bin` 定版、AW PID 未知、AW+SIA 双功放同路径协同、ADSP 固件本体不在 vendor/odm 故 H-PD-2 仍 BLOCKED，见 [VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）；为供给侧部分资产，不替代全量 manifest、不关闭 R-070，P15/P16 仍需真机，L0 音频 OUT 不变。
- dtbo reserved/thermal 判据机检化、battery-guard 阈值登记承 §11.2；运行时合并、热区可读性与阈值标定不免除，占位 trip 禁作标定依据。
- hashtree 真实六分区仍执行中（`firmware/scratch-hashtree/super.img` 约 12:14 CST 约 5.8 GB 仍增长、未出结果），仍记 **2/8**；部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，FEC 仍未验，G-D5 未关闭。

### 12.3 平台/外围口径维持 §9.3 / §10.3 / §11.3

- 主线骨架草案未编译（16 节点 disabled/27 TODO + 面板触摸草案），不称 M1 验收，数值禁止照抄他机；本机面板 `o10u_42_02_0a` 闭合但双供识别纪律、DDIC 未知不变。
- GPU/Mesa 版本范围引用不变：主线含 825 条目、pin 26.3.3 无，回移草案 checker 9/0 待 M0 定版，GL 只能 Zink→Turnip，`gen80600_gmu.bin` 未定位、zap 区保留。
- ADSP H-PD-2 BLOCKED、传感器 SSC 推断、SIA9187 定版、UFS niobe PHY 手动加入、IR/LED L2、相机/modem 排除 L0/L1、电池供应商/曲线标定未知、上游草案未发送（P1 命名未沟通）均不变。
- 计数带时点：回归 80/0/9 已多跑实测（约 12:07–12:11 CST，9 SKIP 不折入）、证据哈希同步窗口 55/0/1；研究包 GH 版 308 条目登记已同步、此后可再滚动，指针以登记处现行口径为准，同卷不满足异地；登记漂移 R-072 不关闭。

### 12.4 下一步（承 §11.4）

1. 等候选构建结果并归档 symvers/protected 交集后，才谈 KMI 关闭与签名三选一；失败/OOM/CRC 不符如实登记。
2. 全量 manifest 落盘后跑固件/mdt 对账；hashtree 以全六 `PASS_STATIC_ONLY` 为唯一 8/8 判据。
3. 主线骨架仅作草案维护，补 dtc 编译检查前不扩节点数值；上游材料保持 RFC，未经用户逐项批准不外发。
4. 轨 A 真机资产（THP 帧/充电曲线/遥测对照）待探针授权后积累，合成证据不替代。

## 13. V8 追加（2026-12-24 约 12:16 Asia/Shanghai，并行 HJ，append-only）

> 本节承接 §12 V7 与 [STAGE_REPORT_V8_2026-12-24.md](docs/STAGE_REPORT_V8_2026-12-24.md)、[BRIEFING_V8_2026-12-24.md](docs/BRIEFING_V8_2026-12-24.md)、[STAGE_REPORT_V9_2026-12-24.md](docs/STAGE_REPORT_V9_2026-12-24.md)、[BRIEFING_V9_2026-12-24.md](docs/BRIEFING_V9_2026-12-24.md)、[CONSISTENCY_V8_2026-12-24.md](docs/audit/CONSISTENCY_V8_2026-12-24.md) 口径。历史正文未改写；冲突处以本节为准。主机侧离线/静态/合成/逻辑证据不折算为 M 阶段门禁进度：onyx 本机 Linux 功能验证仍为零，探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。本节不授权任何设备动作。

### 13.1 路线与门禁不变，关键路径仍无结果

- 双轨策略（§3）、M0–M7 门禁（§4）、不混搭纪律、L0 冻结均不变；轨 A 仍是近期唯一交付路线，轨 B 仍是长期上游化项目。V7 后唯一实质增量为轨 A 侧 dropbear EQ-2/EQ-3 逻辑冒烟关闭至 `SMOKE_LOGIC_ONLY`（见 §13.2），其余为看板/报告/一致性 V8 与登记同步，无主线门禁跨越。
- 本节时点实查（约 12:16 CST）：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项，无候选 symvers/protected 两表，不预称 KMI，签名三选一不得默认）；`firmware/vendor-odm-manifest.tsv` 仍不存在（供给未闭包 R-070）。三道未跨之门与决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。
- 官改口径承 §9.1/§10.1/§11.1/§12.1：官方同版本样本继续作离线基线，不证明 U1 逐字节等同，super 3.5 GiB 尾部禁用、R-004 不整体关闭、OTA 单独评估、★门禁不豁免；主线 DTS/参数资产引用须带此口径。

### 13.2 M0 资产增量（未关闭项不变）

- M0 仍未整体关闭：候选构建、vendor/odm 全量供给 manifest、hashtree 8/8、本机区段哈希采集（未授权）仍开放；固件需求侧定版（369 token、mdt 契约）而供给侧未闭包，P19/P22 固件名/carveout/再分发清单在供给闭包前不得写死。
- dropbear EQ-2/EQ-3 逻辑面关闭至 `SMOKE_LOGIC_ONLY`（[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)），为轨 A L0 SSH 逻辑资产；非 `SMOKE_PASS_T5`，S-C pin aarch64 身份/busybox 真件/真实钥源仍缺，不改变 M0/M 阶段判定，R-071 未关闭。
- vendor/odm 音频清单定版承 §11.2/§12.2（370 行、odm Fluence 双套 ACDB 选套未知、vendor 参考 SKU 禁混用、`aw882xx_acf.bin`/`sipa.bin` 定版、AW PID 未知、AW+SIA 双功放同路径协同、ADSP 固件本体不在 vendor/odm 故 H-PD-2 仍 BLOCKED，见 [VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）；为供给侧部分资产，不替代全量 manifest、不关闭 R-070，P15/P16 仍需真机，L0 音频 OUT 不变。
- dtbo reserved/thermal 判据机检化、battery-guard 阈值登记承 §11.2/§12.2；运行时合并、热区可读性与阈值标定不免除，占位 trip 禁作标定依据。
- hashtree 真实六分区仍执行中（`firmware/scratch-hashtree/super.img` 约 12:16 CST 实查 7,130,572,288 B 仍增长、未出结果），仍记 **2/8**；部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，FEC 仍未验，G-D5 未关闭。

### 13.3 平台/外围口径维持 §9.3 / §10.3 / §11.3 / §12.3

- 主线骨架草案未编译（16 节点 disabled/27 TODO + 面板触摸草案），不称 M1 验收，数值禁止照抄他机；本机面板 `o10u_42_02_0a` 闭合但双供识别纪律、DDIC 未知不变。
- GPU/Mesa 版本范围引用不变：主线含 825 条目、pin 26.3.3 无，回移草案 checker 9/0 待 M0 定版，GL 只能 Zink→Turnip，`gen80600_gmu.bin` 未定位、zap 区保留。
- ADSP H-PD-2 BLOCKED、传感器 SSC 推断、SIA9187 定版、UFS niobe PHY 手动加入、IR/LED L2、相机/modem 排除 L0/L1、电池供应商/曲线标定未知、上游草案未发送（P1 命名未沟通）均不变。
- 计数带时点：回归 GR 约 12:13–12:14 CST 实跑 80/0/9（链接 1070/0，9 SKIP 不折入）、证据哈希同步窗口 55/0/1（漂移可复发 R-072）；研究包 GS 版 312 条目登记已同步、此后可再滚动，指针以登记处现行口径为准，同卷不满足异地。

### 13.4 下一步（承 §12.4）

1. 等候选构建结果并归档 symvers/protected 交集后，才谈 KMI 关闭与签名三选一；失败/OOM/CRC 不符如实登记。
2. 全量 manifest 落盘后跑固件/mdt 对账；hashtree 以全六 `PASS_STATIC_ONLY` 为唯一 8/8 判据。
3. 主线骨架仅作草案维护，补 dtc 编译检查前不扩节点数值；上游材料保持 RFC，未经用户逐项批准不外发。
4. 轨 A 真机资产（THP 帧/充电曲线/遥测对照）待探针授权后积累，合成/逻辑证据不替代。

## 14. V9 追加（2026-12-24 约 12:18 Asia/Shanghai，并行 HT，append-only）

> 本节承接 §13 V8 与 [STAGE_REPORT_V10_2026-12-24.md](docs/STAGE_REPORT_V10_2026-12-24.md)、[BRIEFING_V10_2026-12-24.md](docs/BRIEFING_V10_2026-12-24.md)、[CONSISTENCY_V9_2026-12-24.md](docs/audit/CONSISTENCY_V9_2026-12-24.md) 口径。历史正文未改写；冲突处以本节为准。主机侧离线/静态/合成/逻辑证据不折算为 M 阶段门禁进度：onyx 本机 Linux 功能验证仍为零，探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。本节不授权任何设备动作。

### 14.1 路线与门禁不变，关键路径仍无结果

- 双轨策略（§3）、M0–M7 门禁（§4）、不混搭纪律、L0 冻结均不变；轨 A 仍是近期唯一交付路线，轨 B 仍是长期上游化项目。V8 后无实质增量，增量仅为看板回填、报告/简报 V10、一致性 V9、索引补收与研究包再滚动/登记同步，无主线门禁跨越。
- 本节时点实查（约 12:18 CST）：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项，无候选 symvers/protected 两表，不预称 KMI，签名三选一不得默认）；`firmware/vendor-odm-manifest.tsv` 仍不存在（供给未闭包 R-070）。三道未跨之门与决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。
- 官改口径承 §9.1/§10.1/§11.1/§12.1/§13.1：官方同版本样本继续作离线基线，不证明 U1 逐字节等同，super 3.5 GiB 尾部禁用、R-004 不整体关闭、OTA 单独评估、★门禁不豁免；主线 DTS/参数资产引用须带此口径。

### 14.2 M0 资产增量（未关闭项不变）

- M0 仍未整体关闭：候选构建、vendor/odm 全量供给 manifest、hashtree 8/8、本机区段哈希采集（未授权）仍开放；固件需求侧定版（369 token、mdt 契约）而供给侧未闭包，P19/P22 固件名/carveout/再分发清单在供给闭包前不得写死。
- dropbear EQ-2/EQ-3 逻辑面关闭至 `SMOKE_LOGIC_ONLY` 承 §13.2（[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)），为轨 A L0 SSH 逻辑资产；非 `SMOKE_PASS_T5`，S-C pin aarch64 身份/busybox 真件/真实钥源仍缺，不改变 M0/M 阶段判定，R-071 未关闭。
- vendor/odm 音频清单定版承 §11.2/§12.2/§13.2（370 行、odm Fluence 双套 ACDB 选套未知、vendor 参考 SKU 禁混用、`aw882xx_acf.bin`/`sipa.bin` 定版、AW PID 未知、AW+SIA 双功放同路径协同、ADSP 固件本体不在 vendor/odm 故 H-PD-2 仍 BLOCKED，见 [VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）；为供给侧部分资产，不替代全量 manifest、不关闭 R-070，P15/P16 仍需真机，L0 音频 OUT 不变。
- dtbo reserved/thermal 判据机检化、battery-guard 阈值登记承 §11.2/§12.2/§13.2；运行时合并、热区可读性与阈值标定不免除，占位 trip 禁作标定依据。
- hashtree 真实六分区仍执行中（`firmware/scratch-hashtree/super.img` 约 12:18 CST 实查 8,269,383,168 B 仍增长、未出结果），仍记 **2/8**；部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，FEC 仍未验，G-D5 未关闭。

### 14.3 平台/外围口径维持 §9.3 / §10.3 / §11.3 / §12.3 / §13.3

- 主线骨架草案未编译（16 节点 disabled/27 TODO + 面板触摸草案），不称 M1 验收，数值禁止照抄他机；本机面板 `o10u_42_02_0a` 闭合但双供识别纪律、DDIC 未知不变。
- GPU/Mesa 版本范围引用不变：主线含 825 条目、pin 26.3.3 无，回移草案 checker 9/0 待 M0 定版，GL 只能 Zink→Turnip，`gen80600_gmu.bin` 未定位、zap 区保留。
- ADSP H-PD-2 BLOCKED、传感器 SSC 推断、SIA9187 定版、UFS niobe PHY 手动加入、IR/LED L2、相机/modem 排除 L0/L1、电池供应商/曲线标定未知、上游草案未发送（P1 命名未沟通）均不变。
- 计数带时点：回归 GR 约 12:13–12:14 CST 实跑 80/0/9（链接 1070/0，9 SKIP 不折入）、证据哈希漂移后登记同步约 12:17 CST 复跑 55/0/1（漂移可复发 R-072）；研究包 HG 版 316 条目登记已同步、此后可再滚动，指针以登记处现行口径为准，同卷不满足异地。

### 14.4 下一步（承 §13.4）

1. 等候选构建结果并归档 symvers/protected 交集后，才谈 KMI 关闭与签名三选一；失败/OOM/CRC 不符如实登记。
2. 全量 manifest 落盘后跑固件/mdt 对账；hashtree 以全六 `PASS_STATIC_ONLY` 为唯一 8/8 判据。
3. 主线骨架仅作草案维护，补 dtc 编译检查前不扩节点数值；上游材料保持 RFC，未经用户逐项批准不外发。
4. 轨 A 真机资产（THP 帧/充电曲线/遥测对照）待探针授权后积累，合成/逻辑证据不替代。

## 15. V10 追加（2026-12-24 约 12:20 Asia/Shanghai，并行 IG，append-only）

> 本节承接 §14 V9 与 [STAGE_REPORT_V11_2026-12-24.md](docs/STAGE_REPORT_V11_2026-12-24.md)、[BRIEFING_V11_2026-12-24.md](docs/BRIEFING_V11_2026-12-24.md)、[CONSISTENCY_V10_2026-12-24.md](docs/audit/CONSISTENCY_V10_2026-12-24.md)、[VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md) 口径。历史正文未改写；冲突处以本节为准。主机侧证据不折算 M 门禁进度：onyx Linux 功能验证仍为零，探针 NO-GO、UNVERIFIED 禁刷不变。本节不授权任何设备动作。

### 15.1 路线与门禁不变

- 双轨、M0–M7、不混搭、L0 冻结不变；V9 后唯一实质增量为全量 vendor/odm manifest 落盘（约 12:20 CST 实查 719,991 B、6,196 行、SHA256 `ee15659f…e3ae`），无主线门禁跨越。候选目录仍空（0 项，无 symvers/两表，不预称 KMI）；三道门与决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。官改/super 尾部禁用、R-004 不整体关闭、OTA 单独评估不变。

### 15.2 M0 资产增量

- M0 仍未整体关闭：候选构建、hashtree 8/8、本机区段采集（未授权）仍开放；全量 manifest 落盘关闭供给清单本体一项，但 369 token 求交、NON-HLOS/BTFM/MODEM-FW/dspso 成员清单、`.mdt` 枚举、反向表未做，**R-070 不关闭**，P19/P22 不得写死。`gen80600_gmu.bin` 在表（取代 §14.3「未定位」表述），但供给存在 ≠ 运行时加载，zap 区保留、Mesa M0 待决不变；`bd_o10u.elf`/orne/`hmt*` 不在表内不得宣称 MISSING。
- dropbear 仍 `SMOKE_LOGIC_ONLY` 非 T5、R-071 未关闭；hashtree 执行中（scratch 约 12:20 CST 实查 9,708,922,368 B 仍增长）仍 **2/8**，仅全六 `PASS_STATIC_ONLY` 记 8/8，FEC 未验。
- 计数带时点：回归 GR 80/0/9、HN 79/1/9（登记漂移 FAIL，链接 1229/0），证据哈希 52/3/1，R-072 不关闭；研究包 HX 版 324 条目原子落盘、登记待同步，指针以登记处为准，同卷不满足异地。

### 15.3 下一步（承 §14.4）

1. 等候选构建并归档 symvers/protected 交集后才谈 KMI 关闭与签名三选一。
2. 跑 369 token 对账与独立镜像/`.mdt` 清单；hashtree 以全六 `PASS_STATIC_ONLY` 为唯一 8/8 判据。
3. 主线骨架草案维护、上游 RFC 未经逐项批准不外发；轨 A 真机资产待探针授权。
## 16. V11 追加（2026-12-24 约 12:23 Asia/Shanghai，并行 IU，append-only）

> 本节承接 §15 V10 与 [STAGE_REPORT_V13_2026-12-24.md](docs/STAGE_REPORT_V13_2026-12-24.md)、[BRIEFING_V13_2026-12-24.md](docs/BRIEFING_V13_2026-12-24.md)、[CONSISTENCY_V11_2026-12-24.md](docs/audit/CONSISTENCY_V11_2026-12-24.md)、[FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md) 口径。历史正文未改写；冲突处以本节为准。主机侧证据不折算 M 门禁进度：onyx Linux 功能验证仍为零，探针 NO-GO、UNVERIFIED 禁刷不变。本节不授权任何设备动作。

### 16.1 路线与门禁不变

- 双轨、M0–M7、不混搭、L0 冻结不变；V10 后实质增量为 369 token 对账完成（六类闭合 369，`INTERSECTION_DONE_SUPPLY_UNCLOSED`），无主线门禁跨越。候选目录约 12:23 CST 实查仍空（0 项，无 symvers/两表，不预称 KMI）；三道门与决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。官改/super 尾部禁用、R-004 不整体关闭、OTA 单独评估不变。

### 16.2 M0 资产增量

- M0 仍未整体关闭：候选构建、hashtree 8/8、本机区段采集（未授权）仍开放；对账关闭 vendor/odm 范围内的求交与反向表（未命中 302 件），但独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso）成员清单与重跑求交、`.mdt` 分段枚举、蓝牙 orne 供给实证未做，**R-070 不关闭**，P19/P22 不得写死。onyx 子集 SUPPLIED 11（含 gen80600 GMU、触摸双供、AW/SIA）仅路径级存在性，供给存在 ≠ 运行时加载，zap 区保留、Mesa M0 待决不变；WiFi 13/远程 12/蓝牙 2 预期他源不得宣称真缺失，aw882xx PID monitor 八件全无为新未决。
- dropbear 仍 `SMOKE_LOGIC_ONLY` 非 T5、R-071 未关闭；hashtree scratch 约 12:23 CST 实查 10,196,658,420 B 短时稳定但无全六结果，仍 **2/8**，仅全六 `PASS_STATIC_ONLY` 记 8/8，FEC 未验。
- 计数带时点：回归 IE 约 12:21–12:22 CST 实跑 80/0/9（链接 1298/0，证据哈希 55/0/1 同步窗口，R-072 不关闭）；研究包 HX 版 324 条目登记已同步，指针以登记处为准，同卷不满足异地。

### 16.3 下一步（承 §15.3）

1. 等候选构建并归档 symvers/protected 交集后才谈 KMI 关闭与签名三选一。
2. 独立镜像成员清单落盘后重跑求交、补 `.mdt` 枚举；hashtree 以全六 `PASS_STATIC_ONLY` 为唯一 8/8 判据。
3. 主线骨架草案维护、上游 RFC 未经逐项批准不外发；轨 A 真机资产待探针授权。

## 17. V12 追加（2026-12-24 约 12:25 Asia/Shanghai，并行 JJ，append-only）

> 本节承接 §16 V11 与 [STAGE_REPORT_V15_2026-12-24.md](docs/STAGE_REPORT_V15_2026-12-24.md)、[BRIEFING_V15_2026-12-24.md](docs/BRIEFING_V15_2026-12-24.md)、[CONSISTENCY_V13_2026-12-24.md](docs/audit/CONSISTENCY_V13_2026-12-24.md)、[FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md) 口径。历史正文未改写；冲突处以本节为准。主机侧证据不折算 M 门禁进度：onyx Linux 功能验证仍为零，探针 NO-GO、UNVERIFIED 禁刷不变。本节不授权任何设备动作。

### 17.1 路线与门禁不变

- 双轨、M0–M7、不混搭、L0 冻结不变；V11 后无实质增量、无主线门禁跨越，增量均为登记层回填与报告/简报/一致性更新。候选目录约 12:25 CST 实查仍空（0 项，无 symvers/两表，不预称 KMI）；三道门与决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。官改/super 尾部禁用、R-004 不整体关闭、OTA 单独评估不变。

### 17.2 M0 资产增量

- M0 仍未整体关闭：候选构建、hashtree 8/8、本机区段采集（未授权）仍开放；对账维持 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso）成员清单与重跑求交、`.mdt` 分段枚举、蓝牙 orne 供给实证未做，**R-070 不关闭**，P19/P22 不得写死。onyx 子集 SUPPLIED 11 仅路径级存在性，供给存在 ≠ 运行时加载，zap 区保留、Mesa M0 待决不变；aw882xx PID monitor 八件全无仍为未决。
- dropbear 仍 `SMOKE_LOGIC_ONLY` 非 T5、R-071 未关闭；hashtree scratch 约 12:25 CST 实查 10,196,658,420 B 但无全六结果，仍 **2/8**，仅全六 `PASS_STATIC_ONLY` 记 8/8，FEC 未验。
- 计数带时点：回归 IE 约 12:21–12:22 CST 实跑 80/0/9（链接 1298/0），证据哈希约 12:25 CST 复跑 55/0/1 同步窗口（R-072 不关闭）；研究包 IO 版 329 条目 / 11,280,999 B / `2940ef89…f85` 登记已同步，指针以登记处为准，同卷不满足异地。

### 17.3 下一步（承 §16.3）

1. 等候选构建并归档 symvers/protected 交集后才谈 KMI 关闭与签名三选一。
2. 独立镜像成员清单落盘后重跑求交、补 `.mdt` 枚举；hashtree 以全六 `PASS_STATIC_ONLY` 为唯一 8/8 判据。
3. 主线骨架草案维护、上游 RFC 未经逐项批准不外发；轨 A 真机资产待探针授权。

## 18. V13 追加（2026-12-24 约 12:48 Asia/Shanghai，并行 MP，append-only）

> 本节承接 §17 V12 与 [STAGE_REPORT_V21_2026-12-24.md](docs/STAGE_REPORT_V21_2026-12-24.md)、[BRIEFING_V21_2026-12-24.md](docs/BRIEFING_V21_2026-12-24.md)、[CONSISTENCY_V19_2026-12-24.md](docs/audit/CONSISTENCY_V19_2026-12-24.md)、[FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md) 口径。历史正文未改写；冲突处以本节为准。主机侧证据不折算 M 门禁进度：onyx Linux 功能验证仍为零，探针 NO-GO、UNVERIFIED 禁刷不变。本节不授权任何设备动作。

### 18.1 路线与门禁不变

- 双轨、M0–M7、不混搭、L0 冻结不变；V12 后实质增量为独立镜像清单+合并求交、hashtree 8/8、Nix 求值打通与主线 CPU/cpufreq 审计，但无主线门禁跨越。候选目录约 12:48 CST 实查仍空（0 项，无 symvers/两表，不预称 KMI）；三道门与决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。官改/super 尾部禁用、R-004 不整体关闭、OTA 单独评估不变。

### 18.2 M0 资产增量

- M0 仍未整体关闭：候选构建、本机区段采集（未授权）仍开放；hashtree 真实六分区+回归两分区 `PASS_STATIC_ONLY` 样本内部 **8/8**、G-D5 hashtree 部分关闭（FEC 未验、包内 CRC/MD5 另一半未关，只证样本内部自洽）。供给 369×六源合并求交 `SUPPLIED` 48 / `AMBIG` 2 / `EMBEDDED` 8 / `MISSING` 288，onyx 子集 27/2/1/8/11，R-070 推进至 **6/7 仍未满足**（mdt 完整性部分、子集 MISSING 11、RTP 映射、`/lib/firmware` 布局未决），P19/P22 不得写死，供给存在 ≠ 运行时加载。
- 主线草案增量（未编译、无 dtc）：CPU/PSCI/GIC 样本定版（timer PPI 12 纠正）、DT 无 OPP 表前提纠正、EPSS 硬件 cpufreq 与 SM8650 同构（同构 ≠ 寄存器兼容，clocks id 仍 TODO，不得抄 SM8650 id）；btqca WCN7750 orn 草案电压轨空表 TODO、不得构建启用。zap 区保留、Mesa M0 待决（路径 B 当前无可升目标）不变。
- dropbear pin 求值 2026.95 达标、`flake.lock` 已落仓，但可写 store/A2/S-C 未闭合，仍 `SMOKE_LOGIC_ONLY` 非 T5、R-071 未关闭。
- 计数带时点：回归 KT 约 12:40–12:41 CST 实跑 87/0/10（链接 1632/0），证据哈希 MC 约 12:45 CST 57/0/1（R-072 不关闭）；研究包 LS 版 402 条目登记已同步，指针以登记处为准，同卷不满足异地。

### 18.3 下一步（承 §17.3）

1. 等候选构建并归档 symvers/protected 交集后才谈 KMI 关闭与签名三选一。
2. mdt 完整性、子集 MISSING 11 去向、RTP 映射与 `/lib/firmware` 布局定版后才谈 R-070 关闭；FEC 抽样/全量投入属决策事项。
3. 主线骨架草案维护（clocks/电压轨 TODO 不得抄同构值）、上游 RFC 未经逐项批准不外发；轨 A 真机资产待探针授权。

## 19. V14 追加（2026-12-24 约 13:02 Asia/Shanghai，并行 NI，append-only）

> 本节承接 §18 V13 与 [STAGE_REPORT_V23_2026-12-24.md](docs/STAGE_REPORT_V23_2026-12-24.md)、[BRIEFING_V23_2026-12-24.md](docs/BRIEFING_V23_2026-12-24.md)、[CONSISTENCY_V20_2026-12-24.md](docs/audit/CONSISTENCY_V20_2026-12-24.md)、[MDT_COMPLETENESS_LQ_2026-12-24.md](docs/hardware/MDT_COMPLETENESS_LQ_2026-12-24.md) 口径。历史正文未改写；冲突处以本节为准。主机侧证据不折算 M 门禁进度：onyx Linux 功能验证仍为零，探针 NO-GO、UNVERIFIED 禁刷不变。本节不授权任何设备动作。

### 19.1 路线与门禁不变

- 双轨、M0–M7、不混搭、L0 冻结不变；V13 后实质增量为登录链闭合（MX qemu 目标件冒烟、ND 裁定 `SMOKE_PASS_T5`）、mdt 完整性判定与看板/登记回填，但无主线门禁跨越。候选目录约 13:02 CST 实查仍空（0 项，无 symvers/两表，不预称 KMI）；三道门与决策队列五步不变，②★备份+异地为当前唯一需用户拍板主项。官改/super 尾部禁用、R-004 不整体关闭、OTA 单独评估不变。

### 19.2 M0 资产增量

- M0 仍未整体关闭：候选构建、本机区段采集（未授权）仍开放；hashtree 样本内部 **8/8**、G-D5 hashtree 部分关闭维持（FEC 未验、包内 CRC/MD5 另一半未关，只证样本内部自洽）。供给 369×六源合并求交维持 `SUPPLIED` 48 / `AMBIG` 2 / `EMBEDDED` 8 / `MISSING` 288，onyx 子集 27/2/1/8/11；LQ 判定在表七集（adsp/cdsp/modem/wpss/三 `_dtb`）分段完整、编号跳号为空段，`wcnss/slpi/spss1t` 三集六源零供给未决，R-070 仍 **6/7 未满足**（子集 MISSING 11、RTP 映射、`/lib/firmware` 布局未决），P19/P22 不得写死，供给存在 ≠ 运行时加载。
- 主线草案维持 V13 口径（未编译、无 dtc）：CPU/PSCI/GIC 样本定版、DT 无 OPP 表、EPSS 同构（clocks id TODO，不得抄 SM8650）；btqca WCN7750 orn 草案电压轨 TODO 未填、不得构建启用，LR 电压轨审计结论以其原文/集成回填为准、本节不预称。zap 区保留、Mesa M0 待决（路径 B 当前无可升目标）不变。
- 登录链（轨 A 资产，非主线门禁）：MD tmpfs 会话 store、MO dropbear A2 身份 `SC_IDENTITY_READY_RUNTIME_ASSERTED`、MU 静态 busybox 15/15、MX 目标件回环登录成功、ND 裁定 `SMOKE_PASS_T5`；T5≠stage1 SSH 就绪，真实钥源/T4 derivation/A5 reproducibility 未关闭，qemu-user 不证 ACK 内核/gadget/NSS。MV 打包器默认 require 关闭无钥残余；MR `lsm=` 禁用 SELinux 待拍板（A/B/C 未代选）。
- 计数带时点：回归 LV/MS 约 12:52–12:56 CST 实跑 99/0/14，证据哈希 NC 约 13:00 CST 57/0/1（R-072 不关闭）；研究包 MZ 版 429 条目 / 11,576,456 B / `272fd0cc…d8` 本节复算一致、登记已同步，指针以登记处为准，同卷不满足异地。

### 19.3 下一步（承 §18.3）

1. 等候选构建并归档 symvers/protected 交集后才谈 KMI 关闭与签名三选一。
2. 子集 MISSING 11 去向、RTP 映射与 `/lib/firmware` 布局定版后才谈 R-070 关闭；FEC 抽样/全量投入属决策事项。
3. 主线骨架草案维护（clocks/电压轨 TODO 不得抄同构值）、上游 RFC 未经逐项批准不外发；轨 A 真机资产待探针授权。

## 2026-12-24 并行 NM：T5/FEC 口径回填（append-only，约 13:05 CST）

> 本节为追加当前口径，不改写上方历史；与上方「非
> `SMOKE_PASS_T5`、runtime 未跑、busybox 语法未实跑」
> 及「FEC 未验/只登记哈希」表述冲突时以本节为准。
> 主机侧登记 only，未碰设备。依据一致性 V21
> V21-05/V21-06：[CONSISTENCY_V21_2026-12-24.md](docs/audit/CONSISTENCY_V21_2026-12-24.md)。

- **T5 通过（MX/ND，取代 NB 段登录链口径）**：MX 以
  qemu-aarch64 实跑 MU 静态 busybox 目标件（`--list`、
  `grep -E`、`od -An -tx1`、隔离 netns 内 `ip` 配置+
  回读全过）与 MO pin dropbear 2026.95 aarch64 目标件
  （`-V`/`-h` 含 `-D` 等必需旗标、server+dbclient+
  busybox ash 回环登录成功、错钥拒绝）；ND 按 EK §6
  裁定 **`SMOKE_PASS_T5`**，身份升级为
  `SC_IDENTITY_READY_RUNTIME_ASSERTED`（A4 已回填）。
  依据 [QEMU_AARCH64_SMOKE_MX_2026-12-24.md](docs/nixos/QEMU_AARCH64_SMOKE_MX_2026-12-24.md)、
  [DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md](docs/nixos/DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md)。
- **T5 边界不变**：无单次运行在 aarch64 目标件跑完
  SMK 全矩阵（权限负例/双钥/`command=` 在 x86 同版本件
  完成，等价性靠同版本+src 967/967 逐文件相同）；
  qemu-user 不证 ACK 内核/vendor 模块/UDC/gadget/NSS/
  devtmpfs/熵源；reproducibility（A5）仍 not-run；
  SMK-10 sk 仍 BLOCKED。**T5 ≠ stage1 SSH 就绪**：
  真实唯一钥源（用户动作）、T4 derivation、闭包裁剪/
  32 MiB 对照、设备通道均未关闭，空钥 fail-closed 不变。
  R-071 版本门子项关闭、残余降为运行时面（见
  RISK_REGISTER NM 节），不新增风险编号。
- **FEC 抽样级实证（LX/NJ，取代「FEC 未验」口径）**：
  8 分区全部 `PASS_SAMPLED_ONLY`，合计 **32,836 /
  40,001,536 码字 parity 逐字节一致、零 mismatch**，
  每分区 FEC 哈希与 EC checkpoint 8/8 相等（输入绑定）。
  依据 [AVB_FEC_SAMPLED_LX_2026-12-24.md](docs/recovery/AVB_FEC_SAMPLED_LX_2026-12-24.md)。
  边界：`fec_verified=false` 不变、未抽 99.92% 未验证、
  纠错恢复未演练、全量验证需向量化/C 决策；G-D5
  hashtree 部分关闭、FEC 仅抽样级、CRC/MD5 半以 LU
  判定为准，**G-D5 不整体关闭**，不证信任根/U1/ARB/可刷。
- 三道未跨之门不变：① 候选 symvers CRC + protected
  交集（本节实查 `artifacts/kmi-candidate-2026-12-24/`
  仍空 0 项，不预称 KMI、签名三选一不得默认）；
  ② ★备份整镜像 + 异地快照（当前唯一需用户拍板主项，
  研究包 MZ 429 条目同卷快照不满足异地）；③ 绑镜像
  哈希的探针单独授权。探针 **NO-GO**、全部产物
  UNVERIFIED 禁止刷写不变；本节不授权任何设备动作，
  本次追加致证据登记漂移、R-072 不关闭。

## 2026-12-25 今晨口径回填（V23 修复，append-only）

FAIL-5 已用官方 clang r510928 清零（3905/3905、kmi-check 6344/6344）；探针 UKI v3（89 件供应商闭包）静态 ACCEPT；★A 集 7/7 整镜像采集+异地 Drive 加密快照完成，残余 B 集内容与 userdata 核心集（中继停滞，等 WiFi/USB）；L1 WiFi 推荐基线 75 件、显示/触控 93 件、音频 63 件、btqca .ko 静态通过；NixOS minimal 断言 2→0、全构建等 aarch64 builder。三门：①KMI CRC 闭合残余签名定版+运行时 ②★残余 B 集+userdata ③探针绑哈希授权未给。探针 NO-GO，UNVERIFIED 禁刷；本节取代此前「候选目录仍空/★为唯一待拍板」口径，历史正文保留不改。主线口径：L0 未过不进 L1，L1/L2 均为清单/静态预备。
