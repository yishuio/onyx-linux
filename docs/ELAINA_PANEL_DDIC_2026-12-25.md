# 伊蕾娜补线结论落盘：panel/DDIC 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本地分级不变：L0 framebuffer IN、触控 OUT，显示/触控 L1 预备，本线不改分级、不阻塞真机三步。伊蕾娜以研究包 671 条目版为基准核对。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）panel/DDIC 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. panel 驱动形态与同代先例

- 【已验证（转达）】无通用 panel-samsung-drv/xiaomi/boe 驱动，DDIC 按 panel compatible 独立 drm_panel，init/mode/DSC/电源/reset/TE/DTS 逐屏识别。先例：8750 MTP NT37801/37810 1440x3200 command、Visionox R66451 DSC1.2、NT37705 BOE Fairphone 6 drm-next；ishtar/Pad 3/Y700 DTS panel 未启用、靠 framebuffer。
- 本地对照（口径修正）：公开查不到 ≠ 本地未知。本机面板已闭合 `panel_name=mdss_dsi_o10u_42_02_0a_dsc_vid`、`panel_id=1`、`panel_build_id=PC0`、`cell_id=<panel-cell-id>`，42 变体不得全型号硬编码；面板名含 `dsc_vid` 须按 DSC 路径核实。选供机制已静态解码：ABL cmdline `msm_drm.dsi_display0=<面板节点名>:<configX>`，有参数按名查找、找不到只报错置空不回退，无参数才走 dtbo `qcom,dsi-default-panel` 回退；推荐 L1 cmdline 显式带本机值、全型号按个体生成，均未实施。DDIC 型号/strap 本地仍未知，转达先例（NT37801/37705/R66451）只作 per-panel 写法参考，不得推断本机 DDIC。

## 2. DSC/DPU、LTPO 与 FOD/HBM

- 【已验证（转达）】DSC/DPU：8550 单 DSI command，8750 bonded dual；拓扑 slice/vblank/TE 有已知 bug，单 slice 除零等修复在途。
- 【已验证（转达）】LTPO 现实是固定 60/90/120 + self idle（树外），非 1-120 QSync/DFPS；vrr_capable/TE 查不到。
- 【查不到（转达）】FOD/HBM/DC 的 UAPI/sysfs/property，backlight HBM/ELVSS/gamma DCS 逐屏私有。
- 本地对照：本地面板为 `dsc_vid` 形态、与转达 command 先例不同层，不得按 command 或 bonded dual 预设本机拓扑；DSC slice/PPS、lane/TE 时序本地未定版。LTPO 有无本地未定版，早期现实目标维持单刷新率、固定亮度、无 FOD/LTPO 点亮+触控；背光走 DDIC DCS 已登记、WLED 不 bring-up，HBM/DC 私有 DCS 不得抄他屏。显示不作探针判据、GOP 类型未知不变。

## 3. onyx 规格与推断路径

- 【已验证（转达）】onyx 6.83" 天马 AMOLED 2772x1280、447ppi、120Hz、3840Hz PWM、DC、12bit、P3、峰值 3200；POCO 700/1700 与中国版 800/1800 不混。LTPO 1Hz 未证、疑 LTPS 离散档。
- 【推断（转达）】走 onyx-v-oss dtsi + lmdpdg 工具链，参考 NT37801/37705/R66451 per-panel 写法；先 60Hz 中亮冷启动 DSC，再多档，FOD/HBM 后置，splash 交接单独验。
- 【查不到（转达）】onyx dtsi 节点/DDIC/init/mode/TE/DSC slice/PPS/电源/reset。
- 本地对照：分辨率 1280×2772 与本地登记一致；天马/PWM/DC/12bit/P3/峰值亮度为转达规格、本地未逐项核实，不得写成本地已定，POCO 与中国版亮度口径不混。onyx-v-oss/lmdpdg 路径本地未核、未采用；本地已有 vendor 闭包 93 件（显示/触控）与选供静态解码，运行时零验证。先固定刷新率冷启动、FOD/HBM 后置与本地 L1 预备口径一致，splash/GOP 交接未验。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 驱动形态 | 无通用驱动，DDIC 按 compatible 独立 drm_panel 逐屏识别 | 转达已验证；本地面板已闭合、DDIC 未知 |
| 先例 | NT37801/37810、R66451、NT37705；零售多靠 framebuffer | 转达已验证；只作写法参考不推断本机 |
| DSC/LTPO | slice/TE bug 在途；LTPO 现实为固定档+self idle | 转达已验证；本机 dsc_vid、slice/LTPO 未定版 |
| FOD/HBM | 无通用 UAPI，DCS 逐屏私有 | 转达查不到；后置、背光走 DCS |
| onyx | 6.83" 2772x1280 120Hz 等规格，LTPO 1Hz 未证 | 转达已验证；本地仅分辨率/面板名已定 |
| 分级 | L0 framebuffer IN/触控 OUT、L1 预备不变 | 本地口径；不阻塞真机三步 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补时钟深查一线，与 eSIM/UIM、SMMU 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
