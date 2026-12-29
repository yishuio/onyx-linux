# 伊蕾娜补线结论落盘：Snapdragon mainline pinctrl/TLMM 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。pinctrl 主线化不进 L0 分级（L0 走 vendor 闭包），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）pinctrl/TLMM 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 框架最成熟，适合第一批上游

- 框架最成熟：pinctrl-msm 通用驱动统一处理，每代只加一张数据表；SM8550/8650/8750 驱动已在主线多年。适合作为 SM8735 基础平台第一批上游系列（转达）。与 `ELAINA_CLOCK_2026-12-25.md` 顺序建议（GCC/RPMh/TCSR 与 pinctrl/interconnect 同批第一）同口径，也与 `ELAINA_UPSTREAMING_2026-12-25.md`「bindings 先行、子系统拆分 series」一致。
- 本地对照：vendor 侧 pinctrl 供应商已登记——DT 供应商缺口清单含 `pinctrl-msm`/`pinctrl-tuna` 与 `pinctrl-spmi-gpio/mpp`，建议下一版闭包按 DT 供应商补（`docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md`）。即 onyx pinctrl 形态样本级已知（tuna 代号 + SPMI GPIO/MPP 并存），缺 mainline 数据表；不得称形态完全未知，也不得称有现成主线驱动。本地触控选份已解明 `lcd_id-gpio1`（GPIO27）/`lcd_id-gpio2`（GPIO46）语义（`docs/hardware/TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md`），属板级 pin 用途个例，不构成 TLMM 功能表依据。

## 2. 风险在数据表与板级配置

- 功能表漏位域会静默失效（SM8750 漏 i2c_pull 位先例）；保留 pin 写错是 XPU 违例整机挂死级风险（Pad 3 有固件保留 NFC eSE GPIO 实证）；下游私有属性不能直抄；睡眠态容易丢吃待机功耗（转达）。与本地「下游 DT 不得直抄、属性须逐项核」纪律一致；保留 pin 清单未明前，任何 SM8735 pinctrl 数据表不得试错上机。
- egpio/远程所有权 pin 在共存场景敏感：HyperOS 子系统可能仍在驱动，`qcom,remote-owned` 语义未定版。TLMM 与 PMIC GPIO 混用需逐信号确认归属（转达）。本地 `pinctrl-spmi-gpio/mpp` 在册印证 PMIC 侧 GPIO 并存；共存场景下远程所有权 pin 的归属判别是 onyx 特有前置，未定版前不得默认接管。

## 3. SM8735 未知项

- SM8735 pin 数量/功能表/PDC 映射/保留清单公开查不到，SM8750 表只能作结构模板（转达；查不到 ≠ 不存在）。本地 tuna 供应商模块在册只证 vendor 形态，不构成 mainline 功能表/PDC 映射/保留清单依据；SM8750 数值不得套 SM8735。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 框架 | pinctrl-msm 通用驱动、每代一张数据表，SM8550–8750 主线多年 | 转达 |
| 定位 | SM8735 基础平台第一批上游系列 | 转达建议 |
| onyx 形态 | pinctrl-msm/tuna + pinctrl-spmi-gpio/mpp vendor 供应商已登记 | 本地样本；非主线驱动 |
| 数据表风险 | 漏位域静默失效；保留 pin 写错 XPU 挂死级；下游私有属性不直抄 | 转达 |
| 共存敏感 | egpio/remote-owned 语义未定版；TLMM/PMIC GPIO 逐信号确认归属 | 转达；本地未定版 |
| SM8735 数据 | pin 数/功能表/PDC 映射/保留清单公开查不到，SM8750 仅结构模板 | 转达 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 QUP 串行总线线，中断、电源域/regulator 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 598 条目）。
