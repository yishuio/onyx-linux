# ONYX-LINUX 阶段报告 V3（2026-12-24 11:51 Asia/Shanghai，并行 CT）

> 承接根目录 `STAGE_REPORT_2026-12-24.md` 的 V1/V2（V2 汇总时点
> 11:08 CST），本版汇总其后并行线成果与用户只读采集包回填。
> 主机侧汇总 only：未连接/操作真实手机，未 ADB/Fastboot，未
> `fastboot boot`，未刷写/写分区/改 GPT·槽位，未重锁，未改
> AVB/verity，未上传敏感数据，未改共享看板。所有 FD/img/内核
> 产物 UNVERIFIED、禁止刷写；探针 NO-GO 不变。引用当前状态以
> `PROJECT_STATUS.md`/`TASK_BOARD.md` 最新追加段与本版互核为准。

## 0. 一页结论

- **路线不变**：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK
  r15 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor
  modules → NixOS 最小系统（L0 冻结子集）→ 独立 ESP+linux
  分区双系统 → 桌面门序 G1..G6。DT 单发布禁 ACPI 双发布，
  super/整槽禁区，官方包唯一恢复骨干、第三方 REC 仅辅助。
- **V2 后三件大事**：① 用户 11:46 CST 上传只读采集包，本机
  基线/面板身份/super 物理尺寸/COW 快照实证回填（§2）；
  ② ACK 候选内核构建已在跑（stock 版编译中，结果未出，§3）；
  ③ 并行线把硬件离线清单、vbmeta 哈希链、SiPolicy 回调、
  Gallium/Zink、触摸工具链、CI 回归（70/0/4）继续推进（§4）。
- **仍未跨过的门**：候选 symvers CRC + protected 交集、★备份
  整镜像+异地快照、绑镜像哈希的探针单独授权。任何一项未齐，
  不得上机、不得刷写、不得划区。

## 1. 真正完成（主机侧实证，含 V2 已报、此处只列口径）

- **UEFI 静态链**：三代 FD 已构建，最新 SEC HOB 版 FD
  `c3c51e90…`/img `64ae5dd9…` 静态验收 14/14，SEC Arg0/HOB
  生产端与 OnyxDtPublishDxe 消费端静态闭合，守卫合成 53/53，
  A1–A6 文本级关闭。运行时零验证，`Booting OKAY` ≠ UEFI 已执行。
- **固件样本与 KMI 样本侧**：国行 `OS3.0.303.0.WOLCNXM` 包
  六步核验（10,781,814,919 B，SHA256 `b3a4f529…`，存
  `firmware/` 不打包不分发）；925 条 .ko 全解析，vendor 必需
  3905 符号对原厂导出 CRC 全等，kmi-check 6344/6344 PASS。
  这只证明样本自洽，不证明自建候选兼容。
- **vbmeta 哈希链（BK，V2 后）**：离线样本 AVB 链 15 分区
  结构、RSA-4096 签名、hash 描述符复算通过；hashtree 8 个中
  super 外 2 个（vendor_dlkm/system_dlkm）根哈希+存储树逐字节
  吻合，剩余 6 个复算执行设计已落盘（CJ），未执行前 G-D5
  只能算部分关闭。离线一致性 ≠ 设备信任根/ARB 已验。
- **CI 回归**：静态回归由 V2 时点 53/0/2 升至 **70 pass /
  0 fail / 4 skip**（11:47 CST 实跑，相对链接 336 条 0 断裂）；
  新增接线含禁止项扫描、mdt 分段（22/22）、THP 帧回放
  （24/24）等，负例均实测能真失败。静态/合成 PASS 不是
  构建/启动/KMI/恢复/真机验证。
- **研究包**：`onyx-linux-research-2026-12-24.tar.gz` 最新
  快照 10,815,889 B，SHA256 `876089ce…`（11:49 CST 落盘
  时点，并行新文件未必全含；同卷备份不满足异地门禁）。

## 2. 本机只读采集回填（CE/CL/CF/CP，V2 后最大增量）

来源：用户上传 `onyx-muse-collection-20261224.zip`（SHA256
`33b999da…8015`，11:39 快照，包内证据 13/13 哈希复核 OK）。
主机侧未接触设备；时变项（电量/COW/userdata 空闲）探针当天复测。

- **基线**：槽 `_a`，`OS3.0.303.0.WOLCNXM`/Android 16/SDK 36，
  安全补丁系统 `2026-03-01`、vendor `2026-02-01`，采集电量
  74%。与离线官方包同版本，U1「同版本」获支持；逐分区字节
  等同未证（启动链只有哈希）。
- **面板身份定版**：本机激活变体 `mdss_dsi_o10u_42_02_0a_dsc_vid`
  （`panel_id=1`、`panel_build_id=PC0`、`cell_id=<panel-cell-id>`，
  strap GPIO27/46），三字段互证关闭双供二选一；tm/csot 对应、
  DDIC、strap 电平、触摸固件选择仍未知，不得反推厂商。
- **super / R-004**：块设备实测 **11,811,160,064 B = 11.0 GiB**
  子项关闭；但 LP metadata 声明域仅 7.5 GiB 为本机真实值，
  尾部 3.5 GiB 未覆盖原因未知。R-004 不整体关闭（GPT 原始
  表项未采，PL-02 未满足）；尾部与组内余量不得计入 Linux
  空间（R-066 加强）。
- **电池/COW/userdata**：型号 `O10U_7550mah_90w`，设计
  7550 mAh 本机实证；`charge_full` 6479 mAh 与循环 5 不自洽，
  不得宣称衰减或据此标定 battery-guard。COW state `none`、
  merge 0；userdata 可用约 246.51 GiB（报告值，布局只用约数）。
- **KSU/SUSFS（R-001 再实证）**：`ksud 2.1.1 (uapi: 7)`、模块
  18 项；SUSFS 伪装 uname/cmdline，真实内核为自定义
  `8d05d8f2…`。属性不得判锁/定基线，纪律不变。
- **未关闭**：★备份整镜像、userdata 文件级备份、异地快照
  仍缺——哈希不能替代镜像备份。

## 3. 进行中：ACK 候选构建（关键路径）

- 用户 11:07 CST 已确认在 `research/ack-kmi/` 内 checkout 并
  构建；基线只认 r15 `4a507830d890…`，fragment 为 7 新增 +
  1 pin（TMPFS 两项待 CRC 洗清，处置已预登记）。
- 截至本版时点 stock 版正在编译（`build-stock.log` 持续
  增长），**无 symvers 结果、不得预称通过**；fragment 版、
  3905 必需集比对、protected/unprotected 两表条数与交集
  （R-064，残余高）均待构建产出后执行。
- 关闭标准不变：stock+fragment 两版 symvers 对 3905 全等
  **且**两表交集入档；签名三选一（保留求交/清空明示/重签
  system_dlkm）等两表生成后定版记 DECISION_LOG，不得默认。
  失败/OOM/CRC mismatch 时如实报阻塞与部分状态，不静默换基线。

## 4. 并行线增量（V2 后，设计/离线/合成级）

- **启动链**：SecureBoot 字符串归因关闭（非启用证据）；新
  风险 SiPolicy 删除回调——`ENABLE_SECUREBOOT=0` 时回调仍
  注册，同卷 `bootmgfw.efi`+`SiPolicy.p7b` 可被删。触发条件
  窄、现有分区面不含该组合，但探针前须登记二选一：介质
  纪律或禁用回调补丁（CA 评估落盘，补丁草案在
  `patches-draft/`，未构建）。EFI 变量面、ramoops 冲突项
  （`EFI_VARS_PSTORE` 与 RAM-only）仍待定版。
- **硬件离线清单**：面板/触摸（双供 video DSC、18×39）、
  音频/充电、UFS、GPU（闭包 88 件、`gen80600_gmu.bin` 本体
  未定位、zap 保留区须保全）、ADSP 链、传感器/haptics/NFC、
  IR/LED、按键/振动（AN：L0 按键 DT 层基本定版，振动/LED
  后置）、热管理（AP：64 zone 骨架完整，L0 只读遥测+
  battery-guard，禁改 trip/关 cooling）。均为离线样本证据，
  Linux 功能验证为零，L0 冻结不变。
- **图形路线定版**：Turnip 裸 chip-id `0x44030000` 经 fuse
  通配匹配 825 条目（源码依据）；Gallium dev_id 无变换但
  上游无 KGSL 后端（BP），GL 唯一路径 Zink→Turnip（CD 设计
  落盘）；运行时 patch 字节、pin 版本复核、GMU 固件仍开放。
- **固件供给**：需求侧 369 token 清单与供给契约（BO）、
  mdt 分段对账脚本（BX 22/22）就绪；真实 vendor/odm 解包
  清单（W 线）与 WiFi/蓝牙清单（J 线）截至本版无产出文件
  落盘，不预称，供给闭包未满足。
- **NixOS/触摸工具链**：stage1 接线、密钥注入（真源文件未
  创建，真实注入为用户动作）、dropbear `-D` 语义核对
  （CH：现写法正确，版本门 ≥2025.87 须断言）、THP 解码/
  事件/帧回放/校准拟合设计与合成脚本、电源策略草案。
  无 nix 求值/构建，草案 UNVERIFIED。
- **探针准备**：打包脚本 ASCII 硬化（36/36）、日志模板、
  证据包脚本（合成 13/13，敏感名/符号链接 fail-closed）、
  恢复演练纸面 S1–S8。P-01..05 主机备齐，P-06..22 待当天
  复测+★备份+异地+风险接受+绑哈希授权，**NO-GO 不变**。
- **风险**：登记至少 66 条（R-064 残余高、R-065 基线漂移、
  R-066 super 余量误用）；最高残余含 R-034/R-051/R-055/
  R-064/R-033，不得再称 63 条全集。

## 5. 仅设计 / 等真机（不得宣称清单）

- 仅设计：独立 ESP 1 GiB + linux 64 GiB 分区（PL-01..09）、
  桌面 G1..G6、主线 DTS 骨架（未编译）、Zink 路线、校准
  拟合、hashtree 剩余 6 分区复算、SiPolicy 禁用补丁。
- 不得宣称：候选 KMI 已过、UEFI 已在真机执行、GOP/DT 交接
  成立、Linux 任一驱动可用、恢复骨干已成立（仅文件级就绪）、
  采集包等于备份、super 尾部可用、面板身份等于供应商/DDIC
  已知、静态回归等于启动验证、generation 回滚恢复 Android。
- 等单独授权：★备份采集+异地、RAM-only 探针、第三方
  ROM/REC 刷写、一切 GPT/分区/槽位/刷写实施。

## 6. 决策队列与下一步

1. 候选构建结果 → symvers/protected 交集 → 签名三选一定版；
2. ★备份采集授权（含异地快照；只读信息已采）；
3. RAM-only 探针单独授权（绑镜像哈希，当天复测时变项，
   SiPolicy 介质纪律/补丁二选一先行登记）；
4. 第三方 ROM/REC 刷写与 Linux 划区先后；
5. 存储布局/GPT 实施（最后，单独授权）。

主机侧可继续并行：W/J 清单、hashtree 剩余复算执行、
索引/证据再补收、候选结果集成（专用线，避免共享看板并发）。
