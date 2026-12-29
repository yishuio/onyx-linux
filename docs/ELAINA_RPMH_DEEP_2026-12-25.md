# 伊蕾娜补线结论落盘：RPMh RSC/cmd-db 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。RPMh 主线化不进 L0 分级（L0 走 vendor 闭包），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_RPMH_2026-12-25.md` 的深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）RPMh 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 686 条目版为基准核对；只核查、未提交任何东西。
- **重要更正（转达）**：onyx-v-oss Makefile 显示 tuna 是 onyx base DT（`tuna.dtb`/`tuna7.dtb` + `onyx-sm8735-overlay.dtbo`，`CONFIG_ARCH_TUNA`），kera 为 vendor 侧（kera-* boards、`kera-qupv3.dtsi`）。此前 QUP 深查转达「kera 非 tuna」修正为 tuna base + onyx overlay、kera 数据供参考。本地对照：与本地 vendor 供应商 tuna 系命名（gcc_tuna/dispcc_tuna/gpucc-tuna/tcsrcc-tuna、qnoc-tuna、pinctrl-msm/tuna）同向，本地 tuna 登记不改；但 onyx-v-oss 本地未核未采用，tuna base 结构为转达口径、未本地复核原文，不得据此认定代号定版或套写 kera 数值，旧文档「tuna/kera/sun 关系未判别」以本更正为最新转达口径（append-only，不改原件）。

## 1. RSC/TCS/cmd-db 深查要点

- 【已验证（转达）】RSC v3/v4、TCS ACTIVE/SLEEP/WAKE、cmd-db no-map、readback write-only/XOB hang；kera cmd-db `0x81c60000` 大小 `0x20000`。
- 本地对照：与概览线「框架成熟只需 DTS、cmd-db 区域须与 AOP 填充一致且 UEFI 路径保留、TCS 写错 sleep/wake 投票失效、readback 非全平台支持且 XOB 读可挂死」同口径，深查补 RSC 版本、TCS 三类与 cmd-db no-map/write-only 细节。本地 vendor 供应商 `clk-rpmh`、`rpmh-regulator`、`icc-rpmh`/`qnoc-tuna` 样本级已登记、形态已知；但 RPMh 资源 ID、RSC/TCS 配置、cmd-db 区域本地未采集，kera cmd-db 地址/大小只登记参考、不套写 onyx。UEFI 路径下 cmd-db 区域是否被 FD/UKI 内存图覆盖本地未核，不得假设已保留；探针判读不依赖 RPMh 投票。本地无 readback 设计登记，不默认引入依赖 readback 的投票核对。

## 2. SM8735/tuna 数据查不到

- 【查不到（转达）】8735/tuna RSC compatible/TCS。
- 本地对照：本地同样未采集，与转达一致；三代 RSC/TCS 数值不套 SM8735。suspend L2/G6 默认禁用、L0 不依赖 sleep 投票不变，TCS SLEEP/WAKE 语义只登记不实施。

## 3. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 平台代号更正 | tuna 为 onyx base DT + onyx overlay，kera 为 vendor 侧参考 | 转达更正；与本地 tuna 命名同向，onyx-v-oss 未核未采用、不认定定版 |
| RSC/TCS/cmd-db | RSC v3/v4、TCS ACTIVE/SLEEP/WAKE、cmd-db no-map、readback write-only/XOB hang | 转达已验证；本地供应商样本级已知、配置未采集 |
| kera cmd-db | `0x81c60000`/`0x20000` | 转达；只登记参考、不套写 onyx |
| SM8735 数据 | 8735/tuna RSC compatible/TCS 查不到 | 转达查不到；本地同样未采集 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 watchdog/hwspinlock、SPMI、RTC/TCSR 三线深查维持并行，回传后另行落盘核对；本文档待下批批量记账入包。
