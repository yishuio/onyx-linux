# 伊蕾娜补线结论落盘：传感器用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。传感器 L2 可预备、L0 OUT 不变，不改 UKI v4 绑定、不阻塞真机三步。本文与既有传感器 SSC 深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）传感器用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 797 条目版为基准核对；只核查、未提交任何东西。芯片/拓扑未知不假设，tuna/kera 不套。

## 1. 结论先行

- 【已验证（转达）】链路 ADSP SSC → QRTR protobuf → libssc → iio-sensor-proxy（SSC 后端）→ D-Bus，hexagonrpcd 供 config/registry；AP 直连 IIO 不适用。
- 【已验证（转达）】proxy 3.9 SSC 后端只暴露加速度、方向、光、接近、罗盘四类；陀螺、气压、步数无 D-Bus 接口；默认禁用、靠 udev 标签启用。
- 【已验证（转达）】Ubuntu/Fedora 默认禁用且无 SSC；NixOS 侧【查不到】。
- 【已验证（转达）】GeoClue 2.8：BeaconDB、GeoIP、ModemManager GNSS、static、compass 源；NixOS 无 ip/compass 开关。
- 【查不到（转达）】实测拓扑、service、registry、芯片、气压计、霍尔。
- 【推断（转达）】墙在 ADSP 厂商校准与 registry，链路可迁移、细节须核。
- 本地对照：本地 stock 链 sscrpcd/pd-mapper/adsprpcd 在册、odm config 64 件，pin 内 libssc 0.4.4/proxy 3.9 求值级、pd-mapper/fastrpc 不在 pin，**H-PD-2 BLOCKED**，传感器 L2 可预备、L0 OUT 不变。转达四类口径与本地 SSC 深查同向，只登记不升级。

## 2. iio-sensor-proxy / libssc

- 【已验证（转达）】claim 计数、polkit 授权；方向/lux/接近/罗盘无数据时报 -1。
- 【源码依据（转达）】只暴露方向不暴露三轴原始值（安全设计）。
- 【已验证（转达）】mutter/gsd、Phosh、KWin 消费 proxy；【推断（转达）】开箱无陀螺。
- 【已验证（转达）】IIO 靠 udev 标签启用；onyx 无 IIO 对照【推断】。
- 【已验证（转达）】SSC DSP 禁 AP 直访，SM8750 ADSP PD service 400、non-secure 缺失则无传感器，SM8735 以 DT 为准。
- 【已验证（转达）】SEE protobuf、libssc、ssccli 可读三轴，proto 清单【查不到】。
- 【已验证（转达）】hexagonrpcd 供 config/registry（sns/acdb），无它阻塞/崩溃，错 ADSP 循环重启。
- 【已验证（转达）】陀螺 SEE 层有、proxy 层无；气压计缺口、虚拟传感器无。
- 【已验证（转达）】校准 registry 复用 persist，格式化丢失【推断】，重校准无先例，matrix 写零反转。
- 【已验证（转达）】先例 OnePlus 6、Fairphone 5、Pad；X13s 完整度【查不到】，X1E 闭源。
- 本地对照：本地 registry/persist 关系未采集，格式化/OTA 影响未定版；persist 属 B 集已加密备份，不得为传感器校准直写。H-PD-2 未解前不接入。

## 3. GeoClue

- 【已验证（转达）】2.8 BeaconDB 为 ip 源、MLS 已退役，submit 默认关。
- 【已验证（转达）】MM Location 不直连 QMI；权限错静默回退 GeoIP，须查日志 accuracy 辨源。
- 【已验证（转达）】WiFi 源走 wpa，iwd 回退；【推断（转达）】覆盖不替代 GNSS。
- 【源码依据（转达）】whitelist/Authorize/portal 授权，submit opt-in。
- 【源码依据（转达）】NixOS 选项齐但无 ip/compass 段、须 drop-in；SSC 构建【查不到】。
- 【已验证（转达）】合成器直连 proxy，GeoClue 罗盘真北是另一条链。
- 本地对照：本地 modemmanager/libqmi 求值级在 pin，LOC 通路未裁决、只读枚举六门未满足，GNSS 不提前立项；GeoClue 只登记。

## 4. onyx 迁移与验收

- 【已验证（转达）】规格含加速度、陀螺、罗盘、光、接近、flicker、红外、GNSS；气压、霍尔【查不到】。
- 【查不到（转达）】芯片、总线、registry；超声接近单独判【推断】。
- 【已验证（转达）】SM8550 works、8650【查不到】、8750 有补丁，8735【查不到】不假设。
- 【推断（转达）】链路 tag 层可迁移，DT PD/service/registry/matrix 形态不可假设。
- 【推断（转达）】验收 L0 打包 → L1 static → L2 WiFi/IP 辨源 → L3 SSC enumerate → L4 D-Bus 四向 → L5 合成器接近降级 → L6 GeoClue 真北 → L7 suspend 重启。非目标：陀螺计步、指纹、红外、GNSS submit。
- 明确查不到（转达）：拓扑、service、芯片、registry、实测、matrix、NixOS、8650、气压、霍尔、gyro 计划。成败在通路文件、校准、tag。
- 本地对照：本地传感器并集 42 件/2.89 MB、唯一 protected 面原厂 rfkill，H-PD-2 BLOCKED 为前置墙；验收阶梯只登记不定版，传感器 L2 可预备、L0 OUT 不变。
- 来源（转达，未本地复核原文）：gitlab.freedesktop.org iio-sensor-proxy 3.9、codeberg.org libssc、manpages.ubuntu.com hexagonrpcd、gitlab.freedesktop.org geoclue releases、man.archlinux.org geoclue.5、NixOS nixpkgs geoclue2 模块、gsmarena Redmi Turbo 4 Pro、github.com/mumuxiao722/fedora-sheng、emainline.gitlab.io SSC、docs.qualcomm.com、lists.openwall.net、github.com/qualcomm-linux/meta-qcom。
