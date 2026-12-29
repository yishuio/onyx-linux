# 实测更新变体（2026-12-26）

依据 `LIVE_COLLECT2_2026-12-26.md` 真机只读双采，把触控、NFC/震动、指纹、DPU 四变体的样本级/双供未知标注升级为本机实测，重组装静态验收。零写入、未上机，产物 UNVERIFIED 禁刷，研究包攒批未重打包。原变体文件未改，新产物在 `artifacts/measured-20261226-UNVERIFIED/`（含四份 `*-measured.dtsfrag` 与各变体 boot.img/DTB/manifest）。内核 Image 与 initrd 复用原变体（只换 DTB 节点/标注），组装走 `firstboot-dryrun.py --allow-borrowed --dts-append`，dtc 1.7.0 本地解包。

## 更新内容

- **触控**：`spi@a90000/novatek@0` `novatek,NVT-ts-spi` reg0 19.2MHz 本机实测，irq GPIO78、lcd_id GPIO27=high/GPIO46=low、固件 `novatek_nt38771_o10u_fw_csot.bin` PID 0x5998 写入注释。GPIO/pinctrl/clocks 引用仍不转写（无 SM8735 tlmm/gcc 数据，靠遗留状态）；ACK 无驱动结论不变。
- **NFC**：本机为 NQ 栈 `i2c@a80000/nq@28` `qcom,sn-nci` reg 0x28，sn-irq GPIO55/sn-ven GPIO114/sn-clkreq GPIO115（注释）；**删除 `st,st21nfc` 节点**，ST21 路径作废。节点仍 disabled。
- **震动**：本机装 AW8697（`awinic,awinic_haptic` 已绑定，reset GPIO38/irq GPIO135）；**删除 SIH6887 节点**（树中在但未绑定/未装配）。节点仍 disabled，无 ACK 驱动不变。
- **指纹**：本机装 Goodix FOD（ofilm 模组，`xiaomi,xiaomi-fp` gpio_irq GPIO131，vendor_names `O10U_n2_113_311`）；jiiov 未装配。节点仍 disabled，无驱动/TEE 结论不变。
- **DPU**：面板供应商 **CSOT** 实测关闭（GPIO27 high/GPIO46 low + 触控固件 csot 名互证，天马口径作废）；DDIC/init/DSC 参数仍未知，节点仍 disabled，simpledrm 非首启判据不变。

累积 fragment 中 NFC/震动段在 fingerprint/dpu 两变体里同步更新；WiFi/蓝牙/GPU 等未补采段保持样本标注不变。

## 验收（四变体均 19/19，布局候选 SAFE）

| 变体 | DTB | boot.img | SHA256 前缀 |
|---|---|---|---|
| touch | 4,987 B | 6,600,704 B | `e01fd30e…ce8b` |
| nfcvib | 5,164 B | 8,370,176 B | `2406750f…399` |
| fingerprint | 5,448 B | 8,370,176 B | `ff92cdd0…a5` |
| dpu | 5,472 B | 9,287,680 B | `4c6bb45c…e51` |

DTB 反读核对：四变体 compatible 只剩实测装配（novatek / sn-nci / awinic / xiaomi-fp / mdss panel），无 `st,st21nfc`、无 `silicon,sih_haptic_688X`。touch DTB 大小与原变体相同（仅注释升级）；其余因删未装配节点变小。

驱动缺口与首启门禁不变：识别门禁解除四项，绑定/固件/DDIC 仍是瓶颈。首启执行仍等用户针对那一步明确确认。
