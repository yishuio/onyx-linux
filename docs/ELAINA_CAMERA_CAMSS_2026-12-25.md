# 伊蕾娜补线结论落盘：相机 CAMSS 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。相机 RAW 后置、可用相机排除，L0/L1 OUT，本线不改分级、不阻塞真机三步。伊蕾娜以研究包 661 条目版为基准核对。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）相机 CAMSS 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. CAMSS 代际进展

- 【已验证（转达）】SM8550 CAMSS v6.15/2026-02 stable（Gen2、CSID780/VFE780、raw RDI）；SM8650 match 8550、新增 v3 binding/TPG 2026-11；SM8750 官方 v8 2026-12-02（CSID980/VFE980、6 CSIPHY、CCI/MCLK、QRD/MTP S5KJN1）与 Y700 Gen4 v2（s5kjns+gc08a8 libcamera 全分辨率 30fps）两路线并行，合入/零售验收均未确认。
- 本地对照：本地登记 iris compatible 至 sm8750/milos、无 SM8735 资源，CAMSS 代际/CCI 本地未采集；相邻代 v8/v2 路线与参考板 sensor（S5KJN1/s5kjns/gc08a8）不得套 onyx，合入未确认不得称主线已支持。

## 2. IFE/OPE/ICP 与专有链

- 【源码依据（转达）】IFE/OPE/ICP 全是 2026 RFC/补丁：ICP HFI very loose RFC 缺 YAML/uAPI，OPE 先例在 Agatti QRB2210 非手机；不承诺 HDR/MFNR/EIS/AI3A/人像调校，CAMX CHI 直通专有。
- 本地对照：本地 CAMERA ICP 固件 97 件/17,591,660 B（vendor+odm 合计 51+46）在册供给≠可打包/可加载，`lib64/camera/` 238 件亦合计口径；RAW 五前置缺一不开、单独立项 L2 后评估，可用相机排除不变。

## 3. onyx 推断与 sensor 第一关

- 【推断（转达）】onyx 第一阶段 CSIPHY/CSID/VFE RDI Bayer + libcamera Soft ISP，前提 CAMSS 代际/CCI/sensor 供电复位/MCLK/OIS/VCM/EEPROM/Gunyah EL1 可见。sensor 是第一关：主摄 LYT-600、前置 OV20B 主线驱动查不到，超广型号未确认；uncalibrated tuning 只是 bring-up，色彩/AWB 须逐 sensor+镜头调。
- **本地口径修正**：onyx 样本登记主摄 IMX882、超广 OV08F、前摄 OV20B40 双供，以本地为准；LYT-600 未本地证实不得立项，超广型号本地已登记 OV08F 不得称未确认。本地公开检索三颗均无主线驱动命中，主线 `ov08x40` 与 OV08F 不同传感器不得混同；双供前摄选份须个体判别。闭包 67 件/11,808,480 B 复算一致，运行时零验证。
- 【查不到（转达）】SM8735 compatible/代际/CCI、LYT/OV20B/超广驱动、供电/OIS/EEPROM、ICP 固件 PAS/Gunyah、8750/8650 IFE 合入。
- 本地对照：供电/OIS/VCM/EEPROM、CCI/MCLK、EL1 可见性本地均未采集未验，Soft ISP 路线只作后置评估不构成立项；tuning 未校准不得当可用相机验收。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| CAMSS | 8550 Gen2 stable、8650 match+v3/TPG、8750 官方 v8 与 Y700 v2 两路线 | 转达已验证；合入/零售验收未确认，SM8735 查不到 |
| IFE/OPE/ICP | 全 2026 RFC/补丁，ICP 缺 YAML/uAPI，CAMX CHI 专有 | 转达源码依据；本地 ICP 固件在册供给≠可加载 |
| onyx 第一阶段 | RDI Bayer + libcamera Soft ISP，sensor 第一关 | 转达推断；本地 RAW 后置、可用相机排除不变 |
| sensor | 转达称 LYT-600/OV20B/超广未确认 | **本地修正**：IMX882/OV08F/OV20B40 双供，LYT-600 未证实 |
| 查不到 | SM8735 代际/CCI、供电/OIS/EEPROM、ICP PAS/Gunyah、IFE 合入 | 转达查不到；本地同样未采集 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补震动马达一线，与 NFC、指纹维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
