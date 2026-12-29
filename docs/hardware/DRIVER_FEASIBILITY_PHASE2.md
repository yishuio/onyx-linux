# ONYX-LINUX 第二阶段预研：驱动可行性

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735 / `tuna` / `sun` 平台，Adreno 825，16 GB，HyperOS 3 / Android 16，6.6.77 Android GKI）
- 日期：2026-12-24（Asia/Shanghai）；上游源码访问日期同日
- 范围：云端只读研究。**未接触设备，未执行 fastboot/adb，未刷写、未写任何分区，未用收费服务，未运行来历不明代码。** 方法限于：交接资料文本核对、`git ls-remote`、浅克隆后纯文本 grep/阅读、GitHub/GitLab API 只读、网页搜索。
- 交接资料：`~/workspace/user/files/ONYX_LINUX_PACKAGE.md`（2486 行；下称「交接包」，引用以其内部文档名 + 行号定位，如兼容矩阵 #22–#36、硬件清单 §2–§6）；第一阶段报告 `docs/boot-chain/UEFI_FEASIBILITY_PHASE1.md` §0（R-001：Bootloader 已解锁为用户确认，KSU/SUSFS 伪装 `ro.boot.*`，不得以属性判锁、不得为验证而重锁）。
- 证据分级（全文统一）：
  - `已验证（本项目）`：交接包中的 onyx 只读采集（模块/FDT/属性枚举；**枚举 ≠ 功能验证**，交接包硬件清单明示未做功能测试）。
  - `已验证（第三方）`：公开仓库记录的真机结果，本项目未复现（如 yupei Arch Linux、sheng NixOS）。
  - `源码依据`：2026-12-24 直接核对的公开源码树/分支/commit。
  - `理论兼容`：由同核/同协议/同框架推导，未在 onyx 或同型硬件上验证。
  - `未知`：无足够证据，明确标注，不以推测填充。
- 红线执行情况：不因 SoC 相同认定外围兼容（yupei 与 onyx 同 SM8735，但面板/触摸/音频/充电拓扑均不同，逐项标注）；UEFI 识别 UFS/显示/USB 不作为 Linux 驱动可用证据（第一阶段结论延续）；不伪造测试；GPU 严格区分 **KGSL 厂商栈** 与 **主线 DRM/msm + Turnip** 两条路径。

## 0. 总体判断：两条路线，难度不在同一数量级

onyx 的 Linux 驱动问题本质上是路线选择问题，两条路线的证据基础完全不同：

**路线 A：厂商 GKI 内核 + 原厂 vendor 模块（`vendor_dlkm`/`system_dlkm` 预编译 `.ko`）+ 原厂 DTB/dtbo。**
同 SoC 的 Xiaomi Pad 8（`yupei`，SM8735/Adreno 825）已有第三方完整桌面 Linux 实证（`KoryoSony/arch-xiaomi-pad8`，README 状态表：显示/GPU/触摸/Wi-Fi/蓝牙/扬声器/麦克风/传感器/USB-C/电池充电均 ✅，相机 ❌、挂起 ❌；`已验证（第三方）`）。其方法是自制 Google GKI 6.6 内核（只改 KMI 中性的 config fragment）、原样复用 stock vendor 模块与 DTB、用户态补齐 THP 触摸解码、Turnip/KGSL、AudioReach、SSC 等。onyx 与 yupei 共享 SoC/GPU/WLAN/BT 核，但**面板、触摸 IC、音频 codec/功放组合、充电拓扑、摄像头、固件文件名、DTB 均为 onyx 专用**（交接包兼容矩阵 #22–#36），因此 yupei 证明的是「方法可行 + 同核子系统大概率可迁移」，不是「onyx 可直接套用」。本路线的主要未知是 onyx 的 KMI/CRC 匹配（vendor 模块 vermagic 6.6.57 vs 运行内核 6.6.77，交接包 R-002/R-013）与各外围的用户态适配。

**路线 B：主线内核（torvalds/linux）+ 主线驱动 + Mesa。**
2026-12-24 核对主线 HEAD `204d9a62039b78714199e4e77b03d07618af1f3e`（2026-12-22）稀疏树文本结论：**主线没有 SM8735/`tuna` 的任何 DTS**（`arch/arm64/boot/dts/qcom/` 有 sm8550、sm8750、eliza、kaanapali、glymur、milos 相关文件，无 sm8735/tuna/sun 板级或 SoC 级文件；`源码依据`）。a8xx GPU 框架已合并（810/829/830/840/845/850/X2-85），但**没有 Adreno 825 条目**；ath12k 没有 WCN7750；Novatek 触摸只有 NT11205/NT36672A 的 I2C 驱动；无 AU655 面板驱动；WCD9378 只有 SDCA 形态驱动；AW882xx/SIA91xx 无驱动。也就是说主线路线需要先补齐整个 SoC 平台层（时钟、pinctrl、互连、电源域、remoteproc、SMMU、PHY 等）再谈外围，工作量以「平台移植」计，不是「加几个驱动」计。postmarketOS pmaports（HEAD `817ed870e92a64963d926354fb74c75090811fcc`）设备目录中亦无 onyx/yupei/sheng（`device-oneplus-onyx` 为另一设备；`源码依据`，GitLab API 目录枚举）。

**因此本报告的难度评级以路线 A（厂商栈）为基准达成「可用功能」的难度，路线 B 难度在每项中单独标注。** 最小系统与桌面目标都应建立在路线 A 上；路线 B 仅适合作为长期上游化方向（且其中个别子系统如蓝牙 hci_qca、电量计 bq27xxx 已有主线基础）。

## 1. 摘要结论表

难度定义：低＝有现成驱动/方法、主要剩配置与验证；中＝需 onyx 专用适配或用户态补齐，但有同型实证；高＝需新写解码/驱动层或逆向协议/配置，无同型实证；极高＝依赖闭源栈或平台层缺失，短期不可达。

| 器件/子系统 | 原厂栈（onyx 枚举） | 主线状态（2026-12-24） | 最小系统必需 | 难度（厂商路线 / 主线路线） |
|---|---|---|---|---|
| GPU Adreno 825 | `msm_kgsl`+`msm_drm` vendor 模块，`CONFIG_DRM_MSM` 未设 | a8xx 框架已合并，**无 825 目录条目**；Mesa 主线已有 825 设备定义（见 §2.1） | 桌面必需；无头最小系统可软件渲染 | 中 / 高 |
| 显示 <panel-cell-id> / DSI | 下游 SDE `msm_drm`，DSC video 模式面板节点 | 无该面板驱动；DPU catalog 至 sm8750/eliza/kaanapali，无 tuna | 必需（至少帧缓冲/KMS） | 中 / 极高 |
| 触摸 NT38771（SPI+THP） | `nt38771_touch`+`xiaomi_touch`，THP 原始帧 | `novatek-nvt-ts` 仅 NT11205/NT36672A I2C | 桌面必需；无头可缺 | 高 / 极高 |
| UFS HN8T271EJKX152 | first-stage vendor 模块，`qcom,ufshc`+QMP v4 niobe PHY | `ufs-qcom` 有通用 `qcom,ufshc`；QMP UFS PHY 至 sm8750，无 niobe | **必需**（根文件系统） | 低–中 / 中 |
| WLAN WCN7750 | `qca_cld3_wcn7750`+`icnss2`/`cnss2` | ath12k 无 WCN7750（仅 WCN7850/QCN9274/QCC2072 等） | 桌面必需；最小系统可用 USB 网络替代 | 中 / 极高 |
| 蓝牙 orne（WCN7750 BT 核） | `btpower`，`ornbtfw10.*`/`ornnv10.bin` | `hci_qca` 有 WCN7850（同 HCI/TLV 协议族），无 wcn7750 条目 | 否 | 中 / 中 |
| 音频 WCD9378+AW882xx+SIA91xx | AudioReach（ADSP）+`wcd9378_dlkm`/`aw882xx_dlkm`/`sia91xx_dlkm` 等 | WCD9378 仅 SDCA 驱动；AW882xx/SIA91xx 无；无 tuna 声卡 | 否 | 高 / 极高 |
| 相机（7 个 camera ID） | `camera` 模块+ICP 固件，闭源 ISP 栈 | camss 至 sm8650/kaanapali 资源；传感器型号未知 | 否 | 极高 / 极高 |
| 充电 bq27z561/sc8581/hl7603+MCA | `mca_*` 策略栈+电荷泵/无线充 IC | bq27z561 有 `bq27xxx`；sc8581/hl7603/MCA 无 | **必需**（电量读取+低电保护；快充可后置） | 中 / 高（快充） |
| USB/Type-C/PD | `dwc3_msm`，pmic_glink/UCSI，ADSP charger_pd 依赖 | dwc3、QMP combo PHY（至 sm8750）、`ucsi_glink`、`pmic_glink` 均在主线 | **必需**（调试/网络/供电） | 低–中 / 中 |
| 传感器（SSC） | FDT 无传感器节点，推定 ADSP SSC | 无内核 SSC/IIO 驱动；libssc 用户态路径存在 | 否（自动旋转等桌面体验相关） | 中 / 高 |
| 调制解调器 | modem 固件分区 246 MiB，拓扑未枚举 | remoteproc/QRTR/rmnet/IPA 框架在主线，无 tuna MPSS 描述 | 否（Wi-Fi 优先） | 高–极高 / 极高 |

核心结论三句：① onyx 的可行路径是路线 A，且同 SoC 的 yupei 已把 GPU/WLAN/BT/UFS/USB/传感器/音频框架逐项实证，onyx 的增量工作集中在面板、NT38771 THP 解码、音频拓扑与充电拓扑四处专用适配；② 主线路线当前缺整个 SM8735 平台层与 825/WCN7750/NT38771 等关键条目，不能作为近期交付路线；③ 相机与调制解调器在两条路线下都依赖闭源栈，应明确排除在首发目标之外。

## 2. 逐项研究

每项结构：原厂模块/固件（交接包证据）→ 主线状态（源码依据）→ 厂商 BSP/相近平台源码与实证 → 缺口 → 最小系统必需性 → 难度评级与理由。

### 2.1 GPU：Adreno 825 / KGSL 与上游 DRM/msm、Mesa Turnip/Freedreno

**原厂证据**（`已验证（本项目）`，硬件清单 §2.2、兼容矩阵 #24）：`gpu_model=Adreno825`；FDT `/soc/qcom,kgsl-3d0@3d00000` compatible `qcom,adreno-gpu-gen8-6-0 qcom,kgsl-3d0`，SMMU `qcom,qsmmu-v500 qcom,adreno-smmu`；模块 `msm_kgsl`（"3D Graphics driver"）+`msm_drm` 均为 vendor 模块，内核 `CONFIG_DRM=y` 但 `# CONFIG_DRM_MSM is not set`——即原厂 GPU/显示完全走下游栈。GPU 固件版本、频率/电压表、KGSL 用户态 ABI 版本：`未知`（交接包明示）。

**两条 GPU 路径必须分开评估：**

**路径 A1：KGSL（厂商内核驱动）+ Mesa Turnip KGSL backend + Zink。**
- yupei 实证（`已验证（第三方）`）：Adreno 825 的 KGSL chip id 为 `0x44030000`，与 Adreno 829 同 `0x4403` 核（4 CCU / 2 slices，GMEM 2432 KiB 由 KGSL 报告）；自建 Mesa main（`-Dfreedreno-kmds=msm,kgsl`，kgsl 单独构建会丢 DRM/GBM）并给 `freedreno_devices.py` 加 825 条目后，Turnip Vulkan 1.4 + Zink OpenGL 4.6/GLES 3.2 在 GNOME/Firefox 上硬件渲染，全屏 shader 575 fps vs llvmpipe 61 fps（像素校验）。注意 yupei 的 Mesa 补丁是把 `GPUId(chip_id=0x44030000, name="Adreno (TM) 825")` 挂在 829 条目旁（829 的 KGSL id 为 `0x44030a20`）。
- Mesa 上游现状（`源码依据`，2026-12-24 GitLab API 读 `src/freedreno/common/freedreno_devices.py` @ main，仓库 HEAD `01ab6fbb3dc1a23cc10868b960edb4bbb7e9111a`）：主线已合并 Adreno 825 正式设备定义——`GPUId(chip_id=0xffff44030000, name="Adreno (TM) 825")`，`CHIP.A8XX`，属性组 `[a7xx_base, a7xx_gen3, a8xx_base, a8xx_gen1, a8xx_vpc_cache_med]`，`gmem_size=2432*1024`、`num_ccu=4`、`num_slices=2`。第三方记录显示该条目由上游 commit `955dffdd67`（"freedreno: Add Adreno 825"）引入，社区容器 Mesa 随即移除了自维护的非官方 825 支持（`已验证（第三方）`记录）。**关键细节**：825 条目只有 `0xffff44030000`（drm/msm 风格 id）一种形式，没有 829/830 那样的裸 `0x44030a20`/`0x44050001`（注释 `# KGSL`）条目。因此 KGSL backend 能否直接匹配 onyx 的 `0x44030000` 仍需验证，yupei 的一行补丁可能仍需要（`理论兼容`+`未知`，不得假设上游条目已覆盖 KGSL 路径）。另注意 Mesa 把 825 归 `a8xx_gen1`（`reg_size_vec4=96`），与 yupei 文档「同 829 核、gen2」的说法口径不同，移植时以 Mesa 主线定义为准并实测。
- 其他第三方 KGSL/Turnip 实证：SM8735 设备（vivo iQOO Neo 10）上社区 Turnip 构建在 Android KGSL 上通过游戏实测（`已验证（第三方）`，Android 环境，非 Linux 桌面）；多家社区构建把 A8xx（810/825/829/830）标为 experimental。说明 Turnip 对 825 的 shader/命令流支持已基本成熟，风险主要在与 onyx 的 `msm_drm` 显示栈配合（GBM buffer 格式、10 bpc plane 等 yupei 已踩过的坑，onyx 面板不同需重测）。
- KGSL 内核源码不存在：yupei PORTING 明示「There is no GPU (KGSL) kernel source」，vendor 模块集无法从源码重建（`源码依据`）。onyx 同理只能复用预编译 `msm_kgsl.ko`，受 KMI/CRC 约束。

**路径 A2/B：主线 DRM/msm（a8xx）+ Turnip/Freedreno（msm backend）。**
- 主线现状（`源码依据`，HEAD `204d9a62…`）：`drivers/gpu/drm/msm/adreno/` 已有 `a8xx_catalog.c`/`a8xx_gpu.c`/`a8xx_preempt.c` 等，`adreno_gpu.h` 有 `adreno_is_a810/a829/a830/a840/a845/a850` 判定；catalog 中 chip id 为 810=`0x44010000`、829=`0x44030a00`、830=`0x44050001`、840=`0x44050a01`、845=`0x44041400`、850=`0x44051401` 及 X2-85 家族。**没有 825 的 `0x44030000` 条目**（全文 grep 无此 id）。a829 条目可作模板：`ADRENO_8XX_GEN2`、固件 `gen80900_sqe.fw`/`gen80900_gmu.bin`/`gen80900_aqe.fw`、GMEM 2432 KiB、`max_slices=2`、`gmu_chipid=0x8090000`——但 825 的 GMU chipid、zap 固件、protect/nonctxt 寄存器表、speedbin 是否与 829 相同均`未知`，不得照抄（Mesa 侧 825 与 829 的 gen1/gen2 归类差异已提示两者不可等同）。
- 上游演进（`源码依据`+邮件列表记录）：Qualcomm 2025-09 起的 a8xx 系列以 840（Kaanapali）为先，2026 年陆续补 810/829/830 等；825 尚无人提交。即使补上 catalog 条目，主线路线还缺 SM8735 的 GPU 时钟/GDSC/SMMU/互连 DT 描述与平台层，单加条目不能 probe。
- Mesa 侧 `0xffff44030000` 条目的存在说明 Turnip/Freedreno 用户态已为 msm backend 预留 825 定义，这是主线路线的利好，但不改变内核侧缺口。

**缺口**：onyx KGSL 版本与 Turnip KGSL backend 的 ABI 匹配未实测；Mesa 主线 825 条目对 KGSL id 的覆盖未确认；与 onyx `msm_drm` 的 GBM/合成器配合未验证；主线缺 825 catalog + 平台 DT。
**最小系统必需**：无头最小系统可不用（软件渲染/串口/USB shell）；桌面必需。
**难度**：厂商路线 **中**（同型实证充分，增量为 Mesa 构建、可能的 chip-id 一行补丁、合成器适配）；主线路线 **高**（框架已就绪但条目+平台层+固件参数均需新做并实测）。

### 2.2 显示：<panel-cell-id> / DSI / DRM panel

**原厂证据**（`已验证（本项目）`，硬件清单 §2.3、兼容矩阵 #22）：OLED 1280×2772、520 dpi，panel cell `<panel-cell-id>`；DSI 面板字符串 `qcom,mdss_dsi_o10u_42_02_0a_dsc_vid`（FDT 另有 `..._36_02_0b_dsc_vid` 备选，疑双供面板）；FDT `/soc/qcom,mdss_mdp@ae00000` compatible `qcom,sde-kms`，`dsi_panel_pwr_supply_O10U`，bootargs 含 `msm_drm.oled_wp=...`。刷新率/VRR/HDR/亮度曲线/面板供电与复位 GPIO：`未知`。第一阶段另有第三方记录：stock dtbo 把面板声明为 `dsi_cmd_mode`（自刷新 ABL 最后一帧）——这是 UEFI 阶段观察，不证明 Linux DRM 可用。

**主线状态**（`源码依据`）：`drivers/gpu/drm/panel/` 无 AU655 相关驱动（有 `panel-novatek-nt36532.c`、`panel-samsung-*`、`panel-visionox-*`、`panel-boe-*` 等；AU655 的驱动 IC 型号本身`未知`，不能凭前缀认定厂商/IC）。drm/msm DPU catalog 有 sm8550（9.0）、sm8650（10.0）、milos（10.2）、sm8750（12.0）、glymur（12.2）、eliza（12.4）、kaanapali（13.0），`msm_mdss.c` compatible 至 `qcom,sm8750-mdss`，无 tuna/SM8735。主线路线需新写面板驱动（初始化序列只能来自原厂 DT/驱动逆向）+ DPU/DSI PHY 平台适配。

**相近平台**（`已验证（第三方）`）：yupei 显示走 vendor_dlkm 的下游 SDE `msm_drm` KMS，难点在双 DSI+DSC 每半屏一个 plane、mutter 分屏扫描补丁、GBM 格式（10 bpc plane AddFB 失败需强制 8 bpc）、背光 4096 级映射。onyx 是单面板 1280×2772，**没有双 DSI 分屏问题**，理论上比 yupei 简单；但 DSC video 模式、cmd mode 自刷新、oled_wp 白点参数、亮度/HDR 行为均为 onyx 专用，yupei 的 mutter/GBM 补丁是否需要、需要哪些，未知。sheng（SM8550）主线路线有 `panel-novatek-nt36532e` 等板级适配与背光交接记录，仅证明主线 DSI 面板移植的方法，不证明 onyx 面板可用。

**缺口**：onyx 上 `msm_drm` probe、modeset、背光、刷新率切换均未验证；双供面板（42_02_0a / 36_02_0b）识别逻辑未知；与 Turnip/GBM 的 buffer 格式配合未知。
**最小系统必需**：必需，至少帧缓冲级输出（stage-1 菜单/日志）；完整 KMS 桌面为第二步。
**难度**：厂商路线 **中**（驱动现成，工作在合成器/格式/背光适配与双供识别）；主线路线 **极高**（面板驱动+平台层双缺）。

### 2.3 触摸：Novatek NT38771（SPI / Xiaomi THP）

**原厂证据**（`已验证（本项目）`，硬件清单 §3.1、兼容矩阵 #23）：`NVTCapacitiveTouchScreen` event7，10 MT slot，原始坐标 X 0..127999 / Y 0..277199；模块 `nt38771_touch`（589,824 B，depends `xiaomi_touch,mca_wireless_revchg,msm_drm`，vermagic `6.6.57-4k-gec8b9cedb7ab`）+`xiaomi_touch`；FDT `/soc/qcom,qupv3_1_geni_se@ac0000/spi@a90000/novatek@0` compatible `novatek,NVT-ts-spi`，`/soc/xiaomi_touch` compatible `xiaomi-touch`；模块字符串含固件 `novatek_nt38771_o10u_fw_tm.bin` / `..._csot.bin` 与 THP 配置 `o10u_nova_tm_thp_config.ini` / `o10u_nova_csot_thp_config.ini`（双供：天马/CSOT，与显示双供对应，`理论兼容`推断）。内核内置 `CONFIG_TOUCHSCREEN_NOVATEK_NVT_TS` 未启用。结论：NT38771、SPI、Xiaomi THP——即控制器只输出电容原始帧，坐标由用户态 HAL 计算。

**主线状态**（`源码依据`）：`drivers/input/touchscreen/novatek-nvt-ts.c` 仅支持 NT11205 与 NT36672A，compatible `novatek,nt11205-ts` / `novatek,nt36672a-ts`，Kconfig `depends on I2C`——与 NT38771 的 SPI+THP 形态完全不同，无任何 NT38771/THP 支持。邮件列表有 novatek,nvt-ts binding 允许 SPI 接线的系列（2026-12，针对 NT36672A 等既有 IC），不解决 THP 原始帧解码问题。

**相近平台**（`已验证（第三方）`）：yupei 为 NT36532E + Xiaomi THP，同样无 HAL 就无输入事件；其解法是自写 `yupei-touchd`：读 `/dev/xiaomi-touch`（ioctl magic 'T'，mmap 帧区，poll POLLPRI），手指帧为 60×40 int16 电容矩阵（基线约 10000、手指抬升约 1000），做局部极大值+3×3 质心+最近邻跟踪，发布 uinput 多点设备；固件每次 resume 重载。onyx 的 THP 帧几何、基线/阈值、`/dev/xiaomi-touch` 接口是否一致、tm/csot 两套配置差异，全部`未知`——解码器框架可复用，参数与几何必须按 onyx 实测重标定。另一第三方记录（Xiaomi 17T/chagall TWRP，NT38771 THP）走的是在 recovery 中运行原厂 `vendor.xiaomi.hw.touchfeature-service` HAL 的路线，证明 NT38771 THP 依赖用户态计算这一事实跨平台一致，但该路线依赖 Android HAL 二进制，不适合 NixOS 桌面长期方案（`已验证（第三方）`记录）。

**缺口**：onyx THP 帧格式/几何/配置 ini 语义；固件选择（tm vs csot）与面板双供的对应关系；熄屏唤醒手势、防误触、压感等均未验证。
**最小系统必需**：无头最小系统可缺（USB shell）；桌面必需。
**难度**：厂商路线 **高**（需逆向标定 THP 解码，无 onyx 同型实证；yupei 框架降低但不消除工作量）；主线路线 **极高**（驱动与解码双缺）。

### 2.4 存储：HN8T271EJKX152 UFS

**原厂证据**（`已验证（本项目）`，硬件清单 §4.1、兼容矩阵 #33）：启动设备 `soc/1d84000.ufshc`；FDT `/soc/ufshc@1d84000` compatible `qcom,ufshc`，`/soc/ufsphy_mem@1d80000` compatible `qcom,ufs-phy-qmp-v4-niobe`；UFS 型号 `HN8T271EJKX152`、rev `X004`。LUN 布局/健康状态`未知`。HN8T271EJKX152 是标准 UFS 器件，**不需要器件专用驱动**，可行性取决于主机控制器+PHY+时钟/供电描述，而非闪存型号本身。

**主线状态**（`源码依据`）：`drivers/ufs/host/ufs-qcom.c` 的 of_match 含通用 `qcom,ufshc`（无 drvdata）、`qcom,milos-ufshc`、`qcom,sm8550-ufshc`、`qcom,sm8650-ufshc`、`qcom,sa8255p-ufshc`；`drivers/phy/qualcomm/phy-qcom-qmp-ufs.c` compatible 至 `qcom,sm8750-qmp-ufs-phy`，含 sm8550/sm8750 的 serdes/tx/rx/pcs 初始化表，**无 niobe PHY**。即主线控制器驱动可按通用 compatible 尝试，但 PHY 初始化表、时钟、供电、互连的 tuna 描述缺失，HS 速率能否跑满未知。

**相近平台**（`已验证（第三方）`）：yupei 同 SM8735 平台，UFS 由 stock first-stage 模块在 initramfs 中加载，关键教训是 `modules.load` 非依赖顺序、必须按 `modules.dep` 闭包加载，否则 UFS 不 probe、启动卡 Mi logo。sheng 主线路线 UFS 已实证（NixOS rootfs 在 UFS 上），方法可参考但 PHY/时钟表为 SM8550 专用。

**缺口**：onyx first-stage 模块清单与加载顺序（离线可从 vendor_boot 提取核对）；主线 niobe PHY 参数；加密（userdata FBE）与 Linux 侧无关但影响双系统数据互通预期，需在分区设计中明确。
**最小系统必需**：**必需**，是根文件系统与一切后续工作的前提。
**难度**：厂商路线 **低–中**（同平台实证+模块顺序方法明确，剩 onyx 清单核对）；主线路线 **中**（控制器通用驱动在，PHY/平台描述需补）。

### 2.5 WLAN：Qualcomm WCN7750（qca_cld3）

**原厂证据**（`已验证（本项目）`，硬件清单 §5.1、兼容矩阵 #25）：模块 `qca_cld3_wcn7750`（12,533,760 B，vermagic `6.6.57-android15-8-4k`）+`icnss2`+`cnss2`+`cfg80211`/`mac80211`；接口 `wlan0`/`wifi-aware0`，驱动版本属性 `5.2.1.119O`，双 WLAN 属性开启；固件 `/vendor/firmware/wlan/qca_cld/wcn7750/`（含 `WCNSS_qcom_cfg.ini`、`wlan_mac.bin` 符号链接）；FDT `/soc/qcom,wcn7750`、`/soc/qcom,icnss-direct-link`、`/reserved-memory/wlan_msa_region@a6400000`。冲突项：`wifi.driver.status=unloaded` 与快照 `network=wifi` 不一致，未核实。实际 Wi-Fi 代际/速率`未知`（不得凭 WCN7750 型号推断规格写入结论）。

**主线状态**（`源码依据`）：ath12k 的硬件家族为 QCN9274、WCN7850（hw2.0，PCI id `0x1107`）、QCC2072 等（`drivers/net/wireless/ath/ath12k/wifi7/hw.c`、`pci.c` 全文无 WCN7750）；ath11k 亦无 WCN7750。Linux Wireless 文档的 ath12k 硬件家族清单同样只有 QCN9274 与 WCN7850。原厂 `qca_cld3` 的固件格式/配置（`WCNSS_qcom_cfg.ini`、qca_cld 目录布局）与 ath12k 期望的 `ath12k/WCN7850/hw2.0/{amss,m3,board-2}.bin` 布局不同，**不能假设固件可互换**。linux-firmware 侧有 WCN7750 蓝牙固件条目（Maili 平台，2026-09 记录），但那是蓝牙而非 WLAN ath12k 支持。结论：主线无 WCN7750 WLAN 驱动，且无公开的上游化迹象可引用。

**相近平台**（`已验证（第三方）`）：yupei 同为 WCN7750，Wi-Fi 已实证（NetworkManager、Wi-Fi Direct）：顺序为 `icnss2` 先启动 WPSS（`/sys/kernel/icnss/wlan_en_delay` 1000、`wpss_boot` 1）而非直接 remoteproc，再加载 `qca_cld3_wcn7750` 并 `printf ON > /dev/wlan`；MAC 必须经 `wlan/qca_cld/wcn7750/wlan_mac.bin` → `/mnt/vendor/persist/wlan/` 找到（平板无 modem DMS），且需要 `/vendor/etc/wifi/wcn7750/WCNSS_qcom_cfg.ini`，persist 只读挂载；警告失败 probe 后勿 rmmod（会崩内核）。onyx 是手机（有 modem DMS 的可能性），MAC 来源与 DMS 依赖可能与 yupei 不同，`未知`，需 onyx 专用核对；`icnss2` 与 `cnss2` 在 onyx 上谁主导亦未核实（交接包 C-009）。

**缺口**：onyx 固件文件名全集、persist MAC 路径、WCNSS_qcom_cfg.ini 内容、双 WLAN 行为、`wifi.driver.status` 冲突解释。
**最小系统必需**：桌面必需；无头最小系统可用 USB 网络替代，Wi-Fi 为第二步。
**难度**：厂商路线 **中**（同芯片实证，增量为手机侧 DMS/MAC/固件核对）；主线路线 **极高**（驱动不存在）。

### 2.6 蓝牙：orne（WCN7750 蓝牙核）

**原厂证据**（`已验证（本项目）`，硬件清单 §5.2、兼容矩阵 #26）：`persist.vendor.qcom.bluetooth.soc=orne`；FDT `/soc/bt_tuna` compatible `qcom,wcn7750-bt`；模块 `btpower`（vermagic `6.6.57-android15-8-4k`）+`bluetooth`（可见目录未找到，属 140 个未匹配模块之列）；固件目录同时有 `ornbtfw10.mbn/.tlv/.ver`+`ornnv10.bin` 与 `hmtbtfw20.tlv/.ver`+`hmtnv20.*`。蓝牙版本/BLE/MAC/固件加载状态`未知`。

**主线状态**（`源码依据`）：`drivers/bluetooth/hci_qca.c`/`btqca.c` 有 `QCA_WCN7850` 全套处理（compatible `qcom,wcn7850-bt`），固件命名为 `qca/hmtbtfw%02x.tlv` 等；无 wcn7750/orne 条目。yupei 记录表明 Orne 核与 WCN7850 同 HCI/TLV 协议（用 `hci_uart.qca_soc=wcn7850` 即可驱动），故主线缺口主要是新增 soc 类型/compatible 与固件命名映射，而非协议重写（`理论兼容`，有第三方实证支撑）。

**相近平台**（`已验证（第三方）`）：yupei 蓝牙已实证：WCN7750 "Orne" 核在 `/dev/ttyHS0`，无 serdev 节点，用 `btattach` + 打补丁模块（`hci_uart.qca_soc=wcn7850`、`btqca.bdaddr=` 地址取自 persist `bluetooth/.bt_nv.bin` 写入 NVM、关 in-band sleep、关 memdump 以免整机复位）；固件为 ORNE 1.0（`ornbtfw10.tlv`/`ornnv10.bin`），Linux 按 ROM 1.0 推导请求 `hmtbtfw10.tlv`/`hmtnv10.bin`，故以链接指向 orn 文件；**`hmt*20` 为 Hamilton 2.0，会使芯片复位**。onyx 固件目录同时含 orn*10 与 hmt*20，与此警告直接相关：onyx 应优先核对 orn*10（交接包 C-010），UART 路径（是否 ttyHS0）、地址来源、bt_power rfkill 行为均需 onyx 实测，不得照抄 yupei 参数。

**缺口**：onyx UART 设备节点/波特率、固件选择、MAC 来源、与 Wi-Fi 共用电源轨的开关顺序。
**最小系统必需**：否。
**难度**：厂商路线 **中**（协议与方法实证，参数需重标定）；主线路线 **中**（hci_qca 扩展+DT serdev 节点，工作量可控）——这是少数主线路线不劣于厂商路线的子系统。

### 2.7 音频：WCD9378 / AW882xx / SIA91xx

**原厂证据**（`已验证（本项目）`，硬件清单 §6.1、兼容矩阵 #27）：FDT `wcd9378-codec` 及 rx/tx slaves `okay`，`wcd939x-codec`/slaves 与 `wsa-macro` `disabled`；2× `aw882xx_smartpa@34/@35` `okay`；2× `sipa_i2c_L/R`（`si,sia91xx-i2c`）+`/soc/si_pa_L/R`（`si,sia91xx`）；`lpass_bt_swr` okay；模块 `wcd9378_dlkm`、`aw882xx_dlkm`、`sia91xx_dlkm`、`tfa98xx_dlkm`、`fs19xx_dlkm`、`machine_dlkm`、`lpass_*`、`spf_core_dlkm`、`audio_pkt_dlkm`、`audio_prm_dlkm` 等；`persist.vendor.audio.pa.smartpa_type=aw882xx`；声卡名 `tuna-mtp-snd-card`（含耳机/按键 jack 输入）。功能（扬声器/听筒/耳机/麦克风/通话）全部未验证；ACDB/mixer/UCM 拓扑`未知`。

**主线状态**（`源码依据`）：`sound/soc/codecs/` 有 `wcd9378-sdca.c`+`wcd9378-sdw.c`，Kconfig 仅 `SND_SOC_WCD9378_SDCA`（"Qualcomm Tambora (WCD9378) SDCA codec"）——即主线只有 SDCA 形态。邮件列表记录：WCD9378 的 mobile（non-SDCA）形态驱动系列 2026-07 首发（Fairphone 6/SM7635 实测 TX 采集）、2026-11 v3 补 non-SDCA 模式（TX+HPH 播放，MBHC/EAR 未实现），截至主线 HEAD 文本核对，mobile 形态尚未进入主线树（树内无对应 Kconfig/文件，`源码依据`）。AW882xx、SIA91xx 在主线无驱动（有 aw88081/aw88166/aw88261/aw88395/aw88461 等不同型号，不得等同）；`sound/soc/qcom/` 无 tuna/SM8735 声卡机器驱动（有 sm8250、lpass-sm8650、x1e80100 等）。LPASS macro（rx/tx/va/wsa）主线有基础，但整机拓扑、SoundWire 枚举、功放保护算法均缺。

**相近平台**（`已验证（第三方）`）：yupei 音频已实证（4× SIA91xx 扬声器+麦克风），但路径是厂商 AudioReach 全栈：ADSP audio PD 需 `pd-mapper`+`adsprpcd audiopd` 在 ADSP 启动时运行，声卡 `tuna-mtp-snd-card` 出现 54 个 back-end PCM；播放需 AudioReach 用户态（ARGS/GSL+AGM+PAL）按 ACDB 建 DSP 图，Xiaomi mixer overlay 必须合并（否则只有一颗功放出声），PipeWire 插件需补丁做 4 声道映射。onyx 与 yupei 的差异是结构性的：onyx 为 WCD9378 codec + 2× AW882xx + 2× SIA91xx（yupei 无 WCD9378 参与扬声器路径、4× SIA91xx），ACDB/mixer/功放场景配置必须来自 onyx stock，yupei 的 device-configs 适配方法可复用、配置内容不可复用。sheng 主线音频（WCD9380+CS35L43+UCM2）与 onyx 拓扑无关，仅作主线方法参考。

**缺口**：onyx ACDB 文件集、mixer overlay、AW882xx 与 SIA91xx 的分工（听筒/扬声器/保护）、耳机 MBHC、通话音频路径。
**最小系统必需**：否。
**难度**：厂商路线 **高**（框架实证但拓扑专用、配置逆向量大）；主线路线 **极高**（codec mobile 形态未合并+功放无驱动+无声卡）。

### 2.8 相机

**原厂证据**（`已验证（本项目）`，硬件清单 §6.2、兼容矩阵 #28）：7 个 camera ID（`back_main=0x80`、`back_ultra=0x370_`、`front_main=0x71` 等属性片段）；模块 `camera`（5,066,752 B）+`cameramsger`；FDT `/soc/qcom,cam-cpas@ac13000`、csiphy0..4 okay、`csiphy2@adad000` compatible `qcom,csiphy-v2.2.1-o10u`、`qcom,camcc`、`qcom,cam-crm-v2`、`qcom,cvp@ab00000`；V4L 节点 `video0 cam-req-mgr`、`video1 cam_sync`、subdev0..21；固件 `CAMERA_ICP*.elf` 等。**各传感器型号、CSI 通道、ISP 拓扑、EEPROM/校准全部`未知`**——这是本项最大的信息缺口，连传感器驱动选型都无从谈起。

**主线状态**（`源码依据`）：`drivers/media/platform/qcom/camss/` compatible 至 `qcom,sm8650-camss`，另有 kaanapali 资源定义（`CAMSS_KAANAPALI`）；iris 视频编解码 compatible 至 `qcom,sm8750-iris`/`qcom,milos-iris`。无 SM8735 camss 资源，传感器驱动需逐颗确认型号后查主线（常见 Sony/Samsung/OmniVision 传感器主线覆盖不一），且主线 camss 只提供 RAW 抓取路径，3A/ISP 后处理需 libcamera 管线逐机调校。

**相近平台**：yupei README 明示相机 ❌「Need Qualcomm's closed camera stack — not realistic on Linux」（`已验证（第三方）`的否定结论）；sheng NixOS 仅做到前后摄 RAW10 实际抓取，libcamera/自动曝光/桌面相机应用待完善（`已验证（第三方）`）。即同类平台的最佳现状是 RAW 抓取，完整相机体验无先例。

**缺口**：传感器型号枚举（需只读补充采集或查 onyx 设备树/固件清单）；ISP/CVP 闭源栈无 Linux 用户态；校准数据路径。
**最小系统必需**：否。建议明确排除首发目标。
**难度**：厂商路线 **极高**（闭源 camera HAL/ISP 栈）；主线路线 **极高**（平台资源+传感器+管线三缺）。

### 2.9 充电/电池：bq27z561 / sc8581 / hl7603 / MCA

**原厂证据**（`已验证（本项目）`，硬件清单 §6.3、兼容矩阵 #29）：模块 `bq27z561`（"TI BQ27Z561 Driver"）、`sc8581_sy6541`（"southchip SC8581 driver"）、`sc8541`、`sc7601`、`sc96281_comp`、`nuvolta_1652`、`hl7603`、`mca_*`；FDT `bq27z561_standlone@55`（`ti,bq27z561_master`）okay、`sc8581_master@6f` okay、`hl7603@77`、`pmic_glink/mca,adsp_glink` okay；`qcom,battery_charger` disabled，MCA 的 `mca_platform_cp`/`mca_protocol_pd`/`mca_protocol_qc`/`mca_strategy_quick_charge`/`mca_buckchg_jeita` okay，无线充平台节点 disabled。充电协议/PD-PPS/电池型号/曲线`未知`；快照仅 `battery=12% charging=false`。

**主线状态**（`源码依据`）：bq27z561 有主线驱动 `drivers/power/supply/bq27xxx_battery*.c`（compatible `ti,bq27z561`，寄存器布局与 Flags 位定义在驱动内；2026 年仍有 bq27z558/bq27z746 等同族扩展与中断支持补丁）——电量计是本项唯一主线现成件。sc8581、hl7603、sc8541 等电荷泵/无线充 IC 在 `drivers/power/supply/` 无对应驱动（该目录 Qualcomm 相关仅 `qcom_battmgr`、`qcom_smbb`、`qcom_smbx`）；Xiaomi MCA 策略栈（快充协商、JEITA、fake_soc 等）无主线对应。`qcom_battmgr`+`pmic_glink` 可提供 PMIC 侧电池信息通道，但与 onyx 的 MCA 拓扑关系`未知`。

**相近平台**（`已验证（第三方）`）：yupei 电池/充电已实证（真实百分比、QC 3.5 快充、低电关机保护），但暴露了 MCA 的 Linux 适配坑：MCA 发 `CAPACITY_LEVEL_CRITICAL` 后 Linux 无人处理导致电池放到 2.5 V，需自写 battery-guard（<3.3 V 关机、用 `strategy_fg/fake_soc` 镜像 raw_soc、修正 `current_now` 符号）；Xiaomi 快充被 `pd_verifed` 门控（Android 用户态适配器认证服务置位）。onyx 的 MCA 节点集与 yupei 相近但充电 IC 组合不同（onyx 有 sc8581/hl7603 等），battery-guard 的**安全逻辑必须移植、参数必须按 onyx 电池重标定**；在未验证前，Linux 侧长时间运行的电池安全是真实风险，不是体验问题。

**缺口**：onyx 电池型号/容量/电压曲线；sc8581/hl7603 拓扑与使能条件；PD/PPS 协商由谁主导（ADSP charger_pd vs MCA protocol_pd）；`pd_verifed` 等效门控。
**最小系统必需**：**必需**——至少电量/电压读取与低电保护；快充可后置，慢充/维持供电路径需先确认。
**难度**：厂商路线 **中**（MCA 现成，安全守护与参数标定为增量）；主线路线 **高**（电量计低、快充策略极高，综合取高）。

### 2.10 USB / Type-C / PD

**原厂证据**（`已验证（本项目）`，硬件清单 §5.4、兼容矩阵 #34）：模块 `dwc3_msm`、`usb_f_gsi`；内核 `CONFIG_USB_DWC3=y`、`USB_GADGET/CONFIGFS/TYPEC=y`，gadget 网络 `CDCETHER/NCM/EEM=m`（RNDIS host 未启用）；Type-C port0 `data_role=host [device]`、`power_role=source [sink]`、PD revision 3.0，`usb_role=none`；FDT `ssusb@a600000`（`qcom,dwc-usb3-msm`）、`dwc3@a600000`（`snps,dwc3`）、`hsphy@88e3000`（`qcom,usb-snps-eusb2-phy`）、`ssphy@88e8000`（`qcom,usb-ssphy-qmp-dp-combo`，disabled）、`qcom,ucsi`、`qcom,altmode`。OTG/host-device 切换/USB 网络实际可用性`未知`。

**主线状态**（`源码依据`）：dwc3 核心、`drivers/usb/typec/ucsi/ucsi_glink.c`、`drivers/soc/qcom/pmic_glink.c`+`pmic_glink_altmode.c` 均在主线；QMP combo PHY（`phy-qcom-qmp-combo.c`）compatible 至 `qcom,sm8750-qmp-usb3-dp-phy`；eUSB2 repeater 有 `qcom,pm8550b-eusb2-repeater` 等。无 tuna 的 PHY 初始化表/时钟描述，ssphy disabled 提示 DP altmode 路径在原厂配置下未启用（原因`未知`）。

**相近平台**（`已验证（第三方）`）：yupei USB-C host/device+USB 网络 SSH 已实证，关键点是 dwc3-msm 只在 device 模式建 UDC、角色通常来自 ADSP pmic_glink，需强制 `/sys/.../ssusb/mode=peripheral` 并启动 ADSP；sheng 主线路线证明完整链路依赖 ADSP/CDSP 固件→`msm/adsp/charger_pd` PDR UP→`ucsi_glink`→`/sys/class/typec`→usb_role，缺固件则 Type-C 为空（但 DWC3 host 本身未必坏）。onyx 的 ADSP 固件加载顺序与 charger_pd 依赖需按此链路逐级核对。

**缺口**：onyx ADSP/CDSP 固件清单与加载顺序；UCSI 注册条件；DP altmode 是否可用；gadget NCM 与主机侧驱动配合。
**最小系统必需**：**必需**——USB 网络/SSH 是无显示、无 Wi-Fi 时的唯一调试通道，也是供电入口。
**难度**：厂商路线 **低–中**（同平台方法实证，剩固件链核对）；主线路线 **中**（框架齐全，PHY/时钟/PD 链需补）。

### 2.11 传感器

**原厂证据**（`已验证（本项目）`，硬件清单 §6.5、兼容矩阵 #31）：FDT base 无传感器控制器节点；IIO 仅 `iio:device0`（PMIC VADC）与 `iio:device1`（glink-adc）；指纹仅有内核配置（`CONFIG_INPUT_FINGERPRINT=y`、`CONFIG_FINGERPRINT_MI_FP=m`、`CONFIG_FOD_FINGERPRINT=y`），节点/型号未确认。加速度计/陀螺仪/光线/距离/霍尔的具体硬件与总线`未知`——FDT base 未发现不等于不存在（可能在 overlay 或 ADSP 侧）。

**主线状态**（`源码依据`+`理论兼容`）：主线无 Qualcomm SSC 的内核 IIO 驱动；可行路径是用户态 libssc（postmarketOS 生态）经 QRTR QMI 访问 ADSP 传感器核，配合 iio-sensor-proxy 的 ssc 后端——这不是内核驱动问题，而是 ADSP 固件+注册表+用户态服务问题。指纹在主线无 onyx 对应驱动，且依赖 TEE，首发应排除。

**相近平台**（`已验证（第三方）`）：yupei 传感器已实证（加速度计 LSM6DSO、光线、距离、指南针，均在 ADSP SSC，QMI service 400 over QRTR）：需 `adsprpcd sensorspd` 在 ADSP 启动前运行、带 stock 的 `/vendor/etc/sensors`、`/odm/etc/sensors`、`/vendor/lib/rfsa/adsp`，SSC 注册表会写 persist，故给 `persist/sensors` 做 overlay（工厂分区不动）。sheng NixOS 同样以 SSC+libssc+iio-sensor-proxy 实证四类传感器，并明确该方案不产生 kernel IIO 节点。onyx 的传感器清单、SSC 注册表内容、persist overlay 路径需专用核对；onyx 为手机，距离/光线传感器对通话/亮度的意义大于平板，但首发可只做加速度计+光线。

**缺口**：onyx 传感器型号清单；SSC 服务可用性；注册表 overlay 策略；指纹型号/总线。
**最小系统必需**：否（自动旋转、自动亮度等桌面体验相关）。
**难度**：厂商路线 **中**（方法双实证，清单与注册表需核对）；主线路线 **高**（仍依赖 ADSP 固件与用户态栈，平台层另缺）。

### 2.12 调制解调器（Modem）

**原厂证据**（`已验证（本项目）`，硬件清单 §7.3、兼容矩阵 #18）：`/vendor/modem_firmware/image` 246 MiB（`modem.b00..b34`、`modem_dtb`、`modem_pr`、`modemr.jsn`）；modem/modemst1/modemst2/fsg/fsc 等分区存在且属禁止写清单。交接包**未枚举** modem 的内核模块、rmnet/IPA 接口、QMI 服务或 SIM 状态——本项的 onyx 侧证据最薄，拓扑基本`未知`。

**主线状态**（`源码依据`+框架知识）：remoteproc（qcom PAS）、QRTR、rmnet、IPA、QMI 编解码等框架均在主线，`drivers/soc/qcom/` 有 `rmtfs_mem.c`、`qcom_pd_mapper.c`、`pdr_interface.c` 等组件；但无 SM8735/tuna 的 MPSS remoteproc DT 描述、IPA 配置、modem 电源/时钟序列。ModemManager 对集成式 Qualcomm modem 的 rpmsg/QRTR 路径长期为 WIP 状态（上游 MR 记录），语音通话还涉及 ADSP 音频路由（q6voice 类路径）与 IMS，复杂度远超数据连接。

**相近平台**：yupei 是 Wi-Fi 平板，**无 modem**，其 Wi-Fi 方案甚至依赖「无 modem DMS」这一前提，对 onyx modem 无参考价值。sheng 同为平板，无 modem 实证。唯一相近的第三方记录是 SM8750 手机（Galaxy S25+）在厂商内核+vendor 驱动上实现 LTE 数据与来电（通话麦克风与相机未通），其文档明确大量硬件依赖 Android 二进制（audio DSP 图、modem 所需 TrustZone 服务、camera HAL），且有 rmnet 操作不当 panic 等风险（`已验证（第三方）`记录，Samsung 平台，与 onyx 仅同为 Qualcomm 厂商栈路线）。这说明厂商路线下 modem 数据连接「有人做到过」，但工作量与风险都高，且 onyx 的 Xiaomi 侧服务依赖完全未知。

**缺口**：onyx modem 模块/接口枚举（只读补充采集）；rmtfs/校准分区只读访问策略（persist/modemst 绝不可写）；QMI 服务清单；SIM/eSIM 形态；语音/IMS 路径。
**最小系统必需**：否。Wi-Fi+USB 网络足够支撑首发与桌面阶段，modem 应列为远期目标并单独评估。
**难度**：厂商路线 **高–极高**（数据连接高、语音极高）；主线路线 **极高**。

## 3. 最小系统驱动子集建议

按「能启动、能调试、能安全运行」分三层，前一层是后一层的前提。全部建立在路线 A（厂商 GKI+vendor 模块）上；每层验收都应以 dmesg/sysfs/功能实测为准，模块加载成功不算通过（交接包红线）。

**L0 无头最小系统（首个里程碑）**
- UFS（first-stage 模块按 `modules.dep` 闭包加载）+ ext4 rootfs；
- USB gadget NCM + SSH（强制 peripheral 模式，ADSP 固件链按 §2.10 核对）；
- 电量/电压读取 + battery-guard 低电保护（§2.9，未就绪前禁止长时间无人值守运行）；
- gpio-keys/pmic_pwrkey 电源键与音量键；
- 帧缓冲级显示输出（`msm_drm` probe + 单 plane modeset，能显示日志即可，不要求合成器）。
- 验收：冷启动进 systemd、SSH 登录、UFS 读写、充电状态可读、连续运行数小时无电池异常。

**L1 桌面最小系统**
- L0 全部 + KMS 完整 modeset/背光 + Turnip(KGSL)+Zink 硬件渲染 + 合成器（mutter/wlroots 二选一，按 GBM 格式实测决定补丁集）；
- NT38771 THP 解码守护进程（uinput 多点）；
- WLAN（icnss2/WPSS 顺序 + persist MAC 只读）；
- 蓝牙（btattach + orn 固件）与传感器（SSC 加速度计+光线）可并行推进，不阻塞桌面。
- 验收：图形登录、多点触摸、Wi-Fi 联网、GPU 渲染像素校验、熄屏/亮屏恢复（不要求 suspend，yupei/sheng 均以熄屏 idle 代替，onyx 同策略）。

**L2 完整体验（逐项独立评估，不设统一期限）**
- 音频（AudioReach 全栈 + onyx ACDB/mixer）、快充（MCA 策略+`pd_verifed` 等效路径）、USB host/OTG 与 DP altmode、其余传感器、触觉/LED。
- 明确排除首发与 L1：相机、调制解调器、指纹、NFC/eSE、suspend——均依赖闭源栈或未枚举硬件，单独立项前不承诺。

**顺序建议**：先做离线工作（vendor_boot 解包核对 first-stage 模块清单、KMI/CRC 比对、固件清单与 yupei 对照表、THP 配置 ini 与 ACDB 文件枚举），再进入 L0 实机验证；THP 解码与音频配置两项高难度工作应在 L0 期间并行启动参数采集，避免成为 L1 的串行阻塞。

## 4. 厂商 BSP / 相近平台源码清单（2026-12-24 核对）

| 仓库 | URL | 分支/HEAD commit | 与 onyx 的关系 | 证据 |
|---|---|---|---|---|
| torvalds/linux（主线） | https://github.com/torvalds/linux | HEAD `204d9a62039b78714199e4e77b03d07618af1f3e`（2026-12-22） | 主线状态判定基准（稀疏树文本核对） | `源码依据` |
| Mesa | https://gitlab.freedesktop.org/mesa/mesa | HEAD `01ab6fbb3dc1a23cc10868b960edb4bbb7e9111a`（ls-remote）；`freedreno_devices.py` 经 GitLab API 读 main | Turnip/Freedreno 825 条目 | `源码依据` |
| KoryoSony/arch-xiaomi-pad8（yupei） | https://github.com/KoryoSony/arch-xiaomi-pad8 | HEAD `623f98275210b5e65109da1f2cb65686551eaf56`（2026-10-15） | 同 SM8735 平板完整 Linux 实证；PORTING.md 为主要依据 | `已验证（第三方）`+`源码依据` |
| DotRedstone/nixos-sheng | https://github.com/DotRedstone/nixos-sheng | HEAD `aa082a774b258997f7a8e2ca80be10e26ea19556`（2026-12-21） | SM8550 主线 NixOS；SSC/USB-C PD 链/RAW 相机方法参考 | `已验证（第三方）`+`源码依据` |
| DotRedstone/linux-sheng | https://github.com/DotRedstone/linux-sheng | 默认 HEAD `3ad46e68109dedfde324dbbce55dbafe7631a649`（sheng-7.0）；另有 `exp/sheng-7.3-baseline` `9ce9cb0e1543980f85f5a44c074e44c569cf793d` 等分支 | sheng 主线内核（nixos-sheng 文档引用 7.3 基线，与默认分支口径不同，引用时须注明） | `源码依据`（ls-remote） |
| MiCode/Xiaomi_Kernel_OpenSource | https://github.com/MiCode/Xiaomi_Kernel_OpenSource | HEAD `f5a2b56a8734c73bbf1b0992445f05997643a923`；分支 `onyx-v-oss` `58e48d87fdc02f1e2978547f75ea524962217cc5`、`yupei-w-oss` `370782f6fadd2e9cd25d23dc96a325bcb98470a7`、`sheng-u-oss` `29db5d592c5b577aa9d9611da988a5e071d100dd` | Xiaomi 官方内核开源；yupei 证明其树不完整（无 KGSL、mca/hwid 缺失、vendor 模块不可重建），onyx 分支完整性未逐文件核对（`未知`） | `源码依据`（ls-remote） |
| xiaomi-onyx-dev/android_kernel_xiaomi_sm8735 | https://github.com/xiaomi-onyx-dev/android_kernel_xiaomi_sm8735 | `lineage-24.0` `17f13b4bd0bec2c2682c05b345213a14b8f2a025`；`lineage-23.2`（默认）`09a5a2714470988d6a84f4b3677754af1479b037` | onyx 社区 Android 内核（6.6.144，交接包 REF-09） | `源码依据`（ls-remote）+交接包 |
| xiaomi-onyx-dev/android_device_xiaomi_onyx | https://github.com/xiaomi-onyx-dev/android_device_xiaomi_onyx | 默认 HEAD `43e48191f1c2ce2ed29e299d18731a10ed0ddcaa` | onyx 设备树（Global 基线，与国行差异见交接包） | `源码依据`（ls-remote）+交接包 |
| postmarketOS/pmaports | https://gitlab.com/postmarketOS/pmaports | HEAD `817ed870e92a64963d926354fb74c75090811fcc` | 无 onyx/yupei/sheng 设备包（API 目录枚举） | `源码依据` |
| code002-2/Xiaomi-pad-6s-pro-Linux、sonicepro/Linux-xiaomi-sheng | https://github.com/code002-2/Xiaomi-pad-6s-pro-Linux 、https://github.com/sonicepro/Linux-xiaomi-sheng | HEAD `48c3155e6c165706f426811773316bd1055fd5e3`、`1f196ae4790c508a358c1cb9b1fbef0d3aea9903` | sheng 早期 Linux 移植（交接包 REF-03/04 已详述，本次仅 ls-remote 复核 HEAD 未变） | `源码依据`+交接包 |

说明：Qualcomm 厂商 BSP（CodeLinaro `kernel-qcom` 等）在 a8xx 邮件系列中被引用为 DT 补丁来源，本次未直接核对该仓库，不对其内容下结论（`未知`）。Xiaomi 的 `vendor_qcom_opensource_*`、`vendor_xiaomi_proprietary_touch-driver` 等 out-of-tree 模块仓库据 yupei PORTING 记录存在且仅作调试参考、未被重建；onyx 对应分支/完整性未核对。

## 5. 来源清单

**交接与本项目**
1. `~/workspace/user/files/ONYX_LINUX_PACKAGE.md`——兼容矩阵（#22–#36、C-008–C-012、REF-01–REF-12）、硬件清单（§2–§7）、风险 R-001/R-002/R-012/R-017/R-019。onyx 侧全部枚举证据来源，等级 `已验证（本项目）`（枚举非功能验证）。
2. `~/workspace/onyx-linux/docs/boot-chain/UEFI_FEASIBILITY_PHASE1.md`——R-001 更正、UEFI≠Linux 驱动的区分、DT/ACPI/GOP 未解结论。

**上游源码（2026-12-24 直接核对）**
3. torvalds/linux HEAD `204d9a62…` 稀疏树：`drivers/gpu/drm/msm/adreno/{a8xx_catalog.c,adreno_gpu.h}`、`drivers/gpu/drm/panel/`、`drivers/input/touchscreen/novatek-nvt-ts.c`、`drivers/ufs/host/ufs-qcom.c`、`drivers/phy/qualcomm/{phy-qcom-qmp-ufs.c,phy-qcom-qmp-combo.c,phy-qcom-eusb2-repeater.c}`、`drivers/net/wireless/ath/ath12k/wifi7/{hw.c,pci.c}`、`drivers/bluetooth/{hci_qca.c,btqca.c}`、`sound/soc/codecs/{wcd9378-sdca.c,Kconfig}`、`drivers/power/supply/`、`drivers/media/platform/qcom/{camss,iris}/`、`drivers/usb/typec/ucsi/ucsi_glink.c`、`drivers/soc/qcom/`、`arch/arm64/boot/dts/qcom/`。
4. Mesa main `src/freedreno/common/freedreno_devices.py`（GitLab API 原文）：Adreno 825/829/830 条目与 a8xx_gen1/gen2 属性组。
5. KoryoSony/arch-xiaomi-pad8 `623f9827…`：README 状态表、docs/PORTING.md（§Bring-up order、Lessons 1–40）、mesa/0001-freedreno-add-Adreno-825.patch.py（纯文本阅读，未运行任何脚本）。
6. DotRedstone/nixos-sheng `aa082a77…`：README_zh 状态表、docs/sheng-firmware-and-usbc_zh.md、传感器/相机/音频相关文档（纯文本阅读）。
7. MiCode、xiaomi-onyx-dev、linux-sheng、pmaports、sheng 早期仓库：`git ls-remote` 分支/HEAD 与 GitLab API 目录枚举（见 §4 表）。

**邮件列表与第三方记录（网页搜索，2026-12-24）**
8. drm/msm a8xx 系列（Qualcomm，2025-09 起，840 先行）：https://lwn.net/Articles/1040164/ 及 lore.kernel.org 系列索引。
9. WCD9378 codec 系列（2026-07 首发、2026-11 v3 non-SDCA）：https://lore.kernel.org/linux-devicetree/20260729000649.263426-1-jorijnvdgraaf@catcrafts.net/ 、https://lists.openwall.net/linux-kernel/2026/11/27/1724 。
10. Mesa 825 上游化记录：lfdevs/mesa-for-android-container releases（"remove unofficial support for Adreno 825, as upstream has added official support"）、Droid-Deck Drivers release（"freedreno: Add Adreno 825 (`955dffdd67`)"）：https://github.com/lfdevs/mesa-for-android-container/releases 、https://github.com/Droid-Deck/Drivers/releases/tag/DD-Turnip-v1.1.0 。
11. SM8735 社区 Turnip 实测（Android KGSL）：https://github.com/trefeon/snapdragon-8s-gen4-sm8735-adreno825-peanuts-kit/releases/tag/v1.1.0 。
12. NT38771 THP 跨平台记录（chagall TWRP 运行原厂 HAL）：https://github.com/advnirr/twrp_device_xiaomi_chagall/blob/HEAD/README.md 。
13. SM8750 厂商栈 Linux+LTE 第三方记录：https://github.com/etonedemid/betterpa2q 。
14. ath12k 硬件家族文档：https://wireless.docs.kernel.org/en/latest/en/users/drivers/ath12k/submittingpatches.html 。
15. bq27z561 主线驱动与同族扩展记录：主线树 `drivers/power/supply/bq27xxx_battery*.c` 及 lore 补丁系列（bq27z558/bq27z746，2026-08/11/12）。

## 6. 未知项与下一步（离线优先）

1. **KMI/CRC**：onyx vendor 模块 `__versions` 与候选 GKI 内核 `Module.symvers` 比对（决定路线 A 是否成立的第一门禁，交接包 R-002）。
2. **first-stage 清单**：离线解包 stock `vendor_boot`，核对 UFS/USB/时钟/供电模块与 `modules.load`/`modules.dep`（L0 前提）。
3. **固件清单对照**：onyx `/vendor/firmware`、bt_firmware、dsp、modem 清单与 yupei 逐名对照，标注 orn/hmt、WLAN MAC、ADSP/CDSP 加载顺序（交接包 R-017、C-009/C-010）。
4. **THP 参数采集**：`o10u_nova_*_thp_config.ini` 语义与帧几何（需只读设备采集或固件/配置离线分析；决定触摸难度是否从高降为中）。
5. **音频配置枚举**：onyx ACDB/mixer overlay 文件集与 AW882xx/SIA91xx 分工（C-011）。
6. **传感器/相机/指纹型号枚举**：只读补充采集，决定 L2 是否立项（C-011/C-012）。
7. **MiCode `onyx-v-oss` 完整性**：与 yupei 分支对照缺失路径（KGSL/mca/hwid），确认只能作参考还是可构建 GKI Image。
8. **Mesa KGSL id 覆盖**：确认主线 825 条目对 KGSL backend 的匹配行为，决定是否仍需 yupei 的一行补丁。

> 本报告为云端只读预研，未接触设备、未执行任何刷写/分区/解锁操作，未运行第三方代码。所有「可用/实证」表述均带证据等级；onyx 本机 Linux 功能验证为零，L0 验收前不得声称任何子系统已在 onyx 上可用。
