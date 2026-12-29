# 伊蕾娜补线结论落盘：interconnect/NoC 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。interconnect 主线化不进 L0 分级（L0 走 vendor 闭包，`icc-rpmh`/`qnoc-tuna` 已在 89 件闭包内），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_INTERCONNECT_QUP_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）interconnect/NoC 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 681 条目版为基准核对；只核查、未提交任何东西。

## 1. RPMh NoC + BCM voter 三代共用、dynamic node IDs

- 【已验证（转达）】8550/8650/8750 均 RPMh NoC + BCM voter，icc-rpmh.c/bcm-voter.c 三代共用；6.19 起 interconnect dynamic node IDs，非 dynamic 路径 ID 须固定。
- 本地对照：与概览线「icc-rpmh+bcm-voter 框架成熟、每代一张拓扑表」一致，深查补共用文件与 dynamic ID 分界。本地 `qnoc-tuna`/`icc-rpmh` 样本级已知且在 L0 vendor 闭包内，但 SM8735 节点 ID/links 未采集，不得套三代任一 ID 表；dynamic ID 只登记，本地草案未定版、不得据此改 ID 写法。

## 2. BCM tag 与 WAKE/SLEEP 两套 TCS

- 【源码依据（转达）】BCM tag0=QCOM_ICC_TAG_ALWAYS 参与 sleep bucket；ACTIVE_ONLY（2026-12）只投 active，sleep BCM 清零；commit 走 rpmh_write_batch WAKE/SLEEP 两套 TCS。
- 本地对照：本地 suspend 默认禁用，sleep bucket/ACTIVE_ONLY 语义只登记、不实施；不得据此启用 suspend 或改投票标签。TCS 配置写错使 sleep/wake 投票失效的风险与 RPMh 概览线同向，本地 TCS 数值未采集。

## 3. sync_state 坑：boot floor 与 consumer 未齐零投票

- 【已验证（转达）】sync_state 坑：get_bw boot floor INT_MAX，provider sync 后清 floor；consumer 未齐就 sync 会零投票，GPU TCU/crypto 需 TAG_ALWAYS 保活（2026-12 v5 合入查不到）。
- 本地对照：与电源域深查「sync_state 前 corner clamp」同类时序坑，本地 consumer 清单与 boot floor 行为未采集、未实测；TAG_ALWAYS 保活与 v5 合入状态均为转达、未本地复核，不得写进草案当已支持。L0 vendor 闭包路线不依赖主线 sync_state 语义。

## 4. 拓扑规模与 LLCC/EBI 路径

- 【已验证（转达）】拓扑规模：8650 14 provider、8750 14 NoC/120 nodes（U-Boot 2026-12）；LLCC 经 gem_noc→SLAVE_LLCC→mc_virt→EBI，MDP 直连 EBI 防 underflow，CPU OPP 与 interconnect 表须同批。
- 本地对照：本地 qnoc-tuna/icc-rpmh 与 vendor `qcom-dcvs`/`dcvs_fp`、`llcc-qcom` 样本级在册，provider/node 数与 LLCC slice 表未采集，三代规模与路径数值不套 SM8735；CPU OPP 与 interconnect 同批只登记，本地 EPSS 四频率域与 capacity 样本级在册、OPP 数值未定版。显示不作探针判据，MDP underflow 路径不构成 L0 判据。

## 5. SM8735/tuna 拓扑表查不到

- 【查不到（转达）】SM8735/tuna NoC compatible/ID/links/BCM/LLCC slice 全表。
- 本地对照：与概览线「SM8735 拓扑全查不到、投错不报错」一致。本地样本级已知仅 `qnoc-tuna` provider 形态与闭包内模块，不得称 interconnect 完全未知，也不得据 provider 存在推断拓扑表已备；BCM/LLCC slice 未采集，suspend reset 类风险（SMMU 深查 ISLAND1 先例）只登记。

## 6. 推断：从 onyx-v-oss DTS 提取、分步验

- 【推断（转达）】onyx 从 onyx-v-oss DTS 提取 NoC/BCM/LLCC，binding/ID/provider 先行，aggre consumer、GEM/MMSS、CPU-LLCC-DDR OPP、suspend/resume 分步验。
- 本地对照：推断不采信为本地定版——onyx-v-oss 本地未核未采用，提取不构成实施授权；suspend/resume 分步验与本地 suspend 默认禁用冲突、只登记不实施。interconnect 主线化不立项、不阻塞真机三步，L0 vendor 闭包路线不变。

## 7. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 框架 | 三代 RPMh NoC+BCM voter，icc-rpmh.c/bcm-voter.c 共用；6.19 起 dynamic node IDs | 转达已验证；本地 qnoc-tuna 样本级、ID 未采集 |
| BCM tag/TCS | TAG_ALWAYS 进 sleep bucket，ACTIVE_ONLY 只投 active；WAKE/SLEEP 两套 TCS | 转达源码依据；本地 suspend 禁用只登记 |
| sync_state | boot floor INT_MAX、sync 后清 floor，consumer 未齐零投票，GPU TCU/crypto 需 TAG_ALWAYS | 转达已验证；本地未采集未实测、v5 合入查不到 |
| 拓扑/路径 | 8650 14 provider、8750 14 NoC/120 nodes；LLCC 经 gem_noc→SLAVE_LLCC→mc_virt→EBI | 转达已验证；本地规模/slice 未采集不套 |
| SM8735 数据 | tuna NoC compatible/ID/links/BCM/LLCC slice 全表查不到 | 转达查不到；本地仅 provider 形态样本级 |
| bring-up 推断 | onyx-v-oss 提取、binding/ID/provider 先行、分步验 | 转达推断；本地未核未采用、非实施授权 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 SCM/secure monitor 深查一线，与 QUP 深查、remoteproc 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
