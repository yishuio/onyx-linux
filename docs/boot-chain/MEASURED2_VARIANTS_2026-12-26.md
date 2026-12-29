# 实测更新变体二（2026-12-26）

依据 `LIVE_COLLECT3_2026-12-26.md` 全量补采双采，把无线、相机、音频、充电/电源热四变体的样本级标注升级为本机实测，重组装静态验收。零写入、未上机，产物 UNVERIFIED 禁刷，研究包攒批未重打包。原变体未改，新产物 `artifacts/measured2-20261226-UNVERIFIED/`（四份 `*-measured2.dtsfrag` + 各变体 boot.img/DTB/manifest）。Image/initrd 复用原变体只换 DTB，组装走 `firstboot-dryrun.py --allow-borrowed --dts-append`，dtc 1.7.0 本地解包。

## 更新内容

- **无线**：WCN7750 本机装配定版（live DT `qcom,wcn7750`→icnss2 绑定、模块 `qca_cld3_wcn7750`）；PCI 空=集成式，WCN7850/786x 猜测作废。蓝牙 `qcom,wcn7750-bt`（bt_tuna）同步升级实测。节点仍 disabled，固件供给缺口不变。
- **相机**：cam-sensor0/1/2+csiphy0-4 本机绑定；IMX882/OV08F/OV20B40 双供清单实证（actuator GT9764BER、eeprom GT24P128F/GT24P64F 入注释），**装配厂家仍未判别**，LYT-600 无本机证据不写入。节点仍 disabled，驱动硬阻塞不变。
- **音频**：声卡 `tuna-mtp-snd-card`；wcd9378 与 wcd939x 双节点双模块，**exact codec 仍未判别**，新增 `qcom,wcd939x-codec` disabled 节点与 9378 并列；aw882xx@0x34/0x35 本机已绑定，sia91xx@0x6c/0x6d 未绑定（装配未证，节点保留 disabled 不删）。触控段同步 LIVE_COLLECT2 实测标注。
- **充电/电源热**：bq27z561@0x55 电量计绑定 + sc8581@0x6f 充电泵 + hl7603@0x77 本机装配，新增三 disabled 节点（`ti,bq27z561`/`southchip,sc8581`/`onyx,hl7603-unverified`，compatible 为占位未证）；sc8541/sc7601 仅供给集不建节点。thermal 本机 74 区覆盖样本计数。battery-guard 标定前不接线不变。累积段 NFC/震动同步实测一更新（删 st21/sih 节点）。

## 验收（四变体均 19/19，布局候选 SAFE）

| 变体 | DTB | boot.img | SHA256 前缀 |
|---|---|---|---|
| wifi | 4,940 B | 7,845,888 B | `4ddd75c5…032` |
| camera | 5,228 B | 8,435,712 B | `4fc062e7…97c` |
| audio | 5,590 B | 7,124,992 B | `13ace048…f3f` |
| powerthermal | 5,632 B | 8,632,320 B | `3073261d…296` |

DTB 反读核对：compatible 只剩实测/未判别并列项（wcn7750、imx882/ov08f/ov20b40、wcd9378+wcd939x、aw882xx、sia9187 未绑定保留、bq27z561/sc8581/hl7603），无 `st,st21nfc`、无 `silicon,sih_haptic_688X`。

未判别保持未判别：相机装配厂家、exact audio codec、sia91xx 装配、充电 compatible 占位。驱动/固件门禁与首启 no-go 不变。
