# 伊蕾娜补线结论落盘：Snapdragon mainline DSI PHY 与 MDSS/DPU 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。显示不进 L0 硬件渲染（L0 framebuffer IN、触控 OUT、msm_drm 不加载），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）DSI 显示 PHY 与 MDSS/DPU 线回传结论，2026-12-25 下午经连接对话转达（她以研究包 647 条目版为基准），**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 框架同源，PHY 代际不可只改 compatible

- 【源码依据（转达）】SM8550/8650/8750 同 drm/msm 框架：MDSS 容器、DPU 合成、DSI controller、DSI PHY（同 dsi-phy-7nm 家族配置扩展）；但 8750 PHY 与 8650 quite different，不能只改 compatible，PLL parent/digital top 上电坑会导致黑屏无错。
- 本地对照：vendor 侧 `msm_drm.ko` 样本与显示/触控闭包 93 件、GPU 五根并集 88 件（msm_drm 79）样本级在册，dispcc_tuna 等 DT 供应商已登记；SM8735 catalog/PHY 代际本地未定版，不得按任一代 PHY 配置预设，更不得把 vendor 闭包当 mainline catalog 就绪。

## 2. 零售显示验证薄弱

- 【已验证（转达）】零售显示验证薄弱：ishtar 上游只 bootloader fb、panel 未上游（out-of-tree 真机 command+DSC DPMS 测过）；Pad3 初始无 panel；8750 MTP panel blank/PLL/RCG 坑，catalog 合入不等于点亮。
- 本地对照：与本地判读一致——显示不能作探针早期成功判据，GOP 类型公开无记录、可能 Blt-only，强标记仍是 gadget 枚举+SSH；ishtar/Pad3/MTP 均为他机先例，不得冒充 onyx 点亮证据。L0 framebuffer IN 不依赖 msm_drm modeset。

## 3. DSC/TE/LTPO 与 onyx 推断

- 【源码依据（转达）】DSC 拓扑选 LM/DSC/INTF、command TE tear-check、单 slice 除零修复在 msm-next 基线须含；LTPO self-refresh 是拼图非通用上游。
- 【推断（转达）】onyx 难点在 catalog/PHY 代际 PLL/panel DDIC 时序/DSC/TE/电源；6.83" 1280x2772 120Hz AMOLED、LTPO 说法不一致勿预设，先固定 60/120、UEFI GOP 保底，验收 native modeset/DPMS/suspend/冷启动。
- 【查不到（转达）】SM8735 MDSS/DPU/PHY/lane/DDIC/DSC/TE 全部显示数据公开查不到。
- 本地对照（口径修正）：面板样本已闭合 `mdss_dsi_o10u_42_02_0a_dsc_vid`、`panel_id=1`，面板名含 `dsc_vid` 须按 DSC 路径核实、不得按「不强制 DSC」预设；选供机制已静态解码为 ABL cmdline `msm_drm.dsi_display0=<面板节点名>:<configX>`（找不到不回退），触控 NT38771 选份收窄为 GPIO27 电平一采。DDIC 型号/strap、lane/TE 时序、LTPO 有无本地均未定版，不得把转达规格写成本地已定；背光走 DDIC DCS 已登记、WLED 不 bring-up（见 ELAINA_WLED）。早期现实目标维持单刷新率、固定亮度、无 FOD/LTPO 点亮+触控，L1 预备不变。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 框架/PHY | 同 drm/msm 框架、dsi-phy-7nm 家族扩展；8750 PHY 与 8650 quite different，不能只改 compatible，PLL/digital top 坑致黑屏无错 | 转达源码依据；本地 vendor 闭包样本级在册，catalog/PHY 代际未定版 |
| 零售验证 | ishtar 只 bootloader fb、Pad3 初始无 panel、MTP blank/PLL/RCG 坑，catalog 合入≠点亮 | 转达已验证（他机）；本地 GOP 类型未知，显示不作探针判据 |
| DSC/TE/LTPO | DSC 拓扑选 LM/DSC/INTF、command TE、单 slice 除零修复须含；LTPO self-refresh 非通用上游 | 转达源码依据；本地面板含 dsc_vid 按 DSC 核实，TE/LTPO 未定版 |
| onyx 难点 | catalog/PHY PLL/DDIC 时序/DSC/TE/电源，先固定 60/120+GOP 保底 | 转达推断；本地面板/选供已闭合样本级，DDIC/lane/TE 未定版 |
| 公开数据 | SM8735 MDSS/DPU/PHY/lane/DDIC/DSC/TE 查不到 | 转达查不到；本地样本登记不等于公开/mainline 数据 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 USB PHY（QMP/eUSB2/HS）一线，与 perf PMU/CoreSight、thermal cooling 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包（现 648 条目）。
