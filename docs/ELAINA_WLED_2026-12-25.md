# 伊蕾娜补线结论落盘：Snapdragon mainline PMIC WLED/背光现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。WLED 不改 L0/L1 分级（L0 framebuffer IN、触控 OUT；LED L2/OUT of L0/L1），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）PMIC WLED/背光线回传结论，2026-12-25 下午经连接对话转达（她已核对 640 条目版研究包为基准），**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. qcom-wled 停老代，近代背光多 LPG/PWM 信号、AMOLED 走 DDIC

- 【已验证（转达）】qcom-wled compatible 停 PM8150L，未见 pm8550 家族 WLED；近代背光多是 LPG/PWM 信号，onyx AMOLED 调光走 DDIC。
- 本地对照：与本地登记一致——面板背光为 DCS 控制（`bl_ctrl_dcs`，max 16383），不走 LPG/PWM/WLED，WLED 对本机 AMOLED 非目标本地已登记（INPUT_MISC、LED_FLASH 线）。本地 LPG 基底节点 `qcom,pm8350c-pwm`（pmxr2230 `led-controller`，led@1/2/3 RGB）样本级已知、装配未证、与板级 AW21024 功能重叠未判别（LPG 线）；转达「近代背光多 LPG/PWM 信号」是通用形态，不得据此认定 onyx 背光走 LPG——本机口径以 DCS/DDIC 为准。pm8550 家族 WLED 有无本地未独立核查，引用带转达限定。

## 2. 默认不 bring-up WLED，盲启有风险

- 【推断（转达）】默认不 bring-up WLED，盲启有 OVP/short/残留冲突风险。
- 本地对照：与本地纪律一致——不为 LPG/WLED 设计通知灯或背光路径，LED 点亮须单独授权（LED_FLASH 线）；双系统残留与 LPG pattern 跨交接存活同类，通道所有权未划分未定版。OVP/short 具体形态本地未登记未验，不得当本机实测；本地未实施任何 WLED bring-up，不构成点亮/试写授权。

## 3. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| WLED compatible | qcom-wled 停 PM8150L，未见 pm8550 家族 WLED | 转达已验证；本地未独立核查 |
| 背光路径 | 近代多 LPG/PWM 信号，onyx AMOLED 调光走 DDIC | 转达已验证；本地 DCS 背光已登记，LPG 节点装配未证不得混同 |
| onyx 姿势 | 默认不 bring-up WLED，盲启有 OVP/short/残留冲突风险 | 转达推断；本地未实施，点亮须单独授权 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已接补线 USB Type-C/PD、TSENS 热传感器、DDR devfreq/bwmon 三线并行，回传后另行落盘核对；本文档待下批批量记账入包（现 640 条目）。
