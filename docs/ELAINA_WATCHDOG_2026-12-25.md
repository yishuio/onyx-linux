# 伊蕾娜补线结论落盘：Snapdragon mainline watchdog/WDT 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。watchdog 主线化不进 L0 分级（L0 走 vendor 闭包），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）watchdog/WDT 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 不是框架阻塞，是所有权/接口模式

- EL1+Gunyah 下 APSS watchdog 归 hypervisor，SM8550/8650/8750 属 SMC-only 一侧，较新平台才有 MMIO 模拟；SM8735 归属公开查不到、必须实测（转达）。
- 本地对照：样本 stock `CONFIG_QCOM_WDT` 未设（`WATCHDOG=y` 框架在），厂商轨 stage-1 无 KPSS 看门狗可喂/可 bite（`docs/boot-chain/RAMOOPS_2026-12-24.md`、`PSTORE_EFI_VARS_DECISION_2026-12-24.md`）；L0 供应商闭包文档未登记 watchdog 件。本地 watchdog 状态未知已登记（`docs/hardware/POWER_PREP_2026-12-25.md`：RTC/watchdog 全未知，suspend L2/G6 阻塞项之一）。不得称 SM8735 归属已知，也不得预设 MMIO 可用；样本≠本机等同（U1 未证）。

## 2. 最安全 DTS 姿势：reserved

- 节点 `status="reserved"` 或不提供可用节点，让 qcom_scm 注册 SMC 版 Gunyah watchdog；节点写成可用会首次 MMIO 读 external abort 且抑制 SMC 注册（转达）。
- 本地对照：与 `ELAINA_POWERDOMAIN_IRQ_2026-12-25.md`「Gunyah 所有的 watchdog 类中断 DT 需标 reserved 避开」同口径，及 `ELAINA_TEE_NPU_VIRT_2026-12-25.md` Gunyah 占 EL2、Linux EL1（推断非实测）一致。reserved 标注属主线 DT 设计建议、本地未实施，不改 UKI v4 绑定；探针回退不依赖 watchdog——自动回退只剩 `panic=` 复位延时、stage-1 总超时、人工长按/fastboot，预案须人工在场（RAMOOPS §5），第二段授权须附带 `panic=` 秒数不变。

## 3. 判定顺序

- reserved 启动 → 查 Gunyah UUID/SMC STATUS → 无设备再受控试 MMIO，不要反过来（转达）。
- 本地对照：该顺序属未来 mainline bring-up 判定流程，本地未实施、未授权任何真机试探；不得据此提前在探针或 L0 阶段试 MMIO。SM8735 归属实测须等探针通过后的单独授权步骤。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 阻塞性质 | 所有权/接口模式，非框架；SM8550–8750 SMC-only | 转达；本地 `QCOM_WDT` 未设已登记 |
| SM8735 归属 | 公开查不到、必须实测 | 转达；本地全未知已登记 |
| DTS 姿势 | `status="reserved"`，让 qcom_scm 注册 SMC 版；可用节点致 external abort | 转达；本地未实施、不改 v4 绑定 |
| 判定顺序 | reserved → UUID/SMC STATUS → 受控试 MMIO | 转达；本地未授权真机试探 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 SPMI/PMIC 仲裁器线，RTC、hwspinlock 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 609 条目）。
