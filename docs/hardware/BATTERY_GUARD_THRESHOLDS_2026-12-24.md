# ONYX battery-guard 阈值登记（2026-12-24，并行 EH）

- 范围：主机侧登记 only。未碰设备、未改共享看板、未改
  `scripts/test-battery-guard-synthetic.py` 的任何数值；本文把
  散在脚本头注释、[POWER_SUSPEND_2026-12-24.md](POWER_SUSPEND_2026-12-24.md)
  §4、[THERMAL_2026-12-24.md](THERMAL_2026-12-24.md) §4、
  [THERMAL_DTBO_2026-12-24.md](THERMAL_DTBO_2026-12-24.md) §2/§6
  与音频/充电批的阈值收成一张表，标明每项是**原厂锚点**、
  **项目策略占位**还是**禁止混用量**。登记 ≠ 标定 ≠ 上线值；
  探针 NO-GO、UNVERIFIED 禁刷不变。
- 证据等级：原厂锚点 = 同版本官方样本
  `OS3.0.303.0.WOLCNXM` 离线实测（与本机逐字节等同未证，
  U1 残余；用户 2026-12-24 说明本机为官改系统、只改很少
  东西、底层与官方通用——这支持「样本可作底层参考」，
  但不关闭 U1、不替代标定）；策略占位 = 项目建议/合成
  模型默认值，Linux 热/电功能验证仍为零。

## 1. 温度阈值（电池温度口径）

| 值 | 类别 | 动作/含义 | 出处 |
|---|---|---|---|
| >45 °C | 策略占位 | WARN + 提示拔线（`temp_warn_c=45.0`） | 音频/充电批建议；POWER_SUSPEND §4；合成模型默认 |
| >50 °C | 策略占位 | 有序关机 + 提示拔线（`temp_shutdown_c=50.0`，充电不取消） | 同上；须比原厂停充更早 |
| 48 °C | 原厂锚点 | JEITA 大幅降流带（buck 表）——硬件侧后备，非守护替代 | THERMAL §4 / 音频充电批 |
| 55 °C | 原厂锚点 | JEITA 停充带；合成模型硬校验 `temp_shutdown_c < 55`，配置 ≥55 直接拒绝 | 同上；脚本 `JEITA_STOP_C` |
| 125 °C | **禁止混用** | `charger_therm`（VADC 1865）PMIC 侧占位 trip 与 12 个板级 NTC 区占位 trip；不是电池温度、不是已生效保护，纯 Linux 无 thermal-engine 改写时无 cooling 动作 | THERMAL_DTBO §2；脚本 `CHARGER_THERM_TRIP_C` 仅作拒绝配置的负例锚 |
| 5 °C | 策略占位 | 温度恢复迟滞（`temp_hysteresis_c`）：关机锁存后须降到告警线以下足够才允许复位 | 合成模型默认 |

温度输入候选顺序（THERMAL_DTBO §6）：`batt_therm`
（VADC 通道 1860）为主、`charger_therm`（1865）为充电侧
辅证、`sys-therm-0`（基底通道 68）为系统辅证；任一
缺失/冻结 fail-closed。`batt_therm` 与电量计温度的偏差
标定（G-C2）完成前，45/50 保持保守占位，不得因「读数
看起来低」放宽。overlay 丢失时 23 区整体缺失，守护必须
检测缺失并 fail-closed，不得静默无温度运行。

## 2. 电压 / 电量阈值

| 值 | 类别 | 动作/含义 | 出处 |
|---|---|---|---|
| 3350 mV | 原厂锚点 | `qcom,shutdown-voltage` 原厂关机电压；合成模型中触及即立即关机（无去抖），且配置校验拒绝把触发值设为 ≤3350 | AUDIO_CHARGING_OFFLINE；POWER_SUSPEND §4；脚本 `FACTORY_SHUTDOWN_MV` |
| 3450 mV | 策略占位 | `shutdown_mv` 默认：连续 3 采样（去抖）且未充电 → 有序关机；充电中只 WARN + 禁无人值守 | 合成模型默认；真实值须 G-C3 受控放电标定、留裕量，禁止抄 3350 或 yupei 3.3 V |
| 3600 mV | 策略占位 | `warn_mv` 默认：低压告警带 | 合成模型默认，待标定曲线低段定版 |
| 15% | 策略占位 | `warn_capacity`：capacity 仅辅助告警，**永不单独触发关机**（fake_soc 可掩盖真实电量，电压优先；capacity-only 配置被模型拒绝） | POWER_SUSPEND §4；合成模型 |
| 150 mV | 策略占位 | 电压恢复迟滞（`recovery_hysteresis_mv`） | 合成模型默认 |
| 7550 mAh | 原厂/本机锚点 | 设计容量（样本双供应商 atl/lwn；本机型号 `O10U_7550mah_90w` 实证，供应商仍未知） | AUDIO_CHARGING_OFFLINE；设备采集 |
| 6479 mAh | **禁止标定** | 本机 `charge_full` 快照与循环 5/健康 Good 不自洽；不得宣称衰减、不得据此标定任何阈值 | 设备采集整合；RISK_REGISTER |

## 3. 遥测可信度参数（合成模型占位）

| 参数 | 默认 | 含义 |
|---|---|---|
| `VOLTAGE_PLAUSIBLE` | 2000–4800 mV | 包络外 = 传感器/解析故障 → FAIL_CLOSED（样本 min_vbat=3000、max_vbat=4570、bat-ovp=4750） |
| `TEMP_PLAUSIBLE` | −30–90 °C | 同上；200 °C 类读数按故障处理，不按真实高温/低温放行 |
| `debounce_samples` | 3 | 低压关机去抖（温度关机与触及 3350 mV 不去抖） |
| `invalid_grace_samples` | 3 | 无效遥测宽限，超限由 FAIL_CLOSED 升级关机 |
| `frozen_samples` | 5 | 读数冻结判定（放电中冻结 fail-closed） |
| `max_gap_s` | 30 s | 采样间隔上限，超时按无效遥测 |

动作词汇白名单不变：`log` / `alert` / `prompt_unplug` /
`orderly_shutdown` / `prohibit_unattended`。关机不停充，
过充唯一可靠动作是物理拔线；守护不写充电寄存器、
不改 JEITA/MCA、不控制 hl7603、不开快充。

## 4. 定版门禁（未关闭项）

1. G-C2：`current_now` 符号、capacity raw/fake、温度来源
   （`batt_therm` vs 电量计 temp 偏差）与 Android 同条件
   对照标定后，45/50 与输入顺序才可信。
2. G-C3：受控放电曲线定版 `shutdown_mv`/`warn_mv`
   （3350 mV 锚点 + 裕量）；未定版前 3450/3600 只是
   合成逻辑占位，禁止长时无人值守运行。
3. 本机 zone `type` 全集与合并 87 区对账未做；任一区
   在 Linux 下可读性未证，不得据样本表宣称守护输入已通。
4. 改任一阈值须同批改：本文、合成模型默认值与负例、
   POWER_SUSPEND §4 口径，并复跑 battery-guard 合成
   （现 47/47）与静态回归；只改一处即登记漂移。
