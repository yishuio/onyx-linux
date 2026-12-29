# ONYX 音频 / 充电离线参数（dtbo + vendor 模块，2026-12-24）

- 范围：主机侧只读。未碰设备、未刷写、未运行包内脚本；`dtbo.img` 仅从已核验 Fastboot 包选择性解出到临时目录解析，不打包、不分发专有二进制；电量计 unseal key 等敏感属性只记存在、不转录值。
- 证据等级：`已验证（本项目，离线样本）`——同版本官方样本 `OS3.0.303.0.WOLCNXM` 的 dtbo/vendor_boot DTB/vendor_dlkm 模块实测解析；与本机逐字节等同未证（U1 残余），Linux 功能验证仍为零，不得据此声称音频/充电在 onyx Linux 上可用。数值单位凡 dtbo 未自带说明者标注为「推定单位」。
- 可复现：`scripts/parse-dtbo-audio-charging.py <dtbo.img> [vendor_boot.img]`（标准库自写 FDT 解析），SHA256 `515ad958fee636403a85a82d9b82d520acb00d6b585d3d5057af14d6f6de1689`，实跑输出与下文一致。
- 样本：dtbo.img 18,874,368 B，SHA256 `d46764e47e28fc0ab3b63879abaae93979a741fa4ef2e0164d868968dc3a952b`（与并行 E 面板/触摸批一致）；单 overlay 440,076 B（`fd7c8a4c…cf1d70b`，1682 节点）。基底 vendor_boot DTB（Tuna，483,475 B）只有 SoC 级节点（LPASS macro、pmic_glink、sound `qcom,sun-asoc-snd`），板级功放/codec/充电节点全部由 dtbo fragment@20/22/48/54/58 注入——与面板/触摸同构：**UEFI 形态若只透传基底 FDT 而丢 dtbo overlay，音频与充电节点将整体缺失**，DT 发布设计须把 overlay 合并纳入（复核项，见 §4）。

## 1. 音频

### 1.1 功放配对关系基本定版（此前第一未知大幅收窄）

| 通道 | AW882xx | SIA91xx | 共享 GPIO |
|---|---|---|---|
| 左（channel 0） | `aw882xx_smartpa@34`（I2C 0x34，`sound-channel=0`，irq GPIO127） | `sipa_i2c_L@6C`（0x6c，`sound-name-prefix=SpkrLeft`）→ `si_pa_L`（`channel_num=0`） | reset GPIO124 两者共用；`spksw-gpio` GPIO183 |
| 右（channel 1） | `aw882xx_smartpa@35`（0x35，`sound-channel=1`，irq GPIO129） | `sipa_i2c_R@6D`（0x6d，`SpkrRight`）→ `si_pa_R`（`channel_num=1`） | reset GPIO128 共用 |

- **SIA 具体型号定版：`si,si_pa_type=sia9187`**（双节点一致），`si,is_digital_pa=1`。此前「SIA91xx 具体型号未知」关闭到 sia9187；主线仍无驱动，结论不变。
- AW882xx 两节点参数相同：`monitor-mode=hal_monitor`、`aw-cali-mode=none`、`aw-re-min=4000`、`aw-re-max=30000`（推定单位 mΩ，扬声器直流阻抗窗口）、`sync-load=1`、`dc-flag=0`、`pll-check-disable`。校准模式 none 意味着不依赖产线 Re 校准值，与 `aw882xx_acf.bin`（模块字符串实证固件名）共同决定调音。
- 配对推论（`理论兼容`，由共享 reset/spksw + 通道编号同构推导）：每声道为一颗 AW882xx + 一颗 SIA9187 组合驱动（串联/并联/分频关系仍 `未知`，须 mixer overlay/ACDB 判别）。「先点亮一颗功放」实验仍须低增益单通道——共享 reset 意味着复位一颗会同时复位同声道另一颗。
- AW882xx 具体 PID 仍 `未知`：模块 `aw882xx_dlkm.ko`（332,280 B）字符串含 8 个已支持 chip id 的 detected 日志（1852/2013/2055/2032/2071/2113/2116/2308），onyx 实际是哪颗只能上机读 chip id 或从 ACF 内容判别。注意 2308 即主线评审中的 aw88461 PID——若 onyx 恰为 2308，主线路径显著缩短，但**不得据候选列表宣称**。
- SIA 模块字符串含 sia9175/9177/917x/9187/9195/9196/9197x 家族表与 `sia91xx_L/R`、`request_firmware`——SIA 亦需固件文件，文件名未在字符串中明示（`未知`，待 vendor 分区清单；本批只有 vendor_dlkm 提取，vendor/odm 未解包，ACDB/mixer/PAL/ACF 文件清单仍缺，G-A1 未关闭）。

### 1.2 WCD9378

- dtbo fragment@48：`wcd9378-codec`（`qcom,wcd9378-codec`，okay），`qcom,split-codec=1`、`qcom,wcd-mode=1`；TX slave 在 va-macro SoundWire（reg `<16 0x1170303>` 推定为设备号+class），RX slave 在 rx-macro（reg `<16 0x1170304>`），与 mobile 熔丝双设备形态吻合；dtbo 内无 `sdca` 字样——mobile（non-SDCA）推定加强，仍非熔丝实证。
- 供电：`cdc-vdd-buck` 1.8 V/650 mA（推定单位 µA 电流上限）、`cdc-vdd-rxtx` 1.8 V、`cdc-vdd-io` 1.2 V，均 `lpm-supported=1`，on-demand 仅 buck、static 为 rxtx+io；micbias1–4 均为 2750 mV，`cdc-vdd-mic-bias-current=40055`（推定 µA）。
- `qcom,swr-tx-port-params`、`tx/rx_swr_ch_map` 全表在 dtbo 内（通道映射原始数据已可离线引用，本文不转录全表，解析脚本可复现）。
- WCD939x codec 与 tx/rx slave 均为 disabled，与此前枚举一致（公共超集，未装配）。

### 1.3 模块组与加载顺序（vendor_dlkm modules.load 实测）

音频块顺序：`q6_notifier → spf_core → audpkt_ion → gpr → audio_pkt → q6 → adsp_loader → audio_prm → q6_pdr → pinctrl_lpi → swr → swr_ctrl → snd_event → wcd_core → mbhc → sdca_registers → typec_analog_acc → wcd9xxx → stub → (cs35l43/fs19xx 公共超集) → aw882xx → (tas25xx/tfa98xx 超集) → sia91xx → sia91xx_tuning → machine → swr_dmic/swr_haptics/hdmi → lpass_cdc_{wsa2,wsa,va,rx,tx} → lpass_cdc → (wsa884x/wsa883x/wcd938x/wcd939x 超集) → wcd9378 → wcd9378_slave → lpass_bt_swr`。modules.load 共 556 行含重复块（多配置拼接），实际加载以 modprobe 依赖为准；超集模块存在不等于装配（同既有原则）。

## 2. 充电

### 2.1 电池身份（此前根本缺口部分关闭）

- `bq,charge-full-design=7550`（推定 mAh）——设计容量 7550 mAh。电量计 `bq27z561_standlone@55`（0x55，`ti,bq27z561_master`，ok），`ic_role=0`、`resistance-id=100000`、`cycle_th=400`、`soh_th=92`、`support_new_soc_smooth`；unseal key 属性存在（不转录，禁止解封操作，见既有禁止项）。
- 双电芯供应商参数：`batt_para` 含 `atl`（temp_para1）与 `lwn`（temp_para2）两套，global 参数为 lwn 一套——本机是哪家电芯 `未知`（须只读采集判别），两套 FV 相差约 20 mV，**不得混用**。
- 满充电压量级：normal FV 4440–4480 mV（atl）/4460–4500 mV（lwn），FFC FV 4525–4550 mV，global FFC 4580 mV；`max_vbat=4570`、`recharge_vbat=4350`、`min_vbat=3000`、`max_vbat_threshold=4500`（推定 mV）。`qcom,shutdown-voltage=3350`（mca_qcom_subpmic_proxy）——与 yupei battery-guard 3.3 V 量级互证，onyx 低电守护阈值可锚定 3.35 V 原厂关机电压（仍须曲线标定，G-C3 不变）。

### 2.2 快充策略参数（只记录，不解禁）

- `mca_strategy_quick_charge`（ok）：`max_power=90000`（推定 mW，即 90 W 量级）、`support_mode=7`；分段电流 `div_single_curr=[4500,11000,15600]`、`div_max_curr=[5000,12000,15600]`（推定 mA，电池侧）；QC3 上限 9.5 V/2.5 A、QC3.5 10 V/2.2 A，`qc_normal_charge_fv=4500`。
- JEITA/温度分段（buck 与 quick 两套表，温度推定 °C）：15–20 / 20–35 / 35–40 / 40–48 °C 为 FFC 允许带，48 °C 以上大幅降流（约 3.2–3.6 A、FV 4060 mV），55 °C 以上停充（buck 表）；低温 0–5/5–10/10–15 °C 阶梯限流。`ffc_temp_low=15`。这些是原厂标定表，Linux 侧只读引用作守护阈值依据，**禁止改写**（既有禁止项）。
- buck 输入限流表：SDP 500/CDP 900/DCP in 1500/PD in 1600/HVDCP3.5 in 1600（推定 mA）；`chg_pd=3000`、`chg_hvdcp3=3600`。首发 5 V 外部限流形态与 SDP/CDP 档位天然兼容。
- `mca_platform_cp`：`cp-num=1`、`cp-dir-list=cp_master`——单电荷泵。`mca_vbat_ovp_mon`（ok）：FFC 4570/normal 4520 mV、迟滞 15 mV，global 4470/4420。`mca_ibat_ocp_mon` disabled。
- 无线：basic/quick wireless、platform_wireless、wireless_revchg 全部 disabled，`support_wireless=0`、`support-wls=0`——**再次实证无无线充电装配**；但 FOD 参数表（nu1652/sc96281）与 wireless 模块为公共超集残留，不得据此宣称支持。

### 2.3 sc8581 / hl7603

- `sc8581_master@6f`（0x6f，ok，`ic_role=0`）：`bat-ovp-threshold=4750`、alarm 4650；`bus-ovp=[21000,11000,6000]`、`usb-ovp=[21000,14000,7500]`、`bus-ocp=[5000,5850,5000]`、`out-ovp=5000`（推定 mV/mA）；cp-int GPIO190、cp-nlpm GPIO126。模块字符串含 `cp_sc8581`、CBOOT SHORT/OPEN、IBUS/VBUS/PMID2 保护——定性为电荷泵本体（`理论兼容`加强，仍非 datasheet 实证）；`SC8581_MASTER/SLAVE` 与 `SY6541_VENDOR` 字符串提示双供/主从形态，本机单颗 master（cp-num=1 互证）。
- `hl7603@77`（0x77，无 status 即默认启用）：仅 `vout_threshold=3400`（推定 mV）。模块 `description=hl7603 boot_bypass driver`，字符串含 `hl7603_panel_notifier_cb`、`MCA_EVENT_PANEL_HBM_STATE_CHANGE`、`hbm_vout_threshold`、`boost_bypass`——**角色判别新证据：与面板 HBM（高亮模式）联动的 boost/bypass**，大概率为显示供电升压而非 PA/OTG（`理论兼容`，consumer phandle 未在 dtbo 中找到直接引用，仍待确认）。既有禁令不变：角色确认前禁止改写电压/使能；且新增耦合——显示 bring-up 须考虑 hl7603 与 HBM 的联动，误操作可能影响面板供电。

### 2.4 MCA 节点全景与热

- fragment@20 共 38 个 MCA 相关节点：23 ok、7 disabled（wireless 组、loadsw、business_misc、ibat_ocp 等），余为参数子节点。`mca_protocol_pd_class support_mode=4`、`mca_qcom_pd_protocol`（`mca,adsp_pd_protocol`，ok）——PD 协商确经 ADSP charger_pd，与基底 DTB `pmic_glink` 的 `msm/adsp/charger_pd` protection-domain 互证；基底中 `mca,adsp_glink` 与 `qcom,battery_charger` 均为 disabled，dtbo 未改其状态——MCA 与 ADSP 的 glink 通道启用方式仍 `未知`（可能由驱动动态处理，不得假设）。
- `charger_therm` 热区：pm7550ba ADC 通道，trip 125 °C passive（推定 m°C 125000）——这是 PMIC 侧保护阈值，不是电池温度阈值，守护逻辑不得混用。`mca_charger_thermal wired_thermal` 为 600 B 二进制表（只记 SHA256 `1ffa831a…de23`，不转录）。

## 3. 对既有结论的修正/关闭

| 项 | 此前 | 本批后 |
|---|---|---|
| SIA 型号 | 未知 | **sia9187 定版**，digital PA，SpkrLeft/Right |
| 功放分工 | 第一未知 | 配对定版（每声道 AW+SIA、共享 reset）；串并联关系仍未知 |
| AW PID | 未知 | 仍未知，候选 8 个（含 2308） |
| 电池容量 | 未知（根本缺口） | **7550 mAh 设计容量**，双供应商 atl/lwn，本机供应商未知 |
| 关机电压 | 借 yupei 3.3 V | 原厂 `shutdown-voltage=3350` mV 锚点 |
| hl7603 角色 | PA/OTG/其他三选一 | 倾向面板 HBM boost/bypass（新证据，未定版） |
| 无线充 | 无证据 | dtbo 全 disabled + support=0，**实证未装配** |
| WCD 熔丝 | mobile 推定 | split-codec + 双 slave + 无 sdca 字样，推定加强 |

## 4. 残余未知与下一步

- vendor/odm 分区未解包：ACDB、mixer overlay、PAL 配置、`aw882xx_acf.bin` 实际文件、SIA 固件文件名、ADSP 固件清单仍缺（G-A1 未关闭）。下一步离线动作：从 super 选择性提取 vendor 分区文件清单（只读、只记清单与哈希，专有内容不转录），与本批 dtbo 参数拼齐 G-A1。
- 本机身份待只读采集：AW chip id、电芯供应商（atl/lwn）、hl7603 consumer 确认。
- DT 发布复核：音频/充电板级节点全在 dtbo overlay，UEFI DT 透传方案必须证明 overlay 合并完整（fragment@20/22/48/54/58 逐项核对），否则 vendor 模块 probe 将大面积失败。
- 一切安全门禁（G-A/G-C）与禁止项不变；本批参数只作只读依据，不构成快充/功放实验授权。

## 5. vendor/odm 清单指针（2026-12-24 并行 W）

§4 所缺清单已补：[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)——odm Fluence/sia 两套 ACDB、mixer overlay static/dynamic、`odm/firmware/aw882xx_acf.bin` 与 `sipa.bin` 实证、odm PAL 配置定版，双功放同路径协同（控件名级）。G-A1 清单部分关闭，选套逻辑/保护参数/PID/ADSP 固件镜像仍未关，门禁不变。
