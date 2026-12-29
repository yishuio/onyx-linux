# 相机预备清单（2026-12-25，主机侧只读）

UNVERIFIED，未组镜像、未碰设备。承
[CAMERA_MODEM_EXCLUSION_2026-12-24.md](CAMERA_MODEM_EXCLUSION_2026-12-24.md)
冻结口径：相机排除 L0/L1、L2 不预承诺、单独立项。本清单只补
闭包实算与供给枚举，不改变范围，探针 NO-GO 不变。签名假设
(a) 保留 protected 表（2026-12-25 已定版）。方法：复用
`scripts/l0-module-closure.py` 依赖边；供给核
`firmware/vendor-odm-manifest.tsv` 与 `firmware/ko-manifest.tsv`。

## 闭包（本线实算）

根 `camera / cameramsger / camcc-tuna / leds-qti-flash`：
**67 件 / 11,808,480 B**，vendor_boot 65 + vendor_dlkm 2
（camera 6,885,528 B、cameramsger 61,176 B 仅 vendor_dlkm），
缺提供方 0。拖入面：Gunyah/qseecom/smcinvoke/smmu_proxy TEE 簇、
q6v5_pas/q6v5/sysmon（ICP remoteproc 链）、mem_buf/secure_buffer、
msm_mmrm、synx/msm_hw_fence，以及 leds-qti-flash 拖入的 mca
充电簇 13 件（与显示闭包同类超集，入镜像前须裁剪定性）。
camcc 另有 sun/kera 变体件在册，tuna 为本机口径，未逐件裁决。

CRC/protected：继承全集结论（kmi-check 6344/6344、vendor
unsigned ∩ protected = 0），本线未逐件重跑；67 件全 vendor
未签名，假设 (a) 下零拒载面。模块能加载 ≠ 能出帧（见排除论证）。

## 供给（vendor/odm 清单实证，本线新增）

### 传感器型号已可枚举（三摄双供形态）

odm `lib64/camera/` sensormodule/tuned/eeprom/actuator 文件名实证：

| 位 | 传感器 | 模组双供 | EEPROM / 执行器 |
|---|---|---|---|
| 主摄 wide | Sony IMX882 | aac / ofilm | gt24p128f；actuator gt9764ber |
| 超广角 ultra | OmniVision OV08F | aac / sunny | eeprom 件在册（型号未标） |
| 前摄 front | OmniVision OV20B40 | aac / sunny | gt24p64f |

tuned 件每供一份（主摄约 29.4 MB、超广约 9.6 MB、前摄约
11.1 MB，另 default 3.76 MB）。本机装配哪一供未知，文件名
不得当装配定版；CSI 通道映射、供电/时钟/reset、OIS 拓扑
仍未知。注：qsh_camera 配置另有 ov32c4c/imx688 字样，为
SSC 超集噪声，不得据此增摄。

### 用户态与固件供给面（Android 形态，Linux 不可直接用）

- vendor `lib64/camera/` 238 件 / 166,738,996 B，odm
  `lib64/camera/` 106 件 / 128,348,078 B，odm camera 相关
  共 1,152 条 / 约 1.27 GB（含资源/水印等）；HAL 服务
  `vendor.qti.camera.provider-service_64`、Xiaomi
  dynamiccameraserver、external provider 均在册——全是
  CHI/ISP/3A 闭源栈，供给存在但无 Linux 管线可消费。
- ICP 固件：`CAMERA_ICP*.elf` 多变体（vendor 97 条
  CAMERA 固件 / 17,591,660 B，含 970 分段 mdt/b00..），
  供给实证，选份规则（170/970/1_970 对应关系）未知。
- 校准/tuning 合法再分发路径未定；tuned bin 为专有件，
  不得入研究包/镜像分发。

## 阻塞分级

| 目标 | 级别 | 主阻塞 |
|---|---|---|
| RAW 抓取研究 | 单独立项，后置（L2 之后评估） | 主线 camss 无 SM8735 资源；传感器驱动选型（IMX882/OV08F/OV20B40 主线支持度未核）；CSI/供电/reset 拓扑未知；装配双供判别；隐私指示方案 |
| 可用相机 | 排除，不预承诺 | ISP/3A/libcamera pipeline 全缺；tuning/校准专有且再分发未定；同类平台最佳先例仅 RAW10 |

与指纹同级处置：清单定版、功能排除。传感器型号枚举只
降低 RAW 立项的信息门槛，不构成接近可用。L0/L1 验收继续
执行排除论证 §4 负向检查（HAL 缺席、ICP 不自启）。

## 边界

闭包为符号依赖口径，非 DT 供应商闭包；供给为清单存在性，
非可用性。装配、运行时、U1 等同全部未证。探针 NO-GO、
UNVERIFIED 禁刷不变。
