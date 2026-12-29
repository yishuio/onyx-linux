# ONYX dtbo 板级热区补解析（2026-12-24，并行 CV）

- 范围：主机侧只读。未碰设备、未改共享看板、未运行包内脚本、不分发专有二进制；`dtbo.img` 仅从已核验 Fastboot 包选择性解出到临时目录解析。本文补 [THERMAL_2026-12-24.md](THERMAL_2026-12-24.md) §7 的未关闭项「dtbo 板级热区全表」，不授权探针、刷写、充电/快充实验、调频或挂起实验。
- 证据等级：`已验证（本项目，离线样本）` = 同版本官方样本 `OS3.0.303.0.WOLCNXM` 的 dtbo overlay + vendor_boot 基底 DTB 实测解析；与本机逐字节等同未证（U1 残余），Linux 热功能验证仍为零。温度 DT 原样为 m°C（推定单位，thermal OF 惯例），下文 °C 为换算；ibat/vbat trip 单位为推定（mA/mV，见 §3），DT 本身不带单位。
- 样本锚点：dtbo.img 18,874,368 B，SHA256 `d46764e47e28fc0ab3b63879abaae93979a741fa4ef2e0164d868968dc3a952b`；单 overlay 440,076 B，SHA256 `fd7c8a4c61a07dd101d5a1d8ddd00290f0c03867bf51c0b9304d49344cf1d70b`，1682 节点，root model `Qualcomm Technologies, Inc. Onyx based on SM8735`。vendor_boot.img SHA256 `4a050d92d149551b3f10ae62c9cc6210fa9b6b81cb01fd9377e1631be8e23136`，基底 DTB（Tuna）483,475 B、3355 节点、64 个 thermal zone（与 AP 批一致）。
- 可复现：`scripts/parse-dtbo-thermal.py <dtbo.img> [vendor_boot.img]`（标准库自写 FDT 解析，解析 overlay `__fixups__` 标签与本地 phandle，并以基底 `__symbols__` 还原外部引用路径），实跑输出与下文一致。
- 一句话结论：**dtbo 以 4 个 fragment（@1/@7/@10/@45）向 `/soc/thermal-zones` 注入 23 个新热区**（29 个区节点，其中 fragment@7 的 6 个是改写 fragment@1 已建区）；板级 NTC 区共 12 个且 trip 全为 125 °C 占位、无 cooling-maps，**纯 Linux 下不构成自动保护**；电池温度候选区是 `batt_therm`（VADC 通道 1860），与 `charger_therm`（1865）是两个量。UEFI DT 透传丢 overlay 时这 23 区整体缺失（与 AP §4 同构结论，现已全表实证）。

## 1. 注入全景与合并计数

| fragment | target 标签 | 区节点 | 作用 |
|---|---|---|---|
| @1 | `thermal_zones` | 8 | 新建 pm7550ba 组：`pm7550ba_tz`、ibat lvl0/1、`vbat`、bcl lvl0/1/2、`socd` |
| @7 | `thermal_zones` | 8 | 新建 `pm7550ba-2s-ibat-lvl{0,1}`；改写 @1 的 ibat trip 温度；给 bcl lvl0/1/2 与 `socd` 补 cooling-maps |
| @10 | `thermal_zones` | 1 | 新建 `pmd802x_tz` |
| @45 | `thermal_zones` | 12 | 新建板级 NTC 区（§2） |

合并口径：基底 64 区 + overlay 新增 23 区 = **87 区**（DT 合并后），其中基底 7 区 disabled、overlay 23 区均无 status（默认启用），启用口径 80 区。与交接本机枚举 `thermal_zone0..44`（45 区）的差额因此比 AP §5 估计更大，逐项对账仍待本机只读采集 zone `type` 全集；在对账前不得宣称任一区在 Linux 下可读（AP 口径不变）。overlay 内 `cooling-device` 属性仅 11 条，全部在 fragment@7（§3）；其余新区无 cooling-maps。

传感器 provider 侧的 overlay 注入：fragment@0 在 SPMI 总线上建 `qcom,pm7550ba@7`（含 `qcom,temp-alarm@a00`、`bcl@4700`、`bcl-soc`、pinctrl@8800）；fragment@9 建 `qcom,pmd802x@4`（含 `pmd802x-temp-alarm@a00`）；fragment@44 向基底 `pmk8550_vadc` 注入 12 个 VADC 通道子节点（§2）；fragment@5 向同一 VADC 注入 pm7550ba 电量相关通道（offset_ref/vref/die_temp/vph_pwr/chg_temp/iin_fb/ichg_fb，非热区）；fragment@43 在 `pmxr2230_gpios` 下建 xo_therm/conn_therm2 的 pinctrl。

## 2. 板级 NTC 区全表（fragment@45，12 区）

全部区：`thermal-sensors = <&pmk8550_vadc 通道>`（provider 是基底 `/soc/qcom,spmi@c42d000/qcom,pmk8550@0/vadc@9000`，`qcom,spmi-adc5-gen3`，`#thermal-sensor-cells=1`）；`polling-delay=0`、`polling-delay-passive=0`；trip 仅 `active-config0`/`active-config1` 两条，均为 125000（125 °C）passive、迟滞 1000；**无 cooling-maps**。即 DT 层只是把读数暴露为热区，阈值是等用户态 thermal-engine/HAL 改写的占位（与基底 sdr/mmw 区同形态，AP §4）；纯 Linux 无改写者时这 12 区停留在 125 °C 占位且无 cooling 动作，**不得当作已生效的过温保护**，battery-guard 须自带阈值（既有 >45 °C 告警/>50 °C 关机口径不变）。

| 区 | VADC 通道 | fragment@44 通道节点 label | pinctrl（实测） |
|---|---|---|---|
| `xo_therm` | 333 | `pmxr2230_xo_therm` | pmxr2230 gpio10，bias-high-impedance（fragment@43） |
| `pa_therm0` | 324 | `pmxr2230_pa_therm0` | 未见 |
| `cpu_therm` | 325 | `pmxr2230_cpu_therm` | 未见 |
| `pa_therm1` | 326 | `pmxr2230_pa_therm1` | 未见 |
| `quiet_therm` | 327 | `pmxr2230_quiet_therm` | 未见 |
| `flash_therm` | 328 | `pmxr2230_flash_therm` | 未见 |
| `conn_therm2` | 332 | `pmxr2230_conn_therm2` | pmxr2230 gpio7，bias-high-impedance（fragment@43） |
| `batt_therm` | 1860 | `pm7550ba_batt_therm` | 未见 |
| `conn_therm` | 1863 | `pm7550ba_conn_therm` | 未见 |
| `charger_therm` | 1865 | `pm7550ba_charger_therm` | pm7550ba gpio6，bias-high-impedance（fragment@0） |
| `wifi_therm` | 1868 | `pm7550ba_wifi_therm` | pm7550ba gpio3，bias-high-impedance（fragment@0） |
| `display_therm` | 1869 | `pm7550ba_display_therm` | pm7550ba gpio4，bias-high-impedance（fragment@0） |

通道节点属性（fragment@44 实测）：12 个均为 `qcom,ratiometric`、`qcom,pre-scaling=<1 1>`、`qcom,adc-tm-type=<1>`；pmxr2230 组（324–333）另有 `qcom,hw-settle-time=<200>`，pm7550ba 组（1860–1869）无此属性。通道号分段与基底 VADC 通道（pmk8550 0–68、pmxr2230 256–398、pm8550vs_d 771、pm8550ve_f 1283、pm8550vs_g 1539）同构：高位段编码来源 PMIC，label 前缀即来源。由此修正既有表述：`charger_therm` 的 provider 是 **pmk8550 VADC**、通道 label 为 `pm7550ba_charger_therm`，音频/充电批与 AP 批「pm7550ba ADC 通道」的说法应按此细化；它仍不是电池温度。

负搜索（overlay 节点路径 + compatible 实测）：`skin` 0 命中、`ntc` 0 命中——**无名为 skin 的区**，`quiet_therm` 是否为 skin 代理仅凭名字不可断言（`未知`）；`vbat` 6、`ibat` 19、`bcl` 32、`therm` 80 个节点（含 trip/pinctrl/通道子节点）。

## 3. pm7550ba 组与 pmd802x（fragment@1/@7/@10，11 区）

provider：`qcom,pm7550ba@7/qcom,temp-alarm@a00`（`qcom,spmi-temp-alarm`，`#thermal-sensor-cells=0`，io-channels 通道 1795）、`qcom,pm7550ba@7/bcl@4700`（`qcom,bcl-v5`，`#thermal-sensor-cells=1`，中断 bcl-lvl0/1/2，`qcom,pmic7-threshold`，nvmem-cell `sm1510_present`）、`qcom,pm7550ba@7/bcl-soc`（`qcom,msm-bcl-soc`）；`qcom,pmd802x@4/pmd802x-temp-alarm@a00`（`qcom,spmi-temp-alarm`）。模块侧：`bcl_pmic5.ko`（vendor_boot）字符串含 `qcom,bcl-v5`/`qcom,pm8550-bcl-v5` 双 compatible，`qcom-spmi-temp-alarm.ko`/`qcom-spmi-adc5-gen3.ko`/`qcom-vadc-common.ko` 双份于 vendor_boot+vendor_dlkm（ko-manifest 实测）；模块存在 ≠ probe 成功（既有原则）。

| 区 | sensor | trip（合并后终值） | polling-passive | cooling-maps |
|---|---|---|---|---|
| `pm7550ba_tz` | temp-alarm@a00 | 95 passive / 115 hot / 145 critical（°C，迟滞 0），step_wise | 100 ms | 无 |
| `pmd802x_tz` | pmd802x-temp-alarm@a00 | 95 passive / 115 hot / 145 critical（°C，迟滞 0），step_wise | 100 ms | 无 |
| `pm7550ba-ibat-lvl0` | bcl@4700 sensor 0 | temperature=10000，迟滞 200，passive（fragment@7 覆盖 @1 的 7000） | 0 | 无 |
| `pm7550ba-ibat-lvl1` | bcl@4700 sensor 1 | temperature=11500，迟滞 200，passive（@7 覆盖 @1 的 9000） | 0 | 无 |
| `pm7550ba-2s-ibat-lvl0` | bcl@4700 sensor 8 | temperature=5000，迟滞 200，passive | 0 | 无 |
| `pm7550ba-2s-ibat-lvl1` | bcl@4700 sensor 9 | temperature=7000，迟滞 200，passive | 0 | 无 |
| `vbat` | bcl@4700 sensor 2 | temperature=2800/2600/2300，迟滞 100，passive ×3 | 0 | 无 |
| `pm7550ba-bcl-lvl0` | bcl@4700 sensor 5 | `b-bcl-lvl0` temperature=1 + engine/hal 占位 100（passive） | 50 ms | modem_nr_scg 3/3、modem_nr 6/6、modem_lte 8/8、gpu 2/2 |
| `pm7550ba-bcl-lvl1` | bcl@4700 sensor 6 | `b-bcl-lvl1` temperature=1 + engine/hal 占位 100 | 50 ms | modem_nr_scg 10/10、modem_nr 9/9、modem_lte 10/10、gpu 3/3 |
| `pm7550ba-bcl-lvl2` | bcl@4700 sensor 7 | `b-bcl-lvl2` temperature=1 + engine/hal 占位 100 | 50 ms | gpu 7/7 |
| `socd` | bcl-soc | `socd-trip` temperature=90 + engine/hal 占位 100 | 100 ms | cdsp 4/4、gpu 4/4 |

注：ibat/vbat/bcl/socd 的 temperature 不是 m°C——ibat 10000/11500 与 2s 组 5000/7000 推定为 mA 阈值、vbat 2800/2600/2300 推定为 mV 阈值、bcl 的 1 与 socd 的 90 为硬件/占位量（与基底 pmxr2230-bcl 的 temperature=1 同形态，AP §1）；守护与遥测不得把这些区的读数当温度。bcl cooling 目标经 `__fixups__` 还原为基底 `/soc/qmi-tmd-devices/modem/modem_{nr_scg,nr,lte}_dsc`、`/soc/qcom,kgsl-3d0@3d00000`（msm_gpu）、`/soc/qmi-tmd-devices/cdsp/cdsp`（cdsp_sw），分级数值与基底 pmxr2230-bcl 同表（lvl0 gpu2/nr6/lte8/scg3；lvl1 gpu3/nr9/lte10/scg10；lvl2 gpu7）——两颗 PMIC 的 BCL 区绑同一组 modem/GPU cooling，QMI 类 cooling 有效性仍 `未知`（AP §2 口径不变）。ibat/vbat 区无 cooling-maps，其动作预期在 BCL 硬件/用户态，Linux 侧仅遥测。

## 4. 其余热相关 overlay 节点

- fragment@6 目标 `battery_charger`（基底 `/soc/qcom,pmic_glink/qcom,battery_charger`，基底 status=disabled，overlay 未改 status）：仅注入 `qcom,thermal-mitigation-step=<500000>` 与 `#cooling-cells=<2>`。即该节点被声明为 cooling provider 但保持 disabled，Linux 下不得假设其 cooling 可用；500000 的单位/语义 `未知`。
- fragment@68 `qcom,wcn7750/icnss_cdev1`、`icnss_cdev2`：各带 `#cooling-cells=<2>`，overlay 内无任何 cooling-map 引用其 phandle（实测 0 引用）；WiFi cooling 的绑定预期在用户态/驱动动态注册，L0 WiFi OUT 不变。
- fragment@20 `mca_charger_thermal`（ok）：`wired_thermal` 600 B 二进制表（SHA256 `1ffa831a…de23`，不转录）、`support_wireless=0`、`wireless_phone_level=12`，与音频/充电批一致，无新信息。
- fragment@119 `thermal-screen`：仅 panel phandle 列表，无热区/trip 属性，属显示侧节点，不构成温控输入。
- overlay 内 `#cooling-cells` provider 共 4 处（fragment@6 的 battery_charger、wsa-macro@6B00000（disabled）、icnss_cdev1/2）；`#thermal-sensor-cells` provider 共 4 处（temp-alarm×2、bcl@4700、bcl-soc）。

## 5. 对既有结论的修正/关闭

| 项 | 此前 | 本批后 |
|---|---|---|
| dtbo 板级热区全表（AP §7） | 未全表，仅 charger_therm + 本机枚举 | **关闭**：23 新区全表（§1–§3），含通道/trip/cooling 绑定 |
| `charger_therm` 来源 | 「pm7550ba ADC 通道」 | provider=pmk8550 VADC 通道 1865，label=`pm7550ba_charger_therm`；非电池温度口径不变 |
| 电池温度区 | 未定位（battery-guard 输入待标定） | 候选定位：`batt_therm` 通道 1860；读数标定/与电量计 temp 对照仍待上机，G-C2 不关闭 |
| skin 区 | 假设存在 skin 类区（AP §4） | overlay 无 skin 命名区（0 命中）；`quiet_therm` 是否代理 `未知` |
| 合并区计数 | 基底 64 vs 本机 45 | 合并 87（启用 80）vs 本机 45，差额更大，对账仍待本机 type 全集 |
| 板级区自动保护 | 推定占位 trip | 实证：12 区全 125 °C 占位 + 无 cooling-maps，纯 Linux 无自动动作 |

## 6. L0/L1 约束增补（不解禁任何禁止项）

1. battery-guard 温度输入候选顺序：`batt_therm`（1860）为主、`charger_therm`（1865）为充电侧辅证、`sys-therm-0`（基底通道 68）为系统辅证；三者任一缺失/冻结按 AP §6 fail-closed。`batt_therm` 与电量计温度的偏差标定完成前，守护阈值保持保守口径。
2. overlay 合并是热遥测的硬前置：丢 overlay 时 23 区 + 12 个 VADC 通道 + pm7550ba/pmd802x provider 整体缺失，守护必须检测区缺失并 fail-closed，不得静默降级为无温度运行。
3. 禁止改写 125 °C 占位 trip、ibat/vbat 阈值与 BCL cooling 分级做实验（AP §6 不变）；thermal-engine 改写后的运行时 trip 只能只读快照对照。
4. 主线迁移：12 个 VADC 通道定义（通道号/ratiometric/adc-tm-type/settle-time）与 23 区定义已可按本文重写；pm7550ba/pmd802x 的 PMIC 身份定版仍是 provider 驱动匹配的前置（既有口径）。

## 7. 未知项

- 本机 zone `type` 全集与 87/45 逐项对账；各区 Linux 下实际可读性与读数标定（尤其 `batt_therm` vs 电量计 temp、`quiet_therm` 物理位置）。
- thermal-engine/HAL 改写后的 12 区运行时 trip 与 display/wifi cooling 执行者；icnss_cdev 动态绑定方式。
- `qcom,thermal-mitigation-step=500000` 语义；ibat/vbat trip 单位与 BCL 硬件动作的实证（仅推定）。
- 一切上机热实验仍须单独授权并满足备份/恢复/有人值守门禁；本文仅为清单与设计输入，探针 NO-GO 不变。
