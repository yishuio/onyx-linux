# 指纹基线变体评估与组装（2026-12-26）

主机侧组装，零写入：未上机、未刷写、未重启、未执行首启、
未录指纹。产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。

## 评估结论（样本口径）

- 样本节点单供声明与双 HAL 并存、本机装配未知：
  dtbo fragment@26 `xiaomi_fingerprint`，compatible
  `xiaomi,xiaomi-fp`，irq GPIO131、reset GPIO130，
  `fp_3v3_vreg-supply` → L16B 3.3 V 定版，
  `xiaomi,vendor_names` 仅一项 `O10U_n2_113_311`
  （SENSORS_OFFLINE_2026-12-24 §4）；odm 侧
  `fingerprint.goodix_fod.so`（52,080 B）与
  `fingerprint.jiiov.so`（52,704 B）双 HAL 并存，
  另有 Goodix_FactoryTest_O10U——Goodix FOD + jiiov
  双供形态，与 dtbo 单供声明关系未裁决
  （SENSORS_FP_NFC_PREP_2026-12-25）。
- **ACK 树无指纹驱动**：本线实查 ACK 6.6.77
  `drivers/` grep `goodix|jiiov|xiaomi-fp`，goodix
  命中只有触控（goodix.c）与 HID（i2c-hid-of-goodix），
  jiiov/xiaomi-fp 零命中；无 `xiaomi,xiaomi-fp`
  绑定、无 FOD 数据通路。预期节点不绑定、无指纹
  设备，与驱动缺口一致。
- 数据通路在 TEE：vendor biometrics fingerprint V5 /
  qti fingerprint 接口齐，模板与匹配在 TEE 侧，
  AP 侧 HAL 只是通道；Linux 侧即使有 SPI 驱动也
  解锁不了录入/解锁/支付，PIN 先行口径不变。
  不读模板、不碰 persist 指纹数据、不尝试绕 TEE。

## 变体（累积于 modem 变体之上）

- config: fingerprint.fragment（over modem）：
  `CONFIG_SPI=y`、`CONFIG_SPI_MASTER=y`、
  `CONFIG_QCOM_GENI_SE=y`、`CONFIG_SPI_QCOM_GENI=y`
  （GENI QUP SPI 控制器，依赖 QCOM_GENI_SE，首轮
  缺依赖被 olddefconfig 丢弃后补齐）、INPUT/EVDEV
  已在。定版 797 个 =y（modem 变体 793，+4）。
  fingerprint.config SHA256 97ed00a6…3bb。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2，
  增量续建；bc 为本地解包 noble 工具，未装系统）：
  Image 6,596,616 B SHA256 0fb8380f…36c。
- DTB: fingerprint.dtsfrag = modem.dtsfrag + 样本节点
  `xiaomi_fingerprint`（compatible `xiaomi,xiaomi-fp`），
  **status=disabled**，无 SPI 总线/GPIO/supply 引用
  转写不 invent：不 probe、不录指纹、不碰 TEE。
  DTB 5,600 B SHA256 caab8850…523。
- initrd: initramfs-fingerprint.cpio.gz 852,469 B
  SHA256 28dc826a…9e。diag init 加指纹只读诊断段
  （/sys/bus/spi/devices、platform devices
  fingerprint/goodix/jiiov 过滤、/dev 字符设备过滤），
  **不录指纹、不发 SPI 事务**；保留分页循环。
  预期判读：无指纹设备即与驱动缺口一致，不算回归。
- bootargs 与 modem 变体同串，未新增变量。
- 整镜像 8,370,176 B（768 MiB 上限 1.04%）
  SHA256 9142a482…3e1d，静态验收 19/19，布局候选
  0xa8000000/0xb62e0000 SAFE。
  产物 artifacts/variants-20261226-UNVERIFIED/fingerprint/。

## 未关闭 / 后续

- 本机装配（Goodix FOD 还是 jiiov）、传感器型号、
  SPI 总线挂载点未采（live tree 只读补采可做，
  须用户确认那一步；模板/身份数据不采）。
- 指纹驱动与 TEE 通路（QTEE/TA、模板存储、FOD
  光学通路）均未立项，L0 OUT 判定不变；SPI 核心
  内建不改变排除结论。
