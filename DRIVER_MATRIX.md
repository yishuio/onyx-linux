# ONYX-LINUX 驱动支持矩阵（DRIVER_MATRIX）

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735 / `tuna`，Adreno 825，16 GB，HyperOS 3 / Android 16，6.6.77 Android GKI）
- 日期：2026-12-24（Asia/Shanghai）；公开来源访问日期同日
- 范围：主机侧只读研究。**未接触设备，未 adb/fastboot，未刷写/写分区，未运行第三方代码。**
- 前置：`RESEARCH_INDEX.md`、`docs/hardware/DRIVER_FEASIBILITY_PHASE2.md`、`docs/hardware/PANEL_TOUCH_DEEPDIVE.md`、`docs/hardware/AUDIO_CHARGING_DEEPDIVE.md`、`docs/kernel/KERNEL_REUSE_FEASIBILITY.md`、`MAINLINE_MIGRATION_ROADMAP.md`。
- 证据分级：`已验证（本项目）`=交接包 onyx 只读枚举（枚举≠功能验证）；`已验证（第三方）`=公开真机记录、本项目未复现（逐项标机型）；`源码依据`=2026-12-24 核对的公开源码/commit；`理论兼容`=同核/同协议推导；`未知`=无足够证据。
- 红线：**同 SoC ≠ onyx 实机**；不机械移植他机驱动/DT 数值；UEFI/GOP ≠ Linux 驱动；KGSL 厂商栈与主线 DRM/msm 严格分开；模块加载成功 ≠ 功能通过。
- 难度：低=现成驱动/方法、剩配置验证；中=需 onyx 专用适配或用户态补齐、有同型实证；高=需新写解码/驱动或逆向、无同型实证；极高=依赖闭源栈或平台层缺失、短期不可达。
- 首发必需性：L0=无头最小系统必需；L1=桌面最小系统必需；L2=完整体验；排除=明确不进首发/L1。

## 1. 总矩阵

| 子系统 | onyx 硬件（枚举） | 厂商路线（ACK GKI + vendor .ko） | 主线状态（2026-12-24） | 证据等级 | 首发必需性 | 难度（厂商/主线） |
|---|---|---|---|---|---|---|
| GPU | Adreno 825，`msm_kgsl`+`msm_drm`，`qcom,adreno-gpu-gen8-6-0` @0x3d00000 | KGSL + Mesa Turnip KGSL backend + Zink；yupei 同 GPU 实证 Vulkan 1.4/桌面硬件渲染，Mesa 主线已有 825 定义（KGSL id 覆盖待验） | a8xx 框架在（810/829/830/840/845/850），**无 825 catalog**；缺 GPU 时钟/GDSC/SMMU DT | 枚举`已验证（本项目）`；yupei`已验证（第三方）`；主线`源码依据` | L1（L0 可软件渲染） | 中 / 高 |
| 显示 | <panel-cell-id> OLED 1280×2772，DSC video，`qcom,sde-kms`，双供 42_02_0a/36_02_0b 疑似 | 下游 SDE `msm_drm` KMS 现成；单面板无双 DSI 分屏问题；modeset/背光/双供识别/GBM 格式零实测 | 无 AU655 驱动、DDIC`未知`；DPU catalog/DSI PHY 无 tuna；DSC 框架本身成熟 | 枚举`已验证（本项目）`；yupei 方法`已验证（第三方）`；主线`源码依据` | L0 帧缓冲级 / L1 完整 KMS | 中 / 极高 |
| 触摸 | Novatek NT38771，SPI+Xiaomi THP，tm/csot 双固件，10 MT slot | `nt38771_touch`+`xiaomi_touch` 现成；坐标解码须自写守护进程并按 onyx 几何标定（第三方线索 18×39，须复核；yupei 60×40 不可照抄） | `novatek-nvt-ts` 仅 NT11205/NT36672A I2C；无 NT38771/THP | 枚举`已验证（本项目）`；yupei/sheng 解码框架`已验证（第三方）`；主线`源码依据` | L1（L0 可缺，USB shell） | 高 / 极高 |
| UFS | HN8T271EJKX152，`qcom,ufshc` @1d84000，QMP v4 niobe PHY | first-stage vendor 模块按 `modules.dep` 闭包加载（yupei 同平台实证+顺序教训）；剩 onyx 清单核对 | `ufs-qcom` 通用 compatible 在；QMP UFS PHY 无 niobe 表；缺时钟/供电/互连 DT | 枚举`已验证（本项目）`；yupei`已验证（第三方）`；主线`源码依据` | **L0 必需**（rootfs） | 低–中 / 中 |
| WiFi | WCN7750，`qca_cld3_wcn7750`+`icnss2`/`cnss2`，双 WLAN 属性 | icnss2 先启 WPSS 再加载 qca_cld3（yupei 同芯片实证）；onyx 手机侧 MAC/DMS 来源、固件清单待核对；失败 probe 后勿 rmmod | ath12k **无 WCN7750**；qca_cld3 固件布局与 ath12k 不兼容；Retroid Eliza 分支记录为未核线索 | 枚举`已验证（本项目）`；yupei`已验证（第三方）`；主线`源码依据` | L1（L0 用 USB 网络） | 中 / 极高 |
| 蓝牙 | orne 核（WCN7750 BT），`qcom,wcn7750-bt`，`ornbtfw10.*`/`ornnv10.bin`（另有 hmt*20，禁用） | `btattach`+补丁模块（`qca_soc=wcn7850`）yupei 实证；onyx UART/地址/固件选择重标定 | `hci_qca` 有 WCN7850 全套；无 orne 条目；linux-firmware 已收 WCN7750 BT 固件 | 枚举`已验证（本项目）`；yupei`已验证（第三方）`；主线/固件`源码依据` | L2（蓝牙音频替代使其提前） | 中 / 中 |
| 音频 | WCD9378 + 2×AW882xx + 2×SIA91xx，`tuna-mtp-snd-card`，AudioReach/ADSP | ADSP 全栈（pd-mapper+adsprpcd audiopd+PAL/AGM/ARGS+onyx ACDB/mixer/ACF）；框架 yupei 实证、配置零可复用；功放分工/PID`未知` | WCD9378 仅 SDCA 合并，mobile v3 未合并（MBHC/EAR 缺）；AW882xx/SIA91xx 无驱动；无 tuna 声卡 | 枚举`已验证（本项目）`；yupei 框架`已验证（第三方）`；主线`源码依据` | L2（无声 L0/L1 可接受，蓝牙替代优先） | 高 / 极高 |
| 电源（PMIC/时钟/热/cpufreq） | PMIC 型号仅 `pm7550ba` 热区线索；45 thermal zone；CPU 7×0xd81+1×0xd82 | 原厂 DT+vendor 模块承担时钟/GDSC/热/cpufreq；NixOS 侧只读遥测+熄屏 idle（不用 suspend） | 无 tuna 时钟/pinctrl/电源域/互连/TSENS/OPP；框架（rpmhpd/geni/tsens）齐全 | 枚举`已验证（本项目）`；PMIC`理论兼容`；主线`源码依据` | L0（遥测+守护）/ L2（调频/挂起） | 中 / 高 |
| 充电 | bq27z561 电量计、sc8581、hl7603（升压转换器，非充电 IC）、MCA 策略栈；无线充节点 disabled | MCA 现成但 Linux 适配有过放实证风险（yupei 2.5 V 教训）；首发只读遥测+5 V 外部限流+低电守护+有人值守；快充后置单独评审 | bq27z561 有 `bq27xxx`（compatible 与 onyx FDT 不匹配）；sc8581/hl7603/MCA 无对应 | 枚举`已验证（本项目）`；yupei 风险`已验证（第三方）`；hl7603 定性`源码依据` | **L0 必需**（读取+保护；快充 L2 末） | 中（只读+守护）/ 高（快充极高） |
| USB / Type-C / PD | dwc3_msm，`ssusb@a600000`，eUSB2+QMP combo PHY（ssphy disabled），UCSI/altmode，PD 3.0 | gadget NCM+SSH 先行（强制 peripheral+ADSP 固件链，yupei 实证方法）；host/OTG/DP 待验 | dwc3/ucsi_glink/pmic_glink 在；QMP combo PHY 无 tuna 表；PD 链依赖 ADSP charger_pd | 枚举`已验证（本项目）`；yupei/sheng 链路`已验证（第三方）`；主线`源码依据` | **L0 必需**（调试/网络/供电） | 低–中 / 中 |
| 传感器 | FDT 无传感器节点，推定 ADSP SSC；指纹仅 config | libssc 经 QRTR QMI 访问 SSC（yupei/sheng 双实证方法）；onyx 清单/注册表/persist overlay 待核对；指纹排除 | 无内核 SSC/IIO；仍靠 ADSP 固件+用户态栈 | 推定`理论兼容`；方法`已验证（第三方）`；清单`未知` | L2（旋转/亮度体验） | 中 / 高 |
| 相机 | 7 个 camera ID，`camera` 模块+ICP 固件，csiphy0..4；传感器型号`未知` | 闭源 ISP/HAL 栈，Linux 用户态无路径；yupei 明示 ❌ | camss 至 sm8650/kaanapali；无 SM8735 资源；仅 RAW 路径+libcamera 调校 | 枚举`已验证（本项目）`；yupei 否定结论`已验证（第三方）`；主线`源码依据` | 排除首发/L1 | 极高 / 极高 |
| 调制解调器 | modem 固件 246 MiB，分区齐全；模块/接口未枚举 | 数据连接有人在 SM8750 厂商栈做到（第三方、他机）；onyx Xiaomi 服务依赖`未知`；语音/IMS 远期 | remoteproc/QRTR/rmnet/IPA 框架在；无 tuna MPSS 描述；ModemManager WIP | 枚举薄弱`已验证（本项目）`（仅固件/分区）；其余`未知` | 排除首发/L1（WiFi 优先） | 高–极高 / 极高 |

## 2. 依赖图

箭头 = “依赖/前置”（A → B 表示 B 需要 A 先就绪）。实线为硬依赖，虚线为体验/替代关系。

```mermaid
flowchart TD
    subgraph PLAT["平台层（两轨共同前提，形态不同）"]
        PWR["电源/时钟/GDSC/互连/SMMU<br/>厂商: 原厂DT+vendor模块<br/>主线: 须新写 tuna 平台层"]
        ADSP["ADSP remoteproc<br/>audiopd / charger_pd / sensorspd 共享单点"]
        FDT["DT 供给<br/>厂商: 原厂DTB/dtbo透传<br/>主线: sm8735.dtsi+onyx.dts"]
    end
    KMI["KMI/CRC 全量匹配（厂商轨第一门禁）"]
    UFS["UFS rootfs"]
    USB["USB gadget NCM/ACM + SSH"]
    CHG["充电只读遥测 + battery-guard"]
    DISP["显示 KMS/背光"]
    GPU["GPU 渲染<br/>厂商: KGSL+Turnip<br/>主线: drm/msm 825+Turnip"]
    TOUCH["触摸 THP 解码守护进程"]
    WIFI["WiFi WCN7750"]
    BT["蓝牙 orne"]
    AUD["音频 AudioReach/主线ASoC"]
    SENS["传感器 SSC/libssc"]
    CAM["相机（排除首发）"]
    MODEM["调制解调器（排除首发）"]
    DESK["L1 桌面"]
    L0["L0 无头最小系统"]

    FDT --> PWR
    KMI --> UFS
    KMI --> USB
    KMI --> DISP
    PWR --> UFS
    PWR --> USB
    PWR --> DISP
    PWR --> GPU
    ADSP --> USB
    ADSP --> AUD
    ADSP --> SENS
    ADSP --> CHG
    UFS --> L0
    USB --> L0
    CHG --> L0
    DISP --> GPU
    DISP --> TOUCH
    GPU --> DESK
    DISP --> DESK
    TOUCH --> DESK
    WIFI --> DESK
    L0 --> DESK
    BT -.-> AUD
    SENS -.-> DESK
    AUD -.-> DESK
    CAM -.-> DESK
    MODEM -.-> DESK
```

文本版关键链（与上图等价，供无 mermaid 环境阅读）：

- L0 = KMI/CRC（厂商轨）或平台骨架（主线轨）→ UFS + USB gadget/SSH + 充电遥测/守护；显示仅帧缓冲级，触摸/WiFi/音频可缺。
- L1 桌面 = L0 + 显示 KMS + GPU + 触摸解码 + WiFi；蓝牙/传感器/音频并行补齐不阻塞。
- ADSP 是音频、Type-C PD（USB 角色）、传感器、充电遥测通道的共享单点：ADSP 固件链必须整体验收，为音频重启 ADSP 可能同时断 USB/SSH 与 PD 协商。
- 触摸依赖显示：`nt38771_touch` 模块 depends `msm_drm`，DPMS off 时 panel notifier 挂起触摸；熄屏策略与触摸唤醒必须一起设计。
- 相机/调制解调器无入边阻塞：排除首发不影响 L0/L1；二者各自依赖闭源栈/未枚举硬件，单独立项。

## 3. 逐项要点（厂商路线 / 主线状态 / 证据 / 必需性 / 难度理由）

### 3.1 GPU（Adreno 825）
- 厂商路线：`msm_kgsl.ko` 预编译复用（无 KGSL 源码）+ 自建 Mesa（`freedreno-kmds=msm,kgsl`）；yupei 同 GPU 实证 chip id `0x44030000`、GMEM 2432 KiB、Turnip Vulkan 1.4 + Zink 桌面渲染。Mesa 主线 825 条目只有 `0xffff44030000`，KGSL 裸 id 匹配待验，可能仍需一行补丁。
- 主线状态：a8xx catalog 有 810/829/830/840/845/850/X2-85，无 825；829 条目只作结构模板，GMU chipid/zap/protect 表/speedbin 禁止照抄（Mesa 侧 825 属 a8xx_gen1、829 属 gen2，已提示不可等同）。
- 必需性/难度：L1 必需（L0 软件渲染）；中/高。

### 3.2 显示（<panel-cell-id>）
- 厂商路线：下游 `msm_drm` 现成；onyx 单面板 1280×2772 无双 DSI 分屏，理论比 yupei 简单；DSC video/cmd mode 口径冲突、双供识别、背光接口/级数、GBM 10 bpc 坑是否重现，全部零实测。GOP/simpledrm 只证明 ABL 点亮，不证明 DRM 可用。
- 主线状态：无面板驱动、DDIC 未知、DPU/DSI PHY 无 tuna；参数（timing/DSC/命令流/电源/GPIO）只能离线解包 dtbo 获得。
- 必需性/难度：L0 帧缓冲、L1 完整 KMS；中/极高。

### 3.3 触摸（NT38771 THP）
- 厂商路线：驱动现成、解码自写。框架复用 yupei（ioctl/mmap/质心/跟踪/uinput/录制回放）或 sheng NixOS 服务化形态；几何/基线/阈值/轴向按 onyx 标定。原厂 HAL 路线（chagall TWRP 先例）只适合过渡。
- 主线状态：无 NT38771、无 THP；SPI 传输抽象的上游系列不解决原始帧解码。
- 必需性/难度：L1 必需；高/极高。

### 3.4 UFS（HN8T271EJKX152）
- 厂商路线：同平台实证+模块闭包顺序方法明确；剩 first-stage 清单与 140 个未匹配模块来源核对。闪存型号本身不需专用驱动。
- 主线状态：控制器通用驱动在，niobe PHY 表与平台 DT 缺；HS 速率待验。
- 必需性/难度：L0 必需；低–中/中。

### 3.5 WiFi（WCN7750）
- 厂商路线：yupei 同芯片实证启动顺序与 persist MAC 只读；onyx 为手机，MAC/DMS 依赖可能不同，固件清单/`WCNSS_qcom_cfg.ini` 待核对。
- 主线状态：ath12k 无 WCN7750，固件布局不兼容；Retroid Eliza 分支记录未核源码，不作主线证据。
- 必需性/难度：L1 必需（L0 USB 网络替代）；中/极高。

### 3.6 蓝牙（orne）
- 厂商路线：协议与方法实证，参数重标定；固件优先 orn*10，**hmt*20 会使芯片复位，禁用**。
- 主线状态：少数主线不劣于厂商的子系统——`hci_qca` 扩展 soc 条目+DT serdev+固件命名映射，linux-firmware 已收固件。
- 必需性/难度：L2，但蓝牙音频是首选替代音频，建议提前到 L1 并行；中/中。

### 3.7 音频（WCD9378+AW882xx+SIA91xx）
- 厂商路线：AudioReach 全栈+onyx ACDB/mixer/ACF，闭源用户态长期成本明示；AW882xx/SIA91xx 分工与 PID、hl7603 是否 PA 供电，未判别前禁止播放实验（G-A 门禁）。
- 主线状态：WCD9378 mobile 未合并、SIA91xx 无驱动、AW882xx PID 未知、无 tuna 声卡；跟踪上游系列。
- 必需性/难度：L2，无声可交付；高/极高。

### 3.8 电源（平台电源/热/调频）
- 厂商路线：原厂栈承担；NixOS 侧遥测+DPMS off idle，suspend 默认禁用（yupei/sheng 同策略）；SVE/cpuinfo 坑 onyx 未知，构建时预置检查。
- 主线状态：平台层整层缺失（见路线图 §1.2）；PMIC 型号未确认是第一缺口。
- 必需性/难度：L0 遥测必需、调频/挂起 L2；中/高。

### 3.9 充电（bq27z561/sc8581/hl7603/MCA）
- 厂商路线：只读+守护进 L0；5 V 外部限流、温度监控、有人值守；快充/电荷泵/JEITA 改写/电量计写操作禁止（G-C 门禁）。关机不停充，唯一可靠动作是拔线。
- 主线状态：电量计有驱动但 compatible 不匹配、属性语义待标定；策略栈无对应，主线只做只读+守护。
- 必需性/难度：L0 必需（安全项）；中（只读+守护）/高（快充极高）。

### 3.10 USB / Type-C / PD
- 厂商路线：gadget 先行是 L0 主通道；ADSP charger_pd→ucsi_glink→typec→usb_role 链逐级核对；host/OTG/DP altmode 待验，USB 音频与 gadget/充电单口冲突。
- 主线状态：框架齐全，PHY 表与 PD 链描述缺。
- 必需性/难度：L0 必需；低–中/中。

### 3.11 传感器（SSC）
- 厂商/主线共同路径：ADSP SSC + libssc + iio-sensor-proxy（不产生内核 IIO 节点）；onyx 传感器清单、注册表、persist overlay 待核对；指纹依赖 TEE，排除。
- 必需性/难度：L2；中/高（主线另缺平台层）。

### 3.12 相机
- 两路线均极高：传感器型号未知、ISP/3A 闭源、主线仅 RAW。明确排除首发/L1，型号枚举后单独立项评估 RAW。
- 必需性/难度：排除；极高/极高。

### 3.13 调制解调器
- 厂商路线数据连接高、语音极高（他机第三方记录）；onyx 拓扑基本未知，persist/modemst 绝不可写。主线框架在、描述缺、ModemManager WIP。
- 必需性/难度：排除首发/L1，WiFi+USB 网络足够；高–极高/极高。

## 4. 首发子集与顺序（与既有 L0/L1/L2 一致）

| 层 | 子系统 | 验收要点（功能实测，模块加载不算） |
|---|---|---|
| L0 无头最小 | UFS、USB gadget/SSH、充电遥测+守护、按键、帧缓冲级显示 | 冷启动进 systemd、SSH 登录、UFS 读写校验、充电可读、长时运行电池无异常、无声且功放静默 |
| L1 桌面最小 | L0 + KMS/背光、GPU 硬件渲染、触摸解码、WiFi；蓝牙/传感器并行 | 图形登录、多点触摸、联网、GPU 像素校验、DPMS 循环恢复（不要求 suspend） |
| L2 完整体验 | 蓝牙音频→厂商音频、快充（单独评审）、USB host/DP、其余传感器、调频/热 | 逐项 G-A/G-C 等门禁；相机/modem/指纹/NFC/suspend 单独立项、不承诺 |

离线优先顺序：KMI/CRC 与 first-stage 清单 → 固件/DT 参数资产 → THP/ACDB/电池判别 → L0 实机（需授权）→ L1。THP 解码与音频配置的高难度参数采集在 L0 期间并行，避免串行阻塞 L1。

## 5. 未解清单（按阻塞程度）

1. KMI/CRC 全量匹配与 140 个未匹配模块来源（厂商轨第一门禁）。
2. 面板参数全集+DDIC+双供身份；THP 接口形态/ini 语义/几何复核。
3. ACDB/mixer/ACF 清单与功放分工/PID；ADSP 固件链与三 PD 共存。
4. 电池身份/曲线、sc8581 角色、PD 协商主导与门控、MCA 属性语义。
5. WiFi MAC/DMS、蓝牙 UART/MAC、传感器/相机/指纹型号枚举。
6. 主线平台参数来源（时钟/PHY/电源域/OPP）与 PMIC 型号；WCN7750 ath12k 固件形态。

## 6. 来源清单（URL + commit + 访问日期 2026-12-24）

- 本项目：`RESEARCH_INDEX.md`；`docs/hardware/DRIVER_FEASIBILITY_PHASE2.md`（逐项证据与主线 HEAD `204d9a62039b78714199e4e77b03d07618af1f3e` 稀疏核对）；`docs/hardware/PANEL_TOUCH_DEEPDIVE.md`；`docs/hardware/AUDIO_CHARGING_DEEPDIVE.md`；`docs/kernel/KERNEL_REUSE_FEASIBILITY.md`（ACK `8d05d8f2439f6a6659b324db458b27fb2f53bb50`）；`MAINLINE_MIGRATION_ROADMAP.md`（主线 HEAD `82b2a2eebcde98efd5791b269cb9b037b57da4f9` 复核）。
- yupei：https://github.com/KoryoSony/arch-xiaomi-pad8 @ `623f98275210b5e65109da1f2cb65686551eaf56`。
- sheng：https://github.com/DotRedstone/nixos-sheng @ `aa082a774b258997f7a8e2ca80be10e26ea19556`；https://github.com/DotRedstone/linux-sheng @ `3ad46e68109dedfde324dbbce55dbafe7631a649`。
- pmaports：https://gitlab.com/postmarketOS/pmaports @ `817ed870e92a64963d926354fb74c75090811fcc`（无 onyx/yupei/sheng 设备包，引既有报告枚举）。
- Mesa：https://gitlab.freedesktop.org/mesa/mesa @ `01ab6fbb3dc1a23cc10868b960edb4bbb7e9111a`（引既有报告）。
- 邮件列表/第三方（2026-12-24 搜索）：drm-msm-next pull https://lore.kernel.org/linux-arm-msm/CACSVV00d6_s2AJV3DEySSA2h5U0brp8mFmrM_41rfYdU2J-vug@mail.gmail.com/T/ ；WCN7750 BT 固件 https://lore.kernel.org/all/e2681e20-cfda-469a-94df-8f80f4cf56fc@oss.qualcomm.com/T/ ；Retroid Eliza 记录 https://www.onyxretrocorner.com/retroid-mainline-linux-7-3 （未核源码）；hakios-onyx https://github.com/defixoff/hakios-onyx （XNU 参数线索，非 Linux 证据）。

> 本矩阵为云端只读研究，未接触设备、未执行任何刷写/分区操作。onyx 本机 Linux 功能验证为零；L0/L1 验收逐项通过前，不得声称任一子系统已在 onyx 的 Linux 上可用。

## 7. 细化（2026-12-24 并行线 D 追加）

> 本节为追加细化，不改写 §1–§6 历史结论。证据等级沿用文件头定义；onyx 本机 Linux 功能验证仍为零，下述依赖为源码/枚举/第三方同型证据推导，须 L0/L1 实机逐项证伪或确认。

### 7.1 逐子系统依赖链（文本版）

记号：`A -> B` 表示 B 硬依赖 A 先就绪；`A ~> B` 表示体验/替代关系，不阻塞 B 的最小验收。

**GPU**
```
原厂DT(GPU节点/GDSC/SMMU) -> msm_kgsl.ko -> /dev/kgsl-3d0 -> Mesa Turnip(KGSL) -> Vulkan -> Zink/合成器
显示KMS(GBM surface) ~> GPU桌面呈现（无KMS时仅可离屏渲染验证）
```
- 失效传播：KGSL 不加载只降级软件渲染，不阻塞 L0；Turnip chip-id 匹配失败表现为 Vulkan 设备枚举为空，须与 KGSL 本身故障分开判定（先查 /dev 节点与 dmesg，再查 Mesa）。
- 首发判定：L1 必需；L0 只做可选离屏冒烟，不设门禁。

**显示**
```
原厂DT/dtbo(面板timing/DSC/双供) -> msm_drm(SDE/DSI) -> KMS connector/CRTC -> 背光 -> 合成器
ABL/GOP点亮 ~> 帧缓冲级显示（不证明DRM modeset可用）
```
- 失效传播：KMS 失败连带触摸挂起（panel notifier）与桌面不可用，但 USB/SSH 的 L0 通道必须独立存活——显示故障不得拖死调试通道，这是 L0 验收的硬要求。
- 首发判定：L0 帧缓冲级（能看日志即可，失败可接受并记录）；L1 完整 KMS+背光+DPMS 循环。

**触摸**
```
msm_drm(panel notifier) -> nt38771_touch(SPI) -> 原始帧 -> THP解码守护进程(几何/基线/阈值标定) -> uinput -> libinput/合成器
tm/csot固件识别 -> nt38771_touch（双供面板与双固件对应关系未证，禁止假设一一对应）
```
- 失效传播：解码标定错误表现为坐标偏移/镜像/抖动，属用户态问题，不应回滚内核模块；DPMS off 挂起触摸是预期行为，唤醒路径须与熄屏策略联测。
- 首发判定：L1 必需；L0 明确不要求，禁止为触摸阻塞无头系统。

**UFS**
```
原厂DT(ufshc/QMP PHY/供电) -> first-stage模块闭包(modules.dep顺序) -> ufshc -> block device -> rootfs挂载
KMI/CRC匹配 -> 全部vendor模块（UFS是最先暴露KMI失败的子系统之一）
```
- 失效传播：UFS 失败 = rootfs 不可达 = L0 不成立；但 initramfs 阶段的 USB gadget 必须先于 UFS 就绪，保证 UFS 故障时仍有 SSH/ACM 诊断通道（见 INITRAMFS_USB_DESIGN 的 gadget-first 顺序）。
- 首发判定：L0 必需，第一优先级；只读挂载冒烟先于读写验收。

**WiFi**
```
ADSP/WPSS固件链 -> icnss2/cnss2 -> qca_cld3_wcn7750 -> 固件/WCNSS_qcom_cfg.ini -> wlan接口 -> wpa_supplicant/NetworkManager
persist MAC只读 -> wlan接口（MAC来源未核对前禁止写persist）
```
- 失效传播：probe 失败后禁止 rmmod 重试（同型教训）；WiFi 失败不阻塞 L0（USB 网络替代），只阻塞 L1 联网验收。
- 首发判定：L1 必需；L0 不要求。

**蓝牙**
```
UART(serdev/tty) -> hci_qca或btattach+补丁模块 -> ornbtfw10/ornnv10固件 -> HCI -> BlueZ -> 蓝牙音频(A2DP) ~> 厂商音频替代
hmt*20固件 = 禁用（芯片复位风险）
```
- 失效传播：蓝牙失败只影响无线外设与替代音频，不阻塞任何 L0/L1 核心验收；因此可与 L1 并行、失败可延期。
- 首发判定：L2，但因替代音频价值提前到 L1 并行线；不设 L1 门禁。

**音频**
```
ADSP remoteproc -> audiopd -> PAL/AGM/ARGS -> onyx ACDB/mixer/ACF -> WCD9378 + AW882xx/SIA91xx功放 -> 扬声器/耳机
功放分工/PID判别(G-A门禁) -> 任何播放实验（未判别前禁止播放，防ACDB不匹配伤喇叭）
蓝牙A2DP ~> 音频体验替代；USB音频 ~> 替代（与gadget/充电单口冲突）
```
- 失效传播：为音频重启 ADSP 可能同时断 USB 角色/PD 与传感器——音频调试必须在 SSH 备援通道确认后进行，且默认无声交付优先于冒险播放。
- 首发判定：L2；L0/L1 无声可交付，功放静默是 L0 验收项（防啸叫/直流）。

**电源/充电**
```
原厂DT+vendor模块(时钟/GDSC/热/cpufreq) -> 系统运行（两轨共同前提）
bq27z561(只读) + MCA属性(只读) + 温度 -> battery-guard守护 -> 低电关机/告警
5V外部限流 -> 充电（首发唯一允许的充电形态；快充/电荷泵/JEITA改写禁止，G-C门禁）
ADSP charger_pd -> UCSI/PD协商 -> USB角色与供电（与USB子系统共享）
hl7603 = 升压转换器（非充电IC；负载未确认前禁止改电压/enable）
```
- 失效传播：遥测失效 = 无法判断电量 = 长时运行不安全，L0 必须 fail-closed（读不到电量按低电处理）；关机不停充，唯一可靠停充是拔线，值守要求写入探针手册。
- 首发判定：只读遥测+守护 L0 必需（安全项）；调频/挂起/快充 L2，suspend 默认禁用。

### 7.2 共享单点与故障隔离定版

| 共享单点 | 影响面 | 隔离要求 |
|---|---|---|
| ADSP（audiopd/charger_pd/sensorspd） | 音频、USB 角色/PD、传感器、充电遥测通道 | L0 验收须记录 ADSP 启动状态；音频实验不得在无备援 SSH 时重启 ADSP |
| KMI/CRC（厂商轨） | 全部 vendor 模块 | 第一门禁；失败则整轨降级为纯主线/纯原厂内核探针，不逐模块打补丁凑合 |
| 原厂 DT/dtbo 透传 | 全部厂商驱动的硬件描述 | DT 发布链（SEC HOB→OnyxDtPublishDxe）失败时 fail-closed，禁止静态 DTB 兜底 |
| 显示 KMS | 触摸、桌面、GPU 呈现 | L0 调试通道（USB/SSH）与显示完全解耦，显示全黑仍可诊断 |
| 单 USB 口 | gadget 网络、充电、USB 音频/host | L0/L1 优先级：充电安全 > gadget/SSH > host/音频；冲突时后者让行 |

### 7.3 首发子集定版（冻结，变更须走 DECISION_LOG）

**L0 首发子集（IN）**：UFS（只读冒烟→读写）、USB gadget NCM/ACM+SSH、充电只读遥测+battery-guard、按键、帧缓冲级显示（失败可记录接受）、功放静默、无声。
**L0 明确排除（OUT）**：触摸、WiFi、蓝牙、音频播放、GPU 硬件渲染、传感器、相机、调制解调器、指纹、NFC、suspend、快充。
**L1 增量（IN）**：KMS/背光/DPMS 循环、GPU 硬件渲染（像素校验）、触摸 THP 解码（多点）、WiFi 联网；蓝牙/传感器并行不设门禁。
**L1 明确排除（OUT）**：厂商音频播放（G-A 未过）、快充（G-C 未过）、相机、调制解调器、指纹、suspend。
**L2 顺序**：蓝牙音频 → 厂商音频（G-A 后）→ USB host/DP → 快充（G-C 单独评审）→ 调频/热优化；相机/modem/指纹/NFC/suspend 单独立项不承诺。

验收纪律：每项以功能实测为准（模块加载、节点存在、枚举成功均不算通过）；L0 未全过不进 L1 桌面投入；任一 OUT 项不得以“顺手”名义进入首发镜像。

### 7.4 并行采集顺序（不阻塞 L0 的离线工作）

1. KMI/CRC 与 first-stage 清单（等固件样本提取，与下载线并行准备工具）。
2. 面板/dtbo 参数与双供身份、THP 几何复核（离线解包准备）。
3. ACDB/mixer 清单与功放 PID 判别方法（只准备判别，不做播放实验）。
4. 电池身份/曲线与 MCA 属性语义（只读方法准备）。
5. WiFi MAC/DMS、蓝牙 UART、传感器清单的枚举方法准备。

## 8. V4 现行口径（2026-12-24 12:05 Asia/Shanghai，并行 FB 追加）

> 本节为 append-only 现行口径，取代 §1–§7 中与下述实测冲突的旧表述；历史正文不改写。主机侧离线样本/只读采集/源码依据，未碰设备、未 ADB/Fastboot、未刷写。**onyx 本机 Linux 功能验证仍为零**：模块闭包、节点存在、合成测试、静态 PASS 均不等于驱动可用。L0 冻结、探针 NO-GO、产物 UNVERIFIED 禁刷不变；L0 未全过不进 L1，OUT 项不得顺手进入首发镜像。

### 8.1 全局门禁更新（覆盖 §5 未解清单第 1 项的旧口径）

- **KMI 样本侧已闭、候选侧未闭**：同版本官方样本 925 条 `.ko` 全解析，模块间 CRC mismatch 0，vendor 向内核索要 3905 符号与原厂导出 3905/3905 CRC 全等（[KMI_REAL_ANALYSIS_2026-12-24.md](docs/kernel/KMI_REAL_ANALYSIS_2026-12-24.md)）。§1/§5「KMI/CRC 全量匹配待做、140 个未匹配模块」为样本提取前旧口径，不再引用。
- **候选 symvers 仍无结果**：本节落盘时实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空。候选验收须同时满足：stock 与 fragment 两份 symvers 分别对 925 模块/3905 必需符号 CRC 全等，**且** protected/unprotected 生成表计数及与未签名/降级签名导出交集已登记（[PROTECTED_SIGNING_2026-12-24.md](docs/kernel/PROTECTED_SIGNING_2026-12-24.md)）；缺 protected 数据即验收不完整。system_dlkm 96/96 为一次性构建钥签名、vendor 829 条未签名，签名三选一（保留保护后求交/清表/本地重签 system_dlkm）未决、不得默认。
- **固件供给未闭包（R-070）**：需求侧 632 canonical `.ko`、369 固件文件名 token、28 模块引用 `request_firmware*`，已解包树内固件文件 0（[FIRMWARE_CLOSURE_2026-12-24.md](docs/hardware/FIRMWARE_CLOSURE_2026-12-24.md)）；供给求交契约已定（[VENDOR_SUPPLY_2026-12-24.md](docs/hardware/VENDOR_SUPPLY_2026-12-24.md)、[MDT_SEGMENTS_2026-12-24.md](docs/hardware/MDT_SEGMENTS_2026-12-24.md)），但本节落盘时 `firmware/vendor-odm-manifest.tsv` 仍不存在。WiFi/蓝牙/ADSP/音频/触摸/GPU 等凡依赖 vendor/odm 固件文件者，一律记「需求已清单、供给未证」，不得宣称闭包满足；专有固件不打包、不分发。
- **样本口径**：官方同版本样本为分析基线；用户本机为官改系统（小改、底层与官方通用，用户自述），不证明逐字节等同（U1 未证），super 内部等同已被实测否定。驱动结论的证据等级上限为离线样本/本机只读采集，运行时合并 DT、ABL 交接状态、固件实际加载均未证。
- **DT 透传是全驱动共同前提**：dtbo overlay 丢失将同时丢面板/触摸、23 个板级热区、reserved-memory 改写（oem_vm 76→56 MiB、新增 `shm@fb400000` 4 MiB、qseecom 池 20→200 MiB、splash 43 MiB）等（[RESERVED_DTBO_2026-12-24.md](docs/hardware/RESERVED_DTBO_2026-12-24.md)、[THERMAL_DTBO_2026-12-24.md](docs/hardware/THERMAL_DTBO_2026-12-24.md)）；合并后固定保留约 664.3 MiB 与 FD/kernel/initrd 无重叠为离线结论，运行时 merge 未证。DT 发布失败须 fail-closed，禁止静态 DTB 兜底（§7.2 不变）。

### 8.2 逐子系统 V4 增量（未列项维持 §1/§3/§7）

| 子系统 | V4 增量与现行判定 | 首发 |
|---|---|---|
| GPU | KGSL 闭包 55、DRM 79、并集 85、图形全集 88 模块样本侧零缺失；chipid `0x44030000` 由样本 DT 实证。Mesa 主线裸 id 通配命中 825（源码依据），但 **pin Mesa 26.3.3 无 825 条目**（checker FAIL），回移草案 checker 9/0、M0 回移 vs 整 pin 升级未决（[MESA_PIN_2026-12-24.md](docs/nixos/MESA_PIN_2026-12-24.md)）；Gallium 上游无 KGSL 后端，GL 只能 Zink→Turnip（[ZINK_ROUTE_2026-12-24.md](docs/hardware/ZINK_ROUTE_2026-12-24.md)）。`gen80600_gmu.bin` 本体未定位、zap 保留区须保留。枚举/渲染零实测。 | L0 OUT / L1 IN |
| 显示 | **本机面板身份已闭**：`mdss_dsi_o10u_42_02_0a_dsc_vid`、`panel_id=1`、`panel_build_id=PC0`，三字段互证为 42 供（[PANEL_IDENTITY_2026-12-24.md](docs/hardware/PANEL_IDENTITY_2026-12-24.md)）；不得硬编码为全机型事实。双供均为 video-mode DSC 1280×2772@120、背光 DCS max 16383；DDIC、tm/csot 公司映射、strap 电平、ABL 选供机制仍未知。overlay 合并是 G1 硬前置，单模式、整数缩放 2 已冻结。KMS/背光/DPMS 零实测。 | L0 帧缓冲级 / L1 KMS |
| 触摸 | NT38771 SPI 19.2 MHz、18×39 矩阵离线确认；THP 解码/事件/回放/标定拟合均为合成证据（自测通过不等于真帧格式已证），帧格式仍为第三方线索配置、实际加载固件未知。几何只在 THP 守护进程内、libinput 矩阵默认单位阵。真帧采集与标定须探针后。 | L0 OUT / L1 IN |
| UFS | 厂商链样本侧闭合；主线须手动补 `phy-qcom-ufs-qmp-v4-niobe`，`ufs_ffu` 排除 L0；userdata FBE v2/wrappedkey/元数据加密已实证，Linux 不挂 userdata/metadata。只读冒烟先于读写（§7 不变）。 | L0 IN |
| WiFi / 蓝牙 | 仍为清单/设计层：WiFi CN 固件 `bd_o10u.elf` 等需求已登记，供给 manifest 缺失（见 §8.1），MAC/DMS 来源未核；蓝牙 orn*10 优先、hmt*20 禁用不变。两者均无 onyx Linux 实测，失败不阻塞 L0。 | L0 OUT；WiFi L1、蓝牙 L1 并行不设门禁 |
| 音频 | SIA9187 定版、AW882xx 配对、ACDB/ACF 不得交叉替代；内核侧 ADSP 链样本可拼，用户态 pd-mapper/adsprpcd/固件本体缺口使 H-PD-2 仍 BLOCKED（[ADSP_CHAIN_2026-12-24.md](docs/hardware/ADSP_CHAIN_2026-12-24.md)）。G-A 未过前禁止播放实验，无声交付不变。 | L0/L1 OUT（静默）/ L2 |
| 电源/热/充电 | 合并热区 87 个，板级 NTC 12 区 trip 全为 125 °C 占位、无 cooling-maps，纯 Linux 不构成自动保护；`batt_therm`（1860）≠ `charger_therm`（1865），无 skin 区，battery-guard 须自有阈值且 overlay 丢失时 fail-closed。电池 7550 mAh 双供 atl/lwn、关机锚 3350 mV、无线充未装配；本机采集 `charge_full`/循环数不自洽，不得据此标定阈值或宣称衰减。快充/JEITA 改写/suspend 禁止不变；P1 DPMS off 为首发唯一节能。 | 遥测+守护 L0 IN；其余 L2 |
| USB/PD | 配置层样本侧闭合（NCM+ACM、静态 `172.16.42.1/24`、gadget 先于 UFS/rootfs）；L0 冻结 peripheral+sink+被动 5 V，禁 role swap/PPS/QC/host/DP。UDC 出现与角色链依赖 ADSP charger_pd 与否须探针证伪分支，L0 默认不带 ADSP。 | L0 IN（gadget+SSH） |
| 按键/振动/LED/IR | 按键 DT 层基本定版（电源/音量下走 PMIC PON、音量上走 PMIC GPIO），为 L0 IN 的离线依据；振动 AW8697/SIH6887 双供二选一、AW21024 LED、IR `ir-spi` 均清单定版但维持 L2/OUT，闪光灯与相机绑定排除（[INPUT_MISC_2026-12-24.md](docs/hardware/INPUT_MISC_2026-12-24.md)、[IR_LED_2026-12-24.md](docs/hardware/IR_LED_2026-12-24.md)）。 | 按键 L0 IN；余 OUT |
| 传感器/NFC/指纹 | AP 侧传感器节点零命中，ADSP SSC 推定加强；NFC `nq@28` 型号未知、stm_nfc 张力未解；指纹 `O10U_n2_113_311` FOD。均排除首发（[SENSORS_OFFLINE_2026-12-24.md](docs/hardware/SENSORS_OFFLINE_2026-12-24.md)）。 | OUT / L2 单独立项 |
| 相机/调制解调器 | 排除结论不变：L0/L1 均 OUT，L2 各自单独立项，负验收已定义（[CAMERA_MODEM_EXCLUSION_2026-12-24.md](docs/hardware/CAMERA_MODEM_EXCLUSION_2026-12-24.md)）；persist/modemst 绝不可写。 | 排除 |
| 主线轨 | `sm8735.dtsi` 16 节点 disabled/27 TODO、面板/触摸草案 6 节点 disabled/36 TODO，均未编译、无 dtc 验证；平台层（时钟/PHY/电源域/OPP）整层缺失不变。主线结论不得以同 SoC 他机验证替代。 | 长期轨 |

### 8.3 未解清单 V4（取代 §5 排序）

1. 候选内核 symvers（stock+fragment）+ protected/unprotected 交集 + 签名三选一决策——厂商轨第一门禁，候选目录现为空。
2. vendor/odm 供给 manifest 与 369 token 求交（含 `.mdt`/`.bNN` 分段闭合）——WiFi/蓝牙/ADSP/音频/触摸/GPU 固件共同缺口。
3. ★备份+异地快照、绑哈希探针授权——一切运行时结论（UDC/角色、KMS、KGSL 枚举、THP 真帧、热区实际读数）的前置，当前 NO-GO。
4. Mesa M0 决策（825 回移 vs 整 pin 升级）与 GMU/zap 固件本体定位——L1 图形前置，不阻塞 L0。
5. DDIC/选供机制、触摸实际固件、电池供应商与阈值标定、NFC 型号——离线已收窄，余项多须只读补采或探针。
6. 主线平台参数来源与 PMIC 身份——长期轨，不阻塞厂商轨 L0。

> V4 判定不变：离线备料大幅推进，但三道门（候选 KMI+protected、★备份+异地、绑哈希探针授权）均未跨；任一子系统不得宣称已在 onyx Linux 上可用。

## 9. V5 现行口径（2026-12-24 约 12:09 Asia/Shanghai，并行 FS 追加）

> 本节为 append-only 现行口径，取代 §8 中与下述增量冲突的表述；历史正文不改写。主机侧离线样本/合成判据，未碰设备。**onyx 本机 Linux 功能验证仍为零**；L0 冻结、探针 NO-GO、UNVERIFIED 禁刷不变，工具/登记层完成度不折算门禁进度。

### 9.1 全局门禁（本节时点实查）

- **候选侧仍无结果**：`artifacts/kmi-candidate-2026-12-24/` 实查仍为空，无 stock/fragment symvers 与 protected/unprotected 两表；KMI 验收标准与签名三选一未决维持 §8.1，不得预称 CRC 通过、不得默认签名路线。
- **供给仍未闭包（R-070）**：`firmware/vendor-odm-manifest.tsv` 实查仍不存在。vendor/odm **音频**清单已落盘（见 §9.2）不替代全量 manifest，369 token 需求与供给求交仍未完成；WiFi/蓝牙/ADSP/触摸/GPU 等供给判定维持 §8。
- **hashtree 执行中、仍记 2/8**：真实六分区复算进行中（`firmware/scratch-hashtree/super.img` 约 2.9 GB 仍增长、未出结果），部分文件不得作对账输入；仅全六 `PASS_STATIC_ONLY` 才记 8/8，FEC 未证不变。
- **判据机检化（合成级）**：dtbo reserved-memory 判据自测 9/9、thermal 判据自测 11/11、battery-guard 阈值登记表与合成模型常量逐项一致，均已接静态回归（全套约 12:07 CST 实跑 80 pass / 0 fail / 9 skip、链接 880 条 0 断裂）；真实样本项在回归中为 SKIP（专有样本不进回归）。合成 PASS 只证解析/登记逻辑，不证热区可读、`batt_therm` 标定、cooling 有效或 overlay 运行时合并。
- **一致性**：一致性审计 V5 无新冲突（[CONSISTENCY_V5_2026-12-24.md](docs/audit/CONSISTENCY_V5_2026-12-24.md)）；计数引用须带时点，登记漂移 R-072 不关闭。

### 9.2 逐子系统 V5 增量（未列项维持 §8.2）

| 子系统 | V5 增量与现行判定 | 首发 |
|---|---|---|
| 音频 | vendor/odm 音频清单落盘：提取链自校验（dlkm 哈希与既有记录一致），vendor 3808 + odm 2002 条目中音频相关 370 行（[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）。odm 两套 Fluence ACDB 并存、运行时选套条件未知，vendor 十二套参考 SKU 不得混用；`aw882xx_acf.bin` 与 SIA 固件 `sipa.bin` 文件名实证定版，AW PID 仍未知；mixer overlay 证 AW 与 SIA 在同一扬声器/听筒路径双功放协同（每声道一 AW 一 SIA），声学分工仍未知。PAL/AGM/GSL 闭源用户态齐备但 NixOS 适配量未知；ADSP 固件镜像本体不在 vendor/odm（在 NON-HLOS/dsp，未清单），H-PD-2 仍 BLOCKED。G-A 未过前禁止播放实验、无声交付不变。 | L0/L1 OUT（静默）/ L2 |
| 电源/热/充电 | 阈值收成登记表并分类（[BATTERY_GUARD_THRESHOLDS_2026-12-24.md](docs/hardware/BATTERY_GUARD_THRESHOLDS_2026-12-24.md)）：原厂锚 3350 mV、JEITA 48/55 °C 为锚点，45/50 °C、3450/3600 mV、capacity 15% 仅策略占位/辅助，125 °C `charger_therm` 禁混作电池阈值，`charge_full` 禁标定，温度主输入 `batt_therm` 1860。登记≠标定，G-C2/G-C3 未过；12 区占位 trip 纯 Linux 无自动保护不变。 | 遥测+守护 L0 IN；其余 L2 |
| DT 透传（全驱动前提） | reserved/thermal 离线判据已机检化（§9.1），合并固定保留约 664.3 MiB、87 热区等离线口径不变；运行时 merge、属性保留、池落点仍未证，DT 发布失败 fail-closed、禁静态 DTB 兜底不变。 | L0 前提 |

### 9.3 未解清单 V5（取代 §8.3 排序，实质不变）

1. 候选 symvers（stock+fragment）+ protected/unprotected 交集 + 签名三选一——候选目录现为空。
2. vendor/odm 全量供给 manifest 与 369 token 求交——音频清单已落但不替代全量，R-070 未满足。
3. ★备份+异地、绑哈希探针授权——一切运行时结论前置，当前 NO-GO；决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。
4. hashtree 全六复算结果（执行中）——未出结果前维持 2/8。
5. Mesa M0、DDIC/选供、触摸实际固件、电池供应商/标定、NFC 型号、ADSP 固件清单——维持 §8.3。

> V5 判定不变：三道门（候选 KMI+protected、★备份+异地、绑哈希探针授权）均未跨；任一子系统不得宣称已在 onyx Linux 上可用。

## 10. V6 现行口径（2026-12-24 约 12:12 Asia/Shanghai，并行 GJ 追加）

> 本节为 append-only 现行口径，取代 §9 中与下述增量冲突的表述；历史正文不改写。主机侧离线样本/合成判据，未碰设备。**onyx 本机 Linux 功能验证仍为零**；L0 冻结、探针 NO-GO、UNVERIFIED 禁刷不变，工具/登记层完成度不折算门禁进度。

### 10.1 全局门禁（本节时点实查）

- **候选侧仍无结果**：`artifacts/kmi-candidate-2026-12-24/` 约 12:12 CST 实查仍为空，无 stock/fragment symvers 与 protected/unprotected 两表；KMI 验收标准与签名三选一未决维持 §8.1/§9.1，不得预称 CRC 通过、不得默认签名路线。
- **供给仍未闭包（R-070）**：`firmware/vendor-odm-manifest.tsv` 实查仍不存在。vendor/odm 音频清单定版（§10.2）不替代全量 manifest，369 token 需求与供给求交仍未完成；WiFi/蓝牙/ADSP/触摸/GPU 等供给判定维持 §8/§9。
- **hashtree 执行中、仍记 2/8**：真实六分区复算进行中（`firmware/scratch-hashtree/super.img` 约 4.4 GB 仍增长、未出结果），部分文件不得作对账输入；仅全六 `PASS_STATIC_ONLY` 才记 8/8，FEC 未证不变。
- **回归口径定版（带时点）**：全套静态回归 80 pass / 0 fail / 9 skip 已多跑实测（约 12:07–12:08 CST，链接约 880–963 条 0 断裂），9 SKIP 不得折入 PASS；证据哈希同步窗口 55/0/1，登记漂移可复发（R-072 不关闭，一致性 V6 无新冲突见 [CONSISTENCY_V6_2026-12-24.md](docs/audit/CONSISTENCY_V6_2026-12-24.md)）。合成 PASS 只证解析/登记逻辑，不证任一子系统运行时可用。

### 10.2 逐子系统 V6 增量（未列项维持 §8.2 / §9.2）

| 子系统 | V6 增量与现行判定 | 首发 |
|---|---|---|
| 音频 | vendor/odm 音频清单正式定版（线 W 收尾）：vendor_a/odm_a EROFS 选择性提取、提取链以 dlkm 哈希自校验，音频相关 370 行（[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）。odm Fluence 双套 ACDB（普通/sia91xx）选套逻辑未知、vendor 十二套参考 SKU 禁混用（含 vendor tuna_mtp 套不得替代 odm Fluence 套）；`aw882xx_acf.bin`、`sipa.bin` 实证定版，AW PID 仍未知；mixer overlay 证 speaker/handset 均 AW+SIA 双功放同路径协同（每声道一 AW 一 SIA），声学分工未知；PAL/AGM/GSL 闭源用户态齐备但 NixOS 适配量未知，ADSP 固件本体不在 vendor/odm（NON-HLOS/dsp 未清单），H-PD-2 仍 BLOCKED。G-A1 清单部分关闭，G-A 未过前禁止播放实验、无声交付不变。 | L0/L1 OUT（静默）/ L2 |
| USB/SSH（L0 通道） | dropbear EQ-1 关闭：2026.95 取源/双验/仓外 x86_64 bundled-libtom 首建/`-D` 身份断言实跑（[DROPBEAR_EQ1_2026-12-24.md](docs/nixos/DROPBEAR_EQ1_2026-12-24.md)），为 L0 SSH 工具链主机侧证据；EQ-2/EQ-3 逻辑冒烟与 pin aarch64/T5 未关闭，UDC/角色链仍须探针证伪，空钥 fail-closed 不变。 | L0 IN（gadget+SSH，待探针） |
| 电源/热/充电 | 阈值登记分类承 §9.2（锚点 3350 mV、JEITA 48/55 °C；45/50 °C、3450/3600 mV 占位；`batt_therm` 1860 为主、125 °C `charger_therm` 禁混用、`charge_full` 禁标定）；登记≠标定，G-C2/G-C3 未过，12 区占位 trip 纯 Linux 无自动保护不变。 | 遥测+守护 L0 IN；其余 L2 |
| DT 透传（全驱动前提） | reserved/thermal 离线判据机检化承 §9.1/§9.2，合并固定保留约 664.3 MiB、87 热区离线口径不变；运行时 merge、属性保留、池落点仍未证，DT 发布失败 fail-closed、禁静态 DTB 兜底不变。 | L0 前提 |

### 10.3 未解清单 V6（取代 §9.3 排序，实质不变）

1. 候选 symvers（stock+fragment）+ protected/unprotected 交集 + 签名三选一——候选目录现为空。
2. vendor/odm 全量供给 manifest 与 369 token 求交——音频清单已定版但不替代全量，R-070 未满足。
3. ★备份+异地、绑哈希探针授权——一切运行时结论前置，当前 NO-GO；决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。
4. hashtree 全六复算结果（执行中）——未出结果前维持 2/8。
5. Mesa M0、DDIC/选供、触摸实际固件、电池供应商/标定、NFC 型号、ADSP 固件清单、ACDB 选套/AW PID——维持 §9.3。

> V6 判定不变：三道门（候选 KMI+protected、★备份+异地、绑哈希探针授权）均未跨；任一子系统不得宣称已在 onyx Linux 上可用。

## 11. V7 现行口径（2026-12-24 约 12:14 Asia/Shanghai，并行 GV 追加）

> 本节为 append-only 现行口径，取代 §10 中与下述增量冲突的表述；历史正文不改写。主机侧离线样本/合成判据，未碰设备。**onyx 本机 Linux 功能验证仍为零**；L0 冻结、探针 NO-GO、UNVERIFIED 禁刷不变，工具/登记层完成度不折算门禁进度。

### 11.1 全局门禁（本节时点实查）

- **候选侧仍无结果**：`artifacts/kmi-candidate-2026-12-24/` 约 12:14 CST 实查仍为空，无 stock/fragment symvers 与 protected/unprotected 两表；KMI 验收标准与签名三选一未决维持 §8.1/§9.1/§10.1，不得预称 CRC 通过、不得默认签名路线。
- **供给仍未闭包（R-070）**：`firmware/vendor-odm-manifest.tsv` 实查仍不存在。vendor/odm 音频清单定版（§11.2）不替代全量 manifest，369 token 需求与供给求交仍未完成；WiFi/蓝牙/ADSP/触摸/GPU 等供给判定维持 §8/§9/§10。
- **hashtree 执行中、仍记 2/8**：真实六分区复算进行中（`firmware/scratch-hashtree/super.img` 约 5.8 GB 仍增长、未出结果），部分文件不得作对账输入；仅全六 `PASS_STATIC_ONLY` 才记 8/8，FEC 未证不变。
- **回归口径定版（带时点）**：全套静态回归 80 pass / 0 fail / 9 skip 已多跑实测（约 12:07–12:11 CST，链接约 880–970 条 0 断裂），9 SKIP 不得折入 PASS；证据哈希同步窗口 55/0/1，登记漂移可复发（R-072 不关闭，一致性 V7 无新冲突见 [CONSISTENCY_V7_2026-12-24.md](docs/audit/CONSISTENCY_V7_2026-12-24.md)）。合成 PASS 只证解析/登记逻辑，不证任一子系统运行时可用。

### 11.2 逐子系统 V7 增量（未列项维持 §8.2 / §9.2 / §10.2）

| 子系统 | V7 增量与现行判定 | 首发 |
|---|---|---|
| 音频 | vendor/odm 音频清单定版承 §10.2（370 行、odm Fluence 双套 ACDB 选套未知、vendor 参考 SKU 禁混用、`aw882xx_acf.bin`/`sipa.bin` 定版、AW PID 未知、AW+SIA 双功放同路径协同、ADSP 固件本体不在 vendor/odm 故 H-PD-2 仍 BLOCKED，见 [VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）。G-A1 清单部分关闭，G-A 未过前禁止播放实验、无声交付不变。 | L0/L1 OUT（静默）/ L2 |
| USB/SSH（L0 通道） | dropbear EQ-1 关闭承 §10.2（2026.95 取源/双验/仓外 bundled-libtom 首建/`-D` 身份断言，[DROPBEAR_EQ1_2026-12-24.md](docs/nixos/DROPBEAR_EQ1_2026-12-24.md)）；EQ-2/EQ-3 逻辑冒烟本节时点未见结果登记（上限 `SMOKE_LOGIC_ONLY`），pin aarch64/T5 未关闭，UDC/角色链仍须探针证伪，空钥 fail-closed 不变。 | L0 IN（gadget+SSH，待探针） |
| 电源/热/充电 | 阈值登记分类承 §9.2/§10.2（锚点 3350 mV、JEITA 48/55 °C；45/50 °C、3450/3600 mV 占位；`batt_therm` 1860 为主、125 °C `charger_therm` 禁混用、`charge_full` 禁标定）；登记≠标定，G-C2/G-C3 未过，12 区占位 trip 纯 Linux 无自动保护不变。 | 遥测+守护 L0 IN；其余 L2 |
| DT 透传（全驱动前提） | reserved/thermal 离线判据机检化承 §9.1/§10.2，合并固定保留约 664.3 MiB、87 热区离线口径不变；运行时 merge、属性保留、池落点仍未证，DT 发布失败 fail-closed、禁静态 DTB 兜底不变。 | L0 前提 |

### 11.3 未解清单 V7（取代 §10.3 排序，实质不变）

1. 候选 symvers（stock+fragment）+ protected/unprotected 交集 + 签名三选一——候选目录现为空。
2. vendor/odm 全量供给 manifest 与 369 token 求交——音频清单已定版但不替代全量，R-070 未满足。
3. ★备份+异地、绑哈希探针授权——一切运行时结论前置，当前 NO-GO；决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。
4. hashtree 全六复算结果（执行中）——未出结果前维持 2/8。
5. Mesa M0、DDIC/选供、触摸实际固件、电池供应商/标定、NFC 型号、ADSP 固件清单、ACDB 选套/AW PID——维持 §10.3。

> V7 判定不变：三道门（候选 KMI+protected、★备份+异地、绑哈希探针授权）均未跨；任一子系统不得宣称已在 onyx Linux 上可用。


## 12. HB：USB/SSH dropbear EQ-2/EQ-3 回填（约 12:15 CST，append-only）

> 本节只更正 §11 及更早节中“EQ-2/EQ-3 未见结果登记/待跑”的时点口径，不改写历史。主机侧登记 only，未碰设备；L0 冻结、探针 **NO-GO**、产物 UNVERIFIED 禁止刷写不变。

| 子系统 | HB 当前口径 | 分级 |
|---|---|---|
| USB/SSH（L0 通道） | dropbear EQ-2/EQ-3 逻辑面关闭至 `SMOKE_LOGIC_ONLY`（[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)：EQ-1 x86_64 2026.95 件 S-A loopback + S-B chroot，SMK-01..09/11/12 全过含权限负例与 forced-command 语义，SMK-10 BLOCKED，临时钥跑后删除）。S-C pin aarch64 身份、busybox 形态、pin 件 NSS、UDC/角色链与设备 gadget 通道仍未关闭，空钥 fail-closed 不变。 | L0 IN（gadget+SSH，待探针） |

- HB 不改变其余子系统分级与 §11.3 未解清单排序：候选 symvers+protected 交集、全量供给 manifest、★备份+异地与绑哈希探针授权仍为前置门；hashtree 未出全六结果前维持 2/8。x86_64 SSH 逻辑 PASS 不证明 onyx Linux USB/SSH 可用。

## 13. V8 现行口径（2026-12-24 约 12:16 Asia/Shanghai，并行 HJ 追加）

> 本节为 append-only 现行口径，承接 §11 V7 与 §12 HB 回填，取代 §11 中与下述增量冲突的表述；历史正文不改写。主机侧离线样本/合成/逻辑判据，未碰设备。**onyx 本机 Linux 功能验证仍为零**；L0 冻结、探针 NO-GO、UNVERIFIED 禁刷不变，工具/登记/逻辑层完成度不折算门禁进度。

### 13.1 全局门禁（本节时点实查）

- **候选侧仍无结果**：`artifacts/kmi-candidate-2026-12-24/` 约 12:16 CST 实查仍为空（0 项），无 stock/fragment symvers 与 protected/unprotected 两表；KMI 验收标准与签名三选一未决维持 §8.1/§9.1/§10.1/§11.1，不得预称 CRC 通过、不得默认签名路线。
- **供给仍未闭包（R-070）**：`firmware/vendor-odm-manifest.tsv` 实查仍不存在。vendor/odm 音频清单定版（§13.2）不替代全量 manifest，369 token 需求与供给求交仍未完成；WiFi/蓝牙/ADSP/触摸/GPU 等供给判定维持 §8/§9/§10/§11。
- **hashtree 执行中、仍记 2/8**：真实六分区复算进行中（`firmware/scratch-hashtree/super.img` 约 12:16 CST 实查 7,130,572,288 B 仍增长、未出结果），部分文件不得作对账输入；仅全六 `PASS_STATIC_ONLY` 才记 8/8，FEC 未证不变。
- **回归口径定版（带时点）**：全套静态回归 GR 约 12:13–12:14 CST 实跑 80 pass / 0 fail / 9 skip、相对链接 1070 条 0 断裂，9 SKIP 不得折入 PASS；证据哈希同步窗口 55/0/1，登记漂移可复发（R-072 不关闭，一致性 V8 无新冲突见 [CONSISTENCY_V8_2026-12-24.md](docs/audit/CONSISTENCY_V8_2026-12-24.md)）。合成/逻辑 PASS 只证解析/登记/逻辑，不证任一子系统运行时可用。

### 13.2 逐子系统 V8 增量（未列项维持 §8.2 / §9.2 / §10.2 / §11.2）

| 子系统 | V8 增量与现行判定 | 首发 |
|---|---|---|
| 音频 | vendor/odm 音频清单定版承 §10.2/§11.2（370 行、odm Fluence 双套 ACDB 选套未知、vendor 参考 SKU 禁混用、`aw882xx_acf.bin`/`sipa.bin` 定版、AW PID 未知、AW+SIA 双功放同路径协同、ADSP 固件本体不在 vendor/odm 故 H-PD-2 仍 BLOCKED，见 [VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）。G-A1 清单部分关闭，G-A 未过前禁止播放实验、无声交付不变。 | L0/L1 OUT（静默）/ L2 |
| USB/SSH（L0 通道） | dropbear EQ-2/EQ-3 逻辑面关闭至 `SMOKE_LOGIC_ONLY` 承 §12 HB（[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)：S-A 全矩阵 + S-B chroot 真登录，SMK-10 BLOCKED，临时钥删除）；非 `SMOKE_PASS_T5`，S-C pin aarch64 身份、busybox 形态、pin 件 NSS、UDC/角色链与设备 gadget 通道仍未关闭，空钥 fail-closed 不变。x86_64 逻辑 PASS 不证明 onyx Linux USB/SSH 可用。 | L0 IN（gadget+SSH，待探针） |
| 电源/热/充电 | 阈值登记分类承 §9.2/§10.2/§11.2（锚点 3350 mV、JEITA 48/55 °C；45/50 °C、3450/3600 mV 占位；`batt_therm` 1860 为主、125 °C `charger_therm` 禁混用、`charge_full` 禁标定）；登记≠标定，G-C2/G-C3 未过，12 区占位 trip 纯 Linux 无自动保护不变。 | 遥测+守护 L0 IN；其余 L2 |
| DT 透传（全驱动前提） | reserved/thermal 离线判据机检化承 §9.1/§10.2/§11.2，合并固定保留约 664.3 MiB、87 热区离线口径不变；运行时 merge、属性保留、池落点仍未证，DT 发布失败 fail-closed、禁静态 DTB 兜底不变。 | L0 前提 |

### 13.3 未解清单 V8（取代 §11.3 排序，实质不变）

1. 候选 symvers（stock+fragment）+ protected/unprotected 交集 + 签名三选一——候选目录现为空。
2. vendor/odm 全量供给 manifest 与 369 token 求交——音频清单已定版但不替代全量，R-070 未满足。
3. ★备份+异地、绑哈希探针授权——一切运行时结论前置，当前 NO-GO；决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。
4. hashtree 全六复算结果（执行中）——未出结果前维持 2/8。
5. Mesa M0、DDIC/选供、触摸实际固件、电池供应商/标定、NFC 型号、ADSP 固件清单、ACDB 选套/AW PID、dropbear S-C pin/T5——维持 §11.3 并补 S-C。

> V8 判定不变：三道门（候选 KMI+protected、★备份+异地、绑哈希探针授权）均未跨；任一子系统不得宣称已在 onyx Linux 上可用。

## 14. V9 现行口径（2026-12-24 约 12:18 Asia/Shanghai，并行 HT 追加）

> 本节为 append-only 现行口径，承接 §13 V8，取代 §13 中与下述增量冲突的表述；历史正文不改写。主机侧离线样本/合成/逻辑判据，未碰设备。**onyx 本机 Linux 功能验证仍为零**；L0 冻结、探针 NO-GO、UNVERIFIED 禁刷不变，工具/登记/逻辑层完成度不折算门禁进度。V8 后无实质增量，增量仅为看板回填、报告/简报 V10、一致性 V9、索引补收与研究包再滚动/登记同步。

### 14.1 全局门禁（本节时点实查）

- **候选侧仍无结果**：`artifacts/kmi-candidate-2026-12-24/` 约 12:18 CST 实查仍为空（0 项），无 stock/fragment symvers 与 protected/unprotected 两表；KMI 验收标准与签名三选一未决维持 §8.1/§9.1/§10.1/§11.1/§13.1，不得预称 CRC 通过、不得默认签名路线。
- **供给仍未闭包（R-070）**：`firmware/vendor-odm-manifest.tsv` 实查仍不存在。vendor/odm 音频清单定版（§14.2）不替代全量 manifest，369 token 需求与供给求交仍未完成；WiFi/蓝牙/ADSP/触摸/GPU 等供给判定维持 §8/§9/§10/§11/§13。
- **hashtree 执行中、仍记 2/8**：真实六分区复算进行中（`firmware/scratch-hashtree/super.img` 约 12:18 CST 实查 8,269,383,168 B 仍增长、未出结果），部分文件不得作对账输入；仅全六 `PASS_STATIC_ONLY` 才记 8/8，FEC 未证不变。
- **回归口径定版（带时点）**：全套静态回归 GR 约 12:13–12:14 CST 实跑 80 pass / 0 fail / 9 skip、相对链接 1070 条 0 断裂，9 SKIP 不得折入 PASS；证据哈希约 12:16–12:17 CST 漂移至 53/2/1 后登记同步复跑 55/0/1，登记漂移可复发（R-072 不关闭，一致性 V9 无新冲突见 [CONSISTENCY_V9_2026-12-24.md](docs/audit/CONSISTENCY_V9_2026-12-24.md)）。研究包 HG 版 316 条目登记已同步，指针以登记处现行口径为准。合成/逻辑 PASS 只证解析/登记/逻辑，不证任一子系统运行时可用。

### 14.2 逐子系统 V9 增量（未列项维持 §8.2 / §9.2 / §10.2 / §11.2 / §13.2）

| 子系统 | V9 增量与现行判定 | 首发 |
|---|---|---|
| 音频 | vendor/odm 音频清单定版承 §10.2/§11.2/§13.2（370 行、odm Fluence 双套 ACDB 选套未知、vendor 参考 SKU 禁混用、`aw882xx_acf.bin`/`sipa.bin` 定版、AW PID 未知、AW+SIA 双功放同路径协同、ADSP 固件本体不在 vendor/odm 故 H-PD-2 仍 BLOCKED，见 [VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）。G-A1 清单部分关闭，G-A 未过前禁止播放实验、无声交付不变。 | L0/L1 OUT（静默）/ L2 |
| USB/SSH（L0 通道） | dropbear EQ-2/EQ-3 逻辑面关闭至 `SMOKE_LOGIC_ONLY` 承 §12 HB / §13.2（[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)：S-A 全矩阵 + S-B chroot 真登录，SMK-10 BLOCKED，临时钥删除）；非 `SMOKE_PASS_T5`，S-C pin aarch64 身份、busybox 形态、pin 件 NSS、UDC/角色链与设备 gadget 通道仍未关闭，空钥 fail-closed 不变。x86_64 逻辑 PASS 不证明 onyx Linux USB/SSH 可用。 | L0 IN（gadget+SSH，待探针） |
| 电源/热/充电 | 阈值登记分类承 §9.2/§10.2/§11.2/§13.2（锚点 3350 mV、JEITA 48/55 °C；45/50 °C、3450/3600 mV 占位；`batt_therm` 1860 为主、125 °C `charger_therm` 禁混用、`charge_full` 禁标定）；登记≠标定，G-C2/G-C3 未过，12 区占位 trip 纯 Linux 无自动保护不变。 | 遥测+守护 L0 IN；其余 L2 |
| DT 透传（全驱动前提） | reserved/thermal 离线判据机检化承 §9.1/§10.2/§11.2/§13.2，合并固定保留约 664.3 MiB、87 热区离线口径不变；运行时 merge、属性保留、池落点仍未证，DT 发布失败 fail-closed、禁静态 DTB 兜底不变。 | L0 前提 |

### 14.3 未解清单 V9（取代 §13.3 排序，实质不变）

1. 候选 symvers（stock+fragment）+ protected/unprotected 交集 + 签名三选一——候选目录现为空。
2. vendor/odm 全量供给 manifest 与 369 token 求交——音频清单已定版但不替代全量，R-070 未满足。
3. ★备份+异地、绑哈希探针授权——一切运行时结论前置，当前 NO-GO；决策队列五步不变，②★备份+异地为当前唯一需用户拍板项。
4. hashtree 全六复算结果（执行中）——未出结果前维持 2/8。
5. Mesa M0、DDIC/选供、触摸实际固件、电池供应商/标定、NFC 型号、ADSP 固件清单、ACDB 选套/AW PID、dropbear S-C pin/T5——维持 §13.3。

> V9 判定不变：三道门（候选 KMI+protected、★备份+异地、绑哈希探针授权）均未跨；任一子系统不得宣称已在 onyx Linux 上可用。

## 15. 并行 ID：全量 vendor/odm manifest 回填（append-only，约 12:19 CST）

> 本节为追加当前口径，不改写 §14 及上方历史；与 §14.1/§14.3「manifest 仍不存在」冲突时以本节为准。主机侧登记 only，未碰设备/ADB/Fastboot，未刷写/分区/GPT/切槽/重锁。

- 全量 `firmware/vendor-odm-manifest.tsv` 已落盘（GI，约 12:19 CST 本线复算）：719,991 B、6,196 行（表头+6,195 条），SHA256 `ee15659fce080285d6e5772231dcba29b0cd1641f8138d7b8f165c73c132e3ae`；`vendor_a` 4,033 条（file 3,505/dir 225/symlink 303）、`odm_a` 2,162 条（file 1,990/dir 160/symlink 12），合计 file 5,495/dir 385/symlink 315。汇总 `firmware/vendor-odm-manifest.json` SHA256 `425bd94091adf1779b1ef6fd4fb72719eada001aa169d2c855531c5a3bd6b7bf`，专题 [VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md) SHA256 `ca88f073b2615e2515341c380458a4f0c7bf42da5e7a0bce16a45599efc05db3`。音频子清单 370/370 命中且 size+哈希一致、被全量覆盖；跨源同路径 file 18 个、14 个哈希不一致，取舍须逐项登记、禁止默认 odm 覆盖。抽查在表：`gen80600_gmu.bin`、`aw882xx_acf.bin`、`sipa.bin`、wcn7750 ini；不在 vendor/odm 表内：`bd_o10u.elf`、`ornbtfw10.mbn`/`ornnv10.bin`、任何 `hmt*`（`bt_firmware/` 空目录），供给应在独立镜像/persist，不得宣称 MISSING。
- 逐子系统影响仅为供给清单层：GPU GMU、音频 AW/SIA、WiFi ini 的路径级存在性已入全量表；WiFi board、蓝牙 orne、ADSP 本体仍不在 vendor/odm 表内，相关子系统供给判定维持未闭包，L0 冻结与各子系统首发分级不变，不得据 manifest 宣称任一驱动已在 onyx Linux 可用。
- **manifest 存在 ≠ 供给闭包，R-070 不关闭**：369 token 需求求交分类、NON-HLOS/BTFM/MODEM-FW/dspso 独立镜像成员清单、`.mdt` 分段枚举、反向表、AW PID/面板双供/bd 区域三处分叉定版均未做；供给存在 ≠ 运行时加载成功。候选目录本线实查仍空（0 项），无 symvers/protected 两表，不预称 KMI、签名三选一不得默认；hashtree 执行中仍记 2/8，仅全六 `PASS_STATIC_ONLY` 记 8/8，FEC 未验；dropbear 仍上限 `SMOKE_LOGIC_ONLY`。三道未跨之门不变，②★备份+异地仍为当前唯一需用户拍板项；探针 NO-GO、UNVERIFIED 禁止刷写、R-001 纪律不变。本节不授权任何设备动作；并行追加将致证据登记漂移（R-072 不关闭），须集成批同批同步，manifest 是否入研究包由集成线定版（专有内容未转录、未打包分发）。

## 16. V10 现行口径（并行 IG，2026-12-24 约 12:20 CST，append-only）

> 本节承接 §15 manifest 回填与 §14 V9，取代冲突表述；历史不改写。主机侧登记 only，未碰设备。**onyx Linux 功能验证仍为零**；L0 冻结、探针 NO-GO、UNVERIFIED 禁刷不变。依据 [STAGE_REPORT_V11_2026-12-24.md](docs/STAGE_REPORT_V11_2026-12-24.md)、[BRIEFING_V11_2026-12-24.md](docs/BRIEFING_V11_2026-12-24.md)、[CONSISTENCY_V10_2026-12-24.md](docs/audit/CONSISTENCY_V10_2026-12-24.md)。

- **候选仍无结果**：约 12:20 CST 实查候选目录仍空（0 项），无 symvers/protected 两表，不预称 KMI，签名三选一不得默认。
- **供给清单本体关闭、闭包未关闭**：全量 manifest 已落盘（719,991 B、6,195 条、`ee15659f…e3ae`，§15），GPU GMU/音频 AW/SIA/WiFi ini 路径级存在性入表；369 token 求交、独立镜像成员、`.mdt`、反向表未做，**R-070 不关闭**，各子系统供给判定与首发分级不变，不得据 manifest 宣称驱动可用。
- **hashtree 仍 2/8**：执行中（scratch super.img 约 12:20 CST 实查 9,708,922,368 B 仍增长），仅全六 `PASS_STATIC_ONLY` 记 8/8，FEC 未验。
- **计数带时点**：回归 GR 80/0/9、HN 79/1/9（唯一 FAIL 登记漂移，链接 1229/0），证据哈希 52/3/1，R-072 不关闭；研究包 HX 版 324 条目 / `468ad3e5…e98` 原子落盘、登记待同步，指针以登记处为准。
- 未解排序更新：① 候选 symvers+protected+签名三选一；② 369 token 对账+独立镜像清单（manifest 本体已落盘）；③ ★备份+异地、绑哈希探针授权（②为当前唯一需用户拍板项）；④ hashtree 全六结果；⑤ Mesa M0/DDIC/触摸固件/电池标定/NFC/ADSP/ACDB/AW PID/dropbear T5 维持 §14.3。三道门均未跨，任一子系统不得宣称已在 onyx Linux 可用。本节不授权任何设备动作。
## 17. V11 现行口径（并行 IU，2026-12-24 约 12:23 CST，append-only）

> 本节承接 §16 V10 与 §15 manifest 回填，取代冲突表述；历史不改写。主机侧登记 only，未碰设备。**onyx Linux 功能验证仍为零**；L0 冻结、探针 NO-GO、UNVERIFIED 禁刷不变。依据 [STAGE_REPORT_V13_2026-12-24.md](docs/STAGE_REPORT_V13_2026-12-24.md)、[BRIEFING_V13_2026-12-24.md](docs/BRIEFING_V13_2026-12-24.md)、[CONSISTENCY_V11_2026-12-24.md](docs/audit/CONSISTENCY_V11_2026-12-24.md)、[FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)。

- **候选仍无结果**：约 12:23 CST 实查候选目录仍空（0 项），无 symvers/protected 两表，不预称 KMI，签名三选一不得默认。
- **对账完成、闭包未关闭**：369 token 六类闭合（SUPPLIED 23 / AMBIG 0 / MISSING 323 / TEMPLATE-INST 10 / PERSIST-ONLY 2 / OUT-OF-SCOPE 11），onyx 子集 SUPPLIED 11 / PERSIST-ONLY 1 / MISSING 37，反向表未命中 302 件。GPU GMU、触摸双供 fw/mp+THP ini、AW acf、SIA sipa、aw8697 haptic、WCNSS cfg 路径级供给入表；WiFi board/ath、远程处理器 mdt、蓝牙 orne 预期独立镜像（不得宣称真缺失），aw882xx PID monitor 八件 vendor/odm 全无（扬声器保护 L1/L2 阻塞、L0 静默不受影响）。独立镜像清单/重跑求交/`.mdt` 枚举未做，**R-070 不关闭**，各子系统供给判定与首发分级不变，不得据对账宣称驱动可用。
- **hashtree 仍 2/8**：scratch super.img 约 12:23 CST 实查 10,196,658,420 B 短时大小稳定，但未见全六结果登记，仅全六 `PASS_STATIC_ONLY` 记 8/8，FEC 未验。
- **计数带时点**：回归 IE 约 12:21–12:22 CST 实跑 80/0/9（链接 1298/0，证据哈希 55/0/1 同步窗口，R-072 不关闭）；研究包 HX 版 324 条目 / `468ad3e5…e98` 登记已同步，指针以登记处为准。
- 未解排序更新：① 候选 symvers+protected+签名三选一；② 独立镜像成员清单+重跑求交+`.mdt` 枚举（vendor/odm 对账已完成）；③ ★备份+异地、绑哈希探针授权（②为当前唯一需用户拍板项）；④ hashtree 全六结果；⑤ Mesa M0/DDIC/触摸固件/电池标定/NFC/ADSP/ACDB/AW PID（含 monitor 供给源）/dropbear T5 维持 §16。三道门均未跨，任一子系统不得宣称已在 onyx Linux 可用。本节不授权任何设备动作。

## 17. 并行 IV：369 token 对账回填（append-only，约 12:23 CST）

> 本节承接 §15/§16，取代其中「369 token 求交/反向表未做」表述；历史不改写。依据 [FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)（IC）。主机侧登记 only，未碰设备。**onyx Linux 功能验证仍为零**；L0 冻结、探针 NO-GO、UNVERIFIED 禁刷不变。

- **对账结果（限 vendor/odm）**：369 token 六类闭合——`SUPPLIED` 23 / `SUPPLIED-AMBIG` 0 / `MISSING` 323 / `TEMPLATE-INST` 10 / `PERSIST-ONLY` 2 / `OUT-OF-SCOPE` 11；判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，**R-070 不关闭**。`MISSING` 只表示 vendor/odm 内无同名，不得宣称包内不存在；供给存在 ≠ 运行时加载，各子系统首发分级不变。
- **逐子系统供给判定更新**：GPU `gen80600_gmu.bin` 已供给（他代 GPU 57 token 为残留、另 12 件他代供给禁止误入最小闭包）；触摸双供 fw/mp+THP ini 六件已供给（通用名 `novatek_ts_*` 无供给）；音频 `aw882xx_acf.bin`/`sipa.bin` 已供给，但 **aw882xx PID monitor 八件全无（新发现）**，扬声器保护 L1/L2 阻塞、L0 静默不受影响，ADSP 本体仍不在 vendor/odm、H-PD-2 仍 BLOCKED；WiFi onyx 13 件+蓝牙 orne 2 件预期独立镜像（`hmt*` 全无、禁用不变）；远程处理器 12 件预期 NON-HLOS/dspso，vendor/odm 内 `.mdt` 仅相机/EVA 集；振动 RTP 编号候选 53 不升级供给、映射未证。反向表未命中 302 件（编号 RTP 195、CAMERA_ICP 分段 80、EVA/VPU 19 等）只登记存在性。
- **未解排序更新**：① 候选 symvers+protected+签名三选一（候选目录仍空）；② 独立镜像成员清单+重跑求交、`.mdt` 枚举、PID monitor 供给源（对账本体已完成）；③ ★备份+异地、绑哈希探针授权（②为当前唯一需用户拍板项）；④ hashtree 全六结果（仍 2/8）；⑤ Mesa M0/DDIC/ACDB 选套/AW PID/dropbear T5 维持 §14.3。三道门均未跨，任一子系统不得宣称已在 onyx Linux 可用。本节不授权任何设备动作；登记漂移须集成批同步（R-072 不关闭）。

## 18. V12 现行口径（并行 JJ，2026-12-24 约 12:25 CST，append-only）

> 本节承接 §17 两节（V11 现行口径与 IV 对账回填），取代冲突表述；历史不改写。主机侧登记 only，未碰设备。**onyx Linux 功能验证仍为零**；L0 冻结、探针 NO-GO、UNVERIFIED 禁刷不变。依据 [STAGE_REPORT_V15_2026-12-24.md](docs/STAGE_REPORT_V15_2026-12-24.md)、[BRIEFING_V15_2026-12-24.md](docs/BRIEFING_V15_2026-12-24.md)、[CONSISTENCY_V13_2026-12-24.md](docs/audit/CONSISTENCY_V13_2026-12-24.md)、[FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)。

- **候选仍无结果**：约 12:25 CST 实查候选目录仍空（0 项），无 symvers/protected 两表，不预称 KMI，签名三选一不得默认。
- **对账完成、闭包未关闭**：口径维持 `INTERSECTION_DONE_SUPPLY_UNCLOSED`（六类 23/0/323/10/2/11，onyx 子集 11/1/37，反向表未命中 302 件），V11 后无逐子系统供给判定变化；WiFi board/ath、远程处理器 mdt、蓝牙 orne 预期独立镜像（不得宣称真缺失），aw882xx PID monitor 八件 vendor/odm 全无（扬声器保护 L1/L2 阻塞、L0 静默不受影响）。独立镜像清单/重跑求交/`.mdt` 枚举未做，**R-070 不关闭**，各子系统首发分级不变，不得据对账宣称驱动可用。
- **hashtree 仍 2/8**：scratch super.img 约 12:25 CST 实查 10,196,658,420 B，未见全六结果登记，仅全六 `PASS_STATIC_ONLY` 记 8/8，FEC 未验。
- **计数带时点**：回归 IE 约 12:21–12:22 CST 实跑 80/0/9（链接 1298/0），证据哈希约 12:25 CST 复跑 55/0/1 同步窗口（R-072 不关闭）；研究包 IO 版 329 条目 / `2940ef89…f85` 登记已同步，指针以登记处为准。
- 未解排序不变：① 候选 symvers+protected+签名三选一；② 独立镜像成员清单+重跑求交+`.mdt` 枚举；③ ★备份+异地、绑哈希探针授权（②为当前唯一需用户拍板项）；④ hashtree 全六结果；⑤ Mesa M0/DDIC/触摸固件/电池标定/NFC/ADSP/ACDB/AW PID（含 monitor 供给源）/dropbear T5 维持 §17。三道门均未跨，任一子系统不得宣称已在 onyx Linux 可用。本节不授权任何设备动作；登记漂移须集成批同步（R-072 不关闭）。

### 7.5 WiFi/蓝牙固件清单（并行线 J，2026-12-24 追加）
- 详见 [docs/hardware/WIFI_BT_FIRMWARE_2026-12-24.md](docs/hardware/WIFI_BT_FIRMWARE_2026-12-24.md)：固件不在 vendor，WLAN 在 modem 分区 `image/wcn7750/`（106 文件，含 `bd_o10u*.elf` 板文件与 `regdb_xiaomi.bin`），BT 在 bluetooth 分区（orn*10 与 hmt*20 并存，hmt 为 WCN7850/Hamilton 禁用，版本串实证）；MAC 为 persist 只读 `wlan/wlan_mac.bin`。§3.5/3.6「固件清单待核对」关闭，功能验证仍为零。

## 19. 并行 LZ：aw882xx monitor 供给改判回填（append-only，2026-12-24）

> 本节承接 §17/§18 与 §7.5，取代其中「aw882xx PID monitor
> 八件全无/供给源未明、扬声器保护 L1/L2 阻塞」表述；历史
> 不改写。依据
> [docs/hardware/AW882XX_ACF_TYPE_A_2026-12-24.md](docs/hardware/AW882XX_ACF_TYPE_A_2026-12-24.md)
> （KO）与
> [docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md)
> §7（LZ 改判）。主机侧登记 only，未碰设备。**onyx Linux
> 功能验证仍为零**；L0 冻结（音频 OUT、静默）、探针 NO-GO、
> UNVERIFIED 禁刷不变。

- **音频子系统供给判定更新**：`aw882xx_acf.bin`/`sipa.bin`
  已供给不变；aw882xx PID monitor 八 token 改判
  **`SUPPLIED-EMBEDDED`**——供给为 ACF 内嵌 type-0xa monitor
  条目 2 条（每颗 smart PA 一组 168 B，样本静态实证，
  10/10 CRC-8 匹配），非独立 `pid_*_monitor.bin` 文件
  （六源全无事实不变，八 token 为家族超集、不按 PID 取一）。
  扬声器保护「保护表来源未定版」子项关闭；**L1/L2 整体
  不关闭**：`hal_monitor` 下 HAL 触发/覆盖行为、PID 定版、
  保护参数适配、运行时保护生效均未证，ACDB/ADSP 等其余
  音频阻塞维持 §17/§18。
- **对账计数现行口径**：369 类分布 `SUPPLIED` 48 /
  `AMBIG` 2 / `EMBEDDED` 8 / `MISSING` 288 / `TEMPLATE-INST`
  10 / `PERSIST-ONLY` 2 / `OUT-OF-SCOPE` 11；onyx 子集
  27/2/1/8/11。**R-070 不关闭**（子集 MISSING 11、RTP
  映射、AMBIG/bd/面板分叉、mdt 完整性、`/lib/firmware`
  布局等未决维持）；供给存在 ≠ 运行时加载，各子系统首发
  分级不变，不得据改判宣称音频可用。本节不授权任何设备
  动作；登记漂移须集成批同步（R-072 不关闭）。

## 20. V13 现行口径（并行 MP，2026-12-24 约 12:48 CST，append-only）

> 本节承接 §18/§19，取代冲突表述；历史不改写。主机侧登记 only，未碰设备。**onyx Linux 功能验证仍为零**；L0 冻结、探针 NO-GO、UNVERIFIED 禁刷不变。依据 [STAGE_REPORT_V21_2026-12-24.md](docs/STAGE_REPORT_V21_2026-12-24.md)、[BRIEFING_V21_2026-12-24.md](docs/BRIEFING_V21_2026-12-24.md)、[CONSISTENCY_V19_2026-12-24.md](docs/audit/CONSISTENCY_V19_2026-12-24.md)、[FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md)。

- **候选仍无结果**：约 12:48 CST 实查候选目录仍空（0 项），无 symvers/protected 两表，不预称 KMI，签名三选一不得默认。
- **供给推进、闭包未关闭**：369×六源合并求交 `SUPPLIED` 48 / `AMBIG` 2（`bdwlan.elf`/`phy_ucode.elf` 取 wcn7750、kiwi 禁用）/ `EMBEDDED` 8（§19）/ `MISSING` 288，onyx 子集 27/2/1/8/11；WiFi 供给在 NON-HLOS `image/wcn7750/`（bd 选择为 hwid 注入、CN 期望 `bd_o10u.elf` 为推断），蓝牙 orn*10 在 BTFM、hmt*20 禁用样本实证，btqca orn 草案电压轨 TODO 未填不得构建启用；远程 mdt 分段已枚举、完整性未判。**R-070 6/7 仍未满足**，各子系统首发分级不变，不得据供给宣称驱动可用。
- **hashtree 8/8**：真实六分区+回归两分区 `PASS_STATIC_ONLY`，G-D5 hashtree 部分关闭；FEC 未验、包内 CRC/MD5 另一半未关，只证样本内部自洽。
- **主线草案**：CPU/PSCI/GIC 样本定版、DT 无 OPP 表、EPSS 同构（clocks id TODO，不得抄 SM8650）；未编译，功能验证为零。
- **计数带时点**：回归 KT 约 12:40–12:41 CST 实跑 87/0/10（链接 1632/0），证据哈希 MC 约 12:45 CST 57/0/1（R-072 不关闭）；研究包 LS 版 402 条目 / `8aef23df…d73` 登记已同步，指针以登记处为准。
- 未解排序更新：① 候选 symvers+protected+签名三选一；② mdt 完整性+子集 MISSING 11+RTP 映射+`/lib/firmware` 布局；③ ★备份+异地、绑哈希探针授权（②为当前唯一需用户拍板项）；④ FEC/包内清单（G-D5 另一半）；⑤ Mesa M0/DDIC/触摸固件/电池标定/NFC/ADSP/ACDB/dropbear T5 维持 §18。三道门均未跨，任一子系统不得宣称已在 onyx Linux 可用。本节不授权任何设备动作；登记漂移须集成批同步（R-072 不关闭）。

## 21. V14 现行口径（并行 NI，2026-12-24 约 13:02 CST，append-only）

> 本节承接 §20 V13，取代冲突表述；历史不改写。主机侧登记 only，未碰设备。**onyx Linux 功能验证仍为零**；L0 冻结、探针 NO-GO、UNVERIFIED 禁刷不变。依据 [STAGE_REPORT_V23_2026-12-24.md](docs/STAGE_REPORT_V23_2026-12-24.md)、[BRIEFING_V23_2026-12-24.md](docs/BRIEFING_V23_2026-12-24.md)、[CONSISTENCY_V20_2026-12-24.md](docs/audit/CONSISTENCY_V20_2026-12-24.md)、[MDT_COMPLETENESS_LQ_2026-12-24.md](docs/hardware/MDT_COMPLETENESS_LQ_2026-12-24.md)、[QEMU_AARCH64_SMOKE_MX_2026-12-24.md](docs/nixos/QEMU_AARCH64_SMOKE_MX_2026-12-24.md)、[DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md](docs/nixos/DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md)。

- **候选仍无结果**：约 13:02 CST 实查候选目录仍空（0 项），无 symvers/protected 两表，不预称 KMI，签名三选一不得默认。
- **供给推进、闭包未关闭**：369×六源合并求交维持 `SUPPLIED` 48 / `AMBIG` 2（取 wcn7750、kiwi 禁用）/ `EMBEDDED` 8（§19）/ `MISSING` 288，onyx 子集 27/2/1/8/11；LQ mdt 完整性判定在表七集（adsp/cdsp/modem/wpss/三 `_dtb`）分段完整、跳号为空段，`wcnss/slpi/spss1t` 三集零供给未决（不宣称真缺失），分段完整 ≠ PAS/加载/拉起证明。WiFi/蓝牙供给与 bd 选择、btqca orn 草案电压轨 TODO 维持 §20，LR 电压轨审计结论以其原文/集成回填为准、本节不预称。**R-070 6/7 仍未满足**，各子系统首发分级不变，不得据供给宣称驱动可用。
- **登录链（L0 USB gadget+SSH 资产面）**：MU 静态 busybox applet 15/15、MX qemu 目标件冒烟全过（`ip` 地址回读、ash 默认 PATH 目标件实证）、ND 裁定 `SMOKE_PASS_T5`；qemu-user 为宿主内核语义，不证 UDC/gadget/ACK 内核/NSS，T5≠stage1 SSH 就绪，真实钥源/T4/A5 未关闭。MV 打包器默认 require 关闭无钥残余；MR `lsm=` 净效果禁用 SELinux 待拍板，vendor 模块反应未知。
- **hashtree 8/8**：样本内部 `PASS_STATIC_ONLY`，G-D5 hashtree 部分关闭维持；FEC 未验、包内 CRC/MD5 另一半未关，只证样本内部自洽。
- **主线草案**：CPU/PSCI/GIC 样本定版、DT 无 OPP 表、EPSS 同构（clocks id TODO，不得抄 SM8650）；未编译，功能验证为零。
- **计数带时点**：回归 LV/MS 约 12:52–12:56 CST 实跑 99/0/14，证据哈希 NC 约 13:00 CST 57/0/1（R-072 不关闭）；研究包 MZ 版 429 条目 / 11,576,456 B / `272fd0cc…d8` 本节复算一致、登记已同步，指针以登记处为准。
- 未解排序更新：① 候选 symvers+protected+签名三选一；② 子集 MISSING 11+RTP 映射+`/lib/firmware` 布局；③ ★备份+异地、绑哈希探针授权（②为当前唯一需用户拍板主项）；④ FEC/包内清单（G-D5 另一半）；⑤ Mesa M0/DDIC/触摸固件/电池标定/NFC/ADSP/ACDB/LSM 待拍板维持 §20（dropbear T5 已裁定通过、移出未解，真实钥源仍用户动作）。三道门均未跨，任一子系统不得宣称已在 onyx Linux 可用。本节不授权任何设备动作；登记漂移须集成批同步（R-072 不关闭）。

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

## 2026-12-24 并行 NU：蓝牙八轨/振动阴性/回归口径回填（append-only，约 13:51 CST）

> 本节为追加当前口径，不改写上方历史；与上方
> 「btqca orn 草案电压轨 TODO 未填」「LR 结论不预称」
> 及回归 99/0/14 表述冲突时以本节为准。主机侧登记
> only，未碰设备。依据一致性 V22 V22-05/V22-06：
> [CONSISTENCY_V22_2026-12-24.md](docs/audit/CONSISTENCY_V22_2026-12-24.md)。

- **蓝牙八轨实测填表（LR/NL，取代「电压轨 TODO
  未填」口径）**：LR 在同版本样本 dtbo `fragment@64`
  的 `bt_tuna`（`compatible="qcom,wcn7750-bt"`，与
  草案拟新增一致）实证八轨 supply/config，第九轨
  `bt-vdd-asd` 无 supply、btpower 缺失容忍；
  aon/rfacmn/dig 共用 S3B，轨集与上游 6750/7850
  实测不同、禁止整表照抄。NL 据此把 btqca 草案
  `qca_soc_data_wcn7750` 由空表填为八轨
  （`num_vregs=8`），binding 同步新增
  `vddrfa1/vddrfa2/vddipa2p2-supply` 三属性；
  checker `PASS_STATIC_ONLY`、自测 9/9。依据
  [BT_VREG_DT_LR_2026-12-24.md](docs/hardware/BT_VREG_DT_LR_2026-12-24.md)、
  [btqca-wcn7750-orn.md](patches-draft/btqca-wcn7750-orn.md)。
- **蓝牙边界不变**：八轨 `load_uA` 暂记下游
  btpower/DT 值 **0**，非上游 RPMh 模式投票，
  `TODO(onyx/NL)` 保留并**阻塞构建启用**，不得发明
  6750 类投票值；`regulator_set_load(0)` 行为、
  retention/fmd 关断对应、`bt_rf_clk1`≠susclk、
  UART oper speed/BD 地址仍未定。草案**未应用、
  未构建**，hmt20 禁用不变，蓝牙仍 L2/OUT，
  不得宣称蓝牙可用；U1 本机逐字节等同未证。
- **振动 XML 阴性（LB）**：样本 vendor 两份
  Haptics XML 全文（含注释）无任何文件名、
  `_RTP`/`.bin`/`firmware` 命中均为 0，无
  effect_id→文件名表；其为 Qualcomm 参数化波形
  合成 + 能力策略配置，KW 体量推断被证伪，
  拼名者不在 XML 层（KN 三选一全部存活）。
  KD 156/168 维持 `RENAMED-CANDIDATE` 不升级，
  **R-070 6/7 仍未满足**，振动 L2/OUT 不变。
  依据 [HAPTICS_XML_LB_2026-12-24.md](docs/hardware/HAPTICS_XML_LB_2026-12-24.md)。
- **回归口径（NG/NS，取代 99/0/14）**：NG 第八批
  接线后 NS 于 2026-12-24 13:08:37–13:10:03 CST
  实跑 **103 pass / 0 fail / 16 skip**（total 119，
  rc=0），相对链接 **1979 条 0 断裂**，证据哈希
  60/0/1（SKIP-LARGE 不折入 PASS）。依据
  [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md)。
  计数为时点量、引用须带时点，R-072 不关闭；
  静态/合成 PASS 非构建/启动/KMI/恢复/真机验证。
- 本节不判定候选 KMI/签名三选一（不得默认），
  不改变三道门与决策队列口径；②★备份整镜像 +
  异地快照仍为唯一需用户拍板主项（同卷研究包
  不满足异地）。探针 **NO-GO**、全部产物
  UNVERIFIED 禁止刷写不变；本节不授权任何设备
  动作，本次追加致证据登记漂移、R-072 不关闭。

## 2026-12-25 今晨口径回填（V23 修复，append-only）

FAIL-5 已用官方 clang r510928 清零（3905/3905、kmi-check 6344/6344）；探针 UKI v3（89 件供应商闭包）静态 ACCEPT；★A 集 7/7 整镜像采集+异地 Drive 加密快照完成，残余 B 集内容与 userdata 核心集（中继停滞，等 WiFi/USB）；L1 WiFi 推荐基线 75 件、显示/触控 93 件、音频 63 件、btqca .ko 静态通过；NixOS minimal 断言 2→0、全构建等 aarch64 builder。三门：①KMI CRC 闭合残余签名定版+运行时 ②★残余 B 集+userdata ③探针绑哈希授权未给。探针 NO-GO，UNVERIFIED 禁刷；本节取代此前「候选目录仍空/★为唯一待拍板」口径，历史正文保留不改。驱动面：WiFi icnss2 路径、显示/触控、音频、蓝牙 btqca 结论见各专门文档与双索引。
