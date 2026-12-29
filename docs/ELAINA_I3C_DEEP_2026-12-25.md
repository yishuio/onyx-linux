# 伊蕾娜补线结论落盘：I3C 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。I3C 非 bring-up 前置，本结论不改分级、不改 UKI v4 绑定、不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）I3C 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她随后确认研究包 708 条目版为准（结论本身未明示基准版）；只核查、未提交任何东西。

## 1. 驱动未合入；master/SDR-only PIO

- 【已验证（转达）】`i3c-master-qcom` 非 mainline 名、无合入；v1 `qcom-i3c-master`、v3 起 `i3c-qcom-geni`/`qcom,geni-i3c`，2026-12-21 v8 补丁串 binding 质疑（interrupts-extended）未决、无 Applied。v6 在 8550 MTP SDR 测试，v7 有 kaanapali 构建错，v8 补 IBI_C 双 reg、manager 拒 HDR、DAA 部分实现。
- 【已验证（转达）】QUPv3 GENI SE 固件形态，IBI_C 伴随不初始化则 SDR 地址不通、v8 才补。master/SDR-only PIO，无 IBI/Hot/HDR；legacy I2C 走 SE-DMA，GPI 不支持、FIFO 禁用则 probe 败。
- 【源码依据（转达）】compatible 为 const 无 SoC 后缀，必填双 reg（SE+IBI）、单 core clock、interrupts-extended ≥2（GIC+PDC）、interconnect 2-3，可选 PD/OPP/dmas；resets/iommus 未现定稿、非 ABI。CCC 白名单表外返回 false，DAA PID/BCR/DCR 失败注册，ENEC ≠ IBI；速率 100k/400k/1M/12.5M、源 19.2/100 MHz 精确分频，超时 250ms。
- 【查不到（转达）】8650/8750 测试与零售启用；理论 QUPv3 SE/IBI/PDC/clock 未验不能平移（推断）。
- 本地对照：本地无 I3C 驱动/节点登记，vendor 闭包与 L0 89 件不含 I3C 面；驱动未合入与本地「主线无 SM8735 支持」总览同向，不为未合入驱动写 DTS、不预留 compatible。

## 2. GENI 生态与所有权：TZ QUPAC 决定，AP 不能直访传感器

- 【已验证（转达）】单 QUP ≤8 SE、固件含 I3C，TZ `oem_qupac` 加载；i2c 驱动不承担 I3C，Linux 侧固件加载只见 I2C/SPI/UART，GSI/TZ 的 I3C 路径查不到。
- 【已验证（转达）】kona 先例 I3C 在 HLOS FIFO、camera/触控 I2C、指纹/NFC 在 TZ；X2 只有 aDSP/TZ 策略；2026 指南预留不得改派，QUPAC 随板。onyx 的 QUPAC 分配查不到，须 AC_HLOS+I3C+FIFO 才成立（推断）。
- 【已验证（转达）】触控零售先例 SPI 为主（8550 GT9916 SPI、sheng/Y700/marble/redwood SPI），Berlin 无 i3c 驱动、2026 仍 I2C；传感器 SSC 在 DSP QUP I3C 固件、AP 不能直访走 QMI，CCI 为 I2C，TCS I2C、ToF 分配查不到。
- 本地对照：本地触控已定 NT38771 SPI + Xiaomi THP（SE4 GPI-only、19.2 MHz），与转达「触控 SPI 主、I2C 辅、零售 I3C 查不到」同向，不得称触控走 I3C；传感器本地 stock 链 sscrpcd/pd-mapper/adsprpcd、H-PD-2 BLOCKED 不变，SSC 非 AP 直连与本地登记一致。SE 所有权本地仅 SE4/SE11 两样本点、eSE 占用未判明，QUPAC 表未采集，不默认任何 SE 可改派 I3C。

## 3. onyx 原文：AP 无 I3C 节点，vendor binding 示例非实例

- 【已验证·onyx（转达）】aliases 无 i3c、overlay 无注入，AP 无 I3C 节点/从设备/pinctrl；QUP 分配 se6 aw21024、se0 NFC（gpio55/114/115）、se10 IR、se4 disable 且 se4_spi novatek、charger se11，mtp st_fts 被 disable 覆盖；传感器 AP 无、SLPI 不能证。
- 【已验证·onyx（转达）】wrapper `0xac0000`/`0x8c0000`、SE0-15 disabled 的 i2c+spi 兄弟节点，SE3/9 i2c、SE7 debug、SE14 HS，无 i3c；同 SE 共享为推断，第三兄弟启用即 shared 雷区。pinctrl 只有 i2c/spi 无 i3c，电气参数查不到不得猜。vendor binding 同 compatible 示例非实例且自相矛盾、过不了 validate；kera 无节点反证只能从零（推断），IBI/PDC/ctrl 未知、不能断 SE0。
- 本地对照：se4_spi novatek 与本地 NT38771 SE4、charger se11 与本地 SE11 I2C 两样本点同向，NFC gpio55/114/115 与本地样本一致但 ST21NFC 与 dtbo 节点 `qcom,sn-nci` 不匹配、NFC 后置 L0 OUT 不变；aw21024/IR 分配本地未逐项转录复核、只作转达记录。onyx-v-oss 未核未采用；AP 无 I3C 节点与本地零登记一致，但不得据此断言硅上无 I3C 能力。

## 4. 迁移姿势：静态审计先行，非直接启用

- 【推断（转达）】第一阶段静态审计+binding+候选只读，非直接启用，I3C 非 bring-up 前置。复用骨架加 IBI/PDC/pinctrl、同 SE 保持 disabled；门序静态/shared/QUPAC → validate mainline 三协议一 ok → 只读 I2C+GET、DAA 单独授权 → 逐设备 IBI/suspend/HyperOS 共存。非真实/HDR/IBI、非改 NFC/触摸/充电、未授权 DAA；双 OS/dynamic/pinctrl/SLPI 排除。
- 本地对照：本地未实施任何 I3C 审计候选、未定版门序，只登记转达推断；触控 L0 OUT/L1 预备、传感器 L2 可预备（等 H-PD-2）、NFC 后置分级不变，不因 I3C 结论提前立项。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 驱动 | `i3c-qcom-geni` v8 未合入、binding 质疑未决；SDR-only PIO、无 IBI/HDR | 转达已验证；本地零登记、不写 DTS |
| 所有权 | TZ QUPAC 决定 SE 归属，onyx 分配查不到；SSC 在 DSP、AP 走 QMI | 转达已验证；本地 SE4/SE11 样本点、QUPAC 未采集 |
| 触控/传感器 | 零售触控 SPI 主、I3C 查不到；传感器非 AP 直连 | 转达已验证；本地 NT38771 SPI、H-PD-2 BLOCKED 同向 |
| onyx 原文 | AP 无 I3C 节点/从/pinctrl，vendor binding 示例非实例过不了 validate | 转达已验证；本地 se4/se11/NFC 引脚同向，onyx-v-oss 未采用 |
| 迁移 | 静态审计+binding+候选只读先行，非 bring-up 前置 | 转达推断；本地未实施未立项 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 kdump/crash 一线，与 QRTR/QMI、ramoops/pstore 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
