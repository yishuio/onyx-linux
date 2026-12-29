# 伊蕾娜补线结论落盘：pinctrl 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。pinctrl 主线化不进 L0 分级（L0 走 vendor 闭包），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_PINCTRL_TLMM_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）pinctrl 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 677 条目版为基准核对；只核查、未提交任何东西。

## 1. 三代 TLMM 数据表版本与 pin 数

- 【已验证（转达）】pinctrl-msm：`qcom,sm8550-tlmm` v6.3、8650 v6.8（211 pin）、8750 v6.13（215+4，gpio-ranges 216）；8750 LPASS 用 `sm8650-lpass-lpi` 23 pin。
- 本地对照：与概览线「通用驱动、每代一张数据表」一致，深查补版本号与 pin 数。本地 vendor 侧 `pinctrl-msm`/`pinctrl-tuna` 与 `pinctrl-spmi-gpio/mpp` 供应商样本级已登记，onyx 形态已知；但 SM8735 pin 数/mainline 数据表本地未采集，三代数值（211/215+4/23）不得套 SM8735，LPASS LPI 形态亦不得类推。

## 2. 功能表逐代变化与位定义

- 【已验证（转达）】功能表逐代变：8550 egpio、8750 gp_mn（2026-12 v7.5）、8750 i2c_pull bit13（2026-12-05，bias-pull-up 2200）；位定义 pull0/mux2/drv6/oe9/egpio_present11/enable12/i2c_pull13。
- 本地对照：概览线已登记「漏 i2c_pull 位域静默失效」先例，深查补位号与 gp_mn 新增项。位定义为转达数值，本地未复核寄存器手册、未采集 tuna 功能表；漏位域静默失效印证功能表不得凭相邻代推断补齐，SM8735 表须有可审查硬件依据。

## 3. egpio 与远程所有权现行手段

- 【已验证（转达）】egpio 是 remote enable 机制；`qcom,remote-owned` 提案查不到合入，bootloader `gpio-reserved-ranges` 才是现行 OS 侧手段。
- 本地对照：概览线登记「egpio/remote-owned 语义未定版、共存场景敏感」，深查细化为提案未合入、现行靠 reserved-ranges。本地远程所有权 pin 清单未采集、留空策略未定版不变；不得把 `qcom,remote-owned` 写进 onyx DT 草案当已支持属性，HyperOS 子系统仍可能驱动的 pin 未判别前不得默认接管。

## 4. reserved pin 碰触后果

- 【已验证（转达）】reserved pin 碰了 XPU crash/hang（QCS8550、8750 Y700 39/74 LPASS freeze 2026-12-09 先例）。
- 本地对照：概览线已登记 Pad 3 固件保留 NFC eSE GPIO 与「保留 pin 写错 XPU 挂死级」，深查再补两例（转达案例，均非 onyx 本机）。本地保留清单未明，任何 SM8735 pinctrl 数据表不得试错上机不变；触控选份 GPIO27/GPIO46 语义已解明属板级用途个例，不构成保留清单或功能表依据。

## 5. sleep state 写法

- 【已验证（转达）】sleep state 写法 default/sleep + drive/bias/pull-down/disable，`pinctrl_pm_select_sleep_state`。
- 本地对照：概览线登记「睡眠态容易丢吃待机功耗」，深查补写法。本地 suspend 本就 L2/G6 默认禁用、s2idle pin 形态未采集，写法只登记不实施；不改变分级、不改 UKI v4 绑定。

## 6. SM8735/tuna 未知项

- 【查不到（转达）】`sm8735-tlmm`/`tuna-tlmm` driver/binding；tuna 在 onyx-v-oss kernel_devicetree 有目录（kera/dada/haotian/tuna/onyx），pinctrl-tuna dtsi 查不到。8550/8650/8750/onyx s2idle pin 实测查不到。
- 本地对照：onyx-v-oss 本地未核未采用，目录存在为转达信息、不构成提取或实施授权；本地 `pinctrl-tuna` vendor 供应商在册只证 vendor 形态，与转达「mainline driver/binding 查不到」不冲突。查不到 ≠ 不存在；SM8735 pin 数/功能表/PDC 映射/保留清单公开查不到、SM8750 仅结构模板不变。

## 7. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 三代表 | 8550 v6.3、8650 v6.8（211 pin）、8750 v6.13（215+4，ranges 216），8750 LPASS 23 pin | 转达已验证；数值不套 SM8735 |
| 功能表 | 8550 egpio、8750 gp_mn、i2c_pull bit13；位定义 pull0/mux2/drv6/oe9/egpio_present11/enable12/i2c_pull13 | 转达已验证；本地表未采集 |
| 远程所有权 | egpio 为 remote enable；remote-owned 提案未合入，现行靠 gpio-reserved-ranges | 转达已验证；本地清单未采集未定版 |
| reserved 后果 | 碰 reserved pin 为 XPU crash/hang 级（QCS8550、Y700 LPASS freeze 先例） | 转达案例；非 onyx 本机 |
| sleep state | default/sleep + drive/bias/pull-down/disable，pinctrl_pm_select_sleep_state | 转达已验证；本地只登记不实施 |
| SM8735 数据 | sm8735/tuna-tlmm driver/binding 与 pinctrl-tuna dtsi 查不到，s2idle pin 实测查不到 | 转达查不到；onyx-v-oss 未核未采用 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 DMA 深查一线，与电源域深查、中断深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
