# 伊蕾娜补线结论落盘：watchdog/hwspinlock 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。watchdog/hwspinlock 主线化不进 L0 分级（L0 走 vendor 闭包），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_WATCHDOG_2026-12-25.md`、`docs/ELAINA_HWSPINLOCK_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）watchdog/hwspinlock 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 692 条目版为基准核对；只核查、未提交任何东西。

## 1. 三代 Gunyah SMC-only；可用节点读 MMIO 致 external abort

- 【已验证（转达）】8550/8650/8750 Gunyah SMC-only watchdog，usable `qcom,kpss-wdt` 节点读 MMIO external abort 且抑制 SMC 注册；DT 先 `status=reserved`。
- 本地对照：与概览线「EL1+Gunyah 下 APSS watchdog 归 hypervisor、三代 SMC-only、可用节点首次 MMIO 读 external abort 且抑制 SMC 注册、reserved 让 qcom_scm 注册 SMC 版」同口径。本地样本 stock `CONFIG_QCOM_WDT` 未设、厂商轨 stage-1 无 KPSS 看门狗可喂/可 bite、L0 闭包未登记 watchdog 件、watchdog 状态本地未知已登记；reserved 标注属主线 DT 设计建议、本地未实施。探针回退不依赖 watchdog，第二段授权须附带 `panic=` 秒数不变；不得据此提前试 MMIO。

## 2. GUNYAH_WATCHDOG v7.2、UID 判定、reserved 姿势落地

- 【已验证（转达）】GUNYAH_WATCHDOG v7.2、UID 判定、reserved 节点姿势 2026-10/11 落地 8650/8750。
- 本地对照：概览线判定顺序为 reserved 启动 → 查 Gunyah UUID/SMC STATUS → 无设备再受控试 MMIO，本次补 v7.2/UID 判定与落地时间维度。本地未实施、未授权任何真机试探，Gunyah UID 本地未采集；EL1 为推断非实测、探针未假设 EL2。SM8735 归属实测须等探针通过后的单独授权步骤，不得预设 v7.2/UID 判定在 onyx 成立。

## 3. hwspinlock：SMEM lock3、TCSR mutex、bust 与 owner 硬编码

- 【已验证（转达）】hwspinlock SMEM lock3、TCSR mutex `hwlock@1f40000`（8550/8650），bust 2024 合入；owner ID 硬编码 APPS=1，双 OS 同身份互放风险。
- 本地对照：与概览线「SMEM 固定 3 号锁、bust 2024 合入、owner 写死 APPS 双 OS 同身份互相释放」同口径，本次补 TCSR mutex 地址（8550/8650）与 APPS=1 数值。本地 vendor `qcom_hwspinlock` 已在 L0 89 件闭包内、候选 stock `HWSPINLOCK_QCOM` 未设，现行走 vendor 模块非主线驱动；TCSR mutex 节点/锁号本地未登记，`hwlock@1f40000` 不得套写 onyx。各 remote 的 smem_host_id 未采集，SSR/bust 本地未验；单写者所有权未定版、不默认接管 AP 侧 SMEM 锁。

## 4. onyx 顺序推断；tuna/onyx 数据查不到

- 【推断（转达）】onyx 先 reserved + SMC STATUS 探活，再受控试 MMIO，不可反序。
- 【查不到（转达）】tuna/onyx watchdog compatible/reg/IRQ、TCSR mutex、Gunyah UID。
- 本地对照：顺序推断与概览线判定顺序一致，只登记非实施授权；tuna 为 onyx base DT 的更正口径见 RPMh/cpuidle/SMEM 三深查落盘，与本地 tuna 命名同向、登记不改，onyx-v-oss 本地未核未采用。watchdog compatible/reg/IRQ、TCSR mutex、Gunyah UID 本地均未采集，不得称已核或套三代数值。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| watchdog 模式 | 8550/8650/8750 Gunyah SMC-only；可用节点 MMIO external abort 且抑制 SMC 注册；DT 先 reserved | 转达已验证；本地 QCOM_WDT 未设、状态未知、reserved 未实施 |
| v7.2/UID | GUNYAH_WATCHDOG v7.2、UID 判定、reserved 姿势 2026-10/11 落地 8650/8750 | 转达已验证；本地未实施未试探、UID 未采集 |
| hwspinlock | SMEM lock3、TCSR mutex hwlock@1f40000（8550/8650）、bust 2024 合入、owner APPS=1 双 OS 互放风险 | 转达已验证；本地 vendor 件在 L0 闭包、TCSR 未登记不套写、所有权未定版 |
| onyx | 先 reserved+SMC STATUS 再受控 MMIO（推断）；compatible/reg/IRQ/TCSR/UID 查不到 | 转达；本地未采集、推断非授权 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 PMIC LPG/LED/flash 深查一线，与 PMIC ADC/temp、PON/GPIO/SDAM 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
