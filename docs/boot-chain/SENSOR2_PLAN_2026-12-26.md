# 传感器接入方案设计（2026-12-26）

主机侧设计，零写入：未上机、未刷写、未重启。产物口径
UNVERIFIED 禁刷。研究包攒批，本线不重打包。不改记忆，
避开 SSH 线。

## 定版输入（本机实测）

- FULL_COLLECT_2026-12-26：LSM6DSV 加速度/陀螺、
  MMC56x3X 磁力计、TSL2522 环境光，另有计步/显著运动
  等融合传感器，共 72 个。双供判别关闭：IMU 不是
  icm4x6xx、磁力计不是 qmc6308，不再硬编码候选。
- LIVE_COLLECT3_2026-12-26：AP 侧 IIO 只有 pmk8550
  VADC 与 glink-adc；传感器在 ADSP SSC 后，
  qti_qmi_sensor_v2 与 sensors HAL 运行中。
- SENSOR_VARIANT_2026-12-26：样本 FDT/dtbo 无 AP 侧
  传感器 I2C/SPI 节点；ACK 6.6.77 的 st_lsm6dsx
  match 表不覆盖 lsm6dsv，mmc56x3x/tsl2522 在 ACK
  iio 树无对应驱动命中；变体 804 个 =y、验收 19/19，
  只作只读诊断骨架，不解锁功能。

## SSC 边界（核心结论）

传感器总线所有权在 ADSP/SLPI 侧 SSC，不在 AP。
定版只解决「装的是哪颗」，不解决「AP 怎么读」：

- AP 侧无节点可绑，直接 IIO 路线不成立。即使补齐
  LSM6DSV/MMC56x3X/TSL2522 三个 IIO 驱动，也没有
  已证的 bus/irq/regulator 字段，且与 ADSP 抢总线
  的后果未证，禁止 invent 节点、禁止双主访问。
- 唯一现实通路：ADSP sensorspd（SSC）经 QMI/QRTR
  向 AP 暴露传感器服务，AP 侧 libssc +
  iio-sensor-proxy（SSC 后端）转 IIO/DBus。
  libssc 0.4.4 + iio-sensor-proxy 3.9 在 nixpkgs pin
  内求值可用，未构建未运行（承传感器变体）。
- 固件供给形态为 ADSP 镜像 + odm 配置
  （sm8735_lsm6dsv_0.json 等）+ persist overlay，
  无独立 /lib/firmware 件；专有件不入研究包、
  不再分发，Linux 侧只引用用户自有设备上的原件。

## 接入分阶段

### S0 只读枚举（首启后、单变量）

- 前置：QRTR/glink 链、remoteproc ADSP 可枚举。
  只读判据：/proc/net/qrtr 有 SSC 服务条目、
  /sys/bus/iio/devices 仍只有 VADC/glink-adc
  （预期，不算回归）。
- 不启动 sensorspd、不写 persist、不采校准数据。
  失败单变量回滚到传感器变体诊断 init。

### S1 SSC 服务拉起（H-PD-2 关闭后）

- 阻塞与音频共用 H-PD-2：pd-mapper 注册表、
  adsprpcd sensorspd 参数、servreg 数据全缺，
  onyx 数据未定版前不拉起。pd-mapper derivation
  自写与否与音频合并决策，不单独拍板。
- persist overlay 只读挂载引用，校准数据写回面
  未定版前 Linux 侧禁止写 persist 原件；
  写回须单独授权、单独签字。
- 判据：libssc 枚举出 LSM6DSV/MMC56x3X/TSL2522
  三个物理传感器及融合传感器清单，与 Android
  侧 72 个对照，缺项单列不升级不存在。

### S2 用户空间接入

- iio-sensor-proxy SSC 后端 → DBus
  net.hadess.SensorProxy；桌面/应用只走此口，
  不直连 QMI。
- mount matrix（安装方向）以 SSC 注册表枚举
  结果为准标定，枚举前不预填；方向错位只影响
  读数符号，不作首启判据。
- 采样率/批量/唤醒传感器（计步、显著运动）
  后置；suspend 下 SSC 实时性不承诺，
  唤醒路径未证前默认关闭 wakeup 传感器。

### S3 校准与长期

- 磁力计校准、陀螺零偏等校准数据归 SSC/persist
  管理，Linux 侧不自建校准库、不回写。
- SAR aw963xx、sip1328、ak7323 等供给件未在
  本机定版清单内，保持未判别，不纳入本方案。

## 验收与失败口径

- 每阶段单变量、失败回滚上一阶段，不连带改
  内核 config/DTB；传感器维持 L0 OUT，S1 判据
  过后才评估 L2 立项。
- 黑屏/无数据不等于死机；IIO 为空在 S0 是
  预期判读。任何阶段不写 persist、不动
  modemst/persist 身份区。
- 同 SoC/他机 SSC 实证不迁移 onyx；驱动缺口
  （lsm6dsv 等）只在 AP 直连路线才相关，
  该路线已否决，不为它补驱动。

## 未关闭

- H-PD-2 onyx 数据（servreg、sensorspd 参数、
  persist overlay 策略）仍是主阻塞，与音频共用。
- libssc + iio-sensor-proxy 构建运行验证未做；
  72 个传感器与 SSC 枚举清单的逐项对照未做。
- 校准写回面、suspend 唤醒、mount matrix
  均待 S1 枚举后定版。
