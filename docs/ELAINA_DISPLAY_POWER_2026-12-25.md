# 伊蕾娜补线结论落盘：Snapdragon mainline 显示/触控 + 电源/充电/suspend 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。L0 冻结不变：framebuffer IN、触控 OUT、遥测+guard IN 待标定、suspend/快充 OUT。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）两条补线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断/判断项已标注。伊蕾娜只核查、未提交任何东西。研究包 584 条目版已分享待她核对（电源线转达时点）。

## 1. 显示/触控：SoC 侧不是瓶颈，panel+触控才是

- SoC 侧 DPU/DSI/MDSS 不是瓶颈：SM8550/8650/8750 已有 mainline 支持，SM8750 在 6.17 drm pull 列出（转达）；整机 panel+触控才是瓶颈，Pad 3 上游 DTS 仍把 panel/touchscreen 列为后续（转达）。相邻代先例仅说明主线节奏，不得推断 SM8735 DPU 可直接套用。
- 手机 panel 上游化门槛是初始化序列/时序来源 + 多刷新率/DSC 序列框架：小米 13 Ultra DTS 进上游但 panel 驱动仍是本地 bridge（mode 感知 per-rate DCS 序列框架未定），OnePlus 11 panel 驱动树外；DSC topology、LTPO 变刷、FOD 均无 mainline 通用机制或仍在补（转达）。
- 触控看 IC 型号：Goodix Berlin 有 mainline，近代 FocalTech/Synaptics TCM/Novatek TDDI 新 IC 多未合入（转达）。
- 早期现实目标（伊蕾娜推断）：单刷新率、固定亮度、无 FOD/LTPO 的点亮+触控，前提是面板不强制 DSC 才能出图（待 onyx 面板参数核实）。

## 2. 关键变量口径修正：onyx 面板/触控 IC

- 伊蕾娜称 onyx 面板/触控 IC 型号公开查不到，SM8735 DPU catalog 与 SM8750 差异也查不到，不能假设套用（转达）。
- 本地口径：公开查不到 ≠ 本地未知。本机面板已闭合 `panel_name=mdss_dsi_o10u_42_02_0a_dsc_vid`（42 变体、DSC vid 形态）、触控 NT38771 SPI/Xiaomi THP（样本级，非主线驱动证明）；选供由 ABL cmdline `msm_drm.dsi_display0=` 决定（样本静态解码），tm/csot 选份只看 GPIO27 电平、待一采。后续引用须分开「公开无记录」与「本地样本/采集已定」两层；DSC 形态与 §1 前提相关：本机面板名含 `dsc_vid`，伊蕾娜「不强制 DSC」前提对 onyx 须按 DSC 路径核实，不得按非 DSC 假设。NT38771 主线支持状态本文未核、不得由其他 Novatek IC 推断。
- 本地对照：显示/触控闭包 93 件、CRC/protected 双向 0，阻塞在触控固件选份与面板选择机制（后者已解明、cmdline 显式带参为推荐未实施）；L1 预备口径不变，L0 触控 OUT、framebuffer IN 不变。主线 panel 框架现状不解 onyx 的 vendor 闭包/选份面。

## 3. 电源/充电/suspend：骨架完整，不是第一道墙

- 近代平台电源骨架在 mainline 已完整：SPMI PMIC + RPMh regulator + PMIC GLINK（电池/充电/Type-C 由 ADSP 固件管理，Linux 侧 qcom_battmgr + ucsi_glink 上报/协商）；SM8750 参考板与 Pad 3 DTS 已描述齐全（转达）。
- 缺口三处（转达）：电量上报细节（SM8750 power_now 假值，修复仍在审）；直接驱动充电 IC 只覆盖老世代，近代 charge pump 无驱动；suspend wakeup 管理（PMIC GLINK 通知乱入、电池百分比通知唤醒，2026-12 仍在修）。
- 对 onyx（伊蕾娜推断）：电源不是第一道墙，但 PMIC/充电芯片型号公开查不到；90W HyperCharge 私有快充 mainline 无路径，大概率只能 PD/PPS 基础充电；deep sleep 长期只有 s2idle 或不可靠的 deep，待机功耗与 Android 不可比。
- 电量上报大概率是小 patch（新增 battmgr variant + DT 节点），前提是 ADSP 电池服务在 mainline 下能拉起（伊蕾娜推断）。

## 4. 本地对照：电源

- 本地电源闭包 55 件复算一致，遥测+guard L0 IN 待标定（battery-guard 服务草案已物化未接线、双重防误武装），suspend L2/G6 默认禁用，快充 L2 末单独评审、L0/L1 OUT，无线充电排除——与伊蕾娜「快充无 mainline 路径、deep 不可靠」推断方向一致，本地分级不变。
- 本机电池 `O10U_7550mah_90w` 7550 mAh（采集级）；PMIC/充电芯片型号本地未在本文核实，不得由相邻平台推断。主线 battmgr/ucsi_glink 现状不改变 vendor 闭包路线与标定门（G-C2/G-C3）。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| DPU/DSI/MDSS 主线 | SM8550/8650/8750 已支持，SM8750 入 6.17 drm pull | 转达；仅相邻先例 |
| panel 上游化 | 初始化序列/多刷新率/DSC 框架为门槛，DSC/LTPO/FOD 无通用机制 | 转达 |
| 触控主线 | Goodix Berlin 有，近代 FocalTech/TCM/TDDI 多未合入 | 转达 |
| onyx 面板/触控 | 公开查不到；本地面板 `mdss_dsi_o10u_42_02_0a_dsc_vid`、触控 NT38771 | 口径修正，见 §2 |
| 早期显示目标 | 单刷新率/固定亮度/无 FOD·LTPO 点亮+触控 | 伊蕾娜推断；DSC 前提须按本机核实 |
| 电源骨架 | SPMI PMIC+RPMh+PMIC GLINK 主线完整 | 转达 |
| 电源缺口 | power_now 假值、charge pump 无驱动、suspend wakeup 乱入 | 转达 |
| onyx 快充/suspend | 90W 无 mainline 路径、或仅 PD/PPS；deep 不可靠 | 伊蕾娜推断；本地分级不变 |
| 电量上报 | 或为小 patch，前提 ADSP 电池服务可拉起 | 伊蕾娜推断 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜其余补线（UFS/USB、相机/传感器、modem/GNSS 主线现状）回传后另行落盘核对；本文档待下批批量记账入包。
