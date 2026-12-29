# ONYX-LINUX 相机 / 基带首发排除论证更新（并行 AD）

- 日期：2026-12-24（Asia/Shanghai）
- 范围：主机侧文档论证。未接触设备，未执行 ADB/Fastboot，未刷写或写分区，未运行固件包内脚本，未修改共享看板。
- 结论：**维持既有决策——相机与调制解调器（基带）同时排除 L0 首发与 L1 桌面最小系统；L2 也不预承诺，须分别单独立项。** 本文件是排除理由、镜像边界、验收方法和再立项门禁的更新，不改变 [DECISION_LOG.md](../../DECISION_LOG.md) 与 [DRIVER_MATRIX.md](../../DRIVER_MATRIX.md) §7.3 的冻结口径；如需变更，仍须先记决策日志。
- 证据纪律：onyx 本机 Linux 功能验证仍为零。下文区分交接枚举、同版本官方样本离线清单、第三方同类平台结果、源码依据与未知；模块存在、节点存在或 CRC 匹配均不等于功能可用。

## 1. 为什么现在排除，而不是“顺手试一下”

首发目标不是复刻 HyperOS，而是先证明一条可恢复、可诊断、可安全长时运行的 Linux 路径：UFS、USB gadget/SSH、充电只读遥测与守护、按键、帧缓冲级显示（L0），随后才是 KMS/GPU/触摸/WiFi（L1）。相机和基带对这两层均**无入边阻塞**：排除它们不影响启动、调试、联网替代路径（USB 网络，L1 后 WiFi）或桌面最小验收。反过来，把它们塞进首发会同时引入闭源用户态、远程处理器、校准/NV 数据、隐私与射频合规问题，使失败归因从“启动链是否成立”膨胀为多个不可观测黑盒。

因此排除的判据不是“永远做不了”，而是四条同时成立：

1. **非必需**：L0/L1 验收不依赖拍照、移动数据、语音、短信或 IMS。
2. **关键层缺失**：两项都不是缺一个 `.ko`，而是缺可维护的 Linux 用户态与拓扑/校准知识。
3. **风险不对称**：误操作可能触及 persist/modemst、校准、SIM/身份信息、射频发射或相机隐私，收益却不推进首发关键路径。
4. **可延期且不堵路**：保留原厂分区与 DT 描述、不破坏 HyperOS 共存，未来仍可按 RAW 相机、基带数据连接等更小目标逐级立项。

## 2. 相机：排除论证

### 2.1 已知证据

- 交接枚举记录 7 个 camera ID、`camera`/`cameramsger` 模块、`/soc/qcom,cam-cpas@ac13000`、csiphy0..4、`qcom,csiphy-v2.2.1-o10u`、`qcom,camcc`、`qcom,cam-crm-v2`、`qcom,cvp@ab00000`，以及 `cam-req-mgr`/`cam_sync` 等 V4L 节点和 `CAMERA_ICP*.elf` 固件；但**各传感器型号、CSI 通道映射、ISP 拓扑、EEPROM/校准全部未知**。见 [DRIVER_FEASIBILITY_PHASE2.md](DRIVER_FEASIBILITY_PHASE2.md) §2.8。
- 同版本官方样本的离线模块清单进一步实证 vendor 侧存在 `camera.ko`（6,885,528 B）、`cameralog.ko`、`cameramsger.ko`；依赖边显示 `camera.ko` 还牵连 `mem_buf_dev`、`msm-mmrm`、`crm-v2`、`smmu_proxy_dlkm`、`smcinvoke_dlkm`、`synx-driver`、`mdt_loader`、`leds-qti-flash` 等。注意交接枚举曾记 `camera` 为 5,066,752 B，与样本清单大小不同；本文件只登记口径差异，不据此推断本机等同或功能。清单来源为项目内 `firmware/ko-manifest.tsv` 与 `artifacts/kmi-2026-12-24/depends-edges.tsv` 的只读核对。
- 同 SoC 的 yupei 第三方桌面明确把相机标为不可用，理由是需要 Qualcomm 闭源 camera 栈；sheng 的较好先例也只是前后摄 RAW10 抓取，libcamera、自动曝光和桌面相机应用未完成。见 [DRIVER_FEASIBILITY_PHASE2.md](DRIVER_FEASIBILITY_PHASE2.md) §2.8。这说明“厂商模块能加载”与“Linux 应用能拍照”之间隔着 HAL/ISP/3A 全栈。
- 主线侧 camss 资源只到既有 SoC 世代，无 SM8735 资源；即使补齐平台描述，主线路径通常先得到 RAW 抓取，3A/ISP 后处理仍需 libcamera 管线逐机调校。传感器型号未知时，连传感器驱动选型都无法开始。

### 2.2 真正的阻塞层

相机至少有五层，首发时一层都未闭合：

| 层 | 缺口 | 首发影响 |
|---|---|---|
| 传感器/模组 | 型号、I2C 地址、供电/时钟/reset、EEPROM、镜头/OIS、闪光灯拓扑未知 | 无法选驱动，误上电/误配置风险不可评估 |
| CSI/ISP 硬件 | csiphy 通道、CPAS/CRM/CVP、SMMU stream、ICP 固件加载顺序未实证 | 节点存在不证明能出帧 |
| 内核 ABI | vendor `camera.ko` 是下游私有栈；主线 camss 无 SM8735 资源 | 两条路线都不能直接交付 V4L2 相机 |
| 用户态管线 | camera HAL、CHI/ISP、3A、校准/tuning、libcamera pipeline 缺失 | 即使 RAW 出帧，也不等于可用相机 |
| 产品/隐私 | 权限指示、麦克风联动、应用兼容、功耗/热均未设计 | 不应以“能打开 /dev/video*”冒充功能完成 |

### 2.3 首发镜像边界

- 不把 camera HAL、ISP/3A 服务、相机应用或自动探测脚本纳入 L0/L1 验收；不以打开 V4L 节点、加载 `camera.ko` 或看到 subdev 枚举作为通过标准。
- 默认不主动启动相机远程处理/ICP 实验，不做传感器上电、EEPROM 读取或校准数据提取。此类动作即使“只读”，也须在未来相机立项时单独定义范围与回滚。
- 不删除、不改写原厂 camera 相关分区、DT 节点或固件；排除是 Linux 首发不使用，不是破坏 HyperOS 的相机能力。
- 若 vendor 模块闭包因共享依赖被动带入镜像，必须在模块清单中标注“仅依赖闭包、未启用相机功能”，且不得自动拉起相机服务。共享依赖（如 SMMU、时钟、flash LED）被其他子系统使用，不构成相机已支持的证据。

## 3. 基带：排除论证

### 3.1 已知证据

- 交接枚举记录 `/vendor/modem_firmware/image` 约 246 MiB（`modem.b00..b34`、`modem_dtb`、`modem_pr`、`modemr.jsn`），以及 modem/modemst1/modemst2/fsg/fsc 等分区；但**未枚举 onyx 的 modem 内核模块、rmnet/IPA 接口、QMI 服务、SIM/eSIM 形态或注册状态**，拓扑基本未知。见 [DRIVER_FEASIBILITY_PHASE2.md](DRIVER_FEASIBILITY_PHASE2.md) §2.12。
- 同版本官方样本清单补实了数据通路相关模块确实存在：`ipam.ko`（6,188,272 B）、`ipanetm.ko`、`rmnet_core.ko` 及 `rmnet_aps/ctl/mem/offload/perf/shs/wlan` 等，另有 `mhi*.ko`、`qrtr*.ko`、`qmi_helpers.ko`、`gsim.ko`。依赖边显示 `ipam` 牵连 `gsim`、`rmnet_mem`、`qmi_helpers`、`rproc_qcom_common`、`usb_f_gsi` 等，`rmnet_core` 牵连 `ipam` 与 QMI helpers。这只能证明样本中存在厂商数据通路组件，**不能证明 MPSS 能在 Linux 下安全启动、注册网络或传输数据**。
- yupei/sheng 均为平板，无 modem 实证；yupei 的 WiFi 方案甚至建立在“无 modem DMS”的前提上，不能迁移为 onyx 基带证据。他机 SM8750 厂商栈曾实现 LTE 数据与来电，但依赖 Android 二进制、TrustZone 服务和音频 DSP 图，且有 rmnet 操作 panic 记录；这证明的是高成本可能性，不是 onyx 路径。见 [DRIVER_FEASIBILITY_PHASE2.md](DRIVER_FEASIBILITY_PHASE2.md) §2.12。
- 主线有 remoteproc/PAS、QRTR、rmnet、IPA、QMI 等框架，但无 SM8735/tuna 的 MPSS 描述、IPA 配置、电源/时钟序列；ModemManager 的集成式 Qualcomm 路径长期未完成。语音还额外依赖 ADSP 音频路由与 IMS，复杂度高于数据连接。

### 3.2 真正的阻塞层

| 层 | 缺口 | 首发影响 |
|---|---|---|
| MPSS 启动 | remoteproc/PAS、固件认证、carveout、电源/时钟、崩溃恢复未实证 | 启动失败可能拖累共享服务，恢复路径未知 |
| NV/校准 | modemst/fsg/fsc/persist 的只读策略、rmtfs 行为、写回风险未闭合 | 误写可能损害 HyperOS 基带与校准，属高后果区 |
| 控制面 | QMI 服务清单、DMS/NAS/WDS/UIM、SIM/eSIM、运营商配置未知 | 无法定义注册、拨号、短信或 IMS 验收 |
| 数据面 | IPA/GSI/rmnet 接口、卸载、MTU、tethering 与 USB gadget 共存未实证 | 接口出现不等于可安全联网 |
| 语音/紧急呼叫 | q6voice/ADSP 路由、IMS、紧急呼叫与定位合规未立项 | 不得让用户误以为 Linux 首发可替代手机通话 |
| 射频/功耗 | 发射功率、SAR/区域配置、热与待机功耗未评估 | 未评审前不应主动让 modem 发射 |

### 3.3 首发镜像边界

- 不纳入 ModemManager、RIL/telephony、IMS、短信、拨号或移动数据验收；不承诺 SIM/eSIM、5G/LTE、语音、紧急呼叫或定位能力。
- 默认不主动启动 MPSS 做实验，不发送 QMI 控制请求，不尝试注册网络，不读取或记录 IMEI、IMSI、ICCID、电话号码等身份信息。未来若需枚举，只记录脱敏后的能力类别与计数。
- `persist`、`modemst1/2`、`fsg`、`fsc` 维持绝不写原则；备份场景也只允许经单独授权的加密保存与哈希报告，内容不外发、不入仓库。排除基带不等于可以清理、格式化或“重置”这些分区。
- QRTR/QMI 共享基础设施可能被 ADSP、传感器或 WLAN 使用；其存在或被动加载不等于基带启用。镜像说明须区分“共享 IPC 依赖”与“MPSS/移动网络功能”。
- USB gadget NCM/ACM 是首发调试网络，不依赖移动数据；WiFi 是 L1 联网目标。两者均不得被描述为基带已通。

## 4. 排除验收：证明“没做”且“没误伤”

L0/L1 验收应增加负向检查，避免 OUT 项以依赖闭包或服务自启形式悄悄进入：

1. **清单检查**：镜像模块/服务清单中，相机 HAL/ISP 服务、ModemManager/RIL/IMS 服务为缺席或明确禁用；被动带入的共享模块逐项标注用途。
2. **自启检查**：冷启动日志中无相机服务拉起、无 MPSS 主动启动实验、无 QMI 注册/拨号尝试；若固件或 ABL 阶段已有远程处理器状态，只记录观察，不据此宣称 Linux 基带可用。
3. **分区检查**：验收前后不写 persist/modemst/fsg/fsc 及 camera 校准相关数据；任何哈希对比只在已授权备份流程内进行，报告不含内容或身份信息。
4. **功能口径检查**：发布说明明确写“相机不可用、移动网络/通话不可用”，不使用“待驱动”“部分支持”等暗示已接近可用的措辞。
5. **隔离检查**：相机/基带缺席不阻塞 SSH、UFS、充电守护、显示、WiFi（L1）验收；若共享 ADSP/QRTR 故障影响这些项，按共享单点故障处理，不以启用相机/MPSS 作为 workaround。

## 5. 再立项门禁（未来，分别评估）

### 5.1 相机再立项

先分两个目标，不得混报：

- **RAW 抓取研究**：传感器型号与模组拓扑经只读证据确认；供电/时钟/reset 与 CSI 通道有来源；明确只追求单颗传感器 RAW 帧；有功耗/热与隐私指示方案；失败不写校准数据。
- **可用相机**：在 RAW 之上补齐 ISP/3A/libcamera pipeline、校准/tuning 来源与许可、自动曝光/对焦/白平衡、预览/拍照/录像应用验收。没有合法可用的 tuning/校准路径时，不得承诺完整相机。

### 5.2 基带再立项

同样分级：

- **只读枚举研究**：先补模块/接口/QMI 服务/SIM 形态的脱敏枚举，明确 rmtfs 与 NV 分区只读策略、MPSS 崩溃恢复和 HyperOS 回滚；不注册、不发射、不读身份信息。
- **移动数据**：MPSS 启动、控制面、IPA/rmnet 数据面、运营商配置、功耗/热、USB/WiFi 共存逐项实测；有明确的射频区域与合规评审。
- **语音/IMS/短信/紧急呼叫**：在数据面之后单独立项，含 ADSP 音频路由、IMS 栈、紧急呼叫与定位合规；未完成前，Linux 侧不得作为通话替代品宣传。

任一再立项都须先更新决策日志，并说明与 HyperOS 共存、备份门禁、隐私脱敏和失败回滚的关系。相机与基带彼此独立：其一取得进展，不自动解禁另一项。

## 6. 结论复述

- **相机**：传感器与校准未知、ISP/3A 闭源、主线无 SM8735 camss 资源、同类平台最佳先例仅 RAW；排除 L0/L1，未来先 RAW 研究、后可用相机评估。
- **基带**：样本模块存在但 MPSS 拓扑、NV 策略、QMI/SIM/IMS 与射频合规均未闭合；排除 L0/L1，未来先只读枚举、后数据、再语音/IMS。
- **首发价值**：排除两项保护了关键路径的可诊断性与 HyperOS 共存安全，且不阻塞 L0/L1。首发成功标准仍是可恢复的 Linux 最小系统，不是手机功能全集。
