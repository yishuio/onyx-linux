# LIVE_COLLECT3 — 真机只读全量补采（2026-12-26）

用户确认一次性全采集。经 Termux 通道 su 只读双采，零写入、未重启、未刷写。
主采各 974 行，diff 仅 thermal 温度、电池电压/电流/温度、gpubusy 计数；
补采各 136 行 diff 一致。身份字段（序列号/IMEI/MAC）未采集。
原始件私有存 `backups/live-collect3-20261226-private/`（700/600），不入研究包。

## 本机实测结论

- **无线：WCN7750 定版**。live DT `/soc/qcom,wcn7750`（`17110040.qcom,wcn7750 -> icnss2`）、
  `/soc/bt_tuna qcom,wcn7750-bt`、已加载模块 `qca_cld3_wcn7750`+`icnss2`。
  PCI 总线为空——集成式平台设备，无 PCI ID 可采；WCN7850/786x 猜测作废。
- **相机**：cam-sensor0/1/2 三路（cci0/cci1）+ csiphy0-4 已绑定。
  vendor 库双供清单：主摄 IMX882（ofilm/aac）、超广 OV08F（aac/sunny）、
  前摄 OV20B40（aac/sunny），actuator GT9764BER、eeprom GT24P128F/GT24P64F。
  库清单是供给集，本机装配哪家仍未判别（frontMain vendorID=10 映射未知）；
  LYT-600 无本机证据。
- **音频**：声卡 `tuna-mtp-snd-card`；DT 同时有 wcd9378-codec 与 wcd939x-codec
  及各自 slave 节点，模块 wcd9378/wcd938x/wcd939x 均已加载——exact codec 仍未判别。
  功放 aw882xx@0x34/0x35 已绑定；sia91xx@0x6c/0x6d i2c 未绑定（模块 sia91xx_dlkm 在）。
- **充电/电量**：bq27z561@0x55 电量计已绑定、sc8581@0x6f 充电泵、hl7603@0x77；
  电池 `O10U_7550mah_90w` Li-poly；UCSI PD/PPS。模块另有 sc8541/sc7601（供给集）。
- **传感器**：AP 侧 IIO 只有 pmk8550 VADC 与 glink-adc；传感器在 ADSP SSC 后
  （qti_qmi_sensor_v2、sensors HAL 运行中），exact IMU/磁力计型号仍未判别。
- **显示/framebuffer**：无 fbdev（/proc/fb 空）；DRM DSI-1 connected，
  模式 1280x2772@144vid 与 @120vid；reserved-memory 有 splash_region（无 compatible）。
  framebuffer live 参数仍无直接来源，借用值维持已知放行。
- **watchdog**：无 /sys/class/watchdog 设备；DT 只有 hypervisor `qcom,gh-watchdog`，
  模块 gh_virt_wdt/qcom_wdt_core 在。
- **USB**：dwc3@a600000（msm-dwc3）、hsphy@88e3000 `qcom,usb-snps-eusb2-phy`、
  ssphy@88e8000 `qcom,usb-ssphy-qmp-dp-combo`、eusb2-repeater@pm7550ba；
  typec port0 host/device 双角色，UDC a600000.dwc3。
- **GPU**：Adreno825，DT `qcom,adreno-gpu-gen8-6-0`，max_gpuclk 1.162 GHz，kgsl 已绑定。
- **UFS**：SK hynix `HN8T271EJKX152` rev X004，6 LUN（sda-sdf），
  ufshc@1d84000 + ufsphy `qcom,ufs-phy-qmp-v4-niobe` 已绑定。
- **thermal**：74 区（tsens0-3 `qcom,tsens-v2` 已绑定 + PMIC temp-alarm + 板级
  batt/charger/conn/display/flash/cpu_therm 等），policy step_wise。
- **input**：gpio-keys、pmic_pwrkey/resin/bark、NVTCapacitiveTouchScreen、
  awinic_haptic、耳机 jack/button。无指纹 input 设备。
- **platform 绑定清单**：582 条已绑定（原始件内），DT 关键词节点 194 条。
- **其他 i2c/spi**：sn-nci@0x28 NFC、aw21024 LED@0x30、fsa4480@0x42×2、
  awinic_haptic@0x5a、sih_haptic_688X@0x6b 未绑定、ir-spi、NVT-ts-spi。
  PMIC 群：pmk8550/pm7550ba/pm8010/pm8550ve/vs/pmd802x/pmg1110/pmr735d/pmxr2230。

## 仍未判别（不升级为不存在）

相机三摄装配厂家、exact audio codec（9378/939x）、传感器 exact 型号、
framebuffer live 参数、DDIC 型号。需 EEPROM/校准读取或拆机级证据，超出只读 sysfs 范围。

产物 UNVERIFIED 禁刷；研究包攒批，本文档入包、原始件不入包。
