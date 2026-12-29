# 伊蕾娜补线结论落盘：Adreno 8xx zap/GMU/SQE firmware 收录与 A825 公开来源（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交、未下载/使用任何 firmware。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）补线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断/判断项已标注。伊蕾娜只公开核查、未下载/使用任何 firmware。
- 研究包对账：伊蕾娜确认已收到核对 579 条目版研究包。

## 1. A825/SM8735 专用 firmware：无公开可再分发来源

- linux-firmware 无 `sm8735` 目录、无 `a825` 文件；2026-12 Qualcomm relicense 范围也不含 SM8735。
- 连 vendor 文件名都查不到公开记录。此为「未查到公开记录」，**不能证明不存在**未公开或未索引的来源；复核时须查 linux-firmware 当日状态与 relicense 原文再定性。
- 与本地登记一致：R-070 固件供给仍未满足，GPU 闭包中 `gen80600_gmu.bin` 本体在 vendor（见 GPU_KGSL_CLOSURE_RECHECK_2026-12-25.md），无公开再分发路径。

## 2. linux-firmware 已收录的 A8xx（对照）

- 已收录四组，均 binary-only 可再分发：A830（`gen80000`）、X2、A840、A850/A845。
- A810（`gen80300`）、A829（`gen80900`）只有 vendor 文件，未进 linux-firmware。
- 即 A8xx 收录是逐代推进的，A825 恰在未收录一侧；不得按「同为 A8xx」推断 A825 已被覆盖。

## 3. A830 firmware 不能当 A825 替代

- 无任何复用证据。
- zap 经 PAS/TZ 加载且与 OEM 签名链绑定。A829 案例：测试根签名 zap 被量产 TZ 拒绝，只有 modem 分区 OEM 签名副本能过——即 zap 不是可跨机型借用的普通文件。
- SQE/GMU 复用也与 A829 自有 gen 先例相悖（每代自有 gen 目录）。
- 结论：禁止以 A830（或其他代）firmware 冒充/替代 A825 供给；本地 GPU 路线（kgsl 闭包 + Mesa overlay 草案）不因此改变，M0 仍待拍板。

## 4. 可行路径（仅两条）

| 路径 | 内容 | 状态 |
|---|---|---|
| 上游提交 | 请 Qualcomm/Xiaomi 主动提交进 linux-firmware（先例均为 Qualcomm 侧提交） | 依赖厂商意愿，本项目无法单方推进；未提交、未联系 |
| 自有设备提取 | 从自有设备提取供个人使用 | 不可公开再分发；与本地「firmware 本体不入研究包/不分发」口径一致 |

- 两条路径均不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）；L0 不含 GPU 硬件渲染，firmware 再分发是 L1/L2 与对外发布面的前置，不是探针前置。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| A825/SM8735 firmware 公开来源 | linux-firmware 无 sm8735/a825，relicense 不含 SM8735，vendor 文件名无公开记录 | 无公开可再分发来源（未查到≠不存在） |
| A8xx 收录对照 | A830/X2/A840/A850+A845 已收录可再分发；A810/A829 仅 vendor | 逐代推进，A825 未覆盖 |
| A830 替代 A825 | 无复用证据；zap 绑 OEM 签名链（A829 案例）；SQE/GMU 每代自有 gen | 禁止替代 |
| 路径 | 厂商提交 linux-firmware / 自有提取个人用不可再分发 | 均未推进，不阻塞探针 |

后续：伊蕾娜其余补线（mobile-nixos、ABL/fastboot 公开约束、Snapdragon 上游化流程）回传后另行落盘核对；本文档待下批批量记账入包。
