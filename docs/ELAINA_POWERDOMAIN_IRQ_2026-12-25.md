# 伊蕾娜补线结论落盘：电源域/regulator 与中断子系统现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。电源域/中断主线化不进 L0 分级（L0 走 vendor 闭包、遥测+guard），suspend 仍 L2/G6 默认禁用，不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）电源域/regulator 线与中断子系统线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 电源域/regulator：框架成熟，数据表不可跨代复制

- rpmhpd 框架与 perf-state 投票成熟，但 domain 清单/corner 表/GDSC 清单逐 SoC 不可跨代复制。板级 rail 主力是 RPMh regulator 投票，不是 SPMI 直控，这是常见误解（转达）。
- 三个活跃坑已在 SM8750 零售移植实测触发：sync_state 前 corner clamp（GPU ACD 半速）、retention corner 误选为 enable_corner（关屏硬复位）、GDSC suspend 保持语义与 GPU GX GDSC 的 GMU 所有权。建议 bring-up 验收单列 corner/clamp/retention 三项实测（转达案例，均非 onyx 本机；SM8750 corner/GDSC 数值不得写入 onyx 设计）。
- onyx PMIC 型号、rpmhpd/GDSC/regulator 数据表公开均查不到；第一道门是确认 PMIC 与 RPMh 资源 ID，只能靠设备自身信息（转达；查不到 ≠ 不存在）。
- **口径修正**：本地样本已登记 PMIC 形态——基底 `spmi@c42d000/pmk8550@0/pon_hlos@1300/pwrkey`，vendor 件 `pm8941-pwrkey`，DT 供应商缺口含 `qcom-spmi-pmic`、`spmi-pmic-arb`、`clk-rpmh`、`rpmh-regulator`（`docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md`）。即 PMIC 节点/供应商形态样本级已知，不得称 PMIC 完全未知；但 rpmhpd domain/corner/GDSC 数据表与 RPMh 资源 ID 本地仍未采集，不得称有现成主线数据。本地主线草案 `docs/kernel/mainline/sm8735.dtsi` 仅 `qcom,sm8735-rpmhpd` PROPOSAL 占位，与转达「数据表缺」一致，未定版。
- 本地对照：suspend 阻塞已登记 PMIC PON/唤醒中断全集、RPMh/GDSC resume、RTC/watchdog 全未知（`docs/hardware/POWER_PREP_2026-12-25.md`），与转达三坑方向一致；corner/clamp/retention 三项实测尚未写入本地 G6 验收清单，属建议未实施，不得称已定版。L0 只读遥测+guard、不改充电/JEITA 不变。

## 2. 中断：框架不是第一道墙，阻塞是 SM8735 数据表

- GICv3+ITS、qcom-pdc、TLMM、SPMI PMIC 中断链在 SM8550/8650/8750 都有 mainline 基础。阻塞是 SM8735 数据表（GIC/PDC 地址、SPI 号表、PDC pin 路由、PMIC IRQ 索引）公开查不到且不能抄 SM8750（转达）。
- 本地对照：主线草案 `sm8735.dtsi` 仅 `arm,gic-v3` 占位、GICD/GICR reg 全零 TODO，与转达一致；SPMI/PMIC 形态见 §1 本地登记，PMIC IRQ 索引本地未采集。PDC pin 路由与 `ELAINA_PINCTRL_TLMM_2026-12-25.md`「PDC 映射公开查不到」同口径。
- 两个具体坑：PCIe MSI DeviceID 编码互换（SM8450/8550/8650 先例）、PDC pass-through/secondary 模式由固件配置且非安全世界只能 SCM 写不能读，模式错会丢 GPIO 唤醒连带失去 CXPC（转达）。本地 PCIe 基座 disabled、WiFi 走 icnss2 集成路径（`ELAINA_PCIE_SMMU_2026-12-25.md`），PCIe MSI 坑不阻塞 L1 闭包；PDC 模式本地未采集、不得按 SM8750 假设，唤醒路径未明前 suspend 不得启用（与 L2/G6 默认禁用一致）。
- 现代唤醒路径是 PDC 不是 qcom-mpm；Gunyah 所有的 watchdog 类中断 DT 需标 reserved 避开（转达）。与 `ELAINA_TEE_NPU_VIRT_2026-12-25.md` Gunyah 占 EL2、Linux EL1（推断非实测）同口径；本地 watchdog 状态未知已登记（POWER_PREP），reserved 标注属主线 DT 设计建议、未实施，不改 UKI v4 绑定。

## 3. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| rpmhpd/regulator 框架 | 框架与 perf-state 投票成熟，板级 rail 靠 RPMh 投票非 SPMI 直控 | 转达 |
| 数据表 | domain/corner/GDSC 逐 SoC 不可跨代复制 | 转达；本地未采集 |
| 三个活跃坑 | corner clamp、retention 误选、GDSC suspend/GMU 所有权，验收单列三项 | 转达案例；本地未入 G6 清单 |
| onyx PMIC 形态 | `pmk8550@0` 节点+spmi/rpmh 供应商已登记，资源 ID 未知 | 本地样本；修正「PMIC 查不到」 |
| 中断框架 | GICv3+ITS/qcom-pdc/TLMM/SPMI 链 SM8550–8750 有基础 | 转达 |
| SM8735 中断数据 | GIC/PDC 地址、SPI 表、PDC 路由、PMIC IRQ 索引查不到，不抄 SM8750 | 转达；本地草案占位一致 |
| 唤醒/watchdog | 唤醒走 PDC 非 qcom-mpm；Gunyah watchdog 中断 DT 标 reserved | 转达；本地未实施 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 DMA、interconnect/NoC 两线，QUP 线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 599 条目）。
