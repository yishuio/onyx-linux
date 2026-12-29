# 相机 RAW 后置清单复核（2026-12-25，主机侧只读）

UNVERIFIED，未组镜像、未碰设备。承
[CAMERA_PREP_2026-12-25.md](CAMERA_PREP_2026-12-25.md) 与
[CAMERA_MODEM_EXCLUSION_2026-12-24.md](CAMERA_MODEM_EXCLUSION_2026-12-24.md)
冻结口径：RAW 抓取单独立项、L2 之后评估；可用相机排除、
不预承诺。本复核只重算闭包/供给并核主线传感器支持度，
不改变范围，探针 NO-GO、UNVERIFIED 禁刷不变。

## 闭包复算一致（本线实跑）

`scripts/l0-module-closure.py --only-roots`，根
`vendor_dlkm:camera / vendor_dlkm:cameramsger /
vendor_boot:camcc-tuna / vendor_boot:leds-qti-flash`：
**67 件 / 11,808,480 B**，missing 空，与预备清单逐字一致；
工具按 L0-OUT 规则 REJECT（camera/cameramsger/
leds_qti_flash 在 OUT 名单），属预期拦截，非闭包错误。
拖入面（TEE 簇、ICP remoteproc 链、mca 充电簇）口径不变。

## 供给计数两处归属更正（清单实算，原文档不覆盖）

`firmware/vendor-odm-manifest.tsv`（vendor_a 4,033 +
odm_a 2,162 条）重算：

- `lib64/camera/` **238 件 / 166,738,996 B 是 vendor+odm
  合计**（vendor 132 件 / 38,390,918 B + odm 106 件 /
  128,348,078 B），非预备清单所记「vendor 238 件」。
- CAMERA ICP 固件 **97 件 / 17,591,660 B 是 vendor+odm
  合计**（vendor 51 + odm 46），非「vendor 97 条」。
- 其余一致：odm camera 相关 1,152 条 / 1,266,939,544 B；
  三摄双供文件名在册（imx882 10 条、ov08f 8 条、
  ov20b40 8 条，含 eeprom/actuator 件），装配哪一供仍未知，
  文件名不得当装配定版。tuned 专有件不入包/镜像不变。

更正只影响归属口径，不影响「供给存在、无 Linux 管线可
消费」结论；后续引用以本复核为准。

## 主线传感器驱动支持度（公开检索，2026-12-25）

- IMX882 / OV08F / OV20B40：公开检索**无主线驱动命中**
  （检索无命中 ≠ 证明不存在，标未核实）。近名件不得混同：
  主线 `ov08x40`（OV08x40，X1E80100 CRD 在用）与 onyx
  超广 OV08F 是不同传感器，不得据此认定支持。
- MIPI CCS 通用驱动是理论路径（公开先例：IMX376 经 CCS
  在 SDM660/camss 上出流，lore.kernel.org 2026-12 系列）；
  三摄是否 CCS 兼容、寄存器/CCI 拓扑全未知，标推断，
  不构成 RAW 可行性证据。
- 主线 camss 无 SM8735 资源口径不变（伊蕾娜 2026-12-25
  复核：SM8735/Tuna 未见主线平台支持）；RAW 立项前置
  仍为 camss 平台资源 + 传感器驱动 + CSI/供电/reset
  拓扑 + 双供判别 + 隐私指示，五项缺一不开。

## 处置

维持后置：RAW 单独立项、L2 之后评估；可用相机排除。
L0/L1 继续执行排除论证负向检查（HAL 缺席、ICP 不自启）。
残余：三摄 CCS 兼容性、装配双供判别、ICP 选份规则、
tuning 再分发路径，全部未决。
