# ONYX 传感器 L2 预备清单复核（2026-12-25，主机侧）

主机侧只读复核，未碰设备、未组镜像、未改看板。前置：
[SENSORS_FP_NFC_PREP_2026-12-25.md](SENSORS_FP_NFC_PREP_2026-12-25.md)
（`20230276…ddf8`）、[AUDIO_HPD2_USERSPACE_RECHECK_2026-12-25.md](AUDIO_HPD2_USERSPACE_RECHECK_2026-12-25.md)。
传感器 L0 OUT、L2 可立项预备不变；探针 NO-GO、UNVERIFIED 禁刷不变。

## 0. 结论

**清单主体成立，两处口径修正、一处阻塞降级。** 闭包复算逐字一致；
用户空间「libssc+iio-sensor-proxy 未定」已过时——项目 nixpkgs pin 内
两件都在且 SSC 后端已启用；odm 配置条数登记有误须更正。主阻塞仍是
H-PD-2 的 onyx 数据（servreg 注册表、sensorspd 参数、persist overlay），
不是缺件。

## 1. 本线实跑复核

- **闭包**：`scripts/l0-module-closure.py --only-roots` 五根
  （qti_qmi_sensor_v2/frpc-adsprpc/adsp_loader_dlkm/qrtr/qrtr-smd）
  复算 **29 件 / 2,106,208 B**，missing 空、out_incidental 仅
  snd_event_dlkm，与原清单一致。音频 Q6 组拖入（q6_pdr/q6_notifier/
  gpr/spf_core）复现，PD 裁剪定性要求不变。
- **供给清单**（`firmware/vendor-odm-manifest.tsv` `ee15659f…e3ae`，
  6,196 行）：双供芯片配置名逐件在场（icm4x6xx/lsm6dsv、
  mmc56x3x/qmc6308、tsl2522、aw963xx+SAR、sip1328、ak7323）；
  用户态在册件与原清单一致，另有 `bin/sscrpcd`（51,704 B）+
  `vendor.sensors.sscrpcd.rc`、`bin/pd-mapper`、`bin/adsprpcd`、
  `etc/sensors/sns_reg_config`（271 B）、`lib64/libsns_registry_skel.so`
  ——stock 侧 PD/注册表链的清单级实证，参数与内容未采（只记清单）。
- **条数更正**：原清单「`odm_a/etc/sensors/config/` 共 74 条」不成立。
  实数 odm config 文件 **64 件**（+目录行 1），vendor config 3 件；
  odm 含 sensor 字样路径共 72 条。74 疑为口径混算，后续引用以 64 为准，
  原文档不覆盖、本节为修正记录。

## 2. 用户空间阻塞降级（pin 实测）

便携 Nix 2.36.1 对项目 pin（nixpkgs `b0447f79…`，aarch64-linux）求值：

| 包 | pin 内版本 |
|---|---|
| libssc | 0.4.4 |
| iio-sensor-proxy | 3.9，mesonFlags 含 `-Dssc-support=enabled`，buildInputs 含 libssc |
| qrtr | 1.2 |
| hexagonrpc | 0.5.0 |
| rmtfs | 1.3 |
| pd-mapper / fastrpc | 不在 pin（null） |

即 libssc→iio-sensor-proxy 桥接在 pin 内开箱可用（求值级，未构建、
未运行）；公开上游 iio-sensor-proxy SSC 后端覆盖加速度/光线/接近/
罗盘（freedesktop 提交记录）。与音频复核合并：adsprpcd 路线
hexagonrpc 0.5.0 已在 pin，fastrpc 不在 pin（PR 未入或晚于 pin，
二选一时 hexagonrpc 零新增依赖）；pd-mapper 仍须自写 derivation
（linux-msm 开源）或等上游入 nixpkgs。

## 3. 残余清单（L2 立项前销账项）

1. H-PD-2 onyx 数据：servreg JSON 注册表定位+哈希、sensorspd
   stock 启动参数（sscrpcd/adsprpcd rc 文本，离线可采）、
   rfsa 文件服务根与 sensors/registry persist 路径对账。
2. SSC 注册表/persist overlay 策略：只读 overlay 纪律、校准数据
   （mag/gyro cal 配置在册）写回面定版，禁止 Linux 侧写 persist
   原件未经单独授权。
3. 双供装配判别：IMU/磁力计本机装配未知，靠 SSC 注册表枚举
   结果定版，禁止按配置名硬编码型号；mount matrix 标定在枚举后。
4. 闭包 PD 裁剪：29 件中音频 Q6 组去留随 H-PD-2 时序定版，
   不得整包照单全收（原清单要求不变）。
5. pd-mapper derivation 自写与否（与音频 L2 共用一件，合并决策）。

## 4. 边界

- 求值可用 ≠ 构建/运行可用：aarch64 全构建仍等 builder，SSC 枚举、
  传感器数据、自动旋转全部未证；同 SoC/他机 libssc 实证不迁移 onyx。
- 双供配置名是供给实证，不是本机型号定版；U1 本机等同未证不变。
- 来源：iio-sensor-proxy SSC 提交
  https://gitlab.freedesktop.org/hadess/iio-sensor-proxy/-/commits/be8892f658a9a9ae087340e692e5f0836a8e092b ；
  libssc 上游 codeberg.org/DylanVanAssche/libssc（Alpine 打包页转引）。
