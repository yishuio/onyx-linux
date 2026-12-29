# 电源 / suspend / 充电预备清单（2026-12-25，主机侧只读）

UNVERIFIED，未组镜像、未碰设备。承
[POWER_SUSPEND_2026-12-24.md](POWER_SUSPEND_2026-12-24.md) 设计定版与
DRIVER_MATRIX L0 冻结：充电遥测+guard+按键 L0 IN；suspend、快充
L0/L1 OUT；P1 熄屏 idle 为首发唯一节能形态。本清单只补闭包实算
与供给枚举，不改变范围，探针 NO-GO 不变。签名 (a) 保留 protected
表（2026-12-25 定版）。方法：复用 `scripts/l0-module-closure.py`
依赖边；供给核 `firmware/ko-manifest.tsv` 与
`firmware/vendor-odm-manifest.tsv`。

## 闭包（本线实算）

根 `bq27z561 / sc8581_sy6541 / pm8941-pwrkey /
mca_business_charger_comp / mca_buckchg_jeita /
mca_charger_thermal / qti_pmic_glink`：
**55 件 / 3,558,416 B**，全 vendor_boot（38 件 vendor_dlkm 亦有
同名件），缺提供方 0。构成：MCA 策略栈约 24 件（business/
buckchg/cp/wireless/smart_charge/jeita/thermal/connector_antiburn
等）、glink/QMI/PMIC 通道簇（qti_pmic_glink、ucsi_qti_glink、
qcom_glink*、pdr_interface）、Gunyah/secure_buffer/mem_buf TEE
簇、smem/socinfo/hwid 基础件。watch 拖入 `fsa4480_i2c`（USB-C
模拟开关，与 gadget/充电单口耦合，入镜像前定性）。

注意闭包含快充/无线充策略件（mca_platform_cp_class、
mca_wireless_revchg、mca_smart_charge 等）——这是符号依赖拖入，
**不等于启用**：L0 只许只读遥测+guard，快充/电荷泵使能/JEITA
改写/电量计写操作 G-C 禁止不变；无线充节点 disabled+support=0
（离线样本实证），相关件入镜像与否须裁剪定性，不得顺手启用。

CRC/protected：继承全集结论（kmi-check 6344/6344、vendor
unsigned ∩ protected = 0），本线未逐件重跑；55 件全 vendor
未签名，假设 (a) 下零拒载面。L0 v3 供应商闭包已含
bq27z561/sc8581/pm8941-pwrkey 三根，本清单是其 MCA/glink 全集
口径，非 L0 增量承诺。

## 供给（清单实证）

- 内核件：bq27z561（311,080 B）、sc8581_sy6541（170,248 B）、
  pm8941-pwrkey（29,000 B）双集在册；MCA 栈 vendor_dlkm 约
  30+ 件在册（business/buckchg/cp/protocol_pd/qc/wireless 等）。
  主线对应：bq27xxx compatible 与 onyx FDT 不匹配，sc8581/
  hl7603/MCA 无主线对应——厂商件路线，无替代件预备。
- 用户态：thermal-service.qti、mi_thermald 在册（Android 形态，
  Linux 不可直接用）；battery-guard 为自有设计（电压触发、
  fail-closed、独立于 UPower/logind），无现成供给，须自研+
  合成测试。PD 协商经 ADSP charger_pd，MCA↔ADSP glink 启用
  方式未知（ADSP 共享单点，重启可能断 SSH）。
- 参数锚点（离线样本）：电池 7550 mAh atl/lwn 双供、本机
  供应商未知；关机电压 3350 mV；JEITA 48 °C 降流/55 °C 停充；
  单电荷泵 sc8581 master；板级节点全在 dtbo overlay，overlay
  丢失则遥测整体缺失、guard 必须 fail-closed。本机采集
  charge_full/循环数不自洽，不得标定阈值或宣称衰减。

## 阻塞分级

| 目标 | 级别 | 主阻塞 |
|---|---|---|
| 充电遥测+guard（L0） | L0 IN，预备就绪待上机标定 | current_now 符号/capacity raw-fake/温度来源须对照 Android 标定（G-C2）；阈值须受控放电标定（G-C3），禁抄 3350 mV/yupei 数值上线；dtbo 合并 FDT 前提 |
| P1 熄屏 idle | L0 起、L1 验收 | DPMS off→on ≥10 次循环（G1）；hl7603 HBM 联动未定版禁改写；P1 电流本机未实测，不宣称续航 |
| suspend-to-RAM | L2/G6 单独立项，默认禁用 | PMIC PON/唤醒中断全集、RPMh/GDSC resume、vendor 模块 suspend 回调、ADSP 三 PD 状态保持、RTC/watchdog 全未知；G6 门禁（≥20 循环等）未过明示不支持挂起 |
| 快充 | L2 末单独评审，OUT 口径不变 | G-C7 未过：电荷泵使能、PD/QC 协商、JEITA、过放教训（yupei MCA 2.5 V，第三方）；首发只许 5 V 外部限流+有人值守，关机不停充唯一可靠动作拔线 |
| 无线充/反向充电 | 排除 | 节点 disabled+support=0，未装配，不设设计投入 |

## 边界

闭包为符号依赖口径，非 DT 供应商闭包；供给为清单存在性，
非可用性。遥测/guard 运行时、suspend 行为、U1 等同全部未证。
探针 NO-GO、UNVERIFIED 禁刷不变；一切上机电源实验须单独授权。
