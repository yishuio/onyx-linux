# ONYX-LINUX 阶段报告 V20（2026-12-24 约 12:36 Asia/Shanghai，并行 LD）

> 承接 [阶段报告 V19](STAGE_REPORT_V19_2026-12-24.md)（约 12:28 CST）。
> 主机侧汇总 only：未连接/操作真实手机，未 ADB/Fastboot，
> 未刷写/写分区/改 GPT·槽位，未重锁，未改 AVB/verity，
> 未上传敏感数据，未改共享看板（本线唯一新增文件为本报告）。
> 所有 FD/img/内核产物 UNVERIFIED、禁止刷写；探针 NO-GO 不变。
> 计数/哈希引用均带时点，并行落盘可使登记再次漂移（R-072）；
> 研究包现行指针以 EVIDENCE_INDEX 最新登记为准。

## 0. 一页结论

- **路线与三道未跨之门不变**：Mu-Silicium/EDK2 UEFI
  （RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性
  fragment + 原厂 vendor modules → NixOS 最小系统（L0 冻结）
  → 独立 ESP+linux 双系统 → 桌面门序 G1..G6。未跨：
  ① 候选 symvers CRC + protected 交集；
  ② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。
  **V19 后有实质增量，但无一门禁跨越**（见 §1）。
- **关键路径仍无结果**：约 12:36 CST 本线实查
  `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项，
  无 symvers、无 protected/unprotected 两表），
  不得预称 KMI 通过，签名三选一不得默认。
- **hashtree 中间态（本线实查）**：
  `firmware/scratch-hashtree/checkpoint-full.json`
  （12:35:13 CST）`verdict=FAIL`，已列 4 分区
  （mi_ext/system_ext/system/odm）root 与 stored-tree
  均 match、回归 2 分区 PASS，但 product/vendor
  尚未入表、`fec_verified=false`；这是执行中
  checkpoint，不是全六结果，hashtree 仍记 **2/8**，
  不关闭 G-D5。仅全六分区 exit 0 `PASS_STATIC_ONLY`
  才记 8/8，禁用降级开关不变。
- **IW 独立镜像清单未落盘（本线实查）**：`firmware/`
  下仍只有 intersection 三件与 vendor-odm manifest，
  NON-HLOS/BTFM/MODEM-FW/dspso 四镜像成员清单 +
  重跑求交未出结果，**R-070 不关闭**。线 J 的
  WiFi/BT 两份 manifest 在 `artifacts/wifi-bt-2026-12-24/`
  不等于 IW 全量清单。

## 1. V19 后实质增量（主机侧，均未跨门）

- **RTP 映射（KD/KN/KW）**：168 个触觉 RTP token 中
  **156 有唯一编号候选**（逐字 50 + 大小写差 3 +
  归一化 snake→camel 103，无命中 12），编号 ≤192 与
  dtbo `effect_max=197` 互洽；53 件候选 49 HIGH /
  3 MEDIUM-HIGH / 1 MEDIUM。公开源无法定版编号拼名者
  （HAL 先例最强，驱动/`miev` 未排除），候选维持
  `RENAMED-CANDIDATE` 不升级 SUPPLIED。见
  [RTP_MAPPING](hardware/RTP_MAPPING_2026-12-24.md)、
  [RTP_NAMING_MECHANISM](hardware/RTP_NAMING_MECHANISM_2026-12-24.md)、
  [HAPTICS_MANIFEST_KW](hardware/HAPTICS_MANIFEST_KW_2026-12-24.md)。
- **aw882xx PID 供给（KE，ACF 待 KO）**：八件 monitor bin
  在 vendor/odm 改名供给已排除；驱动仅在用户空间写
  `monitor_update` 时请求、probe 不请求；monitor 数据
  可内嵌 ACF type-0xa 条目，onyx acf 是否含该条目
  待 KO 元数据解析。扬声器保护 L1/L2 仍阻塞，
  L0 静默不受影响。见
  [AW882XX_PID_MONITOR_SUPPLY](hardware/AW882XX_PID_MONITOR_SUPPLY_2026-12-24.md)。
- **WiFi/BT 供给实测（线 J）**：固件不在 vendor，
  在 `NON-HLOS.bin` 的 `image/wcn7750/`（106 文件，
  含 `bd_o10u.elf` 板文件，gl/in 禁混）与 `BTFM.bin`
  （67 文件，orn 全套；hmt 为 WCN7850/HAMILTON，
  禁用升级为样本实证）；`wlan_mac.bin`→persist 只读。
  Linux 镜像不能只打包 vendor；bd 选择机制、WPSS
  加载、蓝牙 UART/BD 地址未关闭。见
  [WIFI_BT_FIRMWARE](hardware/WIFI_BT_FIRMWARE_2026-12-24.md)。
- **EFI 变量后端（KH/KZ）**：标准 EDK2 变量服务在 onyx
  配置下为 **RAM 仿真**（64 KiB runtime pool、
  不落 `uefivarstore`、跨重启不保留），PCD/初始化/
  写入三方证据一致，构建 FD 哈希与候选一致；
  R-068 改述为残余=闭源厂商 DXE 旁路直写 + 真机
  未验证，残余中不变，**不得宣称零写入已证**。见
  [EFI_VARIABLE_BACKEND](boot-chain/EFI_VARIABLE_BACKEND_2026-12-24.md)。
- **pstore 取舍（KI/KZ，待拍板）**：默认推荐选 1 双保险
  `efi_pstore.pstore_disable=1 pstore.backend=ramoops`
  （fail-closed），ramoops 只有 console+pmsg、无 dmesg
  crash-record；推荐不等于拍板，未默认写 cmdline，
  扫描器 exact-token 收紧与 stage-1 证据面待补。见
  [PSTORE_EFI_VARS_DECISION](boot-chain/PSTORE_EFI_VARS_DECISION_2026-12-24.md)。
- **探针媒体负例（KP）**：`scan-probe-media.py` 修复
  尾随点/空格、8.3 短名、非规范拼写、manifest 篡改
  等 fail-open，自测 **98/98 PASS**；FatDxe 实际匹配
  语义仍未知，属纵深防御，P-05M 现场待勾选。见
  [PROBE_MEDIA_NEGATIVE_KP](boot-chain/PROBE_MEDIA_NEGATIVE_KP_2026-12-24.md)。
- **主线 CPU/PSCI/GIC（KS，及 KK/KR）**：样本 DTB 实测
  8 核拓扑闭合（4 簇 2+3+2+1）、PSCI `arm,psci-1.0`
  + smc、GICD/GICR/ITS 参数、timer 第 4 个 PPI 纠错
  为 12；DTS 草案审计 0 ERROR/11 WARN，KR 最小修正后
  9 WARN，本机无 dtc 未编译，不证明驱动兼容。见
  [CPU_PSCI_GIC_AUDIT_KS](kernel/mainline/CPU_PSCI_GIC_AUDIT_KS_2026-12-24.md)。
- **dropbear pin 流程（KF）**：路线 A 获取/校验 A0–A5
  定版，manifest 校验器自测 18/18；本机无 nix 为硬
  阻塞，pin 内版本未求值，证据上限仍
  `SMOKE_LOGIC_ONLY`，T5 不关闭。见
  [DROPBEAR_PIN_A](nixos/DROPBEAR_PIN_A_2026-12-24.md)。
- **备份合成演练（KM）**：★最小集 23 件合成演练
  **21/21 PASS**，缺项/篡改/错钥/裸 userdata 负例
  均正确 NO-GO；上限写死合成通过、真实门禁仍
  NO-GO，不证明真实备份存在。见
  [BACKUP_SYNTHETIC_DRILL](recovery/BACKUP_SYNTHETIC_DRILL_2026-12-24.md)。
- **登记层**：研究包滚动至 JY **347 条目** /
  11,305,289 B / SHA256 `5ba4e0bf…ff09`（本线实查
  大小一致，快照 12:28:10 CST，解包 347/347），
  KL 同步登记、KQ 索引补齐至 283 文件 0 未提及
  （12:33:33 CST 时点）；专有 firmware 仍排除
  （仅 5 元数据），同卷不满足异地门禁，快照后
  新文件不在包内。回归以线 J **80/0/9**、链接
  1547/0 为准；证据哈希 KL 窗口 **55/0/1**
  （唯一 SKIP 为 SKIP-LARGE），R-072 不关闭。

## 2. 执行中事项（未出结果，不得预称）

- **ACK 候选构建**：候选目录仍空。关闭标准不变：
  stock/fragment 两版 symvers 分别对 3905 必需集
  CRC 全等 + protected/unprotected 两表条数及与
  4189 unsigned + 351 降级 signed 导出交集入档
  （R-064 残余高）；TMPFS 两项 mismatch 时去项二分；
  失败/OOM/mismatch 如实报阻塞，不静默换基线。
- **hashtree 全六**：checkpoint 中间态见 §0；
  FEC 未验，部分文件不得作对账输入。
- **IW 独立镜像清单 + 重跑求交**、**KO ACF 条目
  元数据**、dropbear pin A0 求值（待 nix）、
  SiPolicy 补丁（未实施）、Mesa 825 M0 定版：
  均未出结果，相关风险不关闭。

## 3. 未跨之门与红线（不变）

- **官改/super**：7.5 GiB 声明域成因收窄为官改重建
  LP metadata，官方同版本样本基线维持；不证明
  逐字节等同 U1，3.5 GiB 尾部与声明域余量仍禁用
  （R-066），R-004 不整体关闭，OTA 单独评估
  （L-006 未关闭），「不必在意」不构成授权。
- **★备份/探针**：整镜像、GPT 快照、NV 加密异地、
  userdata 文件级、异地快照仍缺，采集包哈希、
  合成演练与同卷研究包均不替代；探针 P-01..P-22
  且 P-05M、SiPolicy/pstore 定版、当天复测时变项、
  风险接受、绑哈希单独授权仍缺，**NO-GO 不变**，
  R-001 属性伪装纪律不变。
- **恢复骨干仍未成立**：官方 Fastboot 包文件级就绪
  ≠ 恢复成立，设备 ARB/U1 未验，第三方 Recovery
  仅辅助。风险仍至少 **72 条**，最高残余集合不变，
  ②★备份+异地为当前唯一需用户拍板项。

## 4. 不得宣称清单（增补）

- 不得宣称：候选 KMI 已过、UEFI 已在真机执行、
  任一 Linux 驱动可用、恢复骨干已成立、
  RTP 156 候选等于供给闭包、aw PID 缺失等于故障
  或等于已供给、WiFi/BT manifest 等于可加载、
  KH 等于整机零写入已证、KI 推荐等于已拍板、
  媒体扫描 98/98 等于 P-05M 现场关闭、
  CPU/GIC 样本参数等于主线可启动、
  dropbear 流程定版等于 T5、备份合成演练等于
  ★备份完成、hashtree checkpoint 4 分区匹配
  等于 8/8、登记同步等于门禁跨越、
  generation 回滚恢复 Android。
- 等单独授权：★备份采集+异地、RAM-only 探针、
  第三方 ROM/REC 刷写、一切 GPT/分区/槽位/刷写实施。

## 5. 决策队列与下一步（顺序不变）

1. 候选构建结果 → symvers/protected 交集 → 签名三选一定版；
2. ★备份采集 + 异地快照授权（当前唯一需用户拍板项）；
3. RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore
   先行定版，当天复测时变项）；
4. 第三方 ROM/REC 刷写与 Linux 划区先后；
5. 存储布局/GPT 实施（最后，单独授权）。

主机侧可继续并行：候选结果集成、hashtree 收尾登记、
IW 清单与重跑求交、KO ACF 判定、nix 获取与
dropbear A0、索引/证据同步与研究包再滚动。
每步互不替代，本报告不授权任何设备动作。
