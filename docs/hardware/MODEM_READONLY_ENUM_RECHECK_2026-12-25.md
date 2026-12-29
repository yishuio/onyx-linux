# 基带只读枚举预备复核（2026-12-25，主机侧）

UNVERIFIED，未组镜像、未碰设备、未启动 MPSS。承
[MODEM_CELLULAR_PREP_2026-12-25.md](MODEM_CELLULAR_PREP_2026-12-25.md)
与 [CAMERA_MODEM_EXCLUSION_2026-12-24.md](CAMERA_MODEM_EXCLUSION_2026-12-24.md)
冻结口径：基带 L0/L1 OUT、只读枚举单独立项前置、移动数据
后置、语音/IMS/紧急呼叫排除。本线只复算闭包/供给、核 pin 内
用户态件、把「只读枚举」拆成可销账的门，不改变范围，
探针 NO-GO 不变。不读身份信息，不枚举 SIM/IMEI/IMSI。

## 1. 闭包与供给复算（本线实跑）

- 四组闭包重跑与登记逐项一致：数据面 63、控制面 18、
  MPSS PAS 25、MHI 29，并集 **77 件 / 14,788,664 B**，
  缺提供方 0（`depends-edges.tsv` 1200 边 +
  `ko-manifest.tsv` 925 件）。来源拆分 vendor_dlkm 38 +
  vendor_boot 39 是去重偏好口径：并集内多件在两处同名
  同大小（如 dwc3-msm、qcom_glink），换偏好拆分即变、
  总体积不变，引用时不得把拆分当供给结论。
- MODEM-FW 清单口径成立：**530 文件 / 112,090,096 B**
  （另有 1011 目录行）；`modem.bNN` 分段 34 件 /
  76,581,587 B，`modem.mdt`、`modem_dtb.mdt`、
  `image/bonito/qdsp6m.qdb` 在册。供给存在 ≠ 可打包，
  分段完整性/PAS 认证/carveout 未证不变。
- `rmtfs` 三清单（vendor/odm、独立镜像、ko）命中仍为
  **0**；stock 共享 IPC 件在册：`bin/pd-mapper`、
  `bin/qrtr-ns`、`bin/qrtr-cfg`、`bin/qrtr-lookup`、
  `bin/qmipriod`、`bin/tftp_server`（只记清单）。
  NV 远程文件服务形态（tftp_server 兼任 / MPSS 直读 /
  其他）仍未知，是只读枚举立项前必查项。
- 候选 config 实查（fragment 与 stock 两份 `.config`
  一致）：`CONFIG_QRTR`、`CONFIG_MHI_BUS`、
  `CONFIG_RMNET` 均未设，`CONFIG_RPMSG=y`。
  即控制面模块即使入镜像，QRTR 传输层在候选内核里
  也不存在；补 config 属候选变更，须走 fragment/KMI
  复核，不得在枚举立项时顺手加。
- DT 侧已有基底：`mpss_region@88100000` 205 MiB +
  `q6_mpss_dtb_region` 0.5 MiB reserved-memory 定版
  （承 RESERVED_MEM）；MPSS remoteproc 节点本体、
  PAS 认证路径、崩溃恢复在运行时 FDT 中的形态未核，
  与 L0「运行时 FDT 须含 dtbo 合并」同一残余。

## 2. 用户态阻塞降级（pin 实测）

便携 Nix 2.36.1 对项目 pin（nixpkgs `b0447f79…`，
aarch64-linux）求值：

| 包 | pin 内版本 |
|---|---|
| modemmanager | 1.24.2 |
| libqmi | 1.38.0 |
| libmbim | 1.34.0 |
| qrtr | 1.2 |
| rmtfs | 1.3 |
| tqftpserv | 1.1-unstable-2025-08-01 |
| pd-mapper | 不在 pin（null） |

即原清单「Linux 侧无对应供给」须收窄：Android HAL/RIL
栈无对应供给不变，但 QMI/QRTR 开源用户态（ModemManager
+ libqmi + qrtr/rmtfs/tqftpserv）在 pin 内开箱可求值
（求值级，未构建未运行）；唯一缺件 pd-mapper 与音频/
传感器 H-PD-2 同一缺口，合并决策。注意 pin 内有
rmtfs ≠ stock 用 rmtfs：stock 清单命中 0，Linux 侧
若引入 rmtfs/tqftpserv，等于新设 NV 文件服务，
写面必须先定版（见 §3 门 2），不得默认启用。

## 3. 只读枚举的门（立项销账清单）

「只读枚举」不是被动观察：枚举 QMI 服务须先 PAS 启动
MPSS，固件启动本身可能触发 NV 访问与射频活动。
立项前逐项销账，缺一不开：

1. **通路裁决**：SMD/glink vs MHI/PCIe 超集（本机 PCIe
   基座 disabled，MHI 29 件疑噪声）；裁决前闭包不冻结。
2. **NV 只读策略**：modemst1/2、fsg、fsc、persist 的
   服务形态查清；Linux 侧文件服务（rmtfs/tqftpserv/
   tftp_server 对应件）默认只读或不提供，写请求
   拦截并记录；B 集已加密上云是回滚底线、不是许可。
3. **射频不发射证明**：MPSS 启动后注册/发射行为的
   抑制手段（无 SIM、飞行模式等价物、DMS 操作模式）
   须有源码/文档依据，未证前不启动；不以「没插卡」
   推断不发射。
4. **脱敏枚举口径**：只记 QRTR 服务类别与计数；
   不发 DMS/NAS/WDS/UIM 身份类请求，不读
   IMEI/IMSI/ICCID/号码，不记录小区标识。
5. **崩溃与回滚**：MPSS 崩溃恢复、SSR 行为、HyperOS
   回退路径与 ★备份门复核；枚举会话单次授权、
   绑镜像哈希，与探针同纪律。
6. **config/DT 前置**：QRTR config 补设走 fragment/KMI
   复核；MPSS 节点与 carveout 以运行时 FDT 为准。

## 边界

闭包为符号依赖口径、供给为清单存在性、pin 为求值级，
均非运行时验证。MPSS 启动、注册、数据、语音全部未证；
只读枚举仍是未来单独立项，不因本复核提前。探针
NO-GO、UNVERIFIED 禁刷不变；本文档待下批批量记账入包。
