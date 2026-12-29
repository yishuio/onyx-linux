# 伊蕾娜补线结论落盘：modem 数据面 IPA 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。基带 L0/L1 OUT、只读枚举前置、移动数据后置、语音/IMS 排除，本线不改分级、不阻塞真机三步。伊蕾娜以研究包 658 条目版为基准核对。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）modem 数据面 IPA 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 驱动非空白、缺零售整链

- 【已验证（转达）】SM8550 IPA v5.5 compatible/寄存器配置（2023-11），SM8650 `qcom,sm8650-ipa` fallback `sm8550-ipa` + QRD DTS；SM8750 MPSS remoteproc RFC/PAS 有，`sm8750-ipa` 节点/零售数据查不到，不写支持。ishtar DTS 无 modem/IPA。此条细化此前「SM8650 以后 IPA 未上游」转达口径：8650 有 compatible/fallback 与 QRD 描述，但仍非零售整链验证，不得据此称零售数据可用。
- 【已验证（转达）】MHI 是 PCIe 外置 SDX 路线，内置 modem 走 remoteproc/rpmsg/SMP2P/rmnet DTS，MHI 成熟但错位。控制面 QRTR/QMI 与数据面 IPA/GSI/rmnet QMAP 分层：QRTR 服务 ≠ WDS ≠ IPA 包，「有信号没数据」是典型分层故障。
- 本地对照：onyx 基带闭包并集 77 件 / 14,788,664 B、MODEM-FW 530 文件 / 112,090,096 B 在册（供给 ≠ 可打包，PAS/carveout 未证）；候选 config `CONFIG_QRTR/MHI_BUS/RMNET` 均未设，入镜像前须补 config 并走 fragment/KMI 复核。本地未登记 SM8735 IPA compatible/地址/IOMMU/GSI 数值，不得抄 8650/8750 配置，也不得以 MHI 路线替代内置 modem 通路裁决。

## 2. 用户态与分层故障

- 【已验证（转达）】GSI loader 错则 `rmnet_ipa0` 不出；用户态 libqmi QRTR + ModemManager `qcom-soc` 可构建，qrtr-ns/rmtfs/tqftpserv/pd-mapper 缺一则服务不全/反复重启。UIM 双卡/DSDA 复杂，先单卡单 APN；VoLTE IMS 是另一线，数据 ≠ 电话。
- 【已验证（转达）】suspend/SSR 缺口：IPA runtime PM resume TX 停滞先例、s2idle 下行推送/来电短信唤醒仍 RFC。
- 本地对照：pin 求值 modemmanager 1.24.2、libqmi 1.38.0、libmbim 1.34.0、qrtr 1.2、rmtfs 1.3、tqftpserv 在 pin，仅 pd-mapper 不在 pin（求值级，未构建未运行）。`rmtfs` 本地三清单命中仍为 0，stock NV 文件服务形态未知；转达「守护进程缺一不全」不构成引入 rmtfs/tqftpserv 授权，引入即新设 NV 写面须先定版。只读枚举六门（通路裁决、NV 只读策略、射频不发射证明、脱敏口径、崩溃/回滚、config/DT 前置）缺一不开；单卡单 APN、数据与语音分线、suspend 默认禁用口径与本地一致。

## 3. onyx 推断与查不到项

- 【推断（转达）】onyx 为 X75，IPA 版本/compatible/地址/IOMMU/GSI 全查不到，配置不抄 8650/8750；固件本机私有，EFS/NV（modemst/fsg/fsc）唯一、丢失不可恢复，真机前必须备份（本线未执行）。
- 【查不到（转达）】SM8735 IPA 全部、SM8750 IPA 零售、SM8550/8650 零售数据完整链、双卡 QMI/Gunyah。
- 本地对照（口径修正）：X75 为转达推断、本地未证实，不得据此立项或套配置。EFS/NV 备份本地已推进：B 集五分区（persist、modemst1/2、fsg、fsc）已加密上云并回读一致、明文未落 VM，残余为口令单副本待抄存与手机明文文件夹待确认删除；不得称「未备份」，也不得因此放宽 NV 写面。固件 OEM 签名+PAS、自有提取 staging、镜像不内置口径不变。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| IPA 上游 | 8550 v5.5、8650 fallback+QRD，8750 节点/零售查不到，ishtar 无 modem/IPA | 转达已验证；细化此前口径，仍非零售整链 |
| 通路分层 | MHI 为外置 SDX 错位，内置走 remoteproc/rmnet；QRTR≠WDS≠IPA | 转达已验证；本地 config 未设、通路未裁决 |
| 用户态 | GSI loader 错则 rmnet_ipa0 不出，守护进程缺一不全，先单卡单 APN | 转达已验证；本地仅 pd-mapper 不在 pin，rmtfs 命中 0 不构成引入授权 |
| suspend/SSR | IPA resume TX 停滞、s2idle 唤醒仍 RFC | 转达已验证；本地 suspend 默认禁用 |
| onyx | X75 推断，IPA 数据全查不到，EFS/NV 须备份 | 转达推断；本地 X75 未证实，B 集已加密上云、口令待抄存 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 NFC 一线，与相机 CAMSS、GNSS/定位维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
