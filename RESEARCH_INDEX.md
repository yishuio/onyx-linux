# ONYX-LINUX 研究索引

## 明日成果摘要（2026-12-24 夜，云端自主研究）

用户休息期间自主推进，全部为云端只读研究与主机侧准备：**未接触设备、未 fastboot/adb、未刷写、未写任何分区、未登录用户账号、未向任何网站分享私人信息、未用收费服务。**

已完成：

| 成果 | 文件 | 一句话结论 |
|---|---|---|
| 第一阶段 UEFI 可行性 | [UEFI_FEASIBILITY_PHASE1.md](docs/boot-chain/UEFI_FEASIBILITY_PHASE1.md) | 有条件 GO 主机侧构建/静态验收，NO-GO 直接上机/NixOS 桌面；DT/ACPI、FDT/initrd 所有权、GOP 未解 |
| 第二阶段驱动预研 | [DRIVER_FEASIBILITY_PHASE2.md](docs/hardware/DRIVER_FEASIBILITY_PHASE2.md) | 可行路线是厂商 GKI+原厂 vendor 模块（yupei 同 SoC 已第三方实证大部），主线缺整个 SM8735 平台层不能作近期路线；相机/调制解调器建议排除首发 |
| 内核/vendor 复用 | [KERNEL_REUSE_FEASIBILITY.md](docs/kernel/KERNEL_REUSE_FEASIBILITY.md) | 推荐 ACK 精确基线自建 GKI+布局中性 fragment 补 systemd 缺项+原厂 vendor 模块；原厂 6.6.77 已定位 ACK `android15-6.6-2025-03` commit，vermagic 6.6.57/6.6.77 是伪矛盾 |
| NixOS 最小系统设计 | [NIXOS_MINIMAL_DESIGN.md](docs/nixos/NIXOS_MINIMAL_DESIGN.md) + [nixos/ 草案](nixos/README.md) | 最小系统是成熟拼装，门槛在内核/KMI 与启动交接；存储不得放 super/占整槽，长期倾向独立分区+ESP 但门禁最重；草案 UNVERIFIED、未求值未构建 |
| 构建环境审计 | [BUILD_ENV_AUDIT.md](docs/boot-chain/BUILD_ENV_AUDIT.md) | 主机有 clang/lld/python，但 pip 依赖、交叉工具链组件、子模块、nix 缺失，当前不能直接构建 FD；补齐均为免费公开路径 |
| 静态验收脚本 | [accept-onyx-image.py](scripts/accept-onyx-image.py) | 只读校验 boot 镜像（text_offset=0、image_size=shim+FD、非 gzip、ARM64 magic、header v4、FD 尺寸），默认拒绝、JSON 输出、绝不调用 fastboot；合成数据自测通过（好镜像 ACCEPT、上游缺陷镜像 REJECT、gzip REJECT、缺文件 REJECT），非真机验证 |

自主推进中/下一步主机侧（无需用户批准，继续做）：补齐免费构建依赖（venv pip 包、子模块）尝试自建 FD 并打 BootShim 补丁、过静态验收产出哈希与验收 JSON；离线 KMI CRC 比对准备（需模块 `__versions` 数据来源落实）；flake 草案求值（待 nix 环境）。

**唯一需要用户醒来决策的事项：是否授权 A 阶段 RAM-only 上机探针**（`fastboot boot` 临时启动，不写分区），且须在主机侧 FD 构建+静态验收通过、门禁清单齐备后另行确认电量（≥50%）、恢复预案与槽位重试/ramdisk 两项未知风险。在此之前一切上机/写入/分区操作均不进行。

---

## 报告清单与决策顺序

1. [UEFI_FEASIBILITY_PHASE1.md](docs/boot-chain/UEFI_FEASIBILITY_PHASE1.md)（360 行）— UEFI 路径有条件可行，先主机侧、后 RAM-only 探针。
2. [DRIVER_FEASIBILITY_PHASE2.md](docs/hardware/DRIVER_FEASIBILITY_PHASE2.md)（281 行）— vendor 模块路线，onyx 增量在面板/触摸 THP/音频拓扑/充电拓扑。
3. [KERNEL_REUSE_FEASIBILITY.md](docs/kernel/KERNEL_REUSE_FEASIBILITY.md)（210 行）— ACK 基线自建 GKI 为推荐路线，KMI CRC 全量比对是第一门禁。
4. [NIXOS_MINIMAL_DESIGN.md](docs/nixos/NIXOS_MINIMAL_DESIGN.md)（173 行）— 最小系统设计与双系统/恢复架构，存储布局未定版。
5. [BUILD_ENV_AUDIT.md](docs/boot-chain/BUILD_ENV_AUDIT.md) — 构建缺口清单。
6. [accept-onyx-image.py](scripts/accept-onyx-image.py) — 静态验收（UNVERIFIED）。

建议决策顺序（醒来后）：

1. 先批：主机侧继续（构建 FD、静态验收、KMI 离线比对准备）——其实已自主推进，知悉即可。
2. 再定：A 阶段 RAM-only 探针授权与门禁确认（唯一上机决策）。
3. 后定：存储布局（独立分区+ESP vs 其他）——须探针与备份门禁之后，单独授权 GPT/分区操作。
4. 仍需逐项单独授权：任何刷写、写 boot/dtbo/vbmeta/super 等分区、切槽、重锁、格式化、禁用 AVB/verity。

## 红线（全程有效）

- Bootloader 已解锁（用户确认）；KSU/SUSFS 伪装 `ro.boot.*`，不得以属性判锁，不得重锁/关保护验证（R-001）。
- 证据分级：已验证（本项目）/已验证（第三方）/源码依据/理论兼容/未知；不伪造测试；不覆盖历史报告。
- UEFI 识别硬件 ≠ Linux 驱动可用；同 SoC ≠ 驱动兼容；generation 回滚 ≠ 系统恢复。

---

## 追加阶段成果（2026-12-24 夜，扩围+编译尝试）

| 成果 | 文件 | 结论 |
|---|---|---|
| 明日汇报稿 | [TOMORROW_BRIEFING.md](docs/TOMORROW_BRIEFING.md) | 一页纸：做了什么/证据/卡点/醒来只需决策构建放行/路线图工时粗估 |
| 构建就绪 | [BUILD_READINESS.md](docs/boot-chain/BUILD_READINESS.md) | Mu-Silicium 浅克隆 HEAD `96d84def…`，6 子模块必需未拉，内存紧张 |
| 编译尝试日志 | [BUILD_ATTEMPT_LOG.md](docs/boot-chain/BUILD_ATTEMPT_LOG.md) | 未完成无产物：系统执行风险拦截运行克隆内容，未绕过，待用户明确批准放行 |
| 补丁移植清单 | [PATCH_PORTING_PLAN.md](docs/boot-chain/PATCH_PORTING_PLAN.md) | UniXNU 27 片分类与批次顺序，DT/ACPI 未解 |
| KMI 离线比对 | [KMI_OFFLINE_CHECK_PLAN.md](docs/kernel/KMI_OFFLINE_CHECK_PLAN.md) + [kmi-check.py](scripts/kmi-check.py) | 合成自测 10/10，真实样本未落实 |
| 风险登记更新 | [RISK_REGISTER_UPDATE.md](docs/risk/RISK_REGISTER_UPDATE.md) | 41 条，高24/中13/低4，R-001 高→中 |
| 面板/触摸深挖 | [PANEL_TOUCH_DEEPDIVE.md](docs/hardware/PANEL_TOUCH_DEEPDIVE.md) | 厂商路线现成零实测，THP 解码须自写，USB/SSH 降级先行 |
| Flake 静态自检 | [FLAKE_STATIC_CHECK.md](docs/nixos/FLAKE_STATIC_CHECK.md) | P0 确认0/P1 6/P2 8，登录死锁新发现，nix 缺失未求值 |
| 脚本自测输出 | `artifacts/build-logs/accept-selftest.txt`、`kmi-selftest.txt` | accept 合成好镜像 ACCEPT、缺陷/gzip/缺文件 REJECT；kmi 10/10 |

备份：本阶段全部产出备份至 `backups/2026-12-24-0217/`（含 SHA256SUMS.txt 并校验通过；与原件同卷，非异地备份）。

## 追加阶段成果（2026-12-24 02:16 后，编译重试+fragment+initramfs）

| 成果 | 文件 | 结论 |
|---|---|---|
| 构建重试 | `artifacts/build-logs/02-retry-blocked-2026-12-24.log` | 用户批准已转述但系统执行拦截再次触发，未绕过，无产物；需用户主对话 plain words 直接确认放行 |
| ACK fragment | [onyx-systemd.fragment](kernel/onyx-systemd.fragment) + [ACK_FRAGMENT.md](docs/kernel/ACK_FRAGMENT.md) + [check-fragment.py](scripts/check-fragment.py) | 8 项布局中性只加法，合成自测 15/15，真实 merge/KMI 未跑 |
| initramfs/USB 设计 | [INITRAMFS_USB_DESIGN.md](docs/nixos/INITRAMFS_USB_DESIGN.md) | gadget 先行、登录死锁 fail-closed 修复、ramoops 降级链、假设表 A1–A12 |

备份：本阶段产出备份至 `backups/2026-12-24-0220/`（SHA256 校验，同卷非异地）。

## 追加阶段成果（2026-12-24 02:19 后，USB/DT-ACPI/固件样本离线核查）

| 成果 | 文件 | 结论 |
|---|---|---|
| USB gadget config 审计 | [USB_GADGET_CONFIG_AUDIT.md](docs/nixos/USB_GADGET_CONFIG_AUDIT.md) | ACK 基线 `8d05d8f2…` gki_defconfig 文本实证 CONFIGFS_NCM/ACM=y，F_NCM/F_ACM 由 select 链内建；fragment 无需追加 USB 项；onyx function 级实机值未采，UDC 注册/角色链须探针 |
| DT/ACPI 发布设计 | [DT_ACPI_PUBLICATION_DESIGN.md](docs/boot-chain/DT_ACPI_PUBLICATION_DESIGN.md) | DT 单发布禁 ACPI/双发布；运行时 FDT 唯一生产来源、静态 DTB 禁作运行时 DT；FDF 只启用 DtPlatformDxe+自备 loader，fail-closed；批次 4a–4d |
| 固件/KMI 样本来源 | [FIRMWARE_SAMPLE_SOURCES.md](docs/kernel/FIRMWARE_SAMPLE_SOURCES.md) | 样本锁定同版本国行 OS3.0.303.0.WOLCNXM（Recovery 9.0GB/Fastboot 11.6GB，第三方索引 T1 线索，未核到官方页条目）；提取/校验链设计完成，未下载，等用户确认包与路径 |

备份：本阶段产出备份至 `backups/2026-12-24-0223/`（SHA256 校验，同卷非异地）。

## 追加阶段成果（2026-12-24 02:22 后，音频/充电+恢复+桌面门禁）

| 成果 | 文件 | 结论 |
|---|---|---|
| 音频/充电深挖 | [AUDIO_CHARGING_DEEPDIVE.md](docs/hardware/AUDIO_CHARGING_DEEPDIVE.md) | 音频厂商路线高/主线极高、非首发阻塞，两组功放分工与 PID 未知，ACDB 禁跨机型；hl7603 实为升压转换器非充电 IC，禁止改写；首发只读遥测+低电守护+5V限流，快充/PD协商后置；无声 L0 可接受，蓝牙音频替代优先 |
| 恢复与备份清单 | [RECOVERY_BACKUP_CHECKLIST.md](docs/risk/RECOVERY_BACKUP_CHECKLIST.md) | 恢复骨干尚未成立（官方包仅 T1 线索、ARB 未知）；两级备份门禁 ★探针最低/☆破坏性全量，任一★缺失默认 NO-GO；persist/modemst 最高敏感，userdata 只做文件级备份；探针日 checklist 与五步回退 |
| 桌面路线前置 | [DESKTOP_PREREQUISITES.md](docs/nixos/DESKTOP_PREREQUISITES.md) | 先 GNOME/Mutter（yupei 同 SoC 实证）后 KDE；门禁 G1 KMS→G2 GPU→G3 触摸→G4 音频→G5 电源→G6 挂起（默认禁用）；USB键鼠/外接显示不预设为可靠降级 |

备份：本阶段产出备份至 `backups/2026-12-24-0226/`（SHA256 校验，同卷非异地）。

## 追加阶段成果（2026-12-24 02:25 后，收尾整合）

| 成果 | 文件 | 结论 |
|---|---|---|
| 一致性审计 | [CONSISTENCY_AUDIT.md](docs/CONSISTENCY_AUDIT.md) | 通读 23 文件 4,829 行；冲突 18 条、过时说法 12 条、证据等级问题 10 条、修正建议 14 条；80 处相对链接全部有效。最重要：C-01「唯一决策」三处互斥（以追加段为准：构建放行最靠前，探针为其后单独决策，另有固件包/备份/存储等独立决策）；C-02 阶段命名碰撞（A–F vs A0–D、G1–G6 同名异义）；C-03 恢复 ★ 门禁未回填早期框架、异地快照未满足。12 项核心结论（R-001、vendor 路线、super/整槽禁区、generation 回滚边界等）无冲突。旧报告未改，修正以本节与审计为准 |
| 探针日手册草案 | [PROBE_DAY_RUNBOOK.md](docs/boot-chain/PROBE_DAY_RUNBOOK.md) | UNVERIFIED 草案，未授权不得执行、与现场不符即停；22 项门禁 P-01–P-22 任一未勾默认 NO-GO；PASS/FAIL/BLOCKED/INCONCLUSIVE 四级判据，证据不足默认 INCONCLUSIVE；硬停 9 条衔接恢复清单五步回退；含证据包清单与空白模板。不含可照抄的刷写命令 |
| 工时与路线图 | [ROADMAP.md](docs/ROADMAP.md) | 主命名统一为 S0–S8 并给出与 A–F/A0–D/补丁批次/DT 批次映射；关键路径 S0→S1→S3→S4→S5→S7→S8；决策点 D1–D14；工时估算（非承诺）：到 M3 SSH 最小系统 15–41 人日、M4 双系统 21–59 人日、M5 桌面 31–89 人日 |

备份：本阶段产出备份至 `backups/2026-12-24-0229/`（SHA256 校验，同卷非异地）。

---

## 追加（2026-12-24 02:31 后，用户「把你可以做的全部做了」）

- **FD 构建再次拦截**：用户直接确认后重试，系统执行风险拦截仍触发，未绕过；无 FD/哈希/验收 JSON。日志 `artifacts/build-logs/03-build-2026-12-24.log`。解锁需用户针对此次拦截再次 plain words 直接确认放行拉子模块、venv 装 pip、运行上游构建脚本。
- **审计修正落地**：[docs/CORRECTIONS.md](docs/CORRECTIONS.md)（198 行）——14 条修正、决策队列、S0–S8 命名映射；冲突以新说法为准。
- **风险补充**：[docs/risk/RISK_REGISTER_SUPPLEMENT.md](docs/risk/RISK_REGISTER_SUPPLEMENT.md)——R-042..R-063 共 22 条，残余高共 R-034/R-035/R-051/R-055。

## 2026-12-24 构建放行后追加
- FD 构建成功（补丁版静态验收 ACCEPT_STATIC_ONLY）：docs/boot-chain/BUILD_RESULT_2026-12-24.md，产物 artifacts/onyx-fd-UNVERIFIED/（UNVERIFIED 禁止刷写）
- SEC生产端HOB移植构建：[BUILD_SEC_HOB_2026-12-24.md](docs/boot-chain/BUILD_SEC_HOB_2026-12-24.md)，0004+0005手工落位、守卫原创实现、patches/0007真实diff，FD c3c51e90…验收14/14 UNVERIFIED，产物artifacts/onyx-fd-sec-hob-UNVERIFIED/

---

## 补收索引与当前状态（2026-12-24 并行 S，依一致性审计 V2 V2-10）

> 本段只追加指针与当前口径，不改写上方历史正文。上方顶部及各追加段为各自时点快照；其中「样本未落实 / T1 未下载 / 候选构建被拦截 / 回归 51–53」等表述已被下方新报告取代，引用当前状态以本段及各专门报告最新段为准。冲突全表见 [CONSISTENCY_AUDIT_V2.md](docs/CONSISTENCY_AUDIT_V2.md)。

### 当前状态口径（审计 V2 时点）

- **ACK 基线修正（R-065，最重要）**：样本原厂内核基线为 r15 `4a507830d8909940399dbc711cc4d0bf54f4069b`；旧文档多处裸引的 `8d05d8f2…` 是设备 KSU 内核对应 deprecated 分支 HEAD，不是原厂样本基线。USB gadget、GKI stub、fragment 等基于 8d05 的 defconfig 结论只能作同世代推断，须在 r15 复核后升级；候选构建只认 r15。
- **固件样本**：同版本国行 `OS3.0.303.0.WOLCNXM` Fastboot 包已六步核验并下载，实测 10,781,814,919 B，SHA256 `b3a4f529…`（旧记 11.6 GB 为索引单位误标）。文件级就绪 ≠ 恢复已成立：逐分区 verify、ARB 设备侧、★备份、异地快照、恢复演练仍缺；专有固件不打包、不分发。
- **KMI**：样本侧已关闭——925 条真实 `.ko` 全解析，vendor 必需集 3905/3905 对原厂导出 CRC 全等，kmi-check 6344/6344 PASS。候选侧未关闭：自建内核 stock/fragment 两版 symvers + protected/unprotected 两表条数与交集待证，不得把原厂对照 PASS 误读为自建内核已兼容。签名/protected 为独立第二道门（R-064，残余高）。
- **UEFI**：FD 三代构建，SEC 生产端 HOB 与 DXE 消费者静态链闭合，最新 FD/img 静态验收 14/14，守卫合成负例 53/53，A1–A6 文本级关闭；产物全部 UNVERIFIED、禁止刷写，运行时零验证。
- **探针**：NO-GO 不变。P-01..P-05 主机侧就绪，P-06..P-22（同日真机确认、★备份/异地、风险接受、单独授权绑定镜像哈希）未满足。
- **风险**：实际至少 66 条（新增 R-064 签名第二道门 / R-065 基线误认 / R-066 super 余量误用），旧称「63 条」已过时；R-035 残余高→中，R-064 为残余高。super 离线证据偏向 11.0 GiB 但设备 GPT 未实测，R-004 不关闭，约 1.46 GiB 未分配量不得计入 Linux 空间。
- **回归口径**：审计 V2 实跑静态回归 54 pass / 0 fail / 2 skip、相对链接 168 条 0 断裂（时点快照，并行线后续新增项以最新实跑为准）；静态/合成 PASS 不是启动、KMI 或恢复验证。

### 根目录整合文档（补收）

| 文档 | 定位 |
|---|---|
| [PROJECT_STATUS.md](PROJECT_STATUS.md) | 项目状态整合（顶部为历史时点，最新追加段为准） |
| [TASK_BOARD.md](TASK_BOARD.md) | 任务流水账（引用须看最后追加段，非当前状态表） |
| [STAGE_REPORT_2026-12-24.md](STAGE_REPORT_2026-12-24.md) | 阶段总报告 V2：真正完成 / 仅设计 / 待真机三分类与「不可宣称」清单 |
| [ROADMAP.md](ROADMAP.md) | 整合版路线指针（详细 S0–S8 见 [docs/ROADMAP.md](docs/ROADMAP.md)） |
| [DECISION_LOG.md](DECISION_LOG.md) | 决策日志：L0 冻结、分区推荐档、签名三选一待决等 |
| [RISK_REGISTER.md](RISK_REGISTER.md) | 风险整合入口（实际至少 66 条，见上） |
| [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) | 证据索引 V2（按证据等级登记，含哈希复算） |
| [DRIVER_MATRIX.md](DRIVER_MATRIX.md) | 驱动矩阵 §7：依赖链、单点、首发 L0 子集冻结 |
| [MAINLINE_MIGRATION_ROADMAP.md](MAINLINE_MIGRATION_ROADMAP.md) | 主线迁移双轨 M0–M7、补丁清单 P1–P22 |
| [RECOVERY_STATUS.md](RECOVERY_STATUS.md) | 双系统/恢复状态（形态定版建议，实施门禁未满足） |
| [BUILD_MATRIX.md](BUILD_MATRIX.md) | 构建矩阵（仅实构建行可称构建过，余为设计行） |
| [SBOM.md](SBOM.md) | 物料清单 §7：固件/ACK 来源登记、专有物料不分发边界 |
| [CHANGELOG.md](CHANGELOG.md) | 变更流水 |

### UEFI / 启动链（补收）

| 文档 | 一句话 |
|---|---|
| [BUILD_RESULT_2026-12-24.md](docs/boot-chain/BUILD_RESULT_2026-12-24.md) | 首代 FD 构建成功，补丁镜像验收 14/14，UNVERIFIED |
| [BUILD_AUDIT_2026-12-24.md](docs/boot-chain/BUILD_AUDIT_2026-12-24.md) | 构建审计：commit/依赖/命令/SBOM/供应链 |
| [BUILD_TREE_TEXT_CHECK_2026-12-24.md](docs/boot-chain/BUILD_TREE_TEXT_CHECK_2026-12-24.md) | 构建树纯文本核对（patch 0003 hunk 头偏差后已修正） |
| [DT_PLATFORM_AUDIT.md](docs/boot-chain/DT_PLATFORM_AUDIT.md) | stock DtPlatformDxe 原样启用被否决，改自备最小发布驱动 |
| [HANDOFF_DESIGN.md](docs/boot-chain/HANDOFF_DESIGN.md) | UEFI→Linux 交接深设计（FDT 所有权/initrd/GOP/EBS）+ §12 修正 |
| [PATCH_0008_ALIGNMENT.md](docs/boot-chain/PATCH_0008_ALIGNMENT.md) | UniXNU 0008 守卫与本地构建树对齐，x0 管线缺口定位 |
| [SEC_ARG0_PIPELINE.md](docs/boot-chain/SEC_ARG0_PIPELINE.md) | SEC Arg0（x19）管线设计与 HOB 统一（48 B） |
| [SEC_ARG0_A1A6_AUDIT.md](docs/boot-chain/SEC_ARG0_A1A6_AUDIT.md) | A1–A6 寄存器覆写审计（onyx 链 PASS） |
| [SEC_ARG0_A4_SHARED_AUDIT.md](docs/boot-chain/SEC_ARG0_A4_SHARED_AUDIT.md) | A4 共享机型补审计，A1–A6 文本级全关闭 |
| [BUILD_SKELETON_2026-12-24.md](docs/boot-chain/BUILD_SKELETON_2026-12-24.md) | OnyxDtPublishDxe 骨架接入构建验收（51 images） |
| [PROBE_HOST_CHECKLIST_REVIEW_2026-12-24.md](docs/boot-chain/PROBE_HOST_CHECKLIST_REVIEW_2026-12-24.md) | 探针主机清单复核：P-01..05 就绪，NO-GO 不变 |
| [PROBE_IMAGE_PACKAGING.md](docs/boot-chain/PROBE_IMAGE_PACKAGING.md) + [package-probe-image.py](scripts/package-probe-image.py) | UKI/initrd 组装与 19 项静态验收草案，自测 25/25，拒绝 .dtb 段/XZ/空钥；真实 stub 来源未落实 |
| [edk2/OnyxDtPublishDxe/README.md](edk2/OnyxDtPublishDxe/README.md) + [STATIC_CHECK.md](edk2/OnyxDtPublishDxe/STATIC_CHECK.md) | 自备 DT 发布驱动源码与静态检查（UNVERIFIED） |
| [patches/README.md](patches/README.md) + [SEC_ARG0_PATCH_NOTES.md](patches/SEC_ARG0_PATCH_NOTES.md) | 本地补丁 0001–0007 独立保存说明（0004/0005 为锚点草案，DO NOT APPLY） |

### 内核 / KMI / 主线（补收）

| 文档 | 一句话 |
|---|---|
| [KMI_REAL_ANALYSIS_2026-12-24.md](docs/kernel/KMI_REAL_ANALYSIS_2026-12-24.md) | 真实样本分析：925 条全解析、3905/3905 CRC 全等、基线修正 r15；候选 symvers 待证 |
| [PROTECTED_SIGNING_2026-12-24.md](docs/kernel/PROTECTED_SIGNING_2026-12-24.md) + [check-protected-signing.py](scripts/check-protected-signing.py) | 签名第二道门：system_dlkm 96/96 一次性构建钥签名，protected 表默认非空，三选一待决 |
| [GKI_STUB_CONFIG.md](docs/kernel/GKI_STUB_CONFIG.md) | EFI stub 完整、DT 只能走配置表、initrd 双通道；基线为 8d05，须 r15 复核 |
| [MAINLINE_PATCH_SERIES_DETAIL.md](docs/kernel/MAINLINE_PATCH_SERIES_DETAIL.md) + [mainline/README.md](docs/kernel/mainline/README.md) | P1–P22 细化为 S-A…S-H；DTS 骨架全 disabled/TODO，未编译未启动 |
| [kmi-real-analysis.py](scripts/kmi-real-analysis.py)、[extract-stock-kernel-exports.py](scripts/extract-stock-kernel-exports.py)、[sparse2raw.py](scripts/sparse2raw.py)、[lp-unpack.py](scripts/lp-unpack.py)、[vendor-deps.py](scripts/vendor-deps.py) | 离线解析/提取工具（vendor-deps 导出计数缺陷已登记，结论以新脚本+kmi-check 为准） |

### 硬件 / NixOS / 恢复（补收）

| 文档 | 一句话 |
|---|---|
| [DTBO_PANEL_TOUCH_2026-12-24.md](docs/hardware/DTBO_PANEL_TOUCH_2026-12-24.md) + [parse-dtbo-panel-touch.py](scripts/parse-dtbo-panel-touch.py) | dtbo 离线实测：双供均 video mode DSC、18×39 矩阵证实、lcd_id strap GPIO27/46；DDIC/本机双供身份仍未知 |
| [STAGE1_CHECKLIST.md](docs/nixos/STAGE1_CHECKLIST.md) + [nixos/stage1/README.md](nixos/stage1/README.md) | stage-1 草案落位与门禁（合成 20/20，UNVERIFIED 未构建） |
| [DUAL_BOOT_PARTITION_LAYOUT.md](docs/recovery/DUAL_BOOT_PARTITION_LAYOUT.md) | 分区细化 DESIGN ONLY：推荐 ESP 1 GiB + linux 64 GiB（设计取值非实测），PL-01..09 门禁 |
| [THIRD_PARTY_ROM_REC_IMPACT.md](docs/recovery/THIRD_PARTY_ROM_REC_IMPACT.md) | 第三方 ROM/REC 影响：官方包唯一恢复骨干，REC 仅辅助，LineageOS 无官方 onyx 勿误刷 |
| [BACKUP_COLLECTION_RUNBOOK.md](docs/risk/BACKUP_COLLECTION_RUNBOOK.md) | ★最小备份可执行手册（采集须单独授权，敏感分区只报哈希） |

### CI / 汇报 / 审计（补收）

| 文档 | 一句话 |
|---|---|
| [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md) + [run-static-checks.py](scripts/run-static-checks.py) + [check-patches-hob-docs.py](scripts/check-patches-hob-docs.py) | 静态回归入口与补丁/HOB/文档检查（27/27，含合成负例） |
| [test-handoff-synthetic.py](scripts/test-handoff-synthetic.py)、[test-sec-guard-synthetic.py](scripts/test-sec-guard-synthetic.py)、[test-stage1-synthetic.py](scripts/test-stage1-synthetic.py) | 合成测试：交接 36/36、SEC 守卫 53/53、stage1 20/20（非真机证据） |
| [BRIEFING_2026-12-24_MORNING.md](docs/BRIEFING_2026-12-24_MORNING.md)、[BRIEFING_2026-12-24_UPDATE.md](docs/BRIEFING_2026-12-24_UPDATE.md) | 晨间/更新汇报稿（含「不可宣称」口径，引用带时点） |
| [CONSISTENCY_AUDIT_V2.md](docs/CONSISTENCY_AUDIT_V2.md) | 一致性审计 V2：核心路线无新冲突，12 条滞后 V2-01..12，本段即其 V2-10 同步动作 |

### 面板身份回填（并行 CL 追加，2026-12-24）

| 文档 | 一句话 |
|---|---|
| [PANEL_IDENTITY_2026-12-24.md](docs/hardware/PANEL_IDENTITY_2026-12-24.md) | 本机面板节点身份定版 `o10u_42_02_0a`（采集包三字段与 dtbo 双供差异互证）；tm/csot 公司名、触摸固件选择、strap 电平、DDIC 仍未知；上方 DTBO 行「本机双供身份仍未知」就面板节点身份而言已被本行取代，其余未知不变 |

---

## 补收索引 V3（2026-12-24 并行 DA，依一致性审计 V3 V3-01）

> 本段 append-only，只追加指针与当前口径，不改写上方历史正文。上方「补收索引与当前状态（并行 S）」及更早各段为各自时点快照；与本段冲突处以本段及各专门报告最新段为准。审计依据：[CONSISTENCY_V3_2026-12-24.md](docs/audit/CONSISTENCY_V3_2026-12-24.md)（V3-01 索引覆盖复发）。本段收录审计时点未入本索引/EVIDENCE_INDEX 的专题、脚本、草案与补丁文件；并行线在本段落盘后新增的文件不在本段覆盖内，须下批补收，不得宣称全覆盖为静态事实。

### 当前状态口径（V3，取代上方 S 段对应分句）

- **本机只读采集回填**：用户 2026-12-24 11:46 CST 上传采集包（11:39 快照，包内证据 13/13 哈希 OK，整合见 [DEVICE_COLLECTION_2026-12-24.md](docs/evidence/DEVICE_COLLECTION_2026-12-24.md)）：槽 `_a`、同版本 `OS3.0.303.0.WOLCNXM`、安全补丁 `2026-03-01`、采集电量 74%（时变）、COW `none`（时变）、userdata 可用约 246.51 GiB（报告值）。采集包是只读快照，**不是备份**：启动链/敏感分区只有哈希、无整镜像，★备份与异地快照仍未满足。
- **面板身份**：本机面板节点定版 `o10u_42_02_0a`（`panel_id=1`、`panel_build_id=PC0`、`cell_id=<panel-cell-id>`），见上方 CL 回填段与 [PANEL_IDENTITY_2026-12-24.md](docs/hardware/PANEL_IDENTITY_2026-12-24.md)；tm/csot 公司名、触摸固件选择、strap 电平、DDIC 仍未知，身份定版 ≠ 供应商已知。
- **super / R-004（取代 S 段「约 1.46 GiB 未分配」与「lpdump 疑误读」表述，二者作废不得再引用）**：块设备实测 11,811,160,064 B = 11.0 GiB 子项关闭；LP metadata 8,053,063,680 B = 7.5 GiB 为本机真实值且内部自洽，尾部 3.5 GiB 未被 metadata 覆盖、成因未知。R-004 不整体关闭、PL-02 未满足；尾部 3.5 GiB 与组内余量（约 62–67 MiB，两口径待集成批统一标注）均不得计入 Linux 空间（R-066 加强）。
- **候选 ACK 内核**：r15 `4a507830d8909940399dbc711cc4d0bf54f4069b` + fragment（7 新增 + 1 pin，TMPFS 两项待 CRC 洗清）构建进行中，审计时点 `artifacts/kmi-candidate-2026-12-24/` 仍为空，**无 stock/fragment symvers、不得预称 KMI 通过**。关闭标准不变：两版 symvers 对 3905 必需集 CRC 全等 + protected/unprotected 两表条数与交集入档（R-064 残余高），签名三选一待两表后定版。
- **RAM-only 零写入前提弱化（新门禁面）**：SiPolicy 文件系统删除回调在 `ENABLE_SECUREBOOT=0` 时仍注册（同卷 `bootmgfw.efi`+`SiPolicy.p7b` 组合可被删）；EDK2 变量写入者 V-1..V-9 后端持久性未知；内核 `EFI_VARS_PSTORE` 默认启用可写 EFI 变量。三项须在探针授权前定版（介质纪律 vs 禁用补丁、pstore 三选一、变量面复核）并记 DECISION_LOG；「零写入」此后只能作目标、不能作已证事实。探针 NO-GO 不变。
- **图形路线修正**：Turnip 裸 chip-id `0x44030000` 经通配 fuse-id 匹配 Mesa 主线 825 条目，yupei 一行补丁不再必需（源码依据，pin 版须复核）；上游 Gallium 无 KGSL 后端，vendor KGSL 下 GL 唯一路线 Zink→Turnip。运行时 chip_id 低字节、GMU 固件/zap 仍开放，L0 GPU OUT 冻结不变。
- **固件供给侧未闭包**：需求侧 369 个文件名 token、mdt 分段契约与对账脚本已齐，但 `firmware/vendor-odm-manifest.tsv` 审计时点不存在，vendor/odm 与 WiFi/蓝牙真实供给清单未落盘；hashtree 仅 super 外 2/8 复算吻合，剩余 6/8 为执行设计。不得宣称固件闭包/分段闭包/hashtree 全过。
- **回归口径**：最新实跑 **70 pass / 0 fail / 4 skip**、相对链接 336 条 0 断裂（CB 线 2026-12-24 11:47 CST）；上方 51–68 各计数为时点快照，引用须带时点。SKIP 含固件包 SKIP-LARGE 与 mdt 真实供给未对账，不得折入 PASS；静态/合成 PASS 不是构建/启动/KMI/恢复/真机验证。
- **研究包**：`onyx-linux-research-2026-12-24.tar.gz` 本批实测 10,815,889 B，SHA256 `876089cee4cab19e0d06c4030780b756f4203f55ce05235ca13cb5f7ac498a43`（落盘时点快照，并行新文件未必全含；同卷 ≠ 异地，不满足异地门禁）。上方/CHANGELOG 旧哈希为历史时点。
- **风险**：实际至少 66 条（R-064 残余高、R-065 基线漂移、R-066 super 余量误用），顶部「63 条」为历史；SiPolicy 回调/EFI 变量面/pstore/super 尾部成因等新风险面尚未编号或挂父条（V3-12），待集成批决定。R-001 纪律不变：Bootloader 已解锁（用户确认），KSU/SUSFS 伪装属性，不得以属性判锁、不得重锁验证。

### 汇报 / 审计 / 上游（V3 补收）

| 文档 | 一句话 |
|---|---|
| [BRIEFING_V3_2026-12-24.md](docs/BRIEFING_V3_2026-12-24.md) | 一页简报 V3（11:51 CST 口径）：实证/进行中/不可宣称/决策队列 |
| [STAGE_REPORT_V3_2026-12-24.md](docs/STAGE_REPORT_V3_2026-12-24.md) | 阶段报告 V3：采集回填、候选构建在跑、真正完成/仅设计/等真机三分类 |
| [CONSISTENCY_V3_2026-12-24.md](docs/audit/CONSISTENCY_V3_2026-12-24.md) | 一致性审计 V3：核心路线无新冲突，V3-01..13 索引滞后/super 口径/零写入前提等，本段即 V3-01 同步动作 |
| [UPSTREAM_DRAFT_2026-12-24.md](docs/UPSTREAM_DRAFT_2026-12-24.md) | 上游协作草案 U-01..U-18 + 三份英文草稿，未发送；发送须用户逐项批准 |
| [DEVICE_COLLECTION_2026-12-24.md](docs/evidence/DEVICE_COLLECTION_2026-12-24.md) | 本机只读采集整合：基线/面板/super/电池/COW/KSU-SUSFS 快照，哈希≠备份，NO-GO 不变 |

### UEFI / 启动链 / 探针（V3 补收）

| 文档 | 一句话 |
|---|---|
| [SYSTEMD_STUB_SOURCE_EVAL_2026-12-24.md](docs/boot-chain/SYSTEMD_STUB_SOURCE_EVAL_2026-12-24.md) | stub 来源评估：Debian trixie arm64 未签名首选；§8 `.cmdline` 仅 ASCII 子集安全 |
| [SECUREBOOT_STRINGS_2026-12-24.md](docs/boot-chain/SECUREBOOT_STRINGS_2026-12-24.md) | SecureBoot 字符串归因关闭（非启用证据）；新发现 SiPolicy 删除回调风险 |
| [SIPOLICY_CALLBACK_2026-12-24.md](docs/boot-chain/SIPOLICY_CALLBACK_2026-12-24.md) | SiPolicy 删除回调评估：`=0` 仍注册，介质纪律 vs 禁用补丁二选一待定版 |
| [sipolicy-callback.md](patches-draft/sipolicy-callback.md) | SiPolicy 回调禁用补丁草案（未构建未应用，候选 FD 哈希不变） |
| [EFI_VARS_SURFACE_2026-12-24.md](docs/boot-chain/EFI_VARS_SURFACE_2026-12-24.md) | EFI 变量写入面 V-1..V-9：后端持久性未知，不得假设非持久 |
| [RAMOOPS_2026-12-24.md](docs/boot-chain/RAMOOPS_2026-12-24.md) | ramoops/pstore：`EFI_VARS_PSTORE` 默认启用与 RAM-only 冲突，三选一待决 |
| [PROBE_LOG_TEMPLATE.md](docs/boot-chain/PROBE_LOG_TEMPLATE.md) | 探针日志模板：P-01..P-22 勾选、M1–M5 记录、四级判据，不改变 NO-GO |
| [PROBE_MEDIA_2026-12-24.md](docs/boot-chain/PROBE_MEDIA_2026-12-24.md) | 探针介质纪律清单：SiPolicy 硬禁止组合、BOOTAA64/FFU 载荷清场、写面登记 |

### 内核 / 主线（V3 补收）

| 文档 | 一句话 |
|---|---|
| [R15_BASELINE_RECHECK_2026-12-24.md](docs/kernel/R15_BASELINE_RECHECK_2026-12-24.md) | r15 基线复核：USB/stub/fragment 核心结论样本侧成立，TMPFS pin 与 DWC3_QCOM 两修正 |
| [ONYX_PANEL_TOUCH_DRAFT.md](docs/kernel/mainline/ONYX_PANEL_TOUCH_DRAFT.md) + [onyx-panel-touch-draft.dtsi](docs/kernel/mainline/onyx-panel-touch-draft.dtsi) | 主线面板/触摸节点草案：全 disabled/TODO，未被板级 DTS 引用，未编译 |

### 硬件离线清单（V3 补收；均为离线样本/源码证据，Linux 功能验证为零）

| 文档 | 一句话 |
|---|---|
| [GPU_OFFLINE_2026-12-24.md](docs/hardware/GPU_OFFLINE_2026-12-24.md) | GPU/KGSL 闭包 88 件、chipid `0x44030000`、GMU 固件本体未定位、zap 保留区须保 |
| [TURNIP_ID_2026-12-24.md](docs/hardware/TURNIP_ID_2026-12-24.md) | Turnip 裸 chip-id 通配匹配 825，一行补丁不再必需（源码依据） |
| [GALLIUM_ID_2026-12-24.md](docs/hardware/GALLIUM_ID_2026-12-24.md) | Gallium dev_id 无变换；上游无 KGSL 后端，GL 维持 Zink→Turnip |
| [ZINK_ROUTE_2026-12-24.md](docs/hardware/ZINK_ROUTE_2026-12-24.md) | Zink→Turnip GL 路线设计（设计 only） |
| [UFS_OFFLINE_2026-12-24.md](docs/hardware/UFS_OFFLINE_2026-12-24.md) | UFS vendor 链样本侧闭合，PHY 变体须手动加，userdata FBE v2 实证 |
| [ADSP_CHAIN_2026-12-24.md](docs/hardware/ADSP_CHAIN_2026-12-24.md) | ADSP 内核侧链可组装，固件供给侧 BLOCKED，fragment 无需新增 |
| [AUDIO_CHARGING_OFFLINE_2026-12-24.md](docs/hardware/AUDIO_CHARGING_OFFLINE_2026-12-24.md) | SIA9187 定版、电池 7550 mAh 双供、无线充未装、overlay 合并完整性关键 |
| [SENSORS_OFFLINE_2026-12-24.md](docs/hardware/SENSORS_OFFLINE_2026-12-24.md) | AP 侧传感器节点零命中（ADSP SSC 推断加强）；haptics/NFC/指纹节点登记 |
| [INPUT_MISC_2026-12-24.md](docs/hardware/INPUT_MISC_2026-12-24.md) | 按键 DT 层基本定版（PON/GPIO）；振动双供二选一、LED 三组，振动/LED 不进 L0 |
| [IR_LED_2026-12-24.md](docs/hardware/IR_LED_2026-12-24.md) | 红外 `ir-spi` 双集存在、AW21024 LED@0x30，IR/LED 仅 L2 |
| [THERMAL_2026-12-24.md](docs/hardware/THERMAL_2026-12-24.md) | 温控骨架基底完整（64 区）；L0 只读遥测，禁止改 trip/关 cooling/模拟 |
| [POWER_SUSPEND_2026-12-24.md](docs/hardware/POWER_SUSPEND_2026-12-24.md) | 电源分级 P0–P3：首发仅 DPMS 关屏省电，挂起 L2/G6 最后 |
| [RESERVED_MEM_2026-12-24.md](docs/hardware/RESERVED_MEM_2026-12-24.md) | reserved-memory 全表（离线样本）：DT 透传须保全部池节点 |
| [USB_ROLE_PD_2026-12-24.md](docs/hardware/USB_ROLE_PD_2026-12-24.md) | USB 角色/PD 四轴分离：L0 外设+受电+被动 5V，无角色交换/快充/host |
| [CAMERA_MODEM_EXCLUSION_2026-12-24.md](docs/hardware/CAMERA_MODEM_EXCLUSION_2026-12-24.md) | 相机/基带 L0/L1 排除、L2 独立项目，负向验收定义 |
| [FIRMWARE_CLOSURE_2026-12-24.md](docs/hardware/FIRMWARE_CLOSURE_2026-12-24.md) | 固件需求侧闭包：369 token、已解包树 0 固件文件，供给未满足 |
| [VENDOR_SUPPLY_2026-12-24.md](docs/hardware/VENDOR_SUPPLY_2026-12-24.md) | vendor/odm 供给求交契约（设计）：manifest schema 与六类求交，实际解包未落盘 |
| [MDT_SEGMENTS_2026-12-24.md](docs/hardware/MDT_SEGMENTS_2026-12-24.md) | .mdt 分段子契约：10 组分段集、段尺寸=p_filesz、对账 schema |
| [SUPER_METADATA_2026-12-24.md](docs/hardware/SUPER_METADATA_2026-12-24.md) | super metadata 7.5 GiB vs 块设备 11.0 GiB 差异分析（尾部成因未知） |
| [SUPER_CAUSE_2026-12-24.md](docs/hardware/SUPER_CAUSE_2026-12-24.md) | super 7.5 GiB 成因公开资料核对：不得指认成因，尾部禁用不变 |

### NixOS / 触摸工具链（V3 补收；草案/设计/合成，未求值未构建未上机）

| 文档 | 一句话 |
|---|---|
| [STAGE1_WIRING_2026-12-24.md](docs/nixos/STAGE1_WIRING_2026-12-24.md) | stage1 接线：单 flake 双输出，拒绝塞入 NixOS initrd，专有 .ko 注入 fail-closed |
| [KEY_INJECTION_2026-12-24.md](docs/nixos/KEY_INJECTION_2026-12-24.md) | 公钥单点注入设计：唯一源文件（未创建），三消费者派生，四层 fail-closed |
| [DROPBEAR_KEYS_2026-12-24.md](docs/nixos/DROPBEAR_KEYS_2026-12-24.md) | dropbear `-D` 语义核对；≥2025.87 版本门为新增硬条件，接线须断言 |
| [FLAKE_RECHECK_2026-12-24.md](docs/nixos/FLAKE_RECHECK_2026-12-24.md) | flake 静态复检：无新硬伤，P1 未接线项登记，未做 nix 求值 |
| [DESKTOP_UPDATE_2026-12-24.md](docs/nixos/DESKTOP_UPDATE_2026-12-24.md) | 桌面更新：overlay 合并为 G1 硬前置、单模式 1280×2772@120、整数缩放 2 冻结 |
| [TOUCH_CALIBRATION_2026-12-24.md](docs/nixos/TOUCH_CALIBRATION_2026-12-24.md) | 触摸校准设计：几何只在 THP 解码层，libinput 矩阵默认恒等，目标非达成宣称 |
| [TOUCH_DAEMON_2026-12-24.md](docs/nixos/TOUCH_DAEMON_2026-12-24.md) | 触摸守护设计：帧源→解码→tracking→uinput，fail-closed，无伪造压力 |
| [FRAME_REPLAY_2026-12-24.md](docs/nixos/FRAME_REPLAY_2026-12-24.md) | `.othp` 帧录制回放格式：原始帧逐字、清单 fail-closed、录制显式限额本地 |
| [CALIBRATION_FIT_2026-12-24.md](docs/nixos/CALIBRATION_FIT_2026-12-24.md) | 校准拟合工具设计：M0–M3 分级、轴向先验 fail-closed、只产提案不落地 |
| [flake.nix](nixos/flake.nix)、[configuration.nix](nixos/hosts/onyx-minimal/configuration.nix)、[authorized-keys.nix](nixos/hosts/onyx-minimal/authorized-keys.nix)、[onyx-hardware.nix](nixos/modules/onyx-hardware.nix)、[usb-gadget.nix](nixos/modules/usb-gadget.nix) | NixOS 草案本体（UNVERIFIED 未求值未构建，空钥 fail-closed） |
| [onyx-contract-draft.md](nixos/lib/onyx-contract-draft.md) | lib 契约草案：纯数据 attrset + validate，字段冻结，未创建/未求值 |
| [power-policy-draft.md](nixos/power-policy-draft.md) | 电源策略草案：logind ignore、挂起目标 mask、UPower 只读 |
| [mesa-onyx-draft.md](nixos/overlays/mesa-onyx-draft.md) | Mesa overlay 草案（设计 only，pin 版须复核 Turnip/Gallium 结论） |

### 恢复 / OTA（V3 补收）

| 文档 | 一句话 |
|---|---|
| [RECOVERY_DRILL_2026-12-24.md](docs/recovery/RECOVERY_DRILL_2026-12-24.md) | 恢复纸面演练 S1–S8：文件级 PASS、计划自洽，恢复骨干仍未成立（G-D1..G-D8） |
| [VBMETA_CHAIN_2026-12-24.md](docs/recovery/VBMETA_CHAIN_2026-12-24.md) | vbmeta 哈希链离线核对：15 分区结构/RSA-4096/hash 复算，hashtree 2/8 吻合 |
| [HASHTREE_REST_2026-12-24.md](docs/recovery/HASHTREE_REST_2026-12-24.md) | hashtree 剩余 6 分区复算执行设计（未执行前 G-D5 仅部分关闭） |
| [OTA_RISK_2026-12-24.md](docs/recovery/OTA_RISK_2026-12-24.md) | OTA 风险评估：备份—探针窗口冻结 OTA，基线漂移/ARB 抬升/KSU 丢失登记 |

### 脚本 / 补丁（V3 补收；合成/静态证据，非真机验证）

| 文件 | 一句话 |
|---|---|
| [check-evidence-hashes.py](scripts/check-evidence-hashes.py) | 证据哈希复算：索引登记 + SHA256SUMS，大文件 SKIP-LARGE 不折入 PASS |
| [l0-module-closure.py](scripts/l0-module-closure.py) | L0 模块闭包：真实样本 63 件，OUT 根拒绝，负对照实测 |
| [test-battery-guard-synthetic.py](scripts/test-battery-guard-synthetic.py) | battery-guard 合成 47/47，阈值占位待标定，变异实测能失败 |
| [thp-decoder-synthetic.py](scripts/thp-decoder-synthetic.py) | THP 解码合成 34/34，帧格式仍为第三方线索配置非定版 |
| [test-touch-events-synthetic.py](scripts/test-touch-events-synthetic.py) | 触摸事件合成 43/43，MT slot/track 纪律，变异实测能失败 |
| [check-authorized-keys.py](scripts/check-authorized-keys.py) | authorized_keys 纯解析检查 43/43，源文件本身未创建 |
| [check-turnip-id.py](scripts/check-turnip-id.py) | Turnip id 复核脚本：自测 10/10，pin 版 Mesa 须复跑 |
| [probe-evidence-pack.py](scripts/probe-evidence-pack.py) | 探针证据包 init/pack/verify，合成 13/13，敏感名/符号链接 fail-closed |
| [calibration-fit.py](scripts/calibration-fit.py) | 校准拟合工具实现（BZ 设计落地，只产提案 JSON+残差报告，不写守护配置） |
| [check-hashtree-super.py](scripts/check-hashtree-super.py) | super hashtree 复算检查器（CJ 设计实现，sparse 流式读、不物化分区镜像） |
| [parse-dtbo-sensors.py](scripts/parse-dtbo-sensors.py) | dtbo 传感器/haptics/NFC/指纹离线解析 |
| [parse-dtbo-audio-charging.py](scripts/parse-dtbo-audio-charging.py) | dtbo 音频/充电离线解析 |
| [inventory-vendor-odm-audio.py](scripts/inventory-vendor-odm-audio.py) | vendor/odm 音频清单工具（供给 manifest 未落盘，闭包未满足） |
| [sparse-lp-extract.py](scripts/sparse-lp-extract.py) | sparse/LP 提取工具（主机侧离线，专有镜像不打包分发） |
| [0001-disable-mu-nasm-nuget-extdep.patch](patches/0001-disable-mu-nasm-nuget-extdep.patch)、[0002-bootshim-text-offset-image-size.patch](patches/0002-bootshim-text-offset-image-size.patch)、[0003-onyx-toml-kernel-compression-none.patch](patches/0003-onyx-toml-kernel-compression-none.patch)、[0004-sec-arg0-pipeline.patch](patches/0004-sec-arg0-pipeline.patch)、[0005-sec-onyx-handoff-guard.patch](patches/0005-sec-onyx-handoff-guard.patch)、[0006-onyxdtpublishdxe-integration.patch](patches/0006-onyxdtpublishdxe-integration.patch)、[0007-sec-producer-hob-applied.patch](patches/0007-sec-producer-hob-applied.patch) | 本地补丁 0001–0007 独立保存（0004/0005 锚点草案 DO NOT APPLY，0007 真实 diff；产物 UNVERIFIED 禁止刷写） |

### V3 补收期间新落盘（DA 追加）

| 文件 | 一句话 |
|---|---|
| [MESA_PIN_2026-12-24.md](docs/nixos/MESA_PIN_2026-12-24.md) | nixpkgs pin Mesa 版本侦察（源码依据，未求值未构建，L0 GPU OUT 不变） |
| [OTA_PAYLOAD_2026-12-24.md](docs/recovery/OTA_PAYLOAD_2026-12-24.md) | OTA payload 写入集离线解析设计（设计 only，L-006 未关闭、PL-04 未满足） |
| [scan-probe-media.py](scripts/scan-probe-media.py) | 探针介质清单/禁止组合扫描/前后 diff（主机侧只读，不写介质） |
| [STAGING_LOGIN_2026-12-24.md](docs/nixos/STAGING_LOGIN_2026-12-24.md) | staging 登录专题（DA 补收时新落盘，细节以原文为准） |

### 研究包指针同步（DY 追加，2026-12-24）

- **研究包（现行指针，取代上方 V3 段 10,815,889 B 旧值）**：
  `onyx-linux-research-2026-12-24.tar.gz` 10,965,410 B、265 条目，
  SHA256 `dced20bca5ed6c0df733b5bff0870443c476e6f0cb9f58c761f468cbcbaf3daa`（DO 快照 2026-12-24 11:56:31 Asia/Shanghai，
  DY 复算一致；上一包 CK 245 条目原件保留于
  `backups/2026-12-24-parallel-ck/`）。同卷 ≠ 异地，不满足异地
  门禁；专有 `firmware/` 不进包；快照后并行新文件未必全含。
  上方/CHANGELOG 旧哈希为历史时点，不覆盖。

### V4 索引补收（EM 追加，2026-12-24 约 12:04 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> EM 盘点时点范围内 215 个文件中有 42 个未被本索引提及，
> 另 staging-login 的 README 因同名泛提及单列，下表逐项补收
> （含本索引自指一行）。并行线仍在落盘，时点后新文件不在
> 本节覆盖宣称内，留下一轮补收。静态/合成/设计证据不升级
> 为构建/启动/KMI/恢复/真机验证；探针 NO-GO、产物
> UNVERIFIED 禁止刷写不变。研究包指针仍以上方 DY 段为
> 登记口径，本节不登记新包哈希。

#### 汇报 / 审计 / CI（V4 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V4_2026-12-24.md](docs/BRIEFING_V4_2026-12-24.md) | 一页简报 V4（12:02 口径，承接 V3） |
| [STAGE_REPORT_V4_2026-12-24.md](docs/STAGE_REPORT_V4_2026-12-24.md) | 阶段报告 V4（12:03 口径，V3 后增量 + 官改说明，未跨之门重申） |
| [CONSISTENCY_V4_2026-12-24.md](docs/audit/CONSISTENCY_V4_2026-12-24.md) | 一致性审计 V4（V3 集成批后 + 官改口径，回归/哈希引用带时点） |
| [EVIDENCE_HASH_CHECK.md](docs/ci/EVIDENCE_HASH_CHECK.md) | 证据哈希检查入口说明（AI，SKIP-LARGE 不折入 PASS） |
| [RESEARCH_INDEX.md](RESEARCH_INDEX.md) | 本索引（自指行，历史段落不回改、只追加） |

#### 证据 / 启动链区段（V4 补收；采集未授权未执行）

| 文件 | 一句话 |
|---|---|
| [BOOT_CHAIN_HASH_COMPARE_2026-12-24.md](docs/evidence/BOOT_CHAIN_HASH_COMPARE_2026-12-24.md) | 整分区哈希 vs 官方镜像不等但对尾部残留敏感，不能判改动，U1 未证 |
| [BOOT_HASH_COLLECT_2026-12-24.md](docs/evidence/BOOT_HASH_COLLECT_2026-12-24.md) | 区段哈希采集清单设计（DQ，Tier 1 最小集 + 四区段 + 块图，设计 only） |
| [BOOT_SEGMENT_FREEZE_2026-12-24.md](docs/evidence/BOOT_SEGMENT_FREEZE_2026-12-24.md) | 样本区段冻结表说明（DX，只登记哈希/元数据，不产生采集授权） |
| [boot-segment-freeze-2026-12-24.tsv](docs/evidence/boot-segment-freeze-2026-12-24.tsv) | 区段冻结表数据（42 行） |
| [boot-chunk-map-freeze-2026-12-24.tsv](docs/evidence/boot-chunk-map-freeze-2026-12-24.tsv) | 1 MiB 块图冻结数据（348 行，与区段哈希不可互替） |
| [boot-segment-params-2026-12-24.json](docs/evidence/boot-segment-params-2026-12-24.json) | 区段参数 JSON（盐来源逐分区登记，工具须运行时重解析全值） |

#### 硬件补扫（V4 补收；离线样本，U1 未证）

| 文件 | 一句话 |
|---|---|
| [BATTERY_GUARD_THRESHOLDS_2026-12-24.md](docs/hardware/BATTERY_GUARD_THRESHOLDS_2026-12-24.md) | battery-guard 阈值登记（EH，数值未改、标定仍待实测） |
| [RESERVED_DTBO_2026-12-24.md](docs/hardware/RESERVED_DTBO_2026-12-24.md) | dtbo reserved-memory 补扫（CY，关闭 BF 的 dtbo 全 fragment 缺口） |
| [THERMAL_DTBO_2026-12-24.md](docs/hardware/THERMAL_DTBO_2026-12-24.md) | dtbo 板级热区补解析（CV，补 AP 的 dtbo 热区全表） |

#### 主线草案（V4 补收；未编译，节点多为 disabled/TODO）

| 文件 | 一句话 |
|---|---|
| [sm8735.dtsi](docs/kernel/mainline/sm8735.dtsi) | SM8735 SoC 骨架草案（THEORY/UNVERIFIED） |
| [xiaomi-onyx.dts](docs/kernel/mainline/xiaomi-onyx.dts) | onyx 板级骨架草案（THEORY/UNVERIFIED，未被定版引用） |

#### NixOS / desktop / staging（V4 补收；设计/合成，未求值未构建）

| 文件 | 一句话 |
|---|---|
| [DESKTOP_HOST_2026-12-24.md](docs/nixos/DESKTOP_HOST_2026-12-24.md) | onyx-desktop 独立 host D0–D3 分档设计（DU，minimal 零图形闭包） |
| [DROPBEAR_SMOKE_2026-12-24.md](docs/nixos/DROPBEAR_SMOKE_2026-12-24.md) | dropbear 版本冒烟准备 T5（EK，准备/设计 only，未下载未冒烟） |
| [INPUT_SCALE_2026-12-24.md](docs/nixos/INPUT_SCALE_2026-12-24.md) | 中文输入与缩放决策材料（EA，缩放 2 冻结、Fcitx5+Rime 推荐待实测） |
| [MESA_OVERLAY_LANDING_2026-12-24.md](docs/nixos/MESA_OVERLAY_LANDING_2026-12-24.md) | Mesa overlay 落地契约（DP，一补丁零选项差集，M0 决策未定不物化） |
| [STAGING_TEMPLATE_2026-12-24.md](docs/nixos/STAGING_TEMPLATE_2026-12-24.md) | staging 登录模板三件套设计（DL，模板+MANIFEST+materializer） |
| [STAGING_T3_E2E_2026-12-24.md](docs/nixos/STAGING_T3_E2E_2026-12-24.md) | staging T3 合成端到端（EE，临时钥/合成 initrd，真实钥未注入） |
| [onyx-stage1-init.sh](nixos/stage1/onyx-stage1-init.sh)、[onyx-usb-gadget.sh](nixos/stage1/onyx-usb-gadget.sh) | stage1 init / USB gadget 脚本草案（UNVERIFIED，未上机） |
| [staging-login/README.md](nixos/stage1/staging-login/README.md)、[MANIFEST.tsv](nixos/stage1/staging-login/MANIFEST.tsv)、[.gitattributes](nixos/stage1/staging-login/.gitattributes)、[etc/passwd](nixos/stage1/staging-login/etc/passwd)、[etc/group](nixos/stage1/staging-login/etc/group)、[etc/shells](nixos/stage1/staging-login/etc/shells) | staging 登录模板 T1 入仓六文件（DS，模式契约在 MANIFEST，无钥/shadow） |

#### 恢复 / OTA（V4 补收）

| 文件 | 一句话 |
|---|---|
| [HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md) | hashtree 真实六分区执行准备（DZ，执行门 E-1..E-5，禁止降级开关） |
| [fastboot-image-stems-os3.0.303.0-wolcnxm.txt](docs/recovery/ota-reference/fastboot-image-stems-os3.0.303.0-wolcnxm.txt) | OTA 对照参考名单：Fastboot 镜像词干（98 行） |
| [super-logical-os3.0.303.0-wolcnxm.txt](docs/recovery/ota-reference/super-logical-os3.0.303.0-wolcnxm.txt) | OTA 对照参考名单：super 逻辑分区（8 行） |
| [vbmeta-chain-os3.0.303.0-wolcnxm.txt](docs/recovery/ota-reference/vbmeta-chain-os3.0.303.0-wolcnxm.txt) | OTA 对照参考名单：vbmeta 链分区（15 行） |

#### 脚本 / 补丁草案（V4 补收；合成/静态证据）

| 文件 | 一句话 |
|---|---|
| [boot-segment-freeze.py](scripts/boot-segment-freeze.py) | 启动链样本区段/块图冻结生成（DX，主机侧只读样本） |
| [check-mdt-segments.py](scripts/check-mdt-segments.py) | mdt 分段对账检查器（BX，自测 22/22，真实供给对账待 manifest） |
| [materialize-staging-login.py](scripts/materialize-staging-login.py) | staging 登录物化器（DW，自测 26/26，预检全过才写、不静默 chmod） |
| [parse-dtbo-reserved.py](scripts/parse-dtbo-reserved.py) | dtbo reserved-memory 离线解析（CY） |
| [parse-dtbo-thermal.py](scripts/parse-dtbo-thermal.py) | dtbo 板级热区离线解析（CV） |
| [parse-ota-payload.py](scripts/parse-ota-payload.py) | OTA payload 写入集解析器（DI，自测 22/22，无真实样本解析） |
| [scan-image-prohibited.py](scripts/scan-image-prohibited.py) | 镜像禁止项扫描（BN，自测 11/11，压缩镜像无标记非模块缺席证明） |
| [thp-frame-replay.py](scripts/thp-frame-replay.py) | THP 帧录制回放工具（BW，自测 24/24，合成/恢复帧禁校准） |
| [mesa-825-backport.md](patches-draft/mesa-825-backport.md) | Mesa 825 条目回移补丁草案（DH，未应用未构建，checker 试打 9/0） |

#### V4 补收期间新落盘（EM 追加）

| 文件 | 一句话 |
|---|---|
| [DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md) | 决策队列一页版（ER，12:03 口径，不授权任何设备动作） |
| [DROPBEAR_BUILD_2026-12-24.md](docs/nixos/DROPBEAR_BUILD_2026-12-24.md) | dropbear 源码自建评估（EQ，评估/设计 only，未下载未编译） |

### 研究包指针同步（ES 追加，2026-12-24）

- **研究包（现行指针，取代上方 DY 段 DO/V4 旧值）**：
  `onyx-linux-research-2026-12-24.tar.gz` 11,069,813 B、292 条目，
  SHA256 `e29ec4df674621f0fbae8d04302602780d1d38c59d93ddb67d1429a9cd833554`（EL 快照 2026-12-24 12:02:56 Asia/Shanghai，
  ES 复算一致；上一包 DO/V4 265 条目原件保留于
  `backups/2026-12-24-parallel-do/`）。同卷 ≠ 异地，不满足异地
  门禁；专有 `firmware/` 不进包；快照后并行新文件未必全含。
  上方/CHANGELOG 旧哈希为历史时点，不覆盖。

### 研究包指针同步（FF 追加，2026-12-24）

- **研究包（现行指针，取代上方 ES 段 EL/V5 旧值）**：
  `onyx-linux-research-2026-12-24.tar.gz` 11,138,127 B、299 条目，
  SHA256 `3658d883…8100`（FG 快照 2026-12-24 12:07:03
  Asia/Shanghai，FF 复算大小/哈希/条目数一致，解包校验
  299/299 OK 见 `backups/2026-12-24-parallel-fg/`；上一包
  EL/V5 292 条目原件保留于 `backups/2026-12-24-parallel-el/`）。
  同卷 ≠ 异地，不满足异地门禁；专有 `firmware/` 不进包；
  快照后并行新文件未必全含。上方旧哈希为历史时点，不覆盖。

### 研究包指针同步复核（FL 追加，2026-12-24）

- **研究包（现行指针维持上方 FF 段 FG/V6 值，FL 复核）**：
  `onyx-linux-research-2026-12-24.tar.gz` 11,138,127 B、299 条目，
  SHA256 前缀 `3658d883…8100`（FG 快照 2026-12-24 12:07:03
  Asia/Shanghai，FL 复算大小/哈希/条目数一致、与备份副本
  `cmp` 逐字节一致，解包校验 299/299 OK 见
  `backups/2026-12-24-parallel-fg/`；上一包 EL/V5 292 条目
  原件保留于 `backups/2026-12-24-parallel-el/`）。同卷 ≠ 异地，
  不满足异地门禁；专有 `firmware/` 不进包；快照后并行
  新文件未必全含。上方旧哈希为历史时点，不覆盖。

### V5 索引补收（FM 追加，2026-12-24 约 12:10 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> FM 盘点时点范围内 223 个文件中有 6 个未被本索引提及，
> 另 `docs/recovery/ota-reference/README.md` 因同名泛提及单列
> 路径行，下表逐项补收。并行线仍在落盘，时点后新文件不在
> 本节覆盖宣称内，留下一轮补收。静态/合成/设计证据不升级
> 为构建/启动/KMI/恢复/真机验证；探针 NO-GO、产物
> UNVERIFIED 禁止刷写不变。研究包指针仍以上方 FF/FL 段
> FG/V6 值为登记口径，本节不登记新包哈希。

#### 汇报 / 审计 / 决策材料（V5 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V5_2026-12-24.md](docs/BRIEFING_V5_2026-12-24.md) | 一页简报 V5（FJ，12:07 口径，承接 V4；计数带时点） |
| [STAGE_REPORT_V5_2026-12-24.md](docs/STAGE_REPORT_V5_2026-12-24.md) | 阶段报告 V5（FI，12:07 口径，V4 后增量 + 未跨之门重申） |
| [CONSISTENCY_V5_2026-12-24.md](docs/audit/CONSISTENCY_V5_2026-12-24.md) | 一致性审计 V5（FE，V5-01..08，核心路线无新冲突、登记漂移结构性复发） |
| [USER_REPLY_TEMPLATES_2026-12-24.md](docs/USER_REPLY_TEMPLATES_2026-12-24.md) | 用户回复模板（EW，决策队列最小回复形态，报选项不连带设备授权） |

#### 硬件供给清单（V5 补收；离线样本，U1 未证）

| 文件 | 一句话 |
|---|---|
| [VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md) | vendor/odm 音频离线清单（W，370 行清单、odm Fluence 双套 ACDB、AW+SIA 同路径协同；全量供给 manifest 仍缺、R-070 未闭包，专有内容不打包不分发） |

#### 同名泛提及单列（V5 补收）

| 文件 | 一句话 |
|---|---|
| [ota-reference/README.md](docs/recovery/ota-reference/README.md) | OTA payload 参考名单口径/溯源登记（DR，三份名单派生与读法；名单备齐不关闭 L-006、PL-04 未满足） |

#### V5 补收期间新落盘（FM 追加）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V6_2026-12-24.md](docs/BRIEFING_V6_2026-12-24.md) | 一页简报 V6（FW，12:09 口径，承接 V5；回归 80/0/9 实测带时点） |

#### V5 补收复核期间新落盘（FM 补记）

| 文件 | 一句话 |
|---|---|
| [STAGE_REPORT_V6_2026-12-24.md](docs/STAGE_REPORT_V6_2026-12-24.md) | 阶段报告 V6（FV，12:10 口径，承接 V5；未跨之门重申） |

| [DROPBEAR_EQ1_2026-12-24.md](docs/nixos/DROPBEAR_EQ1_2026-12-24.md) | dropbear 自建执行批 EQ-1（EX，取源双验 + 路线 B 首建关闭；T5 待 EQ-2/EQ-3，上限 SMOKE_LOGIC_ONLY） |

### 研究包指针同步（GA 追加，2026-12-24 约 12:10 Asia/Shanghai）

- **研究包（现行指针取代上方 FF/FL 段 FG/V6 值，GA 同步）**：
  `onyx-linux-research-2026-12-24.tar.gz` 11,166,359 B、304 条目，
  SHA256 前缀 `be2f9a7f…2965`（FT 快照 2026-12-24 12:10:04
  Asia/Shanghai，FG/V6 299 条目 +5/-0，解包校验 304/304 OK，
  GA 复算大小/条目/哈希一致、与 `backups/2026-12-24-parallel-ft/`
  副本 `cmp` 逐字节一致；上一包 FG/V6 299 条目原件保留于
  `backups/2026-12-24-parallel-fg/`）。同卷 ≠ 异地，不满足
  异地门禁；专有 `firmware/` 不进包；快照后并行新文件未必
  全含。上方旧哈希为历史时点，不覆盖。驱动矩阵登记同步
  （FS §9 后 `5e71e955…`）见 EVIDENCE_INDEX GA 节。

### 研究包指针复核（GC 追加，2026-12-24 约 12:11 Asia/Shanghai）

- **研究包（现行指针承 GA 同步段 FT/V7 值，GC 复核）**：
  `onyx-linux-research-2026-12-24.tar.gz` 11,166,359 B、304 条目，
  SHA256 前缀 `be2f9a7f…2965`（FT 快照 2026-12-24 12:10:04
  Asia/Shanghai，FG/V6 299 条目 +5/-0，解包校验 304/304 OK，
  GC 复算大小/条目/哈希一致、与 `backups/2026-12-24-parallel-ft/`
  副本 `cmp` 逐字节一致；上一包 FG/V6 299 条目原件保留于
  `backups/2026-12-24-parallel-fg/`）。同期 GA 已同步
  EVIDENCE_INDEX 登记行与本指针，GC 未竞写、仅复核登记。
  同卷 ≠ 异地，不满足异地门禁；专有 `firmware/` 不进包；
  快照后并行新文件未必全含。上方旧哈希为历史时点，不覆盖。

### V6 索引补收（FY 追加，2026-12-24 约 12:12 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> FY 盘点时点范围内 227 个文件中有 2 个未被本索引提及，
> 下表逐项补收；BRIEFING_V6、STAGE_REPORT_V6 与
> DROPBEAR_EQ1 已由 FM 同批补收，不重复登记。盘点中一度
> 出现的 `.ge-build-append.md`/`.ge-recovery-append.md`
> 为并行线临时草稿、复核时已被其属主删除，不入索引。
> 并行线仍在落盘，时点后新文件不在本节覆盖宣称内，留
> 下一轮补收。静态/合成/设计证据不升级为构建/启动/
> KMI/恢复/真机验证；探针 NO-GO、产物 UNVERIFIED
> 禁止刷写不变。研究包指针仍以上方 GA/GC 段 FT/V7 值为
> 登记口径，本节不登记新包哈希。

#### 汇报 / 审计材料（V6 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V7_2026-12-24.md](docs/BRIEFING_V7_2026-12-24.md) | 一页简报 V7（GG，12:12 口径，承接 V6；dropbear EQ-1 关闭、一致性 V6 无新冲突，计数带时点） |
| [CONSISTENCY_V6_2026-12-24.md](docs/audit/CONSISTENCY_V6_2026-12-24.md) | 一致性审计 V6（约 12:10–12:11 口径，核心路线无新冲突、登记漂移量级放大、关键路径仍无结果） |

#### V6 补收期间新落盘（FY 追加）

| 文件 | 一句话 |
|---|---|
| [STAGE_REPORT_V7_2026-12-24.md](docs/STAGE_REPORT_V7_2026-12-24.md) | 阶段报告 V7（承接 V6；未跨之门重申，计数带时点） |

### 研究包指针同步（GM 追加，2026-12-24 约 12:12 Asia/Shanghai）

- **研究包（现行指针取代上方 GA/GC 段 FT/V7 值，GM 同步）**：
  `onyx-linux-research-2026-12-24.tar.gz` 11,184,943 B、308 条目，
  SHA256 前缀 `9c8e914f…98d3`（GH 快照 2026-12-24 12:12:06
  Asia/Shanghai，FT/V7 304 条目 +4/-0，解包校验 308/308 OK，
  GM 复算大小/条目/哈希一致、与 `backups/2026-12-24-parallel-gh/`
  副本 `cmp` 逐字节一致；上一包 FT/V7 304 条目原件保留于
  `backups/2026-12-24-parallel-ft/`）。同卷 ≠ 异地，不满足
  异地门禁；专有 `firmware/` 不进包；快照后并行新文件未必
  全含。上方旧哈希为历史时点，不覆盖。


### 研究包指针复核（GN 追加，2026-12-24 约 12:13 Asia/Shanghai）

- **研究包（现行指针承 GM 同步段 GH/V8 值，GN 复核）**：
  `onyx-linux-research-2026-12-24.tar.gz` 11,184,943 B、308 条目，
  SHA256 前缀 `9c8e914f…98d3`（GH 快照 2026-12-24 12:12:06
  Asia/Shanghai，FT/V7 304 条目 +4/-0，解包校验 308/308 OK，
  GN 复算大小/条目/哈希一致、与 `backups/2026-12-24-parallel-gh/`
  副本 `cmp` 逐字节一致；上一包 FT/V7 304 条目原件保留于
  `backups/2026-12-24-parallel-ft/`）。同期 GM 已同步
  EVIDENCE_INDEX 登记行与本指针，GN 未竞写研究包登记行、
  仅复核登记（GN 另同步驱动矩阵登记行至 GJ §10 后哈希）。
  同卷 ≠ 异地，不满足异地门禁；专有 `firmware/` 不进包；
  快照后并行新文件未必全含。上方旧哈希为历史时点，不覆盖。

### V7 索引补收（GL 追加，2026-12-24 约 12:13 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM/FY（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> GL 盘点时点范围内 228 个文件中有 1 个未被本索引提及，
> 下表逐项补收；BRIEFING_V7、CONSISTENCY_V6 与
> STAGE_REPORT_V7 已由 FY 同批补收，不重复登记。并行线仍
> 在落盘，时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/设计证据不升级为构建/启动/KMI/恢复/真机
> 验证；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。
> 研究包指针仍以上方 GM/GN 段 GH/V8 值为登记口径，
> 本节不登记新包哈希。

#### 审计材料（V7 补收）

| 文件 | 一句话 |
|---|---|
| [CONSISTENCY_V7_2026-12-24.md](docs/audit/CONSISTENCY_V7_2026-12-24.md) | 一致性审计 V7（约 12:12–12:13 口径，核心路线无新冲突、dropbear EQ-1 实质推进、登记漂移结构性复发、关键路径仍无结果） |

### 研究包现行指针（GY 追加，2026-12-24 约 12:14 Asia/Shanghai）

> 主机侧 append-only：GY 同步 EVIDENCE_INDEX 驱动矩阵行、
> 研究包行与哈希绑定行，本节登记现行指针；历史正文未改写，
> 上方旧哈希为历史时点。未碰设备，探针 NO-GO 不变。

- 现行研究包 GS/V9：`onyx-linux-research-2026-12-24.tar.gz`
  11,214,391 B / 312 条目，SHA256 前缀 `cb676176…4157`
  （GS 快照 2026-12-24 12:13:57 Asia/Shanghai，GH/V8
  308 条目 +4/-0，解包校验 312/312 OK，GY 复算大小/
  条目/哈希一致、与 `backups/2026-12-24-parallel-gs/`
  副本 `cmp` 逐字节一致；上一包 GH/V8 原件保留于
  `backups/2026-12-24-parallel-gh/`）。GY 开工证据哈希
  53 PASS / 2 FAIL / 1 SKIP（驱动矩阵 GV §11 追加与
  研究包 GS 重打包两处登记漂移），同步后复跑结果以
  GY 汇报实测为准，R-072 不关闭、引用须带时点。
  同卷 ≠ 异地，不满足异地门禁；专有 `firmware/` 不进包；
  快照后并行新文件未必全含。候选目录仍空不宣称 KMI、
  供给 manifest 仍缺、hashtree 仍 2/8，包内 artifacts
  UNVERIFIED 禁止刷写。

### V8 索引补收（GX 追加，2026-12-24 约 12:15 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM/FY/GL（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> GX 盘点时点范围内 232 个文件中有 3 个未被本索引提及，
> 下表逐项补收；CONSISTENCY_V7 已由 GL 同批补收，不重复
> 登记。并行线仍在落盘，时点后新文件不在本节覆盖宣称
> 内，留下一轮补收。静态/合成/逻辑冒烟证据不升级为
> 构建/启动/KMI/恢复/真机验证；探针 NO-GO、产物
> UNVERIFIED 禁止刷写不变。研究包指针仍以上方 GY 段
> GS/V9 值为登记口径，本节不登记新包哈希。

#### 汇报材料（V8 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V8_2026-12-24.md](docs/BRIEFING_V8_2026-12-24.md) | 一页简报 V8（GU，12:13 口径，承接 V7；一致性 V7 无新冲突，计数带时点） |
| [STAGE_REPORT_V8_2026-12-24.md](docs/STAGE_REPORT_V8_2026-12-24.md) | 阶段报告 V8（GT，汇总至 12:13；三道未跨之门重申，关键路径无结果与登记层进展分开陈述） |

#### NixOS / dropbear（V8 补收）

| 文件 | 一句话 |
|---|---|
| [DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md) | dropbear EQ-2/EQ-3 逻辑冒烟（GB，仓外 x86_64；SMK-01..09、11、12 过、SMK-10 BLOCKED，判定 SMOKE_LOGIC_ONLY，不是 SMOKE_PASS_T5，pin aarch64/T5 未关闭） |

### 研究包现行指针复核（HA 追加，2026-12-24 约 12:15 Asia/Shanghai）

> 主机侧 append-only 复核：同期 GY 已同步 EVIDENCE_INDEX
> 驱动矩阵行、研究包行与哈希绑定行并登记现行指针，本节
> 独立复核；历史正文未改写。未碰设备，探针 NO-GO 不变。

- 现行研究包 GS/V9：`onyx-linux-research-2026-12-24.tar.gz`
  11,214,391 B / 312 条目，SHA256 前缀 `cb676176…4157`
  （GS 快照 2026-12-24 12:13:57 Asia/Shanghai，GH/V8
  308 条目 +4/-0，解包校验 312/312 OK，HA 复算大小/
  条目/哈希一致、与 `backups/2026-12-24-parallel-gs/`
  副本 `cmp` 逐字节一致；上一包 GH/V8 原件保留于
  `backups/2026-12-24-parallel-gh/`）。HA 追加前证据哈希
  55 PASS / 0 FAIL / 1 SKIP（SKIP-LARGE 未复算、不折入
  PASS），R-072 不关闭、引用须带时点。同卷 ≠ 异地，
  不满足异地门禁；专有 `firmware/` 不进包；快照后并行
  新文件未必全含。候选目录仍空不宣称 KMI、供给 manifest
  仍缺、hashtree 仍 2/8，包内 artifacts UNVERIFIED
  禁止刷写。

### V9 索引补收（HI 追加，2026-12-24 约 12:16 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM/FY/GL/GX（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> HI 盘点时点范围内 235 个文件中有 3 个未被本索引提及，
> 下表逐项补收；BRIEFING_V8、STAGE_REPORT_V8 与
> DROPBEAR_EQ23 已由 GX 同批补收，不重复登记。并行线仍
> 在落盘，时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/逻辑冒烟证据不升级为构建/启动/KMI/恢复/真机
> 验证；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。
> 研究包指针仍以上方 GY/HA 段 GS/V9 值为登记口径，
> 本节不登记新包哈希。

#### 汇报材料（V9 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V9_2026-12-24.md](docs/BRIEFING_V9_2026-12-24.md) | 一页简报 V9（HF，78 行，12:15 口径，承接 V8；dropbear EQ-2/EQ-3 关闭至 SMOKE_LOGIC_ONLY、回归再实跑 80/0/9、研究包 312 条目，计数带时点） |
| [STAGE_REPORT_V9_2026-12-24.md](docs/STAGE_REPORT_V9_2026-12-24.md) | 阶段报告 V9（HE，160 行，汇总至 12:15；三道未跨之门重申，V8 后实质增量为 dropbear 逻辑冒烟，关键路径无结果与登记层进展分开陈述） |

#### 审计材料（V9 补收）

| 文件 | 一句话 |
|---|---|
| [CONSISTENCY_V8_2026-12-24.md](docs/audit/CONSISTENCY_V8_2026-12-24.md) | 一致性审计 V8（HC，65 行，约 12:14–12:15 口径，核心路线无新冲突、dropbear 实质推进、登记漂移同步窗口关闭但结构未关闭、关键路径仍无结果） |

### 研究包 V10 现行指针（HP 追加，2026-12-24 约 12:17 Asia/Shanghai）

- 现行研究包 HG/V10：`onyx-linux-research-2026-12-24.tar.gz`
  11,176,820 B / 316 条目，SHA256 前缀 `d59e4ca9…cd20`
  （HG 快照 2026-12-24 12:16:13 Asia/Shanghai，GS/V9
  312 条目 +4/-0，新增简报 V9、阶段报告 V9、一致性 V8、
  dropbear EQ23，解包校验 316/316 OK，HP 复算大小/
  条目/哈希一致、与 `backups/2026-12-24-parallel-hg/`
  副本 `cmp` 逐字节一致；上一包 GS/V9 原件保留于
  `backups/2026-12-24-parallel-gs/`）。HP 开工证据哈希
  53 PASS / 2 FAIL / 1 SKIP（驱动矩阵与研究包登记漂移），
  同步后收尾结果以 HP 汇报实测为准；R-072 不关闭、
  引用须带时点。同卷 ≠ 异地，不满足异地门禁；专有
  `firmware/` 不进包；快照后并行新文件未必全含。
  候选目录仍空不宣称 KMI、供给 manifest 仍缺、
  hashtree 仍 2/8，包内 artifacts UNVERIFIED
  禁止刷写，探针 NO-GO 不变。

### 证据漂移同步 V9 复核（HK 追加，2026-12-24 约 12:16–12:17 Asia/Shanghai）

> 主机侧 append-only 复核：同期 HP 已同步 EVIDENCE_INDEX
> 驱动矩阵行、研究包行与哈希绑定行并登记 V10 现行
> 指针，HK 未竞写登记行；历史正文未改写。未碰设备，
> 探针 NO-GO 不变。

- HK 开工证据哈希 54 PASS / 1 FAIL / 1 SKIP（驱动
  矩阵 HB §12 追加漂移），并行 HJ §13/HG V10 落盘后
  53/2/1，HP 先行同步后 HK 于 12:17:26 Asia/Shanghai
  复跑 **55 PASS / 0 FAIL / 1 SKIP**（SKIP-LARGE
  未复算不折入 PASS）。现行研究包 HG/V10
  11,176,820 B / 316 条目、SHA256 前缀 `d59e4ca9…cd20`，
  HK 复算一致、与备份副本 `cmp` 逐字节一致；
  [DRIVER_MATRIX.md](DRIVER_MATRIX.md) 登记哈希
  `3e48f2e1…` 复算一致。R-072 不关闭、引用须带
  时点；同卷 ≠ 异地，专有 `firmware/` 不进包，
  快照后并行新文件未必全含。候选目录仍空不宣称
  KMI、供给 manifest 仍缺、hashtree 仍 2/8，产物
  UNVERIFIED 禁止刷写。

### V10 索引补收（HS 追加，2026-12-24 约 12:18 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM/FY/GL/GX/HI（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> HS 盘点时点范围内 239 个文件中有 4 个未被本索引提及，
> 下表逐项补收；BRIEFING_V9、STAGE_REPORT_V9 与
> CONSISTENCY_V8 已由 HI 同批补收，不重复登记。并行线仍
> 在落盘，时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/逻辑冒烟证据不升级为构建/启动/KMI/恢复/真机
> 验证；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。
> 研究包指针仍以上方 HP/HK 段 HG/V10 值为登记口径，
> 本节不登记新包哈希。

#### 汇报材料（V10 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V10_2026-12-24.md](docs/BRIEFING_V10_2026-12-24.md) | 一页简报 V10（HQ，81 行，12:17 口径，承接 V9；V9 后无实质增量、三道门未跨、关键路径仍无结果，计数带时点） |
| [STAGE_REPORT_V10_2026-12-24.md](docs/STAGE_REPORT_V10_2026-12-24.md) | 阶段报告 V10（HO，167 行，汇总至 12:17；三道未跨之门重申，增量为看板回填/索引补收/研究包再滚动，关键路径无结果与登记层进展分开陈述） |

#### 审计材料（V10 补收）

| 文件 | 一句话 |
|---|---|
| [CONSISTENCY_V9_2026-12-24.md](docs/audit/CONSISTENCY_V9_2026-12-24.md) | 一致性审计 V9（HM，65 行，约 12:16–12:17 口径，核心路线无新冲突、登记漂移同步窗口后当场复发、关键路径仍无结果） |

#### 工具脚本（V10 补收）

| 文件 | 一句话 |
|---|---|
| [inventory-vendor-odm-full.py](scripts/inventory-vendor-odm-full.py) | vendor/odm 全量供给清单生成脚本（108 行，主机侧只读遍历已解包 vendor_a/odm_a 树、按 VENDOR_SUPPLY §4 schema 输出 TSV/JSON，仅记路径/大小/哈希不抄专有内容；脚本落盘不等于全量 manifest 已生成，供给闭包 R-070 仍以 manifest 实物为准） |

### V11 索引补收（IB 追加，2026-12-24 约 12:19 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM/FY/GL/GX/HI/HS（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> IB 盘点时点范围内 243 个文件中有 4 个未被本索引提及，
> 下表逐项补收；BRIEFING_V10、STAGE_REPORT_V10、
> CONSISTENCY_V9 与 inventory 脚本已由 HS 同批补收，不重复登记。并行线仍
> 在落盘，时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/逻辑冒烟证据不升级为构建/启动/KMI/恢复/真机
> 验证；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。
> 研究包指针仍以上方 HP/HK 段 HG/V10 值为登记口径，
> 本节不登记新包哈希。

#### 汇报材料（V11 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V11_2026-12-24.md](docs/BRIEFING_V11_2026-12-24.md) | 一页简报 V11（HZ，81 行，12:19 口径，承接 V10；V10 后唯一实质增量为全量 vendor/odm manifest 落盘、供给对账未做 R-070 不关闭，三道门未跨） |
| [STAGE_REPORT_V11_2026-12-24.md](docs/STAGE_REPORT_V11_2026-12-24.md) | 阶段报告 V11（HY，147 行，汇总至约 12:19；三道未跨之门重申，V10 后无实质增量口径，关键路径无结果与登记层进展分开陈述） |

#### 审计材料（V11 补收）

| 文件 | 一句话 |
|---|---|
| [CONSISTENCY_V10_2026-12-24.md](docs/audit/CONSISTENCY_V10_2026-12-24.md) | 一致性审计 V10（HW，65 行，约 12:18–12:19 口径，核心路线无新冲突、登记漂移同步后再次复发、关键路径仍无结果） |

#### 硬件/供给材料（V11 补收）

| 文件 | 一句话 |
|---|---|
| [VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md) | vendor/odm 全量供给 manifest 说明（GI，80 行；`firmware/vendor-odm-manifest.tsv` 6,196 行含表头已落盘、只记路径/大小/哈希，供给对账未做、R-070 不因落盘关闭，U1 未证） |

### 研究包 324 条目现行指针（IF 追加，2026-12-24 约 12:20 Asia/Shanghai）

- 现行研究包 HX：`onyx-linux-research-2026-12-24.tar.gz`
  11,248,506 B / 324 条目，SHA256 前缀 `468ad3e5…29e98`
  （HX 快照 2026-12-24 12:19:30 Asia/Shanghai，HG/V10
  316 条目 +8/-0，新增简报 V10/V11、阶段报告 V10/V11、
  一致性 V9/V10、vendor/odm manifest 文档、inventory
  脚本，解包校验 324/324 OK、原子改名落盘，IF 复算
  大小/条目/哈希一致、与 `backups/2026-12-24-parallel-hx/`
  副本 `cmp` 逐字节一致；上一包 HG/V10 原件保留于
  `backups/2026-12-24-parallel-hg/`）。IF 开工证据哈希
  52 PASS / 3 FAIL / 1 SKIP（驱动矩阵、CI 文档与研究包
  登记漂移），同步后收尾结果以 IF 汇报实测为准；
  R-072 不关闭、引用须带时点。同卷 ≠ 异地，不满足
  异地门禁；专有 `firmware/` 不进包（仅 5 元数据，
  manifest 本体未入包）；快照后并行新文件未必全含。
  候选目录仍空不宣称 KMI、manifest 已落盘但对账未做
  R-070 不关闭、hashtree 仍 2/8，包内 artifacts
  UNVERIFIED 禁止刷写，探针 NO-GO 不变。

### V12 索引补收（IK 追加，2026-12-24 约 12:21 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> IK 盘点时点范围内 246 个文件中有 3 个未被本索引提及，
> 下表逐项补收；BRIEFING_V11、STAGE_REPORT_V11、
> CONSISTENCY_V10 与 vendor/odm manifest 文档已由 IB 同批补收，不重复登记。并行线仍
> 在落盘，时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/逻辑冒烟证据不升级为构建/启动/KMI/恢复/真机
> 验证；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。
> 研究包指针仍以上方 IF 段 HX 324 条目值为登记口径，
> 本节不登记新包哈希。

#### 汇报材料（V12 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V12_2026-12-24.md](docs/BRIEFING_V12_2026-12-24.md) | 一页简报 V12（II，80 行，约 12:20 口径，承接 V11；全量 manifest 回填看板、369 token 求交未做 R-070 不关闭，研究包 HX 324 条目原子重打包，三道门未跨） |
| [STAGE_REPORT_V12_2026-12-24.md](docs/STAGE_REPORT_V12_2026-12-24.md) | 阶段报告 V12（IH，151 行，汇总至约 12:20；V11 后唯一实质增量为全量 vendor/odm manifest 落盘，候选目录仍空不预称 KMI，关键路径无结果与登记层进展分开陈述） |

#### 审计材料（V12 补收）

| 文件 | 一句话 |
|---|---|
| [CONSISTENCY_V11_2026-12-24.md](docs/audit/CONSISTENCY_V11_2026-12-24.md) | 一致性审计 V11（64 行，约 12:20–12:21 口径，核心路线无新冲突、供给清单缺失与重打包竞写实质关闭、登记漂移再次复发、关键路径其余无结果） |

### 研究包 329 条目现行指针（IY 追加，2026-12-24 约 12:23 Asia/Shanghai）

- 现行研究包 IO：`onyx-linux-research-2026-12-24.tar.gz`
  11,280,999 B / 329 条目，SHA256 前缀 `2940ef89…35f85`
  （IO 快照 2026-12-24 12:22:30 Asia/Shanghai，HX/V11
  324 条目 +5/-0，新增简报 V12、阶段报告 V12/V13、
  一致性 V11、intersect-firmware-manifest 脚本，解包
  校验 329/329 OK、原子改名落盘，IY 复算大小/条目/
  哈希一致、与 `backups/2026-12-24-parallel-io/` 副本
  `cmp` 逐字节一致；上一包 HX/V11 原件保留于
  `backups/2026-12-24-parallel-hx/`）。IY 开工证据哈希
  54 PASS / 1 FAIL / 1 SKIP（唯一 FAIL 为研究包登记
  漂移），同步后收尾结果以 IY 汇报实测为准；R-072
  不关闭、引用须带时点。同卷 ≠ 异地，不满足异地
  门禁；专有 `firmware/` 不进包（仅 5 元数据，
  manifest/对账表本体未入包）；快照后并行新文件未必
  全含。候选目录仍空不宣称 KMI、369 token 对账已完成
  但 R-070 不关闭、hashtree 仍 2/8，包内 artifacts
  UNVERIFIED 禁止刷写，探针 NO-GO 不变。

### V13 索引补收（IT 追加，2026-12-24 约 12:23 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> IT 盘点时点范围内 252 个文件中有 6 个未被本索引提及，
> 下表逐项补收；BRIEFING_V12、STAGE_REPORT_V12、
> CONSISTENCY_V11 已由 IK 同批补收，不重复登记。并行线仍
> 在落盘，时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/逻辑冒烟证据不升级为构建/启动/KMI/恢复/真机
> 验证；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。
> 研究包指针仍以上方 IY 段 IO 329 条目值为登记口径，
> 本节不登记新包哈希。

#### 汇报材料（V13 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V13_2026-12-24.md](docs/BRIEFING_V13_2026-12-24.md) | 一页简报 V13（IQ，80 行，约 12:22 口径，承接 V12；看板/路线/风险/构建回填、一致性 V11、索引补收 V12 与登记同步，369 token 对账结果当时未登记、R-070 不关闭，三道门未跨） |
| [STAGE_REPORT_V13_2026-12-24.md](docs/STAGE_REPORT_V13_2026-12-24.md) | 阶段报告 V13（IP，150 行，汇总至约 12:22；V12 后无实质增量，候选目录仍空不预称 KMI，关键路径无结果与登记层进展分开陈述） |
| [STAGE_REPORT_V14_2026-12-24.md](docs/STAGE_REPORT_V14_2026-12-24.md) | 阶段报告 V14（IX，164 行，汇总至约 12:23；V13 后一项实质增量为 369 token 需求×vendor/odm 供给对账完成、判定供给未闭包，R-070 仍不关闭，三道门未跨） |

#### 审计材料（V13 补收）

| 文件 | 一句话 |
|---|---|
| [CONSISTENCY_V12_2026-12-24.md](docs/audit/CONSISTENCY_V12_2026-12-24.md) | 一致性审计 V12（64 行，约 12:22 口径，核心路线无新冲突、登记漂移时点关闭而结构未关闭、候选/hashtree 关键路径仍无结果） |

#### 硬件/供给材料（V13 补收）

| 文件 | 一句话 |
|---|---|
| [FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md) | 固件需求×供给对账（IC，141 行；369 token × vendor/odm 全量 manifest 按 BO §5 分类、反向表落盘，判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，独立镜像成员清单未做、R-070 不关闭，`MISSING` 仅指 vendor/odm 内无同名） |
| [intersect-firmware-manifest.py](scripts/intersect-firmware-manifest.py) | 供给对账脚本（424 行，主机侧只读解析 FIRMWARE_CLOSURE §6 需求表对 manifest 求交、合成自测覆盖六类与坏输入拒绝；供给仅 vendor_a+odm_a，独立镜像未清单前 R-070 不关闭） |

### V14 索引补收（JD 追加，2026-12-24 约 12:24 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK/IT（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> JD 盘点时点（约 12:24 Asia/Shanghai）范围内 256 个文件中有 4 个未被本索引提及，
> 下表逐项补收；BRIEFING_V13、STAGE_REPORT_V13/V14、
> CONSISTENCY_V12、FIRMWARE_INTERSECTION 与 intersect 脚本已由 IT 同批补收，不重复登记。并行线仍
> 在落盘，时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/逻辑冒烟证据不升级为构建/启动/KMI/恢复/真机
> 验证；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。
> 研究包指针仍以上方 IY 段 IO 329 条目值为登记口径，
> 本节不登记新包哈希。

#### 汇报材料（V14 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V14_2026-12-24.md](docs/BRIEFING_V14_2026-12-24.md) | 一页简报 V14（JA，83 行，约 12:23 口径，承接 V13；369 token 供给对账完成但独立镜像清单未做、R-070 不关闭，三道门未跨） |
| [BRIEFING_V15_2026-12-24.md](docs/BRIEFING_V15_2026-12-24.md) | 一页简报 V15（JG，77 行，约 12:24 口径，承接 V14；V14 后无实质增量、无门禁跨越，增量均为对账回填等登记层工作） |
| [STAGE_REPORT_V15_2026-12-24.md](docs/STAGE_REPORT_V15_2026-12-24.md) | 阶段报告 V15（JF，146 行，汇总至约 12:24；V14 后无实质增量，候选目录仍空不预称 KMI，关键路径无结果与登记层进展分开陈述） |

#### 审计材料（V14 补收）

| 文件 | 一句话 |
|---|---|
| [CONSISTENCY_V13_2026-12-24.md](docs/audit/CONSISTENCY_V13_2026-12-24.md) | 一致性审计 V13（JB，65 行，约 12:23–12:24 口径，核心路线无新冲突、369 对账完成而 R-070 不关闭、登记漂移窗口性关闭而 R-072 结构未关闭、候选/hashtree 关键路径仍无结果） |

### 研究包 337 条目现行指针（JQ 追加，2026-12-24 约 12:26 Asia/Shanghai）

> 主机侧 append-only；上方 IY 段 IO 329 条目指针为历史
> 时点，现行登记口径以本段为准。未碰设备。

- 现行研究包 `onyx-linux-research-2026-12-24.tar.gz`：
  11,294,753 B / 337 条目，SHA256 前缀 `f0313338…ace9`
  （JH 快照 2026-12-24 12:25:03 Asia/Shanghai，
  IO/V12 329 条目 +8/-0，新增简报 V13/V14/V15、
  阶段报告 V14/V15、一致性 V12/V13、固件对账专文，
  解包校验 337/337 OK、原子改名落盘，见
  `backups/2026-12-24-parallel-jh/`；上一包 IO/V12
  原件保留于 `backups/2026-12-24-parallel-io/`）。
  JQ 独立复算大小/条目/哈希一致，根目录包与备份副本
  `cmp` 逐字节一致，EVIDENCE_INDEX 登记行/哈希绑定行
  已同批同步（驱动矩阵登记行一并同步）。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件，manifest/对账表本体未入包）；
  快照后并行新文件不在包内；候选目录仍空不宣称 KMI，
  R-070 不关闭，hashtree 仍 2/8；包内 artifacts
  UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。

### V15 索引补收（JP 追加，2026-12-24 约 12:26 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK/IT/JD（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> JP 盘点时点（约 12:26 Asia/Shanghai）范围内 262 个文件中有 6 个未被本索引提及，
> 下表逐项补收；BRIEFING_V14/V15、STAGE_REPORT_V15、
> CONSISTENCY_V13 已由 JD 同批补收，不重复登记。并行线仍
> 在落盘，时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/逻辑冒烟证据不升级为构建/启动/KMI/恢复/真机
> 验证；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。
> 研究包指针仍以上方 JQ 段 JH 337 条目值为登记口径，
> 本节不登记新包哈希。

#### 汇报材料（V15 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V16_2026-12-24.md](docs/BRIEFING_V16_2026-12-24.md) | 一页简报 V16（JM，79 行，约 12:25 口径，承接 V15；V15 后无实质增量、无门禁跨越，增量均为登记层回填） |
| [BRIEFING_V17_2026-12-24.md](docs/BRIEFING_V17_2026-12-24.md) | 一页简报 V17（JS，79 行，约 12:26 口径，承接 V16；V16 后无实质增量、无门禁跨越，增量均为登记层） |
| [STAGE_REPORT_V16_2026-12-24.md](docs/STAGE_REPORT_V16_2026-12-24.md) | 阶段报告 V16（JL，146 行，汇总至约 12:25；V15 后无实质增量，候选目录仍空不预称 KMI，关键路径无结果与登记层进展分开陈述） |
| [STAGE_REPORT_V17_2026-12-24.md](docs/STAGE_REPORT_V17_2026-12-24.md) | 阶段报告 V17（JR，147 行，汇总至约 12:26；V16 后无实质增量，候选目录仍空不预称 KMI，关键路径无结果与登记层进展分开陈述） |

#### 审计材料（V15 补收）

| 文件 | 一句话 |
|---|---|
| [CONSISTENCY_V14_2026-12-24.md](docs/audit/CONSISTENCY_V14_2026-12-24.md) | 一致性审计 V14（JI，64 行，约 12:24–12:25 口径，核心路线无新冲突、登记漂移窗口性关闭而 R-072 结构未关闭、候选/hashtree 关键路径仍无结果） |
| [CONSISTENCY_V15_2026-12-24.md](docs/audit/CONSISTENCY_V15_2026-12-24.md) | 一致性审计 V15（JO，64 行，约 12:25–12:26 口径，核心路线无新冲突、登记漂移复发而 R-072 结构未关闭、候选/hashtree 关键路径仍无结果） |

### V16 索引补收（JX 追加，2026-12-24 约 12:27 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK/IT/JD/JP（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> JX 盘点时点（约 12:27 Asia/Shanghai）范围内 263 个文件中有 1 个未被本索引提及，
> 下表逐项补收；BRIEFING_V16/V17、STAGE_REPORT_V16/V17、
> CONSISTENCY_V14/V15 已由 JP 同批补收，不重复登记。并行线仍
> 在落盘，时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/逻辑冒烟证据不升级为构建/启动/KMI/恢复/真机
> 验证；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。
> 研究包指针仍以上方 JQ 段 JH 337 条目值为登记口径，
> 本节不登记新包哈希。

#### 审计材料（V16 补收）

| 文件 | 一句话 |
|---|---|
| [CONSISTENCY_V16_2026-12-24.md](docs/audit/CONSISTENCY_V16_2026-12-24.md) | 一致性审计 V16（JU，64 行，约 12:26–12:27 口径，核心路线无新冲突、登记漂移窗口性关闭而 R-072 结构未关闭、候选/hashtree 关键路径仍无结果） |

### 研究包 347 条目现行指针（KL 追加，2026-12-24 约 12:30 Asia/Shanghai）

- 现行研究包指针更新为 JY 包：
  `onyx-linux-research-2026-12-24.tar.gz`
  11,305,289 B / 347 条目，SHA256 前缀 `5ba4e0bf…ff09`
  （JY 快照 2026-12-24 12:28:10 Asia/Shanghai，
  JH/V13 337 条目 +10/-0，新增简报 V16/V17/V18、
  阶段报告 V16/V17/V18、一致性 V14/V15/V16/V17，
  解包校验 347/347 OK、原子改名落盘，见
  `backups/2026-12-24-parallel-jy/`；上一包 JH/V13
  原件保留于 `backups/2026-12-24-parallel-jh/`）。
  KL 独立复算大小/条目/哈希一致，根目录包与备份副本
  `cmp` 逐字节一致，EVIDENCE_INDEX 登记行/哈希绑定行
  已同批同步。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件，manifest/对账表本体未入包）；
  快照后并行新文件不在包内；候选目录仍空不宣称 KMI，
  R-070 不关闭，hashtree 仍 2/8；包内 artifacts
  UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。

### V17 索引补收（KL 追加，2026-12-24 约 12:30 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK/IT/JD/JP/JX（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> KL 盘点时点（约 12:31 Asia/Shanghai）范围内 275 个文件中有 12 个未被本索引提及，
> 其中下表 6 个逐项补收；另 6 个为盘点时并行实质线刚落盘的
> 专题文档/脚本/数据表，留下一轮补收，不在本节覆盖宣称内。
> BRIEFING_V16/V17、STAGE_REPORT_V16/V17、
> CONSISTENCY_V14/V15 已由 JP 同批补收、CONSISTENCY_V16
> 已由 JX 同批补收，不重复登记。并行线仍在落盘，时点后
> 新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/逻辑冒烟证据不升级为构建/启动/KMI/恢复/真机
> 验证；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。
> 研究包指针以上方 KL 段 JY 347 条目值为登记口径。

#### 汇报材料（V17 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V18_2026-12-24.md](docs/BRIEFING_V18_2026-12-24.md) | 一页简报 V18（JW，79 行，约 12:27 口径，承接 V17；V17 后无实质增量、无门禁跨越，增量均为登记层） |
| [BRIEFING_V19_2026-12-24.md](docs/BRIEFING_V19_2026-12-24.md) | 一页简报 V19（KB，80 行，约 12:28 口径，承接 V18；V18 后无实质增量、无门禁跨越，增量均为登记层） |
| [STAGE_REPORT_V18_2026-12-24.md](docs/STAGE_REPORT_V18_2026-12-24.md) | 阶段报告 V18（JV，144 行，汇总至约 12:27；V17 后无实质增量，候选目录仍空不预称 KMI，关键路径无结果与登记层进展分开陈述） |
| [STAGE_REPORT_V19_2026-12-24.md](docs/STAGE_REPORT_V19_2026-12-24.md) | 阶段报告 V19（KA，144 行，汇总至约 12:28；V18 后无实质增量，候选目录仍空不预称 KMI，关键路径无结果与登记层进展分开陈述） |

#### 审计材料（V17 补收）

| 文件 | 一句话 |
|---|---|
| [CONSISTENCY_V17_2026-12-24.md](docs/audit/CONSISTENCY_V17_2026-12-24.md) | 一致性审计 V17（JZ，64 行，约 12:27–12:28 口径，核心路线无新冲突、登记漂移窗口性关闭而 R-072 结构未关闭、候选/hashtree 关键路径仍无结果） |
| [CONSISTENCY_V18_2026-12-24.md](docs/audit/CONSISTENCY_V18_2026-12-24.md) | 一致性审计 V18（KC，64 行，约 12:28–12:29 口径，核心路线无新冲突、登记漂移窗口性关闭而 R-072 结构未关闭、候选/hashtree 关键路径仍无结果） |

### V18 索引补收（KQ 追加，2026-12-24 约 12:33 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK/IT/JD/JP/JX/KL（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`），
> KQ 盘点时点（2026-12-24 12:33:07 Asia/Shanghai 前后）范围内 282 个文件中有 13 个未被本索引提及，
> 下表逐项补收，含 KL 留待下一轮的专题文档/脚本/数据表及后续新落盘文件。
> 并行线仍在落盘，时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/逻辑冒烟证据不升级为构建/启动/KMI/恢复/真机
> 验证；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。
> 研究包指针仍以上方 KL 段 JY 347 条目值为登记口径，
> 本节不登记新包哈希、不登记未完成研究包。

#### 硬件/固件专题（V18 补收）

| 文件 | 一句话 |
|---|---|
| [AW882XX_PID_MONITOR_SUPPLY_2026-12-24.md](docs/hardware/AW882XX_PID_MONITOR_SUPPLY_2026-12-24.md) | aw882xx PID monitor 八件供给源追踪（KE，99 行；vendor/odm 确无供给且改名已排除，ACF type-10 内嵌或 hal 模式未请求为中等级首选待证，R-070 不关闭、L0 静默不受影响） |
| [RTP_MAPPING_2026-12-24.md](docs/hardware/RTP_MAPPING_2026-12-24.md) | 振动 RTP 编号映射（KD，196 行；168 token 中 156 有唯一编号候选，53 件为 49 HIGH/3 MEDIUM-HIGH/1 MEDIUM，运行时拼前缀者未证、维持 RENAMED-CANDIDATE） |
| [RTP_MAPPING_2026-12-24.tsv](docs/hardware/RTP_MAPPING_2026-12-24.tsv) | RTP 映射逐项数据表（KD，169 行含表头，168 token 的 tier/候选/编号/大小/哈希前缀/置信度/理由码） |
| [WIFI_BT_FIRMWARE_2026-12-24.md](docs/hardware/WIFI_BT_FIRMWARE_2026-12-24.md) | WiFi/蓝牙固件清单离线核对（线 J，39 行；WCN7750 在 NON-HLOS、orne 在 BTFM、hmt/WCN7850 并存禁用，bd 板文件选择与功能验证未关闭） |

#### 内核/NixOS/恢复专题（V18 补收）

| 文件 | 一句话 |
|---|---|
| [DTS_DRAFT_AUDIT_KK_2026-12-24.md](docs/kernel/mainline/DTS_DRAFT_AUDIT_KK_2026-12-24.md) | 主线 DT 草案语法/引用审计（KK，162 行；本机无 dtc 未编译，合并审计 0 ERROR/11 WARN/24 INFO，不证明可启动或驱动兼容） |
| [DROPBEAR_PIN_A_2026-12-24.md](docs/nixos/DROPBEAR_PIN_A_2026-12-24.md) | dropbear 路线 A pin aarch64 可复现获取与校验流程（KF，227 行；本机无 nix、批 A0–A5 未执行，S-C/T5 未关闭、上限仍 SMOKE_LOGIC_ONLY） |
| [BACKUP_SYNTHETIC_DRILL_2026-12-24.md](docs/recovery/BACKUP_SYNTHETIC_DRILL_2026-12-24.md) | ★备份采集合成演练（KM，109 行；合成集 21/21 PASS 只证判定逻辑自洽，真实★门禁/异地快照不关闭、探针 NO-GO） |

#### 脚本（V18 补收）

| 文件 | 一句话 |
|---|---|
| [check-dropbear-pin-manifest.py](scripts/check-dropbear-pin-manifest.py) | dropbear 路线 A 身份 manifest 校验器（KF，527 行；只验 S-C 身份证据自洽，本身不是 SMOKE_PASS_T5） |
| [check-mainline-dts-draft.py](scripts/check-mainline-dts-draft.py) | 主线 DTS 草案静态审计器（KK，710 行；注释/字符串感知，非 dtc/binding 校验替代品） |
| [check-sipolicy-callback-draft.py](scripts/check-sipolicy-callback-draft.py) | SiPolicy 回调补丁草案静态+合成复核器（KG，488 行；内存套用与 host mock，上限 PASS_STATIC_SYNTHETIC_ONLY，非构建/启动宣称） |
| [fat-manifest.py](scripts/fat-manifest.py) | FAT16 镜像成员清单与逐文件哈希脚本（线 J，59 行；供 BTFM/NON-HLOS/MODEM-FW 离线清单，只记文件名/大小/哈希） |
| [map-rtp-waveforms.py](scripts/map-rtp-waveforms.py) | RTP token 到编号波形文件映射脚本（KD，232 行；仅元数据输入，命中只报候选不报已证供给，含自测与回归锚点） |
| [test-backup-collection-synthetic.py](scripts/test-backup-collection-synthetic.py) | ★备份采集合成演练脚本（KM，475 行；纯标准库临时目录演练，完整合成集上限 PASS_SYNTHETIC_ONLY、真实探针门恒 NO-GO） |

#### V18 收尾补记（KQ，2026-12-24 约 12:33 Asia/Shanghai）

复核期间并行 KR 新落盘 1 件，同批补收：[DTS_DRAFT_FIX_KR_2026-12-24.md](docs/kernel/mainline/DTS_DRAFT_FIX_KR_2026-12-24.md)（KR，142 行；按 KK 审计做 DTS 草案最小修正记录，本机仍无 dtc、未编译，不证明可启动或驱动兼容）。其后并行新文件留下一轮补收；研究包指针不变，本补记不登记新包哈希。

### V19 索引补收（LI 追加，2026-12-24 约 12:41 Asia/Shanghai）

> 主机侧 append-only 补收：覆盖口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK/IT/JD/JP/JX/KL/KQ（排除
> `firmware/research/backups/artifacts/edk2` 与 `__pycache__`；另排除 `tools/`
> 工具树，KV 本机 nix 解包树在其中、非项目文档），
> LI 盘点时点（2026-12-24 约 12:40 Asia/Shanghai）范围内 308 个文件中有 26 个未被本索引提及，
> 下表逐项补收（含 V20 汇报与 KD 后专题新文件）。
> 并行线仍在落盘，时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/逻辑冒烟证据不升级为构建/启动/KMI/恢复/真机
> 验证；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。
> 研究包指针仍以上方 KL 段 JY 347 条目值为登记口径，
> 本节不登记新包哈希、不登记未完成研究包。

#### 汇报材料（V19 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V20_2026-12-24.md](docs/BRIEFING_V20_2026-12-24.md) | 一页简报 V20（LE，95 行，约 12:37 口径；V19 后有实质增量但无门禁跨越，候选目录仍空、hashtree 仍 2/8） |
| [STAGE_REPORT_V20_2026-12-24.md](docs/STAGE_REPORT_V20_2026-12-24.md) | 阶段报告 V20（LD，172 行，汇总至约 12:36；汇总 RTP/WiFi-BT/KH/KI/KP/KS/KF/KM 实质增量，三道门均未跨越） |

#### 启动链专题（V19 补收）

| 文件 | 一句话 |
|---|---|
| [EFI_VARIABLE_BACKEND_2026-12-24.md](docs/boot-chain/EFI_VARIABLE_BACKEND_2026-12-24.md) | EFI 变量后端持久性源码审计（KH，245 行；标准后端为 64 KiB RAM 仿真、不落 uefivarstore，闭源厂商 DXE 旁路残余未知、零写入仍未证） |
| [EFI_VAR_BACKEND_CHECK_KY_2026-12-24.md](docs/boot-chain/EFI_VAR_BACKEND_CHECK_KY_2026-12-24.md) | 候选 FD 变量后端四项静态断言检查器说明（KY，84 行；PASS 只证构建报告/FV 清单与 KH 口径一致，不证明真机行为） |
| [FAT_NAME_MATCHING_LC_2026-12-24.md](docs/boot-chain/FAT_NAME_MATCHING_LC_2026-12-24.md) | FatDxe 文件名匹配语义审计（LC，156 行；大小写不敏感与 SFN-only 长名匹配实证，~N 别名/尾随点空格/全角不匹配，KP 纵深防御保留） |
| [PROBE_MEDIA_NEGATIVE_KP_2026-12-24.md](docs/boot-chain/PROBE_MEDIA_NEGATIVE_KP_2026-12-24.md) | 探针媒体扫描器负例扩展（KP，137 行；修复尾随点/8.3 短名/非规范路径/manifest 篡改等 fail-open，自测 98/98，P-05M 现场仍待勾选） |
| [PSTORE_EFI_VARS_DECISION_2026-12-24.md](docs/boot-chain/PSTORE_EFI_VARS_DECISION_2026-12-24.md) | pstore/EFI_VARS_PSTORE 三选一决策分析（KI，201 行；默认推荐选 1 双保险 fail-closed，未替用户拍板，ramoops 只有 console+pmsg） |
| [PSTORE_KX_IMPLEMENTATION_2026-12-24.md](docs/boot-chain/PSTORE_KX_IMPLEMENTATION_2026-12-24.md) | pstore exact-token 扫描与 stage1 证据采集实现记录（KX，492 行；扫描器自测 27/27、stage1 合成 44 项，双 token 未写入任何默认值） |

#### 硬件/固件专题（V19 补收）

| 文件 | 一句话 |
|---|---|
| [AW882XX_ACF_TYPE_A_2026-12-24.md](docs/hardware/AW882XX_ACF_TYPE_A_2026-12-24.md) | aw882xx ACF 条目表元数据解析（KO，99 行；type-0xa monitor 内嵌条目实证存在 2/10，只记类型/偏移/大小，PID 定版与供给闭包仍未关闭） |
| [BD_BT_SELECTION_KU_2026-12-24.md](docs/hardware/BD_BT_SELECTION_KU_2026-12-24.md) | bd 板文件选择与 btqca orn 命名映射（KU，85 行；样本反汇编+公开源码对照，gl/in 与 hmt 禁用红线保留，功能验证为零） |
| [HAPTICS_MANIFEST_KW_2026-12-24.md](docs/hardware/HAPTICS_MANIFEST_KW_2026-12-24.md) | Haptics manifest 元数据盘点（KW，118 行；service/XML/so/ko 位置与体量齐全，RTP 候选不升级 SUPPLIED、R-070 不关闭） |
| [INDEPENDENT_IMAGES_MANIFEST_2026-12-24.md](docs/hardware/INDEPENDENT_IMAGES_MANIFEST_2026-12-24.md) | 独立镜像成员清单（IW，79 行；NON-HLOS/BTFM/MODEM-FW/dspso 只记路径/大小/哈希，供给存在不等于运行时加载、R-070 仍未满足） |
| [RTP_NAMING_MECHANISM_2026-12-24.md](docs/hardware/RTP_NAMING_MECHANISM_2026-12-24.md) | RTP 编号拼名机制公开源核查（KN，172 行；公开源无法定版拼名者，HAL 先例最强但驱动/miev 未排除，156 候选不升级） |

#### 内核/NixOS/恢复专题（V19 补收）

| 文件 | 一句话 |
|---|---|
| [CPU_PSCI_GIC_AUDIT_KS_2026-12-24.md](docs/kernel/mainline/CPU_PSCI_GIC_AUDIT_KS_2026-12-24.md) | 主线 CPU/PSCI/GIC 缺口审计（KS，155 行；样本 8 核 2+3+2+1 拓扑与 GIC/ITS 参数闭合，timer 第 4 个 PPI 纠错为 12，本机等同未证） |
| [onyx-cpu-psci-gic-draft.dtsi](docs/kernel/mainline/onyx-cpu-psci-gic-draft.dtsi) | CPU/PSCI/GIC 独立草案片段（KS，149 行；未被板级 include、未编译，不证明可启动或驱动兼容） |
| [OPP_CPUFREQ_AUDIT_LA_2026-12-24.md](docs/kernel/mainline/OPP_CPUFREQ_AUDIT_LA_2026-12-24.md) | OPP/cpufreq 样本审计（LA，122 行；DT 内无 CPU OPP/电压表、EPSS 硬件管理，四域表闭合，电压不得编造） |
| [onyx-cpufreq-draft.dtsi](docs/kernel/mainline/onyx-cpufreq-draft.dtsi) | cpufreq 四域独立草案片段（LA，62 行；未被板级 include、未编译） |
| [CPUFREQ_EPSS_MAINLINE_LH_2026-12-24.md](docs/kernel/mainline/CPUFREQ_EPSS_MAINLINE_LH_2026-12-24.md) | 主线 qcom cpufreq-EPSS/hw 支持核查（LH，221 行；公开源核查不证明 SM8735 可编译/启动/兼容） |
| [STAGE1_APPLETS_LG_2026-12-24.md](docs/nixos/STAGE1_APPLETS_LG_2026-12-24.md) | stage1 busybox applet 清单审计（LG，78 行；检查器 36 项 PASS，pin 内 busybox applet 集未求值未构建） |
| [HASHTREE_CHECKPOINT_AUDIT_LF_2026-12-24.md](docs/recovery/HASHTREE_CHECKPOINT_AUDIT_LF_2026-12-24.md) | hashtree checkpoint 中间态只读审计（LF，138 行；解释为何仍记 2/8，FEC 未验、G-D5 不关闭） |

#### 脚本（V19 补收）

| 文件 | 一句话 |
|---|---|
| [check-btqca-wcn7750-draft.py](scripts/check-btqca-wcn7750-draft.py) | btqca/WCN7750 映射草案校验脚本（KU，97 行；静态校验，不证明蓝牙功能） |
| [check-efi-var-backend.py](scripts/check-efi-var-backend.py) | EFI 变量后端四项静态断言检查器（KY，388 行；含合成负例，闭源旁路不在覆盖内） |
| [check-stage1-applets.py](scripts/check-stage1-applets.py) | stage1 applet 清单检查器（LG，171 行；受限 PATH 合成实跑，init 本体不执行） |
| [intersect-firmware-merged.py](scripts/intersect-firmware-merged.py) | 固件需求与合并供给求交脚本（IW 后续，314 行；求交结果以实际运行登记为准，R-070 不因脚本存在关闭） |
| [inventory-independent-images.py](scripts/inventory-independent-images.py) | 独立镜像成员清单脚本（IW，206 行；只记路径/大小/哈希，专有内容不转录） |
| [parse-aw882xx-acf.py](scripts/parse-aw882xx-acf.py) | aw882xx ACF 条目表元数据解析脚本（KO，209 行；只输出类型/偏移/大小/计数） |

#### V19 收尾补记（LI，2026-12-24 约 12:42 Asia/Shanghai）

复核期间并行 LM 新落盘 1 件，同批补收：[FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md)（LM，173 行；369 token × vendor/odm+四独立镜像合并供给重跑求交，R-070 是否关闭以该文判定与集成登记为准，本索引不预称）。其后并行新文件留下一轮补收；研究包指针不变，本补记不登记新包哈希。

### 研究包 402 条目现行指针（MC 追加，2026-12-24 约 12:44 Asia/Shanghai）

- 现行研究包指针更新为 LS 包：
  `onyx-linux-research-2026-12-24.tar.gz`
  11,523,076 B / 402 条目，SHA256 前缀 `8aef23df…dd73`
  （LS/V15 快照 2026-12-24 12:42:59 Asia/Shanghai，
  JY/V14 347 条目 +55/-0，新增 V19/V20 简报与阶段
  报告、启动链/硬件/内核/NixOS/恢复专题、btqca 草案、
  wifi-bt 两件 manifest 及 14 个新脚本，解包校验
  402/402 OK、原子改名落盘，见
  `backups/2026-12-24-parallel-ls/`；上一包 JY/V14
  原件保留于 `backups/2026-12-24-parallel-jy/`）。
  MC 独立复算大小/条目/哈希一致，根目录包与备份副本
  `cmp` 逐字节一致，EVIDENCE_INDEX 登记行/哈希绑定行
  已同批同步（LZ §19 致驱动矩阵登记漂移一并同步）。
  同卷快照不满足异地门禁，专有 `firmware/` 与
  `tools/` 不进包，快照后并行新文件不在包内，候选
  目录实查仍空不宣称 KMI，R-070/R-072 不关闭，包内
  artifacts UNVERIFIED 禁止刷写，探针 NO-GO 不变。

### V20 索引补收（MI 追加，2026-12-24 约 12:47 Asia/Shanghai）

> MI 盘点口径同 LI（排除 `firmware/`、`research/`、
> `backups/`、`artifacts/`、`edk2/`、`tools/` 与
> `__pycache__`）：范围内 328 个文件、18 个未被本索引
> 提及，已 append-only 补入本节，历史正文未改。
> 研究包指针维持上方 MC 登记的 LS 402 条目口径，本节
> 不登记新包哈希。候选目录
> `artifacts/kmi-candidate-2026-12-24/` 实查仍空（0 项），
> 不预称 KMI、签名三选一不默认。并行线仍在落盘，
> 时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/抽样证据不升级为构建/启动/KMI/恢复/真机
> 验证；探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。

#### 汇报/审计（V20 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V21_2026-12-24.md](docs/BRIEFING_V21_2026-12-24.md) | 一页简报 V21（MH，88 行，约 12:45 口径；hashtree 8/8、R-070 6/7 未满足，三门未跨） |
| [STAGE_REPORT_V21_2026-12-24.md](docs/STAGE_REPORT_V21_2026-12-24.md) | 阶段报告 V21（MB，190 行，汇总至约 12:44；V20 后实质增量密集但三道门均未跨越） |
| [CONSISTENCY_V19_2026-12-24.md](docs/audit/CONSISTENCY_V19_2026-12-24.md) | 一致性审计 V19（MG，66 行，约 12:44–12:46 口径；只读审计，判定以最新专门报告与追加段为准） |

#### 启动链专题（V20 补收）

| 文件 | 一句话 |
|---|---|
| [CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md](docs/boot-chain/CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md) | 闭源厂商 DXE 写面分级（LP，228 行；清单/字符串元数据审计，承 KH 旁路残余，不证明整机零写） |
| [FAT_SFN_SCAN_MA_2026-12-24.md](docs/boot-chain/FAT_SFN_SCAN_MA_2026-12-24.md) | 原始 FAT SFN 硬规则扫描器说明（MA，82 行；关闭 LC §3.3 的 LFN 视角盲区，合成证据） |
| [WRITE_SURFACES_F3_F7_LN_2026-12-24.md](docs/boot-chain/WRITE_SURFACES_F3_F7_LN_2026-12-24.md) | F-3..F-7 写面源码审计（LN，251 行；F-3 确定性自动执行、F-4 菜单纪律、F-5 空写集条件） |

#### 内核/NixOS/恢复专题（V20 补收）

| 文件 | 一句话 |
|---|---|
| [CPUFREQ_DRAFT_FIX_LO_2026-12-24.md](docs/kernel/mainline/CPUFREQ_DRAFT_FIX_LO_2026-12-24.md) | cpufreq 草案 LH 缺口修复（LO，63 行；未编译，clocks 本体待 id 解析，不证明驱动兼容） |
| [MESA_825_BUILD_COST_KJ_2026-12-24.md](docs/nixos/MESA_825_BUILD_COST_KJ_2026-12-24.md) | Mesa 825 backport vs 整 pin 升级成本（KJ，205 行；路径 B 当前无可升目标，M0 未替用户拍板） |
| [NIX_ACQUISITION_KV_2026-12-24.md](docs/nixos/NIX_ACQUISITION_KV_2026-12-24.md) | 本机便携 Nix 获取（KV，105 行；Nix 2.36.1 落地求值成功、dropbear pin 2026.95，T5 不关闭） |
| [STAGE1_PATH_DEGRADE_LK_2026-12-24.md](docs/nixos/STAGE1_PATH_DEGRADE_LK_2026-12-24.md) | stage1 PATH/降级标记修复（LK，55 行；关闭 LG 三缺口，合成测试，未构建未上机） |
| [flake.lock](nixos/flake.lock) | Nix flake 锁定文件（27 行；nixpkgs rev `b0447f79…515c` 与 narHash 锁定，求值不等于构建） |
| [AVB_FEC_VERIFICATION_LJ_2026-12-24.md](docs/recovery/AVB_FEC_VERIFICATION_LJ_2026-12-24.md) | AVB FEC 验证设计与合成实现（LJ，122 行；合成 17/17，真实 FEC 未验、`fec_verified=false`） |
| [HASHTREE_EXEC_RESULT_2026-12-24.md](docs/recovery/HASHTREE_EXEC_RESULT_2026-12-24.md) | hashtree 真实六分区执行结果（EC，97 行；六分区+回归两分区 PASS、样本内部 8/8，FEC 未验） |
| [btqca-wcn7750-orn.md](patches-draft/btqca-wcn7750-orn.md) | btqca WCN7750/orn 补丁草案（LL，301 行；未应用未构建，电压轨空表 TODO 防静默出货） |

#### 脚本（V20 补收）

| 文件 | 一句话 |
|---|---|
| [check-avb-fec-sampled-lx.py](scripts/check-avb-fec-sampled-lx.py) | FEC 真实样本种子抽样复算脚本（LX，128 行；verdict 上限抽样级，`fec_verified` 不变） |
| [check-avb-fec-synthetic.py](scripts/check-avb-fec-synthetic.py) | AVB FEC 合成参考实现（LJ，617 行；RS 编码双实现交叉与纠错包络自测） |
| [check-mdt-completeness-lq.py](scripts/check-mdt-completeness-lq.py) | .mdt 段完整性检查脚本（LQ，461 行；按 BV 契约判定，供给存在不等于运行时加载） |
| [scan-fat-sfn.py](scripts/scan-fat-sfn.py) | 原始 FAT SFN 硬规则扫描器（MA，788 行；只读解析目录项 SFN 字节，合成镜像自测） |

#### V20 收尾补记（MI，2026-12-24 约 12:48 Asia/Shanghai）

复核期间并行 ME 新落盘 1 件，同批补收：[FLAKE_LOCK_EVAL_ME_2026-12-24.md](docs/nixos/FLAKE_LOCK_EVAL_ME_2026-12-24.md)（ME，85 行；flake.lock 审查落仓与 onyx-minimal 只读求值冒烟，求值成功不等于可构建/可启动）。其后并行新文件留下一轮补收；研究包指针不变，本补记不登记新包哈希。
### V21 索引补收 + MZ 包指针（NC 追加，2026-12-24 约 13:00 Asia/Shanghai）

> NC 盘点口径同 LI/MI（排除 `firmware/`、`research/`、
> `backups/`、`artifacts/`、`edk2/`、`tools/` 与
> `__pycache__`）：范围内 346 个文件、17 个未被本索引
> 提及，已 append-only 补入本节，历史正文未改。
> 研究包指针同步至 MZ/V16：`onyx-linux-research-2026-12-24.tar.gz`
> 11,576,456 B / 429 条目，SHA256
> `272fd0cc07b0b5b0df20593078934d4cd8b8ab34a83b5164320caec1d3b667d8`
> （快照 2026-12-24 12:58:03 Asia/Shanghai，LS/V15 402 条目
> +27/-0，解包校验 429/429 OK，根包与
> `backups/2026-12-24-parallel-mz/` 副本逐字节一致；
> 上一包 LS 原件保留于 `backups/2026-12-24-parallel-ls/`）。
> 同卷快照不满足异地门禁，专有 `firmware/` 与 `tools/`
> 不进包，快照后并行新文件不在包内。候选目录
> `artifacts/kmi-candidate-2026-12-24/` 实查仍空（0 项），
> 不预称 KMI、签名三选一不默认。并行线仍在落盘，
> 时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/抽样证据不升级为构建/启动/KMI/恢复/真机
> 验证；R-070 6/7 仍未满足、R-072 不关闭，探针 NO-GO、
> 产物 UNVERIFIED 禁止刷写不变。

#### 汇报/审计（V21 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V22_2026-12-24.md](docs/BRIEFING_V22_2026-12-24.md) | 一页简报 V22（MY，96 行，约 12:55 口径；A2 身份就绪非 T5、LSM 待定版，三门未跨） |
| [STAGE_REPORT_V22_2026-12-24.md](docs/STAGE_REPORT_V22_2026-12-24.md) | 阶段报告 V22（MW，188 行，汇总至约 12:55；V21 后增量密集但三道门均未跨越） |
| [CONSISTENCY_V20_2026-12-24.md](docs/audit/CONSISTENCY_V20_2026-12-24.md) | 一致性审计 V20（NA，67 行；核心路线无新冲突，最大口径差为看板低估 Nix 链进展） |

#### 硬件专题（V21 补收）

| 文件 | 一句话 |
|---|---|
| [BT_VREG_DT_LR_2026-12-24.md](docs/hardware/BT_VREG_DT_LR_2026-12-24.md) | 蓝牙电压轨 DT 审计（LR，136 行；btqca 草案电压轨空表 TODO 依据，供给/DT 静态证据） |
| [MDT_COMPLETENESS_LQ_2026-12-24.md](docs/hardware/MDT_COMPLETENESS_LQ_2026-12-24.md) | .mdt 分段完整性判定（LQ，112 行；在表七集完整、跳号为空段，三集零供给未决，R-070 仍未满足） |

#### NixOS 专题（V21 补收）

| 文件 | 一句话 |
|---|---|
| [BUSYBOX_STATIC_DRYRUN_MQ_2026-12-24.md](docs/nixos/BUSYBOX_STATIC_DRYRUN_MQ_2026-12-24.md) | pkgsStatic.busybox dry-run（MQ，89 行；1 路径 1.74 MB substitute 覆盖，体积/闭包登记） |
| [BUSYBOX_STATIC_FETCH_MU_2026-12-24.md](docs/nixos/BUSYBOX_STATIC_FETCH_MU_2026-12-24.md) | 静态 busybox 获取与 applet 求交（MU，92 行；applet 并集 15/15，语法冒烟未实跑） |
| [BUSYBOX_SYSTEMD_PIN_MF_2026-12-24.md](docs/nixos/BUSYBOX_SYSTEMD_PIN_MF_2026-12-24.md) | pin busybox/systemd 求值（MF，131 行；busybox 默认动态链接裸拷不成立，systemdMinimal 无 bootloader） |
| [CMDLINE_DEFAULTS_MR_2026-12-24.md](docs/nixos/CMDLINE_DEFAULTS_MR_2026-12-24.md) | cmdline 默认项审查（MR，139 行；`lsm=` 净效果禁用 SELinux 须显式定版，`root=fstab` 探针分线） |
| [DROPBEAR_A2_MO_2026-12-24.md](docs/nixos/DROPBEAR_A2_MO_2026-12-24.md) | dropbear A2 本体执行（MO，100 行；身份 `SC_IDENTITY_READY_RUNTIME_NOT_RUN`，非 T5） |
| [FLAKE_FIX_MM_2026-12-24.md](docs/nixos/FLAKE_FIX_MM_2026-12-24.md) | flake 三修复（MM，81 行；删失效 initrd 行、journald 新名、loglevel 去重，断言失败 3→2） |
| [NIX_WRITABLE_STORE_MD_2026-12-24.md](docs/nixos/NIX_WRITABLE_STORE_MD_2026-12-24.md) | 可写 store 方案（MD，134 行；tmpfs 会话 store 定版，A2 dry-run 7 路径 substitute 覆盖） |
| [PACKAGER_DEFAULT_REQUIRE_MV_2026-12-24.md](docs/nixos/PACKAGER_DEFAULT_REQUIRE_MV_2026-12-24.md) | 打包器默认 require 钥（MV，82 行；关闭 MT 无钥残余，自测 79/79，真实钥仍用户动作） |
| [QEMU_AARCH64_SMOKE_MX_2026-12-24.md](docs/nixos/QEMU_AARCH64_SMOKE_MX_2026-12-24.md) | qemu-aarch64 冒烟（MX，112 行；busybox/dropbear 运行时冒烟记录，判定以原文为准） |
| [STAGE1_STAGING_TRIAL_MT_2026-12-24.md](docs/nixos/STAGE1_STAGING_TRIAL_MT_2026-12-24.md) | stage1 staging 真件试装（MT，109 行；1.46 MB，空钥 fail-closed 与默认无钥残余实测） |

#### 脚本（V21 补收）

| 文件 | 一句话 |
|---|---|
| [check-package-crc-md5.py](scripts/check-package-crc-md5.py) | 官方包 CRC/MD5 清单核对脚本（LU，152 行；G-D5 另一半，判定以 LU 报告为准） |
| [parse-bt-vreg-dt.py](scripts/parse-bt-vreg-dt.py) | 蓝牙电压轨 DT 解析脚本（LR，126 行；样本 DT 静态解析，不证明运行时供电） |

#### V21 收尾补记（NC，2026-12-24 约 13:01 Asia/Shanghai）

复核期间并行 ND 新落盘 1 件，同批补收：[DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md](docs/nixos/DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md)（ND，111 行；T5 裁定以原文为准，本索引不预称）。其后并行新文件留下一轮补收；研究包指针维持 MZ 429 条目口径，本补记不登记新包哈希。

### V22 索引补收（NO 追加，2026-12-24 约 13:07 Asia/Shanghai）

> NO 盘点口径同 LI/MI/NC（排除 `firmware/`、`research/`、
> `backups/`、`artifacts/`、`edk2/`、`tools/` 与
> `__pycache__`）：范围内 355 个文件、8 个未被本索引
> 提及，已 append-only 补入本节，历史正文未改。
> 研究包指针维持 NC 登记的 MZ 429 条目口径
> （11,576,456 B，SHA256 `272fd0cc…67d8`，本线复算一致），
> 本节不登记新包哈希；同卷快照不满足异地门禁，快照后
> 并行新文件不在包内。候选目录
> `artifacts/kmi-candidate-2026-12-24/` 实查仍空（0 项），
> 不预称 KMI、签名三选一不默认。并行线仍在落盘，
> 时点后新文件不在本节覆盖宣称内，留下一轮补收。
> 静态/合成/抽样证据不升级为构建/启动/KMI/恢复/真机
> 验证；R-070 6/7 仍未满足、R-072 不关闭，探针 NO-GO、
> 产物 UNVERIFIED 禁止刷写不变。

#### 汇报/审计（V22 补收）

| 文件 | 一句话 |
|---|---|
| [BRIEFING_V23_2026-12-24.md](docs/BRIEFING_V23_2026-12-24.md) | 一页简报 V23（NF，84 行，约 13:01 口径；登录链闭合但三门未跨，②★备份+异地仍唯一需拍板项） |
| [BRIEFING_V24_2026-12-24.md](docs/BRIEFING_V24_2026-12-24.md) | 一页简报 V24（NP，79 行，约 13:06 口径；V23 后增量入册，三门未跨） |
| [STAGE_REPORT_V23_2026-12-24.md](docs/STAGE_REPORT_V23_2026-12-24.md) | 阶段报告 V23（NE，204 行，汇总至约 13:00；MX/ND `SMOKE_PASS_T5`、MV/LQ/MU 增量，三门未跨） |
| [STAGE_REPORT_V24_2026-12-24.md](docs/STAGE_REPORT_V24_2026-12-24.md) | 阶段报告 V24（NN，212 行，汇总至约 13:06；判定以原文为准） |
| [CONSISTENCY_V21_2026-12-24.md](docs/audit/CONSISTENCY_V21_2026-12-24.md) | 一致性审计 V21（NK，65 行，约 13:04 口径；核心路线无新冲突，最大口径差为 T5 回填不对称） |

#### 硬件/恢复专题（V22 补收）

| 文件 | 一句话 |
|---|---|
| [HAPTICS_XML_LB_2026-12-24.md](docs/hardware/HAPTICS_XML_LB_2026-12-24.md) | Haptics XML 映射结构解析（LB，94 行；阴性结果：两 XML 无文件名/effect 映射表，不转录专有本体） |
| [AVB_FEC_SAMPLED_LX_2026-12-24.md](docs/recovery/AVB_FEC_SAMPLED_LX_2026-12-24.md) | AVB FEC 真实样本抽样复算（LX，64 行；8 分区 `PASS_SAMPLED_ONLY`、32,836/40,001,536 码字零 mismatch，`fec_verified=false` 不变） |
| [AVB_FEC_SAMPLED_LX_RESULT.json](docs/recovery/AVB_FEC_SAMPLED_LX_RESULT.json) | LX 抽样机器结果（146 行；verdict 上限抽样级，G-D5 不整体关闭） |

#### 已收录文件行数更正（V22，NO 实测）

- [btqca-wcn7750-orn.md](patches-draft/btqca-wcn7750-orn.md)：V20 节记 301 行，现 NL 填轨修订后 353 行（八轨实测填表、load TODO 保留阻塞构建启用，未应用未构建）。
- [check-btqca-wcn7750-draft.py](scripts/check-btqca-wcn7750-draft.py)：V19 节记 97 行，现 117 行（自测 9/9，静态证据）。
- [check-avb-fec-sampled-lx.py](scripts/check-avb-fec-sampled-lx.py)：V20 节记 128 行，现定版 184 行（读多 GB scratch，不进无输入静态回归）。

### NQ 包指针（NT 追加，2026-12-24 约 13:09 Asia/Shanghai）

> 研究包指针同步至 NQ/V17：`onyx-linux-research-2026-12-24.tar.gz`
> 11,687,061 B / 441 条目，SHA256
> `201e4896c7fa1617773ea478880e0b135a33f1597e580026167dc1441cdf1276`
> （NQ 快照 2026-12-24 13:08:36 Asia/Shanghai，MZ/V16
> 429 条目 +12/-0，解包校验 441/441 OK，见
> `backups/2026-12-24-parallel-nq/`；NT 独立复算大小/条目/
> 哈希一致，根目录包与备份副本逐字节一致）。上一包 MZ
> 11,576,456 B / 429 条目、SHA256 前缀 `272fd0cc…67d8`
> 原件保留于 `backups/2026-12-24-parallel-mz/`。同卷快照
> 不满足异地门禁，专有 `firmware/` 仅 5 个元数据文件入包，
> `tools/` 与新 pin 产物树不入包，快照后并行新文件不在包内。
> 候选目录 `artifacts/kmi-candidate-2026-12-24/` 实查仍空
> （0 项），不预称 KMI、签名三选一不默认；R-070 6/7 仍
> 未满足、R-072 不关闭，探针 NO-GO、产物 UNVERIFIED
> 禁止刷写不变。

### V23 索引补收（NX 追加，2026-12-24 约 13:52 Asia/Shanghai）

> NX 盘点口径同 LI/MI/NC/NO（排除 `firmware/`、`research/`、
> `backups/`、`artifacts/`、`edk2/`、`tools/` 与
> `__pycache__`）：范围内 357 个文件、2 个未被本索引
> 提及，已 append-only 补入本节，历史正文未改。
> 研究包指针维持 NT 登记的 NQ/V17 441 条目口径
> （11,687,061 B，SHA256
> `201e4896c7fa1617773ea478880e0b135a33f1597e580026167dc1441cdf1276`，
> 本线复算大小/哈希一致），本节不登记新包哈希；同卷快照
> 不满足异地门禁，快照后并行新文件不在包内。候选目录
> `artifacts/kmi-candidate-2026-12-24/` 本线实查已有 5 项
> （含 `stock-btfoff-INVALID` 标记件），本索引不据此判定
> KMI、签名三选一不默认，判定以候选构建专门报告为准。
> 并行线仍在落盘，时点后新文件不在本节覆盖宣称内，
> 留下一轮补收。静态/合成/抽样证据不升级为构建/启动/
> KMI/恢复/真机验证；R-070 6/7 仍未满足、R-072 不关闭，
> 探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。

#### 审计/恢复专题（V23 补收）

| 文件 | 一句话 |
|---|---|
| [CONSISTENCY_V22_2026-12-24.md](docs/audit/CONSISTENCY_V22_2026-12-24.md) | 一致性审计 V22（NR，65 行，约 13:10 口径；核心路线无新冲突，V21 最大口径差已关闭，V22 最大口径差为蓝牙/振动增量回填不对称） |
| [PACKAGE_CRC_MD5_LU_2026-12-24.md](docs/recovery/PACKAGE_CRC_MD5_LU_2026-12-24.md) | 官方包内 CRC/MD5 清单核查（LU，155 行；crclist 42/42、sparsecrclist 5/5 PASS，包内无 MD5 清单、不得宣称 MD5 已验，G-D5 另一半判定以原文为准） |

#### 已收录文件行数更正（V23，NX 实测）

- [check-package-crc-md5.py](scripts/check-package-crc-md5.py)：V21 节记 152 行，现 LU 定版 374 行（合成自测 9/9 含负例；真实包判定见上 LU 文档，未运行包内任何脚本）。

#### V23 收尾补记（NX，2026-12-24 约 13:53 Asia/Shanghai）

复核期间并行 NW 新落盘 1 件，同批补收：[STAGE_REPORT_V25_2026-12-24.md](docs/STAGE_REPORT_V25_2026-12-24.md)（NW，216 行，约 13:52 口径；判定以原文为准，本索引不预称）。其后并行新文件留下一轮补收；研究包指针维持 NQ 441 条目口径，本补记不登记新包哈希。

### V24 索引补收（OD 追加，2026-12-24 约 22:07 Asia/Shanghai）

> OD 盘点口径同 LI/MI/NC/NO/NX（排除 `firmware/`、`research/`、
> `backups/`、`artifacts/`、`edk2/`、`tools/` 与
> `__pycache__`）：范围内 364 个文件、6 个未被本索引
> 提及，已 append-only 补入本节，历史正文未改。
> 研究包指针维持 NT 登记的 NQ/V17 441 条目口径
> （11,687,061 B，SHA256
> `201e4896c7fa1617773ea478880e0b135a33f1597e580026167dc1441cdf1276`，
> 本线复算大小/哈希一致），本节不登记新包哈希；同卷快照
> 不满足异地门禁，快照后并行新文件不在包内。候选目录
> `artifacts/kmi-candidate-2026-12-24/` 已有候选构建产物，
> KMI/protected 判定以专门报告原文为准，本索引不预称
> 通过、签名三选一不默认。并行线仍在落盘，时点后新文件
> 不在本节覆盖宣称内，留下一轮补收。静态/合成/抽样/
> 离线样本证据不升级为启动/恢复/真机验证；R-070 6/7
> 仍未满足、R-072 不关闭，探针 NO-GO、产物 UNVERIFIED
> 禁止刷写不变。

#### 汇报/内核专题（V24 补收）

| 文件 | 一句话 |
|---|---|
| [STAGE_REPORT_V26_2026-12-24.md](docs/STAGE_REPORT_V26_2026-12-24.md) | 阶段报告 V26（OA，223 行，约 20:16 口径；判定以原文为准） |
| [KMI_CANDIDATE_BUILD_2026-12-24.md](docs/kernel/KMI_CANDIDATE_BUILD_2026-12-24.md) | 候选 ACK 内核构建与 KMI 对比（89 行；stock/fragment 均 3900/3905、残余 5 个 icc mismatch，fragment 零 CRC 变化） |
| [KMI_COUNTED_BY_ROUTE2_NY_2026-12-24.md](docs/kernel/KMI_COUNTED_BY_ROUTE2_NY_2026-12-24.md) | KMI FAIL-5 清零路线②（NY，92 行；counted_by 强制关草案，未执行重建、待批准，不宣称清零） |
| [PROTECTED_INTERSECTION_NZ_2026-12-24.md](docs/kernel/PROTECTED_INTERSECTION_NZ_2026-12-24.md) | 候选 protected/unprotected 表计数与交集（NZ，139 行；protected 506、unprotected 8858，protected∩4189 unsigned=0，签名三选一仍未定版） |

#### 草案/脚本（V24 补收）

| 文件 | 一句话 |
|---|---|
| [ack-counted-by-off-ny.patch](patches-draft/ack-counted-by-off-ny.patch) | counted_by 强制关 patch 草案（NY，29 行；未应用、未构建，仅 disposable ACK 副本） |
| [check-protected-intersection-nz.py](scripts/check-protected-intersection-nz.py) | protected 交集核查脚本（NZ，214 行；合成自测 4/4，只读解析、输出符号名/计数/哈希） |

#### V24 收尾补记（OD，2026-12-24 约 22:08 Asia/Shanghai）

复核期间并行新落盘 1 件，同批补收：[BRIEFING_V26_2026-12-24.md](docs/BRIEFING_V26_2026-12-24.md)（一页简报 V26，判定以原文为准，本索引不预称）。其后并行新文件留下一轮补收；研究包指针维持 NQ 441 条目口径，本补记不登记新包哈希。

### OF 包指针（OG 追加，2026-12-24 约 23:57 Asia/Shanghai）

> OG append-only 登记 OF 研究包指针，历史正文未改。主机侧，
> 未碰设备。

- 研究包指针更新为 OF/V18 468 条目口径：
  `onyx-linux-research-2026-12-24.tar.gz` 12,509,121 B，
  SHA256
  `0de5e8e04ac949e5868d49be4900e80406985d0a9fe0beafec9d5fe2f4cabf5b`
  （快照 2026-12-24 22:07:30 Asia/Shanghai，NQ/V17 441
  条目 +27/-0，解包校验 468/468 OK，见
  `backups/2026-12-24-parallel-of/`；OG 复算大小/条目/
  哈希一致，根包与备份副本 `cmp` 逐字节一致）。上一包
  NQ/V17 441 条目原件保留于
  `backups/2026-12-24-parallel-nq/`。
- 边界不变：同卷快照不满足异地门禁，快照后并行新文件
  不在包内；专有 `firmware/` 仅 5 个元数据文件入包，
  `tools/` 与 pin 产物树不入包，入包口径仍待显式定版；
  本节仅登记指针，不判定候选 KMI/protected/签名三选一，
  R-070 6/7 仍未满足、R-072 不关闭，探针 NO-GO、产物
  UNVERIFIED 禁止刷写不变。

## 2026-12-25 晨批量记账（主机侧，未碰设备；append-only）

- **FAIL-5 清零（CRC 层）**：用户批准下载官方 Android clang r510928（clang 18.0.0，与原厂一致，`CONFIG_CC_HAS_COUNTED_BY` 消失）重建 ACK r15 stock/fragment 两版（BTF 开、6344 白名单）：两版均 **3905/3905 matched、0 mismatch、0 missing**，kmi-check **PASS 6344/6344**；5 个 icc_* CRC 恢复原厂值，`module_layout=0x4e276f37`；fragment 相对 stock 仍仅 +46 导出、layout-neutral 不变。symvers：stock-r510928 SHA256 `8e168b7f…19f2`、fragment-r510928 `1a51dd9c…8b10`（`artifacts/kmi-candidate-2026-12-24/`，旧 symvers 未覆盖）。只关闭工具链口径；签名三选一（工作假设 (a) 保留 protected 表、未改表、待定版）、CFI type-id、运行时可加载未关闭。
- **Image+CFI**：fragment 版 `make Image` EXIT:0，Image 36,125,184 B SHA256 `53299cab…87e7c9`，header text_offset=0、magic ARMd；CFI 相关 config 与 stock 全同（`CFI_CLANG=y`、CFI_PERMISSIVE 关、`LTO_NONE=y`、`SHADOW_CALL_STACK=y`、`MODULE_SIG_PROTECT=y`），System.map 有 cfi_handler。配置一致≠CFI 运行时兼容已证。
- **UKI v1**：stage1 busybox+dropbear 真件、真实公钥注入，initrd 2,313,248 B `3368d594…709df`，UKI 38,537,216 B `c28d78cd…d167d`，accept-uki **ACCEPT_STATIC_ONLY**（21 项全 PASS），cmdline 含 pstore 双 guard token。无 vendor 模块，仅登录骨架。
- **L0 闭包 63（v2）**：dwc3-msm/ufs_qcom+phy-niobe/充电遥测/按键根，闭包 63 件全 vendor_boot 未签名、OUT 零进入；3,703 条导入 CRC mismatch 0、缺提供方 0，protected 交集 0。initrd v2 4,102,875 B `5a310c5b…28522c`，UKI v2 40,326,656 B `c93bd33d…ebe6`，ACCEPT_STATIC_ONLY。依据 [L0_MODULE_SET_2026-12-25.md](docs/kernel/L0_MODULE_SET_2026-12-25.md)、[L0_RUNTIME_PREREQ_2026-12-25.md](docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md)。
- **v3 供应商 89**：补供应商根 19、闭包 89 件/9,534,904 B，4,870 条导入 CRC mismatch 0、protected 交集 0，`PASS_STATIC_ONLY`；initrd v3 4,580,722 B `a8881c8b…afea10`，UKI v3 40,804,352 B `bb7795d7…ab55d`，ACCEPT_STATIC_ONLY；init 含 deferred 重试与 binding.log 双快照。依据 [L0_SUPPLIER_CLOSURE_V3_2026-12-25.md](docs/kernel/L0_SUPPLIER_CLOSURE_V3_2026-12-25.md)。
- **phy 缺失已解释**：`phy-msm-snps-hs` 接受缺失、不补件不内建——样本全集无此 .ko、原厂/候选 config 均未内建、DT 无 femto 节点、本机 HS PHY 为 eUSB2 已在闭包内，softdep 仅排序提示且本项目 insmod 不消费。从未决残余降级为已解释缺失，不再阻塞 L0 探针准备。依据 [PHY_MSM_SNPS_HS_2026-12-25.md](docs/kernel/PHY_MSM_SNPS_HS_2026-12-25.md)。
- **三门状态**：①候选 KMI CRC 层已闭合，残余签名定版+CFI/运行时未验；②★整镜像/userdata 备份+异地快照未完成（同卷研究包不算异地）；③绑哈希 RAM-only 探针单独授权未给。探针 **NO-GO**，全部产物 UNVERIFIED 禁刷，未碰设备。专有 .ko/Image/UKI/initrd 不入研究包，仅文本/元数据入包。

- **研究包指针（2026-12-25 批量）**：`onyx-linux-research-2026-12-25.tar.gz` 13,087,082 B / **496 条目**（OF 468 +28/-0：L0/PHY/OE 文档 6、check-l0 脚本 1、r510928 symvers/config/compare/kmi-check 10、探针 v1/v2/v3 元数据 11），SHA256 `ca201a7d…de95b`，解包校验 496/496；排除专有 .ko/Image/UKI/initrd、firmware 本体（仅既有 5 元数据）、tools/research/backups。旧包 OF 468 原件保留。本指针为快照后登记，包内看板为快照时点版。同卷非异地，探针 NO-GO 不变。

## 2026-12-25 ★备份/异地/userdata 批量记账（append-only）

- **★A 集采集完成**：经用户打通的 Termux SSH 通道只读采集（未写设备，槽 `_a`，电量 71%），当前槽启动链 7/7 整镜像存 `backups/star-2026-12-25/`，字节数与分区容量逐件相等，`MANIFEST.sha256` 复算 10/10 OK；boot_a `b1bfa462…dd7`、vendor_boot_a `3e8ab871…e7a`、recovery_a `09f9aa5d…02f`、dtbo_a `f95ac015…668`、init_boot_a `c25e82da…4b3`、vbmeta_a `1ba85e86…9f2`、vbmeta_system_a `0c2c9cd8…b19`；boot/vbmeta 设备端二次哈希与 VM 副本一致。依据 [STAR_BACKUP_EXECUTION_PACKAGE_2026-12-25.md](docs/recovery/STAR_BACKUP_EXECUTION_PACKAGE_2026-12-25.md)。
- **B 集仅哈希登记**：persist `6753b29f…aaf`、modemst1 `e00a43a3…5e0`、modemst2 `f45d3631…bde`、fsg `e040d515…ef0`、fsc `30e14955…b58`；内容未进 VM，用户侧加密备份未勾选，★未齐。
- **异地 Drive 加密快照完成**：A 集+研究包 496 条目归档（未加密 112,902,960 B `0a0248b4…9822`）经 gpg AES256 对称加密为 112,903,075 B `c4810f07…854c`，上传用户 Google Drive 私有（shared=false），回读下载大小与 SHA256 逐字节一致，验证副本与未加密 tar 已删，本地 A 集原件保留。解密口令单独保管、未入 chat/记忆/包；口令单副本风险已提示用户抄存。依据 [OFFSITE_SNAPSHOT_PREUPLOAD_2026-12-25.md](docs/recovery/OFFSITE_SNAPSHOT_PREUPLOAD_2026-12-25.md)。
- **userdata 清单与采集停滞**：只读清单完成，核心不可替代集约 4.89 GiB/6,329 文件（DCIM 4.64 GiB、Pictures 259 MiB、Documents 3.3 MiB），Download 10.21 GiB 可选、Android 应用数据 42.1 GiB 默认排除；内容未采。经移动数据+VPN 中继采集耗流量，用户已批准核心集加密采集但执行停滞/待续（速率未实测，推断 4–17 分钟），不得记为已备份。依据 [USERDATA_INVENTORY_2026-12-25.md](docs/recovery/USERDATA_INVENTORY_2026-12-25.md)。
- **三门状态**：①候选 KMI CRC 层已闭合，残余签名定版（工作假设 (a)）+CFI/运行时未验；②★A 集+异地快照已完成，残余 B 集内容用户侧备份+userdata 内容未采，★门未齐；③绑哈希 RAM-only 探针单独授权未给。探针 **NO-GO**，全部产物 UNVERIFIED 禁刷。备份成立不等于恢复已证。

## 2026-12-25 L1 WiFi 三文档批量记账（append-only）

- **L1 闭包 77 件**：根 qca_cld3_wcn7750/cfg80211/mac80211/icnss2 等，闭包 77 件/40,315,306 B，与 L0 v3 重叠 49 件、增量 28 件；6,410 条导入 CRC mismatch 0、缺提供方 0，protected 交集仅 rfkill 15+libarc4 2（假设 (a) 下原厂签名件拒载，须候选替代件，cfg80211 导入 7/7、libarc4 2/2 覆盖且 CRC 相等，本体/precedence 未验）。固件已供给 bd_o10u/wpss.mdt+12 分段等，未决五件（athwlan/athsetup 等）六源无同名。依据 [L1_WIFI_CLOSURE_2026-12-25.md](docs/kernel/L1_WIFI_CLOSURE_2026-12-25.md)。
- **DT/WPSS 实证**：本机 WiFi 是 icnss2 集成路径非 cnss2/PCI（PCIe 基座 disabled、无 cnss 节点）；`qcom,wcn7750` 五轨供应商引用全解析（load 全 0、投票未知），WPSS remoteproc（`qcom,tuna-wpss-pas`，wpss.mdt）加载链结构已证、PAS/TZ 接受度与 glink/WLFW 运行时未证。依据 [L1_WIFI_DT_WPSS_2026-12-25.md](docs/kernel/L1_WIFI_DT_WPSS_2026-12-25.md)。
- **PAS 补入+cnss2 裁剪**：`qcom_q6v5_pas` 原不在 77 件内，补入 +4 件；裁 cnss2 根 -6 件；推荐 L1 组镜像基线 **75 件/38,573,538 B**，5,884 条导入 CRC mismatch 0、protected 交集不变。裁剪为按本机 DT 的推断，运行时按名请求 cnss2 则回滚。依据 [L1_WIFI_PAS_TRIM_2026-12-25.md](docs/kernel/L1_WIFI_PAS_TRIM_2026-12-25.md)。
- **晨间总结**：[MORNING_SUMMARY_2026-12-25.md](docs/MORNING_SUMMARY_2026-12-25.md) 一页汇总三门/残余/待拍板（签名定版、B 集、userdata WiFi 采、探针两段授权）。L0 未通过前不进 L1，探针 **NO-GO**，UNVERIFIED 禁刷不变。

## 2026-12-25 L2蓝牙/btqca构建/L1显示触控/音频预备批量记账（append-only）

- **L2 蓝牙预备**：候选 config BT/BT_QCA/BT_HCIUART+QCA/RFKILL/LIB_ARC4 全 =m，蓝牙栈可由候选自建模块提供，绕开假设 (a) 下原厂 bluetooth 54+btqca 5 protected 拒载面及 device_find_any_child 导入面，不依赖签名三选一定版；固件 ornbtfw10/ornnv10 已供给（TLV 路径用 .tlv 件勿混 .mbn），hmt20 禁用不变。八轨 load 推荐首版填下游值 0+TODO，不发明投票值。L2 未立项。依据 [L2_BLUETOOTH_PREP_2026-12-25.md](docs/hardware/L2_BLUETOOTH_PREP_2026-12-25.md)（SHA256 `4be2dd36…89ea`）。
- **btqca 草案编译验证**：独立 worktree 应用草案 diff（4 文件 +82/−1），r510928 构建 btqca.o/hci_qca.o W=1 rc=0 无警告，strings 实证 orn 模板/qcom,wcn7750-bt/八轨入目标文件；手动 modpost rc=0 零 undefined，btqca.ko 470,736 B `b82a71fa…88b7`、hci_uart.ko 2,112,952 B `6a8b648b…020`，__versions CRC 对 fragment symvers mismatch/缺失 0；dt_binding_check rc=0。只证编译/modpost/binding 静态通过，未签名、load_uA TODO 阻塞不变，草案未进主候选。依据 [BTQCA_WCN7750_BUILD_2026-12-25.md](docs/hardware/BTQCA_WCN7750_BUILD_2026-12-25.md)（SHA256 `8b3f5d89…0fff`）。
- **L1 显示/触控闭包**：符号闭包 93 件/14,497,912 B（91 vendor_boot+2 vendor_dlkm，全未签名），与 L0 v3 重叠 56、增量 37 件；5,545 条导入 CRC mismatch 0、protected 交集 0，假设 (a) 下无拒载件。本机面板 o10u_42_02_0a 身份已证、触控双供固件+THP ini 全 SUPPLIED；阻塞：触控选份 tm/csot 与 strap 电平未证（禁试错加载）、默认面板选择机制未证、msm_drm 四 token 未决、DT 供应商 dispcc_tuna/spi_msm_geni 真增量未补。L0 未通过前不进 L1。依据 [L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md](docs/kernel/L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md)（SHA256 `3c33b4b9…85fdb`）。
- **音频预备**：闭包并集 63 件，CRC/protected 继承全集零面结论，aw882xx_acf 内嵌 monitor 与 sipa.bin 供给实证、adsp mdt 分段完整；H-PD-2 仍 BLOCKED，主阻塞收窄为用户态 pd-mapper/adsprpcd 证据全缺，另 aw PID/ACDB 选套/hal_monitor 运行时未定。音频保持 L2 OUT，L0 静音不变。依据 [AUDIO_PREP_2026-12-25.md](docs/hardware/AUDIO_PREP_2026-12-25.md)（SHA256 `500e949d…cc21`）。
- **三门状态不变**：①KMI CRC 层闭合，残余签名定版+CFI/运行时未验；②★A 集+异地完成，残余 B 集内容+userdata 内容未采；③探针单独授权未给。探针 **NO-GO**，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 L2蓝牙/btqca构建/L1显示触控/音频预备批量记账（append-only）

- **L2 蓝牙预备**：候选 config BT/BT_QCA/BT_HCIUART+QCA/RFKILL/LIB_ARC4 全 =m，蓝牙栈可由候选自建模块提供，绕开假设 (a) 下原厂 bluetooth 54+btqca 5 protected 拒载面及 device_find_any_child 导入面，不依赖签名三选一定版；固件 ornbtfw10/ornnv10 已供给（TLV 路径用 .tlv 件勿混 .mbn），hmt20 禁用不变。八轨 load 推荐首版填下游值 0+TODO，不发明投票值。L2 未立项。依据 [L2_BLUETOOTH_PREP_2026-12-25.md](docs/hardware/L2_BLUETOOTH_PREP_2026-12-25.md)（SHA256 `4be2dd36…89ea`）。
- **btqca 草案编译验证**：独立 worktree 应用草案 diff（4 文件 +82/−1），r510928 构建 btqca.o/hci_qca.o W=1 rc=0 无警告，strings 实证 orn 模板/qcom,wcn7750-bt/八轨入目标文件；手动 modpost rc=0 零 undefined，btqca.ko 470,736 B `b82a71fa…88b7`、hci_uart.ko 2,112,952 B `6a8b648b…020`，__versions CRC 对 fragment symvers mismatch/缺失 0；dt_binding_check rc=0。只证编译/modpost/binding 静态通过，未签名、load_uA TODO 阻塞不变，草案未进主候选。依据 [BTQCA_WCN7750_BUILD_2026-12-25.md](docs/hardware/BTQCA_WCN7750_BUILD_2026-12-25.md)（SHA256 `8b3f5d89…0fff`）。
- **L1 显示/触控闭包**：符号闭包 93 件/14,497,912 B（91 vendor_boot+2 vendor_dlkm，全未签名），与 L0 v3 重叠 56、增量 37 件；5,545 条导入 CRC mismatch 0、protected 交集 0，假设 (a) 下无拒载件。本机面板 o10u_42_02_0a 身份已证、触控双供固件+THP ini 全 SUPPLIED；阻塞：触控选份 tm/csot 与 strap 电平未证（禁试错加载）、默认面板选择机制未证、msm_drm 四 token 未决、DT 供应商 dispcc_tuna/spi_msm_geni 真增量未补。L0 未通过前不进 L1。依据 [L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md](docs/kernel/L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md)（SHA256 `3c33b4b9…85fdb`）。
- **音频预备**：闭包并集 63 件，CRC/protected 继承全集零面结论，aw882xx_acf 内嵌 monitor 与 sipa.bin 供给实证、adsp mdt 分段完整；H-PD-2 仍 BLOCKED，主阻塞收窄为用户态 pd-mapper/adsprpcd 证据全缺，另 aw PID/ACDB 选套/hal_monitor 运行时未定。音频保持 L2 OUT，L0 静音不变。依据 [AUDIO_PREP_2026-12-25.md](docs/hardware/AUDIO_PREP_2026-12-25.md)（SHA256 `500e949d…cc21`）。
- **三门状态不变**：①KMI CRC 层闭合，残余签名定版+CFI/运行时未验；②★A 集+异地完成，残余 B 集内容+userdata 内容未采；③探针单独授权未给。探针 **NO-GO**，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 NixOS minimal/stage1接线批量记账（append-only）

- **NixOS minimal 断言清零**：公钥单源落地——新建真源 `nixos/hosts/onyx-minimal/authorized-keys.txt`（SHA256 `458d1e23…6892`，真实公钥 `muse-<termux-host>`，与探针 initrd 同钥，私钥未入仓），`authorized-keys.nix` 降为转发层；便携 Nix 2.36.1 求值 1534 条断言失败 **2→0**（余 2 条既有 UNVERIFIED 警告），toplevel drvPath 求值成功。可达子集 aarch64 dropbear 2026.95+busybox 1.37.0 substitute 构建 rc=0。依据 [NIXOS_MINIMAL_BUILD_2026-12-25.md](docs/nixos/NIXOS_MINIMAL_BUILD_2026-12-25.md)（SHA256 `8c3e6cc0…dcb6`）。
- **全构建不可达**：toplevel dry-run 244 derivations 待建+408 paths 待拉（428 MiB/解包 1.6 GiB）；本机无 aarch64 builder（platform mismatch 实测）、tmpfs/内存上限、且建成也只是 generic 内核+占位 rootfs 证明不了启动。推荐等 aarch64 原生/远程 builder，无 builder 前不强行全构建。
- **stage1 单源接线**：`package-probe-image.py` 三入口省略 `--authorized-keys` 时默认读仓内真源 txt，显式路径优先，真源缺失 fail-closed；自测 **79/79 PASS**，真源去注释与现用公钥逐字节相等。未重组 UKI，v3 哈希 `bb7795d7…55d` 不变；预期漂移：v3 内钥为纯钥行、真源含 2 行注释，现无 flag 对 v3 跑 accept-uki 仅 L3 字节项 FAIL（钥相同），下次重组注入真源全文转绿并重新登记哈希，探针按 v3 授权须知此项。单钥警告保留，是否加备用钥待用户定。依据 [STAGE1_KEY_WIRING_2026-12-25.md](docs/nixos/STAGE1_KEY_WIRING_2026-12-25.md)（SHA256 `e647567e…cd06a`）。
- **三门状态不变**：①KMI CRC 层闭合，残余签名定版+CFI/运行时未验；②★A 集+异地完成，残余 B 集内容+userdata 内容未采；③探针单独授权未给。探针 **NO-GO**，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 V23 补收（append-only）

- [PROBE_AUTHORIZATION_PACKAGE_2026-12-25.md](docs/boot-chain/PROBE_AUTHORIZATION_PACKAGE_2026-12-25.md) SHA256 `73656913…e203` — 探针授权包（待拍板，NO-GO）。
- [PROBE_TWO_STAGE_P04_2026-12-25.md](docs/boot-chain/PROBE_TWO_STAGE_P04_2026-12-25.md) SHA256 `d305bfb4…b070` — P-04 两段式冻结。
- [SIGNING_DECISION_OE_2026-12-24.md](docs/kernel/SIGNING_DECISION_OE_2026-12-24.md) SHA256 `7ca57b6d…aa43` — 签名三选一决策材料（未定版，工作假设 (a)）。
- [SIGN_FILE_ROUNDTRIP_SYNTH_2026-12-25.md](docs/kernel/SIGN_FILE_ROUNDTRIP_SYNTH_2026-12-25.md) SHA256 `a3dad7c9…e95b` — sign-file 合成验证（文件层）。
- [CONSISTENCY_V23_2026-12-25.md](docs/audit/CONSISTENCY_V23_2026-12-25.md) — 一致性审计 V23。
- 研究包现行指针：`onyx-linux-research-2026-12-25.tar.gz` 513 条目 / 13,133,578 B / SHA256 `851c3d42…1355`（取代 496/510 登记）。
- `nixos/hosts/onyx-minimal/authorized-keys.nix` 现行 SHA256 `c0a32081…a95a`（旧登记 `b7f8ff01…840c` 已失效，功能不变）。

## 2026-12-25 传感器预备补收（append-only）

- [SENSORS_FP_NFC_PREP_2026-12-25.md](docs/hardware/SENSORS_FP_NFC_PREP_2026-12-25.md) SHA256 `20230276…ddf8` — 传感器/指纹/NFC 闭包与阻塞分级（L2 预备/后置/排除）。
- V23 修复确认：[CONSISTENCY_V23_2026-12-25.md](docs/audit/CONSISTENCY_V23_2026-12-25.md) §6 漂移已修（双索引补收/指针更新/根看板回填/offsite sums），R-072 未关闭。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 514 条目（513+传感器预备清单，含本节记账回填；整包哈希以当批汇报登记为准，取代 513 登记）。

- 2026-12-25 签名 (a) 定版：[DECISION_LOG.md](DECISION_LOG.md) 同日节（探针/L0 保留 protected 表，L1/L2 前再议 b/c）。

- [PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md)：探针第一段执行包（已授权待执行）。

## 2026-12-25 相机/基带/GPU/B集/探针补收（append-only）

- [CAMERA_PREP_2026-12-25.md](docs/hardware/CAMERA_PREP_2026-12-25.md) SHA256 `87a85d01…228be` — 相机闭包 67 件与阻塞分级（RAW 后置/可用排除）。
- [MODEM_CELLULAR_PREP_2026-12-25.md](docs/hardware/MODEM_CELLULAR_PREP_2026-12-25.md) SHA256 `9c4b277c…7ae76` — 基带并集 77 件与阻塞分级（只读前置/移动数据后置/语音排除）。
- [GPU_PREP_2026-12-25.md](docs/hardware/GPU_PREP_2026-12-25.md) SHA256 `cdd735ce…a9f87` — Adreno 825 Mesa 缺口/kgsl 闭包/固件供给/M0 A-B 材料。
- [PROBE_STAGE1_FD_AUTHORIZATION_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_FD_AUTHORIZATION_2026-12-25.md) SHA256 `531b2825…4afe` — 探针第一段授权一页纸。
- B 集加密件 `onyx-bset.tar.gz.gpg` 17,030,865 B SHA256 `a93832d2…5238`（Drive 私有+VM 副本 `backups/bset-2026-12-25/`，明文未入包/未落 VM）；签名 (a) 定版见 DECISION_LOG，探针第一段已授权待执行。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 519 条目（514+相机/基带/GPU/探针授权/探针执行包，含本批记账回填；整包哈希以当批汇报登记为准，取代 514 登记）。

## 2026-12-25 电源预备补收（append-only）

- [POWER_PREP_2026-12-25.md](docs/hardware/POWER_PREP_2026-12-25.md) SHA256 `283d7ff8…694d1` — 电源/suspend/充电闭包 55 件与阻塞分级（遥测+guard L0 IN、suspend L2/G6、快充 OUT、无线排除）。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 520 条目（519+电源预备清单，含本批记账回填；整包哈希以当批汇报登记为准，取代 519 登记）。

## 2026-12-25 SBOM 接线补收（append-only）

- [CI_SBOM_PREP_2026-12-25.md](docs/ci/CI_SBOM_PREP_2026-12-25.md) SHA256 `f741ae09…7012` — SBOM manifest 转换与回归接线（§6）。
- `docs/ci/sbom-manifest.json`（68 条）+ `scripts/generate-sbom.py`（自测 13/13）入包；回归 105/0/17。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 523 条目（520+3，含本批记账回填；整包哈希以当批汇报登记为准，取代 520 登记）。

## 2026-12-25 上游预备补收（append-only）

- [UPSTREAM_PREP_2026-12-25.md](docs/UPSTREAM_PREP_2026-12-25.md) SHA256 `1f1d9891…0c44d` — 上游贡献预备清单 U1–U5（预备 only，对外逐项批准）。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 524 条目（523+1，含本批记账回填；整包哈希以当批汇报登记为准，取代 523 登记）。

## 2026-12-25 LSM/SiPolicy 决策材料补收（append-only）

- [LSM_ABC_DECISION_2026-12-25.md](docs/nixos/LSM_ABC_DECISION_2026-12-25.md) SHA256 `093ab926…433` — LSM A/B/C 决策材料（推荐 A 显式 bpf-only，第二段授权前定版）。
- [SIPOLICY_PSTORE_DECISION_2026-12-25.md](docs/boot-chain/SIPOLICY_PSTORE_DECISION_2026-12-25.md) SHA256 `407b65b4…0ed` — SiPolicy A/B 与 pstore 双 guard 决策材料（推荐 A+双 guard，第二段授权前定版）。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 526 条目（524+2，含本批记账回填；整包哈希以当批汇报登记为准，取代 524 登记）。

## 2026-12-25 备用钥双钥方案补收（append-only）

- [SPARE_KEY_DUAL_2026-12-25.md](docs/nixos/SPARE_KEY_DUAL_2026-12-25.md) SHA256 `f32a19c0…653c` — 双钥备用公钥方案（备用钥已生成、注入设计、故障域警告，待定版）。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 527 条目（526+1，含本批记账回填；整包哈希以当批汇报登记为准，取代 526 登记）。

## 2026-12-25 aarch64 builder 方案材料补收（append-only）

- [AARCH64_BUILDER_OPTIONS_2026-12-25.md](docs/nixos/AARCH64_BUILDER_OPTIONS_2026-12-25.md) SHA256 `f7a4a3ba…7a9e` — aarch64 builder 免费方案调研（推荐 nixbuild.net 首验，待用户拍板）。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 528 条目（527+1，含本批记账回填；整包哈希以当批汇报登记为准，取代 527 登记）。

- DECISION_LOG 2026-12-25 LSM/SiPolicy/pstore 定版节 — 三项决策关闭，第二段授权前仅余 `panic=` 秒数附带确认。

- 登记漂移修正指针（2026-12-25，伊蕾娜审阅）：[CONSISTENCY_V23_2026-12-25.md](docs/audit/CONSISTENCY_V23_2026-12-25.md) 已入研究包；研究包现行指针 529 条目（528+V23，含本批回填，取代 528 登记）；顶层标题日期为创建日期、五看板同文节为重复登记（指针以双索引为准）、RISK「至少 72 条」为编号上限口径。

- [PROBE_UKI_V4_LSM_2026-12-25.md](docs/kernel/PROBE_UKI_V4_LSM_2026-12-25.md) `e037a351…40a9` — UKI v4 重组（lsm=bpf+公钥真源全文+marker-4，89 件不变），UKI `c4c84aed…83f1b` ACCEPT_STATIC_ONLY 17/17，第二段授权绑新哈希，v3 保留。

- 研究包指针更新：530 条目（529+UKI v4 文档，含本批回填；整包哈希以当批汇报为准，取代 529 登记）。

- [STAGE2_LSM_BPF_2026-12-25.md](docs/nixos/STAGE2_LSM_BPF_2026-12-25.md) `1bdbbb44…a46bc` — stage2 security.lsm=["bpf"] 落地（onyx-hardware.nix `74e99c6b…07c`），求值断言 1534/0，与 UKI v4 对齐；toplevel xattr 阻塞。
- [NOON_SUMMARY_2026-12-25.md](docs/NOON_SUMMARY_2026-12-25.md) `d4da4c23…d9c07` — 正午一页总结（上午定版/B 集/探针授权/三门/待拍板）。
- 研究包指针更新：532 条目（530+stage2 lsm 文档+正午总结，含本批回填；整包哈希以当批汇报为准，取代 530 登记）。

- [MESA825_OVERLAY_DRAFT_2026-12-25.md](docs/hardware/MESA825_OVERLAY_DRAFT_2026-12-25.md) `6315f933…984` — Mesa 825 overlay 草案物化（patch `4231f677…5f0` + mesa-onyx.nix `df04bfd9…88a`，未接线，求值差集恰一件、mesonFlags 相等）；M0 未定版。
- 研究包指针更新：535 条目（532+Mesa 草案文档+overlay 两件，含本批回填；整包哈希以当批汇报为准，取代 532 登记）。

- [CI_LOCAL_CRON_2026-12-25.md](docs/ci/CI_LOCAL_CRON_2026-12-25.md) `cef9c4cf…d8` — CI 本地 cron 化静态回归（入口脚本+crontab 示例，自测 6/6、全量 107/0/17）。
- 研究包指针更新：538 条目（535+CI 本地化三件，含本批回填；整包哈希以当批汇报为准，取代 535 登记）。

- [CONSISTENCY_V24_2026-12-25.md](docs/audit/CONSISTENCY_V24_2026-12-25.md) `20aa73b9…2d3a` — V24 轻量审计全绿（证据哈希 60/0/1、回归 107/0/17、链接 2282/0、docs 284/284）；V23-01/02 指针层与 V23-04/08 关闭，R-072 结构未关闭。
- 研究包指针更新：539 条目（538+V24，含本批回填；整包哈希以当批汇报为准，取代 538 登记）。

- [PROBE_STAGE1_PREFLIGHT_SYNTH_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_PREFLIGHT_SYNTH_2026-12-25.md) `55ed5f66…63b` — 探针第一段主机侧预检合成演练（预检门+判读，自测 23/23）；第一段待主机执行、第二段未授权。
- 研究包指针更新：541 条目（539+预检演练文档+脚本，含本批回填；整包哈希以当批汇报为准，取代 539 登记）。

- [USERDATA_COLLECT_WIFI_USB_DRAFT_2026-12-25.md](docs/recovery/USERDATA_COLLECT_WIFI_USB_DRAFT_2026-12-25.md) `d593006a…71fe` — userdata WiFi/USB 采集草案（rsync 断点续传/adb pull 备选、manifest+gpg 收尾）；★门 userdata 待 WiFi/USB 执行。
- 研究包指针更新：543 条目（541+userdata 草案文档+脚本，含本批回填；整包哈希以当批汇报为准，取代 541 登记）。

- [AFTERNOON_SUMMARY_2026-12-25.md](docs/AFTERNOON_SUMMARY_2026-12-25.md) `6a25bf9e…585a` — 下午总结一页纸（正午后增量汇总+待拍板合并清单附推荐）；三门/NO-GO 不变。
- 研究包指针更新：544 条目（543+下午总结，含本批回填；整包哈希以当批汇报为准，取代 543 登记）。

- [PROBE_UKI_V5_DUALKEY_DRAFT_2026-12-25.md](docs/kernel/PROBE_UKI_V5_DUALKEY_DRAFT_2026-12-25.md) `6d806bbb…aa39` — 双钥 UKI v5 草案设计与静态校验（相对 v4 仅双钥+marker）；启用待定版，第二段仍绑 v4。
- 研究包指针更新：545 条目（544+v5 草案文档，含本批回填；整包哈希以当批汇报为准，取代 544 登记）。

- [BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md](docs/nixos/BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md) `58360f99…8fe` — aarch64 builder 首验执行清单细化（nixbuild.net 首验推荐、备选 GitHub Actions/Oracle A1）；注册待用户拍板。
- 研究包指针更新：546 条目（545+builder 清单，含本批回填；整包哈希以当批汇报为准，取代 545 登记）。

- [UPSTREAM_U2_ONYX_TOML_ISSUE_DRAFT_2026-12-25.md](docs/UPSTREAM_U2_ONYX_TOML_ISSUE_DRAFT_2026-12-25.md) `b696e467…7894` — 上游 U2 Issue 草稿细化（四问、PR 预备单行）；发送待用户逐项批准，建议 U2 先行。
- 研究包指针更新：547 条目（546+U2 草稿，含本批回填；整包哈希以当批汇报为准，取代 546 登记）。

- [L1_WIFI_FIRMWARE_SUPPLY_RECHECK_2026-12-25.md](docs/kernel/L1_WIFI_FIRMWARE_SUPPLY_RECHECK_2026-12-25.md) `8aded959…9828` — L1 WiFi 固件供给复核（已供给逐件在场、闭包外三件只登记存在性）；R-070 未满足，L0 通过前不进 L1。
- 研究包指针更新：548 条目（547+WiFi 固件复核，含本批回填；整包哈希以当批汇报为准，取代 547 登记）。

- [BTQCA_LOAD_UA_RECHECK_2026-12-25.md](docs/hardware/BTQCA_LOAD_UA_RECHECK_2026-12-25.md) `090901af…8cc2` — btqca load_uA 公开依据复核（维持 0+TODO，L2 查 allow-set-load）；L0 通过前不进 L2。
- 研究包指针更新：549 条目（548+btqca 复核，含本批回填；整包哈希以当批汇报为准，取代 548 登记）。

- [TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md](docs/hardware/TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md) `a6b29c37…183d` — 触控固件选份复核（阻塞降为 GPIO27 电平一采即定）；L0 触控 OUT，L1 显示/触控前采集。
- 研究包指针更新：550 条目（549+触控复核，含本批回填；整包哈希以当批汇报为准，取代 549 登记）。

- [AUDIO_HPD2_USERSPACE_RECHECK_2026-12-25.md](docs/hardware/AUDIO_HPD2_USERSPACE_RECHECK_2026-12-25.md) `6fbb526f…d9358` — 音频 H-PD-2 用户态复核（阻塞降为有件无 onyx 数据，残余清单五项）；H-PD-2 仍 BLOCKED，音频 L2 OUT，L0 通过前不进 L2。
- 研究包指针更新：551 条目（550+音频复核，含本批回填；整包哈希以当批汇报为准，取代 550 登记）。

- [SENSORS_L2_PREP_RECHECK_2026-12-25.md](docs/hardware/SENSORS_L2_PREP_RECHECK_2026-12-25.md) `1f30e4a7…d593` — 传感器 L2 预备复核（阻塞降级、残余清单）；传感器 L2 可预备、L0 OUT，L0 通过前不进 L2。
- 研究包指针更新：552 条目（551+传感器复核，含本批回填；整包哈希以当批汇报为准，取代 551 登记）。

- [MODEM_READONLY_ENUM_RECHECK_2026-12-25.md](docs/hardware/MODEM_READONLY_ENUM_RECHECK_2026-12-25.md) `856c56ec…d30` — 基带只读枚举预备复核（六门销账清单、NV 写面定版前置）；基带 L0/L1 OUT，只读枚举未来单独立项，L0 通过前不进。
- 研究包指针更新：553 条目（552+基带复核，含本批回填；整包哈希以当批汇报为准，取代 552 登记）。

- [CAMERA_RAW_DEFERRED_RECHECK_2026-12-25.md](docs/hardware/CAMERA_RAW_DEFERRED_RECHECK_2026-12-25.md) `6f99b831…21b0` — 相机 RAW 后置复核（五前置销账清单、计数归属更正）；RAW 单独立项 L2 后评估，可用相机排除，L0 通过前不进。
- 研究包指针更新：554 条目（553+相机复核，含本批回填；整包哈希以当批汇报为准，取代 553 登记）。

- [POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md](docs/hardware/POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md) `ab32c7f1…babd9c` — 电源遥测标定预备复核（落地缺口、标定协议清单）；遥测+guard L0 IN 待标定，suspend/快充 OUT，L0 通过前不进。
- 研究包指针更新：555 条目（554+电源复核，含本批回填；整包哈希以当批汇报为准，取代 554 登记）。

- [BATTERY_GUARD_SERVICE_DRAFT_2026-12-25.md](docs/hardware/BATTERY_GUARD_SERVICE_DRAFT_2026-12-25.md) `4d9fbe4d…673` — battery-guard NixOS 服务单元物化草案（落地缺口补齐至草案、接线与标定前置）；遥测+guard L0 IN 待标定，suspend/快充 OUT，L0 通过前不进。
- 研究包指针更新：558 条目（555+battery-guard 草案文档与模块两件，含本批回填；整包哈希以当批汇报为准，取代 555 登记）。

- [NFC_DEFERRED_RECHECK_2026-12-25.md](docs/hardware/NFC_DEFERRED_RECHECK_2026-12-25.md) `99e0d0a4…9057` — NFC 后置清单复核（开工前置销账清单、绑定不匹配定性）；单独立项后置、L0 OUT，L0 通过前不进。
- 研究包指针更新：559 条目（558+NFC 复核，含本批回填；整包哈希以当批汇报为准，取代 558 登记）。

- [PANEL_SELECTION_RECHECK_2026-12-25.md](docs/hardware/PANEL_SELECTION_RECHECK_2026-12-25.md) `72dca86e…6251` — 显示面板选择机制复核（L1 参数定版前置、cmdline 一采闭合）；L0 不加载 msm_drm，L1 前定版，L0 通过前不进。
- 研究包指针更新：560 条目（559+面板复核，含本批回填；整包哈希以当批汇报为准，取代 559 登记）。

- [CONSISTENCY_V25_2026-12-25.md](docs/audit/CONSISTENCY_V25_2026-12-25.md) `87183abf…f0` — 一致性审计 V25（索引并集口径、重复记账存量、R-072 一代滞后结构）；只报不改，三门/NO-GO 不变。
- 研究包指针更新：561 条目（560+V25，含本批回填；整包哈希以当批汇报为准，取代 560 登记）。

- [SUMMARY_1300_2026-12-25.md](docs/SUMMARY_1300_2026-12-25.md) `d9a71912…db0b` — 13 点阶段小结（增量汇总与待拍板清单）；主机侧自动补线，真机动作等单独授权。
- 研究包指针更新：562 条目（561+13 点小结，含本批回填；整包哈希以当批汇报为准，取代 561 登记）。

- [GPU_KGSL_CLOSURE_RECHECK_2026-12-25.md](docs/hardware/GPU_KGSL_CLOSURE_RECHECK_2026-12-25.md) `a5f1b331…acff9` — GPU kgsl 闭包复核（M0 定版前置、精确取件与 vermagic 登记）；L0 GPU 硬件渲染 OUT，L0 通过前不进。
- 研究包指针更新：563 条目（562+GPU 复核，含本批回填；整包哈希以当批汇报为准，取代 562 登记）。

- [L0_CLOSURE_RECHECK_2026-12-25.md](docs/kernel/L0_CLOSURE_RECHECK_2026-12-25.md) `6f67cebc…d7ae` — L0 闭包复核（DT 合并与探针实测前置）；L0 通过前不进 L1。
- 研究包指针更新：564 条目（563+L0 复核，含本批回填；整包哈希以当批汇报为准，取代 563 登记）。

- [KMI_SIGNING_A_RESIDUAL_RECHECK_2026-12-25.md](docs/kernel/KMI_SIGNING_A_RESIDUAL_RECHECK_2026-12-25.md) `5360ed90…04c4` — KMI 签名 (a) 残余复核（(b)/(c) 保留至 L1/L2 前）；探针/L0 代价零不等于运行时已验。
- 研究包指针更新：565 条目（564+KMI 复核，含本批回填；整包哈希以当批汇报为准，取代 564 登记）。

- [RECOVERY_BACKBONE_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_BACKBONE_RECHECK_2026-12-25.md) `a0bb7516…ffd3` — 恢复骨干清单复核（userdata/口令抄存/通道演练前置）；官方包为恢复骨干、第三方 recovery 仅辅助，实刷须单独授权。
- 研究包指针更新：566 条目（565+恢复复核，含本批回填；整包哈希以当批汇报为准，取代 565 登记）。

- [RECOVERY_STATUS.md](RECOVERY_STATUS.md) 漂移回填节 — 恢复口径以最新节为准（userdata/口令抄存/通道演练前置）；官方包为恢复骨干、第三方 recovery 仅辅助，实刷须单独授权。
- 研究包指针更新：566 条目（无新增文件，RECOVERY_STATUS 与五看板回填含本批；整包哈希以当批汇报为准，取代 566 上一批登记）。

- [UEFI_FD_STATIC_RECHECK_2026-12-25.md](docs/boot-chain/UEFI_FD_STATIC_RECHECK_2026-12-25.md) `368f7678…b20` — UEFI FD 静态复核（探针第一段执行前置）；授权绑定未变不等于运行时已验。
- 研究包指针更新：567 条目（566+FD 复核，含本批回填；整包哈希以当批汇报为准，取代 566 登记）。

- [UKI_V4_STATIC_RECHECK_2026-12-25.md](docs/kernel/UKI_V4_STATIC_RECHECK_2026-12-25.md) `f600c4ce…533` — UKI v4 静态复核（探针第二段授权前置）；授权绑定未变不等于运行时已验。
- 研究包指针更新：568 条目（567+UKI 复核，含本批回填；整包哈希以当批汇报为准，取代 567 登记）。

- [NIXOS_MINIMAL_EVAL_RECHECK_2026-12-25.md](docs/nixos/NIXOS_MINIMAL_EVAL_RECHECK_2026-12-25.md) `2fb7f2e8…00f` — NixOS minimal 求值复核（builder 首验前置）；求值对齐不等于可构建/可启动。
- 研究包指针更新：569 条目（568+NixOS 复核，含本批回填；整包哈希以当批汇报为准，取代 568 登记）。

- [RISK_R064_R072_RECHECK_2026-12-25.md](docs/risk/RISK_R064_R072_RECHECK_2026-12-25.md) `0b19c1b2…ef84` — R-064 至 R-072 风险复核（L1/L2 与运行时残余前置）；降残余不等于整体关闭。
- 研究包指针更新：570 条目（569+风险复核，含本批回填；整包哈希以当批汇报为准，取代 569 登记）。

- [FIRMWARE_SUPPLY_R070_RECHECK_2026-12-25.md](docs/risk/FIRMWARE_SUPPLY_R070_RECHECK_2026-12-25.md) `fcfd6298…9ed` — R-070 固件供给复核（L1/L2 固件供给前置）；供给存在不等于运行时加载，计数须注明口径。
- 研究包指针更新：571 条目（570+R-070 复核，含本批回填；整包哈希以当批汇报为准，取代 570 登记）。

- [PARTITION_PL_GATES_RECHECK_2026-12-25.md](docs/recovery/PARTITION_PL_GATES_RECHECK_2026-12-25.md) `8d31f1f3…e5c6` — 分区 PL 门复核（划区评审前置）；设计取值不等于已验证布局，任一门未满足不得评审实施。
- 研究包指针更新：572 条目（571+PL 复核，含本批回填；整包哈希以当批汇报为准，取代 571 登记）。

- [DECISION_LOG_FINALIZED_RECHECK_2026-12-25.md](docs/audit/DECISION_LOG_FINALIZED_RECHECK_2026-12-25.md) `f7d47ca0…edbb` — 决策日志定版项复核（拍板/未定版边界前置）；草案与推荐不等于定版，引用决策须以日志尾节+本文为准。
- 研究包指针更新：573 条目（572+决策复核，含本批回填；整包哈希以当批汇报为准，取代 572 登记）。

- [SUMMARY_1330_2026-12-25.md](docs/SUMMARY_1330_2026-12-25.md) `12db5bfb…a73` — 13 点半阶段小结（状态汇总前置）；小结不替代所引复核原文，引用结论须回溯原文。
- 研究包指针更新：574 条目（573+13 点半小结，含本批回填；整包哈希以当批汇报为准，取代 573 登记）。

- [CONSISTENCY_V26_2026-12-25.md](docs/audit/CONSISTENCY_V26_2026-12-25.md) `545d5ec3…a6a9` — 一致性审计 V26（索引覆盖与指针口径前置）；引用覆盖率须按双索引并集口径，勿称每份 docs 均入 EVIDENCE。
- 研究包指针更新：575 条目（574+V26，含本批回填；整包哈希以当批汇报为准，取代 574 登记）。

- [SBOM_MANIFEST_RECHECK_2026-12-25.md](docs/ci/SBOM_MANIFEST_RECHECK_2026-12-25.md) `bba5e3c7…9b43` — SBOM 清单复核（CI/公开边界前置）；清单确定性不等于物料完备或许可证合规，覆盖增量待集成批定版。
- 研究包指针更新：576 条目（575+SBOM 复核，含本批回填；整包哈希以当批汇报为准，取代 575 登记）。

- [SBOM.md](SBOM.md) `bb304c21…ca12` — SBOM 口径漂移回填节（CI/公开边界前置）；清单确定性不等于物料完备或许可证合规，引用 SBOM 现行口径以尾节回填为准。
- 研究包指针更新：576 条目（无新增文件，含本批回填，条目清单与上批逐项一致；整包哈希以当批汇报为准，取代上批登记）。

- [ROADMAP_S_STAGES_RECHECK_2026-12-25.md](docs/audit/ROADMAP_S_STAGES_RECHECK_2026-12-25.md) `709b3e8b…d3cd` — 路线图 S 阶段复核（阶段位置引用前置）；引用阶段位置须以本文+看板现行口径为准，不得单独引 ROADMAP §9–§18。
- 研究包指针更新：577 条目（576+路线图复核，含本批回填；整包哈希以当批汇报为准，取代 576 登记）。

- [docs/ROADMAP.md](docs/ROADMAP.md) `912fc2c2…d0be` — §19 现行口径补节（阶段位置引用前置）；引用阶段位置以 §19+看板现行口径为准，§9–§18 仅作时点历史。
- 研究包指针更新：577 条目（无新增文件，含本批回填，条目清单与上批逐项一致；整包哈希以当批汇报为准，取代上批登记）。

- [ELAINA_BUILDER_MESA_2026-12-25.md](docs/ELAINA_BUILDER_MESA_2026-12-25.md) `48bfca8c…83e2` — 伊蕾娜 builder/Mesa 结论落盘（builder/CI 公开/M0 拍板前置）；引用须标伊蕾娜核查转达，不得当本地实测，nixbuild.net 额度以一次性口径为准。
- 研究包指针更新：578 条目（577+伊蕾娜结论，含本批回填；整包哈希以当批汇报为准，取代 577 登记）。

- [BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md](docs/nixos/BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md) `e3171ce4…9cd8` — nixbuild 口径回填节（builder 拍板前置）；引用额度须标伊蕾娜核查转达并以一次性口径为准，不得按月度刷新规划。
- 研究包指针更新：578 条目（无新增文件，含本批回填，条目清单与上批逐项一致；整包哈希以当批汇报为准，取代上批登记）。

- [ELAINA_MU_SILICIUM_2026-12-25.md](docs/ELAINA_MU_SILICIUM_2026-12-25.md) `13e4329d…8076` — 伊蕾娜 Mu-Silicium 结论落盘（上游贡献前置）；引用须标伊蕾娜核查转达，不得当本地实测，查不到先例不得称不存在。
- 研究包指针更新：579 条目（578+伊蕾娜 Mu 结论，含本批回填；整包哈希以当批汇报为准，取代 578 登记）。

- [ELAINA_POSTMARKETOS_2026-12-25.md](docs/ELAINA_POSTMARKETOS_2026-12-25.md) `736b345e…1706` — 伊蕾娜 postmarketOS 结论落盘（pmOS 路线前置）；引用须标伊蕾娜核查转达，不得当本地实测，查不到支持不得称不存在。
- 研究包指针更新：580 条目（579+伊蕾娜 pmOS 结论，含本批回填；整包哈希以当批汇报为准，取代 579 登记）。

- [ELAINA_FIRMWARE_2026-12-25.md](docs/ELAINA_FIRMWARE_2026-12-25.md) `066e2531…b767` — 伊蕾娜 firmware 结论落盘（GPU/firmware 发布面前置）；引用须标伊蕾娜核查转达，不得当本地实测，查不到公开来源不得称不存在、A830 不得替代 A825。
- 研究包指针更新：581 条目（580+伊蕾娜 firmware 结论，含本批回填；整包哈希以当批汇报为准，取代 580 登记）。

- [ELAINA_MOBILE_NIXOS_2026-12-25.md](docs/ELAINA_MOBILE_NIXOS_2026-12-25.md) `539620c5…359e` — 伊蕾娜 mobile-nixos 结论落盘（NixOS 路线前置）；引用须标伊蕾娜核查转达，不得当本地实测，查不到条目不得称不存在。
- 研究包指针更新：582 条目（581+伊蕾娜 mobile 结论，含本批回填；整包哈希以当批汇报为准，取代 581 登记）。

- [ELAINA_ABL_UKI_2026-12-25.md](docs/ELAINA_ABL_UKI_2026-12-25.md) `6af1c962…4e7` — 伊蕾娜 ABL/UKI 结论落盘（探针判读与 UKI 路线前置）；引用须标伊蕾娜核查转达，不得当本地实测，Poco F7 先例不得当国行本机实证、peridot header 不得套用 onyx。
- 研究包指针更新：583 条目（582+伊蕾娜 ABL/UKI 结论，含本批回填；整包哈希以当批汇报为准，取代 582 登记）。

- [ELAINA_UPSTREAMING_2026-12-25.md](docs/ELAINA_UPSTREAMING_2026-12-25.md) `a712aae9…b1aa` — 伊蕾娜上游化结论落盘（主线迁移前置）；引用须标伊蕾娜核查转达，不得当本地实测，SM8750 节奏不得推断 SM8735 时间表、查不到表态不得称不存在。
- 研究包指针更新：584 条目（583+伊蕾娜上游化结论，含本批回填；整包哈希以当批汇报为准，取代 583 登记）。

- [ELAINA_AUDIO_WIRELESS_2026-12-25.md](docs/ELAINA_AUDIO_WIRELESS_2026-12-25.md) `d5e13b89…7ea` — 伊蕾娜音频/WiFi/蓝牙结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，公开查不到芯片不得称本地未知（样本 WCN7750）、相邻型号不得推断 onyx 可驱动。
- 研究包指针更新：585 条目（584+伊蕾娜音频无线结论，含本批回填；整包哈希以当批汇报为准，取代 584 登记）。

- [ELAINA_DISPLAY_POWER_2026-12-25.md](docs/ELAINA_DISPLAY_POWER_2026-12-25.md) `9c1b3efa…5041` — 伊蕾娜显示/触控+电源结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，公开查不到面板/触控不得称本地未知（本地面板 `mdss_dsi_o10u_42_02_0a_dsc_vid`/NT38771）、相邻平台不得推断 onyx 可驱动。
- 研究包指针更新：586 条目（585+伊蕾娜显示电源结论，含本批回填；整包哈希以当批汇报为准，取代 585 登记）。

- [ELAINA_UFS_USB_2026-12-25.md](docs/ELAINA_UFS_USB_2026-12-25.md) `8343c493…9282` — 伊蕾娜 UFS/USB 结论落盘（L0 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，参考板/Pad 3 先例不得推断 onyx 可驱动、SM8750 PHY 表不得套 SM8735。
- 研究包指针更新：587 条目（586+伊蕾娜 UFS/USB 结论，含本批回填；整包哈希以当批汇报为准，取代 586 登记）。

- [ELAINA_CAMERA_SENSORS_2026-12-25.md](docs/ELAINA_CAMERA_SENSORS_2026-12-25.md) `46eab013…3bc0` — 伊蕾娜相机/传感器结论落盘（L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，国行主摄以本地样本 IMX882 为准、LYT-600 未证实不得立项，相邻平台 CAMSS 节奏不得推断 onyx 可驱动。
- 研究包指针更新：588 条目（587+伊蕾娜相机传感器结论，含本批回填；整包哈希以当批汇报为准，取代 587 登记）。

- [ELAINA_MODEM_GNSS_2026-12-25.md](docs/ELAINA_MODEM_GNSS_2026-12-25.md) `6a51fa19…c83` — 伊蕾娜 modem/GNSS 结论落盘（L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，相邻平台 IPA/蜂窝节奏不得推断 onyx 可用、语音/IMS 排除不变。
- 研究包指针更新：589 条目（588+伊蕾娜 modem/GNSS 结论，含本批回填；整包哈希以当批汇报为准，取代 588 登记）。

- [ELAINA_FINGERPRINT_NFC_HAPTICS_2026-12-25.md](docs/ELAINA_FINGERPRINT_NFC_HAPTICS_2026-12-25.md) `0a543d33…7c7e` — 伊蕾娜指纹/NFC/震动结论落盘（L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，公开查不到芯片不得称本地未知、AW86927 与本地 AW8697 不得混同套用。
- 研究包指针更新：590 条目（589+伊蕾娜指纹/NFC/震动结论，含本批回填；整包哈希以当批汇报为准，取代 589 登记）。

- [ELAINA_CPUFREQ_THERMAL_2026-12-25.md](docs/ELAINA_CPUFREQ_THERMAL_2026-12-25.md) `03d58f50…522b` — 伊蕾娜调频/热管理结论落盘（L0/L1 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，公开查不到 DVFS 不得称本地未知（样本 EPSS 四域）、SM8750/A830 不得推断 onyx 可驱动。
- 研究包指针更新：591 条目（590+伊蕾娜调频热管理结论，含本批回填；整包哈希以当批汇报为准，取代 590 登记）。

- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `011aefcd…ba5e` — 伊蕾娜结论汇总阶段小结（全主题主线前置总览）；引用须标伊蕾娜核查转达并带本地口径修正清单，不得当本地实测，相邻平台节奏不得推断 onyx 可驱动。
- 研究包指针更新：592 条目（591+伊蕾娜结论汇总，含本批回填；整包哈希以当批汇报为准，取代 591 登记）。

- [ELAINA_TEE_NPU_VIRT_2026-12-25.md](docs/ELAINA_TEE_NPU_VIRT_2026-12-25.md) `cb1ee16a…2489` — 伊蕾娜 TEE/NPU/虚拟化三结论落盘（L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，SM8735 不在 qcomtee 保证范围不得预设可用、Hexagon 代际不得按 SM8750 v79 假设、Mu 启动 EL1 为推断非实测。
- 研究包指针更新：593 条目（592+伊蕾娜 TEE/NPU/虚拟化三结论，含本批回填；整包哈希以当批汇报为准，取代 592 登记）。

- [CONSISTENCY_V27_2026-12-25.md](docs/audit/CONSISTENCY_V27_2026-12-25.md) `77384344…2756` — 一致性审计 V27（索引覆盖与指针口径前置）；引用覆盖率须按双索引并集口径，勿称每份 docs 均入 EVIDENCE。
- 研究包指针更新：594 条目（593+V27，含本批回填；整包哈希以当批汇报为准，取代 593 登记）。

- [ELAINA_VIDEO_CODEC_2026-12-25.md](docs/ELAINA_VIDEO_CODEC_2026-12-25.md) `60ed100f…ad2e4` — 伊蕾娜视频编解码结论落盘（L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，相邻平台 iris 覆盖不得推断 onyx 可驱动、Pad 3 固件名与 SM8750 IOVA 边界不得套用。
- 研究包指针更新：595 条目（594+伊蕾娜视频编解码结论，含本批回填；整包哈希以当批汇报为准，取代 594 登记）。

- [ELAINA_PCIE_SMMU_2026-12-25.md](docs/ELAINA_PCIE_SMMU_2026-12-25.md) `612300a0…c470` — 伊蕾娜 PCIe/SMMU 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，公开查不到无线芯片不得称本地未知（样本 WCN7750/icnss2）、SM8750 SMMU/LLCC 数据不得套 onyx。
- 研究包指针更新：596 条目（595+伊蕾娜 PCIe/SMMU 结论，含本批回填；整包哈希以当批汇报为准，取代 595 登记）。

- [ELAINA_CLOCK_2026-12-25.md](docs/ELAINA_CLOCK_2026-12-25.md) `7c2eb6b2…ba1d` — 伊蕾娜时钟结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 tuna 供应商样本已知不得称时钟完全未知、SM8750 时钟表不得套 onyx。
- 研究包指针更新：597 条目（596+伊蕾娜时钟结论，含本批回填；整包哈希以当批汇报为准，取代 596 登记）。

- [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md) `91636e22…7082` — 待拍板合并清单（决策前置总览）；引用推荐须标未定版，不得当用户已拍板/已授权，已定版项勿重复请示、待决项逐项拍板后才实施。
- 研究包指针更新：598 条目（597+待拍板合并清单，含本批回填；整包哈希以当批汇报为准，取代 597 登记）。

- [ELAINA_PINCTRL_TLMM_2026-12-25.md](docs/ELAINA_PINCTRL_TLMM_2026-12-25.md) `6e5984a1…8e6e` — 伊蕾娜 pinctrl/TLMM 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 tuna 供应商样本已知不得称 pinctrl 完全未知、SM8750 pin 表数值不得套 onyx。
- 研究包指针更新：599 条目（598+伊蕾娜 pinctrl/TLMM 结论，含本批回填；整包哈希以当批汇报为准，取代 598 登记）。

- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `aacb83e7…44ff` — 伊蕾娜结论汇总更新（19 份结论总览）；引用须标伊蕾娜核查转达，不得当本地实测，本地口径修正清单须一并带，取代原 14 份/543 行口径。
- 研究包指针更新：599 条目（无新增文件，汇总更新+本批回填，条目清单与上批逐项一致；整包哈希以当批汇报为准，取代上批登记）。

- [ELAINA_POWERDOMAIN_IRQ_2026-12-25.md](docs/ELAINA_POWERDOMAIN_IRQ_2026-12-25.md) `e2c773d3…b7d8` — 伊蕾娜电源域/中断结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 pmk8550/spmi 形态样本已知不得称 PMIC 完全未知、SM8750 数据表数值不得套 onyx。
- 研究包指针更新：600 条目（599+伊蕾娜电源域/中断结论，含本批回填；整包哈希以当批汇报为准，取代 599 登记）。

- [ELAINA_DMA_2026-12-25.md](docs/ELAINA_DMA_2026-12-25.md) `7659f8b0…622` — 伊蕾娜 DMA 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 SE4 GPI-only 不得默认 FIFO 兜底、SM8750 通道表不得套 onyx。
- 研究包指针更新：601 条目（600+伊蕾娜 DMA 结论，含本批回填；整包哈希以当批汇报为准，取代 600 登记）。

- [ELAINA_INTERCONNECT_QUP_2026-12-25.md](docs/ELAINA_INTERCONNECT_QUP_2026-12-25.md) `07b39b82…8c38` — 伊蕾娜 interconnect/QUP 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 qnoc-tuna 样本已知不得称 interconnect 完全未知、SM8750 拓扑/BCM 与 QUP 映射不得套 onyx。
- 研究包指针更新：602 条目（601+伊蕾娜 interconnect/QUP 结论，含本批回填；整包哈希以当批汇报为准，取代 601 登记）。

- [SUMMARY_1400_2026-12-25.md](docs/SUMMARY_1400_2026-12-25.md) `6c025ead…f57` — 14 点阶段小结（阶段总览）；引用伊蕾娜结论须标转达未本地复核、本地口径修正须一并带，待拍板推荐不得当已定版。
- 研究包指针更新：603 条目（602+14 点小结，含本批回填；整包哈希以当批汇报为准，取代 602 登记）。

- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `77c8a927…87d` — 伊蕾娜结论汇总再更新（22 份/815 行，阶段总览）；引用伊蕾娜结论须标转达未本地复核、本地口径修正须一并带。
- 研究包指针更新：603 条目（既有汇总文件更新+本批回填，无新增文件；整包哈希以当批汇报为准，取代 603 登记）。

- [CONSISTENCY_V28_2026-12-25.md](docs/audit/CONSISTENCY_V28_2026-12-25.md) `dd203dab…5bb7` — 一致性审计 V28（603 条目时点）；引用全绿须标静态/文件级，不得当启动/KMI 运行时/恢复验证，EVIDENCE 命中 175/345 勿称每份 docs 均入 EVIDENCE。
- 研究包指针更新：604 条目（603+一致性 V28，含本批回填；整包哈希以当批汇报为准，取代 603 登记）。

- [ELAINA_REMOTEPROC_SCM_2026-12-25.md](docs/ELAINA_REMOTEPROC_SCM_2026-12-25.md) `0c799786…a44` — 伊蕾娜 remoteproc/SCM 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 vendor 加载链样本已知不得称完全未知、探针前不得假设冷启动或 early-attach、rmtfs 引入须定版。
- 研究包指针更新：605 条目（604+伊蕾娜 remoteproc/SCM 结论，含本批回填；整包哈希以当批汇报为准，取代 604 登记）。

- [ELAINA_RPMH_2026-12-25.md](docs/ELAINA_RPMH_2026-12-25.md) `9748ef00…aa4b` — 伊蕾娜 RPMh 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地供应商样本已知不得称 RPMh 完全未知、cmd-db UEFI 保留未核不得假设已保留、readback 不得默认依赖。
- 研究包指针更新：606 条目（605+伊蕾娜 RPMh 结论，含本批回填；整包哈希以当批汇报为准，取代 605 登记）。

- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `28f8bc61…d99e` — 伊蕾娜结论汇总再更新（24 份/878 行，阶段总览）；引用伊蕾娜结论须标转达未本地复核、本地口径修正须一并带。
- 研究包指针更新：606 条目（既有汇总文件更新+本批回填，无新增文件；整包哈希以当批汇报为准，取代 606 登记）。

- [ELAINA_CPUIDLE_2026-12-25.md](docs/ELAINA_CPUIDLE_2026-12-25.md) `7f687737…c697` — 伊蕾娜 cpuidle 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地样本 OSI/suspend-param 已登记不得称完全未知、样本值不得当 mainline 数据表就绪、SM8750 idle 表不得套 onyx。
- 研究包指针更新：607 条目（606+伊蕾娜 cpuidle 结论，含本批回填；整包哈希以当批汇报为准，取代 606 登记）。

- [ELAINA_AOSS_QMP_2026-12-25.md](docs/ELAINA_AOSS_QMP_2026-12-25.md) `80e4d1e4…a249` — 伊蕾娜 AOSS/QMP 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地样本节点已知不得称完全未知、AOP QMP 与 QMP PHY 不得混同、深睡不得提前开启。
- 研究包指针更新：608 条目（607+伊蕾娜 AOSS/QMP 结论，含本批回填；整包哈希以当批汇报为准，取代 607 登记）。

- [ELAINA_SMEM_IPCC_SMP2P_2026-12-25.md](docs/ELAINA_SMEM_IPCC_SMP2P_2026-12-25.md) `a4cafd00…e085` — 伊蕾娜 SMEM/IPCC/SMP2P 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地样本节点已知不得称完全未知、EL1 可见性未证不得预设 early-attach 成立、SM8750 数值不得套 onyx。
- 研究包指针更新：609 条目（608+伊蕾娜 SMEM/IPCC/SMP2P 结论，含本批回填；整包哈希以当批汇报为准，取代 608 登记）。

- [ELAINA_WATCHDOG_2026-12-25.md](docs/ELAINA_WATCHDOG_2026-12-25.md) `b00deb55…4542` — 伊蕾娜 watchdog 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地全未知不得称归属已知、MMIO 不得预设可用、reserved 姿势未实施不得称已落地。
- 研究包指针更新：610 条目（609+伊蕾娜 watchdog 结论，含本批回填；整包哈希以当批汇报为准，取代 609 登记）。

- [ELAINA_HWSPINLOCK_2026-12-25.md](docs/ELAINA_HWSPINLOCK_2026-12-25.md) `5529ef88…54c` — 伊蕾娜 hwspinlock 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地锁号未登记不得称已核、host_id 未采集不得预设 SSR 现成、所有权未定版不得默认接管 AP 侧 SMEM 锁。
- 研究包指针更新：611 条目（610+伊蕾娜 hwspinlock 结论，含本批回填；整包哈希以当批汇报为准，取代 610 登记）。

- [ELAINA_SPMI_2026-12-25.md](docs/ELAINA_SPMI_2026-12-25.md) `c8623006…d49` — 伊蕾娜 SPMI 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 pmk8550 形态已知不得称完全未知、SID/APID 未采集不得照抄样本子节点整表置为可用、SPMI/PMIC GLINK/RPMh 不得混同。
- 研究包指针更新：612 条目（611+伊蕾娜 SPMI 结论，含本批回填；整包哈希以当批汇报为准，取代 611 登记）。

- [ELAINA_RTC_2026-12-25.md](docs/ELAINA_RTC_2026-12-25.md) `ffa51cb1…e4a9` — 伊蕾娜 RTC 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 RTC 可读性未知不得称读时间已通、offset 策略未定版不得预设双系统一致、alarm 所有权未验不得试写。
- 研究包指针更新：613 条目（612+伊蕾娜 RTC 结论，含本批回填；整包哈希以当批汇报为准，取代 612 登记）。

- [ELAINA_TCSR_2026-12-25.md](docs/ELAINA_TCSR_2026-12-25.md) `e76e5bd3…b505` — 伊蕾娜 TCSR 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，clkref 归属未登记不得按任一代预设、整块 syscon 未确认子窗口不得整表描述、dload 偏移未确认不得启用 download mode 或试写。
- 研究包指针更新：614 条目（613+伊蕾娜 TCSR 结论，含本批回填；整包哈希以当批汇报为准，取代 613 登记）。

- [ELAINA_ADC_2026-12-25.md](docs/ELAINA_ADC_2026-12-25.md) `37bcc1c4…796d` — 伊蕾娜 ADC 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 Gen3 形态已知不得称完全未知、Gen4 有无未登记不得按 SM8750 预设、SDAM 数量不得跨 SoC 抄、占位 trip 未清洗不得整表搬运、阈值所有权未定版不得启用 ADC_TM 写阈值。
- 研究包指针更新：615 条目（614+伊蕾娜 ADC 结论，含本批回填；整包哈希以当批汇报为准，取代 614 登记）。

- [ELAINA_TEMP_ALARM_2026-12-25.md](docs/ELAINA_TEMP_ALARM_2026-12-25.md) `7c61eef8…c560` — 伊蕾娜 temp-alarm 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 14+2 区形态已知不得称未知、主线匹配未验不得预设可读、父节点 disabled 静默缺失须逐区点名、revision 未确认不得改阈值或预设 DTS 可覆盖 stage2。
- 研究包指针更新：616 条目（615+伊蕾娜 temp-alarm 结论，含本批回填；整包哈希以当批汇报为准，取代 615 登记）。

- [ELAINA_PON_2026-12-25.md](docs/ELAINA_PON_2026-12-25.md) `076c41b3…061` — 伊蕾娜 PON 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 pon_hlos/pwrkey 形态已知不得称未知、主线匹配未验不得预设、SDAM 通道未登记不得预设模板、权威写入者未定版不得写任一路 reboot reason、其余按键未逐键登记不得按单通道预设。
- 研究包指针更新：617 条目（616+伊蕾娜 PON 结论，含本批回填；整包哈希以当批汇报为准，取代 616 登记）。

- [ELAINA_PMIC_GPIO_2026-12-25.md](docs/ELAINA_PMIC_GPIO_2026-12-25.md) `3630365d…34ab` — 伊蕾娜 PMIC GPIO 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 pinctrl-spmi-gpio/mpp 形态已知不得称未知、SID 未采集不得预设中断可用、远程归属清单未采集不得默认接管、func 语义未登记不得抄他机映射。
- 研究包指针更新：618 条目（617+伊蕾娜 PMIC GPIO 结论，含本批回填；整包哈希以当批汇报为准，取代 617 登记）。

- [ELAINA_SDAM_2026-12-25.md](docs/ELAINA_SDAM_2026-12-25.md) `5c78f20a…1538` — 伊蕾娜 SDAM 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 pmk8550/pon-log/LPG nvmem 形态已知不得称完全未知、SDAM 实例清单未登记不得按名字推断用途、共享状态所有权未定版不得当私有 scratch 写入、PSCRR 配置状态未采集不得预设 reboot-mode 可用。
- 研究包指针更新：619 条目（618+伊蕾娜 SDAM 结论，含本批回填；整包哈希以当批汇报为准，取代 618 登记）。

- [ELAINA_LPG_2026-12-25.md](docs/ELAINA_LPG_2026-12-25.md) `35cbbeb7…13f` — 伊蕾娜 LPG 结论落盘（L1/L2 主线前置）；引用须标伊蕾娜核查转达，不得当本地实测，本地 pm8350c-pwm 基底节点形态已知不得称完全未知、装配未证不得预设通道已接线、通道所有权未定版不得描述归 HyperOS 的通道、RGB 修复基线未核不得预设已含。
- 研究包指针更新：620 条目（619+伊蕾娜 LPG 结论，含本批回填；整包哈希以当批汇报为准，取代 619 登记）。

- [ELAINA_LED_FLASH_2026-12-25.md](docs/ELAINA_LED_FLASH_2026-12-25.md) `aaf4f95c…4716` — 伊蕾娜 LED/闪光灯结论落盘（L2 主线前置，OUT of L0/L1）；引用须标伊蕾娜核查转达，不得当本地实测，本地 pm8350c-flash-led 节点形态已知不得称完全未知、主线匹配未验不得预设可直接绑定、电流上限不得移植他机参数或用基底参考值、丢 overlay 不得点亮、SID/APID/EL1 未采集不得预设 ownership 已清。
- 研究包指针更新：621 条目（620+伊蕾娜 LED/闪光灯结论，含本批回填；整包哈希以当批汇报为准，取代 620 登记）。

- [CONSISTENCY_V29_2026-12-25.md](docs/audit/CONSISTENCY_V29_2026-12-25.md) `ab30be54…45f` — 一致性 V29 轻量复核（审计口径）；引用须标静态/文件级，不得当启动/KMI 运行时/恢复/真机验证，EVIDENCE 命中 193/363 不得称每份 docs 均入 EVIDENCE，重复记账存量只报不删，UKI v4/FD 绑定一致不得称探针已执行。
- 研究包指针更新：622 条目（621+一致性 V29 复核，含本批回填；整包哈希以当批汇报为准，取代 621 登记）。

- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `8778f536…2230` — 伊蕾娜结论汇总再更新（39 份结论总览）；引用须标伊蕾娜核查转达、本地未独立复核原文，不得当本地实测，本地样本级已知不得称完全未知、数据表未就绪不得预设可直接绑定，所有权未定版不得默认接管。
- 研究包指针更新：622 条目（既有汇总文件更新+本批回填，无新增文件，条目清单不变；整包哈希以当批汇报为准，取代此前 622 登记）。

- [SUMMARY_1430_2026-12-25.md](docs/SUMMARY_1430_2026-12-25.md) `9294166a…d587` — 14 点半阶段小结（阶段总览）；引用须标主机侧文件级、伊蕾娜结论为转达未本地复核原文，不得当真机/运行时/恢复验证，探针未执行不得称已启动，待拍板推荐不等于定版。
- 研究包指针更新：623 条目（622+14 点半小结，含本批回填；整包哈希以当批汇报为准，取代 622 登记）。

- [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md) `4dd693f5…9fba1` — 待拍板清单复核更新（决策口径）；引用须标推荐不等于定版、已定版项不重复拍板，不得称任一待决项已实施/接线/发送/注册，探针第二段未授权不得沿用第一段授权。
- 研究包指针更新：623 条目（既有待拍板文件更新+本批回填，无新增文件，条目清单不变；整包哈希以当批汇报为准，取代此前 623 登记）。

- [RISK_REGISTER_RECHECK_2026-12-25.md](docs/risk/RISK_REGISTER_RECHECK_2026-12-25.md) `504ea8b9…e69` — 风险登记复核（风险口径）；引用须带时点、不得称登记 72 条，尾部旧表述以现行口径为准，所有权类为伊蕾娜转达未本地复核原文，不得称缺口已入登记或任一条目已关闭。
- 研究包指针更新：624 条目（623+风险登记复核，含本批回填；整包哈希以当批汇报为准，取代 623 登记）。

- [RISK_REGISTER.md](RISK_REGISTER.md) `5bca20ed…ed27` — 风险登记下午定版回填（风险口径）；引用须带时点、冲突以新节为准，不得称登记 72 条或任一条目已关闭，所有权类为伊蕾娜转达未本地复核原文、缺口未编号不得称已入登记，探针第二段未授权不得沿用第一段授权、v5 不得沿用 v4 授权。
- 研究包指针更新：624 条目（既有风险登记文件更新+本批回填，无新增文件，条目清单不变；整包哈希以当批汇报为准，取代此前 624 登记）。

- [DECISION_LOG.md](DECISION_LOG.md) `d7307d68…d2d5bd` — 决策日志漂移回填（决策口径）；引用须以尾节+待拍板清单为准、不得单独引用早期决策队列称待决，不得称登记 72 条，分享规则不改变探针授权边界、探针第二段未授权不得沿用第一段授权，推荐不等于定版。
- 研究包指针更新：624 条目（既有决策日志文件更新+本批回填，无新增文件，条目清单不变；整包哈希以当批汇报为准，取代此前 624 登记）。

- [ROADMAP_DRIFT_RECHECK_2026-12-25.md](docs/audit/ROADMAP_DRIFT_RECHECK_2026-12-25.md) `74c6fb32…e19` — 路线图漂移复核（路线图口径）；引用 §9–§18 须带 12-24 时点、§19.3 计数不得当现行，伊蕾娜结论为转达未本地复核原文，不得称阶段推进或门禁折算，探针第二段未授权不得沿用第一段授权。
- 研究包指针更新：625 条目（624+路线图漂移复核，含本批回填；整包哈希以当批汇报为准，取代 624 登记）。

- [SBOM_DRIFT_RECHECK_2026-12-25.md](docs/ci/SBOM_DRIFT_RECHECK_2026-12-25.md) `1dacabfc…e075` — SBOM 漂移复核（物料口径）；引用不得称物料完备或许可证合规已证，尾节研究包计数不得当现行，草案未接线/未启用不得称已入 manifest，探针第二段未授权不得沿用第一段授权。
- 研究包指针更新：626 条目（625+SBOM 漂移复核，含本批回填；整包哈希以当批汇报为准，取代 625 登记）。

- [RECOVERY_DRIFT_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_DRIFT_RECHECK_2026-12-25.md) `14bba61f…d5c` — 恢复状态漂移复核（恢复口径）；引用恢复口径以 `RECOVERY_STATUS.md` 末节为准、历史段与时点计数须带时点，不得称恢复骨干已成立或承诺刷官方包即可恢复，探针第二段未授权不得沿用第一段授权。
- 研究包指针更新：627 条目（626+恢复状态漂移复核，含本批回填；整包哈希以当批汇报为准，取代 626 登记）。

- [CONSISTENCY_V30_2026-12-25.md](docs/audit/CONSISTENCY_V30_2026-12-25.md) `35689825…8b77a` — 一致性 V30 轻量复核（一致性口径）；引用计数须带时点、勿称每份 docs 均入 EVIDENCE，伊蕾娜结论为转达未本地复核原文，不得称阶段推进或门禁折算，探针第二段未授权不得沿用第一段授权。
- 研究包指针更新：628 条目（627+一致性 V30 复核，含本批回填；整包哈希以当批汇报为准，取代 627 登记）。

- [BUILD_MATRIX_DRIFT_RECHECK_2026-12-25.md](docs/ci/BUILD_MATRIX_DRIFT_RECHECK_2026-12-25.md) `0490b3be…ef47` — 构建矩阵漂移复核（构建口径）；引用变体表须带 12-24 时点、矩阵内计数不得当现行，v5 草案不得沿用 v4 授权、探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：629 条目（628+构建矩阵漂移复核，含本批回填；整包哈希以当批汇报为准，取代 628 登记）。

- [DRIVER_MATRIX_DRIFT_RECHECK_2026-12-25.md](docs/hardware/DRIVER_MATRIX_DRIFT_RECHECK_2026-12-25.md) `e8e32f39…04bc704a` — 驱动矩阵漂移复核（驱动口径）；引用总矩阵须带 12-24 时点、PMIC/相机/显示/触控旧行不得当现行，样本/静态口径不得称本机等同或可用，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：630 条目（629+驱动矩阵漂移复核，含本批回填；整包哈希以当批汇报为准，取代 629 登记）。

- [MAINLINE_MIGRATION_DRIFT_RECHECK_2026-12-25.md](docs/kernel/MAINLINE_MIGRATION_DRIFT_RECHECK_2026-12-25.md) `18942700…43b2c` — 主线迁移路线漂移复核（主线迁移口径）；引用路线图须带 12-24 时点、尾节 B 集/签名/探针/UKI v3 旧表述不得当现行，样本/静态口径不得称本机等同或可用，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：631 条目（630+主线迁移路线漂移复核，含本批回填；整包哈希以当批汇报为准，取代 630 登记）。

- [PROJECT_STATUS_BOARD_DRIFT_RECHECK_2026-12-25.md](docs/audit/PROJECT_STATUS_BOARD_DRIFT_RECHECK_2026-12-25.md) `810af7f6…d813` — 项目状态看板漂移复核（看板口径）；引用文首里程碑/任务表须带 12-24 时点、旧 FD/img 哈希不得当授权载荷，计数须带时点、勿称每份 docs 均入 EVIDENCE，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：632 条目（631+项目状态看板漂移复核，含本批回填；整包哈希以当批汇报为准，取代 631 登记）。

- [SUMMARY_1500_2026-12-25.md](docs/SUMMARY_1500_2026-12-25.md) `e85f18b2…0cc16` — 15 点阶段小结（阶段汇总口径）；引用计数须带时点，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：633 条目（632+15 点阶段小结，含本批回填；整包哈希以当批汇报为准，取代 632 登记）。

- [EVIDENCE_INDEX_DRIFT_RECHECK_2026-12-25.md](docs/audit/EVIDENCE_INDEX_DRIFT_RECHECK_2026-12-25.md) `75f56278…37db` — 证据索引漂移复核（证据索引口径）；引用文首须带 12-24 时点、勿称每份 docs 均入 EVIDENCE 或本索引为现行哈希全集，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：634 条目（633+证据索引漂移复核，含本批回填；整包哈希以当批汇报为准，取代 633 登记）。

- [RESEARCH_INDEX_DRIFT_RECHECK_2026-12-25.md](docs/audit/RESEARCH_INDEX_DRIFT_RECHECK_2026-12-25.md) `60d0390a…db67` — 研究索引漂移复核（研究索引口径）；引用文首须带 12-24 时点、勿称每份 docs 均入 EVIDENCE 或本索引为现行哈希全集，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：635 条目（634+研究索引漂移复核，含本批回填；整包哈希以当批汇报为准，取代 634 登记）。

- [CHANGELOG_DRIFT_RECHECK_2026-12-25.md](docs/audit/CHANGELOG_DRIFT_RECHECK_2026-12-25.md) `bfc3b07f…0faf5` — 变更日志漂移复核（变更日志口径）；引用历史口径须带时点、计数以双索引指针为准不得以本日志推现行条目数，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：636 条目（635+变更日志漂移复核，含本批回填；整包哈希以当批汇报为准，取代 635 登记）。

- [TASK_BOARD_DRIFT_RECHECK_2026-12-25.md](docs/audit/TASK_BOARD_DRIFT_RECHECK_2026-12-25.md) `1d186a20…8b548e` — 任务板漂移复核（任务板口径）；引用历史口径须带时点、计数以双索引指针为准不得以本板推现行条目数，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：637 条目（636+任务板漂移复核，含本批回填；整包哈希以当批汇报为准，取代 636 登记）。

- [PROJECT_STATUS_DRIFT_RECHECK_2026-12-25.md](docs/audit/PROJECT_STATUS_DRIFT_RECHECK_2026-12-25.md) `ee63c35b…1ee69` — 项目状态漂移复核（项目状态口径）；引用历史口径须带时点、计数以双索引指针为准不得以本文件推现行条目数、旧哈希不得当授权载荷，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：638 条目（637+项目状态漂移复核，含本批回填；整包哈希以当批汇报为准，取代 637 登记）。

- [CONSISTENCY_V31_2026-12-25.md](docs/audit/CONSISTENCY_V31_2026-12-25.md) `a77e1113…a933` — 一致性 V31 轻量复核（一致性口径）；引用计数须带时点、勿称每份 docs 均入 EVIDENCE，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：639 条目（638+一致性 V31 复核，含本批回填；整包哈希以当批汇报为准，取代 638 登记）。

- [SUMMARY_1530_2026-12-25.md](docs/SUMMARY_1530_2026-12-25.md) `9d53acac…9e71` — 15 点半阶段小结（阶段口径）；引用计数须带时点、勿称每份 docs 均入 EVIDENCE，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：640 条目（639+15 点半小结，含本批回填；整包哈希以当批汇报为准，取代 639 登记）。

- [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md) `9af81ee9…516f` — 待拍板清单复核更新（决策口径）；引用须标推荐不等于定版、已定版项不重复拍板，不得称任一待决项已实施/接线/发送/注册，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权。
- 研究包指针更新：640 条目（既有待拍板清单更新+本批回填，无新增文件，条目清单不变；整包哈希以当批汇报为准，取代上批 640 登记）。

- [RISK_REGISTER_RECHECK_2026-12-25.md](docs/risk/RISK_REGISTER_RECHECK_2026-12-25.md) `1bfafe76…5f37` — 风险登记复核更新（风险口径）；引用计数须带时点、不得称登记 72 条，所有权类风险只报未编号，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称任一风险条目已关闭。
- 研究包指针更新：640 条目（既有风险登记复核更新+本批回填，无新增文件，条目清单不变；整包哈希以当批汇报为准，取代上批 640 登记）。

- [SUMMARY_1600_2026-12-25.md](docs/SUMMARY_1600_2026-12-25.md) `b5925623…b5d8` — 16 点阶段小结（阶段口径）；引用计数须带时点、勿称每份 docs 均入 EVIDENCE，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：641 条目（640+16 点小结，含本批回填；整包哈希以当批汇报为准，取代 640 登记）。

- [ELAINA_MPP_AMUX_2026-12-25.md](docs/ELAINA_MPP_AMUX_2026-12-25.md) `b75dde10…fd4c` — 伊蕾娜 MPP/AMUX 结论（PMIC 口径）；引用须标转达未本地复核原文、本地 vendor mpp 形态样本级已知不得称完全未知或 mainline 已有节点，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_WLED_2026-12-25.md](docs/ELAINA_WLED_2026-12-25.md) `6226b4b0…a2c4` — 伊蕾娜 WLED/背光结论（背光口径）；引用须标转达未本地复核原文、本地 DCS/DDIC 为准不得据通用 LPG 形态认定本机背光路径，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_CHARGER_FG_2026-12-25.md](docs/ELAINA_CHARGER_FG_2026-12-25.md) `2f0afc4f…37d6` — 伊蕾娜 charger/FG 结论（电源口径）；引用须标转达未本地复核原文、ishtar 他机先例不得冒充 onyx、本地快充/suspend OUT 不变，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `0963d8c4…25f` — 伊蕾娜结论汇总增补（42 份）；引用须标转达未本地复核原文与本地口径修正，16 点小结上批已记账不重复，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：644 条目（641+伊蕾娜三结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 641 登记）。

- [CONSISTENCY_V32_2026-12-25.md](docs/audit/CONSISTENCY_V32_2026-12-25.md) `db752031…3def` — 一致性 V32 轻量复核（一致性口径）；引用计数须带时点、勿称每份 docs 均入 EVIDENCE，伊蕾娜结论为转达未本地复核原文，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：645 条目（644+一致性 V32 复核，含本批回填；整包哈希以当批汇报为准，取代 644 登记）。

- [ELAINA_TSENS_2026-12-25.md](docs/ELAINA_TSENS_2026-12-25.md) `abb7d983…6036` — 伊蕾娜 TSENS 热传感器结论（热管理口径）；引用须标转达未本地复核原文、本地映射样本级在册不得称 mainline 数据表就绪、critical-only 未定版未实施，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_USB_TYPEC_PD_2026-12-25.md](docs/ELAINA_USB_TYPEC_PD_2026-12-25.md) `96339053…34ee` — 伊蕾娜 USB Type-C/PD 结论（Type-C/PD 口径）；引用须标转达未本地复核原文、ishtar 他机先例不得冒充 onyx、本地快充/suspend/DP 后置不变，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `9390790b…4412` — 伊蕾娜结论汇总增补（44 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：647 条目（645+伊蕾娜两结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 645 登记）。

- [ELAINA_DDR_DEVFREQ_BWMON_2026-12-25.md](docs/ELAINA_DDR_DEVFREQ_BWMON_2026-12-25.md) `ff962a15…b228` — 伊蕾娜 DDR devfreq/bwmon 结论（DDR 带宽口径）；引用须标转达未本地复核原文、本地 memlat 仅锚点不得编造 OPP 表、所有权未定版不得默认接管投票，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `d8d40334…d8a` — 伊蕾娜结论汇总增补（45 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：648 条目（647+伊蕾娜 DDR 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 647 登记）。

- [ELAINA_CPU_TOPOLOGY_EM_2026-12-25.md](docs/ELAINA_CPU_TOPOLOGY_EM_2026-12-25.md) `bddb2c99…59a` — 伊蕾娜 CPU 拓扑与能效模型结论（拓扑/能效口径）；引用须标转达未本地复核原文、本地样本值只作锚点不得套相邻表定版、coeff 未登记，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `df5c4020…30e` — 伊蕾娜结论汇总增补（46 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：649 条目（648+伊蕾娜 CPU 拓扑结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 648 登记）。

- [ELAINA_DSI_MDSS_DPU_2026-12-25.md](docs/ELAINA_DSI_MDSS_DPU_2026-12-25.md) `563669c7…51a` — 伊蕾娜 DSI PHY/MDSS/DPU 结论（显示口径）；引用须标转达未本地复核原文、本地面板含 dsc_vid 按 DSC 核实不得预设 LTPO、catalog 合入不得称点亮、显示不作探针判据，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_PERF_PMU_CORESIGHT_2026-12-25.md](docs/ELAINA_PERF_PMU_CORESIGHT_2026-12-25.md) `57c0718e…fe67` — 伊蕾娜 perf PMU/CoreSight 结论（性能计数/追踪口径）；引用须标转达未本地复核原文、本地节点/中断/EL1 未验不得盲描 CoreSight、vendor llcc_pmu 不得称 mainline 就绪，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `bd1bc56d…a79` — 伊蕾娜结论汇总增补（48 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：651 条目（649+伊蕾娜两结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 649 登记）。

- [CONSISTENCY_V33_2026-12-25.md](docs/audit/CONSISTENCY_V33_2026-12-25.md) `72ef8444…1b9f0` — 一致性 V33 轻量复核（一致性口径）；引用须带双索引并集覆盖口径、勿称每份 docs 均入 EVIDENCE、重复存量只报不删，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_THERMAL_COOLING_2026-12-25.md](docs/ELAINA_THERMAL_COOLING_2026-12-25.md) `dc4696e6…625` — 伊蕾娜 thermal cooling 结论（温控分工口径）；引用须标转达未本地复核原文、8650 trip 数值不得抄作 onyx 阈值、vendor 骨架与 mainline 姿势不同层、L0 不改 trip、power_allocator 编入不得称可用，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `8700ca2a…20d` — 伊蕾娜结论汇总增补（49 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：653 条目（651+V33 复核与伊蕾娜 thermal 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 651 登记）。

- [ELAINA_USB_PHY_2026-12-25.md](docs/ELAINA_USB_PHY_2026-12-25.md) `b91168cb…fe8a` — 伊蕾娜 USB PHY 结论（USB PHY 口径）；引用须标转达未本地复核原文、本地样本指向 SNPS 形态不得称 IP 已确证或 mainline 表可用、枚举不得称模拟裕量已证、规格不得排除 QMP/DP 布线，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `e1665656…255` — 伊蕾娜结论汇总增补（50 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：654 条目（653+伊蕾娜 USB PHY 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 653 登记）。

- [ELAINA_ADRENO_GMU_DEVFREQ_2026-12-25.md](docs/ELAINA_ADRENO_GMU_DEVFREQ_2026-12-25.md) `c09fce4b…2889` — 伊蕾娜 Adreno GMU/GPU devfreq 结论（GPU 频率/固件口径）；引用须标转达未本地复核原文、A830 OPP/ACD 数值不得套 A825、Mesa A825 不得称内核支持、本地仅 gen80600_gmu.bin 一名不得称固件齐备，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `d41da960…103f` — 伊蕾娜结论汇总增补（51 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：655 条目（654+伊蕾娜 Adreno GMU 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 654 登记）。

- [ELAINA_AUDIO_CODEC_WCD_WSA_2026-12-25.md](docs/ELAINA_AUDIO_CODEC_WCD_WSA_2026-12-25.md) `9f154677…a2ef` — 伊蕾娜音频 codec 结论（音频 codec 口径）；引用须标转达未本地复核原文、本地拓扑已定版不得称型号未知、WSA 节点 disabled 不得认定有 WSA 功放、能出声不得称有扬声器保护、ACDB 不得推导 .tplg 可复用，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_WIFI_ATH12K_WCN_2026-12-25.md](docs/ELAINA_WIFI_ATH12K_WCN_2026-12-25.md) `7cc2ccc8…f781` — 伊蕾娜 WiFi ath12k/WCN 结论（无线口径）；引用须标转达未本地复核原文、本地 WCN7750+icnss2 已定不得称芯片未知、786x 推断不采信、ath12k 先例不得称 onyx 可用、SAR 缺失不得只验吞吐，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `7307e567…393` — 伊蕾娜结论汇总增补（53 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：657 条目（655+伊蕾娜两结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 655 登记）。

- [ELAINA_UFS_PHY_HOST_2026-12-25.md](docs/ELAINA_UFS_PHY_HOST_2026-12-25.md) `70e12407…abf1` — 伊蕾娜 UFS PHY/host 结论（存储口径）；引用须标转达未本地复核原文、8650/8750 QMP 表不得套 SM8735、MCQ 支持不得称已启用或零售稳定、本地 vendor 闭包不得称运行时已验证、ICE 不得复用 HyperOS userdata 密钥，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `8bf1c1e2…cfcf` — 伊蕾娜结论汇总增补（54 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：658 条目（657+伊蕾娜 UFS PHY/host 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 657 登记）。

- [ELAINA_BLUETOOTH_HCI_QCA_WCN_2026-12-25.md](docs/ELAINA_BLUETOOTH_HCI_QCA_WCN_2026-12-25.md) `8762e81c…7356` — 伊蕾娜蓝牙 hci_qca/WCN 结论（蓝牙口径）；引用须标转达未本地复核原文、本地 WCN7750 已定不得称芯片未知、786x 推断与 brh 固件/波特率不得套 onyx、coex 验收不得用 5/6 GHz 掩盖，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_TOUCH_2026-12-25.md](docs/ELAINA_TOUCH_2026-12-25.md) `53ffd1c4…12ef` — 伊蕾娜触控结论（触控口径）；引用须标转达未本地复核原文、本地 NT38771+THP 已定不得称 IC 未知、NT36536 参数不得套、双供选名禁止试错电平未采不得反推 42↔tm/csot，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `a951b7f3…b9e9` — 伊蕾娜结论汇总增补（56 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：660 条目（658+伊蕾娜两结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 658 登记）。

- [ELAINA_MODEM_IPA_2026-12-25.md](docs/ELAINA_MODEM_IPA_2026-12-25.md) `52a1bc9d…bf68` — 伊蕾娜 modem IPA 数据面结论（基带数据面口径）；引用须标转达未本地复核原文、8650 fallback/QRD 不得称零售数据可用、MHI 不得替代内置通路裁决、守护进程齐全要求不构成 rmtfs 引入授权、X75 推断不得套配置、B 集已加密上云不得称未备份，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `4a5ff2c8…55d7` — 伊蕾娜结论汇总增补（57 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：661 条目（660+伊蕾娜 modem IPA 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 660 登记）。

- [CONSISTENCY_V34_2026-12-25.md](docs/audit/CONSISTENCY_V34_2026-12-25.md) `f51d2deb…9274` — 一致性 V34 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_GNSS_LOC_2026-12-25.md](docs/ELAINA_GNSS_LOC_2026-12-25.md) `ebcc9ed0…a69ed` — 伊蕾娜 GNSS/定位 LOC 结论（定位口径）；引用须标转达未本地复核原文、FP5/FP6/SDM845 先例不得推断 SM8735 LOC 可用、整机双频/无气压计只作待核线索不得当本机实测、LOC 不依赖 IPA 不得绕过 modem 通路裁决与六门、Start 成功不得当定位可用，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `751959b6…f68f` — 伊蕾娜结论汇总增补（58 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：663 条目（661+V34 复核与伊蕾娜 GNSS 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 661 登记）。

- [ELAINA_CAMERA_CAMSS_2026-12-25.md](docs/ELAINA_CAMERA_CAMSS_2026-12-25.md) `ee9c3054…f40` — 伊蕾娜相机 CAMSS 结论（相机口径）；引用须标转达未本地复核原文、本地 IMX882/OV08F/OV20B40 双供以本地为准、LYT-600 未证实不得立项、超广不得称未确认、`ov08x40` 不得混同 OV08F、8750 v8/Y700 v2 合入未确认不得称主线已支持、uncalibrated tuning 不得当可用相机验收，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `5ae131a0…e71` — 伊蕾娜结论汇总增补（59 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：664 条目（663+伊蕾娜相机 CAMSS 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 663 登记）。

- [ELAINA_FINGERPRINT_2026-12-25.md](docs/ELAINA_FINGERPRINT_2026-12-25.md) `eccd6ebd…2ced` — 伊蕾娜指纹结论（指纹口径）；引用须标转达未本地复核原文、本地 Goodix/jiiov 双 HAL 本机装配未知、不得称供应商完全未知也不得认定本机 Goodix、PixelOS DTS 入口本地未核不得当 TA 通路证据、树外参照不得称可用、排除不立项不变，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `978957fa…367a` — 伊蕾娜结论汇总增补（60 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：665 条目（664+伊蕾娜指纹结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 664 登记）。

- [ELAINA_NFC_2026-12-25.md](docs/ELAINA_NFC_2026-12-25.md) `53830ec8…a7a` — 伊蕾娜 NFC 结论（NFC 口径）；引用须标转达未本地复核原文、本地双栈并存装配未知、不得凭他机料号认定本机 ST54K/SN220T、ST21NFC 与 `qcom,sn-nci` 不匹配不得称 st-nci 前提成立、neard 有件不得称可用、支付/eSE 不可达、后置 L0 OUT 不变，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `d267681c…985` — 伊蕾娜结论汇总增补（61 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：666 条目（665+伊蕾娜 NFC 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 665 登记）。

- [ELAINA_HAPTICS_2026-12-25.md](docs/ELAINA_HAPTICS_2026-12-25.md) `59c67475…d724` — 伊蕾娜震动马达结论（震动口径）；引用须标转达未本地复核原文、本地 AW8697/SIH6887 双供已登记不得称 IC 完全未知、AW86927 不得混同 AW8697、PMIH binding 已合不得称驱动可用、MTP period/vmax 不得套 onyx、装配与通路未判别不得选驱动，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `0d06b234…eda0` — 伊蕾娜结论汇总增补（62 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：667 条目（666+伊蕾娜震动马达结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 666 登记）。

- [CONSISTENCY_V35_2026-12-25.md](docs/audit/CONSISTENCY_V35_2026-12-25.md) `cc316701…b507` — 一致性 V35 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_VIDEO_IRIS_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_IRIS_DEEP_2026-12-25.md) `410ad62f…2544` — 伊蕾娜视频 Iris 深查结论（视频口径）；引用须标转达未本地复核原文、本地无 SM8735 iris 资源不得称驱动已支持 onyx、不得预选 VPU33/35、linux-firmware 通用文件不得当零售 TZ PAS 接受、用户态成熟度未复核不得预设可用、视频未立项不进分级，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SENSORS_SSC_2026-12-25.md](docs/ELAINA_SENSORS_SSC_2026-12-25.md) `5e6ff20b…b5e8` — 伊蕾娜传感器 SSC 结论（传感器口径）；引用须标转达未本地复核原文、8550 sheng 实机不得冒充 onyx 验证、8750 non-secure-domain 不得预设 SM8735 同形态、onyx 预期四类只是推断不得称已确认可用、默认关/显式启用口径未复核、H-PD-2 BLOCKED 与 L2 可预备 L0 OUT 不变，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `3d77eae8…5df` — 伊蕾娜结论汇总增补（64 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：670 条目（667+V35 复核与伊蕾娜 Iris/SSC 两结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 667 登记）。

- [ELAINA_PCIE_DEEP_2026-12-25.md](docs/ELAINA_PCIE_DEEP_2026-12-25.md) `26fc4308…e8a` — 伊蕾娜 PCIe 深查结论（PCIe 口径）；引用须标转达未本地复核原文、本地 WCN7750+icnss2 集成与 PCIe disabled 不得称单 RC WiFi、不得凭 7850 参考称 ath12k 支持 onyx、PHY 表与 PERST/WAKE/PMU 板级数值不得抄、SAR/coex 无通道不得称扫描即合规、L1 预备不变，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `b0fb8299…2f8` — 伊蕾娜结论汇总增补（65 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：671 条目（670+伊蕾娜 PCIe 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 670 登记）。

- [CONSISTENCY_V36_2026-12-25.md](docs/audit/CONSISTENCY_V36_2026-12-25.md) `cf6f9b2d…dcf2` — 一致性 V36 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_VOLTE_IMS_2026-12-25.md](docs/ELAINA_VOLTE_IMS_2026-12-25.md) `7c99c00f…d6e` — 伊蕾娜 VoLTE/IMS 结论（语音口径）；引用须标转达未本地复核原文、FP6 imsd 实测不得冒充 onyx 验证、不得凭双 VoLTE 规格称 NixOS 可通话、imsd 只登记远期候选不立项、语音/IMS/紧急呼叫排除不变、eSIM 有无未证实不得预判，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `34cac763…535` — 伊蕾娜结论汇总增补（66 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：673 条目（671+V36 复核与伊蕾娜 VoLTE/IMS 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 671 登记）。

- [ELAINA_PANEL_DDIC_2026-12-25.md](docs/ELAINA_PANEL_DDIC_2026-12-25.md) `6284781e…e81` — 伊蕾娜 panel/DDIC 结论（显示口径）；引用须标转达未本地复核原文、本地面板已闭合不得称 DDIC 已定、先例不得推断本机 DDIC/拓扑、LTPO/FOD/HBM 未定版不得预设可用、显示不作探针判据、L0 framebuffer IN 触控 OUT 不变，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `e855952f…fb9` — 伊蕾娜结论汇总增补（67 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：674 条目（673+伊蕾娜 panel/DDIC 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 673 登记）。

- [ELAINA_ESIM_UIM_2026-12-25.md](docs/ELAINA_ESIM_UIM_2026-12-25.md) `a8417817…4e65` — 伊蕾娜 eSIM/UIM 结论（SIM 口径）；引用须标转达未本地复核原文、转达已核查双版本无 eSIM 不得当本地实测、MM primary slot 不得称 DSDS/DSDA 可用、lpac 在 pin 未核不得称开箱可用、profile 写面未定版不接入、基带 L0/L1 OUT 移动数据后置不变，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `c446c422…54e` — 伊蕾娜结论汇总增补（68 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：675 条目（674+伊蕾娜 eSIM/UIM 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 674 登记）。

- [CONSISTENCY_V37_2026-12-25.md](docs/audit/CONSISTENCY_V37_2026-12-25.md) `719ba286…30bf` — 一致性 V37 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_CLOCK_DEEP_2026-12-25.md](docs/ELAINA_CLOCK_DEEP_2026-12-25.md) `d3a0a839…f70` — 伊蕾娜时钟深查结论（时钟口径）；引用须标转达未本地复核原文、tuna 供应商在册不得称 mainline compatible/PLL 已定、不得套相邻代时钟表、clk_ignore_unused 未定版不得默认加 v4、提取推断非实施授权，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `ca3ef97c…661` — 伊蕾娜结论汇总增补（69 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：677 条目（675+V37 复核与伊蕾娜时钟深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 675 登记）。

- [ELAINA_SMMU_DEEP_2026-12-25.md](docs/ELAINA_SMMU_DEEP_2026-12-25.md) `939f963c…21d8` — 伊蕾娜 SMMU 深查结论（SMMU 口径）；引用须标转达未本地复核原文、本地草案 compatible 未定版不得称上游绑定、SID/LLCC slice 表不得抄相邻代、EL1 为推断非实测、提取推断非实施授权，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `ba9c9c25…1201` — 伊蕾娜结论汇总增补（70 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：678 条目（677+伊蕾娜 SMMU 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 677 登记）。

- [ELAINA_PINCTRL_DEEP_2026-12-25.md](docs/ELAINA_PINCTRL_DEEP_2026-12-25.md) `61657d1f…216` — 伊蕾娜 pinctrl 深查结论（pinctrl 口径）；引用须标转达未本地复核原文、三代 pin 数/功能表数值不得套 SM8735、`qcom,remote-owned` 提案未合入不得当已支持属性、保留清单未明不得试错上机、sleep 写法只登记不实施，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `10d63a43…fe` — 伊蕾娜结论汇总增补（71 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：679 条目（678+伊蕾娜 pinctrl 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 678 登记）。
- [ELAINA_POWERDOMAIN_DEEP_2026-12-25.md](docs/ELAINA_POWERDOMAIN_DEEP_2026-12-25.md) `11544e24…d8` — 伊蕾娜电源域/regulator 深查结论（电源域口径）；引用须标转达未本地复核原文、三代分域/corner/GDSC 数值不得套 SM8735、disable_acd 绕行本地未定版不得默认实施、onyx-v-oss 目录线索不得认定本机 PMIC 构成，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `59fe5c68…a5d0` — 伊蕾娜结论汇总增补（72 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：680 条目（679+伊蕾娜电源域/regulator 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 679 登记）。

- [ELAINA_IRQ_DEEP_2026-12-25.md](docs/ELAINA_IRQ_DEEP_2026-12-25.md) `1a37fcfa…a8` — 伊蕾娜中断深查结论（中断口径）；引用须标转达未本地复核原文、三代 GIC/PDC/MSI 数值不得套 SM8735、PCIe disabled 不得凭 MSI 表称无线走 PCIe、wake/hibernation 只登记不实施，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `9c1d8567…10` — 伊蕾娜结论汇总增补（73 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：681 条目（680+伊蕾娜中断深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 680 登记）。


- [ELAINA_DMA_DEEP_2026-12-25.md](docs/ELAINA_DMA_DEEP_2026-12-25.md) `47e5c2d8…ffa` — 伊蕾娜 DMA 深查结论（DMA 口径）；引用须标转达未本地复核原文、SE 所有权由 TZ QUPAC 定不得称 DT 可改、SE4 GPI-only 不得默认 FIFO 兜底、onyx-v-oss 目录线索不得认定 onyx SE 表，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `64fc8635…e2b` — 伊蕾娜结论汇总增补（74 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：682 条目（681+伊蕾娜 DMA 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 681 登记）。

- [ELAINA_INTERCONNECT_DEEP_2026-12-25.md](docs/ELAINA_INTERCONNECT_DEEP_2026-12-25.md) `4751ca0a…7018` — 伊蕾娜 interconnect/NoC 深查结论（interconnect 口径）；引用须标转达未本地复核原文、三代 ID/links/BCM/拓扑数值不得套 SM8735、TAG_ALWAYS/v5 未核不得写进草案当已支持、sleep 语义只登记不实施、onyx-v-oss 提取推断非实施授权，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `1b45724d…eb74` — 伊蕾娜结论汇总增补（75 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：683 条目（682+伊蕾娜 interconnect/NoC 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 682 登记）。

- [ELAINA_QUP_DEEP_2026-12-25.md](docs/ELAINA_QUP_DEEP_2026-12-25.md) `1f61c489…661a` — 伊蕾娜 QUP I2C/SPI/UART 深查结论（QUP 口径）；引用须标转达未本地复核原文、SE 所有权由 TZ QUPAC 定不得称 DT 可改、转达 kera 更正不得改本地 tuna 登记或认定代号定版、kera SE/UART 数值不得套写 onyx、vendor `spi_msm_geni` 与主线 `spi-geni-qcom` 不得混同，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `a352caaf…f75d` — 伊蕾娜结论汇总增补（76 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：684 条目（683+伊蕾娜 QUP I2C/SPI/UART 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 683 登记）。

- [ELAINA_SCM_DEEP_2026-12-25.md](docs/ELAINA_SCM_DEEP_2026-12-25.md) `a4b12428…6c0` — 伊蕾娜 SCM/secure monitor 深查结论（SCM 口径）；引用须标转达未本地复核原文、三代 compatible/PAS ID/VMID 数值不得套 SM8735、vendor `q6v5_pas` 与主线 generic PAS 不得混同、逐个探 PAS 未授权不得真机探测、转达 sun 线索不得改本地 tuna 登记或认定代号定版，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `c4397a71…090` — 伊蕾娜结论汇总增补（77 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：685 条目（684+伊蕾娜 SCM/secure monitor 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 684 登记）。

- [ELAINA_REMOTEPROC_DEEP_2026-12-25.md](docs/ELAINA_REMOTEPROC_DEEP_2026-12-25.md) `16592673…c7ae` — 伊蕾娜 remoteproc 深查结论（remoteproc 口径）；引用须标转达未本地复核原文、PAS ID 通用表数值不得套写 onyx 定版、UEFI 交接 ADSP 状态未知不得假设 attach 语义、零售先例不构成基带/rmtfs 引入授权、推断顺序只登记非实施授权，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `f980e1ab…b914` — 伊蕾娜结论汇总增补（78 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：686 条目（685+伊蕾娜 remoteproc 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 685 登记）。

- [CONSISTENCY_V38_2026-12-25.md](docs/audit/CONSISTENCY_V38_2026-12-25.md) `b8af0f99…31e5` — 一致性 V38 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：687 条目（686+V38 复核，含本批回填；整包哈希以当批汇报为准，取代 686 登记）。


- [ELAINA_RPMH_DEEP_2026-12-25.md](docs/ELAINA_RPMH_DEEP_2026-12-25.md) `d0d59dee…0282` — 伊蕾娜 RPMh 深查结论（RPMh 口径）；引用须标转达未本地复核原文、kera cmd-db 数值不得套写 onyx、tuna base 更正不得称代号定版或 onyx-v-oss 已核，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_CPUIDLE_AOSS_DEEP_2026-12-25.md](docs/ELAINA_CPUIDLE_AOSS_DEEP_2026-12-25.md) `ca7dd748…627f` — 伊蕾娜 cpuidle/AOSS 深查结论（cpuidle 口径）；引用须标转达未本地复核原文、本地样本值不得称完全未知也不得称主线数据表、深睡不构成提前开启授权，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SMEM_DEEP_2026-12-25.md](docs/ELAINA_SMEM_DEEP_2026-12-25.md) `a46cb456…5246` — 伊蕾娜 SMEM 深查结论（SMEM 口径）；引用须标转达未本地复核原文、样本一致不得套写定版、EL1 可见性未验不得预设 early-attach、单写者所有权未定版不得默认接管，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `5a19670c…4cbf` — 伊蕾娜结论汇总增补（81 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：690 条目（687+伊蕾娜 RPMh/cpuidle/SMEM 三深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 687 登记）。

- [CONSISTENCY_V39_2026-12-25.md](docs/audit/CONSISTENCY_V39_2026-12-25.md) `f7513c54…f117` — 一致性 V39 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：691 条目（690+V39 复核，含本批回填；整包哈希以当批汇报为准，取代 690 登记）。

- [ELAINA_RTC_TCSR_DEEP_2026-12-25.md](docs/ELAINA_RTC_TCSR_DEEP_2026-12-25.md) `de8dbd48…f37` — 伊蕾娜 RTC/TCSR 深查结论（RTC/TCSR 口径）；引用须标转达未本地复核原文、8550/8650 RTC/alarm 数值不得套写 onyx、alarm/offset 策略未定版不得预设任一路可写、clkref/dload 偏移未登记不得试写，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `8177df4d…a3` — 伊蕾娜结论汇总增补（82 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：692 条目（691+伊蕾娜 RTC/TCSR 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 691 登记）。

- [ELAINA_SPMI_DEEP_2026-12-25.md](docs/ELAINA_SPMI_DEEP_2026-12-25.md) `cbced699…b3f` — 伊蕾娜 SPMI/PMIC arbiter 深查结论（SPMI 口径）；引用须标转达未本地复核原文、SID/APID 数值不得套写 onyx、零售先例不构成 onyx EL1 可见性证明、所有权逐个确认前不得整表照抄子节点或试写外设，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `aeee4556…bfe` — 伊蕾娜结论汇总增补（83 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：693 条目（692+伊蕾娜 SPMI/PMIC arbiter 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 692 登记）。

- [CONSISTENCY_V40_2026-12-25.md](docs/audit/CONSISTENCY_V40_2026-12-25.md) `0d063fc2…860f` — 一致性 V40 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_WATCHDOG_HWSPINLOCK_DEEP_2026-12-25.md](docs/ELAINA_WATCHDOG_HWSPINLOCK_DEEP_2026-12-25.md) `02de46c7…c5f7` — 伊蕾娜 watchdog/hwspinlock 深查结论（watchdog/hwspinlock 口径）；引用须标转达未本地复核原文、三代 SMC-only/reserved 姿势不得预设 onyx 已成立或据此试 MMIO、TCSR 地址与 owner 数值不得套写 onyx、顺序推断非实施授权，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `03b272bf…1e0` — 伊蕾娜结论汇总增补（84 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：695 条目（693+V40 复核与伊蕾娜 watchdog/hwspinlock 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 693 登记）。

- [ELAINA_PMIC_ADC_TEMP_DEEP_2026-12-25.md](docs/ELAINA_PMIC_ADC_TEMP_DEEP_2026-12-25.md) `e9fb14a1…52f` — 伊蕾娜 PMIC ADC/temp-alarm 深查结论（ADC/temp-alarm 口径）；引用须标转达未本地复核原文、tuna SID 数值不得套写 onyx、PMIC 表名称同向不得称装配已核、145 °C trip 不得等同 stage2 硬件关机、report-only 姿势未定版不得预设成立，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `60ec0cc5…2df` — 伊蕾娜结论汇总增补（85 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：696 条目（695+伊蕾娜 PMIC ADC/temp-alarm 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 695 登记）。

- [ELAINA_PON_GPIO_SDAM_DEEP_2026-12-25.md](docs/ELAINA_PON_GPIO_SDAM_DEEP_2026-12-25.md) `8c284785…e6e0` — 伊蕾娜 PMIC PON/GPIO/SDAM 深查结论（PON/GPIO/SDAM 口径）；引用须标转达未本地复核原文、SDAM cell 数值与 GPIO6 不得套写 onyx、权威写入者未定版前不得写任何一路 reboot reason、SDAM 跨 OS 共享不得当私有 scratch 试写，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `b2ea5869…f0f8b` — 伊蕾娜结论汇总增补（86 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：697 条目（696+伊蕾娜 PMIC PON/GPIO/SDAM 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 696 登记）。

- [CONSISTENCY_V41_2026-12-25.md](docs/audit/CONSISTENCY_V41_2026-12-25.md) `812f9415…b5b8` — 一致性 V41 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：698 条目（697+V41 复核，含本批回填；整包哈希以当批汇报为准，取代 697 登记）。

- [ELAINA_LPG_LED_FLASH_DEEP_2026-12-25.md](docs/ELAINA_LPG_LED_FLASH_DEEP_2026-12-25.md) `6345b754…b9b3` — 伊蕾娜 LPG/LED/flash 深查结论（LPG/flash 口径）；引用须标转达未本地复核原文、SID 与 tuna 基础电流不得套写 onyx 零售值、LPG 入口两说并存不得裁决、丢 overlay 禁止点亮，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_MPP_WLED_CHARGER_DEEP_2026-12-25.md](docs/ELAINA_MPP_WLED_CHARGER_DEEP_2026-12-25.md) `a29a6a7b…7638` — 伊蕾娜 PMIC MPP/WLED/charger 深查结论（MPP/WLED/charger 口径）；引用须标转达未本地复核原文、MPP/WLED 不预留不启用、property ID 表不得跨机型抄、SMB1500 本地未登记不得套写、90W 非目标与快充 OUT 不变，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `ac7c4b6f…569b` — 伊蕾娜结论汇总增补（88 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：700 条目（698+伊蕾娜 LPG/LED/flash 与 PMIC MPP/WLED/charger 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 698 登记）。

- [CONSISTENCY_V42_2026-12-25.md](docs/audit/CONSISTENCY_V42_2026-12-25.md) `2b1e2589…fbe3` — 一致性 V42 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_RESERVED_MEMORY_DEEP_2026-12-25.md](docs/ELAINA_RESERVED_MEMORY_DEEP_2026-12-25.md) `c6394d14…509` — 伊蕾娜 reserved-memory/carveout 深查结论（reserved-memory 口径）；引用须标转达未本地复核原文、样本表逐项一致不得称本机运行时已验、UEFI map 数值不得用三代填空、splash 须分基底/dtbo 两层不得称 onyx 无 splash 区，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `7fa60170…3fb` — 伊蕾娜结论汇总增补（89 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：702 条目（700+V42 复核与伊蕾娜 reserved-memory/carveout 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 700 登记）。

- [ELAINA_PINCTRL_SLEEP_WAKEUP_DEEP_2026-12-25.md](docs/ELAINA_PINCTRL_SLEEP_WAKEUP_DEEP_2026-12-25.md) `bc41c1de…a97c6` — 伊蕾娜 pinctrl sleep-state/wakeup 深查结论（pinctrl sleep/wakeup 口径）；引用须标转达未本地复核原文、定义 sleep 不得称 suspend 自动切换、TLMM PM ops 推断不得定版 onyx 行为、tuna 数值未逐项转录复核不得套写定版、`gpios-reserved` 不得直译 ranges/保留清单、NFC 双态不得称可用或可唤醒，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `d4b024b6…a02c6` — 伊蕾娜结论汇总增补（90 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：703 条目（702+伊蕾娜 pinctrl sleep-state/wakeup 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 702 登记）。

- [ELAINA_CMA_ION_HEAP_DEEP_2026-12-25.md](docs/ELAINA_CMA_ION_HEAP_DEEP_2026-12-25.md) `c761bdb7…00ed` — 伊蕾娜 CMA/ION/dmabuf heap 深查结论（CMA/heap 口径）；引用须标转达未本地复核原文、vendor 动态池清单不得照搬成 mainline heap 清单、样本表一致不得称本机运行时落位已验、reusable 整区 assign 不得照抄、claim/no-map 未定版不得预设成立，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `6cc01b60…b739` — 伊蕾娜结论汇总增补（91 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：704 条目（703+伊蕾娜 CMA/ION/dmabuf heap 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 703 登记）。

- [CONSISTENCY_V43_2026-12-25.md](docs/audit/CONSISTENCY_V43_2026-12-25.md) `ff71b57c…a74f6` — 一致性 V43 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_TIMER_CLOCKSOURCE_DEEP_2026-12-25.md](docs/ELAINA_TIMER_CLOCKSOURCE_DEEP_2026-12-25.md) `f3bf9a65…04a4` — 伊蕾娜 timer/clocksource 深查结论（timer 口径）；引用须标转达未本地复核原文、PPI12 不得照抄语义亦不得未测改 10、CNTFRQ/CNTVOFF/冻结不得默认 0、不得宣称 suspend 唤醒可用，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_USB_GADGET_CONFIGFS_DEEP_2026-12-25.md](docs/ELAINA_USB_GADGET_CONFIGFS_DEEP_2026-12-25.md) `b9d5f810…5cef` — 伊蕾娜 USB gadget/configfs 深查结论（gadget 口径）；引用须标转达未本地复核原文、零售先例不得推断 onyx gadget 可用、SS/DP 非目标、kera 数值不得抄、门序未实施不得称 G2 已通过，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `b3ceef18…861b` — 伊蕾娜结论汇总增补（93 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：707 条目（704+V43 复核与伊蕾娜 timer/clocksource、USB gadget/configfs 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 704 登记）。

- [ELAINA_SDC_MICROSD_DEEP_2026-12-25.md](docs/ELAINA_SDC_MICROSD_DEEP_2026-12-25.md) `72a003fc…f3db` — 伊蕾娜 SDC/microSD 深查结论（SDC 口径）；引用须标转达未本地复核原文、fstab 残留条目不得当有槽证据、SDC2 非目标不得改 DT 启用、sm8735 binding 复用 v5 为推断不得定版、mtp 注释参考值不得当 onyx 轨，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `0b752e81…ea54` — 伊蕾娜结论汇总增补（94 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：708 条目（707+伊蕾娜 SDC/microSD 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 707 登记）。

- [CONSISTENCY_V44_2026-12-25.md](docs/audit/CONSISTENCY_V44_2026-12-25.md) `f52accab…995e` — 一致性 V44 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_I3C_DEEP_2026-12-25.md](docs/ELAINA_I3C_DEEP_2026-12-25.md) `15620444…6264` — 伊蕾娜 I3C 深查结论（I3C 口径）；引用须标转达未本地复核原文、驱动未合入不得写 DTS 预留 compatible、AP 无节点不得断言硅上无 I3C 能力、触控不得称走 I3C、QUPAC 未采集不得默认改派 SE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `9c0520db…35e0e` — 伊蕾娜结论汇总增补（95 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：710 条目（708+V44 复核与伊蕾娜 I3C 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 708 登记）。

- [CONSISTENCY_V45_2026-12-25.md](docs/audit/CONSISTENCY_V45_2026-12-25.md) `73cc00b5…7548a` — 一致性 V45 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：711 条目（710+V45 复核，含本批回填；整包哈希以当批汇报为准，取代 710 登记）。

- [ELAINA_RAMOOPS_PSTORE_DEEP_2026-12-25.md](docs/ELAINA_RAMOOPS_PSTORE_DEEP_2026-12-25.md) `df6754dd…638c` — 伊蕾娜 ramoops/pstore 深查结论（ramoops 口径）；引用须标转达未本地复核原文、运行时 FDT 未采集不得称本机节点已证、无 record 不得误判失效、warm 存活本地零实测、改名/no-map/门序未实施未定版，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_QRTR_QMI_DEEP_2026-12-25.md](docs/ELAINA_QRTR_QMI_DEEP_2026-12-25.md) `edda74ad…28d` — 伊蕾娜 QRTR/QMI 深查结论（QRTR 口径）；引用须标转达未本地复核原文、retail 全链缺不得推断 onyx 可用、守护进程结论不构成引入 rmtfs/tqftpserv 授权、EFS 不得直写、pid/intents 数值不得套写定版，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `b4555e16…cd3e` — 伊蕾娜结论汇总增补（97 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：713 条目（711+伊蕾娜 ramoops/pstore、QRTR/QMI 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 711 登记）。

- [ELAINA_KDUMP_CRASH_DEEP_2026-12-25.md](docs/ELAINA_KDUMP_CRASH_DEEP_2026-12-25.md) `4f1d02a7…4581` — 伊蕾娜 kdump/crash 深查结论（kdump 口径）；引用须标转达未本地复核原文、retail 实测缺不得推断 onyx 可用、256M 数值不得写 cmdline 定版、dload nodump 推断不构成试读/试写授权、真机试崩非目标，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `d8ab1669…47e3` — 伊蕾娜结论汇总增补（98 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：714 条目（713+伊蕾娜 kdump/crash 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 713 登记）。

- [CONSISTENCY_V46_2026-12-25.md](docs/audit/CONSISTENCY_V46_2026-12-25.md) `ae5761f1…7601` — 一致性 V46 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_EARLYCON_UART_DEEP_2026-12-25.md](docs/ELAINA_EARLYCON_UART_DEEP_2026-12-25.md) `aaeb9106…f2` — 伊蕾娜 earlycon/debug UART 深查结论（串口口径）；引用须标转达未本地复核原文、SE7/GPIO 数值本地未登记不得套写定版、引出电平不得猜、earlycon 加入 cmdline 属改绑定须新哈希+授权，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_GLINK_RPMSG_DEEP_2026-12-25.md](docs/ELAINA_GLINK_RPMSG_DEEP_2026-12-25.md) `dd2f0836…3793` — 伊蕾娜 GLINK/RPMsg 深查结论（GLINK 口径）；引用须标转达未本地复核原文、retail 实测缺不得推断 onyx 可用、pid/intents 数值不得套写定版、charger 依赖不得平移定论，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `e867268c…7249` — 伊蕾娜结论汇总增补（100 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：717 条目（714+V46 复核与伊蕾娜 earlycon/GLINK 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 714 登记）。

- [ELAINA_SIMPLEDRM_FRAMEBUFFER_DEEP_2026-12-25.md](docs/ELAINA_SIMPLEDRM_FRAMEBUFFER_DEEP_2026-12-25.md) `dc2dbc2b…c3d2` — 伊蕾娜 simpledrm/framebuffer 深查结论（显示口径）；引用须标转达未本地复核原文、FC 区不得当帧缓冲直写、b800 地址不得抄、GOP 可见不得称 Linux 已启动、sysfb/G0–G4 推断未立项，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `47a92ce3…0fc` — 伊蕾娜结论汇总增补（101 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：718 条目（717+伊蕾娜 simpledrm/framebuffer 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 717 登记）。

- [CONSISTENCY_V47_2026-12-25.md](docs/audit/CONSISTENCY_V47_2026-12-25.md) `6a728e37…c85` — 一致性 V47 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：719 条目（718+V47 复核，含本批回填；整包哈希以当批汇报为准，取代 718 登记）。

- [CONSISTENCY_V48_2026-12-25.md](docs/audit/CONSISTENCY_V48_2026-12-25.md) `58e76efa…7828` — 一致性 V48 轻量复核（审计口径）；引用须标只报不改、静态全绿不得称启动/KMI 运行时/恢复已验证、双索引并集覆盖不得称每份 docs 均入 EVIDENCE，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_ACPI_DT_DEEP_2026-12-25.md](docs/ELAINA_ACPI_DT_DEEP_2026-12-25.md) `36a131f9…7fa` — 伊蕾娜 ACPI/DT 双轨深查结论（ACPI/DT 口径）；引用须标转达未本地复核原文、本地定版只发布 DT 不发布 ACPI、转达 UKI .dtb 收口与定版冲突不得当实施方案、采用须评审+重打包+重绑授权，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `57fd226b…728` — 伊蕾娜结论汇总增补（102 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：721 条目（719+V48 复核与伊蕾娜 ACPI/DT 双轨深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 719 登记）。

- [ELAINA_EFI_RUNTIME_DEEP_2026-12-25.md](docs/ELAINA_EFI_RUNTIME_DEEP_2026-12-25.md) `51b81c28…912e` — 伊蕾娜 EFI runtime 深查结论（EFI runtime 口径）；引用须标转达未本地复核原文、Mu variable 易失/持久未证不得依赖 BootOrder、整机零写未证、capsule 非目标不得当更新路径、G0–G7 推断未立项，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `2ed3ead0…316` — 伊蕾娜结论汇总增补（103 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：722 条目（721+伊蕾娜 EFI runtime 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 721 登记）。

- [ELAINA_IOMMU_FAULT_DEEP_2026-12-25.md](docs/ELAINA_IOMMU_FAULT_DEEP_2026-12-25.md) `867576ba…26d3d` — 伊蕾娜 IOMMU/SMMU fault 深查结论（IOMMU 口径）；引用须标转达未本地复核原文、MMU-500/v2 为推断非实测、CB/SID 数值不得照抄相邻代、不得为看 fault 试写 SID/secure，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `bfb94561…ceb4` — 伊蕾娜结论汇总增补（104 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：723 条目（722+伊蕾娜 IOMMU/SMMU fault 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 722 登记）。

- [ELAINA_SECUREBOOT_DEEP_2026-12-25.md](docs/ELAINA_SECUREBOOT_DEEP_2026-12-25.md) `88a8c42c…4ffc` — 伊蕾娜 Secure Boot 深查结论（Secure Boot 口径）；引用须标转达未本地复核原文、Mu 无 SB 构建不得称 onyx SB 可用、内嵌 dtb 路线与本地定版冲突不采信、SB⇒lockdown 非主线不得假设、orange 不恢复 green 不得为此重锁，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `0395e6ad…0681` — 伊蕾娜结论汇总增补（105 份）；引用须标转达未本地复核原文与本地口径修正，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：724 条目（723+伊蕾娜 Secure Boot 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 723 登记）。

- [CONSISTENCY_V49_2026-12-25.md](docs/audit/CONSISTENCY_V49_2026-12-25.md) `b0f1e599…2dc` — 一致性 V49 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：725 条目（724+V49 复核，含本批回填；整包哈希以当批汇报为准，取代 724 登记）。

- [CONSISTENCY_V50_2026-12-25.md](docs/audit/CONSISTENCY_V50_2026-12-25.md) `20ec5308…f3c5` — 一致性 V50 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：726 条目（725+V50 复核，含本批回填；整包哈希以当批汇报为准，取代 725 登记）。

- [CONSISTENCY_V51_2026-12-25.md](docs/audit/CONSISTENCY_V51_2026-12-25.md) `4a769712…a225` — 一致性 V51 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：727 条目（726+V51 复核，含本批回填；整包哈希以当批汇报为准，取代 726 登记）。

- [CONSISTENCY_V52_2026-12-25.md](docs/audit/CONSISTENCY_V52_2026-12-25.md) `64eb24fd…32b0` — 一致性 V52 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：728 条目（727+V52 复核，含本批回填；整包哈希以当批汇报为准，取代 727 登记）。

- [CONSISTENCY_V53_2026-12-25.md](docs/audit/CONSISTENCY_V53_2026-12-25.md) `c83034ee…28eb` — 一致性 V53 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：729 条目（728+V53 复核，含本批回填；整包哈希以当批汇报为准，取代 728 登记）。

- [CONSISTENCY_V54_2026-12-25.md](docs/audit/CONSISTENCY_V54_2026-12-25.md) `2b6fbc36…b075` — 一致性 V54 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：730 条目（729+V54 复核，含本批回填；整包哈希以当批汇报为准，取代 729 登记）。

- [CONSISTENCY_V55_2026-12-25.md](docs/audit/CONSISTENCY_V55_2026-12-25.md) `fb4e8e17…ebc` — 一致性 V55 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：731 条目（730+V55 复核，含本批回填；整包哈希以当批汇报为准，取代 730 登记）。

- [CONSISTENCY_V56_2026-12-25.md](docs/audit/CONSISTENCY_V56_2026-12-25.md) `1eae7727…ca20` — 一致性 V56 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：732 条目（731+V56 复核，含本批回填；整包哈希以当批汇报为准，取代 731 登记）。

- [CONSISTENCY_V57_2026-12-25.md](docs/audit/CONSISTENCY_V57_2026-12-25.md) `a35dd403…a025` — 一致性 V57 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：733 条目（732+V57 复核，含本批回填；整包哈希以当批汇报为准，取代 732 登记）。

- [CONSISTENCY_V58_2026-12-25.md](docs/audit/CONSISTENCY_V58_2026-12-25.md) `73b80a42…9ab` — 一致性 V58 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：734 条目（733+V58 复核，含本批回填；整包哈希以当批汇报为准，取代 733 登记）。

- [CONSISTENCY_V59_2026-12-25.md](docs/audit/CONSISTENCY_V59_2026-12-25.md) `a279bb18…be88` — 一致性 V59 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：735 条目（734+V59 复核，含本批回填；整包哈希以当批汇报为准，取代 734 登记）。

- [CONSISTENCY_V60_2026-12-25.md](docs/audit/CONSISTENCY_V60_2026-12-25.md) `6f559162…ac4` — 一致性 V60 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：736 条目（735+V60 复核，含本批回填；整包哈希以当批汇报为准，取代 735 登记）。

- [CONSISTENCY_V61_2026-12-25.md](docs/audit/CONSISTENCY_V61_2026-12-25.md) `eff981fc…5396` — 一致性 V61 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：737 条目（736+V61 复核，含本批回填；整包哈希以当批汇报为准，取代 736 登记）。

- [CONSISTENCY_V62_2026-12-25.md](docs/audit/CONSISTENCY_V62_2026-12-25.md) `e3c838a3…dd3` — 一致性 V62 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：738 条目（737+V62 复核，含本批回填；整包哈希以当批汇报为准，取代 737 登记）。

- [CONSISTENCY_V63_2026-12-25.md](docs/audit/CONSISTENCY_V63_2026-12-25.md) `99f17ce6…78a8` — 一致性 V63 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：739 条目（738+V63 复核，含本批回填；整包哈希以当批汇报为准，取代 738 登记）。

- [CONSISTENCY_V64_2026-12-25.md](docs/audit/CONSISTENCY_V64_2026-12-25.md) `8d74ef76…ffc4` — 一致性 V64 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：740 条目（739+V64 复核，含本批回填；整包哈希以当批汇报为准，取代 739 登记）。

- [CONSISTENCY_V65_2026-12-25.md](docs/audit/CONSISTENCY_V65_2026-12-25.md) `648c5597…3d46` — 一致性 V65 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：741 条目（740+V65 复核，含本批回填；整包哈希以当批汇报为准，取代 740 登记）。

- [CONSISTENCY_V66_2026-12-25.md](docs/audit/CONSISTENCY_V66_2026-12-25.md) `e3340e00…1534` — 一致性 V66 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：742 条目（741+V66 复核，含本批回填；整包哈希以当批汇报为准，取代 741 登记）。

- [CONSISTENCY_V67_2026-12-25.md](docs/audit/CONSISTENCY_V67_2026-12-25.md) `64f8b7ad…8cf2` — 一致性 V67 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：743 条目（742+V67 复核，含本批回填；整包哈希以当批汇报为准，取代 742 登记）。

- [CONSISTENCY_V68_2026-12-25.md](docs/audit/CONSISTENCY_V68_2026-12-25.md) `f4b35f2d…4edc` — 一致性 V68 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：744 条目（743+V68 复核，含本批回填；整包哈希以当批汇报为准，取代 743 登记）。

- [CONSISTENCY_V69_2026-12-25.md](docs/audit/CONSISTENCY_V69_2026-12-25.md) `eba0c7cb…7917` — 一致性 V69 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：745 条目（744+V69 复核，含本批回填；整包哈希以当批汇报为准，取代 744 登记）。

- [CONSISTENCY_V70_2026-12-25.md](docs/audit/CONSISTENCY_V70_2026-12-25.md) `5b0c2608…1be5` — 一致性 V70 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：746 条目（745+V70 复核，含本批回填；整包哈希以当批汇报为准，取代 745 登记）。

- [CONSISTENCY_V71_2026-12-25.md](docs/audit/CONSISTENCY_V71_2026-12-25.md) `508bb5c8…620b` — 一致性 V71 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：747 条目（746+V71 复核，含本批回填；整包哈希以当批汇报为准，取代 746 登记）。

- [CONSISTENCY_V72_2026-12-25.md](docs/audit/CONSISTENCY_V72_2026-12-25.md) `6ba7b0ba…3800` — 一致性 V72 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：748 条目（747+V72 复核，含本批回填；整包哈希以当批汇报为准，取代 747 登记）。

- [CONSISTENCY_V73_2026-12-25.md](docs/audit/CONSISTENCY_V73_2026-12-25.md) `d95dd099…f5a6` — 一致性 V73 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：749 条目（748+V73 复核，含本批回填；整包哈希以当批汇报为准，取代 748 登记）。

- [CONSISTENCY_V74_2026-12-25.md](docs/audit/CONSISTENCY_V74_2026-12-25.md) `b0b5b5ac…4b21` — 一致性 V74 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：750 条目（749+V74 复核，含本批回填；整包哈希以当批汇报为准，取代 749 登记）。

- [CONSISTENCY_V75_2026-12-25.md](docs/audit/CONSISTENCY_V75_2026-12-25.md) `73c0724a…692e` — 一致性 V75 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：751 条目（750+V75 复核，含本批回填；整包哈希以当批汇报为准，取代 750 登记）。

- [CONSISTENCY_V76_2026-12-25.md](docs/audit/CONSISTENCY_V76_2026-12-25.md) `7fec01b4…071b` — 一致性 V76 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：752 条目（751+V76 复核，含本批回填；整包哈希以当批汇报为准，取代 751 登记）。

- [CONSISTENCY_V77_2026-12-25.md](docs/audit/CONSISTENCY_V77_2026-12-25.md) `aed60960…8966b` — 一致性 V77 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：753 条目（752+V77 复核，含本批回填；整包哈希以当批汇报为准，取代 752 登记）。

- [CONSISTENCY_V78_2026-12-25.md](docs/audit/CONSISTENCY_V78_2026-12-25.md) `284796a4…6d620` — 一致性 V78 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：754 条目（753+V78 复核，含本批回填；整包哈希以当批汇报为准，取代 753 登记）。

- [CONSISTENCY_V79_2026-12-25.md](docs/audit/CONSISTENCY_V79_2026-12-25.md) `0ef70bf1…75205` — 一致性 V79 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：755 条目（754+V79 复核，含本批回填；整包哈希以当批汇报为准，取代 754 登记）。

- [CONSISTENCY_V80_2026-12-25.md](docs/audit/CONSISTENCY_V80_2026-12-25.md) `a60ea91f…50e3` — 一致性 V80 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：756 条目（755+V80 复核，含本批回填；整包哈希以当批汇报为准，取代 755 登记）。

- [CONSISTENCY_V81_2026-12-25.md](docs/audit/CONSISTENCY_V81_2026-12-25.md) `6c0309aa…bea3` — 一致性 V81 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：757 条目（756+V81 复核，含本批回填；整包哈希以当批汇报为准，取代 756 登记）。

- [CONSISTENCY_V82_2026-12-25.md](docs/audit/CONSISTENCY_V82_2026-12-25.md) `42d4df9d…2803` — 一致性 V82 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：758 条目（757+V82 复核，含本批回填；整包哈希以当批汇报为准，取代 757 登记）。

- [CONSISTENCY_V83_2026-12-25.md](docs/audit/CONSISTENCY_V83_2026-12-25.md) `bea385f7…5232` — 一致性 V83 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：759 条目（758+V83 复核，含本批回填；整包哈希以当批汇报为准，取代 758 登记）。

- [CONSISTENCY_V84_2026-12-25.md](docs/audit/CONSISTENCY_V84_2026-12-25.md) `71628289…d95f` — 一致性 V84 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：760 条目（759+V84 复核，含本批回填；整包哈希以当批汇报为准，取代 759 登记）。

- [CONSISTENCY_V85_2026-12-25.md](docs/audit/CONSISTENCY_V85_2026-12-25.md) `95459147…d3ed` — 一致性 V85 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：761 条目（760+V85 复核，含本批回填；整包哈希以当批汇报为准，取代 760 登记）。

- [CONSISTENCY_V86_2026-12-25.md](docs/audit/CONSISTENCY_V86_2026-12-25.md) `db561a3c…a258` — 一致性 V86 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：762 条目（761+V86 复核，含本批回填；整包哈希以当批汇报为准，取代 761 登记）。

- [CONSISTENCY_V87_2026-12-25.md](docs/audit/CONSISTENCY_V87_2026-12-25.md) `1ea3435c…1036` — 一致性 V87 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：763 条目（762+V87 复核，含本批回填；整包哈希以当批汇报为准，取代 762 登记）。

- [CONSISTENCY_V88_2026-12-25.md](docs/audit/CONSISTENCY_V88_2026-12-25.md) `651fb768…fe08` — 一致性 V88 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：764 条目（763+V88 复核，含本批回填；整包哈希以当批汇报为准，取代 763 登记）。

- [CONSISTENCY_V89_2026-12-25.md](docs/audit/CONSISTENCY_V89_2026-12-25.md) `e1ca4db4…fec0` — 一致性 V89 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：765 条目（764+V89 复核，含本批回填；整包哈希以当批汇报为准，取代 764 登记）。

- [CONSISTENCY_V90_2026-12-25.md](docs/audit/CONSISTENCY_V90_2026-12-25.md) `52c539b2…640a3` — 一致性 V90 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：766 条目（765+V90 复核，含本批回填；整包哈希以当批汇报为准，取代 765 登记）。

- [CONSISTENCY_V91_2026-12-25.md](docs/audit/CONSISTENCY_V91_2026-12-25.md) `9b77ef3c…04d9` — 一致性 V91 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：767 条目（766+V91 复核，含本批回填；整包哈希以当批汇报为准，取代 766 登记）。

- [CONSISTENCY_V92_2026-12-25.md](docs/audit/CONSISTENCY_V92_2026-12-25.md) `77ddf69d…db88` — 一致性 V92 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：768 条目（767+V92 复核，含本批回填；整包哈希以当批汇报为准，取代 767 登记）。

- [CONSISTENCY_V93_2026-12-25.md](docs/audit/CONSISTENCY_V93_2026-12-25.md) `097bbfb2…24db` — 一致性 V93 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：769 条目（768+V93 复核，含本批回填；整包哈希以当批汇报为准，取代 768 登记）。

- [CONSISTENCY_V94_2026-12-25.md](docs/audit/CONSISTENCY_V94_2026-12-25.md) `078d06bd…a548e` — 一致性 V94 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：770 条目（769+V94 复核，含本批回填；整包哈希以当批汇报为准，取代 769 登记）。

- [CONSISTENCY_V95_2026-12-25.md](docs/audit/CONSISTENCY_V95_2026-12-25.md) `c016fb4c…1fff` — 一致性 V95 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：771 条目（770+V95 复核，含本批回填；整包哈希以当批汇报为准，取代 770 登记）。

- [CONSISTENCY_V96_2026-12-25.md](docs/audit/CONSISTENCY_V96_2026-12-25.md) `60ff3845…daa0` — 一致性 V96 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：772 条目（771+V96 复核，含本批回填；整包哈希以当批汇报为准，取代 771 登记）。

- [CONSISTENCY_V97_2026-12-25.md](docs/audit/CONSISTENCY_V97_2026-12-25.md) `e20ec214…35998` — 一致性 V97 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：773 条目（772+V97 复核，含本批回填；整包哈希以当批汇报为准，取代 772 登记）。

- [CONSISTENCY_V98_2026-12-25.md](docs/audit/CONSISTENCY_V98_2026-12-25.md) `303a5387…b105` — 一致性 V98 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：774 条目（773+V98 复核，含本批回填；整包哈希以当批汇报为准，取代 773 登记）。

- [CONSISTENCY_V99_2026-12-25.md](docs/audit/CONSISTENCY_V99_2026-12-25.md) `888575d9…40c9d` — 一致性 V99 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：775 条目（774+V99 复核，含本批回填；整包哈希以当批汇报为准，取代 774 登记）。

- [CONSISTENCY_V100_2026-12-25.md](docs/audit/CONSISTENCY_V100_2026-12-25.md) `9b4e5b71…3000` — 一致性 V100 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：776 条目（775+V100 复核，含本批回填；整包哈希以当批汇报为准，取代 775 登记）。

- [CONSISTENCY_V101_2026-12-25.md](docs/audit/CONSISTENCY_V101_2026-12-25.md) `1e189d47…01c2` — 一致性 V101 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：777 条目（776+V101 复核，含本批回填；整包哈希以当批汇报为准，取代 776 登记）。

- [CONSISTENCY_V102_2026-12-25.md](docs/audit/CONSISTENCY_V102_2026-12-25.md) `2831e386…6198` — 一致性 V102 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：778 条目（777+V102 复核，含本批回填；整包哈希以当批汇报为准，取代 777 登记）。

- [CONSISTENCY_V103_2026-12-25.md](docs/audit/CONSISTENCY_V103_2026-12-25.md) `7ab05f0e…3308` — 一致性 V103 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：779 条目（778+V103 复核，含本批回填；整包哈希以当批汇报为准，取代 778 登记）。

- [CONSISTENCY_V104_2026-12-25.md](docs/audit/CONSISTENCY_V104_2026-12-25.md) `8b42be68…45e4` — 一致性 V104 轻量复核（一致性口径）；静态/文件级证据不得称启动、KMI 运行时、恢复或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：780 条目（779+V104 复核，含本批回填；整包哈希以当批汇报为准，取代 779 登记）。

- [RESTORE_DRILL_2026-12-25.md](docs/recovery/RESTORE_DRILL_2026-12-25.md) `794bb32c…d3765` — 备份恢复演练（恢复口径）；解密完好不得称真机恢复成立，Drive 未回读、口令单副本与 userdata 残余不变，不得称阶段推进或门禁折算。
- [MEMORY_LAYOUT_DRYRUN_2026-12-25.md](docs/boot-chain/MEMORY_LAYOUT_DRYRUN_2026-12-25.md) `3279e68b…95f6` — FD/UKI 内存布局 dry-run（启动链口径）；静态/样本级证据不得称启动或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：782 条目（780+恢复演练与内存布局 dry-run 两文档，含本批回填；整包哈希以当批汇报为准，取代 780 登记）。

- [RESTORE_DRILL_2026-12-25.md](docs/recovery/RESTORE_DRILL_2026-12-25.md) §4 `4b2cd418…7240` — Drive 回读校验补节（恢复口径）；备份件完好不得称真机恢复成立，口令单副本、userdata 与手机 B 集明文残余不变，不得称阶段推进或门禁折算。
- 研究包指针更新：782 条目（条目数不变，恢复演练补 Drive 回读校验节并含本批回填；整包哈希以当批汇报为准，取代此前 782 登记）。

- [PROBE_STAGE1_HOST_SETUP_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_HOST_SETUP_2026-12-25.md) `a8f2c4b9…75a0` — 探针第一段主机接入包（启动链口径）；文档预备不得称已执行或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：783 条目（782+主机接入包，含本批回填；整包哈希以当批汇报为准，取代 782 登记）。

- [SUMMARY_1800_2026-12-25.md](docs/SUMMARY_1800_2026-12-25.md) `d8a9751b…aaf6` — 18 点晚间小结（汇总口径）；不得称阶段推进或门禁折算，探针第二段未授权不得沿用第一段授权。
- 研究包指针更新：784 条目（783+18 点小结，含本批回填；整包哈希以当批汇报为准，取代 783 登记）。

- [PROBE_STAGE1_HOST_SETUP_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_HOST_SETUP_2026-12-25.md) §7 `cb244109…9829` — 主机接入包 DSH 审查补节（启动链口径）；文档预备不得称已执行或真机验证，探针第二段未授权不得沿用第一段授权，不得称阶段推进或门禁折算。
- 研究包指针更新：784 条目（条目数不变，主机接入包补 §7 并含本批回填；整包哈希以当批汇报为准，取代此前 784 登记）。

- [ELAINA_RAS_SERROR_DEEP_2026-12-25.md](docs/ELAINA_RAS_SERROR_DEEP_2026-12-25.md) `d58df50c…7eb2` — 伊蕾娜 RAS/SError 深查（转达口径）；不得称本地实测或阶段推进，探针第二段未授权不得沿用第一段授权，不得称门禁折算。
- 研究包指针更新：785 条目（784+RAS 深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 784 登记）。

- [ELAINA_TPM_MEASURED_BOOT_DEEP_2026-12-25.md](docs/ELAINA_TPM_MEASURED_BOOT_DEEP_2026-12-25.md) `ab6bf6d4…21d3` — 伊蕾娜 TPM/measured boot 深查（转达未本地复核原文，结论 107 份）；公开研究转达证据，TPM 不进分级，三门与运行时全部未关闭。
- [PROBE_STAGE2_USB_PREP_2026-12-25.md](docs/boot-chain/PROBE_STAGE2_USB_PREP_2026-12-25.md) `8e895a48…efc7` — 探针第二段 USB 介质预备清单（文档预备未制备未执行）；流程级证据，第二段未授权，三门与运行时全部未关闭。
- 研究包指针更新：787 条目（785+TPM 深查+USB 预备清单，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 785 登记）。

- [ELAINA_INITRAMFS_UKI_DEEP_2026-12-25.md](docs/ELAINA_INITRAMFS_UKI_DEEP_2026-12-25.md) `7a7247b3…d0a2` — 伊蕾娜 initramfs/UKI 构建深查（转达口径）；不得称本地实测或阶段推进，转达单 dtb 与本地定版冲突不采，探针第二段未授权不得沿用第一段授权，不得称门禁折算。
- [ELAINA_FIRMWARE_LOADING_DEEP_2026-12-25.md](docs/ELAINA_FIRMWARE_LOADING_DEEP_2026-12-25.md) `5af77ca0…9e2` — 伊蕾娜固件加载深查（转达未本地复核原文，结论 109 份、汇总 3265 行）；公开研究转达证据，R-070 供给未满足、固件零分发，三门与运行时全部未关闭。
- 研究包指针更新：789 条目（787+initramfs/UKI 深查+固件加载深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 787 登记）。

- [ELAINA_ROOTFS_DEEP_2026-12-25.md](docs/ELAINA_ROOTFS_DEEP_2026-12-25.md) `d81c07bf…70ba` — 伊蕾娜根文件系统深查（转达口径）；不得称本地实测或阶段推进，转达「切尾部」不解作可用 super 尾部（3.5 GiB 禁用），不构成分区/GPT 授权，不得称门禁折算。
- 研究包指针更新：790 条目（789+根文件系统深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 789 登记）。

- [PROBE_EVIDENCE_ARCHIVE_2026-12-25.md](docs/boot-chain/PROBE_EVIDENCE_ARCHIVE_2026-12-25.md) `12fe9e10…e4cf` — 探针证据归档合成演练（主机侧合成口径）；不得称探针已执行或 UEFI 已验证，合成通过不升级判读，不得称门禁折算。
- 研究包指针更新：792 条目（790+探针证据归档文档+合成脚本，含本批回填；整包哈希以当批汇报为准，取代 790 登记）。

- [ELAINA_GRAPHICS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GRAPHICS_USERSPACE_DEEP_2026-12-25.md) `67cffa2b…c9d` — 伊蕾娜图形用户态深查（转达口径）；不得称本地实测或阶段推进，转达「天马」供应商说不采信（DDIC 未定版），不得称门禁折算。
- 研究包指针更新：793 条目（792+图形用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 792 登记）。

- [ELAINA_AUDIO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_AUDIO_USERSPACE_DEEP_2026-12-25.md) `a7c4e5f2…a062` — 伊蕾娜音频用户态深查（转达口径）；不得称本地实测或阶段推进，转达「codec/amp 查不到」不覆盖本地 WCD9378 拓扑定版，不得称门禁折算。
- 研究包指针更新：794 条目（793+音频用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 793 登记）。

- [ELAINA_NETWORK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NETWORK_USERSPACE_DEEP_2026-12-25.md) `dc9dd1fa…4810` — 伊蕾娜网络用户态深查（转达口径）；不得称本地实测或阶段推进，转达 786x 芯片推断不采信（WCN7750 本地定版），不得称门禁折算。
- [ELAINA_INPUT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_INPUT_USERSPACE_DEEP_2026-12-25.md) `8a0b258d…0e76` — 伊蕾娜输入用户态深查（转达口径）；不得称本地实测或阶段推进，转达「IC 查不到」不覆盖本地 NT38771 定版，不得称门禁折算。
- 研究包指针更新：796 条目（794+网络/输入用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 794 登记）。

- [ELAINA_CAMERA_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CAMERA_USERSPACE_DEEP_2026-12-25.md) `5f80ce2d…d4c` — 伊蕾娜相机用户态深查（转达口径）；不得称本地实测或阶段推进，LYT-600 未证实不得立项，不得称门禁折算。
- 研究包指针更新：797 条目（796+相机用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 796 登记）。

- [ELAINA_SENSORS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SENSORS_USERSPACE_DEEP_2026-12-25.md) `4be4a3ed…3cd` — 伊蕾娜传感器用户态深查（转达口径）；不得称本地实测或阶段推进，H-PD-2 BLOCKED 不得称传感器可用，不得称门禁折算。
- [ELAINA_POWER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_POWER_USERSPACE_DEEP_2026-12-25.md) `0176cd9f…658` — 伊蕾娜电源用户态深查（转达口径）；不得称本地实测或阶段推进，battery-guard 未武装不得称 guard 生效，不得称门禁折算。
- [ELAINA_VIDEO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_USERSPACE_DEEP_2026-12-25.md) `d7613bba…56c` — 伊蕾娜视频用户态深查（转达口径）；不得称本地实测或阶段推进，iris 未立项不得称视频可用，不得称门禁折算。
- 研究包指针更新：800 条目（797+传感器/电源/视频用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 797 登记）。

- [ELAINA_BIOMETRICS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BIOMETRICS_USERSPACE_DEEP_2026-12-25.md) `d2c461f9…dad2f` — 伊蕾娜生物识别用户态深查（转达口径）；不得称本地实测或阶段推进，转达「供应商查不到」不覆盖本地 Goodix FOD+jiiov 双 HAL 登记，指纹排除不立项，不得称门禁折算。
- 研究包指针更新：801 条目（800+生物识别用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 800 登记）。

- [ELAINA_FWUPD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FWUPD_USERSPACE_DEEP_2026-12-25.md) `d232a15a…560b` — 伊蕾娜固件更新用户态深查（转达口径）；不得称本地实测或阶段推进，fwupd 只盘点不得称支持固件更新，capsule 非目标 F-4 永不选，不得称门禁折算。
- 研究包指针更新：802 条目（801+固件更新用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 801 登记）。

- [ELAINA_BLUETOOTH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BLUETOOTH_USERSPACE_DEEP_2026-12-25.md) `14a4d01b…e41f` — 伊蕾娜蓝牙用户态深查（转达口径）；不得称本地实测或阶段推进，转达「芯片查不到」不覆盖本地 WCN7750 登记，btqca load_uA=0 未启用不得称蓝牙可用，不得称门禁折算。
- 研究包指针更新：803 条目（802+蓝牙用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 802 登记）。

- [ELAINA_STORAGE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_STORAGE_USERSPACE_DEEP_2026-12-25.md) `c3434277…544f` — 伊蕾娜存储用户态深查（转达口径）；不得称本地实测或阶段推进，udisks/automount 防线只登记不实施，分区仅设计 PL 无一满足、super 尾部禁用，不得称门禁折算。
- 研究包指针更新：804 条目（803+存储用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 803 登记）。

- [ELAINA_TIME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TIME_USERSPACE_DEEP_2026-12-25.md) `b5e0f0c1…3abc` — 伊蕾娜时间同步用户态深查（转达未本地复核原文，结论 123 份、汇总 3535 行，转达口径）；不得称本地实测或阶段推进，RTC 可读性未知、offset 未定版，不得称门禁折算。
- 研究包指针更新：805 条目（804+时间同步用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 804 登记）。

- [ELAINA_BACKUP_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BACKUP_USERSPACE_DEEP_2026-12-25.md) `f8686721…bc86` — 伊蕾娜备份用户态深查（转达未本地复核原文，结论 124 份、汇总 3551 行，转达口径）；不得称本地实测或阶段推进，userdata 未采、口令单副本，不得称门禁折算。
- 研究包指针更新：806 条目（805+备份用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 805 登记）。

- [ELAINA_LOG_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LOG_USERSPACE_DEEP_2026-12-25.md) `a8e9c387…3eec` — 伊蕾娜日志用户态深查（转达未本地复核原文，结论 125 份、汇总 3568 行，转达口径）；不得称本地实测或阶段推进，动态 ramoops 查不到不得当可用、禁写 HyperOS 先取证，不得称门禁折算。
- 研究包指针更新：807 条目（806+日志用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 806 登记）。

- [ELAINA_SECURITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SECURITY_USERSPACE_DEEP_2026-12-25.md) `c24966ff…db47` — 伊蕾娜安全用户态深查（转达未本地复核原文，结论 126 份、汇总 3584 行，转达口径）；不得称本地实测或阶段推进，AppArmor/Landlock 只登记不启用、SELinux 远期不立项，不得称门禁折算。
- 研究包指针更新：808 条目（807+安全用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 807 登记）。

- [ELAINA_APPS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_APPS_USERSPACE_DEEP_2026-12-25.md) `bbf23662…bfbe` — 伊蕾娜应用生态用户态深查（转达未本地复核原文，结论 127 份、汇总 3601 行，转达口径）；不得称本地实测或阶段推进，Waydroid 内核条件查不到不得假设可用、推送不得承诺 Android 等价，不得称门禁折算。
- 研究包指针更新：809 条目（808+应用生态用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 808 登记）。

- [ELAINA_NOTIFICATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NOTIFICATION_USERSPACE_DEEP_2026-12-25.md) `3c6eddde…88a5` — 伊蕾娜通知用户态深查（转达未本地复核原文，结论 128 份、汇总 3618 行，转达口径）；不得称本地实测或阶段推进，PMIC/马达/AOD 查不到不得假设、勿扰权威层未定版，不得称门禁折算。
- 研究包指针更新：810 条目（809+通知用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 809 登记）。

- [ELAINA_REMOTE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_REMOTE_USERSPACE_DEEP_2026-12-25.md) `283cb8d1…bbe7` — 伊蕾娜远程访问用户态深查（转达未本地复核原文，结论 129 份，转达口径）；不得称本地实测或阶段推进，不开放公网、LUKS 未立项不得假设启用，不得称门禁折算。
- [ELAINA_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md) `fb401e42…573a` — 伊蕾娜无障碍用户态深查（转达未本地复核原文，结论 130 份、汇总 3652 行，转达口径）；不得称本地实测或阶段推进，TalkBack 式手势缺口不得承诺补齐，不得称门禁折算。
- 研究包指针更新：812 条目（810+远程访问+无障碍用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 810 登记）。

- [ELAINA_CLIPBOARD_SHARE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CLIPBOARD_SHARE_USERSPACE_DEEP_2026-12-25.md) `ecd2f79d…8b03` — 伊蕾娜剪贴板共享用户态深查（转达未本地复核原文，结论 131 份、汇总 3670 行，转达口径）；不得称本地实测或阶段推进，独立交换区未立项不得假设实施、FBE 不可直挂不得尝试离线解密，不得称门禁折算。
- 研究包指针更新：813 条目（812+剪贴板共享用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 812 登记）。

- [ELAINA_I18N_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_I18N_USERSPACE_DEEP_2026-12-25.md) `3a9b5a09…1dd` — 伊蕾娜国际化用户态深查（转达未本地复核原文，结论 132 份、汇总 3687 行，转达口径）；不得称本地实测或阶段推进，竖屏 OSK 中文不得承诺可用、RTC 约定不得假设已明，不得称门禁折算。
- 研究包指针更新：814 条目（813+国际化用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 813 登记）。

- [ELAINA_CONTAINER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CONTAINER_USERSPACE_DEEP_2026-12-25.md) `c86844f0…0b6d` — 伊蕾娜容器用户态深查（转达未本地复核原文，结论 133 份、汇总 3706 行，转达口径）；不得称本地实测或阶段推进，rootless/Waydroid 不得假设可用、容器隔离不得称安全边界，不得称门禁折算。
- 研究包指针更新：815 条目（814+容器用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 814 登记）。

- [ELAINA_GAMING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GAMING_USERSPACE_DEEP_2026-12-25.md) `ee8bb38b…4415` — 伊蕾娜游戏用户态深查（转达未本地复核原文，结论 134 份、汇总 3724 行，转达口径）；不得称本地实测或阶段推进，Turnip/Proton 不得假设可用、反作弊不得尝试绕过，不得称门禁折算。
- 研究包指针更新：816 条目（815+游戏用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 815 登记）。

- [ELAINA_OFFICE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_OFFICE_USERSPACE_DEEP_2026-12-25.md) `d1800132…26fc` — 伊蕾娜办公用户态深查（转达未本地复核原文，结论 135 份、汇总 3742 行，转达口径）；不得称本地实测或阶段推进，办公套件不得假设已装配可用，不得称门禁折算。
- 研究包指针更新：817 条目（816+办公用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 816 登记）。

- [ELAINA_DEV_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DEV_USERSPACE_DEEP_2026-12-25.md) `5ca1467d…67e4` — 伊蕾娜开发用户态深查（转达未本地复核原文，结论 136 份、汇总 3759 行，转达口径）；不得称本地实测或阶段推进，builder 不得假设已开通，不得称门禁折算。
- 研究包指针更新：818 条目（817+开发用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 817 登记）。

- [ELAINA_MEDIA_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MEDIA_USERSPACE_DEEP_2026-12-25.md) `7f042dac…47a7` — 伊蕾娜媒体用户态深查（转达未本地复核原文，结论 137 份、汇总 3777 行，转达口径）；不得称本地实测或阶段推进，硬件加速不得假设可用、Widevine 不得按 L1 规划，不得称门禁折算。
- 研究包指针更新：819 条目（818+媒体用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 818 登记）。

- [ELAINA_NAVIGATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NAVIGATION_USERSPACE_DEEP_2026-12-25.md) `3231b8de…d0b3e` — 伊蕾娜导航用户态深查（转达未本地复核原文，结论 138 份、汇总 3794 行，转达口径）；不得称本地实测或阶段推进，假 NMEA 不得称 GNSS 可用、MLS 不得写进方案，不得称门禁折算。
- 研究包指针更新：820 条目（819+导航用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 819 登记）。

- [ELAINA_COMMS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_COMMS_USERSPACE_DEEP_2026-12-25.md) `539efbe5…ee49` — 伊蕾娜通信用户态深查（转达未本地复核原文，结论 139 份、汇总 3812 行，转达口径）；不得称本地实测或阶段推进，微信/QQ 不得假设可用、VoLTE 不得排期，不得称门禁折算。
- 研究包指针更新：821 条目（820+通信用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 820 登记）。

- [ELAINA_HEALTH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HEALTH_USERSPACE_DEEP_2026-12-25.md) `8f82fda2…d946` — 伊蕾娜健康与穿戴用户态深查（转达未本地复核原文，结论 140 份、汇总 3829 行，转达口径）；不得称本地实测或阶段推进，SSC 不得称供步数、Gadgetbridge 不得平移 Linux，不得称门禁折算。
- 研究包指针更新：822 条目（821+健康与穿戴用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 821 登记）。

- [ELAINA_PAYMENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PAYMENT_USERSPACE_DEEP_2026-12-25.md) `5f943219…dc1` — 伊蕾娜支付与金融用户态深查（转达未本地复核原文，结论 141 份、汇总 3845 行，转达口径）；不得称本地实测或阶段推进，Waydroid 不得称银行可用、NFC 不得称可支付，不得称门禁折算。
- 研究包指针更新：823 条目（822+支付与金融用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 822 登记）。

- [ELAINA_READING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_READING_USERSPACE_DEEP_2026-12-25.md) `339687e7…def8` — 伊蕾娜阅读与教育用户态深查（转达未本地复核原文，结论 142 份、汇总 3861 行，转达口径）；不得称本地实测或阶段推进，DRM 不得称有原生路径、桌面形态不得平移移动验收，不得称门禁折算。
- 研究包指针更新：824 条目（823+阅读与教育用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 823 登记）。

- [ELAINA_CREATIVE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CREATIVE_USERSPACE_DEEP_2026-12-25.md) `da2ab8ba…ab6c` — 伊蕾娜创作用户态深查（转达未本地复核原文，结论 143 份、汇总 3878 行，转达口径）；不得称本地实测或阶段推进，Blender 不得称有 Adreno Cycles、压感不得押注，不得称门禁折算。
- 研究包指针更新：825 条目（824+创作用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 824 登记）。

- [ELAINA_LIFESTYLE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LIFESTYLE_USERSPACE_DEEP_2026-12-25.md) `da410b2b…1bf6` — 伊蕾娜生活服务与出行用户态深查（转达未本地复核原文，结论 144 份、汇总 3894 行，转达口径）；不得称本地实测或阶段推进，容器不得称闭环可用、微信 Linux 不得称完整等价，不得称门禁折算。
- 研究包指针更新：826 条目（825+生活服务与出行用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 825 登记）。

- [HANDOVER_ONYX_LINUX_2026-12-25.md](docs/HANDOVER_ONYX_LINUX_2026-12-25.md) `a678ed3b…6c9a` — 技术交接文档（553 行，六部分整理口径）；不得称新实测或门禁折算，未知项保持 UNKNOWN。
- 研究包指针更新：827 条目（826+技术交接文档，含本批回填；整包哈希以当批汇报为准，取代 826 登记）。

- [ELAINA_AIASSISTANT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_AIASSISTANT_USERSPACE_DEEP_2026-12-25.md) `94642f91…942a` — 伊蕾娜 AI 助手用户态深查（转达未本地复核原文，结论 145 份、汇总 3911 行，转达口径）；不得称本地实测或阶段推进，NPU 不得称可用、息屏常听不得承诺，不得称门禁折算。
- [ELAINA_PIM_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PIM_USERSPACE_DEEP_2026-12-25.md) `fc4f319a…a7a` — 伊蕾娜日历任务与联系人用户态深查（转达未本地复核原文，结论 146 份、汇总 3927 行，转达口径）；不得称本地实测或阶段推进，关机闹钟/拼音/农历不得承诺，不得称门禁折算。
- 研究包指针更新：829 条目（827+AI 助手与日历任务联系人用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 827 登记）。

- [ELAINA_PHOTO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PHOTO_USERSPACE_DEEP_2026-12-25.md) `0c90696d…35df` — 伊蕾娜摄影与相册用户态深查（转达未本地复核原文，结论 147 份、汇总 3943 行，转达口径）；不得称本地实测或阶段推进，拍照不得承诺、同步中枢选型未定版，不得称门禁折算。
- 研究包指针更新：830 条目（829+摄影与相册用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 829 登记）。

- [ELAINA_NOTES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NOTES_USERSPACE_DEEP_2026-12-25.md) `1c0f5327…151d` — 伊蕾娜笔记与文档用户态深查（转达未本地复核原文，结论 148 份、汇总 3959 行，转达口径）；不得称本地实测或阶段推进，同步中枢选型未定版、私有云笔记不得承诺自动迁移，不得称门禁折算。
- 研究包指针更新：831 条目（830+笔记与文档用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 830 登记）。

- [ELAINA_FILES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FILES_USERSPACE_DEEP_2026-12-25.md) `94fe8ea2…0a0a8` — 伊蕾娜文件管理用户态深查（转达未本地复核原文，结论 149 份、汇总 3977 行，转达口径）；不得称本地实测或阶段推进，文件管理器/shell 选型未定版、userdata 不得承诺直挂，不得称门禁折算。
- 研究包指针更新：832 条目（831+文件管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 831 登记）。

- [ELAINA_VIDEO_PLAYBACK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_PLAYBACK_USERSPACE_DEEP_2026-12-25.md) `d4aa38c3…d898` — 伊蕾娜视频播放用户态深查（转达未本地复核原文，结论 150 份、汇总 3993 行，转达口径）；不得称本地实测或阶段推进，硬解/Widevine L1 不得承诺，不得称门禁折算。
- 研究包指针更新：833 条目（832+视频播放用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 832 登记）。

- [ELAINA_BROWSER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BROWSER_USERSPACE_DEEP_2026-12-25.md) `5fa8c543…9882` — 伊蕾娜浏览器用户态深查（转达未本地复核原文，结论 151 份、汇总 4008 行，转达口径）；不得称本地实测或阶段推进，浏览器硬解不得承诺，不得称门禁折算。
- 研究包指针更新：834 条目（833+浏览器用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 833 登记）。

- [ELAINA_MUSIC_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MUSIC_USERSPACE_DEEP_2026-12-25.md) `9179b17e…421c` — 伊蕾娜音乐与音频用户态深查（转达未本地复核原文，结论 152 份、汇总 4024 行，转达口径）；不得称本地实测或阶段推进，息屏续播/通话录音不得承诺，不得称门禁折算。
- 研究包指针更新：835 条目（834+音乐与音频用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 834 登记）。

- [ELAINA_LAUNCHER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LAUNCHER_USERSPACE_DEEP_2026-12-25.md) `4ed75085…c94e` — 伊蕾娜主屏启动器用户态深查（转达未本地复核原文，结论 153 份、汇总 4040 行，转达口径）；不得称本地实测或阶段推进，启动器可用性不得承诺，不得称门禁折算。
- 研究包指针更新：836 条目（835+主屏启动器用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 835 登记）。

- [ELAINA_SETTINGS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SETTINGS_USERSPACE_DEEP_2026-12-25.md) `1a3fa669…a407` — 伊蕾娜系统设置与个性化用户态深查（转达未本地复核原文，结论 154 份、汇总 4056 行，转达口径）；不得称本地实测或阶段推进，AOD/指纹解锁不得承诺，不得称门禁折算。
- 研究包指针更新：837 条目（836+系统设置与个性化用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 836 登记）。

- [ELAINA_APPSTORE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_APPSTORE_USERSPACE_DEEP_2026-12-25.md) `6e73a1f7…7ddd` — 伊蕾娜应用商店与软件更新用户态深查（转达未本地复核原文，结论 155 份、汇总 4071 行，转达口径）；不得称本地实测或阶段推进，商店可用性与固件更新不得承诺，不得称门禁折算。
- 研究包指针更新：838 条目（837+应用商店与软件更新用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 837 登记）。

- [ELAINA_IME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_IME_USERSPACE_DEEP_2026-12-25.md) `8275f9b6…6b22` — 伊蕾娜输入法与键盘用户态深查（转达未本地复核原文，结论 156 份、汇总 4087 行，转达口径）；不得称本地实测或阶段推进，中文输入可用性不得承诺，不得称门禁折算。
- 研究包指针更新：839 条目（838+输入法与键盘用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 838 登记）。

- [ELAINA_PASSWORD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PASSWORD_USERSPACE_DEEP_2026-12-25.md) `09facda1…5aef` — 伊蕾娜密码与密钥管理用户态深查（转达未本地复核原文，结论 157 份、汇总 4103 行，转达口径）；不得称本地实测或阶段推进，autofill/passkey 可用性不得承诺，不得称门禁折算。
- 研究包指针更新：840 条目（839+密码与密钥管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 839 登记）。

- [ELAINA_TELEPHONY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TELEPHONY_USERSPACE_DEEP_2026-12-25.md) `101e82ff…7fde` — 伊蕾娜电话与短信用户态深查（转达未本地复核原文，结论 158 份、汇总 4119 行，转达口径）；不得称本地实测或阶段推进，通话/短信可用性不得承诺，不得称门禁折算。
- 研究包指针更新：841 条目（840+电话与短信用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 840 登记）。

- [ELAINA_SMARTHOME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SMARTHOME_USERSPACE_DEEP_2026-12-25.md) `fc9d1fee…0cf4` — 伊蕾娜智能家居与物联网用户态深查（转达未本地复核原文，结论 159 份、汇总 4135 行，转达口径）；不得称本地实测或阶段推进，家居控制可用性不得承诺，不得称门禁折算。
- 研究包指针更新：842 条目（841+智能家居与物联网用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 841 登记）。

- [ELAINA_WEATHER_CLOCK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WEATHER_CLOCK_USERSPACE_DEEP_2026-12-25.md) `4927bbf9…4f0b` — 伊蕾娜天气、时钟与小组件用户态深查（转达未本地复核原文，结论 160 份、汇总 4151 行，转达口径）；不得称本地实测或阶段推进，闹钟/AOD 可用性不得承诺，不得称门禁折算。
- 研究包指针更新：843 条目（842+天气、时钟与小组件用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 842 登记）。

- [ELAINA_TERMINAL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TERMINAL_USERSPACE_DEEP_2026-12-25.md) `6dfcb9c2…e432` — 伊蕾娜终端与 Shell 用户态深查（转达未本地复核原文，结论 161 份、汇总 4167 行，转达口径）；不得称本地实测或阶段推进，终端可用性不得承诺，不得称门禁折算。
- 研究包指针更新：844 条目（843+终端与 Shell 用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 843 登记）。

- [ELAINA_QR_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_QR_USERSPACE_DEEP_2026-12-25.md) `203fcbef…5494` — 伊蕾娜扫码与二维码用户态深查（转达未本地复核原文，结论 162 份、汇总 4185 行，转达口径）；不得称本地实测或阶段推进，扫码/NFC 可用性不得承诺，不得称门禁折算。
- 研究包指针更新：845 条目（844+扫码与二维码用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 844 登记）。

- [ELAINA_FITNESS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FITNESS_USERSPACE_DEEP_2026-12-25.md) `0b90c01d…1d3c` — 伊蕾娜运动与健身记录用户态深查（转达未本地复核原文，结论 163 份、汇总 4202 行，转达口径）；不得称本地实测或阶段推进，运动健身可用性不得承诺，不得称门禁折算。
- 研究包指针更新：846 条目（845+运动与健身记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 845 登记）。

- [ELAINA_UTILITIES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_UTILITIES_USERSPACE_DEEP_2026-12-25.md) `cf581b1c…979b` — 伊蕾娜计算器与小工具用户态深查（转达未本地复核原文，结论 164 份、汇总 4219 行，转达口径）；不得称本地实测或阶段推进，小工具可用性不得承诺，不得称门禁折算。
- 研究包指针更新：847 条目（846+计算器与小工具用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 846 登记）。

- [ELAINA_DESKTOP_MODE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DESKTOP_MODE_USERSPACE_DEEP_2026-12-25.md) `d48d5c4c…a71` — 伊蕾娜桌面模式与外接显示用户态深查（转达未本地复核原文，结论 165 份、汇总 4236 行，转达口径）；不得称本地实测或阶段推进，桌面模式可用性不得承诺，不得称门禁折算。
- 研究包指针更新：848 条目（847+桌面模式与外接显示用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 847 登记）。

- [ELAINA_VOICE_MEMO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VOICE_MEMO_USERSPACE_DEEP_2026-12-25.md) `00f1f98d…b3a8` — 伊蕾娜语音备忘录音用户态深查（转达未本地复核原文，结论 166 份、汇总 4252 行，转达口径）；不得称本地实测或阶段推进，语音备忘可用性不得承诺，不得称门禁折算。
- 研究包指针更新：849 条目（848+语音备忘录音用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 848 登记）。

- [ELAINA_WALLPAPER_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WALLPAPER_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md) `56acf179…dfdf` — 伊蕾娜壁纸与锁屏个性化用户态深查（转达未本地复核原文，结论 167 份、汇总 4268 行，转达口径）；不得称本地实测或阶段推进，壁纸锁屏可用性不得承诺，不得称门禁折算。
- 研究包指针更新：850 条目（849+壁纸与锁屏个性化用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 849 登记）。

- [ELAINA_GAMING_MODE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GAMING_MODE_USERSPACE_DEEP_2026-12-25.md) `de8a7642…3567` — 伊蕾娜游戏模式与性能调度用户态深查（转达未本地复核原文，结论 168 份、汇总 4284 行，转达口径）；不得称本地实测或阶段推进，游戏模式可用性不得承诺，不得称门禁折算。
- 研究包指针更新：851 条目（850+游戏模式与性能调度用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 850 登记）。

- [ELAINA_MULTIUSER_GUEST_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MULTIUSER_GUEST_USERSPACE_DEEP_2026-12-25.md) `a5a84177…d301` — 伊蕾娜多用户与访客模式用户态深查（转达未本地复核原文，结论 169 份、汇总 4300 行，转达口径）；不得称本地实测或阶段推进，多用户访客可用性不得承诺，不得称门禁折算。
- 研究包指针更新：852 条目（851+多用户与访客模式用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 851 登记）。

- [ELAINA_SCREENSHOT_RECORD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SCREENSHOT_RECORD_USERSPACE_DEEP_2026-12-25.md) `fecb237a…a33f` — 伊蕾娜截图与录屏用户态深查（转达未本地复核原文，结论 170 份、汇总 4317 行，转达口径）；不得称本地实测或阶段推进，截图录屏可用性不得承诺，不得称门禁折算。
- 研究包指针更新：853 条目（852+截图与录屏用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 852 登记）。

- [ELAINA_SPLITSCREEN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SPLITSCREEN_USERSPACE_DEEP_2026-12-25.md) `fa480920…bd32` — 伊蕾娜分屏与多窗口用户态深查（转达未本地复核原文，结论 171 份、汇总 4334 行，转达口径）；不得称本地实测或阶段推进，分屏多窗口可用性不得承诺，不得称门禁折算。
- 研究包指针更新：854 条目（853+分屏与多窗口用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 853 登记）。

- [ELAINA_FINDMY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FINDMY_USERSPACE_DEEP_2026-12-25.md) `9263e9c0…66c4` — 伊蕾娜查找设备与防丢失用户态深查（转达未本地复核原文，结论 172 份、汇总 4350 行，转达口径）；不得称本地实测或阶段推进，查找防丢失可用性不得承诺，不得称门禁折算。
- 研究包指针更新：855 条目（854+查找设备与防丢失用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 854 登记）。

- [ELAINA_SHORTCUTS_AUTOMATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SHORTCUTS_AUTOMATION_USERSPACE_DEEP_2026-12-25.md) `d077d2ec…7461` — 伊蕾娜快捷方式与自动化用户态深查（转达未本地复核原文，结论 173 份、汇总 4367 行，转达口径）；不得称本地实测或阶段推进，快捷自动化可用性不得承诺，不得称门禁折算。
- 研究包指针更新：856 条目（855+快捷方式与自动化用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 855 登记）。

- [ELAINA_DUAL_APPS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DUAL_APPS_USERSPACE_DEEP_2026-12-25.md) `b763e980…6a1` — 伊蕾娜应用双开与工作资料用户态深查（转达未本地复核原文，结论 174 份、汇总 4383 行，转达口径）；不得称本地实测或阶段推进，应用双开可用性不得承诺，不得称门禁折算。
- 研究包指针更新：857 条目（856+应用双开与工作资料用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 856 登记）。

- [ELAINA_DISPLAY_COLOR_EYECARE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DISPLAY_COLOR_EYECARE_USERSPACE_DEEP_2026-12-25.md) `89cdcb2c…7b78` — 伊蕾娜显示色彩与护眼用户态深查（转达未本地复核原文，结论 175 份、汇总 4400 行，转达口径）；不得称本地实测或阶段推进，显示色彩护眼可用性不得承诺，不得称门禁折算。
- 研究包指针更新：858 条目（857+显示色彩与护眼用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 857 登记）。

- [ELAINA_GESTURES_BUTTONS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GESTURES_BUTTONS_USERSPACE_DEEP_2026-12-25.md) `bc44c705…eb5f` — 伊蕾娜手势与按键用户态深查（转达未本地复核原文，结论 176 份、汇总 4416 行，转达口径）；不得称本地实测或阶段推进，手势按键可用性不得承诺，不得称门禁折算。
- 研究包指针更新：859 条目（858+手势与按键用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 858 登记）。

- [ELAINA_FONTS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FONTS_USERSPACE_DEEP_2026-12-25.md) `abff1f89…3e8f` — 伊蕾娜字体与排版用户态深查（转达未本地复核原文，结论 177 份、汇总 4432 行，转达口径）；不得称本地实测或阶段推进，字体排版可用性不得承诺，不得称门禁折算。
- 研究包指针更新：860 条目（859+字体与排版用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 859 登记）。

- [ELAINA_RINGTONE_VIBRATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_RINGTONE_VIBRATION_USERSPACE_DEEP_2026-12-25.md) `38001ff3…9c2` — 伊蕾娜铃声与震动反馈用户态深查（转达未本地复核原文，结论 178 份、汇总 4448 行，转达口径）；不得称本地实测或阶段推进，铃声震动可用性不得承诺，不得称门禁折算。
- 研究包指针更新：861 条目（860+铃声与震动反馈用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 860 登记）。

- [ELAINA_GLOBAL_SEARCH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GLOBAL_SEARCH_USERSPACE_DEEP_2026-12-25.md) `3db594d6…d8` — 伊蕾娜全局搜索用户态深查（转达未本地复核原文，结论 179 份、汇总 4464 行，转达口径）；不得称本地实测或阶段推进，全局搜索可用性不得承诺，不得称门禁折算。
- 研究包指针更新：862 条目（861+全局搜索用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 861 登记）。

- [ELAINA_THEME_ICONS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_THEME_ICONS_USERSPACE_DEEP_2026-12-25.md) `304f23af…36d` — 伊蕾娜主题与图标用户态深查（转达未本地复核原文，结论 180 份、汇总 4480 行，转达口径）；不得称本地实测或阶段推进，主题图标可用性不得承诺，不得称门禁折算。
- 研究包指针更新：863 条目（862+主题与图标用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 862 登记）。

- [ELAINA_STATUSBAR_NOTIFICATIONS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_STATUSBAR_NOTIFICATIONS_USERSPACE_DEEP_2026-12-25.md) `9c3771fc…a790` — 伊蕾娜状态栏与通知中心用户态深查（转达未本地复核原文，结论 181 份、汇总 4496 行，转达口径）；不得称本地实测或阶段推进，状态栏通知可用性不得承诺，不得称门禁折算。
- 研究包指针更新：864 条目（863+状态栏与通知中心用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 863 登记）。

- [ELAINA_BATTERY_CHARGING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BATTERY_CHARGING_USERSPACE_DEEP_2026-12-25.md) `4b89d121…1ab0` — 伊蕾娜电池与充电管理用户态深查（转达未本地复核原文，结论 182 份、汇总 4512 行，转达口径）；不得称本地实测或阶段推进，电池充电可用性不得承诺，不得称门禁折算。
- 研究包指针更新：865 条目（864+电池与充电管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 864 登记）。

- [ELAINA_PERMISSIONS_PRIVACY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PERMISSIONS_PRIVACY_USERSPACE_DEEP_2026-12-25.md) `a90560af…cab9` — 伊蕾娜应用权限与隐私指示器用户态深查（转达未本地复核原文，结论 183 份、汇总 4528 行，转达口径）；不得称本地实测或阶段推进，权限隐私可用性不得承诺，不得称门禁折算。
- 研究包指针更新：866 条目（865+应用权限与隐私指示器用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 865 登记）。

- [ELAINA_STORAGE_CLEANUP_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_STORAGE_CLEANUP_USERSPACE_DEEP_2026-12-25.md) `de362bd6…7b00` — 伊蕾娜存储管理与清理用户态深查（转达未本地复核原文，结论 184 份、汇总 4544 行，转达口径）；不得称本地实测或阶段推进，存储清理可用性不得承诺，不得称门禁折算。
- 研究包指针更新：867 条目（866+存储管理与清理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 866 登记）。

- [ELAINA_BRIGHTNESS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BRIGHTNESS_USERSPACE_DEEP_2026-12-25.md) `ab432d01…eaee` — 伊蕾娜亮度与自动亮度用户态深查（转达未本地复核原文，结论 185 份、汇总 4559 行，转达口径）；不得称本地实测或阶段推进，亮度可用性不得承诺，不得称门禁折算。
- 研究包指针更新：868 条目（867+亮度与自动亮度用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 867 登记）。

- [ELAINA_ROTATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ROTATION_USERSPACE_DEEP_2026-12-25.md) `3cea3b58…5a82` — 伊蕾娜屏幕旋转与方向锁定用户态深查（转达未本地复核原文，结论 186 份、汇总 4574 行，转达口径）；不得称本地实测或阶段推进，旋转可用性不得承诺，不得称门禁折算。
- 研究包指针更新：869 条目（868+屏幕旋转与方向锁定用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 868 登记）。

- [ELAINA_AIRPLANE_NETWORK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_AIRPLANE_NETWORK_USERSPACE_DEEP_2026-12-25.md) `893150f2…24ef5` — 伊蕾娜飞行模式与网络切换用户态深查（转达未本地复核原文，结论 187 份、汇总 4589 行，转达口径）；不得称本地实测或阶段推进，飞行模式与网络切换可用性不得承诺，不得称门禁折算。
- 研究包指针更新：870 条目（869+飞行模式与网络切换用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 869 登记）。

- [ELAINA_VOLUME_AUDIO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VOLUME_AUDIO_USERSPACE_DEEP_2026-12-25.md) `99780873…8833` — 伊蕾娜音量与音频输出切换用户态深查（转达未本地复核原文，结论 188 份、汇总 4604 行，转达口径）；不得称本地实测或阶段推进，音量与音频输出切换可用性不得承诺，不得称门禁折算。
- 研究包指针更新：871 条目（870+音量与音频输出切换用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 870 登记）。

- [ELAINA_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md) `be16523a…4107` — 伊蕾娜锁屏与解锁用户态深查（转达未本地复核原文，结论 189 份、汇总 4619 行，转达口径）；不得称本地实测或阶段推进，锁屏与解锁可用性不得承诺，不得称门禁折算。
- 研究包指针更新：872 条目（871+锁屏与解锁用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 871 登记）。

- [ELAINA_VPN_PROXY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VPN_PROXY_USERSPACE_DEEP_2026-12-25.md) `32b70613…f766` — 伊蕾娜 VPN 与代理用户态深查（转达未本地复核原文，结论 190 份、汇总 4634 行，转达口径）；不得称本地实测或阶段推进，VPN 与代理可用性不得承诺，不得称门禁折算。
- 研究包指针更新：873 条目（872+VPN 与代理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 872 登记）。

- [ELAINA_DND_FOCUS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DND_FOCUS_USERSPACE_DEEP_2026-12-25.md) `94383665…e3b1` — 伊蕾娜勿扰与专注模式用户态深查（转达未本地复核原文，结论 191 份、汇总 4649 行，转达口径）；不得称本地实测或阶段推进，勿扰与专注模式可用性不得承诺，不得称门禁折算。
- 研究包指针更新：874 条目（873+勿扰与专注模式用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 873 登记）。

- [ELAINA_BLUETOOTH_PAIRING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BLUETOOTH_PAIRING_USERSPACE_DEEP_2026-12-25.md) `2aeaf83b…20fe` — 伊蕾娜蓝牙配对与连接管理用户态深查（转达未本地复核原文，结论 192 份、汇总 4664 行，转达口径）；不得称本地实测或阶段推进，蓝牙配对与连接管理可用性不得承诺，不得称门禁折算。
- 研究包指针更新：875 条目（874+蓝牙配对与连接管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 874 登记）。

- [ELAINA_WIFI_CONNECTION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WIFI_CONNECTION_USERSPACE_DEEP_2026-12-25.md) `212a1ceb…0c0b` — 伊蕾娜 Wi-Fi 连接管理用户态深查（转达未本地复核原文，结论 193 份、汇总 4679 行，转达口径）；不得称本地实测或阶段推进，Wi-Fi 连接管理可用性不得承诺，不得称门禁折算。
- 研究包指针更新：876 条目（875+Wi-Fi 连接管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 875 登记）。

- [ELAINA_MOBILE_DATA_SIM_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MOBILE_DATA_SIM_USERSPACE_DEEP_2026-12-25.md) `ef401d50…6b0b` — 伊蕾娜移动数据与 SIM 管理用户态深查（转达未本地复核原文，结论 194 份、汇总 4694 行，转达口径）；不得称本地实测或阶段推进，移动数据与 SIM 管理可用性不得承诺，不得称门禁折算。
- 研究包指针更新：877 条目（876+移动数据与 SIM 管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 876 登记）。

- [ELAINA_HOTSPOT_SHARING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HOTSPOT_SHARING_USERSPACE_DEEP_2026-12-25.md) `b2561efb…084d` — 伊蕾娜热点与共享网络用户态深查（转达未本地复核原文，结论 195 份、汇总 4709 行，转达口径）；不得称本地实测或阶段推进，热点与共享网络可用性不得承诺，不得称门禁折算。
- 研究包指针更新：878 条目（877+热点与共享网络用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 877 登记）。

- [ELAINA_USB_MODE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_USB_MODE_USERSPACE_DEEP_2026-12-25.md) `66749977…3b42` — 伊蕾娜 USB 连接模式用户态深查（转达未本地复核原文，结论 196 份、汇总 4724 行，转达口径）；不得称本地实测或阶段推进，USB 连接模式可用性不得承诺，不得称门禁折算。
- 研究包指针更新：879 条目（878+USB 连接模式用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 878 登记）。

- [ELAINA_ACCOUNT_SYNC_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ACCOUNT_SYNC_USERSPACE_DEEP_2026-12-25.md) `aa8d3876…6401` — 伊蕾娜账号与同步用户态深查（转达未本地复核原文，结论 197 份、汇总 4739 行，转达口径）；不得称本地实测或阶段推进，账号与同步可用性不得承诺，不得称门禁折算。
- 研究包指针更新：880 条目（879+账号与同步用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 879 登记）。

- [ELAINA_LOCATION_PERMISSION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LOCATION_PERMISSION_USERSPACE_DEEP_2026-12-25.md) `2bbaa270…35f9` — 伊蕾娜位置定位权限用户态深查（转达未本地复核原文，结论 198 份、汇总 4754 行，转达口径）；不得称本地实测或阶段推进，位置定位权限可用性不得承诺，不得称门禁折算。
- 研究包指针更新：881 条目（880+位置定位权限用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 880 登记）。

- [ELAINA_DEVICE_MANAGEMENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DEVICE_MANAGEMENT_USERSPACE_DEEP_2026-12-25.md) `102f712d…3158` — 伊蕾娜设备管理与企业管控用户态深查（转达未本地复核原文，结论 199 份、汇总 4769 行，转达口径）；不得称本地实测或阶段推进，设备管理与企业管控可用性不得承诺，不得称门禁折算。
- 研究包指针更新：882 条目（881+设备管理与企业管控用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 881 登记）。

- [ELAINA_SCREEN_TIME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SCREEN_TIME_USERSPACE_DEEP_2026-12-25.md) `8440f407…8375` — 伊蕾娜屏幕使用时间与数字健康用户态深查（转达未本地复核原文，结论 200 份、汇总 4782 行，转达口径）；不得称本地实测或阶段推进，屏幕使用时间与数字健康可用性不得承诺，不得称门禁折算。
- 研究包指针更新：883 条目（882+屏幕使用时间与数字健康用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 882 登记）。

- [ELAINA_KEYBOARD_MOUSE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_KEYBOARD_MOUSE_USERSPACE_DEEP_2026-12-25.md) `4a3e6913…abf21` — 伊蕾娜键鼠与外设用户态深查（转达未本地复核原文，结论 201 份、汇总 4795 行，转达口径）；不得称本地实测或阶段推进，键鼠与外设可用性不得承诺，不得称门禁折算。
- 研究包指针更新：884 条目（883+键鼠与外设用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 883 登记）。

- [ELAINA_PARENTAL_CONTROL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PARENTAL_CONTROL_USERSPACE_DEEP_2026-12-25.md) `644f7487…ec4` — 伊蕾娜家长控制用户态深查（转达未本地复核原文，结论 202 份、汇总 4808 行，转达口径）；不得称本地实测或阶段推进，家长控制可用性不得承诺，不得称门禁折算。
- 研究包指针更新：885 条目（884+家长控制用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 884 登记）。

- [ELAINA_SYSTEM_MONITORING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SYSTEM_MONITORING_USERSPACE_DEEP_2026-12-25.md) `5f63ac11…355a` — 伊蕾娜系统监控诊断用户态深查（转达未本地复核原文，结论 203 份、汇总 4821 行，转达口径）；不得称本地实测或阶段推进，系统监控诊断可用性不得承诺，不得称门禁折算。
- 研究包指针更新：886 条目（885+系统监控诊断用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 885 登记）。

- [ELAINA_ARCHIVE_COMPRESSION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ARCHIVE_COMPRESSION_USERSPACE_DEEP_2026-12-25.md) `75f3f0b9…5809` — 伊蕾娜文件压缩归档校验用户态深查（转达未本地复核原文，结论 204 份、汇总 4834 行，转达口径）；不得称本地实测或阶段推进，文件压缩归档校验可用性不得承诺，不得称门禁折算。
- 研究包指针更新：887 条目（886+文件压缩归档校验用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 886 登记）。

- [ELAINA_REMOTE_DESKTOP_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_REMOTE_DESKTOP_USERSPACE_DEEP_2026-12-25.md) `84a4ca4f…0751` — 伊蕾娜远程桌面远程协助用户态深查（转达未本地复核原文，结论 205 份、汇总 4847 行，转达口径）；不得称本地实测或阶段推进，远程桌面远程协助可用性不得承诺，不得称门禁折算。
- 研究包指针更新：888 条目（887+远程桌面远程协助用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 887 登记）。

- [ELAINA_PRINT_SCAN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PRINT_SCAN_USERSPACE_DEEP_2026-12-25.md) `ffaedfb4…e59` — 伊蕾娜打印扫描用户态深查（转达未本地复核原文，结论 206 份、汇总 4860 行，转达口径）；不得称本地实测或阶段推进，打印扫描可用性不得承诺，不得称门禁折算。
- 研究包指针更新：889 条目（888+打印扫描用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 888 登记）。

- [ELAINA_TASK_HABIT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TASK_HABIT_USERSPACE_DEEP_2026-12-25.md) `65342735…bde` — 伊蕾娜任务管理习惯用户态深查（转达未本地复核原文，结论 207 份、汇总 4873 行，转达口径）；不得称本地实测或阶段推进，任务管理习惯可用性不得承诺，不得称门禁折算。
- 研究包指针更新：890 条目（889+任务管理习惯用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 889 登记）。

- [ELAINA_MEETING_VIDEO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MEETING_VIDEO_USERSPACE_DEEP_2026-12-25.md) `aa8228e6…f278` — 伊蕾娜会议视频通话用户态深查（转达未本地复核原文，结论 208 份、汇总 4886 行，转达口径）；不得称本地实测或阶段推进，会议视频通话可用性不得承诺，不得称门禁折算。
- 研究包指针更新：891 条目（890+会议视频通话用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 890 登记）。

- [ELAINA_MINDMAP_WHITEBOARD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MINDMAP_WHITEBOARD_USERSPACE_DEEP_2026-12-25.md) `c7595a80…753d` — 伊蕾娜思维导图白板用户态深查（转达未本地复核原文，结论 209 份、汇总 4899 行，转达口径）；不得称本地实测或阶段推进，思维导图白板可用性不得承诺，不得称门禁折算。
- 研究包指针更新：892 条目（891+思维导图白板用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 891 登记）。

- [ELAINA_ACCOUNTING_INVOICE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ACCOUNTING_INVOICE_USERSPACE_DEEP_2026-12-25.md) `8a5c7483…b2f6` — 伊蕾娜个人记账发票管理用户态深查（转达未本地复核原文，结论 210 份、汇总 4912 行，转达口径）；不得称本地实测或阶段推进，个人记账发票管理可用性不得承诺，不得称门禁折算。
- 研究包指针更新：893 条目（892+个人记账发票管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 892 登记）。

- [ELAINA_TRANSLATION_DICTIONARY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TRANSLATION_DICTIONARY_USERSPACE_DEEP_2026-12-25.md) `b5f74ad4…3f79` — 伊蕾娜翻译词典用户态深查（转达未本地复核原文，结论 211 份、汇总 4925 行，转达口径）；不得称本地实测或阶段推进，翻译词典可用性不得承诺，不得称门禁折算。
- 研究包指针更新：894 条目（893+翻译词典用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 893 登记）。

- [ELAINA_DIARY_JOURNAL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DIARY_JOURNAL_USERSPACE_DEEP_2026-12-25.md) `c3772bce…39b2` — 伊蕾娜日记手账用户态深查（转达未本地复核原文，结论 212 份、汇总 4938 行，转达口径）；不得称本地实测或阶段推进，日记手账可用性不得承诺，不得称门禁折算。
- 研究包指针更新：895 条目（894+日记手账用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 894 登记）。

- [ELAINA_PODCAST_AUDIO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PODCAST_AUDIO_USERSPACE_DEEP_2026-12-25.md) `1030b1c7…5096` — 伊蕾娜播客制作音频编辑用户态深查（转达未本地复核原文，结论 213 份、汇总 4951 行，转达口径）；不得称本地实测或阶段推进，播客制作音频编辑可用性不得承诺，不得称门禁折算。
- 研究包指针更新：896 条目（895+播客制作音频编辑用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 895 登记）。

- [ELAINA_DIGITAL_ID_WALLET_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DIGITAL_ID_WALLET_USERSPACE_DEEP_2026-12-25.md) `3a56f267…0be9` — 伊蕾娜电子证件票夹用户态深查（转达未本地复核原文，结论 214 份、汇总 4964 行，转达口径）；不得称本地实测或阶段推进，电子证件票夹可用性不得承诺，不得称门禁折算。
- 研究包指针更新：897 条目（896+电子证件票夹用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 896 登记）。

- [ELAINA_PET_PLANT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PET_PLANT_USERSPACE_DEEP_2026-12-25.md) `75872199…0fcb7` — 伊蕾娜宠物植物养护用户态深查（转达未本地复核原文，结论 215 份、汇总 4977 行，转达口径）；不得称本地实测或阶段推进，宠物植物养护可用性不得承诺，不得称门禁折算。
- 研究包指针更新：898 条目（897+宠物植物养护用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 897 登记）。

- [ELAINA_RECIPE_COOKING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_RECIPE_COOKING_USERSPACE_DEEP_2026-12-25.md) `df28ef33…573b` — 伊蕾娜菜谱烹饪用户态深查（转达未本地复核原文，结论 216 份、汇总 4990 行，转达口径）；不得称本地实测或阶段推进，菜谱烹饪可用性不得承诺，不得称门禁折算。
- 研究包指针更新：899 条目（898+菜谱烹饪用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 898 登记）。

- [ELAINA_FAMILY_SHARING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FAMILY_SHARING_USERSPACE_DEEP_2026-12-25.md) `173a33e1…d816` — 伊蕾娜家庭共享亲情关怀用户态深查（转达未本地复核原文，结论 217 份、汇总 5003 行，转达口径）；不得称本地实测或阶段推进，家庭共享亲情关怀可用性不得承诺，不得称门禁折算。
- 研究包指针更新：900 条目（899+家庭共享亲情关怀用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 899 登记）。

- [ELAINA_VEHICLE_TRAVEL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VEHICLE_TRAVEL_USERSPACE_DEEP_2026-12-25.md) `ba8fb3ae…c02d` — 伊蕾娜车辆出行记录用户态深查（转达未本地复核原文，结论 218 份、汇总 5016 行，转达口径）；不得称本地实测或阶段推进，车辆出行记录可用性不得承诺，不得称门禁折算。
- 研究包指针更新：901 条目（900+车辆出行记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 900 登记）。

- [ELAINA_CHILD_PARENTING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CHILD_PARENTING_USERSPACE_DEEP_2026-12-25.md) `606932bb…3c36` — 伊蕾娜儿童育儿用户态深查（转达未本地复核原文，结论 219 份、汇总 5029 行，转达口径）；不得称本地实测或阶段推进，儿童育儿可用性不得承诺，不得称门禁折算。
- 研究包指针更新：902 条目（901+儿童育儿用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 901 登记）。

- [ELAINA_FITNESS_TRAINING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FITNESS_TRAINING_USERSPACE_DEEP_2026-12-25.md) `9bf86dcb…8d4a` — 伊蕾娜健身运动训练用户态深查（转达未本地复核原文，结论 220 份、汇总 5042 行，转达口径）；不得称本地实测或阶段推进，健身运动训练可用性不得承诺，不得称门禁折算。
- 研究包指针更新：903 条目（902+健身运动训练用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 902 登记）。

- [ELAINA_MEDICAL_HEALTH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MEDICAL_HEALTH_USERSPACE_DEEP_2026-12-25.md) `30de4a8d…6280` — 伊蕾娜医疗健康记录用户态深查（转达未本地复核原文，结论 221 份、汇总 5055 行，转达口径）；不得称本地实测或阶段推进，医疗健康记录可用性不得承诺，不得称门禁折算。
- 研究包指针更新：904 条目（903+医疗健康记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 903 登记）。

- [ELAINA_SLEEP_SCHEDULE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SLEEP_SCHEDULE_USERSPACE_DEEP_2026-12-25.md) `bad62296…31c6` — 伊蕾娜睡眠作息用户态深查（转达未本地复核原文，结论 222 份、汇总 5068 行，转达口径）；不得称本地实测或阶段推进，睡眠作息可用性不得承诺，不得称门禁折算。
- 研究包指针更新：905 条目（904+睡眠作息用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 904 登记）。

- [ELAINA_NUTRITION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NUTRITION_USERSPACE_DEEP_2026-12-25.md) `42db6a38…4863` — 伊蕾娜饮食营养记录用户态深查（转达未本地复核原文，结论 223 份、汇总 5081 行，转达口径）；不得称本地实测或阶段推进，饮食营养记录可用性不得承诺，不得称门禁折算。
- 研究包指针更新：906 条目（905+饮食营养记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 905 登记）。

- [ELAINA_PERIOD_REPRODUCTIVE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PERIOD_REPRODUCTIVE_USERSPACE_DEEP_2026-12-25.md) `3cfa2b78…4f67` — 伊蕾娜经期生殖健康记录用户态深查（转达未本地复核原文，结论 224 份、汇总 5094 行，转达口径）；不得称本地实测或阶段推进，经期生殖健康记录可用性不得承诺，不得称门禁折算。
- 研究包指针更新：907 条目（906+经期生殖健康记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 906 登记）。

- [ELAINA_MOOD_MENTAL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MOOD_MENTAL_USERSPACE_DEEP_2026-12-25.md) `f9817185…78d2` — 伊蕾娜情绪心理健康用户态深查（转达未本地复核原文，结论 225 份、汇总 5107 行，转达口径）；不得称本地实测或阶段推进，情绪心理健康可用性不得承诺，不得称门禁折算。
- 研究包指针更新：908 条目（907+情绪心理健康用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 907 登记）。

- [ELAINA_HABIT_QUIT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HABIT_QUIT_USERSPACE_DEEP_2026-12-25.md) `8aba8f9a…6982` — 伊蕾娜习惯打卡戒断用户态深查（转达未本地复核原文，结论 226 份、汇总 5120 行，转达口径）；不得称本地实测或阶段推进，习惯打卡戒断可用性不得承诺，不得称门禁折算。
- 研究包指针更新：909 条目（908+习惯打卡戒断用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 908 登记）。

- [ELAINA_ELDERLY_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ELDERLY_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md) `c4f69507…ad44` — 伊蕾娜老年与无障碍关怀用户态深查（转达未本地复核原文，结论 227 份、汇总 5133 行，转达口径）；不得称本地实测或阶段推进，老年与无障碍关怀可用性不得承诺，不得称门禁折算。
- 研究包指针更新：910 条目（909+老年与无障碍关怀用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 909 登记）。

- [ELAINA_JOB_RESUME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_JOB_RESUME_USERSPACE_DEEP_2026-12-25.md) `91f27196…edbc` — 伊蕾娜求职与简历用户态深查（转达未本地复核原文，结论 228 份、汇总 5146 行，转达口径）；不得称本地实测或阶段推进，求职与简历可用性不得承诺，不得称门禁折算。
- 研究包指针更新：911 条目（910+求职与简历用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 910 登记）。

- [ELAINA_WORK_COLLABORATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WORK_COLLABORATION_USERSPACE_DEEP_2026-12-25.md) `06246b19…5b67` — 伊蕾娜工作协作与项目管理用户态深查（转达未本地复核原文，结论 229 份、汇总 5159 行，转达口径）；不得称本地实测或阶段推进，工作协作与项目管理可用性不得承诺，不得称门禁折算。
- 研究包指针更新：912 条目（911+工作协作与项目管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 911 登记）。

- [ELAINA_RENTAL_MOVING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_RENTAL_MOVING_USERSPACE_DEEP_2026-12-25.md) `4e687513…e4cf7` — 伊蕾娜租房与搬家用户态深查（转达未本地复核原文，结论 230 份、汇总 5172 行，转达口径）；不得称本地实测或阶段推进，租房与搬家可用性不得承诺，不得称门禁折算。
- 研究包指针更新：913 条目（912+租房与搬家用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 912 登记）。

- [ELAINA_SECOND_HAND_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SECOND_HAND_USERSPACE_DEEP_2026-12-25.md) `d6068254…a305` — 伊蕾娜二手闲置与回收用户态深查（转达未本地复核原文，结论 231 份、汇总 5185 行，转达口径）；不得称本地实测或阶段推进，二手闲置与回收可用性不得承诺，不得称门禁折算。
- 研究包指针更新：914 条目（913+二手闲置与回收用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 913 登记）。

- [ELAINA_WEDDING_EVENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WEDDING_EVENT_USERSPACE_DEEP_2026-12-25.md) `7a69daf9…7e00` — 伊蕾娜婚礼与活动策划用户态深查（转达未本地复核原文，结论 232 份、汇总 5198 行，转达口径）；不得称本地实测或阶段推进，婚礼与活动策划可用性不得承诺，不得称门禁折算。
- 研究包指针更新：915 条目（914+婚礼与活动策划用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 914 登记）。

- [ELAINA_HOME_RENOVATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HOME_RENOVATION_USERSPACE_DEEP_2026-12-25.md) `70b2d8a7…e7b6` — 伊蕾娜装修与家居改造用户态深查（转达未本地复核原文，结论 233 份、汇总 5211 行，转达口径）；不得称本地实测或阶段推进，装修与家居改造可用性不得承诺，不得称门禁折算。
- 研究包指针更新：916 条目（915+装修与家居改造用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 915 登记）。

- [ELAINA_GARDENING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GARDENING_USERSPACE_DEEP_2026-12-25.md) `49b57bf0…0424` — 伊蕾娜园艺与阳台种植用户态深查（转达未本地复核原文，结论 234 份、汇总 5224 行，转达口径）；不得称本地实测或阶段推进，园艺与阳台种植可用性不得承诺，不得称门禁折算。
- 研究包指针更新：917 条目（916+园艺与阳台种植用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 916 登记）。

- [ELAINA_PET_MEDICAL_INSURANCE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PET_MEDICAL_INSURANCE_USERSPACE_DEEP_2026-12-25.md) `7433fc38…f0b1` — 伊蕾娜宠物医疗与保险用户态深查（转达未本地复核原文，结论 235 份、汇总 5237 行，转达口径）；不得称本地实测或阶段推进，宠物医疗与保险可用性不得承诺，不得称门禁折算。
- 研究包指针更新：918 条目（917+宠物医疗与保险用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 917 登记）。

- [ELAINA_CAMPING_OUTDOOR_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CAMPING_OUTDOOR_USERSPACE_DEEP_2026-12-25.md) `3618d2bd…abc4` — 伊蕾娜露营与户外活动用户态深查（转达未本地复核原文，结论 236 份、汇总 5250 行，转达口径）；不得称本地实测或阶段推进，露营与户外活动可用性不得承诺，不得称门禁折算。
- 研究包指针更新：919 条目（918+露营与户外活动用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 918 登记）。

- [ELAINA_COLLECTIBLES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_COLLECTIBLES_USERSPACE_DEEP_2026-12-25.md) `c892b2d4…d38d` — 伊蕾娜收藏品与贵重物品管理用户态深查（转达未本地复核原文，结论 237 份、汇总 5263 行，转达口径）；不得称本地实测或阶段推进，收藏品与贵重物品管理可用性不得承诺，不得称门禁折算。
- 研究包指针更新：920 条目（919+收藏品与贵重物品管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 919 登记）。

- [ELAINA_HOME_EMERGENCY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HOME_EMERGENCY_USERSPACE_DEEP_2026-12-25.md) `46909f68…1469` — 伊蕾娜家庭应急与防灾用户态深查（转达未本地复核原文，结论 238 份、汇总 5276 行，转达口径）；不得称本地实测或阶段推进，家庭应急与防灾可用性不得承诺，不得称门禁折算。
- 研究包指针更新：921 条目（920+家庭应急与防灾用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 920 登记）。

- [ELAINA_FISHING_WATER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FISHING_WATER_USERSPACE_DEEP_2026-12-25.md) `91da24d3…4bb8` — 伊蕾娜钓鱼与水上活动用户态深查（转达未本地复核原文，结论 239 份、汇总 5289 行，转达口径）；不得称本地实测或阶段推进，钓鱼与水上活动可用性不得承诺，不得称门禁折算。
- 研究包指针更新：922 条目（921+钓鱼与水上活动用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 921 登记）。

- [ELAINA_BIRDWATCHING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BIRDWATCHING_USERSPACE_DEEP_2026-12-25.md) `862d440e…3569` — 伊蕾娜观鸟与自然观察用户态深查（转达未本地复核原文，结论 240 份、汇总 5302 行，转达口径）；不得称本地实测或阶段推进，观鸟与自然观察可用性不得承诺，不得称门禁折算。
- 研究包指针更新：923 条目（922+观鸟与自然观察用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 922 登记）。

- [ELAINA_ASTRONOMY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ASTRONOMY_USERSPACE_DEEP_2026-12-25.md) `7e2f5fb7…93b0` — 伊蕾娜天文与观星用户态深查（转达未本地复核原文，结论 241 份、汇总 5315 行，转达口径）；不得称本地实测或阶段推进，天文与观星可用性不得承诺，不得称门禁折算。
- 研究包指针更新：924 条目（923+天文与观星用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 923 登记）。

- [ELAINA_CYCLING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CYCLING_USERSPACE_DEEP_2026-12-25.md) `1f7070e6…db66` — 伊蕾娜骑行与自行车维护用户态深查（转达未本地复核原文，结论 242 份、汇总 5328 行，转达口径）；不得称本地实测或阶段推进，骑行与自行车维护可用性不得承诺，不得称门禁折算。
- 研究包指针更新：925 条目（924+骑行与自行车维护用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 924 登记）。

- [ELAINA_HIKING_TRAIL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HIKING_TRAIL_USERSPACE_DEEP_2026-12-25.md) `bf7f7f1e…7767` — 伊蕾娜登山徒步与越野跑用户态深查（转达未本地复核原文，结论 243 份、汇总 5341 行，转达口径）；不得称本地实测或阶段推进，登山徒步与越野跑可用性不得承诺，不得称门禁折算。
- 研究包指针更新：926 条目（925+登山徒步与越野跑用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 925 登记）。

- [ELAINA_BOARD_GAMES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BOARD_GAMES_USERSPACE_DEEP_2026-12-25.md) `9548d831…deee` — 伊蕾娜棋牌与桌游用户态深查（转达未本地复核原文，结论 244 份、汇总 5354 行，转达口径）；不得称本地实测或阶段推进，棋牌与桌游可用性不得承诺，不得称门禁折算。
- 研究包指针更新：927 条目（926+棋牌与桌游用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 926 登记）。

- [ELAINA_SKIING_WINTER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SKIING_WINTER_USERSPACE_DEEP_2026-12-25.md) `8b3ce80d…8f7f6` — 伊蕾娜滑雪与冬季活动用户态深查（转达未本地复核原文，结论 245 份、汇总 5367 行，转达口径）；不得称本地实测或阶段推进，滑雪与冬季活动可用性不得承诺，不得称门禁折算。
- 研究包指针更新：928 条目（927+滑雪与冬季活动用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 927 登记）。

- [ELAINA_DIY_CRAFT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DIY_CRAFT_USERSPACE_DEEP_2026-12-25.md) `18eb67f3…af8d` — 伊蕾娜手工与 DIY 制作用户态深查（转达未本地复核原文，结论 246 份、汇总 5380 行，转达口径）；不得称本地实测或阶段推进，手工与 DIY 制作可用性不得承诺，不得称门禁折算。
- 研究包指针更新：929 条目（928+手工与 DIY 制作用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 928 登记）。

- [ELAINA_FILM_TV_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FILM_TV_USERSPACE_DEEP_2026-12-25.md) `6062dca3…7ebd` — 伊蕾娜电影剧集与影音收藏用户态深查（转达未本地复核原文，结论 247 份、汇总 5393 行，转达口径）；不得称本地实测或阶段推进，电影剧集与影音收藏可用性不得承诺，不得称门禁折算。
- 研究包指针更新：930 条目（929+电影剧集与影音收藏用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 929 登记）。

- [ELAINA_PHOTO_POST_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PHOTO_POST_USERSPACE_DEEP_2026-12-25.md) `4a8ca374…addfb` — 伊蕾娜用户态深查批量补齐（转达未本地复核原文，结论 251 份、汇总 5445 行，转达口径）；不得称本地实测或阶段推进，五项可用性不得承诺，不得称门禁折算。
- [ELAINA_MUSIC_INSTRUMENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MUSIC_INSTRUMENT_USERSPACE_DEEP_2026-12-25.md) `4688071f…52fe2` — 伊蕾娜用户态深查批量补齐（转达未本地复核原文，结论 251 份、汇总 5445 行，转达口径）；不得称本地实测或阶段推进，五项可用性不得承诺，不得称门禁折算。
- [ELAINA_WRITING_PUBLISHING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WRITING_PUBLISHING_USERSPACE_DEEP_2026-12-25.md) `29b569d2…51236` — 伊蕾娜用户态深查批量补齐（转达未本地复核原文，结论 251 份、汇总 5445 行，转达口径）；不得称本地实测或阶段推进，五项可用性不得承诺，不得称门禁折算。
- [ELAINA_VIDEO_EDITING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_EDITING_USERSPACE_DEEP_2026-12-25.md) `4bbb17d9…130ac` — 伊蕾娜用户态深查批量补齐（转达未本地复核原文，结论 251 份、汇总 5445 行，转达口径）；不得称本地实测或阶段推进，五项可用性不得承诺，不得称门禁折算。
- 研究包指针更新：934 条目（929+电影/摄影/音乐/写作/视频五份深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 930 登记）。
- [BUILDER_FIRST_TRIAL_RESULT_2026-12-25.md](docs/nixos/BUILDER_FIRST_TRIAL_RESULT_2026-12-25.md) `80d37fe7…` — aarch64 builder 首验结果；远端构建实测不得称真机验证或可启动。
- 研究包指针更新：935 条目（934+builder 首验结果，含本批回填；整包哈希以当批汇报为准）。
- [MESA825_BUILD_RESULT_2026-12-26.md](docs/hardware/MESA825_BUILD_RESULT_2026-12-26.md) `6ac2d083…9b0a` — Mesa 825 构建结果；远端构建实测不得称 GPU 可用或真机验证。
- 研究包指针更新：942 条目（935+7 件，含本批回填；整包哈希以当批汇报为准）。
- [HAKIOS_ONYX_RESEARCH_2026-12-26.md](docs/boot-chain/HAKIOS_ONYX_RESEARCH_2026-12-26.md) `84e275b4…12c3` — HakiOS onyx 公开研究；真机声称自述级，不得称本地验证。
- [UBOOT_ROUTE_EVAL_2026-12-26.md](docs/boot-chain/UBOOT_ROUTE_EVAL_2026-12-26.md) `f5a525d3…d387d` — U-Boot 双轨评估；推荐双轨非替代。
- [UBOOT_HOST_PREP_2026-12-26.md](docs/boot-chain/UBOOT_HOST_PREP_2026-12-26.md) `4ab95804…2e23` — payload 窗 dry-run/x0 转交/booti 验收 14/14；静态合成不得称上机依据。
- 研究包指针更新：946 条目（942+4 件，含本批回填；整包哈希以当批汇报为准）。
- [UBOOT_MAINLINE_PREP_2026-12-26.md](docs/boot-chain/UBOOT_MAINLINE_PREP_2026-12-26.md) `c91908f4…` — U-Boot 首启主线；用户确认复现，公开证据自述级。
- 研究包指针更新：1003 条目（1002+1 件，含本批回填；整包哈希以当批汇报为准）。
