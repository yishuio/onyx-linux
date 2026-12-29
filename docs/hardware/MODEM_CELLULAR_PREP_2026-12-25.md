# 基带 / 蜂窝预备清单（2026-12-25，主机侧只读）

UNVERIFIED，未组镜像、未碰设备。基带 L0/L1 OUT、L2 不预承诺，
维持 [CAMERA_MODEM_EXCLUSION_2026-12-24.md](CAMERA_MODEM_EXCLUSION_2026-12-24.md)
冻结口径；本清单只补闭包/供给实算与阻塞分级，不改变范围，
探针 NO-GO 不变。签名定版 (a) 保留 protected 表。方法：复用
`artifacts/kmi-2026-12-24/depends-edges.tsv` 依赖边算符号闭包；
供给核 `firmware/ko-manifest.tsv`（925 条）、
`firmware/vendor-odm-manifest.tsv`、
`firmware/independent-images-manifest.tsv`。不读身份信息，
不枚举 SIM/IMEI/IMSI。

## 闭包（本线实算）

| 组 | 根 | 闭包 | 体积 | 来源 |
|---|---|---|---|---|
| 数据面 IPA/rmnet | ipam / ipanetm / rmnet_core / rmnet_ctl / rmnet_offload / rmnet_shs / rmnet_aps / rmnet_perf / rmnet_sch / gsim | 63 件 | 13,374,504 B | vendor_dlkm 27 + vendor_boot 36（ipam 单件 6,188,272 B 占近半） |
| 控制面 QMI/QRTR | qrtr / qrtr-smd / qmi_helpers / qti_qmi_cdev | 18 件 | 1,451,464 B | vendor_boot 14 + vendor_dlkm 4 |
| MPSS 启动 PAS | qcom_q6v5_pas | 25 件 | 1,782,240 B | vendor_dlkm 10 + vendor_boot 15 |
| MHI 通路 | mhi / mhi_dev_uci / qrtr-mhi | 29 件 | 3,025,672 B | vendor_dlkm 9 + vendor_boot 20 |

四组并集 **77 件 / 14,788,664 B**（vendor_dlkm 38 + vendor_boot 39，
缺提供方 0）。拖入面须定性、不得整包照收：数据面拖入 USB 簇
（dwc3-msm / usb_f_gsi / ucsi_qti_glink / redriver / repeater /
wcd_usbss_i2c，tethering 共存面）、充电 mca_sysfs、调度/性能簇
（sched-walt / mi_schedule / qcom-dcvs / dcvs_fp / mist / metis /
miev）；MHI 拖入 PCIe 簇（pci-msm-drv / pcie-pdc）——与 L1 WiFi
结论一致，本机 PCIe 基座 disabled，MHI 是否为 MPSS 实际通路
未证，疑为共用超集噪声，立项时先裁决通路（SMD/glink vs MHI）
再定闭包。QRTR/QMI/glink/Gunyah 簇与 ADSP/传感器/WLAN 共享，
被动带入不等于基带启用（承排除论证 §3.3）。

CRC/protected：继承全集结论（kmi-check 6344/6344、vendor
unsigned ∩ protected = 0），并集全 vendor 未签名、零拒载面，
本线未逐件重跑。候选 config 侧 QRTR 未设（承 L1 WiFi DT 文档），
控制面入镜像前须补 config 面核查。

## 供给（清单实证，本线新增）

- **MPSS 固件在独立分区**：`MODEM-FW` 清单 530 文件 /
  112,090,096 B，含 `image/modem.b00..` 分段集与
  `image/bonito/qdsp6m.qdb`；`modem.mdt`/`modem_dtb.mdt` token
  归属 qcom_q6v5_pas（承 FIRMWARE_CLOSURE）。供给存在 ≠ 可打包：
  分段完整性、PAS 认证接受度、carveout 均未证，固件本体不入
  研究包/镜像的既有纪律不变。
- **用户态全 Android 形态**：vendor 清单实证 `bin/hw/qcrilNrd`、
  qcril_database（含 ecc 表升级 SQL）、`bin/ipacm`（859,056 B）
  + IPACM 配置、`bin/vendor.dpmd`、IMS 三 daemon
  （imsdaemon / ims_rtp_daemon / ims-dataservice-daemon）及
  radio.ims / data.connection VINTF 声明——均为 Android
  HAL/RIL 栈，Linux 侧无对应供给，ModemManager 集成式
  Qualcomm 路径未完成（承排除论证 §3.1）。
- **共享 IPC 件在册**：`bin/pd-mapper`、`bin/qrtr-ns`、
  `bin/qrtr-cfg`、`bin/qrtr-lookup`、`bin/tftp_server`、
  `bin/qmipriod`——与音频/传感器 H-PD-2 同批用户态缺口，
  Linux 侧可用开源对应件（qrtr-ns/pd-mapper/tqftpserv 路线）
  仅为方向，未在本机验证。
- **rmtfs 缺席**：vendor/odm 清单 `rmtfs` 命中 0。NV 分区
  （modemst1/2、fsg、fsc、persist）的远程文件服务形态未知——
  是 tftp_server 兼任、MPSS 直读还是其他路径，未证；这是
  NV 只读策略定版前的必查项，绝不写原则不变（B 集已加密
  上云备份，内容不入 VM）。
- **SIM 面仅声明级**：radio.sim VINTF、omapi.uicc 权限、
  qcrilNr IRadioSim 库在册；SIM/eSIM 形态、卡槽数、运营商
  配置全部未知，不据声明定版。

## 阻塞分级

| 目标 | 级别 | 主阻塞 |
|---|---|---|
| 只读枚举研究 | 单独立项，前置 | 通路裁决（SMD/glink vs MHI/PCIe 超集）、rmtfs/NV 只读策略、MPSS DT 节点/carveout 核查、脱敏枚举口径；不注册不发射不读身份 |
| 移动数据 | 后置，枚举后评估 | MPSS PAS 启动与崩溃恢复、QMI 控制面（DMS/NAS/WDS/UIM）服务清单、IPA/GSI 数据面与 USB gadget/WiFi 共存、运营商配置、功耗/热、射频区域合规评审 |
| 语音/IMS/短信/紧急呼叫 | 排除，不预承诺 | IMS 闭源栈、q6voice/ADSP 路由（与音频 H-PD-2 叠加）、紧急呼叫与定位合规；Linux 侧不得宣传为通话替代 |

## 边界

闭包为符号依赖口径，非 DT 供应商闭包；供给为清单存在性，
非可用性。MPSS 启动、注册、数据、语音运行时全部未证，
U1 本机等同未证。探针 NO-GO、UNVERIFIED 禁刷不变。
