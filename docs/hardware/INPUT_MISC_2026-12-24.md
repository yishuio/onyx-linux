# ONYX 按键 / 振动 / LED 离线清单（2026-12-24，并行 AN）

- 范围：主机侧只读。未碰设备、未用 ADB/Fastboot、未刷写、未运行固件包内脚本、未改共享看板；只解析同版本官方样本 `OS3.0.303.0.WOLCNXM` 的 `dtbo.img`、`vendor_boot.img` 内两份基底 DTB、vendor 模块清单/元数据与样本 IKCONFIG。专有波形只记长度与 SHA256，不转录。
- 证据等级：`已验证（本项目，离线样本）`。样本与本机逐字节等同未证（U1 残余），Linux 功能验证仍为零；节点存在、模块存在、modules.load 出现均不等于装配或可用。
- 一句话结论：**L0 按键路径在 DT 层基本定版**——电源键与音量下键走 PMIC PON，音量上键走 PMIC GPIO；振动是 AW8697 / SIH6887 双供二选一形态（同总线、同 reset/IRQ），另有 PMIC LDO vibrator 节点但驱动归属未明；LED 分三组——AW21024 RGB（板级节点明确）、PMIC LPG RGB（基底参考节点，装配未证）、PMIC flash/torch（dtbo 把实际通道收窄到 0+3 并大幅降流）。振动与 LED 不进 L0，维持 L2/后置。

## 1. 样本与解析口径

| 输入 | 实测 |
|---|---|
| `dtbo.img` | 18,874,368 B，SHA256 `d46764e47e28fc0ab3b63879abaae93979a741fa4ef2e0164d868968dc3a952b`；单 overlay 440,076 B，SHA256 `fd7c8a4c61a07dd101d5a1d8ddd00290f0c03867bf51c0b9304d49344cf1d70b`，1682 节点 |
| `vendor_boot.img` | 100,663,296 B，SHA256 `4a050d92d149551b3f10ae62c9cc6210fa9b6b81cb01fd9377e1631be8e23136`；DTB 区为两份拼接 FDT：Tuna 483,475 B（offset 27,541,504）+ Tuna 7 483,315 B（offset 28,024,979） |
| 模块清单 | `firmware/ko-manifest.tsv` SHA256 `749bdcaaa06bed42d33f4c3be044bbb0c1e23e0e7a94111510ef57c7e9e11100` |
| 样本 IKCONFIG | `artifacts/kmi-2026-12-24/stock-ikconfig.txt` SHA256 `4fb30c55e3761a1bbe5f24b1dd453763a652907b9e16955156ea7ce6cc3e7afd` |

解析方法：标准库自写 FDT 解析（本机无 dtc），按 `__fixups__` 把 fragment target 解析到基底 label；两份基底 DTB 的本清单相关节点逐项相同，仅 phandle 编号不同，下文合并叙述。`status` 缺失按 DT 惯例记为默认启用，但不据此宣称装配。数值单位凡属性名未自带者标「推定」。

结构要点与面板/音频/充电一致：**板级节点主要由 dtbo overlay 注入**（AW21024、双振动芯片、PMIC vibrator、flash 参数收窄、camera-flash），基底 DTB 提供 SoC/PMIC 级节点（PON 按键、gpio-keys、LPG、flash_led）。UEFI DT 透传若丢 overlay，振动/LED 板级节点与 flash 降流参数将整体缺失——尤其 flash 电流会回退到基底 1500 mA 口径，见 §4.3 的安全含义。

## 2. 按键（L0 IN）

### 2.1 节点清单

| 按键 | 路径 / compatible | 事件码 | 中断 / GPIO | 其他属性 |
|---|---|---|---|---|
| 电源键 | 基底 `/soc/qcom,spmi@c42d000/qcom,pmk8550@0/pon_hlos@1300/pwrkey`，`qcom,pmk8350-pwrkey` | `linux,code=116`（KEY_POWER） | SPMI 中断 `<0 19 7 3>` | 父节点 `qcom,pm8998-pon`，reg `<0x1300 0x800>`，reg-names `pon_hlos/pon_pbs` |
| 音量下键（resin） | 同父 `resin`，`qcom,pmk8350-resin` | `linux,code=114`（KEY_VOLUMEDOWN） | SPMI 中断 `<0 19 6 3>` | resin 即 PMIC 侧音量下键输入；无独立 gpio-keys 节点 |
| 音量上键 | 基底 `/soc/gpio_key/vol_up`，父 `gpio-keys`；dtbo fragment@18 以同名节点覆盖确认 | `linux,code=115`（KEY_VOLUMEUP），`linux,input-type=1`（EV_KEY） | `gpios=<&pmxr2230_gpios 6 1>`（PMIC GPIO6，flag 1 推定 active-low）；pinctrl `key_vol_up_default`：`gpio6`、input-enable、bias-pull-up、power-source 1 | `gpio-key,wakeup`、`debounce-interval=15`（推定 ms）、`linux,can-disable` |
| 长按看门狗事件 | 同 PON 父 `pwrkey-bark`（`qcom,pmk8350-pwrkey-bark`） | 116 | `<0 19 0 3>` | 长按 bark 阈值事件，非独立物理键 |
| 组合长按事件 | 同 PON 父 `pwrkey-resin-bark`（`qcom,pmk8350-pwrkey-resin-bark`） | 116 | `<0 19 2 3>` | 电源+音量下组合 bark；硬件强制复位语义不在 DT 内，须上机前文档固定（既有纪律不变） |

补充：

- 基底另有 `qcom,pmic-pon-log`（nvmem `pon_log0/pon_log1`），可作开机原因/PON 日志来源候选；Linux 侧可读性 `未知`，只登记。
- dtbo fragment@18 对 `gpio_key/vol_up` 的覆盖与基底逐项一致（同一 GPIO6、同一事件码、wakeup/debounce 不变），说明音量上键是板级确认项而非参考残留。
- 未发现其他物理键节点（无相机键、AI 键、静音拨杆类 gpio-keys 子节点）；指纹不在本清单范围。

### 2.2 驱动与内核配置

- `pm8941-pwrkey.ko`（29,000 B，SHA256 `198c1fcffbef5105be5a7b62c34fdf7d1dae546fab164a36321db05bd17707a3`）：OF alias 覆盖 `qcom,pmk8350-pwrkey/resin/pwrkey-bark/pwrkey-resin-bark` 四节点，与 DT 逐一对应；vendor_dlkm 与 vendor_boot 双份同哈希；`modules.load` vendor_dlkm 第 114 行、recovery 第 253 行。
- gpio-keys 为样本内核内建：IKCONFIG `CONFIG_KEYBOARD_GPIO=y`、`CONFIG_INPUT_EVDEV=y`、`CONFIG_INPUT_KEYBOARD=y`；boot.img 字符串含 `gpio-keys/input0` 互证。音量上键不依赖 vendor 模块，但依赖 PMIC GPIO/pinctrl（`qcom,pmxr2230-gpio`）先 probe。
- 唤醒口径：只有音量上键带 `gpio-key,wakeup`；PON 节点无 wakeup 属性。既有设计「电源键为唯一预设唤醒路径、音量键不作唤醒源」与 DT 不完全同向——电源键唤醒靠 PMIC PON 硬件语义（`理论兼容`），音量上键 wakeup 是否在 Linux 侧真能唤醒须实测；首发不得据 DT 属性改判唤醒矩阵。

### 2.3 L0 验收判据（设计输入，未授权执行）

1. evdev 三键事件码 116/114/115 与按下/释放边沿逐一实测，长按 bark 事件与普通电源键事件可区分；
2. 电源键短按语义只映射熄屏/亮屏（DPMS），不映射 suspend（与电源设计一致）；
3. 音量键在 initramfs/无桌面时可作恢复组合键记录，但盲操作路径不依赖按键反馈（无振动/LED 确认前）；
4. 按键全失效时 USB gadget/SSH 诊断通道独立存活（故障隔离不变）。

## 3. 振动（L2，OUT of L0/L1）

### 3.1 双供二选一：AW8697 / SIH6887

dtbo fragment@61 target 为 `qupv3_se5_i2c`（基底 `/soc/qcom,qupv3_1_geni_se@ac0000/i2c@a94000`，基底 disabled、overlay 置 `status=ok`），同总线挂两颗振动驱动芯片：

| 项 | AW8697 | SIH6887 |
|---|---|---|
| 节点 | `aw8697_haptic@5A`，`awinic,awinic_haptic`，`status=ok` | `sih6887_haptic@6B`，`silicon,sih_haptic_688X`，无 status（默认启用） |
| I2C 地址 | 0x5A | 0x6B |
| reset / IRQ | tlmm GPIO38 / GPIO135（flag 0） | **同 GPIO38 / GPIO135** |
| pinctrl | fragment@59 三态：reset 拉低 / reset 拉高 / IRQ 输入上拉（drive 2） | 同引脚同电气参数，独立三态节点 |
| LRA 参数 | `f0_pre=1700`（推定 0.1 Hz，即 170 Hz 量级）、`f0_cali_percen=7`、effect_max 197、effect_id_boundary 10 | `vib_f0_pre=1700`、effect_max 197、boundary 10、`lra_name=0809` |
| 升压参数 | 双套并存：`aw8697_vib_bst_vol_*=14` 与 `aw86927_vib_bst_vol_*=95`（default/ram/rtp 三档同值；单位/编码 `未知`，疑驱动按 chip id 二选一） | `vib_bst_vol_default=92`（编码 `未知`） |
| 波形 | `vib_rtp_time` 700 B（SHA256 `5dde568c8118b73585103bad45bee4f5a26fee9bc56df891786ccc56c9addad3`，不转录）；子节点 `wf_0..wf_9` 带 `qcom,wf-*` 属性（play-rate 20000 µs，wf_4 为 28000 µs；vmax 3600 mV；pattern 2–3 B 只记哈希） | 无 wf 子节点 |
| 额外中断属性 | 无 | `interrupt=<26 1>`（与 irq-gpio 并存，语义 `未知`） |

判读（`理论兼容`）：同总线、同 reset、同 IRQ、双节点同时启用，是典型的**双供应商二选一装配**——同一块板只焊一颗，另一颗 probe 时 I2C 无应答/chip id 不符而失败。本机装的是哪颗 `未知`，须只读采集（dmesg probe 结果或 I2C 地址应答）判别；不得据节点 status 宣称。两驱动均依赖 `miev.ko`（仅 vendor_boot 有，36,024 B，SHA256 `3fc43a1008bcd2621ee404b7e4639dee54cfab150f4305407598f11f59757727`，first-stage/recovery 加载），闭包须含 miev。

模块侧：

- `aw8697-haptic.ko`（352,648 B，SHA256 `e512d821b3aab234d9cc7279d2f88acc96498ea6d68d275a68bc95a052cc93f8`，depends `miev`，alias `i2c:awinic_haptic`）：字符串含 aw8697/aw86927 双 chip 路径、FF input device、RAM 波形固件 `request_firmware`（文件名未明示，`未知`，待 vendor 分区清单）。
- `si_haptic.ko`（256,368 B，SHA256 `021d561b5a06a403aaab49d7bb925115492ae31a752bbb4f49ffe2422401318e`，depends `miev`，无 OF/I2C alias 导出）：字符串含 `sih_haptic`、FF input device、RAM 固件更新；compatible 匹配靠驱动内表（字符串未见 `silicon,sih_haptic_688X` 字面，匹配方式 `未知`，probe 失败形态须实测）。
- 加载顺序（vendor_dlkm modules.load）：`qcom-hv-haptics` 115 → `si_haptic` 118 → `aw8697-haptic` 119，紧随 `pm8941-pwrkey` 114；recovery 同序（253–258）。

### 3.2 其他振动路径（超集/未装配判读）

| 路径 | DT 证据 | 模块证据 | 判读 |
|---|---|---|---|
| PMIC LDO vibrator | dtbo fragment@0 在 `qcom,pm7550ba@7` 下注入 `qcom,vibrator@df00`，`qcom,qpnp-vibrator-ldo`，`status=okay`，`qcom,vib-ldo-volt-uv=3000000`（3.0 V），`qcom,disable-overdrive` | 模块清单无 qpnp-vibrator 对应 .ko；样本 IKCONFIG 无对应内建项（`INPUT_REGULATOR_HAPTIC` 未设）；boot.img 字符串无此 compatible | 节点启用但驱动归属 `未知`：可能是公共超集残留、由其他模块兼管，或 Android 侧走 HAL 直控。**不得宣称存在第二振动源**；LRA 由 §3.1 芯片驱动是主判读 |
| Qualcomm HV haptics | 基底+dtbo 均无 `qcom,hv-haptics/pm8350b-haptics/pm5100-haptics` 节点 | `qcom-hv-haptics.ko`（203,920 B，SHA256 `318303a1c9c5a3e07488fb9b9960ddbd99c6dca594cb58090dcf2e91bbd2bbdd`，depends `mca_qcom_subpmic_proxy,rproc_qcom_common,miev`）在 load 表内 | 公共超集，未装配；其 MCA/ADSP 依赖链不为振动引入首发 |
| SoundWire haptics | dtbo fragment@48 `swr_haptics@f0170220`，`qcom,pmih010x-swr-haptics`，**status=disabled** | `swr_haptics_dlkm.ko`（49,928 B，SHA256 `d709332f6194421a2abeec5687c59fdd6fa3ea3734f28c4806ffddc418279847`）在 load 表重复出现 4 次（多配置拼接） | 明确未装配；与音频 rx-macro 耦合，音频实验时勿误启 |

### 3.3 设计约束

- 振动维持 L2：L0/L1 不加载双供驱动、不以振动作任何确认反馈；`miev` 若因其他子系统已加载，不顺带启用振动。
- 首次实验前置：判别本机芯片（AW vs SIH）、波形固件文件清单与哈希、升压编码语义确认；实验只用低强度短时 effect，禁止长时间满幅 RTP（LRA 过热/机械疲劳风险，参数未经本机标定）。
- 双节点同 IRQ：未装配一侧驱动若误 probe 成功或抢占 GPIO135，须以 dmesg 证伪；验收含「只有一个 FF 设备注册」。

## 4. LED（L2，OUT of L0/L1；flash 电流参数为安全相关）

### 4.1 AW21024 RGB（板级明确）

- 节点：dtbo fragment@29 target `qupv3_se6_i2c`（基底 `i2c@a98000`，overlay 置 ok），`aw21024_led@30`，compatible `awinic,aw21024_led`，`status=ok`，I2C 0x30，reset tlmm GPIO148。
- 参数：`apse_mode`、`clk_pwm=1`、`max_brightness=255`、`led_current=127`、`brightness=125`、白平衡 `led_wbr/wbg/wbb=255/200/175`（编码语义 `未知`，原样登记）。
- 模块：`leds-awrgb21024.ko`（39,576 B，SHA256 `1cb83dfa9bfa7d24c4ed1d9d9a5c1019c1aa759982aa112e8437f10dee8a9af8`，alias `i2c:aw21024_led`，无 depends）；字符串含 RGB/呼吸灯 sysfs（`rgbcolor`）与 chip id 校验。vendor_dlkm load 第 200 行。
- 判读：板级注入 + status ok + 参数齐全，是三组 LED 中装配证据最强的一组；物理位置/用途（通知灯/氛围灯）`未知`，不得宣称。样本 IKCONFIG `LEDS_CLASS=y`、`LEDS_CLASS_MULTICOLOR=y`、`LEDS_TRIGGERS=y`，框架层无缺口。

### 4.2 PMIC LPG RGB（基底参考，装配未证）

- 节点：基底 `/soc/qcom,spmi@c42d000/qcom,pmxr2230@1/led-controller`，compatible `qcom,pm8350c-pwm`，子节点 `led@1/2/3` label `red/green/blue`（color 1/2/3），nvmem `lpg_chan_sdam/lut_sdam`；无 status（默认启用），dtbo 无任何 fragment 修改它。
- 模块：`leds-qcom-lpg.ko`（44,952 B，SHA256 `602835a2ab4d9563678b59aecf7ac4a38858d9da72b6d71657046bf729334ef8`，alias 含 `qcom,pm8350c-pwm` 与 `qcom,pmk8550-pwm`），load 第 198 行。
- 判读：基底 SoC 参考节点 + 通用模块，与 AW21024 功能重叠；是否真有 LED 接在 LPG 通道上 `未知`。与 §4.1 二选一或并存均不能离线定版，验收以 sysfs LED 设备枚举 + 点亮实测为准；在此之前不为 LPG 设计通知灯路径。

### 4.3 Flash / torch（PMIC，dtbo 大幅降流——安全相关）

基底节点：`/soc/qcom,spmi@c42d000/qcom,pmxr2230@1/qcom,flash_led@ee00`，compatible `qcom,qti-pm8350c-flash-led`，`status=ok`，中断 `led-fault-irq/all-ramp-down-done-irq/all-ramp-up-done-irq`，`qcom,thermal-derate-current=<200 500>`（推定 mA）。基底子通道 flash_0..3（max 1500 mA、duration 1280 ms、ires 12500 µA）、torch_0..3（max 500 mA、ires 12500 µA）、led_switch_0/1/2（mask 9/6/15，symmetry-en）。

dtbo fragment@129–136 逐通道收窄（合并后口径）：

| 通道 | 基底 | dtbo 覆盖 | 合并后 |
|---|---|---|---|
| flash_0 | 1500 mA / 1280 ms / ires 12500 | fragment@130：300 mA / 300 ms / ires 5000，`xiaomi,max-duration-ms=300` | **300 mA / 300 ms** |
| flash_3 | 同上 | fragment@131：同 flash_0 | **300 mA / 300 ms** |
| flash_1 / flash_2 | 1500 mA / 1280 ms | 无覆盖 | 保持基底值（但无 camera 引用，见下） |
| torch_0 | 500 mA / ires 12500 | fragment@132：300 mA / ires 5000，`xiaomi,currents-with-time=<300 150>`、`xiaomi,time-for-currents=<5000 -1>` | **300 mA，5 s 后降 150 mA**（推定 ms/mA） |
| torch_3 | 同上 | fragment@133：同 torch_0 | 同 torch_0 |
| torch_1 / torch_2 | 500 mA | 无覆盖 | 保持基底值（无引用） |
| led_switch_0 | mask 9 | fragment@134：mask 9，symmetry-en | mask `0b1001`（通道 0+3） |
| led_switch_1 / _2 | mask 6 / 15 | fragment@135/136 同值确认 | 不变 |

- camera 引用：dtbo fragment@138 `qcom,camera-flash0/1`（label `led_flash_rear_wide/ultra`，status ok）两者的 flash/torch/switch source **全部指向 flash_0/torch_0/switch_0**；switch_0 mask 9 把通道 0 与 3 并联驱动，即实际是一组双通道 LED（0+3），flash_1/2、torch_1/2 为未引用残留。
- 热保护：dtbo fragment@44/45 `flash_therm` 热区（pmxr2230 ADC 通道 328），trip 125 °C passive（推定 m°C 125000）两档；与充电 `charger_therm` 同为 PMIC 侧阈值，不得与电池温度混用。
- 模块：`leds-qti-flash.ko`（61,976 B，SHA256 `a3bba9cabb728653846dccc72697db830c9155464e3eb503024415d6a9940c87`，字符串含 `qcom,qti-pm8350c-flash-led`，depends `mca_qcom_subpmic_proxy` 全链），load 第 199 行；`leds-qcom-flash.ko`（24,456 B，SHA256 `84e256a0462ea3d82b4195e5faeb04e3bb5226bfcfefbb0aa9b34868fdf4a00c`，alias `qcom,spmi-flash-led`）在 DT 中**无对应节点**，为超集残留。
- **安全含义**：flash/torch 的安全电流口径完全由 dtbo overlay 定义（300 mA vs 基底 1500/500 mA）。任何只透传基底 FDT、丢 overlay 的启动形态下，**禁止加载 `leds-qti-flash` 或点亮 torch/flash**——基底参数是 SoC 参考值，不是 onyx LED 的额定值。手电筒功能即使在 L2 也须以合并后 DT + 300 mA 上限 + 5 s 降流为验收口径，禁止 sysfs 直写绕过 duration/降流。

### 4.4 背光口径澄清

面板背光为 DCS 控制（`bl_ctrl_dcs`，max 16383，见 DTBO_PANEL_TOUCH 文档），不走 LPG/PWM/WLED；本清单 LED 与显示背光无耦合，L1 亮度路径不依赖 §4.1/§4.2 任一组。

## 5. 模块与加载顺序汇总

| 模块 | 大小 B | SHA256 前缀 | depends | vendor_dlkm load 行 | DT 对应 |
|---|---|---|---|---|---|
| `pm8941-pwrkey.ko` | 29,000 | `198c1fcf…` | — | 114 | PON 四节点 ✔ |
| `qcom-hv-haptics.ko` | 203,920 | `318303a1…` | MCA 链 + miev | 115 | 无节点（超集） |
| `si_haptic.ko` | 256,368 | `021d561b…` | miev | 118 | SIH6887（双供之一） |
| `aw8697-haptic.ko` | 352,648 | `e512d821…` | miev | 119 | AW8697（双供之一） |
| `leds-qcom-flash.ko` | 24,456 | `84e256a0…` | — | 197 | 无节点（超集） |
| `leds-qcom-lpg.ko` | 44,952 | `602835a2…` | — | 198 | LPG RGB（装配未证） |
| `leds-qti-flash.ko` | 61,976 | `a3bba9ca…` | MCA 链 | 199 | flash_led ✔（须 overlay 参数） |
| `leds-awrgb21024.ko` | 39,576 | `1cb83dfa…` | — | 200 | AW21024 ✔ |
| `swr_haptics_dlkm.ko` | 49,928 | `d709332f…` | swr + MCA 链 | 326（重复块） | disabled |
| `miev.ko` | 36,024 | `3fc43a10…` | — | vendor_boot first-stage | 双供振动共同依赖 |

注：modules.load 含多配置重复块，行号只作样本登记；实际加载以 modprobe 依赖闭包为准。`leds-qti-flash` 与 `qcom-hv-haptics` 的 MCA 依赖链意味着加载它们会拉起 MCA/ADSP glink 全栈——L0/L1 不为 LED/振动引入该链。

## 6. 未关闭项与下一步（主机侧可先行）

1. 本机振动芯片判别（AW8697 vs SIH6887）与波形固件文件名/哈希——待 vendor 分区清单或只读采集；升压编码（14/95/92）语义待驱动源码或 datasheet 交叉核对。
2. `qcom,qpnp-vibrator-ldo` 驱动归属：查 vendor HAL/服务清单是否直控 PMIC LDO；在此之前按超集残留处理。
3. AW21024 物理用途与 LPG 是否真接 LED：待只读采集 sysfs LED 枚举对照；二者不得同时设计为通知灯。
4. PON bark 阈值、长按强制关机/组合键回 fastboot 的硬件时序：DT 无参数，须以文档+实测固定（既有探针手册纪律）。
5. 音量上键 wakeup 与电源键 PON 唤醒的 Linux 实测，纳入 L0 验收而非离线定版。
6. flash/torch 在合并 DT 下的 sysfs 形态（led class flash 与 camera trigger 的关系）待 L2 评审；相机排除首发/L1 不变，手电筒独立于相机栈的可行性单独评估。

## 7. 边界重申

- 本清单不改变 L0 冻结子集：按键 IN（§2），振动/LED/flash 全部 OUT，不得以「顺手」名义进入首发镜像；变更须先记 DECISION_LOG。
- 离线样本 ≠ 本机等同（U1）；双供/超集判读为 `理论兼容`，装配以本机只读采集与功能实测为准。
- flash 电流安全口径以 dtbo 合并后参数为准；丢 overlay 形态禁止点亮。振动实验、LED 点亮、按键唤醒实验均须单独授权并满足备份/恢复门禁，本文仅为设计输入。
