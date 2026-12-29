# 伊蕾娜补线结论落盘：传感器 SSC 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本地分级不变：**传感器 L2 可预备（等 H-PD-2）、L0 OUT**，本线不改分级、不阻塞真机三步。她已核对研究包 667 条目版为基准。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）传感器 SSC 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。本文件是此前相机/传感器合并落盘（ELAINA_CAMERA_SENSORS）之后传感器单线的细化，不覆盖旧文件。

## 1. 架构：非 AP 直连，sensor PD + libssc 链

- 【已验证（转达）】非 AP I2C/SPI 直连：Hexagon LPI/SEE QSH sensor PD 驱动算法与 registry，hexagonrpcd + FastRPC 文件 + libssc（QRTR/QMI/protobuf）+ iio-sensor-proxy D-Bus；AP suspend 时 hypervisor 禁直访。
- 本地对照：与本地登记同向——传感器在 ADSP SSC 后面，stock 链 `bin/sscrpcd`、`bin/pd-mapper`、`bin/adsprpcd`、`sns_reg_config`、`libsns_registry_skel.so` 在册，odm sensors/config 实数 64 件（vendor 3 件）；H-PD-2 仍 BLOCKED（有件、无 onyx 数据），suspend 默认禁用，转达 suspend 直访限制未实施未验。

## 2. 用户态：iio-sensor-proxy 3.9 四类，gyro 无 D-Bus

- 【已验证（转达）】iio-sensor-proxy 3.9（2026-03）SSC 支持 accel/ALS/proximity/compass，gyro 无 D-Bus；libssc 默认关、accel/proximity 默认关须显式启用。
- 本地对照：pin 求值 libssc 0.4.4、iio-sensor-proxy 3.9 且 `-Dssc-support=enabled`，桥接开箱可用（求值级）；hexagonrpc 0.5.0/qrtr 1.2/rmtfs 1.3 在 pin，pd-mapper/fastrpc 不在 pin。默认关/显式启用口径本地未复核，启用前须核对；gyro 缺口与旧落盘「陀螺与低功耗常开缺口更大」一致。

## 3. 先例：8550 实机、8650 查不到、8750 手机查不到

- 【已验证（转达）】SM8550 Pad6SPro sheng 四类实机；8650 查不到；8750 ADSP FastRPC non-secure-domain，手机实机查不到。
- 本地对照：先例不得冒充 onyx 验证；8750 non-secure-domain 形态不得预设 SM8735 同形态。

## 4. onyx 推断与未知项

- 【推断（转达）】SM8550 起无独立 SLPI，sensor PD 静态挂 ADSP；onyx 预期 accel/ALS/proximity/compass、gyro libssc 直连、无 IIO 节点。
- 【查不到（转达）】onyx 传感器芯片/config/registry、SM8735 compatible/PAS/保留内存、QRTR 服务号。
- 本地对照：本地闭包五根 29 件/2,106,208 B 在册（并集口径 42 件/2.89 MB 含指纹/NFC），唯一 protected 面原厂 rfkill；传感器芯片型号/config 逐项本地未登记，不得称已确认四类可用。推断只作预期，不构成接线/启用授权。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 架构 | sensor PD + hexagonrpcd/FastRPC/libssc/iio-sensor-proxy，非 AP 直连 | 转达已验证；本地 stock 链在册、H-PD-2 BLOCKED |
| 用户态 | proxy 3.9 四类、gyro 无 D-Bus、默认关须显式启用 | 转达已验证；本地 pin 求值级 |
| 先例 | 8550 sheng 四类实机，8650/8750 手机查不到 | 转达已验证；不得冒充 onyx |
| onyx 预期 | accel/ALS/proximity/compass，gyro 直连、无 IIO | 转达推断；芯片/config 未登记 |
| 未知 | 芯片/config/registry、compatible/PAS/QRTR 服务号 | 转达查不到；本地同样未采集 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 VoLTE/IMS、eSIM/UIM 两线，与 PCIe 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
