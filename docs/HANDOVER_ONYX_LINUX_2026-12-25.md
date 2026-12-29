# ONYX-LINUX 技术交接文档（2026-12-25）

> 用途：供后续其他开发环境 / AI Agent 直接接手维护。
> 范围：仅整理 2026-12-25 晚间为止已存在的项目资料与研究成果；
> 未执行任何设备操作，未修改系统、分区或启动配置。
> 未知信息统一标记 `UNKNOWN`。本文不含探针执行步骤命令；
> 探针未执行，全部产物 **UNVERIFIED、禁止刷写**，探针状态 **NO-GO**
> （指未完成上机验证前不得宣称可刷/已启动，不等于项目终止）。

## 0. 证据等级约定（接手者必读）

全文按以下等级标注，引用时不得升级：

| 标记 | 含义 |
|---|---|
| 【真机实测】 | 在本机（国行 onyx）上只读采集/验证得到 |
| 【用户确认】 | 用户本人陈述，未经独立仪器验证 |
| 【样本级】 | 同版本官方 Fastboot 包 / 离线样本分析，≠本机逐字节等价 |
| 【静态】 | 源码/二进制静态分析、哈希与结构验收，无运行时证据 |
| 【合成】 | 合成测试/演练（脚本自测、dry-run），≠真机 |
| 【转达未复核】 | 伊蕾娜（连接对方的 Muse）公开核查结论转达，本地未独立复核原文 |
| 【推断】 | 由上述证据推导，未实测 |
| `UNKNOWN` | 现有资料未采集/未确认，不得猜测填充 |

纪律（项目既定，接手后继续适用）：

- 不把未经验证产物标为可刷写；不凭 SoC 相同认定驱动兼容；
  同 SoC / 相邻机型实证不得冒充 onyx 实机验证。
- 原始资料与历史报告不覆盖、不删除；冲突时保留原件并追加修正
  （各看板均为 append-only，尾节口径取代历史行）。
- 产物记录 SHA256；结论注明来源与证据等级；不伪造测试结果。
- 真机破坏性操作（刷写、写分区、GPT/槽位变更、重锁 Bootloader、
  改 AVB/verity、擦除数据）必须等用户针对那一步的明确授权，
  笼统批准不替代。只读采集经批准通道可做。
- 敏感明文（persist/modemst/userdata 等）不上传、不入研究包；
  专有固件本体不分发。
- 优先公开、免费资源；不默认使用收费 API/CI/构建服务。

---

## 一、项目背景

### 1.1 设备与平台

| 项 | 值 | 等级 |
|---|---|---|
| 设备 | Redmi Turbo 4 Pro（中国版） | 【真机实测】 |
| 型号 | `25053RT47C` | 【真机实测】 |
| 代号 | `onyx` | 【真机实测】 |
| SoC | Qualcomm SM8735 | 【真机实测】 |
| GPU | Adreno 825 | 【真机实测】 |
| RAM / 存储 | 16 GB / 512 GB（UFS） | 【真机实测】 |
| 屏幕 | OLED 1280×2772 | 【真机实测】 |
| 主板平台 | tuna base DT + onyx overlay 形态【样本级/转达】；本机主板料号 `UNKNOWN` | 见 §5.4 |
| 当前槽位 | `_a` | 【真机实测】 |

### 1.2 当前系统环境

| 项 | 值 | 等级 |
|---|---|---|
| 系统 | HyperOS 3 / Android 16（SDK 36），官方基础上的官改系统、仅小改 | 【真机实测】+【用户确认】 |
| 版本 | `OS3.0.303.0.WOLCNXM` | 【真机实测】 |
| fingerprint | `Redmi/onyx/onyx:16/BP2A.250605.031.A3/OS3.0.303.0.WOLCNXM:user/release-keys` | 【真机实测】 |
| system / vendor patch | 2026-03-01 / 2026-02-01 | 【真机实测】 |
| 内核 | 6.6.77 Android GKI（aarch64）；真实口径见 §4.2，属性/uname 被伪装 | 【真机实测】 |
| Bootloader | **实际已解锁** | 【用户确认】（2026-12-24） |
| Root | KSU（ksud 2.1.1，18 个模块） | 【真机实测】 |
| 隐藏 | SUSFS 伪装 `ro.boot.*`、AVB/Verified Boot 属性、uname、mounts | 【真机实测】 |

重要：因 SUSFS 伪装，**不得仅凭 `ro.boot.*`/AVB 属性判断锁状态**，
也不得为验证而重锁或关闭保护（风险 R-001）。

### 1.3 最终目标与技术路线

- 最终目标：NixOS ARM64 与 HyperOS 在同一台 onyx 上共存双系统，
  先达成可 SSH 登录的最小 NixOS，再逐步补齐日常可用性。
- 优先级（用户 2026-12-24 定）：**先证明 UEFI 启动路径可行性，
  再投入内核与 NixOS 开发。**
- 路线：Mu-Silicium / EDK2 UEFI（RAM-only 探针先行）→ 候选 ACK/GKI
  内核 + vendor 模块闭包（L0 最小集）→ NixOS minimal（USB gadget+SSH）
  → 分区化双系统（设计值 ESP 1 GiB + linux 64 GiB，未实施）
  → L1/L2 驱动与桌面。主线（mainline）迁移为长期双轨，见
  `MAINLINE_MIGRATION_ROADMAP.md`。
- 分级冻结：L0 IN = UFS、USB gadget+SSH、充电遥测/guard、按键、
  framebuffer、静音功放；L0 OUT = 触控、WiFi、蓝牙、音频、GPU
  硬件渲染、传感器、相机、基带、指纹、NFC、suspend、快充。
  L0 通过前不进 L1。
- 完成度口径（2026-12-25 17:34 向用户汇报）：主机侧准备约 75%；
  真机验证约 5%；到「能 SSH 登录的最小 NixOS」整体约 35%–40%；
  到「可日常使用的双系统」整体约 20%–25%。此为估算，非门禁结论。

### 1.4 三道门（当前状态总纲）

1. **KMI/签名门**：CRC 层闭合 + 签名 (a) 保留 protected 表已定版
   （2026-12-25 09:49 用户点选）；残余 CFI/运行时可加载未验，
   R-064 不得称全关闭。
2. **★备份门**：A 集 7/7 + 异地加密快照 + B 集加密上云 +
   恢复演练与 Drive 回读校验通过；残余仅 userdata 核心集
   （等 WiFi/USB）、口令 VM 单副本、手机 B 集明文待删、
   真机恢复零演练。恢复骨干仍未成立，不得承诺刷官方包即可恢复。
3. **探针门**：第一段（FD）已授权（2026-12-25 11:41，用户接受
   userdata 残余、仅第一段单次）、**尚未执行**；第二段（UKI）
   未授权，须绑 v4 哈希 + 附带 `panic=` 秒数。未执行前 NO-GO。

---

## 二、硬件信息需求（已知与待确认清单）

### 2.1 显示 / LCD ID / STRAP / 面板

- 面板已闭合【真机实测】：`panel_name=mdss_dsi_o10u_42_02_0a_dsc_vid`、
  `panel_id=1`、`panel_build_id=PC0`、`cell_id=<panel-cell-id>`。
  42 变体不得全型号硬编码；面板名含 `dsc_vid`，须按 DSC 路径核实。
- 选供机制已明【静态】：ABL cmdline
  `msm_drm.dsi_display0=<节点名>:<configX>`，找不到不回退。
- LCD ID 引脚：GPIO27/46【真机实测登记】；触控固件选名 tm/csot
  只看 GPIO27 电平，**电平尚未采集**，选份未定（禁止试错加载）。
- DDIC 型号：`UNKNOWN`；STRAP 组合完整表：`UNKNOWN`；
  DSC slice/TE/LTPO 细节：`UNKNOWN`（LTPO 1 Hz 未证实，
  疑 LTPS 离散档【转达未复核】，不得按 LTPO 设计）。
- 面板供应商（tm/csot 等）：`UNKNOWN`，转达中的供应商说法不采信。

### 2.2 电池 / 供电管理

- 电池型号 `O10U_7550mah_90w`，设计容量 7550 mAh【真机实测】；
  采集时满充容量 6479 mAh、循环 5 次、电量 74%（2026-12-24 快照，
  时变值不得代替当天复测）。
- 充电：90 W HyperCharge 为私有快充，mainline 无路径【转达未复核】；
  本地分级：遥测+guard L0 IN 待标定，suspend L2/G6 默认禁用，
  快充 L2 末单独评审、L0/L1 OUT，无线充电排除。
- 充电 IC 拓扑（vendor 侧 Xiaomi MCA + SC8581 + BQ27Z561 等）
  为样本/转达口径，本机装配逐项确认状态 `UNKNOWN`；
  battery-guard 服务草案已物化未接线、未标定拒绝武装。
- PMIC 形态【样本级】：`spmi@c42d000/pmk8550@0` 及 pon/vadc/
  temp-alarm/pwm/flash 子节点；SID/APID/EL1 可见性 `UNKNOWN`
  （APID 写错为整机崩溃级风险，DTS 子节点须分级）。

### 2.3 GPT / 分区表 / LUN 布局

- by-name 136 条、39 对 A/B【真机实测登记】。
- super 物理 11,811,160,064 B；LP metadata 声明 8,053,063,680 B
  （疑官改重打包）；尾部约 3.5 GiB **禁用**，不得计入 Linux
  可用空间，不得假定逐字节等价（R-004 未整体关闭）。
- userdata 514,026,614,784 B；采集时 /data 已用约 235 GiB、
  可用约 246.5 GiB（快照值）。
- **GPT 原始条目：`UNKNOWN`（未采集）**；UFS LUN 布局细节：
  `UNKNOWN`；多 LU 独立 GPT 为转达口径，本地未证。
- 分区方案仅设计：ESP 1 GiB + linux 64 GiB；实施门 PL-01..09
  无一整体满足（2026-12-25 复核），实施须单独 GPT 授权。
- A 集整镜像已备份（`_a`）：boot/vendor_boot 各 100,663,296 B、
  recovery 104,857,600 B、dtbo 25,165,824 B、init_boot 8,388,608 B、
  vbmeta/vbmeta_system 各 131,072 B，哈希见 §4.3。

### 2.4 Bootloader / AVB / 启动链

- Bootloader 已解锁【用户确认】；属性伪装见 §1.2。
- ABL 对 Mu 镜像的要求【静态】：`text_offset=0`、
  `image_size=shim+FD`、保留 x0、`kernel_compression=none`、
  boot header v4、`append_dtb=true`；FD base/size
  `0xA7100000/0x300000`。onyx.toml 现值 `gzip` 疑模板默认值
  【推断】，上游 U2 Issue 草稿就绪未发送。
- AVB：vbmeta/vbmeta_system 已备份；官方包 `anti_version=1`
  【样本级】；本机 ARB 索引 `UNKNOWN`；解锁后 anti-rollback
  仍生效【转达未复核】。永不混刷 CN `WOLCNXM` 与 POCO Global
  `WOLMIXM`；不重锁、不绕 ARB、不经第三方 recovery 降级。
- EFI 变量：RAM 仿真不落 uefivarstore【静态】；闭源 DXE 54 件，
  logfs 写面未排除，整机零写未证。F-3 自动执行
  `\EFI\BOOT\BOOTAA64.EFI`；F-4 FFU/Mass Storage 永不选。
- SiPolicy 探针期 A（介质纪律）定版；pstore 双 guard 定版；
  LSM A（bpf-only）定版。Secure Boot：Mu onyx 无可用 SB 构建
  【转达未复核】，不假设 SB；模块签名 (a) 与 SB PK/db 两套不混同。
- 运行时 FDT 846,401 B（哈希重算不一致未解）；静态 DTB
  483,524 B **不得当运行时 DT**。DT 唯一生产来源定版为固件
  `EFI_DTB_TABLE_GUID`，探针打包禁 `.dtb`/`.dtbauto` 段；
  转达的 UKI 内嵌 dtb 路线与本地定版冲突，不采信。

### 2.5 Device Tree / 设备节点 / 驱动

- 运行时 FDT 须含 dtbo 合并；符号闭包 ≠ DT 供应商闭包
  （L0 最大阻塞项，见 `docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md`）。
- 样本级已登记形态（节选）：`smem_region@81d00000` 2 MiB no-map、
  `pon_hlos@1300/pwrkey`、`vadc@9000`（`qcom,spmi-adc5-gen3`）、
  temp-alarm 基底 14 区 + dtbo 2 区、splash dtbo 注入
  `0xfc800000`+43 MiB、ramoops `0xa3500000`+4 MiB（console 2 +
  pmsg 2）、`qcom,aoss-qmp`、`tcsrcc-tuna`、时钟供应商
  gcc_tuna/dispcc_tuna/gpucc-tuna、qnoc-tuna/icc-rpmh、
  `qcom,cpufreq-epss` 四频率域、TSENS×4/39 区映射。
  以上均为【样本级】，本机逐项对账状态多为 `UNKNOWN`。
- tuna 命名登记在册；kera/sun 变体并存、关系未判别；
  「kera 非 tuna」说法已被转达方自行更正为 tuna base + onyx
  overlay，旧说法不得再引用。onyx-v-oss 未核未采用。
- 驱动闭包（均为【静态】，运行时零验证）：L0 89 件/9,534,904 B
  （全 vendor_boot 未签名，4,870 导入 CRC 0 mismatch，
  protected 交集 0）；WiFi 推荐基线 75 件/38,573,538 B；
  显示/触控 93 件；蓝牙候选自建绕开原厂 54 protected 面；
  音频 63 件；传感器/指纹/NFC 并集 42 件；相机 67 件；
  基带并集 77 件；GPU kgsl 88 件；电源 55 件。
- 固件供给 R-070 6/7 未满足：369 token 中 MISSING 288（现行
  口径），onyx 子集 MISSING 11；供给存在 ≠ 可打包/可加载。

### 2.6 CPU / GPU / Thermal / Power Management

- CPU 拓扑【样本级】：cpu-map 2+3+2+1、四频率域、
  capacity cpu0–6=1024 / cpu7=1157、prime 3.2064 GHz；
  能效系数 `UNKNOWN`，不得抄相邻 SoC 表。
- GPU：Adreno 825；Mesa pin 26.3.3 无 825 条目，overlay 草案
  已物化未接线，M0（A 最小适配 / B 等 release）未定版；
  `gen80600_gmu.bin` 本体在 vendor【样本级】；A825 firmware
  无公开可再分发来源【转达未复核】；OPP 数值 `UNKNOWN`。
- Thermal：vendor 骨架 64 zone、cooling-maps 87 条【样本级】；
  L0 只读遥测+guard、不改 trip；skin 策略 `UNKNOWN`。
- cpuidle：样本 OSI 层次与 suspend-param 原值已登记（U1 未证）；
  L0 深 idle 关闭、suspend 默认禁用。watchdog 归属 `UNKNOWN`
  （样本 `CONFIG_QCOM_WDT` 未设），回退不依赖 watchdog。

### 2.7 Wi-Fi / 蓝牙 / 音频 / 触摸 / 摄像头

- Wi-Fi：芯片 **WCN7750**【样本级定版】，icnss2 集成路径
  （非 cnss2/PCI，PCIe disabled）；固件在 NON-HLOS
  `image/wcn7750/`；固件五件未决、PAS/TZ 接受度 `UNKNOWN`；
  ath12k 无 7750 条目【转达未复核】。786x 推断不采信。
- 蓝牙：WCN7750（BTFM 版本串、`qcom,wcn7750-bt` 实测登记）；
  BTFM orn*10 供给已闭、hmt*20 禁用；btqca 草案编译/modpost/
  binding 全过【静态】，`load_uA=0` TODO 阻塞启用，未进主候选。
- 音频：拓扑定版 WCD9378 + 2×AW882xx + 2×SIA91xx【样本级】；
  WCD939x/WSA 节点 disabled 疑公共超集，不得认定有 WSA 功放；
  H-PD-2 BLOCKED（用户态 pd-mapper/adsprpcd 通路未通），音频 L2 OUT。
- 触摸：NT38771 SPI + Xiaomi THP，挂 QUPv3 SE4 且 SE4 为
  GPI-only，19.2 MHz、18×39 dtbo 证实【样本级】；主线无
  NT38771/THP 驱动；tm/csot 选份待 GPIO27 电平（§2.1）。
- 摄像头：主摄 IMX882、超广 OV08F、前摄 OV20B40 双供
  【样本级】；LYT-600 未证实不得立项；三颗无主线驱动；
  RAW 后置、可用相机排除。
- 其他：指纹 Goodix FOD + jiiov 双 HAL 供给面【样本级】、
  本机装配 `UNKNOWN`，排除不立项；NFC ST21NFC 字符设备与
  dtbo 节点 `qcom,sn-nci` 不匹配，后置；震动 AW8697/SIH6887
  双供、装配与通路 `UNKNOWN`（AW86927≠AW8697 不得混同）；
  传感器 odm config 64 件，H-PD-2 阻塞；基带 `rmtfs` 命中 0，
  只读枚举六门未满足，语音/IMS/紧急呼叫排除；
  双 Nano、无 eSIM【转达未复核】。

### 2.8 其他待确认

- GPIO27 电平（触控选份）、DDIC、STRAP 全表、GPT 原始条目、
  LUN 布局、ARB 索引、PMIC SID/APID、RTC 可读性与 offset 策略、
  alarm 所有权、SE 所有权全表（仅 SE4/SE11 两样本点）、
  eSE 占用、PAS ID/carveout 全表、SMMU SID/slice 全表、
  interconnect ID/links/BCM 全表、时钟 PLL 类型与 corner、
  pinctrl pin 数/功能表/保留清单、固件五件选份——均为 `UNKNOWN`，
  逐项获取计划见 §三。

---

## 三、资料获取计划（逐项）

说明：下表为计划登记，**本文不执行**。权限列：普通 = 无需 root；
Root = 需用户在手机上批准 `su`；Fastboot = 需进入 fastboot 模式
（涉及重启，须单独授权）。「写入」列指是否涉及设备写入——
本计划全部为只读获取，凡涉及写入的动作不在本表内、须另行授权。

| # | 需要什么 | 为什么 | 官方工具/系统接口 | 权限 | Root | Fastboot | 重启/写入 |
|---|---|---|---|---|---|---|---|
| 1 | GPIO27 电平 | 定触控固件 tm/csot 选份，禁止试错 | sysfs GPIO / debugfs 只读读取 | Root | 是 | 否 | 否/否 |
| 2 | GPT 原始条目 | 关 R-004、PL-02，分区设计前提 | 块设备只读快照后离线解析 | Root | 是 | 否 | 否/否 |
| 3 | UFS LUN 布局 | 根文件系统落点与多 LU 判断 | sysfs SCSI/UFS 节点只读枚举 | Root | 是 | 否 | 否/否 |
| 4 | 运行时 FDT（含 dtbo 合并）全量转储与哈希复算 | 解 846,401 B 哈希不一致；DT 供应商闭包 | `/sys/firmware/fdt` 只读 | Root | 是 | 否 | 否/否 |
| 5 | DDIC / STRAP 组合 | 面板驱动与 init 序列定版 | DT 节点 + 面板 sysfs 只读；不足则 `UNKNOWN` 保持 | Root | 是 | 否 | 否/否 |
| 6 | PMIC SID/APID、SPMI 子节点清单 | DTS 分级、防 APID 误写整机崩 | DT + sysfs SPMI 只读枚举 | Root | 是 | 否 | 否/否 |
| 7 | RTC 可读性、offset、alarm 所有权 | 双系统时间一致性 | `/dev/rtc*` 只读、DT 节点 | Root | 是 | 否 | 否/否 |
| 8 | SE 所有权表（QUPAC 侧可见面） | 触控/I2C 等 SE 分配，FIFO 兜底逐 SE 核 | DT + 内核日志只读；TZ 侧不可见部分保持 `UNKNOWN` | Root | 是 | 否 | 否/否 |
| 9 | 固件五件（WiFi 等）选份与供给清单对账 | R-070 关闭、L1 WiFi 前置 | 官方包离线清单 + 本机只读目录清单（不取本体分发） | 普通/Root | 部分 | 否 | 否/否 |
| 10 | userdata 核心集（约 4.89 GiB） | ★备份门最后一项 | WiFi 同局域网 rsync over SSH 或 USB 逐目录拉取（草案就绪，真执行须单独授权） | Root/用户操作 | 是 | 否 | 否/否（只读拉取） |
| 11 | 电池/充电遥测标定数据 | battery-guard 武装前置 G-C2/G-C3 | power_supply sysfs 只读采样 | 普通/Root | 部分 | 否 | 否/否 |
| 12 | Thermal zone 本机对账 | temp-alarm 14+2 区与 trip 核对 | thermal sysfs 只读 | 普通 | 否 | 否 | 否/否 |
| 13 | ARB 索引 / anti 版本本机值 | 恢复与降级风险判断 | 只读属性/分区元数据；属性被伪装时保持 `UNKNOWN` | Root | 是 | 否 | 否/否 |
| 14 | 探针运行时观测（x0、内存图、GOP、DT 合并） | UEFI 路径可行性唯一实证 | 已授权第一段/待授权第二段的观测设计（见执行包文档，本文不列步骤） | 用户现场 | 否 | 是 | 重启是/写入否（RAM-only 设计） |
| 15 | 上游仓库当日状态（Mu-Silicium HEAD、onyx.toml 现值） | U2 Issue 发送前复核 | 官方仓库公开页面/克隆只读 | 普通 | 否 | 否 | 否/否 |

注：第 14 项涉及重启与 fastboot 模式，授权状态见 §1.4/§4.4；
载荷或设备状态重大变化则既有授权作废、须重新确认。

---

## 四、已有工作状态

### 4.1 已完成（主机侧，证据等级如注）

- Mu-Silicium onyx FD 构建，静态验收 14/14【静态】；
  FD 3,145,728 B，img 3,645,440 B，SHA256
  `64ae5dd9e4b6534b102c2341e9fd39c931c194827670e9072d5d60fbaf931178`。
- KMI：官方 Android clang r510928 重建后 stock 与 fragment
  均 3905/3905、kmi-check 6344/6344 PASS【静态】；
  fragment layout-neutral。Baseline ACK r15
  `4a507830d8909940399dbc711cc4d0bf54f4069b`。
- 候选 Image（36,125,184 B，CFI 配置与 stock 全同）与 UKI v4
  （40,804,352 B，SHA256 前缀 `c4c84aed…83f1b`，accept 17/17
  ACCEPT_STATIC_ONLY）；双钥 v5 为草案，不替换 v4 授权绑定。
- L0/L1/L2 各子系统模块闭包清单（§2.5）与多份复核文档。
- NixOS minimal 求值通过（断言 1534/失败 0）；stage2
  `lsm=bpf` 落地；Mesa 825 overlay 草案物化未接线；
  CI 本地 cron 化脚本与 SBOM（manifest 68 条）；
  回归 109 pass / 0 fail / 17 skip。
- 恢复演练 + Drive 回读校验通过（明文不落盘）【合成+实测哈希】；
  FD/UKI 内存布局 dry-run 无冲突性重叠【合成】；
  探针证据归档合成演练 23/23【合成】。
- 伊蕾娜分担结论落盘 144 份、汇总
  `docs/ELAINA_SUMMARY_2026-12-25.md` 3894 行
  【转达未复核，逐份带本地对照】；研究包 826 条目
  （13,873,841 B，SHA256 前缀 `85ec16db…7722`），
  解包逐字节校验 826/826。

### 4.2 已验证（真机/实测级，范围严格限定）

- 设备身份、版本、槽位、面板四元组、电池型号/容量：§1–§2 所注。
- Termux + Tailscale 用户态 SSH 通道只读登录验证
  （2026-12-25 06:43，`<termux-host>`，内核 6.6.77 aarch64）；
  通道不自启、依赖用户现有代理路线、sshd 不暴露公网。
- Windows 电脑接入：Tailscale 已连接、SSH 通道已验证通
  （2026-12-25 晚间）；探针第一段**未执行**，手机未进 fastboot。
- A 集 7/7 整镜像只读采集、MANIFEST 10/10；B 集五分区哈希
  对账（persist 活文件系统哈希变化属正常）；异地与 B 集加密件
  Drive 回读逐字节一致、均为私有未共享。
- 以上之外，UEFI/内核/NixOS 在真机上的运行时行为**零验证**。

### 4.3 备份现状（★）

- A 集：`backups/star-2026-12-25/`，7 分区整镜像 + MANIFEST。
- 异地快照：gpg AES256 加密件 112,903,075 B，SHA256 前缀
  `c4810f07…854c`，用户 Drive 私有，回读一致；未加密 tar 已删。
- B 集：加密件 17,030,865 B，SHA256 前缀 `a93832d2…5238`，
  Drive 私有 + VM 加密副本 `backups/bset-2026-12-25/`；
  明文未落 VM；手机明文文件夹保留待用户确认删除。
- 口令：异地与 B 集口令、备用私钥均仅存 VM 单副本，
  用户离线抄存未完成（风险项，本文不记录任何口令/私钥内容）。
- userdata 核心集约 4.89 GiB/6,329 文件未采集
  （中继传输停滞后主动终止，残件已删；等 WiFi/USB）。

### 4.4 待处理（按优先级）

1. 探针第一段执行（已授权单次、未执行；执行前现场预检，
   载荷/设备状态重大变化授权作废）。
2. userdata 核心集采集（WiFi/USB，单独授权真执行）。
3. 探针第二段授权（绑 UKI v4 哈希 + `panic=` 秒数）。
4. 口令/备用私钥离线抄存；删手机 B 集明文；双钥启用定版。
5. 待拍板 13 项五组，详见 `docs/PENDING_DECISIONS_2026-12-25.md`
   （aarch64 builder、Mesa M0、CI 公开边界、上游 U2 先行等；
   推荐不等于定版）。
6. aarch64 全构建（等 builder；本机无 binfmt、内存受限）。

### 4.5 未知（不得当作已完成）

- §2.8 所列全部 `UNKNOWN` 项；运行时 FDT 哈希不一致成因；
  UEFI 运行时 x0/RamManager/GOP/DT overlay 合并；
  闭源 DXE/logfs 写面；CFI 与模块运行时可加载性；
  恢复骨干成立与否（真机恢复零演练）；L0 及以上全部运行时行为。

---

## 五、技术研究资料

### 5.1 Project-Silicium

- 本地资料中以 Mu-Silicium 为实际工作树（§5.2）；
  Project-Silicium 本体与 onyx 的对应关系在现有落盘结论中
  无独立核查条目，状态记 `UNKNOWN`，接手时先查
  `RESEARCH_INDEX.md` / `EVIDENCE_INDEX.md` 指针再引用，
  不得凭名称推断兼容性。

### 5.2 Mu-Silicium

- 本地树 `research/Mu-Silicium/`，HEAD `96d84de`（浅克隆）；
  onyx 状态 **Inactive**，无可用 onyx UEFI release；
  Status 列 Poco F7（onyx）：Display/Internal Storage/Side
  Buttons/USB Device/Mass Storage ✅，Linux Boot/USB Host/
  USB PD/Windows ❌【转达未复核，与本地登记一致】；
  国行覆盖未确认。
- 公开未找到 onyx Issue/PR 与 Linux boot 失败官方原因
  （查不到 ≠ 不存在）；2026-11-21「Add USB Host support for
  onyx」Actions 片段作者/合并状态未验证，不得宣称已支持。
- 贡献规范【转达未复核】：无 CONTRIBUTING.md，BSD-2-Clause；
  PR 正文 Changes/Reason/Checklist；强制 DCO 未找到证据；
  review 主要 Robotix22；新设备可未测但须明说，
  宣称 Linux Boot 变化需实测证据。
- 本地工作：FD 构建 + OnyxDtPublishDxe 骨架 + SEC HOB 集成
  （`edk2/`），静态验收 14/14，运行时零验证。
  ABL 镜像要求见 §2.4；onyx.toml `kernel_compression="gzip"`
  与 ABL 期望的矛盾为 U2 Issue 主题，草稿
  `docs/UPSTREAM_U2_ONYX_TOML_ISSUE_DRAFT_2026-12-25.md` 未发送。

### 5.3 Device-Binaries/onyx

- 现有落盘结论中无该仓库的独立核查条目，内容、版本与
  许可状态记 `UNKNOWN`。本地专有固件样本在 `firmware/`
  （约 11 G，专有、不得分发、不入研究包本体）；
  引用任何外部 Device-Binaries 内容前须先核来源、版本、
  哈希与许可，并记录入档。

### 5.4 sunUEFI

- 现有资料中 sun 仅作为命名变体出现（tuna/kera/sun 并存、
  关系未判别；转达称 onyx auto-platform 为 sun、
  `sun_gki_defconfig`，本地未核）。sunUEFI 本体的仓库、
  版本、与 onyx 的适配状态记 `UNKNOWN`，不得与 Mu-Silicium
  结论互相替代。

### 5.5 POCO F7 与 Redmi Turbo 4 Pro 差异

- 两者同代号 `onyx`、同 SM8735 平台【转达未复核】；
  Mu-Silicium Status 以 Poco F7 名义列 onyx，国行
  `25053RT47C` 覆盖未确认。
- 固件包不可混用：国行 `WOLCNXM` 与 POCO Global `WOLMIXM`
  永不混刷；官方样本为国行
  `onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz`
  （10,781,814,919 B，`anti_version=1`）【样本级】。
- 规格差异线索【转达未复核】：屏幕亮度等参数两版本口径不同
  （POCO 700/1700 与中国版 800/1800 不混）；双 Nano、无 eSIM
  两版本一致（转达）。其余硬件逐项差异（面板变体、触控选供、
  射频/天线、充电规格）本地未逐项核，记 `UNKNOWN`，
  不得默认等同、不得套用对方 DT/固件。

### 5.6 已知兼容性问题与技术风险

- 风险登记编号至 R-072（`RISK_REGISTER.md` 本文件唯一编号
  22 个，不得称登记 72 条）；R-064 签名残余、R-067 SiPolicy
  （探针期 A 定版）、R-069 pstore（双 guard 定版）、
  R-070 固件供给、R-071 dropbear 残余、R-072 索引漂移
  结构未关闭（指针层已关闭）。
- 最高残余集合：DT/FDT 交接、UDC/角色/ADSP 链、RamManager
  踩踏、签名第二道门、槽位重试消耗、恢复骨干未成立。
- 所有权类风险【转达未复核+本地对照】：EL1 stage-2 映射、
  SMP2P 单写者、SPMI APID/SID 静默失效、SDAM 跨 OS 共享状态、
  reserved-memory 漏节点当 RAM 使用、assign_mem 与 reusable
  CMA 冲突——均为 bring-up 前置，未定版前不默认接管。
- mainline 现状【转达未复核】：SM8735/onyx 无 mainline/pmOS/
  mobile-nixos 支持记录；框架普遍成熟，瓶颈在每代专属数据、
  firmware 再分发与 TZ/Gunyah/PMIC 所有权；用户态普遍非瓶颈，
  墙在驱动/固件/suspend/中文 OSK。
- 第三方系统/recovery 可能性（用户 2026-12-24 提出）：
  官方 Fastboot 包为恢复骨干，第三方 recovery 仅辅助；
  刷机前备份门；A/B 槽位与 Linux/UEFI 冲突须复核；
  Linux 划区须在刷第三方前定版。

---

## 六、交接输出

### 6.1 项目概览

ONYX-LINUX：Redmi Turbo 4 Pro（onyx/SM8735）上 NixOS ARM64
与 HyperOS 共存。主机侧准备约 75%、真机验证约 5%（估算口径
§1.3）；三道门见 §1.4；探针未执行、NO-GO、产物 UNVERIFIED
禁刷；恢复骨干未成立。关键路径：探针第一段 → userdata
核心集 → 探针第二段 → L0 最小系统 → 分区双系统。

### 6.2 设备信息表

见 §1.1、§1.2、§2 各表。接手后引用设备数据须带证据等级；
`UNKNOWN` 项不得以相邻机型/同 SoC 数据填充。

### 6.3 硬件资料清单（索引）

- 面板/触控：`docs/hardware/PANEL_IDENTITY_2026-12-24.md`、
  `DTBO_PANEL_TOUCH_2026-12-24.md`、
  `TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md`
- 电源/充电：`docs/hardware/POWER_PREP_2026-12-25.md`、
  `BATTERY_GUARD_*`、`AUDIO_CHARGING_*`
- 存储/分区：`docs/hardware/SUPER_METADATA_2026-12-24.md`、
  `SUPER_CAUSE_2026-12-24.md`、`UFS_OFFLINE_2026-12-24.md`、
  `docs/recovery/DUAL_BOOT_PARTITION_LAYOUT.md`、
  `PARTITION_PL_GATES_RECHECK_2026-12-25.md`
- 启动链：`docs/boot-chain/`（FD 构建、DT/ACPI 设计、变量后端、
  内存 dry-run、探针授权/预检/主机接入/证据归档等）
- 内核/KMI：`docs/kernel/`（fragment、L0 闭包、签名、UKI v4/v5）
- 驱动闭包：`DRIVER_MATRIX.md`、`docs/hardware/*_PREP_2026-12-25.md`
- NixOS：`nixos/`、`docs/nixos/`
- 恢复/备份：`RECOVERY_STATUS.md`、`docs/recovery/`
- 伊蕾娜结论：`docs/ELAINA_*_2026-12-25.md`（144 份）+
  `docs/ELAINA_SUMMARY_2026-12-25.md`（3894 行）

### 6.4 仓库及文件路径（本地工作树 `workspace/onyx-linux/`）

| 路径 | 内容 |
|---|---|
| `PROJECT_STATUS.md` / `TASK_BOARD.md` | 状态与任务看板（append-only，读尾节） |
| `DECISION_LOG.md` | 定版决策（签名 (a)、LSM/SiPolicy/pstore 等） |
| `RISK_REGISTER.md` | 风险登记（编号至 R-072） |
| `ROADMAP.md` / `docs/ROADMAP.md` | S0–S8 路线（§19 为现行口径） |
| `MAINLINE_MIGRATION_ROADMAP.md` | 主线迁移双轨 |
| `DRIVER_MATRIX.md` / `BUILD_MATRIX.md` / `SBOM.md` | 驱动/构建矩阵与 SBOM |
| `EVIDENCE_INDEX.md` / `RESEARCH_INDEX.md` | 双索引（并集覆盖，勿称每份 docs 均入 EVIDENCE） |
| `RECOVERY_STATUS.md` / `CHANGELOG.md` | 恢复状态 / 变更日志 |
| `docs/PENDING_DECISIONS_2026-12-25.md` | 待拍板 13 项五组 |
| `docs/ELAINA_SUMMARY_2026-12-25.md` | 伊蕾娜 144 份结论汇总（转达未复核） |
| `artifacts/` | FD/UKI/闭包等产物（全部 UNVERIFIED） |
| `backups/` | ★A 集、B 集加密副本、研究包旧版副本、CI 日志 |
| `research/Mu-Silicium/` | Mu-Silicium 本地树（HEAD `96d84de`） |
| `research/ack-btqca/` | btqca 草案隔离 worktree |
| `edk2/` | OnyxDtPublishDxe、SecOnyxHandoff |
| `nixos/` | NixOS flake、hosts/onyx-minimal、overlays 草案 |
| `scripts/` | 静态检查/闭包/打包/演练脚本（回归入口见 CI 文档） |
| `firmware/` | 专有固件样本（约 11 G，不得分发） |
| `onyx-linux-research-2026-12-25.tar.gz` | 研究包（826 条目起，记账后滚动更新） |

外部官方来源（引用前复核当日状态）：Mu-Silicium 官方仓库
（Status 页 onyx Inactive）、Android clang r510928 官方预编译、
小米官方 Fastboot 包（国行同版本，见 §5.5 文件名）、
ACK r15 基线 commit（§4.1）。Project-Silicium /
Device-Binaries/onyx / sunUEFI 的官方地址与版本在现有资料中
未登记，记 `UNKNOWN`，接手后核实再补录，不得凭记忆填写。

### 6.5 已有研究结论（摘要，细节以专题为准）

- UEFI：FD 静态成立，运行时零验证；DT 唯一固件来源定版；
  变量 RAM 仿真、整机零写未证。
- 内核：KMI CRC 闭合（r510928），签名 (a) 定版，
  CFI/运行时未验；L0 闭包 89 件静态干净。
- 驱动：各子系统闭包静态齐备，供给 R-070 未满足，
  H-PD-2（ADSP 用户态链）为音频/传感器共同阻塞。
- NixOS：求值通、全构建等 aarch64 builder；Mesa 825 草案
  未接线、M0 未定。
- 备份：A/B 集加密上云 + 恢复演练 + 回读校验通过，
  userdata 核心集与口令抄存为残余。
- 公开侧【转达未复核】：onyx/SM8735 无现成 mainline 支持，
  vendor 闭包 + UEFI 探针路线不变，真机三步为唯一关键路径。

### 6.6 未解决问题

见 §2.8、§4.5 与 `docs/PENDING_DECISIONS_2026-12-25.md`。
核心三项：探针未执行（运行时全未知）、userdata 核心集未采、
恢复骨干未成立。

### 6.7 后续开发建议（不构成授权）

1. 先读尾节口径：`PROJECT_STATUS.md`、`TASK_BOARD.md` 尾部 +
   本文档 §1.4 三道门，再动任何文件；历史行与尾节冲突时以尾节为准。
2. 主机侧可继续：§三只读资料获取（逐项经用户批准通道）、
   builder 首验材料、Mesa M0 材料、上游 U2 发送前复核——
   均须按待拍板清单逐项确认，不默认实施。
3. 真机侧顺序不跳步：探针第一段 → userdata → 第二段；
   每步单独授权、绑哈希、证据当日归档；弱信号判 INCONCLUSIVE
   不重试；永不选 FFU/Mass Storage。
4. 记账纪律：新结论落盘 `docs/` 后批量回填五看板
   （PROJECT_STATUS/TASK_BOARD/CHANGELOG/EVIDENCE_INDEX/
   RESEARCH_INDEX，append-only），重打包研究包并跑回归
   （现行 109 pass / 0 fail / 17 skip），条目数与实际一致。
5. 不恢复无增量一致性刷版循环；一致性复核仅在有新结论时跑。
6. 伊蕾娜线结论回来后：核对、落盘（标转达未复核+本地对照）、
   记账、分享更新包，并补下一条同类公开研究线维持三线。

---

*本文由现有项目资料整理生成（2026-12-25），未执行设备操作。
与专题文档冲突时，以专题原文与看板尾节为准，并追加修正。*
