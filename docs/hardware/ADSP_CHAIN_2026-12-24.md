# ONYX ADSP 固件链离线清单（并行 BB）

- 日期：2026-12-24。主机侧只读整理，未碰设备、未改共享看板、未运行包内脚本、未解包专有固件本体。
- 前置：[USB_ROLE_PD_2026-12-24.md](USB_ROLE_PD_2026-12-24.md) §3 分支 B / H-PD-2、[AUDIO_CHARGING_OFFLINE_2026-12-24.md](AUDIO_CHARGING_OFFLINE_2026-12-24.md)、[DRIVER_MATRIX.md](../../DRIVER_MATRIX.md) §7（ADSP 共享单点 R-044、UDC/角色链 R-051）。
- 样本口径：同版本官方 Fastboot 包 `OS3.0.303.0.WOLCNXM` 离线提取物（`firmware/ko-manifest.tsv` 925 条、`artifacts/kmi-2026-12-24/depends-edges.tsv`、stock IKCONFIG、包内 `tar-list.txt` 109 条）。U1 本机等同未证；Linux 功能验证仍为零。

## 0. 结论先行

1. **内核侧链条样本内可拼齐，用户态与固件本体仍是缺口。** remoteproc/PAS、GLINK、QRTR、PDR、pmic_glink、UCSI、MCA-PD、音频 Q6/SPF/GPR 模块在样本清单中全部存在且 depends 闭包可算（§2）；但 ADSP 固件文件全集（`adsp.*` 分段、`dspso.bin` 内容）、`pd-mapper` 注册表、`adsprpcd` 三 PD（audiopd/charger_pd/sensorspd）用户态件均未离线填实——H-PD-2 仍 BLOCKED，分支 B 不可执行口径不变。
2. **ADSP 是四路共享单点**：charger_pd（USB 角色/PD）、audiopd（音频）、sensorspd（SSC 传感器）、充电遥测（MCA glink，启用方式未知）。任一 PD 的实验重启都可能同时断 USB/SSH——R-044 纪律不变：无备援通道禁止重启 ADSP。
3. **L0 默认不带 ADSP。** 仅当探针证伪分支 A（无 ADSP 时 UDC 不出现）才纳入，且纳入前必须先补齐 §5 清单。音频/传感器均为 L2，不得借 L0 之名提前拉入。

## 1. 链条分层（设计口径）

```text
固件本体层   dspso.bin / NON-HLOS.bin（包内存在，未解出）+ /vendor/firmware_mnt/image/adsp.*
             + /vendor/dsp/adsp（交接枚举 78 行，未复核全集）        ← 缺口
加载层       qcom_q6v5_pas + qcom_q6v5 + mdt_loader + qcom-scm(PAS) + rproc_qcom_common
             + qcom_pil_info / qcom_ramdump / qcom_sysmon             ← 样本齐
传输层       SMEM + SMP2P + qcom_glink(+smem/spss) + glink_pkt + QRTR(qrtr/qrtr-smd)
             + qmi_helpers / pdr_interface                            ← 样本齐
PD 注册层    pd-mapper（用户态，注册表文件未知）+ adsprpcd ×3 PD      ← 缺口
消费层       charger_pd → qti_pmic_glink → ucsi_qti_glink/altmode-glink → typec/usb_role
             MCA: mca_adsp_glink → qcom_adsp_pd_protocol（节点 disabled，启用未知）
             audiopd → q6/q6_pdr/q6_notifier → spf_core/gpr → adsp_loader → LPASS/WCD9378
             sensorspd → qti_qmi_sensor_v2 / libssc（用户态）           ← 内核齐/用户态缺
```

注：GKI 内建面（stock IKCONFIG 实测）：`REMOTEPROC=y`、`REMOTEPROC_CDEV=y`、`RPMSG=y`、`RPMSG_CHAR=y`、`TYPEC=y`、`TYPEC_UCSI=y`、`QCOM_SMEM_STATE=y`；`QRTR`、`QCOM_FASTRPC`、`QCOM_PMIC_GLINK`、`QCOM_SMEM`、`SLIMBUS`、`SOUNDWIRE` 均未设——即传输/消费层全部走 vendor 模块，fragment 无需为 ADSP 增项，候选内核若改动这些开关属 config delta 须归因。

## 2. 内核模块清单（样本实测）

depends 闭包由 `depends-edges.tsv` 复算（含根自身）；来源为 ko-manifest 登记。闭包只证模块间依赖，不证 probe/DT/固件加载成功。

| 根模块 | 闭包 | 直接依赖 | 来源 | 角色 |
|---|---|---|---|---|
| `qcom_q6v5_pas` | 25 | mdt_loader, qcom-scm, qcom_pil_info, qcom_q6v5, qcom_ramdump, qcom_sysmon, rproc_qcom_common | vendor_boot+vendor_dlkm | ADSP remoteproc/PAS 加载 |
| `frpc-adsprpc` | 20 | mem_buf_dev, pdr_interface, qcom-scm | 仅 vendor_dlkm | FastRPC（adsprpcd 内核侧） |
| `qti_pmic_glink` | 20 | pdr_interface, qcom_ipc_logging, rproc_qcom_common | vendor_boot+vendor_dlkm | pmic_glink 通道 |
| `ucsi_qti_glink` | 21 | qcom_ipc_logging, qti_pmic_glink | vendor_boot+vendor_dlkm | UCSI over glink |
| `altmode-glink` | 21 | qcom_ipc_logging, qti_pmic_glink | vendor_boot+vendor_dlkm | DP altmode（ssphy disabled，L0 不用） |
| `mca_adsp_glink` | 24 | mca_log, qti_pmic_glink | vendor_boot+vendor_dlkm | MCA↔ADSP（节点 disabled） |
| `qcom_adsp_pd_protocol` | 33 | mca_adsp_glink, mca_event, mca_log, mca_protocol_pd_class | vendor_boot+vendor_dlkm | MCA PD 协议（support_mode=4） |
| `adsp_loader_dlkm` | 25 | spf_core_dlkm | 仅 vendor_dlkm | 音频 PD 加载（L2） |
| `dwc3-msm`（对照） | 35 | clk-qcom, hwid, mca_sysfs, qcom_ipc_logging, redriver, repeater, wcd_usbss_i2c | vendor_boot+vendor_dlkm | 分支 A 主体，不依赖 ADSP 模块 |

- **集不对称**：`frpc-adsprpc`、`adsp_loader_dlkm` 及音频 Q6 组（`q6_dlkm`、`q6_pdr_dlkm`、`q6_notifier_dlkm`、`spf_core_dlkm`、`gpr_dlkm`、LPASS macro 组、`swr*`、`wcd9378_dlkm`）仅 vendor_dlkm；charger_pd 消费组（pmic_glink/UCSI/MCA）在 vendor_boot 亦有副本。stage-1 若走分支 B，镜像须两集合并取用，且 FastRPC 缺席 vendor_boot 意味着原厂 ramdisk 阶段不依赖 adsprpcd——与「ADSP 由 Android 阶段拉起」的时序推定一致（理论兼容，未实测）。
- 传输层件齐：`qcom_glink`、`qcom_glink_smem`、`qcom_glink_spss`、`glink_pkt`、`smem`、`smem-mailbox`、`smp2p`、`qrtr`、`qrtr-smd`、`qmi_helpers`、`qti_qmi_cdev`、`qti_qmi_sensor_v2` 均在清单内（多为双来源）。
- 音频加载序沿用离线批记录：`q6_notifier → spf_core → … → q6 → adsp_loader → … → q6_pdr → …`（modules.load 556 行含重复块，以 modprobe 依赖为准）。

## 3. 三 PD 共存关系（已知/未知）

| PD | 消费方 | 证据 | 状态 |
|---|---|---|---|
| charger_pd | USB 角色/PD、UCSI | dtbo `mca,adsp_pd_protocol` ok + 基底 DTB `msm/adsp/charger_pd` protection-domain 互证 | 节点实证；PDR UP 条件/时序未知 |
| audiopd | AudioReach 音频 | yupei 第三方实证需 `pd-mapper`+`adsprpcd audiopd`；onyx Q6 模块组齐 | 方法第三方；onyx 配置未知，L2 |
| sensorspd | SSC 传感器 | FDT 无传感器节点、推定 ADSP SSC；yupei/sheng libssc 双实证 | 清单/注册表未知，L2 |
| MCA glink | 充电遥测/策略 | 基底 `mca,adsp_glink`、`qcom,battery_charger` disabled，dtbo 未改 | 启用方式未知，不得假设随 ADSP 可用 |

三 PD 是否可独立启停、charger_pd 单独拉起是否牵连 audiopd/sensorspd 的 adsprpcd 实例与注册表，全部 `未知`——分支 B 设计须按「整链纳入」计账（体积+共享单点），不得假设只取 charger_pd 一角。

## 4. 固件本体与用户态缺口

- 包内镜像层：`images/dspso.bin`、`images/NON-HLOS.bin`、`images/MODEM-FW.bin`、`images/BTFM.bin` 在 tar 清单中（109 条），均未解出、未登记大小/哈希；`super.img` 内 vendor_a/odm_a 未解包（与 GPU 批 `gen80600_gmu.bin` 缺口同源）。
- 交接枚举（未复核）：`/vendor/dsp/adsp` 78 行、`/vendor/firmware_mnt/image` 含 `adsp.*`、stock 布局含 `firmware_mnt`(vfat ro)/`modem_firmware`/`dsp`/`bt_firmware` 分区。文件名全集、每文件大小/哈希、加载顺序、签名形态均 `未知`。
- 用户态件：`pd-mapper` 二进制与注册表来源、`adsprpcd` 三 PD 的启动参数与共存关系、`/vendor/lib/rfsa/adsp` 内容、SSC 注册表与 persist overlay 路径，全部 `未知`。yupei/sheng 形态（只读挂载 stock 分区 vs 提取注入 `/lib/firmware`）为第三方方法参考，onyx 选型未定。
- 保留区：ADSP/modem reserved-memory 全表尚未离线产出（与 ramoops 批 R-1 同项）；UEFI DT 透传须保全，探针前须完成重叠检查。
- 交接时状态（INITRAMFS A7）：ADSP 在 UEFI 交接时未启动/已被固件启动/可复位，`未知`；若已被启动，Linux remoteproc 接管/复位策略须先实测再定加载顺序。

## 5. H-PD-2 填实清单（分支 B 前置，逐项销账）

- [ ] `dspso.bin`/`NON-HLOS.bin` 只读清单：内含文件全集、大小、SHA256（只记清单哈希，不转录专有内容，不分发）。
- [ ] vendor_a/odm_a 选择性提取清单：`adsp.*`、`/vendor/dsp/adsp`、`/vendor/lib/rfsa/adsp`、sensors/etc 目录（与并行 W/AS 固件闭包同批，避免重复解包）。
- [ ] `pd-mapper` 注册表文件来源与哈希；`adsprpcd` 三 PD 参数与共存关系（stock init/rc 文本证据）。
- [ ] 加载顺序定版：remoteproc → pd-mapper → charger_pd PDR UP → pmic_glink/UCSI → typec → usb_role → UDC，每级可观测判据与超时（承 USB_ROLE_PD §3 分支 B）。
- [ ] reserved-memory 全表 + 重叠检查（ADSP/modem/splash/ramoops/FD/kernel/initrd）。
- [ ] 体积计账：固件+用户态件纳入 stage-1 后的 initrd/ESP 预算复核（D-USB-1 决策权重）。
- [ ] 失效模式入账：ADSP 崩溃即 USB/PD 同断的 S4 处置与日志保全（ramoops/ACM）。

以上未齐前，分支 B 记 BLOCKED，只试分支 A；不得以「照 yupei 顺序」代替填实。

## 6. 边界

- 本文为离线清单与设计口径，不构成上机/加载 ADSP/重启 ADSP 的授权；探针 NO-GO、R-044/R-051 残余口径不变。
- 模块存在/闭包可算 ≠ 能 probe、≠ 固件能加载、≠ PD 能 UP；同 SoC 第三方实证不迁移为 onyx 结论。
- 专有固件只记清单与哈希，不转录、不打包、不分发；persist 只读绝不写（SSC 注册表须 overlay）。
