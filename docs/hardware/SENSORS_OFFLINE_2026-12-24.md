# ONYX 离线清单：传感器 / 马达 / NFC / 指纹（2026-12-24）

- 范围：主机侧只读。未碰设备、未刷写、未运行包内脚本、未改共享看板；`dtbo.img` 仅从已核验 Fastboot 包选择性解出到临时目录解析（解析后删除临时副本），不打包、不分发专有二进制；长校准 blob 只记长度，不转录。
- 来源包：`onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz`（溯源见 `firmware/PROVENANCE.md`）；模块交叉核对用 `firmware/ko-manifest.tsv`（925 条）。
- 样本同一性：`dtbo.img` 18,874,368 B，SHA256 `d46764e47e28fc0ab3b63879abaae93979a741fa4ef2e0164d868968dc3a952b`；唯一 overlay 440,076 B，SHA256 `fd7c8a4c61a07dd101d5a1d8ddd00290f0c03867bf51c0b9304d49344cf1d70b`，1682 节点——与并行 E/I 两批解析的样本哈希逐字一致。
- 证据等级：`已验证（本项目，离线样本）`——节点/参数为同版本官方样本 dtbo 实测；与本机逐字节等同未证（U1 残余），Linux 功能验证为零。节点存在 ≠ 本机装配（双供/超集节点见下），不得据此声称任一子系统在 onyx Linux 上可用。
- 可复现：`scripts/parse-dtbo-sensors.py <dtbo.img>`（标准库自写 FDT 解析），SHA256 `3e0c15a84850d76d8e73e9f4de380916a866ae8bf78388a04bb69ee1e6134fc1`，实跑 JSON 与下文一致。
- 定位：四类均在 L0 OUT（传感器/指纹/NFC）或 L2（触觉）清单内（`DRIVER_MATRIX.md` §7.3 冻结），本批只做清单定版，不改变首发范围、不解禁任何门禁。

## 1. 传感器：AP 侧无节点，SSC 推定不变；热区清单定版

### 1.1 运动/环境传感器负证据（dtbo 全量）

对 1682 节点的路径+compatible 做关键词全量搜索，结果全为 0 命中：
`lsm / icm / bmi / ak099 / mmc5 / als / proxim / hall / tof / baro / magnet / gyro / accel / ssc / slpi`。
`sensor` 命中仅相机相关（`cam_sensor_*` pinctrl 与 `qcom,cam-sensor0/1/2`，fragment@137/139/140/141），与运动/环境传感器无关。

结论：dtbo overlay 内**没有**加速度计/陀螺仪/磁力计/光线/距离/霍尔/气压/ToF 的 AP 侧 I2C/SPI 节点，与此前「FDT base 无传感器节点、推定 ADSP SSC」（`DRIVER_FEASIBILITY_PHASE2.md` §2.11）合并后，AP 侧两层（base+overlay）均无节点——传感器挂在 ADSP/SLPI 侧 SSC 的推定进一步加强，但仍是`理论兼容`推定：SSC 注册表内容、传感器型号清单、persist overlay 路径全部`未知`，须 vendor/odm 传感器配置清单或只读采集才能定版（本批未解包 vendor/odm）。

模块侧旁证：`qti_qmi_sensor_v2.ko`（40,576 B，vendor_dlkm 与 vendor_boot 各一份）为 QMI sensor 通道模块，与 SSC 路径形态一致；`adsp_loader_dlkm.ko`、`frpc-adsprpc.ko`、`adsp_sleepmon.ko` 同在清单内。模块存在不证明 SSC 服务在本机可用。

### 1.2 热传感器（dtbo 实测，AP 可见）

fragment@45 热区 12 个：`xo_therm / pa_therm0 / pa_therm1 / cpu_therm / quiet_therm / flash_therm / conn_therm / conn_therm2 / wifi_therm / display_therm / charger_therm / batt_therm`；fragment@43/44 为同名节点的 pinctrl/ADC 通道映射（pmxr2230 与 pm7550ba 两套）。PMIC 侧另有 `qcom,spmi-temp-alarm`（pm7550ba@7 与 pmd802x@4 各一）与 BCL 电流/电压热区（fragment@1/7/10）。此为充电/热管理遥测面，与 §1.1 的 SSC 传感器是两条独立路径；L0 充电遥测/守卫引用此面，不依赖 SSC。

## 2. 马达/触觉：双供 I2C 驱动 IC + PMIC LDO，三条路径并存

### 2.1 双供节点（fragment@61，target `qupv3_se5_i2c`，overlay status ok）

| 项 | SIH6887 | AW8697（配置含 AW86927 超集） |
|---|---|---|
| 节点 | `sih6887_haptic@6B` | `aw8697_haptic@5A` |
| compatible | `silicon,sih_haptic_688X` | `awinic,awinic_haptic` |
| I2C 地址 | 0x6B | 0x5A |
| status | 无（DT 语义默认使能） | `ok` |
| reset / irq | GPIO38 / GPIO135 | GPIO38 / GPIO135（**共用同一对引脚**） |
| pinctrl | fragment@59 `sih_reset_reset/active` + `sih_interrupt_active`（gpio38 低/高、gpio135 上拉输入） | fragment@59 `awinic_gpio_reset/output_high` + `awinic_gpio_int`（同 gpio38/135） |
| f0 预置 | `vib_f0_pre` 1700 | `aw8697_vib_f0_pre` 1700，`aw86927_vib_f0_pre` 亦 1700 |
| effect 上限/边界 | 197 / 10 | 197 / 10（两供一致） |
| 其他 | `lra_name` = `0809`，`vib_bst_vol_default` cell 92 | `vib_rtp_time` 700 B 校准 blob（只记长度）；`wf_0..wf_9` 十组波形，vmax 均 3600 mV，play-rate 20000 µs（wf_4 为 28000 µs）；AW8697 与 AW86927 两套参数并存于同一节点（超集配置，实际芯片型号须运行时 chip-id 区分） |

两节点同总线、同 reset/irq、参数口径一致（f0/effect），形态与面板双供相同：**同一 LRA 马达、两种驱动 IC 供货**，运行时按 I2C 地址/chip-id 识别装配者；本机是哪一供`未知`，须只读采集或探针期 I2C 扫描确认（探针期扫描须单独授权口径内）。LRA 本体型号仅 `0809` 尺寸代号，f0=1700 为预置值口径（单位/实际谐振须校准，不据此定版驱动参数）。

模块侧：`aw8697-haptic.ko`（352,648 B）与 `si_haptic.ko`（256,368 B）双模块均在 vendor_dlkm+vendor_boot 清单内，与双供节点一一对应。

### 2.2 PMIC 与 SWR 两条旁置路径

- `qcom,vibrator@df00`（fragment@0，pm7550ba@7 内，compatible `qcom,qpnp-vibrator-ldo`，status `okay`，`qcom,vib-ldo-volt-uv` 3,000,000 µV，`qcom,disable-overdrive`）——PMIC LDO 直驱路径使能，与 §2.1 的 I2C 驱动 IC 并存；哪条为实际振动通路、是否互为备份`未知`，不得假设 PMIC 路径可直接替代 LRA 驱动（波形/谐振控制能力不同）。
- `swr_haptics@f0170220`（fragment@48，compatible `qcom,pmih010x-swr-haptics`，status **`disabled`**）——SoundWire 触觉路径未装配/未使能，与音频批结论一致；`swr_haptics_dlkm.ko` 在清单内属超集模块。
- `qcom-hv-haptics.ko`（203,920 B）在清单内，为高通 HV 触觉框架模块；与上述三条路径的绑定关系未在本批核对。

## 3. NFC：NXP SN 系列 NCI（qcom,sn-nci），I2C 0x28

| 参数 | 值 |
|---|---|
| 节点 | fragment@36 `nq@28`，target `qupv3_se0_i2c`（bus overlay status ok，`qcom,clk-freq-out` 1,000,000） |
| compatible | `qcom,sn-nci`（高通 SN-NCI 驱动形态，指向 NXP SN 系列 NFC 控制器；具体型号如 SN220/SN300 等 dtbo 内**无字符串**，型号`未知`，不得凭 compatible 猜型号） |
| I2C 地址 | 0x28 |
| GPIO | irq GPIO55（`qcom,sn-irq`，interrupts `<55 0>`，名 `nfc_irq`）；ven GPIO114（`qcom,sn-ven`）；clkreq GPIO115（`qcom,sn-clkreq`） |
| pinctrl | fragment@13（target `tlmm`）`nfc_int_active/suspend`（gpio55，下拉）+ `nfc_enable_active/suspend`（gpio114/115） |
| 安全区 | `qcom,sn-szone` = `enable`——secure zone 使能声明；eSE/安全元件形态与支付栈依赖未核对，Linux 侧不得假设可绕过 |
| status | 节点无 status（默认使能） |

模块侧：`stm_nfc_i2c.ko`（48,136 B，仅 vendor_dlkm）与 `nfc.ko`（182,497 B，system_dlkm，GKI 侧 NFC 核心）同在清单。注意命名张力：dtbo 节点为 `qcom,sn-nci`（NXP 形态），模块名为 `stm_nfc_i2c`（ST 形态）——两者关系（超集模块/驱动改名/双供）本批**不裁决**，登记为待核对项；不得据模块名改判芯片厂商，也不得据节点名假设 `stm_nfc_i2c` 能绑定此节点。

旁置：`mi_t1_chip`（fragment@30，compatible `mdm,mi_t1_chip`，gpio50/51 两线，fragment@37 pinctrl 输出低）+ `gpio-mi-t1.ko`（59,464 B）——小米 T1 芯片 GPIO 控制节点，功能定性（安全芯片相关与否）dtbo 内无说明，`未知`；与 NFC/eSE 的关系不得臆测，单列待核对。

## 4. 指纹：xiaomi-fp 单供声明，数据通路不在 dtbo

| 参数 | 值 |
|---|---|
| 节点 | fragment@26 `xiaomi_fingerprint`，target `soc`，compatible `xiaomi,xiaomi-fp`，status `ok` |
| 供应商声明 | `xiaomi,vendor_names` 仅一项：`O10U_n2_113_311`（单供声明，无第二供应商字符串；代号内部结构不解码，传感器厂商/型号`未知`） |
| GPIO | irq GPIO131（`xiaomi,gpio_irq`，fragment@28 pinctrl 下拉输入）；reset GPIO130（fragment@28 `fingerprint_reset_high/low` 输出高/低） |
| 供电 | `fp_3v3_vreg-supply` → L16B（fragment@27 该轨 3.3 V 定版：min/max/init 均 3,300,000 µV） |
| 事件通道 | `netlink-event` 25 |
| 屏幕耦合 | fragment@119 `fingerprint-screen`（panel 引用 `<360 361 350>`，与触摸节点同一组面板引用）——屏下指纹（FOD）形态的 DT 层实证，与 `CONFIG_FOD_FINGERPRINT=y` 既有记录一致 |
| 数据通路 | 节点**无 reg、无 I2C/SPI 总线挂载**——传感器数据通路不在 dtbo 内声明（推定经 TEE/安全通路，`理论兼容`，未证） |

模块侧：`mi_fp.ko`（71,424 B，vendor_dlkm+vendor_boot）与节点对应。指纹依赖 TEE 与闭源算法栈，维持排除首发/L1、单独立项不承诺（`DRIVER_MATRIX.md` §7.3）；本批仅关闭「节点/引脚/供电/供应商声明」清单缺口，型号与通路仍开放。

## 5. 附带清单（同批 fragment 顺带定版）

- 红外：fragment@38 `ir-spi@0`（target `qupv3_se10_spi`，compatible `ir-spi`，spi-max-frequency 19,200,000，status ok）——红外发射 SPI 节点存在；驱动模块未在清单中以 ir 命名命中，绑定关系`未知`。
- LED：fragment@29 `aw21024_led@30`（target `qupv3_se6_i2c`，compatible `awinic,aw21024_led`，地址 0x30，reset GPIO148，max_brightness 255，led_current 127）+ `leds-awrgb21024.ko`（39,576 B）对应。

## 6. 未关闭项与后续采集清单

1. 传感器型号清单/SSC 注册表：须 vendor/odm 传感器配置清单（离线）或只读采集；在此之前 SSC 路径保持推定，L2 传感器不立项。
2. 马达本机供货（SIH6887 vs AW8697/AW86927）与 PMIC LDO 路径实际通路：只读采集（模块加载记录/I2C 枚举）确认，不靠 dtbo 猜。
3. NFC 芯片具体型号、`stm_nfc_i2c` 与 `qcom,sn-nci` 绑定关系、eSE/szone 形态、mi_t1_chip 定性：四项待核对，NFC 维持单独立项。
4. 指纹传感器厂商/型号与数据通路：`O10U_n2_113_311` 代号不解码，维持排除。
5. 以上全部为离线样本清单；U1 本机等同、运行时装配、Linux 功能验证仍为零，探针 NO-GO 与 L0 冻结不变。
