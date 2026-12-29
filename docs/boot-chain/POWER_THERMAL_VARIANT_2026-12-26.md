# 电源 / 热管理基线变体评估与组装（2026-12-26）

主机侧组装，零写入：未上机、未刷写、未重启、未执行首启。
产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。

## 评估结论（样本口径）

### 热骨架完整但板级区靠 dtbo，纯 Linux 保护未成立

- 基底 DTB 样本 64 个 thermal zone：TSENS×4
  （`tsens0..3@c228000..c22b000`，`qcom,tsens-v2`，
  39 区，105 passive/125 hot 为主形态）、PMIC die
  temp-alarm 14 区、BCL 3 区、sys-therm-0
  （pmk8550 VADC `qcom,spmi-adc5-gen3` channel 68）、
  射频 QMI 7 区（THERMAL_2026-12-24）。
- 板级 NTC 区（vbat/skin/charger_therm 等）由 dtbo
  overlay 注入，provider 为 pmk8550 VADC
  （`/soc/qcom,spmi@c42d000/qcom,pmk8550@0/vadc@9000`），
  trip 125 °C 占位、无 cooling-maps，等 Android
  thermal-engine 改写（THERMAL_DTBO_2026-12-24）。
  纯 Linux 无改写者时**不得当作已生效过温保护**；
  overlay 丢失则板级区整体缺失，battery-guard
  必须 fail-closed（>45 °C 告警/>50 °C 关机口径不变，
  标定前不接线）。
- cooling provider 全集在基底（CPU pause/hotplug、
  GPU、QMI modem/CDSP、display-fps），但 QMI/display
  类执行者缺位时为空转；L0 禁写 trip、禁关
  cooling、禁 thermal emulation。

### 电源：遥测 L0 IN，充电控制 OUT

- 充电遥测+guard+按键 L0 IN；suspend、快充
  L0/L1 OUT（POWER_PREP_2026-12-25）。闭包根
  bq27z561/sc8581_sy6541/pm8941-pwrkey/MCA 栈
  55 件全 vendor 未签名；主线 bq27xxx compatible
  与 onyx FDT 不匹配，sc8581/MCA 无主线对应，
  厂商件路线。电池 7550 mAh 双供、本机供应商未知，
  JEITA 48 °C 降流/55 °C 停充为样本锚点，
  本变体不改充电、不标定阈值。
- 本线实查 ACK 6.6.77 树：`qcom,tsens-v1/v2`、
  `qcom,spmi-temp-alarm`、SPMI ADC5/TM5、SPMI PMIC
  arbiter/MFD 驱动均在；无 BCL（pm8550-bcl-v5）、
  无 MCA/sc8581 对应。内建只证明 SPMI/TSENS/
  thermal/power_supply 骨架可编译。

## 变体（累积于传感器变体之上）

- config: powerthermal.fragment（over sensor）：
  THERMAL/THERMAL_OF/POWER_SUPPLY 基底已 =y，
  新增 THERMAL_GOV_BANG_BANG、GENERIC_ADC_THERMAL、
  SPMI/SPMI_MSM_PMIC_ARB/MFD_SPMI_PMIC、NVMEM/
  NVMEM_QCOM_QFPROM、QCOM_TSENS、QCOM_SPMI_ADC_TM5、
  QCOM_SPMI_TEMP_ALARM、QCOM_SPMI_ADC5、
  BATTERY_BQ27XXX(+I2C) 全内建。定版 **820 个 =y、
  0 模块**（传感器变体 804）。powerthermal.config
  SHA256 7e16b07f…ad。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2；
  bc 为本地解包 noble 工具，未装系统）：
  Image 6,864,904 B SHA256 4375ae3e…546。
- DTB: powerthermal.dtsfrag = sensor.dtsfrag + 样本节点
  `qcom,tsens-v2`、`qcom,spmi-adc5-gen3`（pmk8550 VADC）、
  `qcom,spmi-temp-alarm`，均 **status=disabled**，
  无 SPMI 总线/reg/中断引用（live tree 未采，
  不 invent）：不 probe、不写 trip、不改充电。
  DTB 5,568 B SHA256 afdc1533…db。
- initrd: initramfs-powerthermal.cpio.gz 852,655 B
  SHA256 37012eec…337。diag init 加电源/热只读
  诊断段（/sys/class/thermal 区 type/temp 摘要、
  /sys/class/power_supply type/status/capacity 摘要、
  /sys/bus/spmi/devices、platform devices 过滤），
  **不改充电、不写 trip、不接 battery-guard**；
  保留分页循环。预期判读：thermal/power_supply
  类为空或仅骨架，与样本节点 disabled 一致，
  不算回归。
- bootargs 与传感器变体同串，未新增变量。
- 整镜像 8,632,320 B（768 MiB 上限 1.07%）
  SHA256 63e2f306…a9，静态验收 **19/19**，
  布局候选 0xa8000000/0xb62e0000 SAFE。
  产物 artifacts/variants-20261226-UNVERIFIED/powerthermal/。

## 未关闭 / 后续

- PMIC 实际装配（pm7550ba 身份等）、本机 zone
  type 全集 45/64 对账、QMI/display cooling
  有效性均未定；live tree SPMI/TSENS 节点引用
  未采（只读补采须用户确认那一步）。
- battery-guard 阈值标定（G-C2/G-C3）与接线、
  充电遥测符号/capacity 对照 Android 标定未做；
  快充/suspend 维持 OUT，本变体不解锁。
- 板级热区 dtbo 合并策略与 125 °C 占位 trip
  的 Linux 侧自备阈值未定版。
