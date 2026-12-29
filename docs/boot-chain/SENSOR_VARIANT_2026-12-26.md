# 传感器基线变体评估与组装（2026-12-26）

主机侧组装，零写入：未上机、未刷写、未重启、未执行首启。
产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。

## 评估结论（样本口径）

### AP 侧无传感器节点，SSC 推定不变

- 离线样本 FDT base + dtbo 1682 节点关键词全量搜索
  （lsm/icm/bmi/ak099/mmc5/als/proxim/hall/tof/baro/
  magnet/gyro/accel/ssc/slpi）**零命中**：加速度计/
  陀螺仪/磁力计/光线/距离/霍尔/气压/ToF 均无 AP 侧
  I2C/SPI 节点（SENSORS_OFFLINE_2026-12-24 §1）。
  传感器挂 ADSP/SLPI 侧 SSC 为推定，注册表内容、
  persist overlay 路径未知。
- 模块侧 `qti_qmi_sensor_v2.ko` 为 QMI sensor 通道，
  与 SSC 形态一致；闭包 29 件 / 2,106,208 B 拖入音频
  Q6 组，PD 裁剪定性要求不变（SENSORS_FP_NFC_PREP、
  SENSORS_L2_PREP_RECHECK_2026-12-25）。
- odm 配置供给实证（64 件，条数以复核更正为准）：
  IMU 双供 `sm8735_icm4x6xx_0.json` /
  `sm8735_lsm6dsv_0.json`、磁力计双供 mmc56x3x /
  qmc6308、光线 tsl2522、SAR aw963xx、sip1328、
  ak7323。文件名是供给实证，不是本机型号定版；
  本机装配哪一供未知，禁止硬编码。
- 固件供给形态为「ADSP 镜像 + odm 配置 + persist
  overlay」，无独立 /lib/firmware 件可打包；本变体
  不打包任何专有件。

### IIO/SSC 缺口

- 本线实查 ACK 6.6.77 树：IIO 核心/buffer 在；
  候选 IMU 驱动 `inv_icm42600` match 表只到
  icm42600/02/05/22/31，`st_lsm6dsx` 只到
  lsm6ds3/dsl/dsm/dso/dsox/dsr 等，**两者都不覆盖
  样本双供 icm4x6xx / lsm6dsv**，且 AP 侧无节点
  可绑。磁力计 mmc56x3x/qmc6308、光线 tsl2522、
  SAR aw963xx 在 ACK iio 树无对应驱动命中。
- SSC 通路缺口与音频共用 H-PD-2：pd-mapper 注册表、
  adsprpcd sensorspd 参数、servreg 数据全缺；
  QRTR_SMD 需 RPMSG/glink 链，本变体只内建 QRTR
  核心作 QMI 传输骨架，无 SMD 通道、无 SSC 服务
  枚举。用户空间 libssc 0.4.4 + iio-sensor-proxy 3.9
  （SSC 后端已启用）在 nixpkgs pin 内求值可用，
  未构建未运行（承 L2 复核）。
- 预期判读：/sys/bus/iio/devices 为空、无传感器
  数据，与缺口一致，不算回归。传感器维持 L0 OUT、
  L2 可立项预备，本变体不解锁传感器功能。

## 变体（累积于 NFC+震动变体之上）

- config: sensor.fragment（over nfcvib）：IIO /
  IIO_BUFFER / IIO_TRIGGERED_BUFFER / IIO_KFIFO_BUF +
  INV_ICM42600(+I2C/SPI) + IIO_ST_LSM6DSX(+I2C/SPI) +
  QRTR 全内建 =y。定版 **804 个 =y、0 模块**
  （NFC+震动变体 792）。sensor.config
  SHA256 5c8e4cbe…745。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2；
  bc/flex/bison/dtc 为本地解包 noble 工具，未装系统）：
  Image 6,725,640 B SHA256 90f568df…851。
- DTB: sensor.dtsfrag = nfcvib.dtsfrag + 传感器注释段。
  样本 AP 侧无传感器 compatible 可转写，**不 invent
  节点**，故无 disabled 节点新增；DTB 5,316 B
  SHA256 c3101283…fdc，与 NFC+震动变体逐字相同。
- initrd: initramfs-sensor.cpio.gz 853,649 B
  SHA256 175cba75…812。diag init 加传感器只读诊断段
  （/sys/bus/iio/devices、/dev iio/qrtr 过滤、
  platform devices sensor/ssc/icm/lsm6 过滤、
  /proc/net/qrtr），**不启动 SSC、不写 persist、
  不采校准数据**；保留分页循环。
- bootargs 与蓝牙变体同串，未新增变量。
- 整镜像 8,501,248 B（768 MiB 上限 1.06%）
  SHA256 f63e570e…2dd，静态验收 **19/19**，布局候选
  0xa8000000/0xb62e0000 SAFE。
  产物 artifacts/variants-20261226-UNVERIFIED/sensor/。

## 未关闭 / 后续

- H-PD-2 onyx 数据（servreg 注册表、sensorspd 参数、
  persist overlay 策略）仍是主阻塞，与音频共用；
  pd-mapper derivation 自写与否合并决策。
- 双供装配判别靠 SSC 注册表枚举，mount matrix
  标定在枚举后；校准数据写回面未定版，Linux 侧
  禁止写 persist 原件未经单独授权。
- 闭包 PD 裁剪、libssc+iio-sensor-proxy 构建运行
  验证均未做；同 SoC/他机实证不迁移 onyx。
