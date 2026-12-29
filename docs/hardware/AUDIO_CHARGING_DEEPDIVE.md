# ONYX-LINUX 音频与充电深挖（AUDIO_CHARGING_DEEPDIVE）

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735，Adreno 825，16 GB，HyperOS 3 / Android 16，6.6.77 Android GKI）；Bootloader 已解锁（用户确认），KSU/SUSFS 伪装 `ro.boot.*`，不得以属性判锁（R-001）。
- 日期：2026-12-24（Asia/Shanghai）；所有公开来源访问日期均为 2026-12-24。
- 范围与红线：公开免费只读文本研究。**未接触设备，未运行克隆代码，未构建，未下载大固件，未分享私人信息，只新增本文件。** 上游现状以第二阶段报告已核对的主线 HEAD 为基准并辅以公开邮件列表/文档文本复核；未重新克隆内核树。
- 前置文件：`docs/hardware/DRIVER_FEASIBILITY_PHASE2.md` §2.7（音频）、§2.9（充电）、§2.6（蓝牙）、§2.10（USB/PD）、§3（最小系统分层）；`RESEARCH_INDEX.md`；交接包 `~/workspace/user/files/ONYX_LINUX_PACKAGE.md` 硬件清单 §6.1/§6.3、兼容矩阵 #27/#29、C-011、R-017/R-019/R-020。
- 路线前提（与全项目一致）：ACK 自建 GKI + 原厂 vendor 模块（路线 A）为首发；UEFI DT/FDT 发布未解，首发最小系统 USB/SSH 先行。音频与充电的结论都建立在「原厂 DTB/dtbo + vendor_dlkm 模块可加载」这一尚未在 onyx Linux 上验证的前提上（KMI/CRC 为第一门禁）。
- 证据分级（全文统一）：
  - `已验证（本项目）`：交接包 onyx 只读枚举（FDT/模块/属性/声卡名）。**枚举 ≠ 功能验证**；扬声器/听筒/耳机/麦克风/通话/充电功能全部未测。
  - `已验证（第三方）`：公开项目真机结果，本项目未复现（yupei 同 SoC 平板、Fairphone 6、OnePlus Pad 3 等，逐项标注机型）。
  - `源码依据`：2026-12-24 核对的公开源码树/commit/邮件列表补丁文本。
  - `理论兼容`：由同核/同协议/同框架推导，未在 onyx 或同型硬件验证。
  - `未知`：无足够证据，明确标注，不以推测填充。凡涉及安全阈值的数字，若非来自器件资料，一律标注为「项目策略建议」而非硬件规格。

## 0. 核心结论（先读）

1. **音频是桌面阶段的高难度项，不是首发阻塞项。** onyx 拓扑为 WCD9378 codec + 2× AW882xx smart PA + 2× SIA91xx（`已验证（本项目）`枚举），与 yupei 的 4× SIA91xx、无 WCD9378 参与扬声器路径结构性不同。厂商路线依赖 ADSP AudioReach 全栈（pd-mapper + adsprpcd audiopd + ARGS/GSL + AGM + PAL + onyx 专属 ACDB/mixer overlay），框架方法有 yupei 实证、配置内容零可复用。主线路线更远：WCD9378 只有 SDCA 形态已合并，mobile（non-SDCA）形态为 2026-11 的 v3 补丁系列、截至主线 HEAD 核对未合并；AW882xx、SIA91xx 无主线驱动；无 tuna 声卡。难度：厂商路线**高**，主线路线**极高**。
2. **充电是首发安全项，不是体验项。** 电量读取与低电保护必须进 L0；快充必须后置到桌面阶段末尾。bq27z561 电量计是两条路线中唯一有主线驱动的器件，但 onyx FDT compatible 为 `ti,bq27z561_master`，与主线 `ti,bq27z561` 不一致，原厂 DT 不能直接绑定主线驱动。sc8581/hl7603/MCA 策略栈无主线对应。yupei 已实证 MCA 在 Linux 下的真实危险：`CAPACITY_LEVEL_CRITICAL` 无人处理可把电池放到 2.5 V。难度：只读+守护**中**，快充**高–极高**。
3. **hl7603 大概率不是充电 IC，而是升压转换器。** 其公开 product brief 显示为 2.5 MHz 同步升压、I2C 调压、应用含音频 PA 与 USB OTG 供电（`源码依据`，见 §2.2）。它在 onyx 上的实际负载（smart PA 供电升压 / OTG VBUS / 其他）`未知`，但这意味着音频功放供电与「充电」清单存在交叉：音频 bring-up 前必须先确认 hl7603 角色与默认状态，禁止在未确认时改写其输出电压。
4. **首发降级明确可行**：无声最小系统（USB/SSH）→ 蓝牙音频 / USB 音频替代 → 厂商 AudioReach 扬声器 → 麦克风/耳机 → 通话音频（依赖 modem，远期）。充电首发只做「只读遥测 + 外部限流（标准 5 V 源）+ 温度监控 + 低电关机守护」，禁止一切快充协商实验、电荷泵使能、JEITA 表改写、电量计校准/解封。
5. **ADSP 是音频、充电 PD、传感器的共享单点。** audiopd、charger_pd、sensorspd 同在 ADSP 上；为音频重启/重载 ADSP 可能同时打断 Type-C PD 角色协商与传感器。Bring-up 顺序必须把 ADSP 固件链当作一个整体验收，不能三个子系统各调各的。

## 1. 音频拓扑

### 1.1 onyx 原厂枚举（已验证（本项目），功能未验证）

交接包硬件清单 §6.1、兼容矩阵 #27、输入设备清单：

| 部件 | 枚举证据 | 状态 |
|---|---|---|
| WCD9378 codec | FDT `wcd9378-codec` 及 rx/tx slaves `okay`；模块 `wcd9378_dlkm`、`wcd9xxx_dlkm` | okay（枚举） |
| WCD939x / WSA macro | FDT `wcd939x-codec`/slaves、`wsa-macro` 均为 `disabled`；模块 `wcd939x_dlkm` 存在 | disabled——模块存在但节点禁用，疑为 vendor_dlkm 公共超集，未装配/未启用（`理论兼容`推断，不得认定 onyx 有 WSA 功放） |
| AW882xx smart PA ×2 | FDT `aw882xx_smartpa@34/@35` `okay`（I2C 地址 0x34/0x35）；模块 `aw882xx_dlkm`；属性 `persist.vendor.audio.pa.smartpa_type=aw882xx` | okay（枚举）；具体型号/PID `未知`（AW882xx 是下游驱动家族名，覆盖多个 PID） |
| SIA91xx ×2 | FDT `sipa_i2c_L/R`（`si,sia91xx-i2c`）+ `/soc/si_pa_L/R`（`si,sia91xx`）；模块 `sia91xx_dlkm` | okay（枚举）；具体型号 `未知` |
| 其他 PA 模块 | `tfa98xx_dlkm`、`fs19xx_dlkm`、`wcd938x_dlkm` 模块存在，FDT 无对应 okay 节点记录 | 疑公共超集（同上）；**不得**据模块清单宣称 onyx 装有 TFA98xx/FS19xx/WCD938x |
| LPASS / SoundWire | `lpass_bt_swr@6CA0000` okay；`lpass_cdc_*`、`lpass_bt_swr_dlkm`、`btfm_slim_codec` 模块；`audio-pkt`、`q6prm` FDT 节点 | okay（枚举） |
| AudioReach 内核侧 | `spf_core_dlkm`、`audio_pkt_dlkm`、`audio_prm_dlkm`、`machine_dlkm` 模块 | 枚举；SPF=Signal Processing Framework（ADSP 侧图引擎的内核通道） |
| 声卡 | `/proc/asound/cards` 为 `tuna-mtp-snd-card`；event8/9 为 `tuna-mtp-snd-card Headset Jack` / `Button Jack` | Android 侧枚举；Linux 侧声卡出现与否 `未知` |
| 用户态 | Dolby DAX `DAX3_3.12.0.8_r1` 属性 | 专有后处理，首发排除（见 §1.5） |

**AW882xx 与 SIA91xx 的分工 `未知`，是音频项的第一未知。** 已知约束只有三条：① `smartpa_type=aw882xx` 表明系统把 AW882xx 认定为「smart PA」主功放；② SIA91xx 节点命名带 L/R（`sipa_i2c_L/R`、`si_pa_L/R`），提示左右声道成对；③ AW882xx 两颗地址相邻（0x34/0x35）同样成对。可能的拓扑（均为 `理论兼容`猜测，禁止写入实现假设）：双扬声器各由一颗 AW882xx + 一颗 SIA91xx 串联/并联驱动；或 AW882xx 驱动主扬声器、SIA91xx 驱动听筒/副扬声器；或四颗对应某种四单元布局。判别只能靠 onyx stock 的 mixer overlay、ACDB 设备清单、DT 中 machine driver 的 DAI link phandle 引用——全部待离线枚举（C-011）。在分工未明前，任何「先点亮一颗功放」的实验都可能把信号送进错误负载，必须低增益、单通道、限时（见 §4 门禁 G-A5）。

### 1.2 总线：SoundWire / SLPbus / I2C / I2S-TDM

- **WCD9378 走 SoundWire**（`源码依据`+`理论兼容`）：上游 WCD9378 驱动为 SoundWire slave 驱动（`wcd9378-sdw.c`），mobile 形态在总线上呈现两个设备——TX 链路上的 capture 设备（reg `<0 3>`）与 RX 链路上的 playback 设备（reg `<0 4>`），控制寄存器只能经 capture 设备访问，playback peer 经 `qcom,rx-device` phandle 引用。onyx FDT 的「rx/tx slaves okay」与此形态吻合，提示 onyx 的 WCD9378 为 **non-SDCA mobile 熔丝**（`理论兼容`；熔丝由硅片决定、软件不可切换，同 class ID，靠 `qcom,sdca-compliant` 属性区分——onyx FDT 是否带该属性 `未知`，待枚举）。
- **SLPbus**：交接包枚举中**未出现** SLPbus 字样，只有 `lpass_bt_swr`（蓝牙 SoundWire）、rx/tx slaves、`lpass_cdc_*`。Qualcomm 下游对 LPASS SoundWire 链路有多种命名，SLPbus 在 onyx 上指哪条链路、是否存在独立节点，`未知`。本报告不把 SLPbus 等同于 SoundWire，也不据此推导拓扑；待 FDT 全量节点枚举后定性。
- **功放控制走 I2C，音频数据走 I2S/TDM**（`理论兼容`，由同族驱动形态推导）：AW882xx @0x34/0x35、SIA91xx `*_i2c_L/R` 均为 I2C 控制面；主线 aw88261 与下游 aw882xx 均为 I2C 控制 + I2S 数据 + ACF 固件调音的 smart PA 形态。onyx 两组功放的 TDM 槽位、时钟源（LPASS MI2S 哪一路）、采样率/位宽协商方式 `未知`。
- **蓝牙音频有两条路**：① 经 LPASS 的 `lpass_bt_swr` + `btfm_slim_codec` 把 SCO/A2DP 音频送进 ADSP 图（Android 通话路径）；② 主机侧 BlueZ + PipeWire 软件编解码（Linux 桌面常规路径，绕过 ADSP 音频图）。首发替代方案走 ②（见 §3.2），① 随通话音频远期评估。

### 1.3 ADSP / audio DSP 固件与 AudioReach 栈

厂商路线的音频不是「ALSA 声卡 + mixer」模型，而是 DSP 图模型（`源码依据`：Qualcomm AudioReach 公开文档；`已验证（第三方）`：yupei）：

```
应用 → PipeWire (PAL sink/source 插件)
     → PAL（Platform Abstraction Layer，设备/用例抽象，GKV/CKV/TKV 键向量）
     → AGM（Audio Graph Manager，tinyalsa PCM/mixer 插件接口）
     → ARGS = GSL（图服务）+ GPR（Generic Packet Router）+ AML（ACDB 管理）
     → 内核通道（spf_core / audio_pkt / audio_prm，GPR 包路由）
     → ADSP 上的 ARE/SPF（AudioReach Engine，模块化信号处理图）
     → LPASS macro（rx/tx/va/wsa）→ SoundWire → WCD9378
                             └→ MI2S/TDM → AW882xx / SIA91xx
```

关键依赖与 onyx 增量：

- **ADSP 固件与 audio PD**：yupei 实证 ADSP audio PD 需 `pd-mapper` + `adsprpcd audiopd` 在 ADSP 启动时运行，声卡 `tuna-mtp-snd-card` 才出现 54 个 back-end PCM（`已验证（第三方）`）。onyx 侧 `/vendor/dsp/adsp`（78 行清单）、`/vendor/firmware_mnt/image`（含 `adsp.*`）仅枚举，文件名全集、加载顺序、与 charger_pd/sensorspd 的共存关系 `未知`（R-017）。**注意耦合**：同一 ADSP 还承载 charger_pd（Type-C PD，§2.3）与 sensorspd（SSC）；音频调试若需重启 ADSP，USB 角色与充电遥测可能同时掉线——调试期应保留 USB gadget 之外的日志通道（ramoops/串口若有），或接受「重启 ADSP = 可能断 SSH」的窗口并预先安排。
- **ACDB（Audio Calibration Database）**：图定义 + 校准数据（扬声器保护参数、EQ、增益、麦克风校准）全在 ACDB 文件集里，由 AML 按用例键检索。onyx ACDB 文件名/路径/版本 `未知`（C-011 待枚举 `/vendor/etc`、`/odm`）。ACDB 是 onyx 专属且含扬声器安全参数（位移/温度保护模型），**禁止用 yupei 或其他机型的 ACDB 替代**——保护模型错配可损坏扬声器。
- **mixer overlay**：yupei 实证 Xiaomi mixer overlay 必须合并，否则只有一颗功放出声（`已验证（第三方）`）。onyx 的 mixer 文件（Android 侧通常为 `mixer_paths*.xml` 一类）与 overlay 结构 `未知`；其内容正是判别 AW882xx/SIA91xx 分工的第一手材料，应离线枚举优先于任何上机实验。
- **功放固件**：Awinic smart PA 需 ACF 调音固件（下游常见名 `aw882xx_acf.bin`，`源码依据`为同族公开记录，onyx 实际文件名 `未知`）；SIA91xx 固件名/格式 `未知`。ACF profile 与扬声器单元一一对应，错配风险同 ACDB。
- **用户态闭源件**：yupei 路径的 PAL/AGM/GSL 用户态为厂商闭源库（`已验证（第三方）`记录「用户态闭源，无 ALSA UCM」）。onyx 需从 stock vendor 提取对应库与配置（`audioreach-conf` 一类 PAL/ACDB 配置），其与 NixOS glibc/链接器、PipeWire 插件 ABI 的适配量 `未知`。Qualcomm 公开文档把 AudioReach 明确划为 downstream overlay、upstream ASoC 为 base build（`源码依据`），即厂商路线音频长期背负闭源用户态，这是接受它之前必须明示的代价。

### 1.4 上游主线 ASoC 现状（2026-12-24）

基准：torvalds/linux HEAD `204d9a62039b78714199e4e77b03d07618af1f3e`（2026-12-22，第二阶段稀疏树文本核对，`源码依据`）+ 邮件列表复核。

| 器件 | 主线现状 | 对 onyx 的意义 |
|---|---|---|
| WCD9378 SDCA 形态 | **已合并**：`sound/soc/codecs/wcd9378-sdca.c` + `wcd9378-sdw.c`，Kconfig `SND_SOC_WCD9378_SDCA`；sound 7.4-rc1 pull 记录含「WCD9378 SDCA codec」（`源码依据`）。Glymur（X2 Elite）板级启用系列 2026-11 投稿中：swr2 为 SDCA primary、swr1 为 DATA-only multi-master dependent，经 LPASS RX/TX macro（`源码依据`，补丁文本） | onyx 疑为 mobile 熔丝，SDCA 驱动**不能**直接用（熔丝不同、总线呈现不同） |
| WCD9378 mobile（non-SDCA）形态 | **未合并**：v3 系列 2026-11-27 投稿（Message-Id `20261127-b4-wcd9378-v3-v3-0-397e5ba2da55@oss.qualcomm.com`），基于 next-20261126；在 Fairphone 6（SM7635）与 eliza-cqs-evk 实测：48 kHz 耳机播放/手持麦采集、UCM+PipeWire 可用；**MBHC（耳机插拔/按键检测）与 EAR（听筒）未实现**；suspend/resume 未测；SoundWire clock-stop 会杀死 SDCA function engine，驱动以持有 runtime PM 引用规避（`源码依据`+`已验证（第三方）`，机型为 Fairphone 6/eliza，非 onyx） | 这是主线路线最有希望的一块：若合并，onyx 的 codec 采集/耳机播放有现成驱动；但听筒、耳机检测仍缺，且仍需 tuna LPASS macro/时钟/SoundWire 控制器 DT 与声卡机器驱动 |
| WCD937x 家族（9370/9371/9375 等） | 主线有 wcd937x 家族驱动（`理论兼容`参考：mobile v3 补丁指出其模拟核与 WCD937x 兼容、但 TX 增益步进声明与实测不一致） | 仅作寄存器/增益语义参考，不得等同 WCD9378 |
| AW882xx（onyx 具体 PID 未知） | **无此名驱动**。主线 Awinic smart PA 有 aw88081/aw88166/aw88261/aw88395/aw88399/aw87390 等不同型号；aw88461（PID 0x2308）驱动 2026-11/12 投稿评审中，未确认合并。评审记录确认下游 `aw882xx` 是覆盖多 PID 的家族驱动（`aw_pid_2308_dev_init()` 等），aw88261/aw88461 与其同寄存器布局、同 ACF 格式（`源码依据`） | 若 onyx 的 AW882xx PID 恰为已支持型号或近亲，主线适配是「加 PID + 初始化表」量级；若为未支持 PID，则需新驱动。**PID 未知是主线音频的第二未知**，须离线从 DT/模块字符串/ACF 文件名判别，禁止上机读寄存器试探作为首选手段 |
| SIA91xx | **无驱动**，公开搜索未见主线/邮件列表支持记录（`源码依据`：第二阶段树内核对 + 本次搜索无结果） | 主线路线需从零写驱动（寄存器表只能来自下游驱动逆向或厂商资料），是主线音频最硬的一块 |
| LPASS macro / q6apm | 主线有 LPASS rx/tx/va/wsa macro 基础与 AudioReach 内核侧 q6apm（`q6apm-lpass-dai`，graph 在 trigger 时启动——aw88261 适配补丁记录了此时序坑：功放 PRE_PMU 早于 I2S 时钟启动会 PLL 锁定失败，`源码依据`）；但**无 tuna/SM8735 声卡机器驱动**，无 tuna LPASS 时钟/互连 DT | 即使 codec+功放驱动齐备，主线仍缺整机拓扑层；且功放上电时序与 q6apm graph 启动时序的配合是已知坑，移植时必须处理 |
| UCM | 主线路线（Fairphone 6）以 ALSA UCM2 + PipeWire 驱动 WCD9378 mobile（`已验证（第三方）`）；厂商 AudioReach 路线无 UCM、靠 PAL 配置（yupei） | 两条路线的用户态配置体系完全不同，不可混用 |

### 1.5 厂商路线依赖清单与 onyx 增量

厂商路线（首发桌面音频的唯一现实路径）依赖链，任一环缺失即无声：

1. KMI/CRC 匹配的自建 GKI + 原厂 `vendor_dlkm` 音频模块组（`machine_dlkm`、`spf_core_dlkm`、`audio_pkt_dlkm`、`audio_prm_dlkm`、`lpass_cdc_*`、`lpass_bt_swr_dlkm`、`wcd9378_dlkm`、`wcd9xxx_dlkm`、`aw882xx_dlkm`、`sia91xx_dlkm`；`tfa98xx/fs19xx/wcd938x/wcd939x` 是否加载待 FDT 判别，默认不加载未启用节点的模块）。
2. ADSP 固件 + remoteproc + `pd-mapper` + `adsprpcd audiopd`（与 charger_pd/sensorspd 协调启动顺序）。
3. onyx stock 用户态：PAL/AGM/ARGS 库 + PAL 配置 + **onyx ACDB 文件集** + **onyx mixer overlay** + AW882xx ACF + SIA91xx 固件（如有）。
4. PipeWire PAL 插件 + 声道映射补丁（yupei 为 4 声道映射打过补丁；onyx 声道数/映射 `未知`，按 ACDB/mixer 判别）。
5. 明确排除：Dolby DAX（专有后处理，无它只是少一层音效，不影响出声；`理论兼容`判断）、通话音频（依赖 modem + q6voice 类路径，远期）、耳机 MBHC 完整功能（厂商栈内或有，但 Linux 侧事件通路未验证）。

onyx 相对 yupei 的增量（难度来源）：codec 参与路径（WCD9378 耳机/麦克风/听筒）、双品牌功放分工、手机形态的听筒+主扬声器场景、ACDB/mixer/ACF 全部重做适配。yupei 证明的是「AudioReach 框架能在同 SoC 上跑通」，不是「onyx 配置可套用」。

**难度评级**：厂商路线**高**（框架实证、配置逆向量大、闭源用户态适配）；主线路线**极高**（mobile codec 未合并 + SIA91xx 无驱动 + AW882xx PID 未知 + 无 tuna 声卡/平台层）。桌面阶段只承诺厂商路线；主线音频作为长期上游化观察项（跟踪 WCD9378 mobile 合并与 aw88461 进展）。

## 2. 充电拓扑

### 2.1 onyx 原厂枚举（已验证（本项目），功能未验证）

交接包硬件清单 §6.3、兼容矩阵 #29、#35（热管理）：

| 部件 | 枚举证据 | 状态/备注 |
|---|---|---|
| bq27z561 电量计 | 模块 `bq27z561`（"TI BQ27Z561 Driver"）；FDT `bq27z561_standlone@55` compatible `ti,bq27z561_master` okay | okay（枚举）；I2C 地址 0x55（节点名推定）；`_master` 后缀与 `_standlone` 拼写均为原厂 DT 原样 |
| sc8581 | 模块 `sc8581_sy6541`（"southchip SC8581 driver"）；FDT `sc8581_master@6f` compatible `sc8581` okay | okay（枚举）；模块名带 `sy6541` 提示驱动可能覆盖双型号/双供（`理论兼容`推断）；公开渠道未找到 SC8581 本体 datasheet（搜索结果为同族 SC85xx 电荷泵与无关的 ABLIC S-8581，**禁止混淆**） |
| 其他充电相关模块 | `sc8541`（"SC sc8541 Charge Pump Driver"）、`sc7601`、`sc96281_comp`、`nuvolta_1652` 模块存在；FDT 无对应 okay 节点记录 | 疑公共超集（同 §1.1 原则）；sc8541 同族为开关电容电荷泵（`源码依据`为同族公开资料），但 onyx 是否装配 `未知`，不得据模块宣称拓扑 |
| hl7603 | 模块 `hl7603`；FDT `hl7603@77` | 见 §2.2 定性修正 |
| MCA 策略栈 | 模块 `mca_*`（含 `mca_common`，vermagic `6.6.57-android15-8-gec8b9cedb7ab-4k`）；FDT `pmic_glink/mca,adsp_glink` okay；`mca_platform_cp`、`mca_protocol_pd`、`mca_protocol_qc`、`mca_strategy_quick_charge`、`mca_buckchg_jeita` okay；`mca_platform_wireless`、`mca_strategy_quick_wireless_class` **disabled**；`qcom,battery_charger` **disabled** | 有线快充策略（电荷泵 CP + PD + QC + JEITA buck）启用；**无线充平台禁用——无证据表明 onyx 支持无线充电，禁止宣称**；Qualcomm 原生 battery_charger 禁用，充电策略由 Xiaomi MCA 主导 |
| USB-C / PD | Type-C port0 `data_role=host [device]`、`power_role=source [sink]`、PD revision 3.0；`qcom,ucsi`/`qcom,altmode` FDT 节点；`dwc3_msm` 模块 | Android 侧枚举；PD 协商由 ADSP charger_pd 还是 MCA `mca_protocol_pd` 主导、两者分工 `未知` |
| 热管理 | `thermal_zone0..44`，含 `vbat`、`pm7550ba-ibat-*`、`pmxr2230-bcl-*` 等（兼容矩阵 #35） | 枚举；各 zone 阈值/trip/cooling 绑定 `未知`；`pm7550ba` 提示 PMIC 型号线索（`理论兼容`，未确认） |
| 电池 | 快照 `battery=12% charging=false`（R-020：低电量，测试前须充电） | 电池型号/容量/电压曲线/电芯串并联 `未知`——这是充电安全参数的根本缺口 |

### 2.2 hl7603 定性修正（重要）

公开 product brief（Halo Microelectronics，HL7603_R0.7，2023-11，`源码依据`）：HL7603 为 **2.5 MHz 同步升压转换器（带 bypass 模式）**，输入 2.3–5.5 V，输出 I2C 可调 2.85–5.5 V，连续 4 A / 峰值 5 A，应用列举含 **Audio Power Amplifier** 与 **USB OTG Power Source**。它不是充电 IC、不是无线充接收器。

因此 onyx 上的 hl7603 角色三选一（`未知`，待判别）：① smart PA 供电升压（VBAT 升压给 AW882xx/SIA91xx，低电量时维持功放功率）；② USB OTG VBUS 升压；③ 其他系统轨升压。判别方法（离线优先）：FDT 中 hl7603 节点的 regulator 引用被谁消费（consumer phandle）、DT 属性（默认电压/使能 GPIO）、与功放/OTG 节点的拓扑关系。**在角色确认前：禁止改写 hl7603 输出电压/使能状态**——若为 PA 供电，过压可损坏功放/扬声器；若为 OTG 供电，误使能可向 USB 口反灌。首发策略是保持原厂默认、只读观察（若驱动暴露只读属性）。

同理，sc8581 的定性只能到「Southchip 快充相关 IC、`mca_platform_cp`（电荷泵平台）okay 与之并存」为止；其为电荷泵本体、协议 IC 还是二合一，`未知`。公开同族资料（SC8541/SC8551A 为 2:1 开关电容电荷泵）只能作 `理论兼容`背景，**禁止把同族电流/电压规格套到 sc8581 上**。

### 2.3 拓扑推定与未知边界

在证据边界内可画的拓扑（实线=枚举确认，虚线=推定）：

```
USB-C ── PD/QC 协商 ── ADSP charger_pd (pmic_glink/UCSI) ┐
        │                MCA mca_protocol_pd / _qc       ├─ 分工未知
        ▼                                                  │
   VBUS ──► 电荷泵路径 (mca_platform_cp + sc8581?) ──┐     │
        └─► buck 路径 (mca_buckchg_jeita, PMIC?) ───┤     │
                                                     ▼     ▼
   电池 ◄── 充电电流 ── MCA 策略 (quick_charge/JEITA/fake_soc?)
     │
     ├── bq27z561 电量计 (I2C 0x55, ti,bq27z561_master)
     ├── 热区 vbat / pm7550ba-ibat / BCL
     └── hl7603 升压 ──► 负载未知 (PA? OTG?)
```

`未知`清单（充电）：电池型号/容量/满充电压/电芯结构；sc8581 精确角色与使能条件；buck 充电 IC 本体（PMIC 内置还是独立 IC）；PD/PPS 与 QC 的协商主导方及 `pd_verifed` 类门控在 onyx 的等效物（yupei 有此门控：Android 用户态适配器认证服务置位才允许 Xiaomi 快充，`已验证（第三方）`；onyx 是否相同 `未知`）；MCA 与 ADSP charger_pd 的命令/遥测通道（`mca,adsp_glink` 表明 MCA 经 glink 与 ADSP 通信，协议内容未知）；fake_soc/raw_soc 语义（yupei 经验：须用 `strategy_fg/fake_soc` 镜像 raw_soc 且 `current_now` 符号需修正，onyx 是否同构 `未知`）。

### 2.4 上游主线支持现状

| 部件 | 主线现状 | 备注 |
|---|---|---|
| bq27z561 | **有驱动**：`drivers/power/supply/bq27xxx_battery*.c`，compatible `ti,bq27z561`，含该型号专属 Flags 位布局（FDC/FC/DIS_CH 与其他 bq27xxx 不同）；2026-12 仍有同族扩展系列（bq27z558 以 `ti,bq27z561` 为 fallback compatible，`源码依据`） | onyx FDT 为 `ti,bq27z561_master`，**与主线 compatible 不匹配**，原厂 DT 不能直接绑定；厂商路线用原厂 `bq27z561` 模块（其 power_supply 属性集/符号约定与主线可能不同，`未知`）。两条路线都需先核对属性语义（尤其 `current_now` 符号、`capacity` 是 raw 还是 fake）再写守护逻辑 |
| sc8581 / sc8541 / hl7603 / nuvolta_1652 等 | `drivers/power/supply/` 无对应驱动（第二阶段核对：Qualcomm 相关仅 `qcom_battmgr`、`qcom_smbb`、`qcom_smbx`，`源码依据`） | 主线路线需新写驱动且无 datasheet，短期不可行；hl7603 若为升压 regulator，主线 regulator 框架可承载，但寄存器表未知 |
| MCA 策略栈 | 无主线对应（快充协商、JEITA、fake_soc 均为 Xiaomi 专有） | 主线路线放弃快充、只保留电量计+外部限流是唯一现实子集 |
| pmic_glink / ucsi_glink / qcom_battmgr | 均在主线（`drivers/soc/qcom/pmic_glink.c`、`drivers/usb/typec/ucsi/ucsi_glink.c`、`drivers/power/supply/qcom_battmgr.c`，`源码依据`）；2026-12 仍有 pmic_glink 挂起通知时序修复系列（SM8750 实测，`已验证（第三方）`） | 与 onyx 的 MCA 拓扑关系 `未知`：onyx 是 `mca,adsp_glink` 而非标准 qcom_battmgr 通道，`qcom_battmgr` 在 onyx 上能否读到遥测 `未知`，不得假设 |
| power_supply 接口 | 主线标准属性集：`capacity`、`voltage_now`、`current_now`、`temp`、`health`、`status`、`input_current_limit`、`constant_charge_current`、`charge_control_limit` 等（`源码依据`：kernel.org power_supply class 文档） | 接口存在 ≠ 驱动实现可写限流。onyx 厂商驱动实际暴露哪些属性、哪些可写、写入是否被 MCA 策略覆盖，全部 `未知`，须上机只读枚举后判定（门禁 G-C2） |

### 2.5 风险分析

1. **过放（已实证的真实危险）**：yupei 上 MCA 发 `CAPACITY_LEVEL_CRITICAL` 后 Linux 无人处理，电池被放到 2.5 V，靠自写 battery-guard（<3.3 V 关机）解决（`已验证（第三方）`）。onyx 同为 MCA 栈，默认假设此风险存在。UPower/logind 的低电关机依赖 `capacity` 语义正确（fake_soc 可能掩盖真实电量），不能替代基于电压的独立守护。
2. **过充/终止失效**：充电终止（满充截止、涓流、再充阈值）由 MCA/PMIC 硬件策略执行，Linux 侧无独立终止手段（除非验证了 charge disable 通路）。若 MCA 策略因缺失 Android 用户态服务（如 `pd_verifed` 置位者）而行为异常——可能是不快充（安全侧），也可能是状态机卡死在高电流段（危险侧），`未知`。**关机不等于停充**：插着充电器关机后硬件可能继续充电，守护脚本的「关机」动作对过充无效，唯一可靠动作是物理拔线——这决定了充电实验必须有人值守。
3. **热**：电荷泵快充的发热集中在泵 IC、电池、电感与接口；JEITA 曲线（温度-电流/电压降额）是原厂标定，Linux 侧 thermal zone 阈值未知。若 MCA 的 JEITA 输入（电池温度来源）因电量计/热敏通路异常而读错，降额可能失效。首发以外部限流把总功率压到 buck 慢充量级，绕开电荷泵热问题。
4. **快充协议协商**：PD PPS / QC 的电压电流请求由 MCA/ADSP 发起；Linux 侧若与之并发操作 Type-C 角色/PD（如强制 peripheral 模式做 gadget），可能与充电协商互相干扰。USB gadget（SSH）与充电共用同一口：首发调试形态（插线 SSH）本身就在充电，**「不充电调试」在单口设备上不成立**，必须把充电遥测纳入每次上机验收，而不是当作独立课题。
5. **电量计误读**：`current_now` 符号、`capacity` fake/raw、温度来源（电量计内温 vs 电池热敏）任一误读都会让守护逻辑反向动作。yupei 已踩符号坑；onyx 必须以「插拔充电器 + 已知负载」对照 Android 侧读数标定后，守护才可信。
6. **hl7603 误操作**：见 §2.2，过压/反灌风险。
7. **电池老化/鼓包等存量状态**：`未知`；上机前应由用户确认电池健康外观，异常即停（项目策略）。

### 2.6 首发安全子集（必须）与禁止项

**首发必须（L0 门禁，未就绪禁止长时间无人值守运行）：**

- 只读遥测：`capacity`（注明 raw/fake）、`voltage_now`、`current_now`（符号已标定）、`temp`（来源已确认）、`status`/`health`、VBUS online、关键 thermal zone（`vbat`、电池相关）周期采样落盘。
- 低电守护：独立于 UPower 的守护进程，基于**电压**（辅以 capacity）触发有序关机；阈值按 onyx 电池曲线标定前，暂借 yupei 的 3.3 V 量级作保守下限并标注为待标定（`已验证（第三方）`参数，非 onyx 规格）。守护须在 initramfs/早期 systemd 可用，且自身故障时 fail-closed（读不到遥测 = 按低电处理告警）。
- 温度监控与告警：电池温度/热区超项目策略阈值（建议：电池 >45 °C 告警并提示拔线、>50 °C 有序关机并提示拔线；此为**项目策略建议**，非电芯规格，待电池型号确认后修订）时执行动作；明确告知关机不停充、须拔线。
- 外部限流：首发充电只用标准 5 V 源（普通 USB 口/5 V 适配器），以源端能力限制总功率；不依赖任何软件限流寄存器。软件 `input_current_limit`/`charge_control_limit` 仅在只读枚举确认属性存在、且写入语义经低风险验证（写小值→读回→电流实际下降）后才可作为第二道限制，且不得作为唯一限制。
- 有人值守：一切插电上机实验有人在场、可立即拔线；首次充电观察全程记录电压/电流/温度曲线，与 Android 侧同条件曲线对照。

**禁止项（首发与桌面初期，未经单独安全评审不得解禁）：**

- 快充协商实验：PD PPS 电压请求、QC 电压档位、Xiaomi 专有快充握手、`pd_verifed` 等效门控的伪造/置位。
- 电荷泵使能：sc8581/sc8541 等 CP 路径的使能寄存器写入、MCA `quick_charge` 策略参数改写。
- JEITA/热降额表改写、充电电流/电压上限上调（只允许经验证的下调）。
- 电量计写操作：校准、seal/unseal、化学 ID/容量参数写入、fake_soc 写入。
- hl7603 输出电压/使能改写（角色确认前）；无线充/反向充电/旁路充电实验（无线平台节点本就 disabled）。
- 无人值守长时间插电运行（守护与曲线对照验收前）；低电量（R-020 的 12% 量级）下进行任何上机实验。

## 3. 首发降级与桌面补齐顺序

### 3.1 无声系统可接受性

L0（无头最小系统，USB/SSH）与 L1（桌面最小系统）均可无声交付：启动、调试、联网、触摸、显示均不依赖音频。代价须明示：无通知音/媒体播放/通话，桌面体验不完整；但把音频（高难度、闭源用户态、扬声器安全参数）移出首发关键路径，是避免它阻塞 USB/SSH 与充电安全验收的正确取舍。无声期间功放默认状态须确认静默（模块不加载或加载后不使能），避免上电爆音/直流偏置伤扬声器——此项进 L0 验收（听/测有无异常声响、功放是否发热）。

### 3.2 替代音频：蓝牙优先，USB 次之

| 替代 | 路径 | 前提 | 评价 |
|---|---|---|---|
| 蓝牙音频（首选替代） | orne 蓝牙核（`btattach` + `ornbtfw10` 固件，**禁用 hmt*20**，见第二阶段 §2.6）→ BlueZ → PipeWire A2DP/HFP（主机软件编解码） | 蓝牙 bring-up（难度中，方法有 yupei 实证，onyx 参数重标定） | 完全绕过 WCD9378/功放/ADSP 音频图；A2DP 播放 + HFP 通话级双向（耳机麦）可覆盖桌面媒体与会议；延迟与音质为蓝牙固有水平 |
| USB 音频 | USB host 模式 + `snd-usb-audio`（UAC 类驱动，主线成熟）→ PipeWire | USB host/OTG 角色可用（onyx host 模式未验证）；与 gadget SSH、充电共用单口，冲突：接 USB 声卡即不能同时 gadget SSH/常规充电（除非 PD hub 转接，复杂度与供电风险上升） | 适合桌面阶段偶尔使用，不适合作为调试期音频；列为 L2 可选项 |
| 网络音频 | PipeWire/Pulse 网络流、SSH 转发等 | Wi-Fi/USB 网络 | 零硬件依赖的临时方案，仅适合开发期验证桌面音频应用逻辑 |

### 3.3 充电降级形态

首发充电形态 = 「只读遥测 + 5 V 外部限流 + 温度监控 + 低电守护 + 有人值守」（§2.6）。这不是功能缺失而是安全姿态：慢充维持调试电量足够，快充的收益（充电速度）远小于其风险（过充/热/协议状态机未知）。桌面阶段在曲线对照与守护验收后，可逐步放宽到「标准 PD 固定档位（非 PPS）+ 软件限流下调」，电荷泵快充最后单独评审。

### 3.4 桌面阶段补齐顺序（建议）

1. **充电只读+守护**（L0 已含，桌面期做长时曲线验收）→ 2. **蓝牙音频**（替代先行，解耦桌面体验与 ADSP 音频）→ 3. **厂商 AudioReach 扬声器播放**（低增益单通道起步，ACDB/mixer/ACF 齐备后）→ 4. **麦克风采集 + 耳机播放**（WCD9378 路径，MBHC 事件通路验证）→ 5. **标准 PD 充电放宽**（固定档位、限流下调验证）→ 6. **听筒/通话音频**（依赖 modem 立项，远期）→ 7. **电荷泵快充**（单独安全评审，含热成像/曲线/终止验证）→ 8. **主线音频上游化**（跟踪 WCD9378 mobile 合并、AW882xx PID 判别、SIA91xx 驱动从零）。

顺序原则：安全项（充电守护）先于体验项；绕过 ADSP 的替代（蓝牙）先于 ADSP 音频图；播放先于采集；固定档位先于可编程协商；一切写寄存器/协商类动作最后。

## 4. 门禁清单

### 4.1 音频门禁（G-A）

| 编号 | 门禁 | 通过标准 | 未通过时 |
|---|---|---|---|
| G-A1 | 离线配置枚举 | onyx ACDB 文件集、mixer overlay、PAL 配置、AW882xx ACF、SIA91xx 固件（如有）清单齐备且来源为 onyx stock（版本与实机 HyperOS 一致）；AW882xx/SIA91xx 分工由 mixer/ACDB/DT phandle 判别 | 禁止上机音频实验；只做蓝牙替代 |
| G-A2 | ADSP 链验收 | ADSP 固件加载、pd-mapper、adsprpcd audiopd 启动顺序与 charger_pd/sensorspd 共存验证；ADSP 重启对 USB/PD 的影响已摸清并有恢复手段 | 禁止为音频反复重启 ADSP |
| G-A3 | 声卡出现 | `tuna-mtp-snd-card` 在 Linux 侧出现、back-end PCM 枚举与预期一致（对照 yupei 54 个的量级，onyx 数字以实测为准） | 回到模块/KMI/固件链排查，不进播放实验 |
| G-A4 | 静默与功耗 | 无播放时功放静默、无爆音、无异常发热、待机电流正常 | 禁止播放实验，先查使能/偏置 |
| G-A5 | 首次播放 | 低增益（软件音量 ≤10% 起步）、单通道、短时（秒级）、有人值守、耳贴近可控距离；逐通道确认左右/听筒/主扬声器映射；出现破音/啸叫/发热立即停 | 停实验，回 G-A1 核对 ACF/ACDB/profile |
| G-A6 | 保护参数 | ACDB 扬声器保护（位移/温度）确认为 onyx 原厂参数且已加载；音量上限策略已设 | 禁止大音量/长时播放 |
| G-A7 | 采集路径 | 麦克风（手持/耳机）采集电平、底噪、通道映射验证；MBHC 插拔事件通路验证 | 播放可先行交付，采集标未支持 |

### 4.2 充电门禁（G-C）

| 编号 | 门禁 | 通过标准 | 未通过时 |
|---|---|---|---|
| G-C1 | 电池身份 | 电池型号/容量/满充电压由只读来源确认（属性/DT/电量计 design capacity 读数交叉验证）；外观健康由用户确认 | 只允许 5 V 外部限流 + 有人值守短时实验 |
| G-C2 | 遥测枚举与标定 | power_supply 属性全集枚举；`current_now` 符号、`capacity` raw/fake、温度来源以插拔+负载对照 Android 读数标定 | 守护逻辑禁止上线（误读比无守护更危险） |
| G-C3 | 低电守护 | 电压触发有序关机实测（受控放电到阈值附近验证一次）；守护故障 fail-closed | 禁止无人值守运行 |
| G-C4 | 充电曲线对照 | 5 V 源下完整充电曲线（V/I/T-时间）记录并与 Android 同条件曲线对照无异常（无过压、无温升异常、终止行为明确） | 禁止放宽充电条件 |
| G-C5 | 温度动作 | 超阈值告警/关机/拔线提示链路演练通过；明确关机不停充 | 禁止插电长时运行 |
| G-C6 | 软件限流（可选） | `input_current_limit` 等属性存在且写小值→电流实际下降→读回一致，全程可逆 | 只用外部限流，不写寄存器 |
| G-C7 | 快充解禁（远期） | 单独安全评审：协议状态机、JEITA 输入可信、电荷泵热、终止/再充、异常拔线/断电恢复全部验证 | §2.6 禁止项持续有效 |

### 4.3 共同门禁

- KMI/CRC 与 vendor 模块加载（全项目第一门禁）未过，音频/充电厂商模块均无从谈起。
- UEFI DT/FDT 发布未解期间，音频/充电结论只适用于「原厂 DTB/dtbo + Android boot 链」形态；UEFI 形态下的 DT 供给方式确定后须复核节点完整性（尤其功放/电量计 I2C 节点、SoundWire 控制器、pmic_glink）。
- 一切上机实验遵守 R-020（电量充足）、有人值守、可立即拔线；实验记录落盘（遥测曲线、dmesg、模块清单）。

## 5. 未知项汇总（按阻塞程度）

**阻塞音频厂商路线**：① AW882xx/SIA91xx 分工与具体型号/PID；② onyx ACDB/mixer overlay/PAL 配置/ACF 文件清单（C-011）；③ ADSP 固件文件名与 audiopd 启动顺序、与 charger_pd/sensorspd 共存；④ PipeWire PAL 插件与声道映射；⑤ WCD9378 熔丝形态（mobile 推定）与 FDT 属性全集；⑥ SLPbus 定性；⑦ hl7603 是否为 PA 供电。

**阻塞充电放宽**：① 电池型号/容量/满充电压/曲线；② sc8581 精确角色；③ PD/QC 协商主导方与 `pd_verifed` 等效门控；④ MCA 属性语义（fake_soc、current_now 符号、温度来源）；⑤ 软件限流属性存在性与语义；⑥ JEITA 输入可信度；⑦ buck 充电 IC 本体。

**长期未知**：SIA91xx 寄存器表（主线驱动前提）；AW882xx PID 与主线 aw88261/aw88461 的亲缘；WCD9378 mobile 系列合并时间；通话音频（modem 依赖）；Dolby DAX 可替代性（不追求）。

## 6. 来源清单（访问日期均为 2026-12-24）

**本项目**
1. `~/workspace/user/files/ONYX_LINUX_PACKAGE.md`——硬件清单 §6.1（音频）/§6.3（充电）/§5.2（蓝牙）、兼容矩阵 #27/#29/#35、C-011、R-017/R-019/R-020。onyx 枚举证据，等级 `已验证（本项目）`（枚举非功能验证）。
2. `docs/hardware/DRIVER_FEASIBILITY_PHASE2.md`——§2.6/§2.7/§2.9/§2.10/§3；主线 HEAD `204d9a62039b78714199e4e77b03d07618af1f3e`（2026-12-22）稀疏树核对、yupei 仓库 HEAD `623f98275210b5e65109da1f2cb65686551eaf56` 的 PORTING 记录（AudioReach、battery-guard、`pd_verifed`、mixer overlay）。
3. `RESEARCH_INDEX.md`——路线前提（ACK 自建 GKI + vendor 模块、UEFI DT 未解、USB/SSH 先行）。

**上游源码与邮件列表（公开只读文本）**
4. torvalds/linux https://github.com/torvalds/linux HEAD `204d9a62…`（经第二阶段核对）：`sound/soc/codecs/wcd9378-sdca.c`/`wcd9378-sdw.c`、Awinic 功放目录、`drivers/power/supply/`（bq27xxx、qcom_battmgr）、`drivers/soc/qcom/pmic_glink.c`、`drivers/usb/typec/ucsi/ucsi_glink.c`。
5. WCD9378 mobile v3 系列（2026-11-27）：https://lore.kernel.org/lkml/20261127-b4-wcd9378-v3-v3-0-397e5ba2da55@oss.qualcomm.com/ ——mobile 熔丝双 SoundWire 设备、Fairphone 6/eliza 实测、MBHC/EAR 未实现、clock-stop 限制。
6. WCD9378 SDCA 与 Glymur 板级系列（2026-11-27）：https://lore.kernel.org/lkml/20261127155520.358909-3-srinivas.kandagatla@oss.qualcomm.com/ ——SDCA primary + DATA-only dependent、LPASS RX/TX macro 接线。
7. aw88261 上电时序与 q6apm graph 启动（2026-10）：https://lore.kernel.org/lkml/20261017100217.1451-1-tvlad744@gmail.com/T/ 及 https://lore.kernel.org/lkml/7d1fd5e4-a35a-4675-8b0c-005e9f022646@packett.cool/T/ ——下游 aw882xx 家族形态、ACF、trigger 时序坑、OnePlus Pad 3 实测。
8. aw88461 驱动与评审（2026-11/12）：https://lore.kernel.org/lkml/20261130234745.1063224-2-xiaqinghuan@mail.ustc.edu.cn/T/ 、https://lists.openwall.net/linux-kernel/2026/12/09/1787 ——PID 0x2308、与 aw88261/下游 aw882xx 同寄存器布局与 ACF 格式。
9. bq27z561 主线驱动与同族扩展：`drivers/power/supply/bq27xxx_battery*.c`（compatible `ti,bq27z561`、专属 Flags 布局）；bq27z558 系列（2026-12-06）https://lore.kernel.org/lkml/20261209-ferret-of-ideal-adventure-0d4df4@quoll/T/ ——以 `ti,bq27z561` 为 fallback。
10. pmic_glink 挂起通知系列（2026-12-11）：https://lore.kernel.org/lkml/20261211161608.1773-1-tvlad744@gmail.com/T/ ——ucsi_glink/qcom_battmgr 与 ADSP charger_pd 的耦合、SM8750 实测。
11. power_supply class 文档：https://docs.kernel.org/power/power_supply_class.html ——标准属性集与单位约定。

**厂商公开文档**
12. Qualcomm AudioReach 架构：https://docs.qualcomm.com/doc/80-80022-16/topic/overview.html 、https://dragonwingdocs.qualcomm.com/Technologies/Audio/audio-guide/audio-overview 、https://audioreach.github.io/_sources/design/linux_plug-in_arch.rst.txt ——PAL/AGM/ARGS(GSL/GPR/AML)/ACDB/ARE 分层，AudioReach 为 downstream overlay。
13. HL7603 product brief（Halo Microelectronics，R0.7，2023-11）：https://hmisemi.com/app/uploads/2023/11/HL7603_Product-Brief_R0.7_1123.pdf ——2.5 MHz 同步升压、I2C 调压、音频 PA/OTG 应用。**注**：仅证明器件本体性质，onyx 板上角色仍为 `未知`。
14. Southchip 同族电荷泵公开资料（SC8541/SC8551A 商品页）：仅作同族背景，**未**用于推导 sc8581 规格；SC8581 本体 datasheet 公开渠道未找到（搜索结果中的 ABLIC S-8581 为无关器件，已排除）。

**第三方实证（经第二阶段报告引用，本次未重复克隆）**
15. KoryoSony/arch-xiaomi-pad8（yupei，SM8735）https://github.com/KoryoSony/arch-xiaomi-pad8 HEAD `623f9827…`——AudioReach 全栈、ACDB/mixer overlay、battery-guard、`pd_verifed`、蓝牙 orne。机型为平板，配置不可套用 onyx。
16. Fairphone 6 / OnePlus Pad 3 的 WCD9378 mobile、aw88261 实测（见来源 5、7），机型与 onyx 不同，仅证明驱动/框架形态。

> 本报告为云端只读深挖，未接触设备、未执行任何刷写/分区/解锁/充电实验，未运行第三方代码。所有「可用」表述均带证据等级；onyx 本机 Linux 音频与充电功能验证为零，门禁 G-A/G-C 逐项通过前不得声称支持。

## 7. 离线样本参数指针（2026-12-24 并行 I）

同版本官方样本 dtbo/vendor 参数实测见 [AUDIO_CHARGING_OFFLINE_2026-12-24.md](AUDIO_CHARGING_OFFLINE_2026-12-24.md)：SIA 型号定版 sia9187、功放每声道 AW+SIA 配对、电池设计容量 7550 mAh 双供应商 atl/lwn、原厂关机电压 3350 mV、hl7603 倾向面板 HBM boost/bypass、无线充实证未装配。本文历史结论不改写，修正对照表见该文 §3；G-A/G-C 门禁与禁止项不变。

## 8. vendor/odm 离线清单指针（2026-12-24 并行 W）

C-011 清单部分已关闭，见 [VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)：ACDB 为 odm Fluence + sia91xx 两套（vendor 十二套为参考超集禁止混用）、mixer overlay 在 odm sku_tuna、ACF=`odm/firmware/aw882xx_acf.bin`、SIA 固件=`odm/firmware/sipa.bin`、PAL 配置 odm 版与 vendor 版不同文件。本文历史结论不改写；G-A 门禁不变。
