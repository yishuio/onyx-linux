# 主机验收一键脚本 + 首启日决策包一页 + 门禁 supersede 新表（2026-12-26）

> 主机侧，未上机未刷机，全部产物 UNVERIFIED 禁刷，探针
> NO-GO、三门不变。承接伊蕾娜主机验收脚本、首启日决策包与
> 门禁表 supersede 形态设计（转达）。内部决策材料，不对外；
> 不把自述写已验证、不把查不到写不存在、不把单机写通用。

## 1. 主机验收一键脚本（实跑）

`scripts/host-acceptance.py`（SHA256 `59e8c2e8…ffc8`）：每步独立
子进程带超时，失败后续步仍跑完，一次看全；总判据任一 FAIL
退出非零。SKIP 只允许 dtc/qemu 缺失或显式跳过旗，显式标注
不计 PASS。`--synthetic` 换合成输入判据不变；正式模式拒绝
合成路径进清单。

步骤：hkub-pack 自测 → dtb-gen 自测（含 dtc）→ layout-check
自测 → strings（ONYX-BOOTI/ONYX-FAIL/prevbl/bootargs 定版/
无烘焙绝对地址）→ init QEMU 冒烟（串口 START/DONE、无
panic）→ 合成/正式隔离 → 哈希清单复算 → 全量静态回归。

实跑（2026-12-26，FORMAL，回归单跑）：

| 步 | 结果 | 证据 |
|---|---|---|
| hkub-pack-selftest | PASS | 46/46 |
| dtb-gen-selftest-dtc | PASS | 15/15（含 dtc 编译） |
| layout-check-selftest | PASS | 5/5 |
| strings-env-bootargs | PASS | 5/5 |
| init-qemu-smoke | PASS | 70 s，串口 342 行，START/DONE 齐 |
| formal-refuses-synthetic | PASS | 清单无 SYNTHETIC |
| hash-manifest-recalc | PASS | 3/3（Image/initrd/env） |
| static-regression | PASS | 117 pass / 0 fail / 17 skip |

首跑抓到脚本自身两处判据 bug 并已修：bootargs 源文件跨行
字面量需归一化比对；`onyx_*_addr` 是运行时 setexpr 变量
合法，要查的是无烘焙绝对地址默认值。QEMU 库路径补
`lib/x86_64-linux-gnu`（libfuse3）。

## 2. 首启日决策包（一页）

- 机型/固件：Redmi Turbo 4 Pro（onyx），
  `OS3.0.303.0.WOLCNXM`，槽 `_a`，Bootloader 已解锁
  （fastboot `unlocked:yes` 本机实测）。
- 结论一句：**主机侧就绪，门禁 no-go，只因两硬缺口**——
  live tree 节点值未采、ABL ramdisk 落点未实测。
- 现状（证据等级）：U-Boot env 偏移+echo 回读（构建实测）、
  HKUB 同源打包 46/46（合成自测+格式源码核实）、boot
  header v1 封装（合成干跑静态验收 19/19）、bootargs 定版
  全串（断言）、最小内核 CPU_IDLE 关 514 项（构建实测）、
  诊断 initramfs 分页 50 行（QEMU 冒烟）、DTB 工具 15/15
  含 dtc（合成自测）。HakiOS 真机声称为公开自述级，用户
  定版按已复现规划；不写已验证。
- 两硬缺口关闭方式：① live tree 只读逐节点采集、双采
  diff 一致、脱敏后回填采集表（约 1 小时估算）；② 落点
  靠首启观察 ONYX-BOOTI 回读 prevbl 基址单点复核布局
  （偏移口径不阻塞组装）。组装约 1.5 小时、观察约半小时，
  合计约 3 小时（估算）。
- 执行前确认勾选：采集操作者/记录者、固件版本、窗口、
  原始件与脱敏责任、整镜像哈希与清单一致、静态验收全过、
  布局验算过、回滚路径确认、go/no-go 签字。未签不执行；
  真机步逐项经用户那一步明确确认。
- 风险/回滚：全程 RAM-only 不写分区；出现写分区提示、
  回 Android 异常、数据完整性疑问立即停；回滚优先等
  U-Boot 兜底 sleep 60 reset，硬件强制重启方式执行前确认；
  同类连败 3 次止损换策略。
- 已知放行（单独列）：framebuffer 借用值、ITS 省略、
  单核 maxcpus=1、USB 未开、watchdog 倒计时未知、
  fbcon/字体行数首启照片校准。
- 签字栏：go / no-go（圈一）　签字人＿＿＿＿　日期＿＿＿＿
  整镜像 SHA256＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿

## 3. 门禁 supersede 新表

本表 supersedes 伊蕾娜门禁总清单设计（转达，1024 条目版
状态）；旧设计不改不删。变更摘要：七小项全关、合成干跑
19/19、验收一键脚本落地；否决项由六条收窄为实质两条。

| 项 | 状态 | 等级/证据 |
|---|---|---|
| env 偏移+echo 回读 | 就绪 | 构建实测，strings 齐 |
| HKUB 同源打包 | 就绪 | 自测 46/46 |
| boot header v1 | 就绪（等真实 DTB 组装） | 合成干跑 19/19 |
| bootargs 定版 | 就绪 | 逐字断言 |
| 最小内核 | 就绪 | 构建实测 514 项 |
| initramfs/QEMU | 就绪 | 冒烟 START/DONE |
| DTB 工具 | 就绪 | 15/15 含 dtc |
| 容器预算 | 已关闭 | 约占 768 MiB 上限 0.63% |
| **live tree 节点值** | **未采（否决）** | 硬缺口 |
| **ABL 落点** | **未实测（否决）** | 硬缺口，观察内回读复核 |

已知放行：framebuffer 借用、ITS 省略、单核、USB 未开、
watchdog 未知、fbcon/字体校准。触发更新只四类：硬缺口
关闭、整镜像组装、观察结论、失败重试；日常不发防噪声。

## 未关闭

- 硬缺口两项不变，门禁 no-go；全部产物 UNVERIFIED 禁刷。
- 一键脚本 QEMU 步依赖 /tmp 本地解包工具，缺失时 SKIP
  标注不误报。
