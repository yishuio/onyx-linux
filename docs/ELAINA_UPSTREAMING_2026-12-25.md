# 伊蕾娜补线结论落盘：Snapdragon 新 SoC 上游化流程与维护者期望（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何 patch。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）补线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断/判断项已标注。伊蕾娜只核查、未提交任何东西。

## 1. 上游化形态：按子系统拆分并行，非单一大 series

- SM8735 上游化不会是单一大 series，而是按子系统拆分并行：DTS、GCC/RPMh/TCSR clocks、TLMM pinctrl、interconnect、power domains、SCM/PDC/SMMU、UFS/USB/PHY、GPU/显示分别审阅合入。
- SM8750 正是这个节奏：2024-10 多条 series 同期推进，显示/GPU 到 2025-04 仍在 v5/24 patch。相邻代先例仅说明流程形态，不得推断 SM8735 的合入时间表。
- 查不到维护者对 SM8735 的表态或时间表（未查到≠不存在）。

## 2. bindings 先行与 compatible 纪律

- bindings 必须独立成 patch 并排在实现之前，DTS compatible 须先在 binding 记录。
- 不应复用 `qcom,sm8750-*` compatible 冒充 SM8735；硬件真兼容也要以 SM8735 compatible + 经认可的 fallback 表达，并说明依据。与本地纪律一致：不得仅凭 SoC 相同认定驱动兼容、不机械移植他机 DT。

## 3. 最大门槛：可审查硬件依据与建模完整性

- 每个子系统都要有可审查硬件依据；downstream 直接搬运通常在 compatible、属性建模、commit 拆分、测试证据上被要求重做。
- 「能在手机启动」不是充分证据；维护者还关心 suspend/resume、runtime PM、IOMMU、reserved-memory 等建模。
- 本地现状对照：SM8735/Tuna 无主线平台支持（伊蕾娜首轮核查，标推断）、Adreno 825 条目已进 Mesa main 未进 26.3；本地 ACK/GKI + vendor 模块闭包路线与上游化是两条并行长线，上游化结论不改变 L0 冻结与探针设计。

## 4. 现实预期

- 即使 Qualcomm 官方参与，SM8750 也非一次合入，外设上游化延续数年。
- SM8735 宜先做可审查最小基础平台，GPU/display/UFS/USB 再分批（伊蕾娜判断）。
- 上游预备顺序不变（U2 onyx.toml 先行，逐项批准才发送）；本结论不构成任何上游提交授权。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 上游化形态 | 按子系统拆分并行 series，非单一大 series | 转达 |
| SM8750 节奏 | 2024-10 多 series 同期，显示/GPU 2025-04 仍 v5 | 转达；仅流程先例 |
| bindings | 独立 patch 先行，compatible 先记录 | 转达 |
| compatible 纪律 | 不复用 sm8750-* 冒充，真兼容用 SM8735 compatible+认可 fallback | 与本地纪律一致 |
| 最大门槛 | 可审查硬件依据；downstream 搬运多被要求重做 | 转达 |
| 测试证据 | 能启动不充分，须 suspend/PM/IOMMU/reserved-memory 建模 | 转达 |
| 时间表 | 查不到维护者对 SM8735 表态 | 未查到≠不存在 |
| 建议路径 | 先最小基础平台，GPU/display/UFS/USB 分批 | 伊蕾娜判断 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜其余补线（显示/触控主线现状、UFS/USB 主线现状、音频/WiFi/蓝牙主线现状）回传后另行落盘核对；本文档待下批批量记账入包。
