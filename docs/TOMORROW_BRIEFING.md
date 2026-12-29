# ONYX-LINUX 明日汇报稿（一页纸，2026-12-24）

> 你休息期间云端自主完成。红线全程守住：未接触设备、未 fastboot/adb、未刷写/写分区/GPT/切槽/重锁、未登录账号、未向网站分享私人信息、未用收费服务、只新增不覆盖历史。所有产物 UNVERIFIED，未做真机验证。

## 做了什么（今晚新增）

| 成果 | 文件 | 结论 |
|---|---|---|
| 构建就绪核对 | [BUILD_READINESS.md](boot-chain/BUILD_READINESS.md) | Mu-Silicium 浅克隆就绪 HEAD `96d84def…`；6 子模块全必需（约 4.7GB 未拉）；pip/交叉前缀缺；内存 available 仅约 0.4GiB，OOM 风险高 |
| 实际编译尝试 | [BUILD_ATTEMPT_LOG.md](boot-chain/BUILD_ATTEMPT_LOG.md) | **未完成、无产物**：浅克隆成功后被系统执行风险拦截（未受信克隆内容运行/构建需你明确批准），未绕过；子模块/pip/编译均未执行 |
| 补丁移植清单 | [PATCH_PORTING_PLAN.md](boot-chain/PATCH_PORTING_PLAN.md) | UniXNU 27 片：必需 4、测试参考 2、需重设计 6、不移植 2、诊断探针 13；须按语义手工重做不能机械 apply；DT/ACPI 发布不在补丁内、仍未解 |
| KMI 离线比对 | [KMI_OFFLINE_CHECK_PLAN.md](kernel/KMI_OFFLINE_CHECK_PLAN.md) + [kmi-check.py](../scripts/kmi-check.py) | 脚本合成自测 10/10 PASS（输出存 `artifacts/build-logs/kmi-selftest.txt`）；真实比对卡在原厂 vendor .ko 样本未落实 |
| 静态验收自测 | `artifacts/build-logs/accept-selftest.txt` | 合成好镜像 ACCEPT_STATIC_ONLY、上游缺陷（text_offset=FD_BASE）REJECT、gzip REJECT、缺文件 REJECT，符合预期 |
| 风险登记更新 | [RISK_REGISTER_UPDATE.md](risk/RISK_REGISTER_UPDATE.md) | 41 条（旧 30+新增 11），高 24/中 13/低 4；R-001 高→中（G1 部分解除，其余门禁未解除）；最高残余：KMI CRC、ramdisk/FDT/DT 交接、槽位重试未知 |
| 面板/触摸深挖 | [PANEL_TOUCH_DEEPDIVE.md](hardware/PANEL_TOUCH_DEEPDIVE.md) | 厂商路线驱动现成但 onyx 零实测，主线整层缺；THP 坐标解码须自写标定；降级方案 USB NCM+ACM+SSH 先行，显示/触摸非最小系统前提 |
| NixOS 草案自检 | [FLAKE_STATIC_CHECK.md](nixos/FLAKE_STATIC_CHECK.md) | 静态 P0 确认 0、P1 6、P2 8；新发现登录死锁（空 authorizedKeys+禁密码+root 锁）与通用内核静默顶替；nix 本机缺失，未求值未构建 |

此前已完成：UEFI 可行性（有条件 GO 主机侧、NO-GO 上机）、驱动预研、内核复用（ACK 基线自建 GKI+原厂 vendor 模块）、NixOS 最小设计、构建审计、验收脚本。索引见 [RESEARCH_INDEX.md](../RESEARCH_INDEX.md)。

## 证据强度

- 源码依据：上游/第三方仓库 commit 均记录在各报告（Mu-Silicium `96d84def…`、UniXNU `e7962aa6…`、onyxPkg `97b1182…`）。
- 主机实测：工具链/内存/磁盘、两脚本合成自测输出落盘。
- 未验证：一切真机行为、FD 构建、KMI 真实比对、flake 求值。不得把合成自测当真机证据。

## 卡点（按顺序）

1. **构建执行放行**：系统拦截运行克隆内容，需你明确批准才能拉子模块/装 pip/跑上游构建脚本——这是当前唯一能解锁 FD 构建的决定。
2. 子模块约 4.7GB 下载 + 主机内存紧张（available 约 0.2–0.4GiB），构建需限并行、可能仍 OOM；免费服务器（ARM64 4核+/16GB）会明显改善，非必需。
3. KMI 真实样本：需你授权只读导出自有设备 vendor 模块，或确认官方固件包来源离线提取。
4. DT/ACPI 发布、FDT/initrd 所有权、GOP 未解——UEFI→Linux 交接仍是最大技术未解项。
5. nix 环境缺失，flake 只能静态核对。

## 醒来只需决策 1 件事

**是否明确批准在云端处理 Mu-Silicium 克隆内容并实际构建 FD**（拉子模块、venv 装免费 pip 依赖、运行上游 build_uefi.py，产物 UNVERIFIED、只做静态验收、绝不上机）。批准后我自主推进到验收 JSON；不批准则停留在研究层。

上机 RAM-only 探针是之后单独的决策，不在本次范围，仍须门禁齐备+你单独授权（电量≥50%、恢复预案、接受槽位重试/ramdisk 未知）。

## 后续路线图与工时粗估（估算，非承诺）

| 阶段 | 内容 | 粗估 |
|---|---|---|
| A0 | 构建放行→子模块/pip→FD 构建→补丁批次 0–2→静态验收 | 0.5–2 天（下载/OOM 为变量） |
| A1 | KMI 样本落实+离线全量比对 | 样本到位后 0.5–1 天 |
| A2 | RAM-only 探针（单独授权）+ 观测/恢复验证 | 0.5 天 + 门禁准备 |
| B | DT/FDT 交接重设计、USB/SSH 最小系统 | 1–3 周（未解项主导） |
| C | NixOS 最小系统构建（需 nix 环境）+ 存储布局定版 | 1–2 周 |
| D | 显示/触摸/桌面（GNOME/KDE） | 数周起，取决于厂商模块配合 |

资料保全：每阶段产出备份至 `backups/` 时间戳目录 + SHA256 校验（见索引末尾最新备份位置）；原件与历史报告从未覆盖。风险提示：备份与原件同卷，非异地备份，建议日后复制一份到你自己的存储。

---

## 追加（2026-12-24 02:16 后，编译重试阶段）

用户已明确批准云端编译（02:04/02:05/02:10 原话），据此重试构建，但**系统执行风险拦截再次触发**：转述批准不能覆盖系统通知，未绕过，子模块/pip/构建均未执行，无 FD、无验收 JSON。拦截记录：`artifacts/build-logs/02-retry-blocked-2026-12-24.log`。**解锁方式：用户在主对话中以 plain words 直接确认**——知悉处理 Mu-Silicium 克隆内容（拉子模块、装 pip 依赖、运行上游构建脚本）在普通处理中可能运行代码，仍放行继续。确认后自主推进到静态验收。

同期完成（UNVERIFIED）：
- ACK 内核 fragment：`kernel/onyx-systemd.fragment`（8 项布局中性只加法）+ `docs/kernel/ACK_FRAGMENT.md` + `scripts/check-fragment.py`，合成自测 15/15 PASS（`artifacts/build-logs/fragment-selftest.txt`）；真实 merge/KMI 未跑。
- initramfs/USB 设计：`docs/nixos/INITRAMFS_USB_DESIGN.md`（358 行）：gadget 先于 rootfs、NCM+ACM+SSH、登录死锁构建期 fail-closed 修复、ramoops 四级降级、UEFI 假设表 A1–A12、主机/上机验收清单。关键陷阱：主机侧 CDCETHER/NCM 枚举不能证明 gadget 侧 `CONFIG_USB_F_NCM/F_ACM` 可用（离线核查第一项）。

---

## 追加（2026-12-24 02:19 后，离线核查三项）

- **USB gadget**：ACK 基线 defconfig 文本实证 NCM+ACM configfs 内建（源码依据级），fragment 零追加；主机侧 CDC_NCM=m 与 gadget F_NCM 无关的陷阱已实锤。剩余未知：onyx UDC 注册/角色/ADSP 链，须 RAM-only 探针。见 `nixos/USB_GADGET_CONFIG_AUDIT.md`。
- **DT/ACPI 发布设计**：DT 单发布、运行时 FDT 唯一来源、DtPlatformDxe+自备 loader fail-closed、/chosen 净化、所有权双保险，映射批次 4a–4d。最大风险：RamManager 是否尊重 FDT/initrd 保留未知，只能探针 dump 证伪。见 `boot-chain/DT_ACPI_PUBLICATION_DESIGN.md`。
- **固件/KMI 样本**：锁定国行 OS3.0.303.0.WOLCNXM 同版本包（Recovery 9.0GB 够 KMI / Fastboot 11.6GB 兼恢复骨干），目前仅第三方索引 T1 线索、未核到小米官方页条目；未下载。下载前需你确认：下哪个包、接受 T1+小米域名+全校验还是先官方入口、存放位置。见 `kernel/FIRMWARE_SAMPLE_SOURCES.md` §7。

本阶段备份：`backups/2026-12-24-0223/`（SHA256 校验，同卷非异地）。

---

## 追加（2026-12-24 02:22 后，音频/充电+恢复+桌面）

- **音频/充电**：音频非首发阻塞，无声 L0 可接受、蓝牙音频替代优先；两组功放（AW882xx/SIA91xx）分工与 PID 未知，ACDB/ACF 禁跨机型（可伤扬声器）。hl7603 定性修正为升压转换器而非充电 IC，确认负载前禁止改写。充电首发只做只读遥测+电压触发低电守护+温度告警+5V 外部限流；PD PPS/QC、电荷泵快充、无人值守插电全部后置。见 `hardware/AUDIO_CHARGING_DEEPDIVE.md`。
- **恢复/备份**：恢复骨干尚未成立——官方国行包仅第三方 T1 线索、ARB 未知。探针前 ★ 最低备份门禁（GPT/super 元数据、当前槽关键分区、persist/modemst、userdata 文件级、KSU 配置、研究成果异地快照）任一缺失默认 NO-GO；persist/modemst 加密永不外传。见 `risk/RECOVERY_BACKUP_CHECKLIST.md`。
- **桌面**：先 GNOME/Mutter（yupei 同 SoC 厂商栈实证）后 KDE/KWin；门禁 G1 KMS modeset→G2 GPU→G3 触摸→G4 音频→G5 电源→G6 挂起（默认禁用，熄屏 idle 既定）。见 `nixos/DESKTOP_PREREQUISITES.md`。

本阶段备份：`backups/2026-12-24-0226/`（SHA256 校验，同卷非异地）。

---

## 追加（2026-12-24 02:25 后，收尾整合）

- **一致性审计**：[CONSISTENCY_AUDIT.md](CONSISTENCY_AUDIT.md)——18 条冲突/12 条过时/10 条证据等级问题，80 处链接全有效。须先纠正一处：本文与索引顶部的「唯一决策」说法互斥且已过时（审计 C-01）。实际决策顺序：① 构建放行 plain words 直接确认（最靠前，解锁 FD 构建）；② 固件/KMI 样本包选择；③ 备份采集授权（★ 门禁含研究成果异地快照，现同卷备份不满足）；④ A 阶段 RAM-only 探针单独授权；⑤ 存储布局/GPT（更后）。12 项核心结论经审计无冲突。
- **探针日手册**：[boot-chain/PROBE_DAY_RUNBOOK.md](boot-chain/PROBE_DAY_RUNBOOK.md)——22 项门禁、四级判据（证据不足默认 INCONCLUSIVE）、硬停与五步回退、证据模板；草案未授权不得执行。
- **路线图**：[ROADMAP.md](ROADMAP.md)——阶段统一命名 S0–S8（旧 A–F/A0–D 见映射表，裸写 A2/G6 已不可判）；关键路径 S0→S1→S3→S4→S5→S7→S8；估算到 SSH 最小系统 15–41 人日、桌面 31–89 人日（非承诺，失败改线不封顶）。

本阶段备份：`backups/2026-12-24-0229/`（SHA256 校验，同卷非异地）。

---

## 追加（2026-12-24 02:31 后，全部可做项）

用户回复「把你可以做的全部做了」后重试 FD 构建，系统执行风险拦截仍触发，未绕过，无产物；日志 `artifacts/build-logs/03-build-2026-12-24.log`。需你针对此次拦截再次直接确认：放行在云端拉 Mu-Silicium 子模块、venv 装 pip 依赖、运行上游构建脚本（可能运行外部代码；仍不碰设备、不刷写）。
同期落地：[CORRECTIONS.md](CORRECTIONS.md)（14 条修正+命名映射）、[risk/RISK_REGISTER_SUPPLEMENT.md](risk/RISK_REGISTER_SUPPLEMENT.md)（R-042..R-063）。全套成果重新打包 `onyx-linux-research-2026-12-24.tar.gz` 并备份校验（见索引）。

## 2026-12-24 构建结果追加
- 云端 FD 构建成功；上游默认镜像静态 REJECT（gzip/header 缺陷），本地补丁版 ACCEPT_STATIC_ONLY 14/14。详见 docs/boot-chain/BUILD_RESULT_2026-12-24.md。探针仍需单独授权与备份门禁。
