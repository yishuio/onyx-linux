# 伊蕾娜补线结论落盘：UFS PHY 与 host 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。UFS 为 L0 IN（vendor 闭包路线），本线讲 mainline 现状，不改分级、不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）UFS PHY/host 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 相邻平台框架现状

- 【已验证（转达）】SM8550/8650/8750 的 `phy-qcom-qmp-ufs` 初始化表 + `ufs-qcom` host + UFS core/UniPro/SCSI/runtime PM/ICE 框架成熟；SM8750 于 2025-03 进主线的是新寄存器布局表，不是改 compatible 能套。Pad 3 的 UFS DTS 真机补丁未合入。
- 本地对照：onyx L0 走 vendor 模块闭包而非 mainline——89 件闭包内含 `ufs_qcom.ko`、`phy-qcom-ufs.ko`、`phy-qcom-ufs-qmp-v4-niobe.ko`（PHY 须手加，DT compatible 变体），CRC/protected 双向 0、全 vendor_boot 未签名。样本 DT 形态：基底 `/soc/ufshc@1d84000` 为 status=disabled、靠 dtbo 启用，`phy-qcom-ufs-qmp-v4-niobe` 基底无节点、dtbo fragment@15（target `ufsphy_mem`）注入 `gcc_ufs_mem_phy_gdsc`；`qcom_ice` alias `qcom,inline-crypto-engine` 在基底在册。符号闭包 ≠ DT 供应商闭包，运行时 FDT 须含 dtbo 合并，加载/绑定运行时零验证。mainline 框架成熟度只作长期迁移参考，不改变 L0 vendor 路线。

## 2. QMP 初始化表逐 SoC

- 【已验证（转达）】QMP 表是静态寄存器序列、逐 SoC 一份：SM8750 表无条件 Rate B 会破坏 8550-HDK 的 Gear5 Rate A；SM8650 Gear4 缺 `PLL_CNTL` 单项即决定能否启动；Gear 相同 ≠ Rate 相同；三时钟错表都 timeout。
- 【查不到（转达）】SM8735 的 PHY/host compatible、初始化表、ICE、DTS 全部公开查不到。
- 本地对照：onyx vendor PHY 模块名为 qmp-v4-niobe 形态（样本级），但初始化表数值、Gear/Rate 档位、时钟配置本地未采集未转录，不得按 8650/8750 表预设或抄用；「表错即 timeout、单项决定启动」与本地「禁止试错选份」纪律同向。mainline 化时 SM8735 须自有表数据，这是每代专属数据瓶颈的又一例。

## 3. MCQ/LSDBS 与 ICE/HWKM

- 【已验证（转达）】MCQ/LSDBS：SM8550 为 legacy single-doorbell、无 MCQ，LSDBS 错报有 quirk；SM8750 称硬件已修但 mainline 未默认启用 MCQ——支持、启用、零售稳定须分开看。ICE/HWKM：8650-HDK 上 ICE 端到端跑通，HWKM 于 6.16 合入；TZ 不可用时有 v2 eviction 的 SCM 限制。
- 【推断（转达）】onyx ICE 分三阶段：不用 → 标准 key → HWKM，且不复用 HyperOS userdata 密钥。
- 本地对照：`qcom_ice` 样本在册只证明 vendor 形态存在，ICE 运行时行为、key 槽位、TZ/Gunyah 放行均未验；本地分区门 PL-05（FBE 未实测）仍开放，Linux 侧加密方案未定版。转达的「不复用 HyperOS userdata 密钥」与本地共存纪律一致（双系统密钥面不共享），三阶段顺序采纳为规划口径、未实施。MCQ 本地无任何登记，L0 vendor 路线不依赖 MCQ 结论。

## 4. retention 与 suspend

- 【已验证（转达）】SM8550/8650 无 PHY retention：CX collapse 后状态丢失、Hibern8 exit 失败，system suspend 须全 power down、resume 重初始化。
- 【推断（转达）】onyx UFS 4.0 不推复用 8650/8750 表，保守 Gear + legacy 先行；默认无 retention、全下电全 reinit。
- 本地对照：onyx suspend 本就 L2/G6 默认禁用，retention/Hibern8 行为本地未采集未验；转达的「全下电全 reinit」默认姿势与本地分级一致，suspend 立项时按此验收、不得预设 retention 可用。保守 Gear/legacy 先行采纳为 mainline 化规划口径，未实施。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 框架 | 8550/8650/8750 qmp-ufs 表+ufs-qcom host+core/ICE 成熟；8750 新寄存器布局表非改 compatible；Pad 3 DTS 未合入 | 转达已验证；本地 L0 为 vendor 闭包（ufs_qcom+qmp-v4-niobe PHY），ufshc 靠 dtbo 启用，运行时零验证 |
| QMP 表 | 静态序列逐 SoC，Rate B 破坏 Gear5 Rate A、缺 PLL_CNTL 决定启动、错表 timeout；SM8735 数据全查不到 | 转达已验证+查不到；本地表数值/Gear/Rate 未采集，不得抄 8650/8750 |
| MCQ/ICE | 8550 legacy 无 MCQ、8750 未默认启用；ICE 端到端有先例、HWKM 6.16、TZ 不可用有 SCM 限；onyx ICE 三阶段、不复用 HyperOS 密钥 | 转达已验证+推断；本地 qcom_ice 样本在册未验，PL-05 FBE 未实测，密钥不共享口径一致 |
| retention | 8550/8650 无 retention，suspend 全下电、resume 重初始化；onyx 保守 Gear legacy 先行 | 转达已验证+推断；本地 suspend 默认禁用，retention 未采集，按全下电验收 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补相机 CAMSS 一线，与蓝牙 hci_qca/WCN、触控维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
