# Modem/GNSS 基线变体评估与组装（2026-12-26）

主机侧组装，零写入：未上机、未刷写、未重启、未执行首启、
未启动 modem。产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。

## 评估结论（样本口径）

- 基带维持 L0/L1/L2 排除、单独立项后置
  （CAMERA_MODEM_EXCLUSION_2026-12-24 §3）：modem 固件
  分区约 246 MiB（`modem.b00..b34` 等），但 onyx 的
  MPSS 拓扑、rmnet/IPA 接口、QMI 服务、SIM 形态均未
  枚举，live tree 无 MPSS 节点采集。
- **QRTR 只有核心、没有传输层**：ACK 6.6.77 树有
  `net/qrtr`（QRTR/QRTR_SMD/QRTR_TUN/QRTR_MHI），
  但 QRTR_SMD 依赖 RPMSG_QCOM_SMD、QRTR_MHI 依赖
  MHI_BUS（PCIe 分立 modem 路径）；onyx 是集成式
  MPSS，走 GLINK/IPA，ACK/主线无 SM8735/tuna 的
  MPSS remoteproc DT 描述、IPA 配置与 modem
  电源/时钟序列。样本侧 `ipam/rmnet_core/mhi*/qrtr*`
  等 vendor .ko 存在只证明组件在，不证明 MPSS 能
  安全启动（同上排除论证）。
- GNSS 无独立通路证据：定位在集成平台通常经 modem
  QMI LOC 服务，MPSS 不启动即无 GNSS；本线未查到
  onyx 独立 GNSS 芯片/节点样本，不 invent。
- NV/校准红线不变：`persist`、`modemst1/2`、`fsg`、
  `fsc` 绝不写；不读 IMEI/IMSI/ICCID 等身份信息；
  不发 QMI 控制请求、不尝试注册网络。
- ModemManager 集成式 Qualcomm QRTR 路径上游仍
  WIP，语音另需 ADSP 路由+IMS，本变体不解锁任何
  移动网络/通话/短信/定位功能。

## 变体（累积于 NFC/震动变体之上）

- config: modem.fragment（over nfcvib）：仅
  `CONFIG_QRTR=y` 内建，QRTR_SMD/QRTR_MHI/
  MHI_BUS/remoteproc/rmnet/IPA 均不开——内建只证明
  QRTR 核心骨架可编译，无传输端点即无 QMI 服务
  出现，预期判读与此一致。定版 793 个 =y
  （NFC/震动变体 792）。modem.config
  SHA256 a6e1140f…0c5。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2，
  增量续建；bc 为本地解包 noble 工具，未装系统）：
  Image 6,594,568 B SHA256 56240f55…db6。
- DTB: modem.dtsfrag = nfcvib.dtsfrag + 占位节点
  `qcom,mpps-placeholder-unverified`、
  `qcom,gnss-placeholder-unverified`，均
  **status=disabled**。明确标注：无样本/live
  compatible 采集，占位字符串非实测、无驱动绑定，
  无 reg/clock/power 引用不 invent：不 probe、
  不启动 MPSS、无 GNSS。DTB 5,516 B
  SHA256 9107c34f…86f。
- initrd: initramfs-modem.cpio.gz 852,442 B
  SHA256 f44ed77b…2e9。diag init 加 modem/GNSS
  只读诊断段（/sys/class/remoteproc、platform
  devices modem/mpss/gnss/qrtr/ipa/rmnet 过滤、
  /sys/class/net、/proc/net/protocols qrtr 行），
  **不启动 modem、不发 QMI、不读身份信息**；
  保留分页循环。预期判读：remoteproc 类为空、
  无 rmnet 接口即与传输层缺口一致，不算回归。
- bootargs 与 NFC/震动变体同串，未新增变量。
- 整镜像 8,370,176 B（768 MiB 上限 1.04%）
  SHA256 66ba0a05…100，静态验收 19/19，布局候选
  0xa8000000/0xb62e0000 SAFE（零余量已知）。
  产物 artifacts/variants-20261226-UNVERIFIED/modem/。

## 未关闭 / 后续

- MPSS 启动链（remoteproc/PAS、固件认证、carveout、
  电源/时钟、崩溃恢复）与 IPA/rmnet 数据面均未
  立项，L2 判定不变；QRTR 核心内建不改变排除结论。
- live tree MPSS/GNSS 节点、GLINK 边、IPA 节点未采
  （只读补采可做，须用户确认那一步；身份信息不采）。
- QMI 服务清单、SIM/eSIM 形态、运营商配置、GNSS
  通路（QMI LOC 与否）均未知，待单独立项时核对。
