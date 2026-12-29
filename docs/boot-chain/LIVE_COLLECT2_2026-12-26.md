# 真机只读补采二（2026-12-26）

用户确认只读补采，通道恢复后经 Termux SSH + su 只读双采。零写入、未重启、未刷写、未进 fastboot。原始件私有存 `backups/live-collect2-20261226-private/`（700/600，不入研究包）；身份类字段（指纹 uid 等）只在原始件内，未录入本文。

双采一致性：主采各 1547 行，静态部分（前 1471 行）逐字一致 SHA256 `ff54e4d8…cf13`，差异仅 dmesg 尾部实时日志；定向采差异仅中断计数与 dmesg 行；GPIO 电平双采逐字一致 `27b04a84…e3e6`。

## 触控（本机实测，关闭样本级标注）

- 节点 `spi@a90000/novatek@0`，compatible `novatek,NVT-ts-spi`，status ok，reg 0，spi-max-frequency 19.2 MHz。
- irq-gpio = GPIO78（flags 0x2008）；lcd_id-gpio1 = GPIO27，lcd_id-gpio2 = GPIO46。
- 子节点 mp-criteria 5998 / 5999。
- 驱动已绑定：spi4.0 modalias `spi:NVT-ts-spi` driver `NVT-ts`；input 设备 `NVTCapacitiveTouchScreen`；中断 msmgpio 78 `xiaomi_tp` 活跃计数。
- dmesg 实测固件文件名 `novatek_nt38771_o10u_fw_csot.bin`，fw_ver 0x35，PID 0x5998。**触控/面板供应商为 CSOT**，非天马。

## 面板 GPIO 电平

- GPIO27（lcd_id1）：in high，func0，no pull。
- GPIO46（lcd_id2）：in low，func0，no pull。
- 与 CSOT 固件文件名互证；此前 tm/csot 待定关闭为 **CSOT**。伊蕾娜转达的「天马」口径与本机实测不符，以本机为准。
- 两块 panel 节点（36_02_0b / 42_02_0a）live tree 均无 status 属性，选供仍以 ABL cmdline 为准（既有结论不变）。

## NFC 装配判别

- 节点 `i2c@a80000/nq@28`，compatible `qcom,sn-nci`，reg 0x28，status 无（默认 ok）。
- qcom,sn-irq = GPIO55，sn-ven = GPIO114，sn-clkreq = GPIO115，sn-szone = enable；interrupts <55 0>。
- 驱动已绑定 i2c 0-0028 `sn-nci` driver `qcom,sn-nci`；`vendor.nfc_hal_service` running，`nfc.initialized=true`。
- **本机 NFC 为 NQ/sn-nci 栈，不是 ST21**；样本 st21nfc 不匹配口径关闭，NFC 变体应按 sn-nci 重估。

## 震动装配判别

- 两节点都在 live tree 且 status ok：`aw8697_haptic@5A`（compatible `awinic,awinic_haptic`）与 `sih6887_haptic@6B`（compatible `silicon,sih_haptic_688X`），共用 irq GPIO135、reset GPIO38。
- 实际绑定：i2c 5-005a `awinic_haptic` driver 已绑定、input 设备 `awinic_haptic` 存在、中断名 `aw86927`；5-006b `sih_haptic_688X` 无 driver。
- **本机震动为 AW8697/AW86927**，SIH6887 未装配。

## 指纹装配判别

- 节点 `xiaomi_fingerprint`，compatible `xiaomi,xiaomi-fp`，status ok，gpio_irq = GPIO131，vendor_names `O10U_n2_113_311`。
- 属性实测：`persist.vendor.sys.fp.vendor=goodix_fod`，module `ofilm`；odm 双 HAL 文件都在，但实际选用 Goodix。
- **本机指纹为 Goodix FOD（ofilm 模组）**，jiiov 未装配。uid 等身份字段未录。

## 影响

- 触控、NFC、震动、指纹四个变体的样本级/双供未知标注可升级为本机实测装配；驱动缺口结论不变（ACK 无 NVT-ts-spi、sn-nci 需重估、AW8697/Goodix 无对应驱动）。
- 研究包攒批，本次未重打包。产物仍 UNVERIFIED 禁刷，首启执行仍等用户针对那一步明确确认。
