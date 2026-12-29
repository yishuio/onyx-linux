# 传感器 / 指纹 / NFC 预备清单（2026-12-25，主机侧只读）

UNVERIFIED，未组镜像、未碰设备。三类均 L0 OUT、L2/单独立项，
本清单不改变冻结范围，探针 NO-GO 不变。签名工作假设 (a) 保留
protected 表。方法：复用 `scripts/l0-module-closure.py` 依赖边算
符号闭包；供给核 `firmware/vendor-odm-manifest.tsv`
（`ee15659f…e3ae`）与 `firmware/ko-manifest.tsv`（925 条）；
DT 事实承 [SENSORS_OFFLINE_2026-12-24.md](SENSORS_OFFLINE_2026-12-24.md)
（`ac0ba0e4…ba6c`，离线样本，U1 本机等同未证）。

## 闭包（本线实算）

| 组 | 根 | 闭包 | 体积 | 来源 |
|---|---|---|---|---|
| 传感器 | qti_qmi_sensor_v2 / frpc-adsprpc / adsp_loader_dlkm / qrtr / qrtr-smd | 29 件 | 2,106,208 B | vendor_boot + vendor_dlkm（frpc、adsp_loader、q6/spf/gpr 组仅 vendor_dlkm） |
| 指纹 | mi_fp | 5 件 | 237,512 B | 全 vendor_boot（+smem/socinfo/hwid/panel_event_notifier） |
| NFC | stm_nfc_i2c / nfc / gpio-mi-t1 | 26 件 | 1,942,730 B | vendor_boot + vendor_dlkm（stm_nfc_i2c）+ system_dlkm 签名件 nfc/rfkill |

三组并集 **42 件 / 2,887,914 B**（共享 smem/glink/Gunyah 簇）。
传感器闭包拖入音频 Q6 组（q6_pdr/q6_notifier/snd_event/gpr/spf_core，
adsp_loader 依赖）——与音频 H-PD-2 同链，入镜像前须按 PD 裁剪定性，
不得整包照单全收。NFC 闭包拖入 TEE 簇（qseecom_proxy/si_core_module/
mem_object/smcinvoke_dlkm，stm_nfc_i2c 依赖），与 szone=enable 形态一致。

CRC/protected：继承全集结论（kmi-check 6344/6344、vendor unsigned
∩ protected = 0），本线未逐件重跑。唯一拒载面是 NFC 组的原厂签名
rfkill（protected 15，假设 (a) 下拒载，须候选自建替代件，同 L1 WiFi
口径）；nfc.ko 本身不在 NZ 降级名单前列、交集未逐件核，组镜像前必查。
传感器/指纹组全 vendor 未签名，零拒载面。

## 供给（vendor/odm 清单实证，本线新增）

### 传感器：SSC 配置在 odm，芯片名已可枚举（双供形态）

- `odm_a/etc/sensors/config/` 共 74 条（vendor 侧另有 sns_reg_config/
  sns_odp_config/hals.conf）：芯片级配置 `sm8735_icm4x6xx_0.json` 与
  `sm8735_lsm6dsv_0.json`（IMU 双供）、`sm8735_mmc56x3x_0.json` 与
  `sm8735_qmc6308_0.json`（磁力计双供）、`sm8735_tsl2522_fb_0.json`
  （光线）、`sm8735_aw963xx_0.json`+SAR register（SAR）、
  `sm8735_sip1328.json`、`ak7323.json`/`sm8735_ak7323.json`、
  `lightSensorConfig(.json/Sec)`、`sm8735_default/dynamic_sensors.json`、
  `json.lst`。文件名即供给实证；本机装配哪一供、注册表内容、
  persist overlay 路径仍未知，不得据文件名宣称型号定版。
- 用户态件在册：`sensors.qti`、`qsap_sensors`、
  `android.hardware.sensors-service.multihal`、sensorscalibrate-service
  及各自 rc——均为 Android HAL 形态，Linux 侧走 libssc 路径不用这些件，
  仅作 SSC 服务存在的旁证。
- 固件 token 扫描无传感器条目（承 FIRMWARE_CLOSURE）：SSC 固件在
  ADSP 镜像内、注册表写 persist，供给形态是「ADSP 镜像 + odm 配置 +
  persist overlay」，无独立 /lib/firmware 件可打包。

### 指纹：Goodix FOD + jiiov 双 HAL，TEE 通路

- `odm_a/lib64/hw/fingerprint.goodix_fod.so`（52,080 B）与
  `fingerprint.jiiov.so`（52,704 B）双 HAL 并存，另有
  `odm_a/app/Goodix_FactoryTest_O10U`——供应商面收窄到 Goodix/jiiov
  双供形态（与 dtbo 单供声明 `O10U_n2_113_311` 的关系未裁决，
  本机装配未知）。
- vendor 侧 biometrics fingerprint V5 / qti fingerprint 接口库齐；
  触觉 RTP 两件在 odm firmware（解锁/录入反馈，非传感器固件）。
- 无传感器固件供给件：数据通路不在 dtbo、推定 TEE 安全通路，
  Linux 侧无可打包供给，维持排除。

### NFC：NXP 服务实证，型号仍超集

- `odm_a/bin/hw/android.hardware.nqnfc-service.nxp` + rc、
  `odm_a/etc/libnfc-nxp.conf`/`libnfc-nxp_RF.conf`/`libnfc-nci.conf`、
  permissions 含 nfc.ese/hce/hcef/uicc——NXP NCI 栈与 eSE 声明实证，
  与 dtbo `qcom,sn-nci`+szone=enable 互洽；`stm_nfc_i2c` 命名张力
  仍未裁决（超集/改名/双供未知）。
- vendor 侧 libnfc 配置为 SN100/SN220/SN300 超集并存，芯片具体型号
  仍未知，不得凭配置名定版；`bin/nqnfcinfo` 在册。
- 固件：`vendor_a/lib64/qsn*.bin` 一组（qsn1/qsn2 系列多件）在册，
  供给存在但选份规则（型号/时钟对应）未知，组包前须定性；
  mi_t1_chip 定性仍开放。

## 阻塞分级

| 组 | 级别 | 主阻塞 |
|---|---|---|
| 传感器 | L2 可立项预备 | 与音频共用 H-PD-2（pd-mapper 注册表 + adsprpcd sensorspd 参数全缺）；SSC 注册表/persist overlay 策略；双供装配判别；libssc+iio-sensor-proxy 用户空间未定。ADSP 四路共享单点 R-044 不变 |
| NFC | 单独立项，后置 | 芯片型号/选份、stm_nfc_i2c 绑定关系、eSE/szone 支付栈、mi_t1 定性、rfkill 替代件衔接、neard/libnfc 用户空间未定 |
| 指纹 | 排除，不立项 | TEE + 闭源算法栈，数据通路无 DT 声明，Linux 无供给路径；仅清单定版 |

热区 12 路（fragment@45）是 AP 可见遥测面、L0 已引用，与 SSC
传感器两条独立路径，不在本清单阻塞内。

## 边界

闭包为符号依赖口径，非 DT 供应商闭包；供给为清单存在性，
非可用性。运行时、装配、U1 等同全部未证。探针 NO-GO、
UNVERIFIED 禁刷不变。
