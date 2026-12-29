# ONYX-LINUX 面板 + 触摸深挖

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735 / `tuna`，Adreno 825，HyperOS 3 / Android 16，6.6.77 Android GKI）
- 面板：`<panel-cell-id>`，OLED 1280×2772（交接资料记录）；触摸：Novatek NT38771，SPI + Xiaomi THP，固件名 `novatek_nt38771_o10u_fw_tm.bin` / `novatek_nt38771_o10u_fw_csot.bin` 等（交接资料记录）
- 日期：2026-12-24（Asia/Shanghai）；全部来源访问日期同日
- 范围：公开免费、只读/主机侧。**未接触设备，未执行 fastboot/adb，未刷写、未写分区，未登录账号，未分享私人信息，未运行第三方代码**（浅克隆后仅纯文本 grep/阅读；GitHub API 触发限流后即停用该路径）。
- 前置阅读：`DRIVER_FEASIBILITY_PHASE2.md` §2.2（显示）、§2.3（触摸）、§2.10（USB）、§3（最小系统分层）；`RESEARCH_INDEX.md` 红线。
- 证据分级（与第二阶段报告统一）：`已验证（本项目）`（交接包只读枚举，枚举 ≠ 功能验证）/ `已验证（第三方）`（公开仓库记录的真机结果，本项目未复现）/ `源码依据`（2026-12-24 直接核对的公开源码树/commit）/ `理论兼容`（同核/同协议推导，未验证）/ `未知`（无足够证据，明确标注）。
- 红线执行：不因 SoC 相同认定面板/触摸兼容（yupei 同 SM8735 但面板/触摸 IC 均不同；sheng 为 SM8550）；UEFI/GOP 能点亮或识别显示 ≠ Linux DRM 驱动可用；第三方 onyx 本机记录（hakios-onyx，XNU 内核而非 Linux）只作参数线索，不作 Linux 可用证据。

## 0. 一句话结论

面板与触摸的**厂商路线（原厂 GKI + vendor 模块 + 原厂 DTB/dtbo）在驱动层都已有现成件**，真正的缺口不在「有没有驱动」而在：面板侧是 onyx 上 `msm_drm` 的 modeset/背光/双供识别与合成器配合**零实测**；触摸侧是 THP 原始帧的**坐标解码必须自写并按 onyx 几何标定**（框架有 yupei/sheng 先例，参数不可照抄）。**主线路线两项都缺**：无 AU655 面板驱动、无 SM8735/tuna 的 DPU/DSI PHY catalog 与 DTS、无 NT38771 驱动（主线 `novatek-nvt-ts` 只有 NT11205/NT36672A 的 I2C 形态）。无显示/无触摸的降级方案（USB gadget 网络+SSH、ramoops、盲操作规避）在同平台已有完整先例，是 L0 的既定路径而非备选。

---

## 1. 面板：<panel-cell-id> / DSI / DRM

### 1.1 onyx 原厂证据（交接包）

`已验证（本项目）`（硬件清单 §2.3、兼容矩阵 #22，第二阶段报告 §2.2 转引）：

- OLED 1280×2772、520 dpi（交接包口径；公开规格站称 6.83″、120 Hz、LTPS——`未知`以哪套为准，刷新率/VRR/HDR 均未在交接包中确认，见 §1.5）。
- panel cell 字符串 `<panel-cell-id>`；DSI 面板字符串 `qcom,mdss_dsi_o10u_42_02_0a_dsc_vid`，FDT 另有 `..._36_02_0b_dsc_vid` 备选，疑双供面板。
- FDT `/soc/qcom,mdss_mdp@ae00000` compatible `qcom,sde-kms`（下游 SDE，非主线 `qcom,*-mdss`）；`dsi_panel_pwr_supply_O10U`；bootargs 含 `msm_drm.oled_wp=...`（OLED 白点参数）。
- 显示驱动为 vendor 模块下游 `msm_drm`，内核 `CONFIG_DRM=y` 但 `# CONFIG_DRM_MSM is not set`。
- 第一阶段第三方记录：stock dtbo 把面板声明为 `dsi_cmd_mode`（自刷新 ABL 最后一帧）——与 FDT 的 `dsc_vid`（video 模式）口径不一致，**两种模式在原厂栈中如何切换 `未知`**；且这是 UEFI 阶段观察，不证明 Linux DRM 可用。

**关于「AU655」前缀**：`未知`。公开搜索未找到 `<panel-cell-id>` 的任何公开源码/数据手册命中（2026-12-24 网页搜索，见 §4）。不得凭 `AU` 前缀认定为 AU Optronics（AUO）面板：触摸固件与 THP 配置的双供后缀是 `tm`（天马）/`csot`（华星），与显示双供 `42_02_0a`/`36_02_0b` 对应（`理论兼容`推断，第二阶段报告已标注），提示面板供应商更可能是天马/CSOT 双供，`AU655...` 更像 cell/模组编码而非供应商型号。面板驱动 IC（DDIC）型号本身 `未知`——这是主线路线选型的第一信息缺口。

### 1.2 公开源码现状（2026-12-24 核对）

**主线内核**（torvalds/linux HEAD `c4a6ad67fcaf6744b69c18b4019d6e1a7a385308`，稀疏树文本核对，`源码依据`）：

- `drivers/gpu/drm/panel/` 无 AU655、无 o10u 相关驱动；唯一的 AUO 面板驱动是 `panel-auo-a030jtn01.c`（AU Optronics A030JTN01 TFT LCD，SPI 配置接口，与 onyx 的 DSI OLED 无关，不得以「同系列 AUO 面板」认定可复用）。同目录有 `panel-novatek-nt36532/nt36536/nt36672a/nt36850/nt37705/nt37801`、`panel-samsung-*`、`panel-visionox-*`、`panel-boe-*` 等——若日后确认 onyx DDIC 为 Novatek/Samsung/Visionox 某型号，这些是模板而非现成驱动。
- drm/msm DPU catalog（`drivers/gpu/drm/msm/disp/dpu1/catalog/`）至 `dpu_12_0_sm8750`、`dpu_12_2_glymur`、`dpu_12_4_eliza`、`dpu_13_0_kaanapali`；`msm_mdss.c` compatible 至 `qcom,kaanapali-mdss`/`qcom,eliza-mdss`/`qcom,glymur-mdss`/`qcom,milos-mdss`，**无 tuna/SM8735**。DSI PHY（`dsi/phy/dsi_phy.c`）compatible 至 `qcom,sm8750-dsi-phy-3nm`、`qcom,kaanapali-dsi-phy-3nm`、`qcom,milos-dsi-phy-4nm`，无 tuna。`arch/arm64/boot/dts/qcom/` 无 sm8735/tuna/sun 文件（grep 命中均为 samsung/fortuna 等无关字符串）。
- DSC 框架本身成熟：DPU DSC 编码、单 slice 拓扑修正（2026-11-30 lore 系列，Xiaomi MIX 4 单 DSI 单 slice DSC 面板实测）、video 模式 DSC 时序修正等均在上游演进——说明「单 DSI + DSC video 面板」在主线是已解决的**类别**，onyx 缺的是平台 catalog + 面板驱动 + DTS 三件套，不是框架。
- Qualcomm 另有 DCP（Display Co-Processor，固件拥有显示管线、Linux 经 HFI/VirtIO 下命令）系列在上游评审（2026-11-26 v3，Hawi MTP + NT37801 DSC cmd 面板实测；同系列提及 Hawi/Maili 平台）。onyx/SM8735 是否为 DCP 形态 `未知`（原厂 FDT 是 `qcom,sde-kms` 下游形态，提示 AP 直驱 SDE），**不得假设 DCP 路径适用于 onyx**，仅记录为上游新变量。

**Qualcomm BSP / Xiaomi 厂商内核**（`源码依据`）：

- MiCode/Xiaomi_Kernel_OpenSource 分支 `onyx-v-oss`（`58e48d87fdc02f1e2978547f75ea524962217cc5`）与社区树 xiaomi-onyx-dev/android_kernel_xiaomi_sm8735 默认 HEAD（`09a5a2714470988d6a84f4b3677754af1479b037`）树内均**无** `o10u`/`AU655`/`nt38771` 文件；drm/msm 仅至 sm8550 catalog（`dpu_9_0_sm8550`），`msm_mdss.c` compatible 至 `qcom,sm8550-mdss`。即公开的「onyx 内核源码」是 GKI common 形态，**不含下游显示驱动与面板 DT**——与 yupei 的结论一致（vendor 模块不可从源码重建，`vendor_opensource_display-drivers` 等 out-of-tree 仓库仅作调试参考）。
- 但两树都含 tuna 平台件：`drivers/clk/qcom/{gcc,dispcc,gpucc,videocc,camcc,evacc,debugcc,tcsrcc,cambistmclkcc}-tuna.c`、`drivers/pinctrl/qcom/pinctrl-tuna.c`、`drivers/interconnect/qcom/tuna.c` 及对应 dt-bindings 头文件。这是主线路线平台层拼图的**部分现成件**（时钟/pinctrl/互连），但无 tuna DTS、无 DPU catalog、无 DSI PHY 配置，离「主线点亮」仍差整层（见 §1.4）。
- Qualcomm CodeLinaro BSP 本次未直接核对（第二阶段报告同样未核对），其 tuna 显示内容 `未知`，不下结论。

**yupei（SM8735 平板）移植**（KoryoSony/arch-xiaomi-pad8 HEAD `623f98275210b5e65109da1f2cb65686551eaf56`，`已验证（第三方）`+`源码依据`，PORTING.md）：

- 显示走 vendor_dlkm 下游 SDE `msm_drm` KMS；其面板为**双 DSI + DSC**，每半屏一个 plane，单 plane modeset 成功但 underrun（灰屏）；mutter 分屏扫描补丁、GBM 10 bpc plane AddFB 失败需强制 8 bpc、背光 4096 级线性映射需 gamma 补丁、30–144 Hz 模式切换无闪烁、熄屏 idle 40 mA（不用 suspend）。
- onyx 是**单面板 1280×2772**，没有双 DSI 分屏问题（`理论兼容`：比 yupei 简单）；但 DSC video 模式、cmd mode 自刷新、白点 `oled_wp`、亮度/HDR 行为均为 onyx 专用，yupei 的 GBM 格式/背光 gamma 补丁是否需要、需要哪些，`未知`，须 onyx 实测决定。**同 SoC 不等于显示栈行为相同**——yupei 证明的是下游 `msm_drm` 在 SM8735 上可被 Linux 合成器驱动这一方法。

**sheng（SM8550 平板）主线移植**（DotRedstone/nixos-sheng HEAD `aa082a774b258997f7a8e2ca80be10e26ea19556`；linux-sheng 默认 HEAD `3ad46e68109dedfde324dbbce55dbafe7631a649`，`已验证（第三方）`+`源码依据`）：

- 主线路线实证：NT36532E TDDI、双 DSI video + DSC、KTZ8866 背光、主线 panel 驱动 + 板级 DTS；其仓库含 `panel-novatek-nt36532e.c` 的 shutdown/背光时序修正补丁（prepare 失败后背光守护、DCS 关屏顺序），说明主线面板移植的坑在**电源/复位/背光时序与失败恢复**，不在时序表本身。
- 对 onyx 的价值仅为方法参考（主线 DSI 面板移植流程、背光交接），SM8550 的 DPU catalog/PHY/面板参数与 onyx 无关，不得迁移数值。

**postmarketOS**：pmaports 无 onyx/yupei/sheng 设备包（第二阶段报告 API 目录枚举，`源码依据`）；sheng 的 pmOS 形态为非官方社区包。onyx 无现成 pmOS 面板支持可引用。

**hakios-onyx（第三方 onyx 本机 XNU 移植）**（defixoff/hakios-onyx HEAD `f8ec093db874ff0a0e41bc307a34e4c1609fffa2`，`已验证（第三方）`记录、本项目未复现）：README 声称 onyx 本机显示 120 Hz 工作（DPU v10 VIG0 直扫 1280×2772、APPS SMMU direct scanout）。这是**非 Linux 内核**（XNU）绕过 DRM 直接编程 DPU 的记录，只能说明：① 面板在 ABL 初始化后可被持续扫描输出（与 GOP/simpledrm 路径相关，见 §1.6）；② 其 DPU 版本口径（v10）可作主线 catalog 选型的线索。**不构成 Linux `msm_drm` 或主线 drm/msm 可用的证据**，且其性能数字未经本项目核实，引用时须带此限定。

### 1.3 panel 驱动所需参数：可得 / 缺失

下表按「写一个主线 drm panel 驱动 + 板级 DTS」所需参数逐项标注来源。厂商路线下这些参数已封装在原厂 DTB/dtbo + `msm_drm` 模块内，不需要逐项重建，但**理解其存在**是判断双供识别与合成器配合的前提。

| 参数 | 主线驱动需要 | 可从何处得 | 状态 |
|---|---|---|---|
| 分辨率/物理尺寸 | mode 的 hdisplay/vdisplay、mm 尺寸 | 交接包 1280×2772；公开规格 6.83″ | 基本可得（`已验证（本项目）`+公开规格，dpi 口径冲突待核） |
| 时序（porch/sync/pclk） | `drm_display_mode` 全字段 | 原厂 DT 的 panel timing 节点（下游 `qcom,mdss-dsi-panel-*` 属性族：width/height/bpp/framerate/timings 数组等，Qualcomm 下游 binding 公开） | **缺**：交接包未枚举 timing 数值；须离线解包 dtbo 或只读采集 FDT 全量节点 |
| 刷新率集合/VRR | 多 mode + 面板 DFPS 行为 | 公开规格称 120 Hz；原厂 DT 的 min/max-refresh 属性 | **缺**：onyx 实际 mode 集合（60/90/120？LTPO/LTPS？）`未知`，公开规格站口径互相矛盾 |
| DSC 参数 | slice 数/宽高、bpp、压缩版本、PPS | 原厂 DT 的 DSC 配置节点；`dsc_vid` 字符串仅证明启用 DSC video | **缺**：slice 几何与 bpp `未知`；单 DSI 下 slice 数决定主线拓扑（单 slice 有上游修正先例） |
| 初始化序列（on/off command） | DCS 命令流（sleep out、display on、亮度、色域、PWM 调光等） | 原厂 DT 的 `qcom,mdss-dsi-on-command`/`off-command` 字节流（下游 binding 明确此格式） | **缺**：未枚举；且序列与 DDIC 型号绑定，DDIC 未知则无法校验序列语义，只能原样搬运 |
| 电源轨与时序 | regulator 列表（vddio/avdd/avee 等）、上下电延时 | FDT `dsi_panel_pwr_supply_O10U` 节点名已知，轨电压/顺序未枚举 | **缺**：须 FDT 全量采集；OLED 常见 ELVDD/ELVSS 由 DDIC 或 PMIC 产生，onyx 拓扑 `未知` |
| 复位/TE GPIO | reset-gpios、TE 引脚、pinctrl 状态 | 原厂 DT 的 platform-reset-gpio/te-gpio 类属性 | **缺**：GPIO 编号未枚举 |
| 背光 | 背光类型（DCS 亮度 / PWM / WLED）、级数、曲线 | OLED 通常 DCS 亮度（`理论兼容`）；yupei 为 4096 级 | **缺**：onyx 背光接口与级数 `未知`；HDR/HBM 亮度曲线与 `oled_wp` 白点参数未枚举 |
| 双供识别 | 两套 panel 节点如何按硬件 ID 选择 | `42_02_0a`/`36_02_0b` 两字符串；触摸侧 tm/csot 双固件 | **缺**：识别机制（GPIO strapping / DDIC ID 读回 / dtbo 按板选）`未知`；本机是哪一供 `未知` |
| cmd/video 模式 | mode_flags、TE 同步、自刷新 | FDT `dsc_vid` vs dtbo `dsi_cmd_mode` 口径冲突 | **缺**：原厂实际工作模式与切换条件 `未知` |

结论：**参数的主要来源是原厂 DTB/dtbo 的离线解包**（主机侧、只读，符合红线），公开源码中没有 onyx 面板参数。离线解包前，主线 panel 驱动连 mode 表都填不全；解包后时序/DSC/命令流可原样转写，但 DDIC 型号、双供识别、背光曲线语义仍需只读采集或实测校验。

### 1.4 两条显示路线缺口对比

**厂商路线（下游 `msm_drm` + 原厂 DTB/dtbo）**：驱动与参数现成，缺口全在集成验证——① onyx 上 probe/modeset/背光/刷新率切换零实测；② 与 Turnip(KGSL)/GBM 的 buffer 格式配合（yupei 的 10 bpc 坑 onyx 是否重现）；③ 合成器（mutter/wlroots）对单 plane DSC video 面板的 underrun/DPMS 行为；④ 双供面板在本机上的识别结果；⑤ 熄屏/亮屏恢复（DPMS off 后触摸被 panel notifier 挂起的联动，见 §2.3）。难度：**中**（与第二阶段报告一致）。

**主线路线（drm/msm + 新写 panel 驱动）**：缺口是整层——① tuna DPU catalog（版本口径仅有第三方 XNU 记录的「DPU v10」线索，寄存器块表须从下游 DT/驱动或相近 catalog 推导并实测）；② tuna DSI PHY 配置（3 nm/4 nm 哪代、初始化表）；③ SM8735 平台层（dispcc 已有 tuna 时钟驱动源码，但 DTS、GDSC、互连、SMMU 描述全缺）；④ DDIC 未知下的 panel 驱动（初始化序列只能搬运）；⑤ 背光/电源/复位描述。难度：**极高**，且前置条件是先完成平台层移植，不应作为近期路线；tuna 时钟/pinctrl/互连源码的存在只说明上游化有起点。

### 1.5 GOP 帧缓冲与 Linux DRM 两条显示路径

这是 Phase 1（UEFI）与桌面阶段最容易混淆的一点，明确区分：

| | GOP / simpledrm 路径 | Linux DRM（厂商 `msm_drm` 或主线 drm/msm）路径 |
|---|---|---|
| 谁初始化面板 | ABL/UEFI 固件（Mu-Silicium 的 GOP 驱动复用 ABL 已点亮的扫描输出，或自带 SimpleFbDxe 描述 splash 帧缓冲） | Linux 内核驱动自己上电、复位、发 DCS 初始化、配 DPU/DSI/DSC |
| Linux 侧驱动 | `simpledrm`（`drivers/gpu/drm/sysfb/simpledrm.c`，主线 `源码依据`）：绑定固件提供的 simple-framebuffer（UEFI GOP 或 DT 描述），只写像素 | 下游 SDE KMS 或主线 drm/msm：完整 atomic modeset、plane/CRTC/encoder、背光、DPMS、VRR |
| 能力 | 固定 mode、无加速、无亮度/刷新率控制、无熄屏恢复语义；合成器只能软件渲染或 GPU 渲染后拷贝（r8q/SM8250 第三方实证：simpledrm 显示 + Adreno 独立渲染 + 拷贝，`已验证（第三方）`） | 硬件合成、DSC、背光曲线、刷新率切换、与 GPU 的 GBM/dmabuf 直通 |
| 脆弱点 | 固件交接后显示时钟/GDSC 若被 Linux 关掉，面板冻结/黑屏（r8q 需 `protected-clocks` + framebuffer 节点挂 MDSS GDSC 才保活，`已验证（第三方）`）；`ExitBootServices` 后 GOP 本身失效，靠的是扫描硬件状态未被触碰 | 驱动 probe 失败即黑屏；与 simpledrm 的接管顺序（simpledrm 被原生驱动 hot-unplug）需处理 |
| 证明了什么 | 面板被 ABL 点亮且扫描通路在固件配置下工作 | Linux 能独立控制显示子系统 |
| 不证明什么 | **不证明** Linux 有面板驱动、能 modeset、能调背光、熄屏后能恢复 | — |

对 onyx 的含义：Phase 1 的 UEFI 菜单能显示（若达成）只验证 GOP 路径；L0 最小系统可以用 simpledrm 做日志输出（前提是 Mu-Silicium 正确描述帧缓冲且 Linux 不关显示时钟/GDSC——onyx 的 splash 区域地址、stride、保活方式全部 `未知`，须 Phase 1 探针阶段确认）；桌面阶段必须切到厂商 `msm_drm` 路径，simpledrm 只能作过渡与故障回退。两条路径的切换点（原生驱动加载时 simpledrm 卸载、面板是否闪烁/黑屏）是 L1 的明确验收项。

---

## 2. 触摸：NT38771（SPI + Xiaomi THP）

### 2.1 onyx 原厂证据（交接包）

`已验证（本项目）`（硬件清单 §3.1、兼容矩阵 #23，第二阶段报告 §2.3 转引）：

- `NVTCapacitiveTouchScreen` event7，10 MT slot，原始坐标 X 0..127999 / Y 0..277199（即 100× 面板像素的定点坐标，由用户态 HAL 计算后回填驱动）。
- 模块 `nt38771_touch`（589,824 B，depends `xiaomi_touch,mca_wireless_revchg,msm_drm`）+ `xiaomi_touch`；注意其对 `msm_drm` 的依赖——触摸与显示驱动在模块层已耦合（panel notifier 同步，见 §2.3）。
- FDT `/soc/qcom,qupv3_1_geni_se@ac0000/spi@a90000/novatek@0` compatible `novatek,NVT-ts-spi`；`/soc/xiaomi_touch` compatible `xiaomi-touch`。
- 模块字符串含固件 `novatek_nt38771_o10u_fw_tm.bin` / `..._csot.bin` 与 THP 配置 `o10u_nova_tm_thp_config.ini` / `o10u_nova_csot_thp_config.ini`（双供与面板双供对应，`理论兼容`）。
- 内核内置 `CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS` 未启用。结论：控制器只输出电容原始帧，坐标由用户态计算（THP = Touch Host Processing）。

### 2.2 公开驱动现状（2026-12-24 核对）

**主线**（torvalds/linux HEAD `c4a6ad67…`，`源码依据`）：`drivers/input/touchscreen/novatek-nvt-ts.c` 的 of_match 仅 `novatek,nt11205-ts`、`novatek,nt36672a-ts`，文件头自述为 NT11205 I2C 驱动。邮件列表有 2026-12 的系列为该驱动加 SPI 传输抽象与 NT36536 解码（`novatek,nvt-ts` binding 允许 SPI 接线），针对既有 IC 的坐标包形态，**不解决 NT38771 的 THP 原始帧解码**。主线无 NT38771、无 THP、无 `xiaomi_touch` 接口。MiCode `onyx-v-oss` 与社区 onyx 内核树同样只有主线形态的 `novatek-nvt-ts.c`，无厂商触摸源码（`源码依据`，树内 grep 无 `nt38771`/`xiaomi_touch` 文件）；厂商触摸驱动在 out-of-tree 的 `vendor_xiaomi_proprietary_touch-driver` 类仓库中，yupei 记录其仅作调试参考、未被重建，onyx 对应分支/完整性 `未知`。

**厂商形态（跨平台一致）**：NT38771 THP 依赖用户态计算这一事实有跨平台第三方记录——Xiaomi 17T（chagall，MTK 平台）TWRP 在 recovery 中运行原厂 `vendor.xiaomi.hw.touchfeature-service` HAL（TensorFlow Lite 解算）才有触摸（`已验证（第三方）`记录）；Redmi Note 17 Pro（iolite）OrangeFox 记录触摸为 ChipOne ICNA3611 + Novatek NT38771 双供。说明 NT38771 在 Xiaomi 产品线是双供常客、THP 形态一致，但**各机型的帧几何/配置/固件互不通用**，不得跨机型照抄参数。

**yupei THP 解码先例**（NT36532，`已验证（第三方）`+`源码依据`，PORTING.md Lesson 12/13/33）：

- 无用户态 HAL 就无输入事件；自写 `yupei-touchd` 读 `/dev/xiaomi-touch`（ioctl magic 'T'：SELECT_TOUCH_ID 3、HARDWARE_PARAM 1、SELECT_MMAP 2（area 1 = 帧区）、GET_FRAME_DATA_INDEX 4；`poll()` POLLPRI 逐帧），手指帧（type 3）在 tp_raw+64 处带 60×40 int16 电容矩阵，基线约 10000、手指抬升约 1000、噪声约 20；局部极大值 + 3×3 质心 + 最近邻跟踪，发布 uinput 多点设备；v2 做 Gaussian 亚格定位、预测匹配、1-euro 平滑，支持录制回放离线调参。固件每次 resume 重载。
- 框架（ioctl 接口、mmap 帧区、质心解码、uinput 发布、录制回放）可复用；**几何（60×40）、基线/阈值、轴向映射是 yupei 专用**。

**sheng THP 先例**（NT36532E，`已验证（第三方）`+`源码依据`）：NixOS 侧有 `xiaomi-sheng-thp` systemd 服务（uinput/uhid、等 `/proc/nvt_thp_stream` 等接口就绪后启动、在 display-manager 之前），证明 THP 解码守护进程在 NixOS 中的服务化形态可行；其内核接口（`/proc/nvt_thp_*`）与 yupei 的 `/dev/xiaomi-touch` 不同，onyx 是哪种 `未知`（交接包只确认 `xiaomi_touch` 模块与 `/soc/xiaomi_touch` 节点存在）。

**hakios-onyx 的 onyx 本机 NT38771 记录**（HEAD `f8ec093d…`，`drivers/input/hakios.onyx_touch.c` 2754 行，`已验证（第三方）`记录、本项目未复现，XNU 内核非 Linux）：这是目前公开资料中唯一 onyx 本机的 NT38771 参数来源，价值在参数线索，须逐项在 Linux 侧复核：

- NT38771 在 QUPv3 SE4 SPI（物理地址 `0xa90000`，与交接包 FDT `spi@a90000` 一致——两独立来源吻合，提高可信度但仍属第三方记录）；Android recovery 识别 PID `0x5998`；FDT 限制 SPI 上限 19.2 MHz；SE4 为 GPI-only（写 FIFO 状态会与固件冲突、未上时钟的串行引擎被触碰会复位整机——其注释中的警告，Linux 侧对应教训是 GENI/GPI 时钟与 DMA 配置必须先于 SPI 访问就绪）。
- THP 帧：缓冲地址 `0x031500`，64 字节头 + **18×39 int16 列主序互容差分矩阵**（帧字节数 = 64 + 18×39×2）；解码为多点质心。注意与 yupei 的 60×40 几何完全不同——再次证明几何必须按机型标定；18×39 对 1280×2772 的格距约 71 px，亚格质心精度决定坐标质量。
- 固件：flashless（SRAM 下载，Boot_Update_Firmware），其代码按 `novatek_nt38771_o10u_fw_csot.bin` → `..._tm.bin` 顺序尝试（与交接包固件名吻合）；README 声称 CSOT 固件重载 + 纯 THP 流式 SPI 工作。本机实际是哪一供、固件选择逻辑（读 ID 后选 vs 试错）`未知`，不得以其尝试顺序认定本机为 CSOT。
- 另有 opt-in 的坐标模式（`0x31400` 事件缓冲）记录，默认纯 THP。坐标模式若在 Linux 厂商驱动下可达，理论上可绕过自写解码，但其可用性/精度/多点语义全部 `未知`，只能列为探针阶段的核查项，不能作为方案前提。

### 2.3 THP 依赖链

| 依赖 | 内容 | onyx 状态 |
|---|---|---|
| 固件 | flashless SRAM 下载，每次上电/resume 重载；tm/csot 双文件 | 文件名已知（交接包）；文件本体在 vendor/odm 分区，离线提取路径与选择逻辑 `未知` |
| 配置 ini | `o10u_nova_{tm,csot}_thp_config.ini`：THP 算法参数（阈值、滤波、边沿补偿、防误触等，语义推测） | 文件名已知，**内容与语义 `未知`**；yupei 解码器未用 ini（参数硬编码标定），shuntian（Pad 9 Pro）第三方记录用 Bionic chroot 跑原厂 bundle 时有 `.cfg → .ini` 转换——两条路线（自写解码忽略 ini vs 跑原厂 HAL 必须 ini）在此分叉 |
| 内核接口 | `/dev/xiaomi-touch` ioctl+mmap（yupei 形态）或 `/proc/nvt_thp_*`（sheng 形态） | onyx 形态 `未知`，须只读枚举 `/dev`、`/proc`、sysfs 后确认 |
| 与显示同步 | `nt38771_touch` depends `msm_drm`；panel notifier 在 DPMS off 时挂起触摸 IC（shuntian 第三方记录：DPMS off 后触摸 0 字节、手势类型 0，`已验证（第三方）`） | onyx 的 notifier 行为 `未知`；含义是**熄屏手势与显示电源状态强耦合**，桌面熄屏策略（不用 suspend、DPMS off idle）必须与触摸唤醒一起设计 |
| 熄屏手势 | 双击唤醒/单指/ FOD 区域等经 `xiaomi_touch` 手势模式与 `/sys/class/touch/touch_dev/gesture_*`、`fod_*` 类接口（Xiaomi 通用形态，第三方记录） | onyx 的手势集合、使能方式、与 FOD（屏下指纹）的联动全部 `未知`；首发应只要求电源键唤醒，双击唤醒后置 |
| 压感/笔/防误触 | THP 原始帧理论可算面积/压力代理；掌压拒绝靠算法 | 全部 `未知`，桌面首发不要求 |

### 2.4 两条触摸路线缺口对比

**厂商 GKI 模块路线（`nt38771_touch` + `xiaomi_touch` 预编译 .ko + 自写 THP 解码守护进程）**：

- 前提：KMI/CRC 匹配（第二阶段报告第一门禁）、模块加载顺序（depends 含 `msm_drm`，显示模块须先就绪）、固件文件就位且选择正确、内核接口形态确认。
- 工作量：解码器框架复用 yupei（质心+跟踪+uinput+录制回放），按 onyx 几何（第三方线索 18×39，须复核）与基线/阈值重新标定；轴向/边沿映射实测；resume 后固件重载与帧流恢复；DPMS 联动下熄屏/亮屏的触摸存活。
- 替代子路线：跑原厂 HAL（chagall TWRP / shuntian Bionic chroot 先例）——依赖 Android 二进制与 ini 配置，适合 recovery/过渡，不适合 NixOS 桌面长期方案（第二阶段报告结论延续）。
- 难度：**高**（与第二阶段报告一致；hakios 的几何参数若复核属实，可省去帧格式逆向，但标定与集成工作不变）。

**主线驱动路线（扩展 `novatek-nvt-ts` 或新写 SPI THP 驱动）**：

- 缺口：NT38771 寄存器/命令协议（固件下载、THP 帧读取、模式切换）无公开驱动源码，只能从厂商模块行为、第三方 XNU 记录与实测逆向；SPI 传输抽象有上游系列可借，但 THP 解码仍须用户态或内核新写；平台层（GENI SPI、GPI DMA、pinctrl、电源）依赖 SM8735 主线平台移植先行。
- 难度：**极高**。合理定位是长期上游化方向，且应以厂商路线先跑通、积累帧录制数据为前提。

---

## 3. 最小系统降级方案（无显示 / 无触摸）

原则：**显示与触摸都不是 L0 的前提**。L0 的验收（第二阶段报告 §3）是冷启动进 systemd、SSH 登录、UFS 读写、充电可读——全部可在黑屏无触摸下完成。以下三条通道互为冗余，任一可用即可推进 bring-up。

### 3.1 USB gadget 网络 + SSH（主通道）

- 形态：configfs 复合 gadget，CDC-NCM（或 ECM）网络 + 可选 CDC-ACM 串口控制台；主机侧固定 IP，SSH 登录。主线有 `f_ncm.c`/`f_ecm.c`/`f_acm.c`（`源码依据`）；onyx 原厂内核 `CONFIG_USB_GADGET/CONFIGFS/TYPEC=y`，gadget 网络 `CDCETHER/NCM/EEM=m`（交接包，`已验证（本项目）`枚举）。
- 同平台先例：yupei 的第一里程碑就是「RAM-boot 成功 = USB NCM gadget 出现 + telnet shell」，之后 SSH over USB（`已验证（第三方）`）；关键坑是 dwc3-msm 只在 device 模式建 UDC，角色通常来自 ADSP pmic_glink，须强制 `/sys/devices/platform/soc/*.ssusb/mode=peripheral` 并启动 ADSP。onyx 的 ADSP 固件链与 UCSI 注册条件须按第二阶段报告 §2.10 逐级核对，参数不得照抄 yupei。
- 设计要点：① gadget 在 initramfs 阶段就拉起（不等 rootfs/systemd 全起），并在 switch_root 后保持或重建；② 静态 IP + 主机侧预置 SSH 公钥（无密码登录，避免盲输）；③ ACM 串口与 NCM 并存，网络栈坏时串口仍可登录；④ USB 供电与充电状态同时可读（battery-guard 前提）；⑤ gadget 枚举本身作为「内核活着」的外部信号（主机侧 lsusb/网卡出现的时间戳即粗粒度启动日志）。

### 3.2 串口 / ramoops 日志（故障通道）

- **ramoops/pstore**：保留内存区跨复位保存 console 日志，下次启动从 `/sys/fs/pstore/console-ramoops-0` 读回。yupei 先例：USB 起来前复位时查 pstore/ramoops（`已验证（第三方）`）；Xiaomi taoyao 第三方记录同样靠 ramoops 在无串口下定位启动挂死，并指出 pstore 的 catch-22（读日志需要一次成功启动到能读 pstore 的系统）。主线有 `fs/pstore/ram.c`（`源码依据`）。onyx 的 ramoops 保留区地址/大小在原厂 DT 中，`未知`，须离线解包 DT 确认且**不得与 splash/帧缓冲保留区重叠**。
- **真串口**：onyx 的 UART 引出（主板测试点/耳机口复用等）`未知`，拆机不在红线内；默认按无真串口设计，USB ACM 串口是其替代，但 ACM 依赖 USB 栈先活，早期挂死（USB 前）只能靠 ramoops + 盲操作信号（§3.3）。
- **日志纪律**：每次探针启动前预置「成功标记」机制——如 gadget 出现、LED 模式、振动、或向 ramoops/持久存储写阶段码；失败时先读 ramoops 再改参数，避免无日志盲改。

### 3.3 UEFI 菜单盲操作风险与规避

风险：Phase 1 的 Mu-Silicium 菜单若 GOP 不显示或触摸/按键输入未通，盲按可能选错启动项、改错设置、甚至进入写分区路径。规避原则：

1. **默认项即安全项**：UEFI 默认启动项设为预定探针镜像、超时自动启动，盲操作的最坏结果是「什么都不按也能进系统」；菜单只作调试入口，不作必经路径。
2. **按键语义先行确认**：音量/电源键在 UEFI 中的映射、长按强制关机/进 fastboot 的组合，在上机前以文档形式固定（yupei 先例：电源键短按由 logind 关机、Power+VolDown 回 fastboot）；探针时一人操作、一人记录按键序列与主机侧信号（USB 枚举/消失）对照。
3. **危险项隔离**：菜单中任何写分区/改槽位/禁用验证的选项，要么不编译进探针 FD，要么需二次确认且默认否；RAM-only 探针阶段 FD 不应包含写路径（与 RESEARCH_INDEX 的 A 阶段门禁一致）。
4. **外部信号替代屏幕**：USB gadget 出现 = 进 Linux；fastboot 枚举 = 回 bootloader；LED/振动模式编码阶段；主机侧串口/网络日志时间戳对齐按键动作。无信号超过预定时间即按恢复预案长按关机，不连续盲按。
5. **恢复预案前置**：电量门槛、原厂镜像与恢复路径、槽位状态记录在上机前齐备（RESEARCH_INDEX 已列为 A 阶段前置条件，本文件不重复展开）。

### 3.4 桌面阶段前置条件清单（显示+触摸相关）

进入 L1 桌面（图形登录 + 多点触摸）前，以下须逐项有实测记录（模块加载成功不算通过）：

- [ ] 厂商 `msm_drm` 在 onyx 上 probe 成功，connector/plane/CRTC 枚举与单面板 DSC video mode 一致
- [ ] modeset 到 1280×2772 成功且无 underrun（静态图 + 滚动图目视/像素校验）
- [ ] 背光可调（接口类型、级数、最低亮度、gamma 映射确认）
- [ ] 刷新率集合确认（可用 mode 列表；切换无黑屏/闪烁或明确只用单 mode）
- [ ] DPMS off/on 循环后显示恢复，且触摸帧流恢复（panel notifier 联动实测）
- [ ] simpledrm → `msm_drm` 接管顺序确认（黑屏时长、是否需禁用 simpledrm）
- [ ] GBM buffer 格式与合成器（mutter/wlroots 二选一）配合确认（10 bpc 坑是否重现）
- [ ] Turnip(KGSL)+Zink 硬件渲染像素校验（或明确软件渲染降级）
- [ ] NT38771 固件加载成功（tm/csot 选对）、帧流稳定（帧率、序号连续性）
- [ ] THP 解码标定：几何/基线/阈值/轴向/边沿，单指轨迹与双指独立性实测，录制回放可复现
- [ ] uinput 多点设备被合成器识别，坐标映射与旋转（加速度计或固定方向）一致
- [ ] 熄屏策略定版：DPMS off idle（不用 suspend）+ 电源键唤醒；双击唤醒明确做或不做
- [ ] 电池守护（battery-guard）就绪后才允许长时间桌面运行（第二阶段报告 §2.9）

---

## 4. 来源清单（访问日期均为 2026-12-24）

**本项目与交接**

1. `~/workspace/onyx-linux/docs/hardware/DRIVER_FEASIBILITY_PHASE2.md` §2.2/§2.3/§2.10/§3——原厂枚举证据与分层建议（其上游为交接包 `~/workspace/user/files/ONYX_LINUX_PACKAGE.md` 硬件清单 §2.3/§3.1、兼容矩阵 #22/#23）。
2. `~/workspace/onyx-linux/RESEARCH_INDEX.md`——红线与 A 阶段门禁。

**上游源码（直接核对，浅克隆纯文本 grep）**

3. torvalds/linux https://github.com/torvalds/linux HEAD `c4a6ad67fcaf6744b69c18b4019d6e1a7a385308`：`drivers/gpu/drm/panel/`（无 AU655/o10u；唯一 AUO 为 `panel-auo-a030jtn01.c`）、`drivers/gpu/drm/msm/{msm_mdss.c,disp/dpu1/catalog/,dsi/phy/dsi_phy.c}`（catalog 至 kaanapali、PHY 至 sm8750/kaanapali，无 tuna）、`drivers/input/touchscreen/novatek-nvt-ts.c`（仅 NT11205/NT36672A）、`arch/arm64/boot/dts/qcom/`（无 sm8735/tuna）、`drivers/gpu/drm/sysfb/simpledrm.c`、`drivers/usb/gadget/function/f_{ncm,ecm,acm}.c`、`fs/pstore/ram.c`。
4. MiCode/Xiaomi_Kernel_OpenSource https://github.com/MiCode/Xiaomi_Kernel_OpenSource 分支 `onyx-v-oss` `58e48d87fdc02f1e2978547f75ea524962217cc5`：无 o10u/AU655/nt38771 文件；drm/msm 至 sm8550；含 tuna 时钟/pinctrl/互连驱动。
5. xiaomi-onyx-dev/android_kernel_xiaomi_sm8735 https://github.com/xiaomi-onyx-dev/android_kernel_xiaomi_sm8735 HEAD `09a5a2714470988d6a84f4b3677754af1479b037`：同上（无面板/触摸厂商文件，含 tuna 平台件）。

**第三方移植（真机记录，本项目未复现）**

6. KoryoSony/arch-xiaomi-pad8 https://github.com/KoryoSony/arch-xiaomi-pad8 HEAD `623f98275210b5e65109da1f2cb65686551eaf56`：docs/PORTING.md Lesson 6/9/12/13/31/33/38（USB gadget、双 DSI 显示、THP 解码、背光）、tools/yupei-touchd.c、tools/thp-capture.c。
7. DotRedstone/nixos-sheng https://github.com/DotRedstone/nixos-sheng HEAD `aa082a774b258997f7a8e2ca80be10e26ea19556`：docs/patches/sheng-7.3-d1-nt36532e-panel.patch、nixos/modules/xiaomi-sheng-thp.nix；linux-sheng https://github.com/DotRedstone/linux-sheng HEAD `3ad46e68109dedfde324dbbce55dbafe7631a649`（ls-remote）。
8. defixoff/hakios-onyx https://github.com/defixoff/hakios-onyx HEAD `f8ec093db874ff0a0e41bc307a34e4c1609fffa2`：README 显示/触摸状态表、drivers/input/hakios.onyx_touch.c（NT38771 THP 18×39 几何、固件名、SPI 上限、GPI 警告）——XNU 内核记录，非 Linux 证据。
9. Advnirr/twrp_device_xiaomi_chagall https://github.com/advnirr/twrp_device_xiaomi_chagall/blob/HEAD/README.md ：NT38771 THP 依赖原厂 HAL 的跨平台记录。
10. nervouna/omarchy-on-xiaomi-pad-9-pro https://github.com/nervouna/omarchy-on-xiaomi-pad-9-pro/blob/HEAD/docs/engineering-log.md ：THP 原始帧 + DPMS off 后触摸被 panel notifier 挂起、双击唤醒需 xiaomi_touch 手势模式。
11. sitsirK/r8q-arch https://github.com/sitsirk/r8q-arch/blob/HEAD/dts/README.md 与 https://sam-burns.com/posts/linux-desktop-env-on-samsung-s20-smartphone/ ：simpledrm 继承固件帧缓冲 + GPU 独立渲染拷贝、显示时钟/GDSC 保活（protected-clocks）先例。
12. merura/linux-taoyao https://github.com/merura/linux-taoyao ：无串口靠 pstore/ramoops 定位挂死及其 catch-22。

**邮件列表与文档（网页搜索，2026-12-24）**

13. 主线 novatek-nvt-ts SPI/NT36536 系列（2026-12）：https://lore.kernel.org/linux-devicetree/?t=20261202044958 、https://lists.openwall.net/linux-kernel/2026/12/02/1274 。
14. drm/msm DSC 单 slice 拓扑修正（2026-11-30）：https://lore.kernel.org/lkml/20261130-upstream-drm-msm-dpu-dsc-single-slice-v1-v2-1-0df82a030ab8@gmail.com/T/ 。
15. Qualcomm DCP 显示系列 v3（2026-11-26）：https://lists.freedesktop.org/archives/dri-devel/2026-November/619428.html 。
16. simpledrm 设计（固件帧缓冲、原生驱动接管）：https://lore.kernel.org/linux-doc/20210416090048.11492-8-tzimmermann@suse.de/T/ 。
17. Qualcomm 下游 mdss-dsi-panel binding（DT 参数格式）：https://android.googlesource.com/kernel/msm/+/android-7.1.0_r0.2/Documentation/devicetree/bindings/fb/mdss-dsi-panel.txt 。
18. `<panel-cell-id>`、`mdss_dsi_o10u`、`novatek_nt38771` 公开搜索（2026-12-24）：除上述仓库外无公开源码/数据手册命中——「查不到」本身即结论，面板 DDIC 与参数只能来自原厂 DT 离线解包与只读采集。

## 5. 未知项与下一步（离线优先）

1. **离线解包原厂 dtbo/DTB**：提取 panel timing、DSC 配置、on/off command、电源轨、reset/TE GPIO、背光属性、双供节点与 ramoops/splash 保留区——一份解包同时补齐 §1.3 大部分缺口与 §3.2 保留区确认（主机侧只读，需 dtbo 镜像来源落实）。
2. **本机双供身份**：面板 `42_02_0a` vs `36_02_0b`、触摸 tm vs csot 的对应关系与本机实际组合（只读采集或 DT 解包后按识别逻辑推断，不以第三方尝试顺序认定）。
3. **DDIC 型号**：决定主线 panel 驱动模板选型；无公开来源，只能靠只读采集（DDIC ID 读回）或初始化序列比对。
4. **THP 接口形态与 ini 语义**：`/dev/xiaomi-touch` vs `/proc/nvt_thp_*`、ini 内容——决定解码守护进程的接口层与是否忽略 ini。
5. **hakios 参数复核**：18×39 几何、THP 缓冲地址、19.2 MHz SPI 上限在 Linux 厂商驱动下的对应关系（帧录制比对），复核前不写入解码器为定值。
6. **GOP 交接参数**：Mu-Silicium 帧缓冲地址/stride/格式、显示时钟与 GDSC 保活方式——Phase 1 探针的明确观测项，决定 simpledrm 能否作 L0 日志通道。

> 本报告为云端只读预研，未接触设备、未执行任何刷写/分区/解锁操作，未运行第三方代码。onyx 本机 Linux 显示与触摸功能验证为零；文中「可用/工作」表述均带证据等级且为第三方记录，L0/L1 验收前不得声称面板或触摸已在 onyx 的 Linux 上可用。

## 6. 追加（2026-12-24 dtbo 离线解析）

同版本官方样本 dtbo 已离线解析，详见 [DTBO_PANEL_TOUCH_2026-12-24.md](DTBO_PANEL_TOUCH_2026-12-24.md)：双供 o10u 面板时序/DSC/电源/GPIO/背光参数实测（1280×2772@120、DFPS 120/90/60/30、DSC slice 640×12×2、DCS 背光 14 bit、reset GPIO14/TE GPIO77/ESD GPIO47），dtbo 内无 o10u cmd 模式变体、无 AU655 字符串；触摸 NT38771 SPI 19.2 MHz、irq GPIO78、lcd_id strap GPIO27/46，MP criteria 证实 18×39 矩阵。本节为追加指针，上文历史结论不改写；本机双供身份、DDIC 型号、默认面板选择机制仍未知。
