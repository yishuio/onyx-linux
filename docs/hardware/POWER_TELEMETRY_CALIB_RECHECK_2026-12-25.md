# 电源遥测标定预备复核（2026-12-25，主机侧只读）

UNVERIFIED，未碰设备、未改阈值。承
[POWER_PREP_2026-12-25.md](POWER_PREP_2026-12-25.md) 与
[BATTERY_GUARD_THRESHOLDS_2026-12-24.md](BATTERY_GUARD_THRESHOLDS_2026-12-24.md)：
遥测+guard L0 IN 待标定，suspend L2/G6 默认禁用，快充 L2 末
单独评审、L0/L1 OUT，无线排除。本线只复算与补标定协议清单，
不改变范围，探针 NO-GO 不变。

## 复算（本线实跑）

- 闭包七根（bq27z561 / sc8581_sy6541 / pm8941-pwrkey /
  mca_business_charger_comp / mca_buckchg_jeita /
  mca_charger_thermal / qti_pmic_glink）重跑
  `scripts/l0-module-closure.py --only-roots --allow-out`：
  **55 件 / 3,558,416 B**，与 POWER_PREP 登记逐件一致，
  problems 空。七根在 ko-manifest（926 行）各双集在册
  （vendor_boot + vendor_dlkm 同名同大小：bq27z561
  311,080 B、sc8581_sy6541 170,248 B、pm8941-pwrkey
  29,000 B 与登记一致）。
- battery-guard 合成复跑 **47/47 PASS**
  （`scripts/test-battery-guard-synthetic.py`），阈值登记
  未漂移：45/50 °C 策略占位、48/55 °C JEITA 原厂锚点、
  3350 mV 原厂关机锚点、3450/3600 mV 策略占位、
  125 °C 禁止混用、6479 mAh 禁止标定，口径不变。
- 落地形态缺口：guard 目前只有合成模型 + 阈值登记 +
  `nixos/power-policy-draft.md` 草案，**未进 NixOS 模块**
  （nixos/ 内无 battery-guard 服务定义）。L0 镜像若要带
  guard，须先物化服务单元并接静态回归，不得以合成模型
  代替运行时守护宣称已防护。

## 标定协议清单（G-C2 / G-C3，上机前定版）

G-C2 遥测对照（Android 同条件基线先行，只读）：

1. 同一充电状态、同一负载下双侧记录：`current_now` 符号
   与量级、`voltage_now`、`capacity` raw/fake 两路、
   电量计 temp 与 `batt_therm`（VADC 1860）偏差、
   `charger_therm`（1865）辅证；插拔各一组。
2. 判读门：符号反转或 capacity 仅 fake 可读 → guard 输入
   降级为电压+温度双路，capacity 永不单独触发（登记
   不变）；温度偏差 >2 °C 须修正输入顺序或收紧 45/50，
   不得放宽。
3. dtbo 合并 FDT 前提下核 23 区 type 全集可读性；任一
   主输入缺失/冻结 fail-closed，overlay 丢失整体缺失
   时禁止静默无温度运行。

G-C3 受控放电定版（须单独授权，有人值守）：

1. 5 V 外部限流、有人值守、物理拔线可达；快充/电荷泵
   使能/JEITA 改写全程禁止（G-C 不变）。
2. 记录电压-时间曲线低段（3600→3350 mV 区），
   `shutdown_mv` = 3350 + 实测裕量定版，`warn_mv` 随
   曲线低段定版；禁止抄 3350 或 yupei 3.3 V 上线。
3. 定版同批改：阈值登记、合成模型默认值与负例、
   POWER_SUSPEND §4，并复跑合成 47/47 与静态回归；
   只改一处即登记漂移（阈值登记 §4.4 不变）。

## 残余

本机电池供应商（atl/lwn）、charge_full 不自洽、MCA↔ADSP
glink 启用方式、fsa4480 入镜像定性、guard 服务物化、
G-C2/G-C3 实测，全部未关闭。遥测/guard 运行时零验证；
探针 NO-GO、UNVERIFIED 禁刷不变；一切上机电源实验须
单独授权。
