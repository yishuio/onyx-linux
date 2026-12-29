# ONYX-LINUX 任务看板（2026-12-24）

状态：DONE=真正完成 / DESIGN=仅设计 / BLOCKED=卡点 / WAIT-DEVICE=等真机授权 / TODO

## P1 构建审计 / UEFI 启动链 / FDT-initrd / KMI
| 任务 | 状态 | 产出 |
|---|---|---|
| FD 构建+补丁镜像静态验收 | DONE | artifacts/onyx-fd-UNVERIFIED/ |
| 构建审计/SBOM/补丁独立保存 | DONE（见阶段报告） | BUILD_AUDIT、SBOM.md、patches/、BUILD_MATRIX.md |
| UEFI→Linux 交接深入+合成测试 | DONE（见阶段报告） | HANDOFF_DESIGN.md、test-handoff-synthetic.py |
| KMI 工具完善+vendor 依赖分析 | DONE（见阶段报告） | kmi-check/vendor-deps 增强 |
| KMI 真实 CRC | BLOCKED 样本未落实 | 需固件包确认/官方来源 |
| RAM-only 探针 | WAIT-DEVICE | PROBE_DAY_RUNBOOK.md 门禁22项 |

## P2 主线 / 驱动图 / NixOS 最小
| 任务 | 状态 | 产出 |
|---|---|---|
| SM8735 主线调查+迁移方案 | DONE（见阶段报告） | MAINLINE_MIGRATION_ROADMAP.md |
| 驱动依赖图+支持矩阵 | DONE（见阶段报告） | DRIVER_MATRIX.md |
| NixOS Flake/initramfs/USB/SSH 完善 | DONE（见阶段报告） | nixos/ 静态检查 |
| NixOS 求值/构建 | BLOCKED nix 环境缺失 | 待环境 |

## P3 双系统 / 恢复 / CI / QEMU
| 任务 | 状态 | 产出 |
|---|---|---|
| 双系统存储/OTA隔离/恢复比较 | DONE（见阶段报告） | RECOVERY_STATUS.md |
| CI/静态回归套件实际运行 | DONE（见阶段报告） | run-static-checks + 日志 |
| QEMU 通用逻辑验证 | DONE 核查：QEMU不可得已记录 | 可得性记录 |

## P4 桌面 / 性能 / 功耗 / 上游
| 任务 | 状态 | 产出 |
|---|---|---|
| 桌面前置门禁 | DESIGN | DESKTOP_PREREQUISITES.md |
| 上游补丁清单 | DONE（见阶段报告） | MAINLINE_MIGRATION_ROADMAP.md |
| 性能/功耗 | TODO（依赖真机） | — |

## 决策队列
1. 固件样本包选择（国行同版本 Recovery/Fastboot，T1 线索）
2. 备份采集授权（含异地快照）
3. RAM-only 探针单独授权
4. 存储布局/GPT（最后，单独授权）

## 2026-12-24 下一批（主机侧文本审计）
| 任务 | 状态 | 产出 |
|---|---|---|
| 批次4a DtPlatformDxe 审计 | DONE | docs/boot-chain/DT_PLATFORM_AUDIT.md：stock 原样启用否决（NV变量写/fail-open ACPI/pool契约），4b 推荐自备 OnyxDtPublishDxe |
| GKI EFI stub config 核查 | DONE | docs/kernel/GKI_STUB_CONFIG.md：stub完整、DTB_LOADER显式关、LoadFile2/initrd=双通道在、chosen initrd删除升级为正确性要求 |
| UniXNU 0008 对齐核对 | DONE | docs/boot-chain/PATCH_0008_ALIGNMENT.md：本地零体现、Arg0管线不在27片内须自备、重做顺序定版 |
| 批次4b DT发布实现 | TODO（依赖批次2 HOB定版） | 设计已定，未实现 |
| 批次2 SEC守卫/Arg0管线 | TODO | 0008重做清单已备 |

## 2026-12-24 实现准备批（代码草案+合成测试）
| 任务 | 状态 | 产出 |
|---|---|---|
| OnyxDtPublishDxe 最小驱动骨架 | DONE（草案，UNVERIFIED，未构建FD） | edk2/OnyxDtPublishDxe/ .inf/.c/.h/README/STATIC_CHECK，fail-closed发布EFI_DTB_TABLE_GUID，无变量/HII/ACPI，gcc/clang语法+文本检查PASS |
| SEC Arg0管线设计+汇编草案 | DONE（设计+草案，未apply） | docs/boot-chain/SEC_ARG0_PIPELINE.md、patches/0004/0005、SEC_ARG0_PATCH_NOTES.md，静态检查22/22 |
| HOB GUID/结构整合对齐 | DONE | 定版 ff0fe7a7-c766-4676-8a80-9b120b2c0316 / 48B，SEC文档§10 |
| HANDOFF_DESIGN三处修正回填 | DONE | §12追加40行，原文哈希不变 |
| 批次4b/2真实构建接入 | TODO | 需移入onyxPkg、DSC/FDF各一行、构建验收；探针WAIT-DEVICE |

## 2026-12-24 构建树核对批（用户放行后，执行风险拦截下纯文本完成部分）
| 任务 | 状态 | 产出 |
|---|---|---|
| 构建树纯文本核对（HEAD/子模块/补丁文本/pip dist-info） | DONE（文本级） | docs/boot-chain/BUILD_TREE_TEXT_CHECK_2026-12-24.md：全部一致，唯 0003 hunk 头行号差1（手工重构瑕疵，勿直接apply） |
| A1–A6 寄存器覆写审计 | DONE（A4共享范围未知） | docs/boot-chain/SEC_ARG0_A1A6_AUDIT.md：A1/A2/A3/A5/A6 PASS，A4 onyx链PASS/共享未全查；方案A x19 对onyx可落位 |
| 真实 git status/diff、pip list、骨架移入onyxPkg+DSC/FDF、实际构建验收 | BLOCKED 执行风险拦截 | 克隆树触发系统执行风险检查，处理可运行代码；用户泛放行后仍须针对该风险 plain-words 明确确认才可运行 git/构建/复制骨架入树；未绕过 |
| apt 重装 gcc-aarch64/nasm/mono | BLOCKED 同上+工具确认缺失 | 本轮实测三者 MISSING，clang23.1.8/python3.12.3在；待上述确认后处理 |

## 2026-12-24 骨架接入构建批（用户针对执行风险确认后）
| 任务 | 状态 | 产出 |
|---|---|---|
| 真实 git status/diff/log、子模块脏状态、pip freeze | DONE | 本地改动仅0001-0003+MuPatches4个；5子模块干净；0001改名哈希证实；pip freeze 31包一致 |
| 补丁真实 diff 导出 | DONE | 0002逐字一致；0003 hunk头修正@@-15,7；修正前备份backups/2026-12-24-skeleton-build-pre/ |
| apt 重装 gcc-aarch64/nasm/mono | DONE | 13.3.0/2.16.01/6.8.0.105，日志10-apt-reinstall.log EXIT0 |
| OnyxDtPublishDxe 移入 onyxPkg+DSC/FDF | DONE | patches/0006；首构建2编译错误修正（gBS AllocatePages ACPIReclaim） |
| 实际构建+静态验收 | DONE | RELEASE Success 51 images；FVMAIN free2424B未溢出；FD 54b14818…/img b919ad95… ACCEPT_STATIC_ONLY 14/14，UNVERIFIED |
| SEC生产端HOB/批次2 apply | TODO | 驱动预期fail-closed；探针WAIT-DEVICE |

## 2026-12-24 SEC生产端HOB批（全自动）
| 任务 | 状态 | 产出 |
|---|---|---|
| 0004+0005手工落位+守卫本体原创实现 | DONE | patches/0007真实diff；edk2/SecOnyxHandoff/；48B HOB/GUID与消费者一致；落位前备份backups/2026-12-24-sec-hob-pre/ |
| 实际构建+静态验收 | DONE | 日志13/14 Success 51 images；五标记M1-M5在FD；FD c3c51e90…/img 64ae5dd9… ACCEPT_STATIC_ONLY 14/14 UNVERIFIED；报告BUILD_SEC_HOB_2026-12-24.md |
| 守卫host合成测试/A4共享审计 | TODO | 下一批主机侧 |
| RAM-only探针 | WAIT-DEVICE | 门禁不变 |

## 2026-12-24 SEC守卫测试/A4审计/探针清单批（全自动）
| 任务 | 状态 | 产出 |
|---|---|---|
| SEC守卫host合成负例测试 | DONE | scripts/test-sec-guard-synthetic.py 53/53 PASS，已接入run-static-checks；所有权先于解引用零读/initrd缺失fail-closed/跨区重叠溢出/HOB清零/消费者fail-closed |
| A4共享机型补审计 | DONE PASS（树内文本） | docs/boot-chain/SEC_ARG0_A4_SHARED_AUDIT.md：38 PlatformSecLib全不写x19、SecEntry模块外零引用、92机型共用SEC/88共用BootShim；树外ABL未知为探针观察项 |
| 探针前主机清单复核 | DONE NO-GO不变 | docs/boot-chain/PROBE_HOST_CHECKLIST_REVIEW_2026-12-24.md：P-01..05主机备齐，P-06..22待真机/备份/用户授权 |
| RAM-only探针 | WAIT-DEVICE | 门禁未齐，单独授权 |

## 2026-12-24 并行批（固件下载同时，第三方影响+备份手册）
| 任务 | 状态 | 产出 |
|---|---|---|
| 备份采集可执行手册 | DONE | docs/risk/BACKUP_COLLECTION_RUNBOOK.md：★最小集逐项采集类别/校验/异地/勾选总表，不含刷写命令 |
| 固件下载核验 | 并行进行中（本批未碰 firmware/） | 见下载任务汇报 |

- 2026-12-24 CI增强：新增 scripts/check-patches-hob-docs.py（补丁格式/HOB一致性/文档链接+锚点，27/27），接入静态回归 53 pass/0 fail/2 skip；见 docs/ci/CI_STATIC_CHECKS.md。

## 2026-12-24 固件样本下载核验批
| 任务 | 状态 | 产出 |
|---|---|---|
| Fastboot包双索引+官方域名核验 | DONE PASS | xiaomirom/xiaomifirmware文件名一致；cdnorg.d.miui.com与新加坡OSS镜像同ETag/大小；MD5 ee24015b18…前缀实证；SHA256 b3a4f529…；10,781,814,919B |
| 只读提取.ko全集 | DONE | vendor_dlkm 394+system_dlkm 96（与本机计数吻合）+vendor_boot 435，并集630名；firmware/ko-manifest.tsv；anti_version=1；misc自证onyx.cn |
| KMI真实CRC | READY | 样本就绪，候选symvers待构建 |

## 2026-12-24 KMI真实分析批
| 任务 | 状态 | 产出 |
|---|---|---|
| 真实.ko全量离线解析（925条） | DONE | scripts/kmi-real-analysis.py；导入6344唯一/冲突0，导出4529/冲突0，互引mismatch 0，module_layout CRC三来源全同0x4e276f37 |
| 原厂内核导出表提取 | DONE | scripts/extract-stock-kernel-exports.py；8692条，vendor必需3905/3905 CRC全等；kmi-check PASS 6344/6344 |
| 依赖图 | DONE | depends边1200，环0/缺失0，关键模块闭包已记；vendor-deps.py导出解析缺陷已记录 |
| 候选ACK构建取symvers | BLOCKED 执行风险拦截 | 基线修正为r15 4a507830d890（非8d05）；fetch完成未checkout，待用户明确批准checkout/构建；见research/ack-kmi/BUILD_LOG.md、docs/kernel/KMI_REAL_ANALYSIS_2026-12-24.md |

## 2026-12-24 并行线G（双系统分区布局细化，设计only）
| 任务 | 状态 | 产出 |
|---|---|---|
| 独立linux+ESP尺寸/COW/FBE细化 | DESIGN | docs/recovery/DUAL_BOOT_PARTITION_LAYOUT.md：推荐ESP 1GiB+linux 64GiB（下限0.5+32/宽裕2+96）、拓扑userdata\|linux\|ESP、COW预留公式（参数待L-009实测）、FBE按格式化重建假设、PL-01..09门禁；离线新证据super raw 11.0GiB/LP组10.99GiB/A槽求和9.53GiB与lpdump 7.5GiB矛盾记录，R-004不关闭、选项C否决不变 |

## 2026-12-24 并行T：当前口径更新段（依一致性审计 V2，覆盖首表与旧批状态）

> 本看板为流水账：首表、决策队列及各批 TODO/BLOCKED 为落盘时点状态，不改写；多项已被后续批次完成或取代。**引用当前状态以本段及此后最新追加段为准**（并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) 最新段、[STAGE_REPORT_2026-12-24.md](STAGE_REPORT_2026-12-24.md) 最新版互核）。依据：[docs/CONSISTENCY_AUDIT_V2.md](docs/CONSISTENCY_AUDIT_V2.md) V2-02/04/10/11。未碰设备。

| 任务 | 当前状态 | 说明（取代的旧表述） |
|---|---|---|
| 批次4b DT 发布实现（OnyxDtPublishDxe） | DONE（主机侧构建，运行时零验证） | 已移入 onyxPkg 接入 DSC/FDF 并构建；取代「TODO 依赖批次2 HOB 定版」 |
| 批次2 SEC 守卫/Arg0 管线 | DONE（主机侧构建，运行时零验证） | 手工落位、真实 diff patches/0007、守卫合成 53/53、A1–A6 文本级全关闭；取代「TODO」 |
| 固件样本包选择/下载核验 | DONE | 国行 Fastboot 包六步核验、10,781,814,919 B、SHA256 `b3a4f529…`；取代决策队列第 1 项与「T1 线索未下载」 |
| KMI 真实 CRC（样本侧） | DONE | 925 条 .ko、3905/3905 对原厂 CRC 全等、kmi-check 6344/6344 PASS；取代首表「BLOCKED 样本未落实」 |
| 候选 ACK 构建取 symvers | 进行中（已批准） | 用户 2026-12-24 11:07 CST 已确认 `research/ack-kmi/` 内 checkout 并构建，基线只认 r15 `4a507830…`；取代「BLOCKED 执行风险拦截待批准」。结果未出不得预称通过；关闭须 stock+fragment 两版 symvers 全等 + protected/unprotected 两表条数与交集入档（R-064） |
| 签名/protected 三选一 | 待决（等候选两表） | (a) 保留 protected 求交 / (b) 清空清单明示 / (c) 重签 system_dlkm；不得默认，定版记 DECISION_LOG |
| r15 复核旧结论 | TODO（主机侧） | USB gadget/GKI stub/fragment 等以 8d05 为据的结论须在 r15 复核（R-065、V2-01） |
| RESEARCH_INDEX 覆盖 | DONE（补收时点） | 已补收至覆盖缺漏 0；后续新文档落盘后再补一轮；取代 V2-10 的滞后状态 |
| 静态回归 | 54 pass / 0 fail / 2 skip（审计时点快照） | 链接 168 条 0 断裂为审计时点口径，其后追加已改变总数，引用须带时点；静态/合成 ≠ 启动/KMI/恢复验证 |
| 风险登记 | 至少 66 条 | R-064 残余高、R-035 降中；不得再称 63 条全集 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..05 主机备齐，P-06..22 待 ★备份+异地、风险接受、绑哈希单独授权 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 为设计推荐；PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |

当前决策队列（取代文首决策队列）：① 候选构建结果与签名三选一定版 → ② 备份采集授权（含异地快照）与只读信息采集范围 → ③ RAM-only 探针单独授权（绑镜像哈希）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。

## 2026-12-24 并行 CL：面板身份回填（追加段）

> append-only 追加，历史表不改写；依据 [docs/hardware/PANEL_IDENTITY_2026-12-24.md](docs/hardware/PANEL_IDENTITY_2026-12-24.md)。未碰设备。

| 任务 | 当前状态 | 说明 |
|---|---|---|
| 本机面板双供身份（42 vs 36） | DONE（面板节点身份） | 定版 `o10u_42_02_0a`，采集包三字段互证；取代各旧表「本机双供身份未知/待采集」的面板分句 |
| tm/csot 对应 + 触摸固件选择 | TODO（只读采集，待授权） | 采集包无固件名字段；禁止试错加载固件代替识别，G3 门禁不变 |
| strap 电平映射（GPIO27/46） | TODO（只读采集，待授权） | 引脚号已证、电平未采；flags 非电平，不得用 `panel_id=1` 反填 |
| DDIC 型号 / 选供机制 | 未知（不变） | 无 AU655 字符串于 dtbo；default-panel 疑点不变 |
| 校准/回放身份绑定填值 | 可填（面板侧） | `panel_supplier=o10u_42_02_0a`、`panel_id=1`、`cell_id=<panel-cell-id>`；`touch_firmware/strap=null` 明示未绑定 |

## 2026-12-24 并行 CP：采集口径回填（依 CE，覆盖相关旧状态）

> 本段为追加口径，上方流水不改写；引用当前状态以本段及此后最新追加段为准。依据：[docs/evidence/DEVICE_COLLECTION_2026-12-24.md](docs/evidence/DEVICE_COLLECTION_2026-12-24.md)。未碰设备（用户上传只读采集包，证据 13/13 哈希 OK）。

| 任务 | 当前状态 | 说明（取代的旧表述） |
|---|---|---|
| 只读信息采集（槽位/版本/面板/电池/COW/super） | DONE（2026-12-24 11:39 快照） | 槽 `_a`、`OS3.0.303.0.WOLCNXM`、补丁 2026-03-01、面板定版 `o10u_42_02_0a`、电池 `O10U_7550mah_90w` 设计 7550 mAh、COW `none`、userdata 可用约 246.51 GiB（报告值）；时变项探针当天复测。取代决策队列②中「只读信息采集范围」待定部分 |
| super 块设备大小（R-004 子项） | DONE（实测 11.0 GiB） | 11,811,160,064 B 本机实测；metadata 7.5 GiB 为真实值非误读，尾部 3.5 GiB 未覆盖原因未知，R-004 不整体关闭、PL-02（GPT 表项）仍 TODO |
| 面板双供身份 | DONE（42 变体） | `cell_id=<panel-cell-id>`、`panel_id=1`/`PC0`；供应商名/DDIC/strap 电平仍 TODO，不得推断厂商 |
| ★备份采集（整镜像+userdata 文件级+异地） | TODO（不变，未授权执行） | 本包只有启动链/敏感分区哈希，哈希不能替代镜像备份；取代任何「采集包即备份」误读 |
| 未采集开放项 | TODO | GPT 原始表项、设备侧 ARB/`anti_version`、strap 电平、电池供应商、逐分区与官方包字节比对 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | 静态基线值已备，当天复测+★备份+异地+风险接受+绑哈希单独授权仍缺 |
| 双系统存储实施 | DESIGN（不变） | super 尾部 3.5 GiB 与组内余量不得计入 Linux 空间（R-066 加强）；ESP 1 GiB + linux 64 GiB 设计不变 |

当前决策队列（更新）：① 候选 ACK 构建结果与签名三选一定版 → ② ★备份采集授权（含异地快照；只读信息已采）→ ③ RAM-only 探针单独授权（绑镜像哈希，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。

## 2026-12-24 并行 DM：任务看板 V3 追加（append-only，约 11:55 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) V3 段、[阶段报告 V3](docs/STAGE_REPORT_V3_2026-12-24.md) 互核。依据：[一致性审计 V3](docs/audit/CONSISTENCY_V3_2026-12-24.md)、[BUILD_MATRIX.md](BUILD_MATRIX.md) DG 段、[RECOVERY_STATUS.md](RECOVERY_STATUS.md) DG 段、[DECISION_LOG.md](DECISION_LOG.md) DB 段、[RISK_REGISTER.md](RISK_REGISTER.md) DB 段。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 约 11:55 CST 实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空，无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档 |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认，R-064 残余高 |
| SiPolicy 二选一 | 待决（探针授权前定版） | A 介质纪律（P-05M 已挂门禁）/ B 禁用回调补丁（草案未应用未构建，随下次 FD 重建批次 + 验收 14/14 + 新哈希）；未定版探针不放行，R-067 |
| pstore/ramoops 三选一 | 待决（探针镜像放行前定版） | cmdline 禁用 efivars（首选）/ ramoops 唯一后端证据 / 显式接受变量写须单独批准；ramoops 位置已离线关闭，交接未证，R-069 |
| EFI 变量基线 H-1..H-4 | DESIGN，未执行 | 预期写集/基线元数据/复读 diff 未备；无基线不得宣称零写入，R-068 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾为门禁口径；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| ★备份采集 + 异地快照 | TODO（未授权执行） | 采集包哈希 only 不替代整镜像；GPT/NV 加密异地/userdata 文件级/异地均未满足 |
| vendor/odm + WiFi/蓝牙供给清单（W/J） | TODO，无产出 | 约 11:55 CST 实查 `firmware/vendor-odm-manifest.tsv` 不存在；mdt 真实对账 SKIP，供给未闭包，R-070 |
| hashtree 剩余 6 分区真实复算 | TODO（脚本就绪） | `scripts/check-hashtree-super.py` 合成自测 24/24；真实复算未执行，hashtree 仍 2/8、G-D5 部分关闭 |
| OTA payload 写入集解析（L-006） | DESIGN | 解析设计与解析器推进中；L-006 未关闭、PL-04 未满足，不得宣称 OTA 已证不碰 Linux |
| Mesa 825 条目处置 | 待决 | pin Mesa 26.3.3 默认含 KGSL/Zink 但无 825 条目；回移条目 vs 整 pin 升级二选一未定，未求值未构建 |
| stage1 真实 staging / dropbear 断言 | TODO（主机侧接线批） | 登录清单定版、打包断言 75/75（合成）；真实钥注入为用户动作，版本门未断言前不宣称 SSH 就绪，R-071 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/CHANGELOG 补收 + 回归复跑 | TODO（集成批） | V3 审计时点索引未收 45 份、研究包指针漂移（R-072）；回归最新口径 11:47 CST 70/0/4，其后接线复跑前不引用新计数 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部 3.5 GiB 禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | 新增 R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。

## 2026-12-24 并行 EJ：官改口径任务回填（append-only）

> 本段为追加当前口径，不改写上方流水。依据：[SUPER_CAUSE_2026-12-24.md §8](docs/hardware/SUPER_CAUSE_2026-12-24.md)、[SUPER_METADATA_2026-12-24.md §8](docs/hardware/SUPER_METADATA_2026-12-24.md)。用户 2026-12-24 11:59 Asia/Shanghai 自述当前为官改系统、改动很少、底层与官方通用，并推测 super 7.5 GiB 声明域源于此。主机侧登记 only，未碰设备；探针 NO-GO、UNVERIFIED 禁刷不变。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| super 7.5 GiB 成因排查 | 降为可选，不再是推进前置 | 最可信解释为官改制作/刷入时重建 super/LP metadata（形态 + 用户自述，具体环节未证）；取代上方「成因未证、形态像重建、不指认」的优先表述，但不宣称已证实具体工具/时点 |
| R-004 / PL-02 | 仍未整体关闭 / TODO | 物理 11.0 GiB 子项已关闭；GPT 原始表项仍未采集。官改解释不替代 GPT 快照对账 |
| super 尾部使用 | 禁用（不变） | 3.5 GiB 尾部与声明域内余量不得计入 ESP/linux/swap（R-066）；不得改 metadata 扩域 |
| 官方样本基线 | 维持 | 同版本官方包继续作分析基线；不证明 U1 逐字节等同，官改改动清单未知 |
| OTA 处置 | TODO，OTA 前单独评估（不变） | 官改接受官方 OTA 的行为与 7.5 GiB 组上限扩组行为未知；「不必在意」不构成 OTA 处置授权，不得预先手工改 metadata |
| ★备份 + 异地 / RAM-only 探针 | TODO / WAIT-DEVICE·NO-GO（不变） | 官方恢复会覆盖官改改动，备份门禁不因「改动很少」豁免；探针仍须★备份、异地、风险接受与绑镜像哈希单独授权 |

当前决策队列顺序不变：① ACK 候选结果与签名三选一 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权 → ④ 第三方 ROM/REC 与 Linux 划区先后 → ⑤ 存储布局/GPT 实施。本段不授权任何设备动作。

## 2026-12-24 并行 ET：任务看板 V4 追加（append-only，约 12:04 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) ET 段、[阶段报告 V4](docs/STAGE_REPORT_V4_2026-12-24.md) 互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空，无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档（R-064） |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认 |
| vendor/odm + WiFi/蓝牙供给清单（W/J） | TODO，无产出 | 本段实查 `firmware/vendor-odm-manifest.tsv` 不存在；供给未闭包，R-070，SKIP 不折入 PASS |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | 执行准备 E-1..E-5 已定版、禁降级开关；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，现仍 2/8、G-D5 部分关闭、FEC 未验 |
| 启动链区段哈希本机采集 | TODO（未授权） | 样本区段冻结表已备、vbmeta 盐更正已回填；采集须单独批准，哈希不替代整镜像备份，U1 未证 |
| super 7.5 GiB 成因 / R-004 | 降为可选 / 不整体关闭（承 EJ） | 官改重建 metadata 为最可信解释（具体环节未证）；GPT/PL-02 仍 TODO，尾部禁用，OTA 前单独评估 |
| Mesa 825 条目处置 | 待决（M0） | pin 26.3.3 无条目、回移草案 checker 9/0（未应用未构建）；回移 vs 整 pin 升级二选一，未求值，L0 GPU OUT |
| stage1 staging T1–T3 / dropbear T5 | DONE（合成）/ BLOCKED | 模板+materializer 26/26+T3 合成端到端满足；本机无 dropbear ≥2026.95 二进制 T5 不能跑，真实钥为用户动作，R-071 不关闭 |
| OTA payload 真实样本（L-006） | TODO | 解析器 22/22 接回归、参考名单备齐；无真实样本，L-006/PL-04 未关闭，窗口冻结 OTA 建议不变 |
| SiPolicy / pstore / EFI 变量基线 | 待决 / DESIGN | 探针授权前定版，P-05M 已挂门禁；「RAM-only = 零写入」维持目标表述降级，R-067..R-069 |
| ★备份采集 + 异地快照 | TODO（未授权执行） | 采集包哈希/区段冻结表不替代整镜像；官改改动正是官方包无法还原部分，门禁不豁免 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/登记同步 + 回归复跑 | TODO（集成批） | 研究包已更新为 292 条目 `e29ec4df…`（12:02:56 CST 快照，292/292 校验 OK），登记指针待同步；回归 DR 复跑 77/0/7 后并行接线漂移（首跑 77/1/8），以集成复跑为准，R-072 不关闭 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 FK：任务看板 V5 追加（append-only，约 12:08 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) FK 段、[阶段报告 V5](docs/STAGE_REPORT_V5_2026-12-24.md) 互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空，无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档（R-064） |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认 |
| vendor/odm + WiFi/蓝牙供给清单（W/J） | TODO，无产出 | 本段实查 `firmware/vendor-odm-manifest.tsv` 不存在；供给未闭包，R-070，SKIP 不折入 PASS |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | 仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，现仍 2/8、G-D5 部分关闭、FEC 未验 |
| 启动链区段哈希本机采集 | TODO（未授权） | 样本区段冻结表已备、vbmeta 盐更正已回填；采集须单独批准，哈希不替代整镜像备份，U1 未证 |
| super 7.5 GiB 成因 / R-004 | 降为可选 / 不整体关闭（承 EJ） | 官改重建 metadata 为最可信解释（具体环节未证）；GPT/PL-02 仍 TODO，尾部禁用，OTA 前单独评估 |
| Mesa 825 条目处置 | 待决（M0） | pin 26.3.3 无条目、回移草案 checker 9/0（未应用未构建）；回移 vs 整 pin 升级二选一，未求值，L0 GPU OUT |
| stage1 staging T1–T3 / dropbear T5 | DONE（合成）/ BLOCKED | 自建路线已定版（pin aarch64 首选、x86_64 自建上限 `SMOKE_LOGIC_ONLY`、bundled-libtom + 双验）；本机无 ≥2026.95 二进制 T5 不能跑，真实钥为用户动作，R-071 不关闭 |
| reserved/thermal dtbo 判据接回归 | DONE（合成） | reserved 自测 9/9、thermal 自测 11/11、battery-guard 阈值登记一致性 PASS；真实样本均 SKIP，登记 ≠ 标定/交接验证 |
| OTA payload 真实样本（L-006） | TODO | 解析器 22/22 接回归、参考名单备齐；无真实样本，L-006/PL-04 未关闭，窗口冻结 OTA 建议不变 |
| SiPolicy / pstore / EFI 变量基线 | 待决 / DESIGN | 探针授权前定版，P-05M 已挂门禁；「RAM-only = 零写入」维持目标表述降级，R-067..R-069 |
| ★备份采集 + 异地快照 | TODO（未授权执行，当前唯一需用户拍板） | 采集包哈希/区段冻结表不替代整镜像；官改改动正是官方包无法还原部分，门禁不豁免；回复模板已备 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/登记同步 + 回归复跑 | 进行中（集成批） | 索引补收遗漏 0（时点口径）；研究包本段实测 299 条目 `3658d883…`，登记指针待同步；全套回归约 12:07 CST 复跑 **80/0/9**（链接 880 条 0 断裂）、证据哈希 55/0/1，后续接线/重打包须同批同步，R-072 不关闭 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 FZ：任务看板 V6 追加（append-only，约 12:10 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) FZ 段、[阶段报告 V6](docs/STAGE_REPORT_V6_2026-12-24.md) 互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空，无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档（R-064） |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认 |
| vendor/odm + WiFi/蓝牙供给清单（W/J） | 部分（音频子清单）/ 全量 TODO | 音频子清单 370 行已落盘（`artifacts/audio-inventory-2026-12-24/`），但本段实查 `firmware/vendor-odm-manifest.tsv` 仍不存在；供给未闭包，R-070，SKIP 不折入 PASS |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | scratch super.img 本段实查约 3.4 GB 仍增长；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，现仍 2/8、G-D5 部分关闭、FEC 未验 |
| 启动链区段哈希本机采集 | TODO（未授权） | 样本区段冻结表已备；采集须单独批准，哈希不替代整镜像备份，U1 未证 |
| super 7.5 GiB 成因 / R-004 | 降为可选 / 不整体关闭（承 EJ） | 官改重建 metadata 为最可信解释（具体环节未证）；GPT/PL-02 仍 TODO，尾部禁用，OTA 前单独评估 |
| Mesa 825 条目处置 | 待决（M0） | pin 26.3.3 无条目、回移草案 checker 9/0（未应用未构建）；回移 vs 整 pin 升级二选一，未求值，L0 GPU OUT |
| stage1 staging T1–T3 / dropbear T5 | DONE（合成）/ BLOCKED | 自建路线已定版（pin aarch64 首选、x86_64 自建上限 `SMOKE_LOGIC_ONLY`、bundled-libtom + 双验）；T5 仍 `SMOKE_BLOCKED`，真实钥为用户动作，R-071 不关闭 |
| reserved/thermal dtbo 判据接回归 | DONE（合成） | reserved 自测 9/9、thermal 自测 11/11、battery-guard 阈值登记一致性 PASS；真实样本均 SKIP，登记 ≠ 标定/交接验证 |
| OTA payload 真实样本（L-006） | TODO | 解析器 22/22 接回归、参考名单备齐；无真实样本，L-006/PL-04 未关闭，窗口冻结 OTA 建议不变 |
| SiPolicy / pstore / EFI 变量基线 | 待决 / DESIGN | 探针授权前定版，P-05M 已挂门禁；「RAM-only = 零写入」维持目标表述降级，R-067..R-069 |
| ★备份采集 + 异地快照 | TODO（未授权执行，当前唯一需用户拍板） | 采集包哈希/区段冻结表不替代整镜像；官改改动正是官方包无法还原部分，门禁不豁免；回复模板已备 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/登记同步 + 回归复跑 | 进行中（集成批） | 研究包本段实测已滚动至 304 条目 `be2f9a7f…`，登记指针待同步；全套回归约 12:07 CST 实跑 **80/0/9**（链接 880 条 0 断裂）、证据哈希 55/0/1，后续追加/重打包须同批同步，R-072 不关闭 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 GK：任务看板 V7 追加（append-only，约 12:12 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) GK 段、[阶段报告 V7](docs/STAGE_REPORT_V7_2026-12-24.md) 互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档（R-064） |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认 |
| vendor/odm + WiFi/蓝牙供给清单（W/J） | 部分（音频定版）/ 全量 TODO | 音频清单 370 行定版（Fluence 双套选套未知、sipa.bin 定版、双功放协同、ADSP 本体不在 vendor/odm），但本段实查 `firmware/vendor-odm-manifest.tsv` 仍不存在；供给未闭包，R-070，SKIP 不折入 PASS |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | scratch super.img 本段实查约 5.1 GB 仍增长；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，现仍 2/8、G-D5 部分关闭、FEC 未验 |
| 启动链区段哈希本机采集 | TODO（未授权） | 样本区段冻结表已备；采集须单独批准，哈希不替代整镜像备份，U1 未证 |
| super 7.5 GiB 成因 / R-004 | 降为可选 / 不整体关闭（承 EJ） | 官改重建 metadata 为最可信解释（具体环节未证）；GPT/PL-02 仍 TODO，尾部禁用，OTA 前单独评估 |
| Mesa 825 条目处置 | 待决（M0） | pin 26.3.3 无条目、回移草案 checker 9/0（未应用未构建）；回移 vs 整 pin 升级二选一，未求值，L0 GPU OUT |
| stage1 staging T1–T3 / dropbear EQ-1 / T5 | DONE（合成）/ EQ-1 DONE / T5 待冒烟 | EQ-1 取源双验+仓外首建关闭（2026.95、bundled-libtom、`-D` 齐全）；EQ-2/EQ-3 逻辑冒烟待跑上限 `SMOKE_LOGIC_ONLY`，pin aarch64/T5 未关闭，真实钥为用户动作，R-071 不关闭 |
| reserved/thermal dtbo 判据接回归 | DONE（合成） | reserved 自测 9/9、thermal 自测 11/11、battery-guard 阈值登记一致性 PASS；真实样本均 SKIP，登记 ≠ 标定/交接验证 |
| OTA payload 真实样本（L-006） | TODO | 解析器 22/22 接回归、参考名单备齐；无真实样本，L-006/PL-04 未关闭，窗口冻结 OTA 建议不变 |
| SiPolicy / pstore / EFI 变量基线 | 待决 / DESIGN | 探针授权前定版，P-05M 已挂门禁；「RAM-only = 零写入」维持目标表述降级，R-067..R-069 |
| ★备份采集 + 异地快照 | TODO（未授权执行，当前唯一需用户拍板） | 采集包哈希/区段冻结表不替代整镜像；官改改动正是官方包无法还原部分，门禁不豁免；回复模板已备 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/登记同步 + 回归复跑 | 进行中（集成批） | 索引补收遗漏 0（时点口径）；研究包本段实测已滚动至 308 条目 `9c8e914f…`，登记指针待同步（以 EVIDENCE_INDEX 为准）；全套回归约 12:08 CST 实跑 **80/0/9**（链接 962–963 条 0 断裂）、证据哈希 55/0/1，后续追加/重打包须同批同步，R-072 不关闭 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 GW：任务看板 V8 追加（append-only，约 12:14 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) GW 段、[阶段报告 V8](docs/STAGE_REPORT_V8_2026-12-24.md) 互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档（R-064） |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认 |
| vendor/odm + WiFi/蓝牙供给清单（W/J） | 部分（音频定版）/ 全量 TODO | 音频清单 370 行定版，但本段实查 `firmware/vendor-odm-manifest.tsv` 仍不存在；供给未闭包，R-070，SKIP 不折入 PASS |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | scratch super.img 本段实查 6,083,071,488 B 仍增长；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，现仍 2/8、G-D5 部分关闭、FEC 未验 |
| 启动链区段哈希本机采集 | TODO（未授权） | 样本区段冻结表已备；采集须单独批准，哈希不替代整镜像备份，U1 未证 |
| super 7.5 GiB 成因 / R-004 | 降为可选 / 不整体关闭（承 EJ） | 官改重建 metadata 为最可信解释（具体环节未证）；GPT/PL-02 仍 TODO，尾部禁用，OTA 前单独评估 |
| Mesa 825 条目处置 | 待决（M0） | pin 26.3.3 无条目、回移草案 checker 9/0（未应用未构建）；回移 vs 整 pin 升级二选一，未求值，L0 GPU OUT |
| stage1 staging T1–T3 / dropbear EQ-1 / T5 | DONE（合成）/ EQ-1 DONE / T5 待冒烟 | EQ-1 取源双验+仓外首建关闭（2026.95、bundled-libtom、`-D` 齐全）；EQ-2/EQ-3 逻辑冒烟待跑上限 `SMOKE_LOGIC_ONLY`，pin aarch64/T5 未关闭，真实钥为用户动作，R-071 不关闭 |
| reserved/thermal dtbo 判据接回归 | DONE（合成） | reserved 自测 9/9、thermal 自测 11/11、battery-guard 阈值登记一致性 PASS；真实样本均 SKIP，登记 ≠ 标定/交接验证 |
| OTA payload 真实样本（L-006） | TODO | 解析器 22/22 接回归、参考名单备齐；无真实样本，L-006/PL-04 未关闭，窗口冻结 OTA 建议不变 |
| SiPolicy / pstore / EFI 变量基线 | 待决 / DESIGN | 探针授权前定版，P-05M 已挂门禁；「RAM-only = 零写入」维持目标表述降级，R-067..R-069 |
| ★备份采集 + 异地快照 | TODO（未授权执行，当前唯一需用户拍板） | 采集包哈希/区段冻结表不替代整镜像；官改改动正是官方包无法还原部分，门禁不豁免；回复模板已备 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/登记同步 + 回归复跑 | 进行中（集成批） | 索引补收遗漏 0（时点口径）；研究包本段实测 308 条目 `9c8e914f…`（以 EVIDENCE_INDEX 为准）；全套回归约 12:08–12:09 CST 多跑 **80/0/9**、证据哈希本段复跑 55/0/1，后续追加/重打包须同批同步，R-072 不关闭 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。


## 2026-12-24 并行 HB：dropbear EQ-2/EQ-3 任务回填（append-only，约 12:15 CST）

> 本段取代上方各段中“EQ-2/EQ-3 待跑”的时点口径，不改写历史。主机侧登记 only，未碰设备；探针 **NO-GO**、产物 UNVERIFIED 禁止刷写不变。

| 事项 | 状态 | 证据 / 边界 |
|---|---|---|
| stage1 staging T1–T3 / dropbear EQ-1..EQ-3 / T5 | DONE（合成）/ EQ-1 DONE / EQ-2/EQ-3 逻辑面 DONE / T5 开放 | [DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)：S-A+S-B、SMK-01..09/11/12 全过、SMK-10 BLOCKED，判定 `SMOKE_LOGIC_ONLY`；S-C pin aarch64 身份未闭合，不是 `SMOKE_PASS_T5`，busybox/NSS/devtmpfs 面未证，真实钥为用户动作、空钥 fail-closed，R-071 不关闭 |
| ACK 候选内核 / KMI | WAIT（关键路径） | 本段实查候选目录仍为空（0 项），无 symvers/protected 两表；不预称 KMI，签名三选一待交集后定版 |
| vendor/odm 全量供给 manifest | TODO | 本段实查 `firmware/vendor-odm-manifest.tsv` 仍不存在，R-070 未满足；音频子清单不替代全量 manifest |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | 仍记 2/8、FEC 未验；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，部分 scratch 不得作对账输入 |
| ★备份采集 + 异地快照 | TODO（未授权执行，当前唯一需用户拍板） | EQ23 不改变备份门禁；采集包哈希不替代整镜像/异地快照 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | 仍缺 ★备份+异地、风险接受、绑哈希单独授权与当天复测；EQ23 不产生设备授权 |
| 索引/证据登记同步 | 进行中（集成批） | HB 追加后证据登记可能漂移，须同批同步并带时点引用，R-072 不关闭 |

## 2026-12-24 并行 HH：任务看板 V9 追加（append-only，约 12:16 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) HH 段、[阶段报告 V9](docs/STAGE_REPORT_V9_2026-12-24.md) 互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档（R-064） |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认 |
| vendor/odm + WiFi/蓝牙供给清单（W/J） | 部分（音频定版）/ 全量 TODO | 音频清单 370 行定版，但本段实查 `firmware/vendor-odm-manifest.tsv` 仍不存在；供给未闭包，R-070，SKIP 不折入 PASS |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | scratch super.img 本段实查约 7.0 GB 仍增长；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，现仍 2/8、G-D5 部分关闭、FEC 未验 |
| 启动链区段哈希本机采集 | TODO（未授权） | 样本区段冻结表已备；采集须单独批准，哈希不替代整镜像备份，U1 未证 |
| super 7.5 GiB 成因 / R-004 | 降为可选 / 不整体关闭（承 EJ） | 官改重建 metadata 为最可信解释（具体环节未证）；GPT/PL-02 仍 TODO，尾部禁用，OTA 前单独评估 |
| Mesa 825 条目处置 | 待决（M0） | pin 26.3.3 无条目、回移草案 checker 9/0（未应用未构建）；回移 vs 整 pin 升级二选一，未求值，L0 GPU OUT |
| stage1 staging T1–T3 / dropbear EQ-1..EQ-3 / T5 | DONE（合成）/ EQ-1..EQ-3 DONE（逻辑）/ T5 未关闭 | EQ-2/EQ-3 关闭至上限 `SMOKE_LOGIC_ONLY`（SMK-01..09/11/12 全过、SMK-10 BLOCKED）；S-C pin aarch64/`SMOKE_PASS_T5` 未关闭，真实钥为用户动作，R-071 不关闭 |
| reserved/thermal dtbo 判据接回归 | DONE（合成） | reserved 自测 9/9、thermal 自测 11/11、battery-guard 阈值登记一致性 PASS；真实样本均 SKIP，登记 ≠ 标定/交接验证 |
| OTA payload 真实样本（L-006） | TODO | 解析器 22/22 接回归、参考名单备齐；无真实样本，L-006/PL-04 未关闭，窗口冻结 OTA 建议不变 |
| SiPolicy / pstore / EFI 变量基线 | 待决 / DESIGN | 探针授权前定版，P-05M 已挂门禁；「RAM-only = 零写入」维持目标表述降级，R-067..R-069 |
| ★备份采集 + 异地快照 | TODO（未授权执行，当前唯一需用户拍板） | 采集包哈希/区段冻结表不替代整镜像；官改改动正是官方包无法还原部分，门禁不豁免；回复模板已备 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/登记同步 + 回归复跑 | 进行中（集成批） | 索引补收遗漏 0（时点口径）；研究包本段实测 312 条目 `cb676176…`（以 EVIDENCE_INDEX 为准）；全套回归 GR 约 12:13–12:14 CST 实跑 **80/0/9**（链接 1070 条 0 断裂）、证据哈希约 12:15 CST 55/0/1，后续追加/重打包须同批同步，R-072 不关闭 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 HR：任务看板 V10 追加（append-only，约 12:18 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) HR 段、[阶段报告 V10](docs/STAGE_REPORT_V10_2026-12-24.md) 互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。V9 后无实质增量，本表仅更新时点口径。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档（R-064） |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认 |
| vendor/odm + WiFi/蓝牙供给清单（W/J） | 部分（音频定版）/ 全量 TODO | 音频清单 370 行定版，但本段实查 `firmware/vendor-odm-manifest.tsv` 仍不存在；供给未闭包，R-070，SKIP 不折入 PASS |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | scratch super.img 本段实查约 8.1 GB 仍增长；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，现仍 2/8、G-D5 部分关闭、FEC 未验 |
| 启动链区段哈希本机采集 | TODO（未授权） | 样本区段冻结表已备；采集须单独批准，哈希不替代整镜像备份，U1 未证 |
| super 7.5 GiB 成因 / R-004 | 降为可选 / 不整体关闭（承 EJ） | 官改重建 metadata 为最可信解释（具体环节未证）；GPT/PL-02 仍 TODO，尾部禁用，OTA 前单独评估 |
| Mesa 825 条目处置 | 待决（M0） | pin 26.3.3 无条目、回移草案 checker 9/0（未应用未构建）；回移 vs 整 pin 升级二选一，未求值，L0 GPU OUT |
| stage1 staging T1–T3 / dropbear EQ-1..EQ-3 / T5 | DONE（合成）/ EQ-1..EQ-3 DONE（逻辑）/ T5 未关闭 | EQ-2/EQ-3 关闭至上限 `SMOKE_LOGIC_ONLY`（SMK-01..09/11/12 全过、SMK-10 BLOCKED）；S-C pin aarch64/`SMOKE_PASS_T5` 未关闭，真实钥为用户动作，R-071 不关闭 |
| reserved/thermal dtbo 判据接回归 | DONE（合成） | reserved 自测 9/9、thermal 自测 11/11、battery-guard 阈值登记一致性 PASS；真实样本均 SKIP，登记 ≠ 标定/交接验证 |
| OTA payload 真实样本（L-006） | TODO | 解析器 22/22 接回归、参考名单备齐；无真实样本，L-006/PL-04 未关闭，窗口冻结 OTA 建议不变 |
| SiPolicy / pstore / EFI 变量基线 | 待决 / DESIGN | 探针授权前定版，P-05M 已挂门禁；「RAM-only = 零写入」维持目标表述降级，R-067..R-069 |
| ★备份采集 + 异地快照 | TODO（未授权执行，当前唯一需用户拍板） | 采集包哈希/区段冻结表不替代整镜像；官改改动正是官方包无法还原部分，门禁不豁免；回复模板已备 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/登记同步 + 回归复跑 | 进行中（集成批） | 索引补收 V9 时点遗漏 0；研究包本段实测 316 条目 `d59e4ca9…`、HP 已同步登记（以 EVIDENCE_INDEX 为准）；全套回归 GR 约 12:13–12:14 CST 实跑 **80/0/9**（链接 1070 条 0 断裂）、证据哈希约 12:17 CST 55/0/1（本段复跑瞬态 55/2/1 后回到 55/0/1），后续追加/重打包须同批同步，R-072 不关闭 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 IA：任务看板 V11 追加（append-only，约 12:19 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) IA 段、[阶段报告 V11](docs/STAGE_REPORT_V11_2026-12-24.md) 互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。V10 后唯一实质增量为全量 vendor/odm manifest 落盘，供给对账未做、R-070 不关闭。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档（R-064） |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认 |
| vendor/odm 全量供给 manifest（GI） | DONE（清单落盘）/ 供给闭包 TODO | `firmware/vendor-odm-manifest.tsv` 6,196 行、SHA256 `ee15659f…e3ae`（[登记文档](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)），音频 370/370 命中一致，BO §8.1/§8.2 关闭；369 token 求交、独立镜像成员清单、`.mdt` 分段、反向表未做，R-070 不关闭，manifest 存在 ≠ 供给闭包 |
| WiFi/蓝牙供给（J） | 部分 / 待独立镜像 | `bd_o10u.elf`、orne 蓝牙固件、`hmt*` 不在 vendor/odm 表内，不得宣称 MISSING；待 NON-HLOS/BTFM/MODEM-FW 成员清单后求交 |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | scratch super.img 本段实查约 9.3 GB 仍增长；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，现仍 2/8、G-D5 部分关闭、FEC 未验 |
| 启动链区段哈希本机采集 | TODO（未授权） | 样本区段冻结表已备；采集须单独批准，哈希不替代整镜像备份，U1 未证 |
| super 7.5 GiB 成因 / R-004 | 降为可选 / 不整体关闭（承 EJ） | 官改重建 metadata 为最可信解释（具体环节未证）；GPT/PL-02 仍 TODO，尾部禁用，OTA 前单独评估 |
| Mesa 825 条目处置 | 待决（M0） | pin 26.3.3 无条目、回移草案 checker 9/0（未应用未构建）；回移 vs 整 pin 升级二选一，未求值，L0 GPU OUT |
| stage1 staging T1–T3 / dropbear EQ-1..EQ-3 / T5 | DONE（合成）/ EQ-1..EQ-3 DONE（逻辑）/ T5 未关闭 | EQ-2/EQ-3 关闭至上限 `SMOKE_LOGIC_ONLY`（SMK-01..09/11/12 全过、SMK-10 BLOCKED）；S-C pin aarch64/`SMOKE_PASS_T5` 未关闭，真实钥为用户动作，R-071 不关闭 |
| reserved/thermal dtbo 判据接回归 | DONE（合成） | reserved 自测 9/9、thermal 自测 11/11、battery-guard 阈值登记一致性 PASS；真实样本均 SKIP，登记 ≠ 标定/交接验证 |
| OTA payload 真实样本（L-006） | TODO | 解析器 22/22 接回归、参考名单备齐；无真实样本，L-006/PL-04 未关闭，窗口冻结 OTA 建议不变 |
| SiPolicy / pstore / EFI 变量基线 | 待决 / DESIGN | 探针授权前定版，P-05M 已挂门禁；「RAM-only = 零写入」维持目标表述降级，R-067..R-069 |
| ★备份采集 + 异地快照 | TODO（未授权执行，当前唯一需用户拍板） | 采集包哈希/区段冻结表不替代整镜像；官改改动正是官方包无法还原部分，门禁不豁免；回复模板已备 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/登记同步 + 回归复跑 | 进行中（集成批） | 索引补收 V10 时点遗漏 0（239 文件）；研究包本段实测 324 条目 `468ad3e5…`、登记未同步（以 EVIDENCE_INDEX 为准）；全套回归 GR 约 12:13–12:14 CST 实跑 **80/0/9**（链接 1070 条 0 断裂）、证据哈希本段约 12:19 CST 53/2/1（驱动矩阵追加+研究包滚动漂移），后续追加/重打包须同批同步，R-072 不关闭 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。


## 2026-12-24 并行 IN：任务看板 V12 追加（append-only，约 12:21 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) IN 段、[阶段报告 V12](docs/STAGE_REPORT_V12_2026-12-24.md) 互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。V11 后无门禁跨越，增量为看板/路线回填、报告/简报 V12、一致性 V11、研究包原子重打包与登记同步。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档（R-064） |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认 |
| vendor/odm 全量供给 manifest（GI） | DONE（清单落盘）/ 供给闭包 TODO | 本段复算 `firmware/vendor-odm-manifest.tsv` 719,991 B、6,196 行、SHA256 `ee15659f…e3ae`（[登记文档](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)）；369 token 求交、独立镜像成员清单、`.mdt` 分段、反向表未做，R-070 不关闭，manifest 存在 ≠ 供给闭包 |
| WiFi/蓝牙供给（J） | 部分 / 待独立镜像 | `bd_o10u.elf`、orne 蓝牙固件、`hmt*` 不在 vendor/odm 表内，不得宣称 MISSING；待 NON-HLOS/BTFM/MODEM-FW 成员清单后求交 |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | scratch super.img 本段实查 10,196,658,420 B 仍增长；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，现仍 2/8、G-D5 部分关闭、FEC 未验 |
| 启动链区段哈希本机采集 | TODO（未授权） | 样本区段冻结表已备；采集须单独批准，哈希不替代整镜像备份，U1 未证 |
| super 7.5 GiB 成因 / R-004 | 降为可选 / 不整体关闭（承 EJ） | 官改重建 metadata 为最可信解释（具体环节未证）；GPT/PL-02 仍 TODO，尾部禁用，OTA 前单独评估 |
| Mesa 825 条目处置 | 待决（M0） | pin 26.3.3 无条目、回移草案 checker 9/0（未应用未构建）；回移 vs 整 pin 升级二选一，未求值，L0 GPU OUT |
| stage1 staging T1–T3 / dropbear EQ-1..EQ-3 / T5 | DONE（合成）/ EQ-1..EQ-3 DONE（逻辑）/ T5 未关闭 | EQ-2/EQ-3 关闭至上限 `SMOKE_LOGIC_ONLY`（SMK-01..09/11/12 全过、SMK-10 BLOCKED）；S-C pin aarch64/`SMOKE_PASS_T5` 未关闭，真实钥为用户动作，R-071 不关闭 |
| reserved/thermal dtbo 判据接回归 | DONE（合成） | reserved 自测 9/9、thermal 自测 11/11、battery-guard 阈值登记一致性 PASS；真实样本均 SKIP，登记 ≠ 标定/交接验证 |
| OTA payload 真实样本（L-006） | TODO | 解析器 22/22 接回归、参考名单备齐；无真实样本，L-006/PL-04 未关闭，窗口冻结 OTA 建议不变 |
| SiPolicy / pstore / EFI 变量基线 | 待决 / DESIGN | 探针授权前定版，P-05M 已挂门禁；「RAM-only = 零写入」维持目标表述降级，R-067..R-069 |
| ★备份采集 + 异地快照 | TODO（未授权执行，当前唯一需用户拍板） | 采集包哈希/区段冻结表不替代整镜像；官改改动正是官方包无法还原部分，门禁不豁免；回复模板已备 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/登记同步 + 回归复跑 | 进行中（集成批） | 研究包本段复算 324 条目 `468ad3e5…`、HX 原子落盘、IF 已同步登记（以 EVIDENCE_INDEX 为准）；回归 HN 约 12:18–12:19 CST 实跑 **79/1/9**（链接 1229 条 0 断裂，唯一 FAIL 登记漂移）、证据哈希本段约 12:21 CST 55/0/1（同步窗口），后续追加/重打包须同批同步，R-072 不关闭 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 IS：任务看板 V13 追加（append-only，约 12:22 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) IS 段、[阶段报告 V13](docs/STAGE_REPORT_V13_2026-12-24.md) 互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。V12 后无实质增量、无门禁跨越，本表仅更新时点口径。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档（R-064） |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认 |
| vendor/odm 全量供给 manifest（GI） | DONE（清单落盘）/ 供给闭包 TODO | 本段复算 `firmware/vendor-odm-manifest.tsv` 719,991 B、6,196 行、SHA256 `ee15659f…e3ae`（[登记文档](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)）；369 token 求交、独立镜像成员清单、`.mdt` 分段、反向表未做，R-070 不关闭，manifest 存在 ≠ 供给闭包 |
| WiFi/蓝牙供给（J） | 部分 / 待独立镜像 | `bd_o10u.elf`、orne 蓝牙固件、`hmt*` 不在 vendor/odm 表内，不得宣称 MISSING；待 NON-HLOS/BTFM/MODEM-FW 成员清单后求交 |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | scratch super.img 本段实查 10,196,658,420 B、短时大小稳定但未见全六结果登记；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，现仍 2/8、G-D5 部分关闭、FEC 未验 |
| 启动链区段哈希本机采集 | TODO（未授权） | 样本区段冻结表已备；采集须单独批准，哈希不替代整镜像备份，U1 未证 |
| super 7.5 GiB 成因 / R-004 | 降为可选 / 不整体关闭（承 EJ） | 官改重建 metadata 为最可信解释（具体环节未证）；GPT/PL-02 仍 TODO，尾部禁用，OTA 前单独评估 |
| Mesa 825 条目处置 | 待决（M0） | pin 26.3.3 无条目、回移草案 checker 9/0（未应用未构建）；回移 vs 整 pin 升级二选一，未求值，L0 GPU OUT |
| stage1 staging T1–T3 / dropbear EQ-1..EQ-3 / T5 | DONE（合成）/ EQ-1..EQ-3 DONE（逻辑）/ T5 未关闭 | EQ-2/EQ-3 关闭至上限 `SMOKE_LOGIC_ONLY`（SMK-01..09/11/12 全过、SMK-10 BLOCKED）；S-C pin aarch64/`SMOKE_PASS_T5` 未关闭，真实钥为用户动作，R-071 不关闭 |
| reserved/thermal dtbo 判据接回归 | DONE（合成） | reserved 自测 9/9、thermal 自测 11/11、battery-guard 阈值登记一致性 PASS；真实样本均 SKIP，登记 ≠ 标定/交接验证 |
| OTA payload 真实样本（L-006） | TODO | 解析器 22/22 接回归、参考名单备齐；无真实样本，L-006/PL-04 未关闭，窗口冻结 OTA 建议不变 |
| SiPolicy / pstore / EFI 变量基线 | 待决 / DESIGN | 探针授权前定版，P-05M 已挂门禁；「RAM-only = 零写入」维持目标表述降级，R-067..R-069 |
| ★备份采集 + 异地快照 | TODO（未授权执行，当前唯一需用户拍板） | 采集包哈希/区段冻结表不替代整镜像；官改改动正是官方包无法还原部分，门禁不豁免；回复模板已备 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/登记同步 + 回归复跑 | 进行中（集成批） | 研究包本段复算 324 条目 `468ad3e5…`、HX 原子落盘、IF 已同步登记（以 EVIDENCE_INDEX 为准）；回归 HN 约 12:18–12:19 CST 实跑 **79/1/9**（链接 1229 条 0 断裂，唯一 FAIL 登记漂移）、证据哈希本段约 12:22 CST 55/0/1（同步窗口），后续追加/重打包须同批同步，R-072 不关闭 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 IV：对账回填任务看板（append-only，约 12:23 CST）

> 本段为追加当前口径，不改写上方流水；与上方「369 token 求交/反向表未做」冲突时以本段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) IV 段、[FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md) 互核。主机侧登记 only，未碰设备；产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| 369 token 需求×供给对账（IC） | DONE（限 vendor/odm）/ 供给闭包 TODO | 六类闭合：SUPPLIED 23 / AMBIG 0 / MISSING 323 / TEMPLATE-INST 10 / PERSIST-ONLY 2 / OUT-OF-SCOPE 11；判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，BO §6 满足 4/7，R-070 不关闭。MISSING 只表示 vendor/odm 内无同名 |
| onyx 子集供给（49 项） | 部分供给 / 待独立镜像 | SUPPLIED 11 / PERSIST 1 / MISSING 37，其中 27 件预期独立镜像（WiFi 13+远程 12+蓝牙 2）不得宣称真缺失；aw882xx PID monitor 八件全无为新发现，L1/L2 阻塞、L0 静默不受影响 |
| 独立镜像成员清单+重跑求交 | TODO | NON-HLOS/BTFM/MODEM-FW/dspso 清单、`.mdt` 分段枚举、PID monitor 供给源、RTP 映射证明未做；反向表已做（356 件命中 54、未命中 302） |
| 其余门禁 | 不变 | 候选目录仍空、无 symvers/两表；hashtree 仍 2/8；dropbear `SMOKE_LOGIC_ONLY`；三道门未跨，②★备份+异地为当前唯一需用户拍板项 |

当前决策队列顺序不变（① 候选→交集→签名定版 → ② ★备份+异地 → ③ 绑哈希探针授权 → ④ 第三方/划区先后 → ⑤ GPT 实施）。本段不授权任何设备动作。

## 2026-12-24 并行 JC：任务看板 V14 追加（append-only，约 12:24 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) JC 段、[阶段报告 V14](docs/STAGE_REPORT_V14_2026-12-24.md) 互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。V13 后实质增量为 369 token 对账完成，其余为回归复跑、报告/简报 V14、一致性 V12、路线 V11、索引补收 V13、研究包再滚动与登记同步；无门禁跨越。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档（R-064） |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认 |
| vendor/odm 全量供给 manifest（GI） | DONE（清单落盘） | 本段复算 `firmware/vendor-odm-manifest.tsv` 719,991 B、6,196 行、SHA256 `ee15659f…e3ae`（[登记文档](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)）；manifest 存在 ≠ 供给闭包 |
| 369 token 需求×供给对账（IC/IV） | DONE（限 vendor/odm）/ 供给闭包 TODO | 六类闭合：SUPPLIED 23 / AMBIG 0 / MISSING 323 / TEMPLATE-INST 10 / PERSIST-ONLY 2 / OUT-OF-SCOPE 11；判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，BO §6 满足 4/7，R-070 不关闭。MISSING 只表示 vendor/odm 内无同名 |
| onyx 子集供给（49 项） | 部分供给 / 待独立镜像 | SUPPLIED 11 / PERSIST 1 / MISSING 37，其中 27 件预期独立镜像（WiFi 13+远程 12+蓝牙 2）不得宣称真缺失；aw882xx PID monitor 八件全无，L1/L2 阻塞、L0 静默不受影响 |
| 独立镜像成员清单+重跑求交 | TODO | NON-HLOS/BTFM/MODEM-FW/dspso 清单、`.mdt` 分段枚举、PID monitor 供给源、RTP 映射证明、三处分叉定版未做；反向表已做（356 件命中 54、未命中 302） |
| WiFi/蓝牙供给（J） | 部分 / 待独立镜像 | `bd_o10u.elf`、orne 蓝牙固件、`hmt*` 不在 vendor/odm 表内，不得宣称 MISSING；待独立镜像成员清单后求交 |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | scratch super.img 本段实查 10,196,658,420 B、短时大小稳定但未见全六结果登记；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，现仍 2/8、G-D5 部分关闭、FEC 未验 |
| 启动链区段哈希本机采集 | TODO（未授权） | 样本区段冻结表已备；采集须单独批准，哈希不替代整镜像备份，U1 未证 |
| super 7.5 GiB 成因 / R-004 | 降为可选 / 不整体关闭（承 EJ） | 官改重建 metadata 为最可信解释（具体环节未证）；GPT/PL-02 仍 TODO，尾部禁用，OTA 前单独评估 |
| Mesa 825 条目处置 | 待决（M0） | pin 26.3.3 无条目、回移草案 checker 9/0（未应用未构建）；回移 vs 整 pin 升级二选一，未求值，L0 GPU OUT |
| stage1 staging T1–T3 / dropbear EQ-1..EQ-3 / T5 | DONE（合成）/ EQ-1..EQ-3 DONE（逻辑）/ T5 未关闭 | EQ-2/EQ-3 关闭至上限 `SMOKE_LOGIC_ONLY`；S-C pin aarch64/`SMOKE_PASS_T5` 未关闭，真实钥为用户动作，R-071 不关闭 |
| reserved/thermal dtbo 判据接回归 | DONE（合成） | reserved 自测 9/9、thermal 自测 11/11、battery-guard 阈值登记一致性 PASS；真实样本均 SKIP，登记 ≠ 标定/交接验证 |
| OTA payload 真实样本（L-006） | TODO | 解析器 22/22 接回归、参考名单备齐；无真实样本，L-006/PL-04 未关闭，窗口冻结 OTA 建议不变 |
| SiPolicy / pstore / EFI 变量基线 | 待决 / DESIGN | 探针授权前定版，P-05M 已挂门禁；「RAM-only = 零写入」维持目标表述降级，R-067..R-069 |
| ★备份采集 + 异地快照 | TODO（未授权执行，当前唯一需用户拍板） | 采集包哈希/区段冻结表不替代整镜像；官改改动正是官方包无法还原部分，门禁不豁免；回复模板已备 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/登记同步 + 回归复跑 | 进行中（集成批） | 研究包本段复算 329 条目 / 11,280,999 B / `2940ef89…f85`、IO 原子落盘、IY 已同步登记（以 EVIDENCE_INDEX 为准）；回归 IE 约 12:21–12:22 CST 实跑 **80/0/9**（链接 1298 条 0 断裂）、证据哈希本段约 12:24 CST 55/0/1（同步窗口）；索引补收 V13 终局未提及 1 个（简报 V14），后续追加/重打包须同批同步，R-072 不关闭 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。


## 2026-12-24 并行 JK：任务看板 V15 追加（append-only，约 12:25 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) JK 段、[阶段报告 V15](docs/STAGE_REPORT_V15_2026-12-24.md) 互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。V14 后无实质增量、无门禁跨越，本表仅更新时点口径。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档（R-064） |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认 |
| vendor/odm 全量供给 manifest（GI） | DONE（清单落盘） | 本段复算 `firmware/vendor-odm-manifest.tsv` 719,991 B、6,196 行、SHA256 `ee15659f…e3ae`（[登记文档](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)）；manifest 存在 ≠ 供给闭包 |
| 369 token 需求×供给对账（IC/IV） | DONE（限 vendor/odm）/ 供给闭包 TODO | 六类闭合：SUPPLIED 23 / AMBIG 0 / MISSING 323 / TEMPLATE-INST 10 / PERSIST-ONLY 2 / OUT-OF-SCOPE 11；判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，BO §6 满足 4/7，R-070 不关闭。MISSING 只表示 vendor/odm 内无同名 |
| onyx 子集供给（49 项） | 部分供给 / 待独立镜像 | SUPPLIED 11 / PERSIST 1 / MISSING 37，其中 27 件预期独立镜像（WiFi 13+远程 12+蓝牙 2）不得宣称真缺失；aw882xx PID monitor 八件全无，L1/L2 阻塞、L0 静默不受影响 |
| 独立镜像成员清单+重跑求交 | TODO | NON-HLOS/BTFM/MODEM-FW/dspso 清单、`.mdt` 分段枚举、PID monitor 供给源、RTP 映射证明、三处分叉定版未做；反向表已做（356 件命中 54、未命中 302） |
| WiFi/蓝牙供给（J） | 部分 / 待独立镜像 | `bd_o10u.elf`、orne 蓝牙固件、`hmt*` 不在 vendor/odm 表内，不得宣称 MISSING；待独立镜像成员清单后求交 |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | scratch super.img 本段实查 10,196,658,420 B、短时大小稳定但未见全六结果登记；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，现仍 2/8、G-D5 部分关闭、FEC 未验 |
| 启动链区段哈希本机采集 | TODO（未授权） | 样本区段冻结表已备；采集须单独批准，哈希不替代整镜像备份，U1 未证 |
| super 7.5 GiB 成因 / R-004 | 降为可选 / 不整体关闭（承 EJ） | 官改重建 metadata 为最可信解释（具体环节未证）；GPT/PL-02 仍 TODO，尾部禁用，OTA 前单独评估 |
| Mesa 825 条目处置 | 待决（M0） | pin 26.3.3 无条目、回移草案 checker 9/0（未应用未构建）；回移 vs 整 pin 升级二选一，未求值，L0 GPU OUT |
| stage1 staging T1–T3 / dropbear EQ-1..EQ-3 / T5 | DONE（合成）/ EQ-1..EQ-3 DONE（逻辑）/ T5 未关闭 | EQ-2/EQ-3 关闭至上限 `SMOKE_LOGIC_ONLY`；S-C pin aarch64/`SMOKE_PASS_T5` 未关闭，真实钥为用户动作，R-071 不关闭 |
| reserved/thermal dtbo 判据接回归 | DONE（合成） | reserved 自测 9/9、thermal 自测 11/11、battery-guard 阈值登记一致性 PASS；真实样本均 SKIP，登记 ≠ 标定/交接验证 |
| OTA payload 真实样本（L-006） | TODO | 解析器 22/22 接回归、参考名单备齐；无真实样本，L-006/PL-04 未关闭，窗口冻结 OTA 建议不变 |
| SiPolicy / pstore / EFI 变量基线 | 待决 / DESIGN | 探针授权前定版，P-05M 已挂门禁；「RAM-only = 零写入」维持目标表述降级，R-067..R-069 |
| ★备份采集 + 异地快照 | TODO（未授权执行，当前唯一需用户拍板） | 采集包哈希/区段冻结表不替代整镜像；官改改动正是官方包无法还原部分，门禁不豁免；回复模板已备 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/登记同步 + 回归复跑 | 进行中（集成批） | 研究包本段复算 329 条目 / 11,280,999 B / `2940ef89…f85`、IO 原子落盘、IY 已同步登记（以 EVIDENCE_INDEX 为准）；回归 IE 约 12:21–12:22 CST 实跑 **80/0/9**（链接 1298 条 0 断裂）、证据哈希本段约 12:25 CST 54/1/1（并行漂移复发，55/0/1 仅同步窗口）；索引补收 V14 终局未提及 0 个，后续追加/重打包须同批同步，R-072 不关闭 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 JT：任务看板 V16 追加（append-only，约 12:27 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) JT 段、[阶段报告 V17](docs/STAGE_REPORT_V17_2026-12-24.md) 互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。V15 后无实质增量、无门禁跨越，本表仅更新时点口径。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| ACK 候选构建（r15 stock + fragment） | 进行中，无结果 | 本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/两表；不得预称通过。关闭须两版 symvers 对 3905 全等 + protected/unprotected 交集入档（R-064） |
| 签名/protected 三选一 | 待决（等两表） | 保留 protected 求交 / 清空清单明示 / 重签 system_dlkm；不得默认 |
| vendor/odm 全量供给 manifest（GI） | DONE（清单落盘） | 本段复算 `firmware/vendor-odm-manifest.tsv` 719,991 B、6,196 行、SHA256 `ee15659f…e3ae`（[登记文档](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)）；manifest 存在 ≠ 供给闭包 |
| 369 token 需求×供给对账（IC/IV） | DONE（限 vendor/odm）/ 供给闭包 TODO | 六类闭合：SUPPLIED 23 / AMBIG 0 / MISSING 323 / TEMPLATE-INST 10 / PERSIST-ONLY 2 / OUT-OF-SCOPE 11；判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，BO §6 满足 4/7，R-070 不关闭。MISSING 只表示 vendor/odm 内无同名 |
| onyx 子集供给（49 项） | 部分供给 / 待独立镜像 | SUPPLIED 11 / PERSIST 1 / MISSING 37，其中 27 件预期独立镜像（WiFi 13+远程 12+蓝牙 2）不得宣称真缺失；aw882xx PID monitor 八件全无，L1/L2 阻塞、L0 静默不受影响 |
| 独立镜像成员清单+重跑求交 | TODO | NON-HLOS/BTFM/MODEM-FW/dspso 清单、`.mdt` 分段枚举、PID monitor 供给源、RTP 映射证明、三处分叉定版未做；反向表已做（356 件命中 54、未命中 302） |
| WiFi/蓝牙供给（J） | 部分 / 待独立镜像 | `bd_o10u.elf`、orne 蓝牙固件、`hmt*` 不在 vendor/odm 表内，不得宣称 MISSING；待独立镜像成员清单后求交 |
| hashtree 剩余 6 分区真实复算（EC） | 执行中/待结果 | scratch super.img 本段实查 10,196,658,420 B、大小稳定但未见全六结果登记；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，现仍 2/8、G-D5 部分关闭、FEC 未验 |
| 启动链区段哈希本机采集 | TODO（未授权） | 样本区段冻结表已备；采集须单独批准，哈希不替代整镜像备份，U1 未证 |
| super 7.5 GiB 成因 / R-004 | 降为可选 / 不整体关闭（承 EJ） | 官改重建 metadata 为最可信解释（具体环节未证）；GPT/PL-02 仍 TODO，尾部禁用，OTA 前单独评估 |
| Mesa 825 条目处置 | 待决（M0） | pin 26.3.3 无条目、回移草案 checker 9/0（未应用未构建）；回移 vs 整 pin 升级二选一，未求值，L0 GPU OUT |
| stage1 staging T1–T3 / dropbear EQ-1..EQ-3 / T5 | DONE（合成）/ EQ-1..EQ-3 DONE（逻辑）/ T5 未关闭 | EQ-2/EQ-3 关闭至上限 `SMOKE_LOGIC_ONLY`；S-C pin aarch64/`SMOKE_PASS_T5` 未关闭，真实钥为用户动作，R-071 不关闭 |
| reserved/thermal dtbo 判据接回归 | DONE（合成） | reserved 自测 9/9、thermal 自测 11/11、battery-guard 阈值登记一致性 PASS；真实样本均 SKIP，登记 ≠ 标定/交接验证 |
| OTA payload 真实样本（L-006） | TODO | 解析器 22/22 接回归、参考名单备齐；无真实样本，L-006/PL-04 未关闭，窗口冻结 OTA 建议不变 |
| SiPolicy / pstore / EFI 变量基线 | 待决 / DESIGN | 探针授权前定版，P-05M 已挂门禁；「RAM-only = 零写入」维持目标表述降级，R-067..R-069 |
| ★备份采集 + 异地快照 | TODO（未授权执行，当前唯一需用户拍板） | 采集包哈希/区段冻结表不替代整镜像；官改改动正是官方包无法还原部分，门禁不豁免；回复模板已备 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | P-01..P-22 且 P-05M 全勾；★备份+异地、风险接受、绑哈希单独授权、当天复测时变项仍缺 |
| NixOS 求值/构建 | BLOCKED（不变） | nix 环境缺失；设计/工具层推进不等于系统镜像已构建 |
| 索引/登记同步 + 回归复跑 | 进行中（集成批） | 研究包本段复算 337 条目 / 11,294,753 B / `f0313338…ace9`、JH 原子落盘、JQ 已同步登记（以 EVIDENCE_INDEX 为准，取代 V15 的 IO 329 条目口径）；回归 IE 约 12:21–12:22 CST 实跑 **80/0/9**（链接 1298 条 0 断裂）、证据哈希本段 12:26:55 CST 55/0/1（JQ 同步窗口，此前曾 53/2/1、54/1/1 漂移往返）；后续追加/重打包须同批同步，R-072 不关闭 |
| 双系统存储实施 | DESIGN（不变） | ESP 1 GiB + linux 64 GiB 设计值；super 尾部禁用，PL-01..09 + ☆备份 + GPT 单独授权后才可实施 |
| 风险登记 | 至少 72 条 | R-067..R-072；最高残余 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立不变 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行线J（WiFi/蓝牙固件清单离线核对）
| 任务 | 状态 | 产出 |
|---|---|---|
| vendor/odm直抽+BTFM/NON-HLOS/MODEM-FW清单 | DONE | docs/hardware/WIFI_BT_FIRMWARE_2026-12-24.md；artifacts/wifi-bt-2026-12-24/ 清单；scripts/fat-manifest.py；WLAN固件在modem image/wcn7750/ 106文件、BT orn/hmt并存实证、MAC persist只读 |

## 2026-12-24 并行 KZ：KH/KI 回填（append-only，约 12:35 CST）

> 本段为追加当前口径，不改写上方流水；引用当前状态以本段及此后最新追加段为准，并与 [PROJECT_STATUS.md](PROJECT_STATUS.md) KZ 段互核。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 NO-GO 不变。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| EFI 变量后端持久性（KH） | DONE（源码审计）/ 残余 TODO | 标准后端=RAM 仿真（EmuNvMode=TRUE、64 KiB runtime pool、不落 `uefivarstore`，三方证据一致）；R-068 收窄为闭源 DXE 旁路+真机未验证，残余中不变。TODO：候选 FD 四项静态断言接验收、H-1..H-4 基线/diff、探针 K-1..K-6 观测（均待探针授权/集成线） |
| pstore 三选一（KI） | 分析 DONE / 待用户拍板 | 推荐选 1 双保险 `efi_pstore.pstore_disable=1 pstore.backend=ramoops`（fail-closed）；选 2 fail-open、选 3 默认不选。推荐 ≠ 拍板，未定版探针镜像不默认放行，R-069 中不变 |
| pstore 接线门禁 KI-1..KI-10 | TODO | 扫描器 exact-token fail-closed 收紧+负例、stage-1 后端/DT/清单/哈希/`/dev/pmsg0` 标记+合成自测、候选 `.config` PSTORE 复核、变量基线 diff、`panic=` 定版；故意 panic 仅单独探针授权下 |
| SiPolicy 二选一 | 待决（不变） | A 介质纪律现为唯一防线 / B 禁用回调补丁草案未构建；P-05M 已挂门禁，R-067 中 |
| ACK 候选构建 | 进行中，无结果（不变） | 本段实查候选目录仍空（0 项）；不得预称通过，R-064 残余高 |
| ★备份采集 + 异地快照 | TODO（当前唯一需用户拍板） | 门禁不豁免；pstore 拍板为探针前置子决策，不改变队列顺序 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | KH/KI 不构成探针授权；★备份+异地、SiPolicy/pstore 定版、绑哈希单独授权仍缺 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy 二选一与 pstore 三选一先行定版，pstore 现有 KI 推荐选 1 待拍板）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 LT：hashtree 8/8 回填（append-only，约 12:42 CST）

> 本段为追加当前口径，不改写上方历史流水；引用当前状态以
> 本段及此后最新追加段为准，并与
> [PROJECT_STATUS.md](PROJECT_STATUS.md) LT 段互核。主机侧
> 登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，
> 探针 NO-GO 不变。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| hashtree 剩余 6 分区真实复算（EC） | DONE（样本内部 8/8） | 六分区 + 回归两分区全部 PASS，全量 `PASS_STATIC_ONLY`、exit 0；取代上方「执行中/待结果、仍 2/8」表述。**G-D5 hashtree 部分关闭**；检查点 `firmware/scratch-hashtree/checkpoint-full.json` SHA256 前缀 `fa2d0e8c…467f8` |
| FEC 纠错验证 | TODO（未验，边界保留） | `fec_verified=false`，FEC 区只登记大小/哈希；未复算 Reed-Solomon、未验证纠错恢复，8/8 不得写成 FEC 有效 |
| G-D5 另一半：包内 CRC/MD5 清单 | TODO | crclist.txt 等与镜像对应关系未核；G-D5 不整体关闭 |
| ★备份采集 + 异地快照 | TODO（当前唯一需用户拍板，不变） | hashtree 关闭不替代 ★/异地门禁；恢复骨干仍未成立 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | ★备份+异地、SiPolicy/pstore 定版、绑哈希单独授权仍缺；样本自洽 ≠ 信任根/U1/ARB/可刷 |

当前决策队列（顺序不变）：① ACK 候选结果 → symvers/protected 交集 → 签名三选一定版 → ② ★备份采集 + 异地快照授权 → ③ RAM-only 探针单独授权（绑镜像哈希，SiPolicy/pstore 先行定版，当天复测时变项）→ ④ 第三方 ROM/REC 刷写与 Linux 划区先后 → ⑤ 存储布局/GPT 实施（最后，单独授权）。本段不授权任何设备动作。

## 2026-12-24 并行 ML：Nix/hashtree/供给任务口径回填（append-only，约 12:46 CST）

> 本段为追加当前口径，不改写上方历史流水；主机侧登记
> only，未碰设备，探针 NO-GO 不变。

| 任务 | 当前状态 | 说明（取代/更新的旧表述） |
|---|---|---|
| Nix 获取与 dropbear pin 求值（KV） | DONE（求值层）/ A2·S-C TODO | 便携 Nix 2.36.1 已落地并求值成功（KV，官方 tarball 哈希与官方 `.sha256` 一致、bwrap bind `tools/nix-kv/` 为规范 `/nix`、不建系统用户/服务）；pin 内 dropbear 求值为 **2026.95 达标**（KF 未证项关闭，attr 路径修正为 `legacyPackages.aarch64-linux.dropbear`）；`nixos/flake.lock` 已落仓（593 B，SHA256 `4495f180…965f`，rev `b0447f79…515c`，narHash 已登记）。不得再以「无 nix/未求值」述阻塞：现阻塞为可写 store 的 xattr 方案、A2 产物获取与 S-C 身份/运行未闭合，`SMOKE_LOGIC_ONLY` 上限、T5 未关闭、空钥 fail-closed 不变。依据 [NIX_ACQUISITION_KV_2026-12-24.md](docs/nixos/NIX_ACQUISITION_KV_2026-12-24.md)。 |
| 固件供给求交与改判（IW/LM/LZ） | 推进至 6/7，未闭包 | 供给口径更新（IW/LM/LZ）：369 token × 六源 7,102 条合并求交 SUPPLIED 48 / AMBIG 2 / MISSING 296，LZ 将 aw882xx PID 八 token 改判 **SUPPLIED-EMBEDDED 8**（ACF 内嵌 type-0xa monitor 条目 2 条实证，不并入 SUPPLIED 冒充独立文件）后 MISSING **288**，分布 48/2/8/288/10/2/11；onyx 子集 49 项为 SUPPLIED 27 / AMBIG 2 / PERSIST 1 / EMBEDDED 8 / MISSING **11**（WiFi 5+远程 4+lt9611+NV）。R-070 由 4/7 推进至 **6/7 仍未满足**：子集 MISSING 11 归宿、RTP 映射、AMBIG/bd 分叉、mdt 完整性、`/lib/firmware` 布局、未清单化来源未决；供给存在 ≠ 运行时加载。依据 [FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md) §7。 |
| hashtree 真实复算（EC/LT） | DONE（样本内部 8/8） | hashtree **8/8**（EC 六分区+回归两分区真实复算全部 PASS、全量 `PASS_STATIC_ONLY` exit 0，LT 已回填），G-D5 hashtree 部分关闭；`fec_verified=false` 边界保留（FEC 只登记哈希、未复算纠错），G-D5 另一半包内 CRC/MD5 清单仍未关闭、G-D5 不整体关闭；只证同版官方样本内部自洽，不证信任根/U1/ARB/可刷。依据 [HASHTREE_EXEC_RESULT_2026-12-24.md](docs/recovery/HASHTREE_EXEC_RESULT_2026-12-24.md)。 |
| 静态回归口径（KT） | 现行 87/0/10 | 静态回归现行口径为 KT 约 12:40–12:42 CST 全套 **87 pass / 0 fail / 10 skip**、相对链接 1632/0，取代 IE 80/0/9；10 SKIP（含 env:nix 系回归未接 KV 路径、非 nix 不存在）须连同 PASS 引用、不折入 PASS，计数为时点量、R-072 不关闭。依据 [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md) KT 节。 |
| ACK 候选构建 | 进行中，无结果（不变） | 本段实查候选目录仍空（0 项）；不得预称通过，R-064 残余高 |
| ★备份采集 + 异地快照 | TODO（当前唯一需用户拍板，不变） | 门禁不豁免 |
| RAM-only 探针 | WAIT-DEVICE / NO-GO（不变） | ★备份+异地、SiPolicy/pstore 定版、绑哈希单独授权仍缺 |

三道未跨之门不变：① 候选 symvers CRC + protected 交集（本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍空 0 项，不预称 KMI、签名三选一不得默认）；② ★备份整镜像 + 异地快照（当前唯一需用户拍板项）；③ 绑镜像哈希的探针单独授权。探针 **NO-GO**、全部产物 UNVERIFIED 禁止刷写不变；本段不授权任何设备动作。依据 [CONSISTENCY_V19_2026-12-24.md](docs/audit/CONSISTENCY_V19_2026-12-24.md) V19-01/03/05/08。

## 2026-12-24 并行 NB：Nix 链任务口径回填（append-only，约 12:58 CST）

- **Nix 链增量（取代 ML「可写 store/A2/S-C 未闭合」口径）**：ME `flake.lock` 落仓并只读求值成功，MM 三修复（删失效 `boot.initrd.systemd.enable`、journald 新名、`loglevel` 去重至单个 7）后断言失败 3→2、余两条均为空钥同根 fail-closed；MD 定版 tmpfs 会话 store（xattr 阻塞根因实查，不伪造移除）；MO dropbear A2 substitute 本体执行成功，身份 `SC_IDENTITY_READY_RUNTIME_NOT_RUN`（pin 2026.95、src 与上游 tarball 967/967 逐文件相同、bundled libtom 排除法成立），**非 `SMOKE_PASS_T5`**，runtime `-V`/`-h`（A4）与 reproducibility（A5）未跑。依据 [FLAKE_FIX_MM_2026-12-24.md](docs/nixos/FLAKE_FIX_MM_2026-12-24.md)、[NIX_WRITABLE_STORE_MD_2026-12-24.md](docs/nixos/NIX_WRITABLE_STORE_MD_2026-12-24.md)、[DROPBEAR_A2_MO_2026-12-24.md](docs/nixos/DROPBEAR_A2_MO_2026-12-24.md)。
- **busybox**：MF 实证 pin 默认动态链接、裸拷不成立；MU 已获取 `pkgsStatic.busybox` 1.37.0 静态件（1 路径 substitute、applet 并集 15/15 缺失 0），但 `grep -E`/`od -An -tx1`/busybox `ip` 语法冒烟未实跑（无 qemu-aarch64），applet 存在 ≠ 语法已证，形态定版归接线批。依据 [BUSYBOX_STATIC_FETCH_MU_2026-12-24.md](docs/nixos/BUSYBOX_STATIC_FETCH_MU_2026-12-24.md)。
- **LSM 待拍板（新）**：MR 实证合并 `lsm=landlock,yama,bpf` 净效果为仅 bpf（+capability）、**SELinux 被禁用**（landlock/yama 未编译、死名静默忽略），非无害默认；候选 A `mkForce ["bpf"]`（与现净效果等效、建议项）/ B `mkForce []` / C `mkForce ["selinux" "bpf"]` 待用户拍板，未代选、未改构建输入，不得保留隐式默认。`root=fstab` 与探针打包禁词冲突，探针 cmdline 须与 stage2 分线定版。依据 [CMDLINE_DEFAULTS_MR_2026-12-24.md](docs/nixos/CMDLINE_DEFAULTS_MR_2026-12-24.md)。
- **无钥残余关闭**：MT 试装发现打包器默认调用可产无钥镜像，MV 已修复为三入口默认 require 唯一钥源、无 opt-out（自测 79/79、变异校验真能失败）；真实钥注入仍为用户动作，空钥 fail-closed 不变。依据 [PACKAGER_DEFAULT_REQUIRE_MV_2026-12-24.md](docs/nixos/PACKAGER_DEFAULT_REQUIRE_MV_2026-12-24.md)。
- **mdt/供给**：LQ 判在表七集（adsp/cdsp/modem/wpss/三 dtb）分段完整、编号跳号对应 `p_filesz==0` 空段，wcnss/slpi/spss1t 六源零供给仍未决；BO §6.4 推进，**R-070 仍 6/7 未满足**，分段完整 ≠ PAS/加载证明。依据 [MDT_COMPLETENESS_LQ_2026-12-24.md](docs/hardware/MDT_COMPLETENESS_LQ_2026-12-24.md)。
- **写面**：LP 闭源 DXE 实为 FV 内 54 件、blackbox/logfs 日志写面新登记，MJ 观测纪律已回填 runbook §12；RAM-only 零写入仍为目标表述、未证，SFN PASS 不替代 P-05M/探针授权。依据 [CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md](docs/boot-chain/CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md)。
- **回归（取代 KT 87/0/10）**：LV/MS 终跑约 12:52–12:56 CST **99 pass / 0 fail / 14 skip**（total 113，链接 1772→1798/0，证据哈希 57/0/1），时点量、SKIP 不折入 PASS、R-072 不关闭。依据 [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md) LV 节。
- 三道未跨之门不变：① 候选 symvers CRC + protected 交集（本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍空 0 项，不预称 KMI、签名三选一不得默认）；② ★备份整镜像 + 异地快照（当前唯一需用户拍板项，LSM 为可延后子决策、不连带）；③ 绑镜像哈希的探针单独授权。探针 **NO-GO**、全部产物 UNVERIFIED 禁止刷写不变；本段不授权任何设备动作。依据 [CONSISTENCY_V20_2026-12-24.md](docs/audit/CONSISTENCY_V20_2026-12-24.md) V20-01/03/07/08。

| dropbear A2/S-C | 身份就绪、runtime 未跑（推进） | A4 `-V`/`-h`、A5 reproducibility、T5 裁定未闭合 |
| 静态 busybox | 已获取、applet 15/15（推进） | 语法冒烟待 qemu，形态定版归接线批 |
| LSM 定版 | 待拍板（新） | A/B/C 未代选，不得保留隐式默认 |
| 打包器无钥残余 | 已关闭（MV） | 真实钥注入仍为用户动作 |
| mdt 完整性 | 在表七集完整（推进） | 三集零供给未决，R-070 仍未满足 |

## 2026-12-24 并行 NJ：FEC 抽样任务口径回填（append-only，约 13:03 CST）

- **FEC 抽样级实证（LX，取代上方「FEC 纠错验证 TODO
  （未验）」与 ML 段 hashtree 行 FEC 口径）**：LX 真实样本抽样复算（种子 `20261224`，每分区 4,096 种子随机+ 确定性边界层，实际 4,101–4,105/分区；6 super 分区经 sparse extent 读、2 dlkm 读独立 img；每分区 FEC 区全量重哈希与 EC checkpoint `fec_sha256` 8/8 相等为输入绑定）：8 分区全部 `PASS_SAMPLED_ONLY`，合计 **32,836 / 40,001,536 码字 parity 逐字节一致、零 mismatch**（product 4,105/20,004,864，余类推），exit 0、520.9 s。证明 LJ 公开格式模型（交织/parity 字节序/覆盖区=image+tree）与同版本官方样本生成端一致，样本 FEC 内容真实可复算、非随机填充。依据
  [AVB_FEC_SAMPLED_LX_2026-12-24.md](docs/recovery/AVB_FEC_SAMPLED_LX_2026-12-24.md)。
- **边界不变**：verdict 上限抽样级，`fec_verified=false` 不变（每分区 n≈4,096 对 0.1% 坏码字检出率约 98.3%、0.01% 约 33.6%；未抽 99.92% 码字未验证），不得置真、不得写成全量 FEC 有效；纠错恢复未对真实字节演练，全量 40,001,536 码字验证仍需向量化/C 实现、是否投入属决策事项。不证明信任根/U1 本机等同/ARB/可刷；G-D5 hashtree 部分已关闭（EC/LT）、FEC 仅抽样级，另一半包内 CRC/MD5 清单以 LU 判定为准，**G-D5 不整体关闭**；恢复骨干仍未成立，探针 NO-GO、UNVERIFIED 禁止刷写不变。LX 脚本读多 GB scratch，不进无输入静态回归，
  登记为真实样本项 SKIP 口径（接线归集成线）。
- 三道未跨之门不变：① 候选 symvers CRC + protected 交集
  （本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍空 0 项，
  不预称 KMI、签名三选一不得默认）；② ★备份整镜像 + 异地
  快照（当前唯一需用户拍板项）；③ 绑镜像哈希的探针单独授权。
  本段不授权任何设备动作；R-072 不关闭。

| FEC 真实样本抽样（LX/NJ） | DONE（抽样级 `PASS_SAMPLED_ONLY`） | 32,836/40,001,536 码字零 mismatch；`fec_verified=false` 不变，全量验证待向量化/C 决策，G-D5 不整体关闭 |

## 2026-12-24 并行 NM：T5/FEC 口径回填（append-only，约 13:05 CST）

> 本节为追加当前口径，不改写上方历史；与上方「非
> `SMOKE_PASS_T5`、runtime 未跑、busybox 语法未实跑」
> 及「FEC 未验/只登记哈希」表述冲突时以本节为准。
> 主机侧登记 only，未碰设备。依据一致性 V21
> V21-05/V21-06：[CONSISTENCY_V21_2026-12-24.md](docs/audit/CONSISTENCY_V21_2026-12-24.md)。

- **T5 通过（MX/ND，取代 NB 段登录链口径）**：MX 以
  qemu-aarch64 实跑 MU 静态 busybox 目标件（`--list`、
  `grep -E`、`od -An -tx1`、隔离 netns 内 `ip` 配置+
  回读全过）与 MO pin dropbear 2026.95 aarch64 目标件
  （`-V`/`-h` 含 `-D` 等必需旗标、server+dbclient+
  busybox ash 回环登录成功、错钥拒绝）；ND 按 EK §6
  裁定 **`SMOKE_PASS_T5`**，身份升级为
  `SC_IDENTITY_READY_RUNTIME_ASSERTED`（A4 已回填）。
  依据 [QEMU_AARCH64_SMOKE_MX_2026-12-24.md](docs/nixos/QEMU_AARCH64_SMOKE_MX_2026-12-24.md)、
  [DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md](docs/nixos/DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md)。
- **T5 边界不变**：无单次运行在 aarch64 目标件跑完
  SMK 全矩阵（权限负例/双钥/`command=` 在 x86 同版本件
  完成，等价性靠同版本+src 967/967 逐文件相同）；
  qemu-user 不证 ACK 内核/vendor 模块/UDC/gadget/NSS/
  devtmpfs/熵源；reproducibility（A5）仍 not-run；
  SMK-10 sk 仍 BLOCKED。**T5 ≠ stage1 SSH 就绪**：
  真实唯一钥源（用户动作）、T4 derivation、闭包裁剪/
  32 MiB 对照、设备通道均未关闭，空钥 fail-closed 不变。
  R-071 版本门子项关闭、残余降为运行时面（见
  RISK_REGISTER NM 节），不新增风险编号。
- **FEC 抽样级实证（LX/NJ，取代「FEC 未验」口径）**：
  8 分区全部 `PASS_SAMPLED_ONLY`，合计 **32,836 /
  40,001,536 码字 parity 逐字节一致、零 mismatch**，
  每分区 FEC 哈希与 EC checkpoint 8/8 相等（输入绑定）。
  依据 [AVB_FEC_SAMPLED_LX_2026-12-24.md](docs/recovery/AVB_FEC_SAMPLED_LX_2026-12-24.md)。
  边界：`fec_verified=false` 不变、未抽 99.92% 未验证、
  纠错恢复未演练、全量验证需向量化/C 决策；G-D5
  hashtree 部分关闭、FEC 仅抽样级、CRC/MD5 半以 LU
  判定为准，**G-D5 不整体关闭**，不证信任根/U1/ARB/可刷。
- 三道未跨之门不变：① 候选 symvers CRC + protected
  交集（本节实查 `artifacts/kmi-candidate-2026-12-24/`
  仍空 0 项，不预称 KMI、签名三选一不得默认）；
  ② ★备份整镜像 + 异地快照（当前唯一需用户拍板主项，
  研究包 MZ 429 条目同卷快照不满足异地）；③ 绑镜像
  哈希的探针单独授权。探针 **NO-GO**、全部产物
  UNVERIFIED 禁止刷写不变；本节不授权任何设备动作，
  本次追加致证据登记漂移、R-072 不关闭。

## 2026-12-24 并行 NU：蓝牙八轨/振动阴性/回归口径回填（append-only，约 13:51 CST）

> 本节为追加当前口径，不改写上方历史；与上方
> 「btqca orn 草案电压轨 TODO 未填」「LR 结论不预称」
> 及回归 99/0/14 表述冲突时以本节为准。主机侧登记
> only，未碰设备。依据一致性 V22 V22-05/V22-06：
> [CONSISTENCY_V22_2026-12-24.md](docs/audit/CONSISTENCY_V22_2026-12-24.md)。

- **蓝牙八轨实测填表（LR/NL，取代「电压轨 TODO
  未填」口径）**：LR 在同版本样本 dtbo `fragment@64`
  的 `bt_tuna`（`compatible="qcom,wcn7750-bt"`，与
  草案拟新增一致）实证八轨 supply/config，第九轨
  `bt-vdd-asd` 无 supply、btpower 缺失容忍；
  aon/rfacmn/dig 共用 S3B，轨集与上游 6750/7850
  实测不同、禁止整表照抄。NL 据此把 btqca 草案
  `qca_soc_data_wcn7750` 由空表填为八轨
  （`num_vregs=8`），binding 同步新增
  `vddrfa1/vddrfa2/vddipa2p2-supply` 三属性；
  checker `PASS_STATIC_ONLY`、自测 9/9。依据
  [BT_VREG_DT_LR_2026-12-24.md](docs/hardware/BT_VREG_DT_LR_2026-12-24.md)、
  [btqca-wcn7750-orn.md](patches-draft/btqca-wcn7750-orn.md)。
- **蓝牙边界不变**：八轨 `load_uA` 暂记下游
  btpower/DT 值 **0**，非上游 RPMh 模式投票，
  `TODO(onyx/NL)` 保留并**阻塞构建启用**，不得发明
  6750 类投票值；`regulator_set_load(0)` 行为、
  retention/fmd 关断对应、`bt_rf_clk1`≠susclk、
  UART oper speed/BD 地址仍未定。草案**未应用、
  未构建**，hmt20 禁用不变，蓝牙仍 L2/OUT，
  不得宣称蓝牙可用；U1 本机逐字节等同未证。
- **振动 XML 阴性（LB）**：样本 vendor 两份
  Haptics XML 全文（含注释）无任何文件名、
  `_RTP`/`.bin`/`firmware` 命中均为 0，无
  effect_id→文件名表；其为 Qualcomm 参数化波形
  合成 + 能力策略配置，KW 体量推断被证伪，
  拼名者不在 XML 层（KN 三选一全部存活）。
  KD 156/168 维持 `RENAMED-CANDIDATE` 不升级，
  **R-070 6/7 仍未满足**，振动 L2/OUT 不变。
  依据 [HAPTICS_XML_LB_2026-12-24.md](docs/hardware/HAPTICS_XML_LB_2026-12-24.md)。
- **回归口径（NG/NS，取代 99/0/14）**：NG 第八批
  接线后 NS 于 2026-12-24 13:08:37–13:10:03 CST
  实跑 **103 pass / 0 fail / 16 skip**（total 119，
  rc=0），相对链接 **1979 条 0 断裂**，证据哈希
  60/0/1（SKIP-LARGE 不折入 PASS）。依据
  [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md)。
  计数为时点量、引用须带时点，R-072 不关闭；
  静态/合成 PASS 非构建/启动/KMI/恢复/真机验证。
- 本节不判定候选 KMI/签名三选一（不得默认），
  不改变三道门与决策队列口径；②★备份整镜像 +
  异地快照仍为唯一需用户拍板主项（同卷研究包
  不满足异地）。探针 **NO-GO**、全部产物
  UNVERIFIED 禁止刷写不变；本节不授权任何设备
  动作，本次追加致证据登记漂移、R-072 不关闭。

## 2026-12-24 候选ACK构建/KMI对比批（用户批准checkout/构建）
| 任务 | 状态 | 产出 |
|---|---|---|
| ACK r15 checkout | DONE | 4a507830d890 detached HEAD，logs/checkout-r15.log |
| stock构建取symvers | DONE FAIL-5 | BTF开 modules EXIT:0；3900/3905，kmi-check 6339/6344，5个icc counted_by工具链差异 |
| fragment构建取symvers | DONE FAIL-5（同stock） | 8项全存活；相对stock 0 CRC变化、+46导出，fragment layout-neutral实证 |
| BTF关首试 | INVALID口径 | 2971/3905 mismatch，btf_type_tag声明差异；证据保留 |
| KMI清零 | BLOCKED | 需r510928工具链批准或counted_by强制关复核；报告docs/kernel/KMI_CANDIDATE_BUILD_2026-12-24.md |

## 2026-12-25 晨批量记账（主机侧，未碰设备；append-only）

- **FAIL-5 清零（CRC 层）**：用户批准下载官方 Android clang r510928（clang 18.0.0，与原厂一致，`CONFIG_CC_HAS_COUNTED_BY` 消失）重建 ACK r15 stock/fragment 两版（BTF 开、6344 白名单）：两版均 **3905/3905 matched、0 mismatch、0 missing**，kmi-check **PASS 6344/6344**；5 个 icc_* CRC 恢复原厂值，`module_layout=0x4e276f37`；fragment 相对 stock 仍仅 +46 导出、layout-neutral 不变。symvers：stock-r510928 SHA256 `8e168b7f…19f2`、fragment-r510928 `1a51dd9c…8b10`（`artifacts/kmi-candidate-2026-12-24/`，旧 symvers 未覆盖）。只关闭工具链口径；签名三选一（工作假设 (a) 保留 protected 表、未改表、待定版）、CFI type-id、运行时可加载未关闭。
- **Image+CFI**：fragment 版 `make Image` EXIT:0，Image 36,125,184 B SHA256 `53299cab…87e7c9`，header text_offset=0、magic ARMd；CFI 相关 config 与 stock 全同（`CFI_CLANG=y`、CFI_PERMISSIVE 关、`LTO_NONE=y`、`SHADOW_CALL_STACK=y`、`MODULE_SIG_PROTECT=y`），System.map 有 cfi_handler。配置一致≠CFI 运行时兼容已证。
- **UKI v1**：stage1 busybox+dropbear 真件、真实公钥注入，initrd 2,313,248 B `3368d594…709df`，UKI 38,537,216 B `c28d78cd…d167d`，accept-uki **ACCEPT_STATIC_ONLY**（21 项全 PASS），cmdline 含 pstore 双 guard token。无 vendor 模块，仅登录骨架。
- **L0 闭包 63（v2）**：dwc3-msm/ufs_qcom+phy-niobe/充电遥测/按键根，闭包 63 件全 vendor_boot 未签名、OUT 零进入；3,703 条导入 CRC mismatch 0、缺提供方 0，protected 交集 0。initrd v2 4,102,875 B `5a310c5b…28522c`，UKI v2 40,326,656 B `c93bd33d…ebe6`，ACCEPT_STATIC_ONLY。依据 [L0_MODULE_SET_2026-12-25.md](docs/kernel/L0_MODULE_SET_2026-12-25.md)、[L0_RUNTIME_PREREQ_2026-12-25.md](docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md)。
- **v3 供应商 89**：补供应商根 19、闭包 89 件/9,534,904 B，4,870 条导入 CRC mismatch 0、protected 交集 0，`PASS_STATIC_ONLY`；initrd v3 4,580,722 B `a8881c8b…afea10`，UKI v3 40,804,352 B `bb7795d7…ab55d`，ACCEPT_STATIC_ONLY；init 含 deferred 重试与 binding.log 双快照。依据 [L0_SUPPLIER_CLOSURE_V3_2026-12-25.md](docs/kernel/L0_SUPPLIER_CLOSURE_V3_2026-12-25.md)。
- **phy 缺失已解释**：`phy-msm-snps-hs` 接受缺失、不补件不内建——样本全集无此 .ko、原厂/候选 config 均未内建、DT 无 femto 节点、本机 HS PHY 为 eUSB2 已在闭包内，softdep 仅排序提示且本项目 insmod 不消费。从未决残余降级为已解释缺失，不再阻塞 L0 探针准备。依据 [PHY_MSM_SNPS_HS_2026-12-25.md](docs/kernel/PHY_MSM_SNPS_HS_2026-12-25.md)。
- **三门状态**：①候选 KMI CRC 层已闭合，残余签名定版+CFI/运行时未验；②★整镜像/userdata 备份+异地快照未完成（同卷研究包不算异地）；③绑哈希 RAM-only 探针单独授权未给。探针 **NO-GO**，全部产物 UNVERIFIED 禁刷，未碰设备。专有 .ko/Image/UKI/initrd 不入研究包，仅文本/元数据入包。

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

## 2026-12-25 V23 漂移修复（append-only）

- 4 份关键文档（探针授权包/P-04/签名 OE/sign-file 合成）已补入双索引；研究包指针更新至 513 条目/`851c3d42…1355`；authorized-keys.nix 新哈希 `c0a32081…a95a` 已登记；offsite SHA256SUMS 已追加加密件行。
- 三门不变：①KMI CRC 闭合残余签名定版+运行时；②★A 集+异地完成残余 B 集+userdata；③探针绑哈希授权未给。NO-GO，UNVERIFIED 禁刷。

## 2026-12-25 传感器/指纹/NFC预备+V23修复批量记账（append-only）

- **传感器/指纹/NFC 预备**：闭包实算传感器 29 件/2.11 MB（拖入音频 Q6 组，与 H-PD-2 同链）、指纹 5 件/238 KB（全 vendor_boot）、NFC 26 件/1.94 MB（拖入 TEE 簇+签名件 nfc/rfkill），并集 42 件/2.89 MB；唯一 protected 拒载面为原厂 rfkill，须候选替代件（同 L1 WiFi 口径），传感器/指纹零拒载面。供给新实证：odm SSC 配置 74 条，IMU icm4x6xx/lsm6dsv、磁力计 mmc56x3x/qmc6308、光线 tsl2522、SAR aw963xx 双供可枚举；指纹 Goodix FOD+jiiov 双 HAL；NFC NXP nqnfc+libnfc-nxp+eSE 声明，qsn 选份与 SN 型号未定。分级：传感器 L2 可预备（主阻塞 H-PD-2 pd-mapper/adsprpcd sensorspd+persist overlay）、NFC 单独立项后置、指纹排除不立项（TEE+闭源栈无供给路径）。依据 [SENSORS_FP_NFC_PREP_2026-12-25.md](docs/hardware/SENSORS_FP_NFC_PREP_2026-12-25.md)（92 行，SHA256 `20230276…ddf8`）。
- **V23 修复已落地**（本节确认）：4 关键文档入双索引、研究包指针 513 条目、7 根看板回填、offsite sums 补加密件；R-072 结构未关闭。
- **三门不变**：①KMI CRC 闭合残余签名定版+运行时；②★A 集+异地完成残余 B 集+userdata；③探针绑哈希授权未给。NO-GO，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 签名 (a) 定版回填

用户定版签名选 (a) 保留 protected 表（探针/L0，L1/L2 前再议 b/c），见 DECISION_LOG 同日节。三门①：KMI CRC 闭合+签名定版，残余运行时验证；②★残余 B 集+userdata；③探针授权未给。NO-GO/UNVERIFIED 不变。

## 2026-12-25 探针第一段授权（append-only）

用户 11:41 授权探针第一段 FD 单次 RAM-only（接受 userdata 残余，B 集已加密上云），仅第一段、第二段另行；暂无电脑/U盘，执行待主机+现场勾 P-05M/06/07/08。执行包 docs/boot-chain/PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md。三门③：第一段已授权待执行。UNVERIFIED 禁刷不变。

## 2026-12-25 相机/基带/GPU/B集/签名/探针授权批量记账（append-only）

- 相机：闭包 67 件/11.8 MB、零拒载面，传感器 IMX882/OV08F/OV20B40 双供可枚举、本机供未知；RAW 后置、可用相机排除。依据 [CAMERA_PREP_2026-12-25.md](docs/hardware/CAMERA_PREP_2026-12-25.md)（`87a85d01…228be`）。
- 基带：并集 77 件/14.8 MB、零拒载面，MHI 疑超集噪声待通路裁决，rmtfs 命中 0；只读枚举前置、移动数据后置、语音/IMS 排除，L0/L1 OUT 不变。依据 [MODEM_CELLULAR_PREP_2026-12-25.md](docs/hardware/MODEM_CELLULAR_PREP_2026-12-25.md)（`9c4b277c…7ae76`）。
- GPU：Mesa 26.3.3 缺 825 设备表条目，图形全集 88 件须两集合并，GMU 固件本体已供给；M0 A/B 待用户拍板，builder/运行时阻塞。依据 [GPU_PREP_2026-12-25.md](docs/hardware/GPU_PREP_2026-12-25.md)（`cdd735ce…a9f87`）。
- B 集：手机本地加密、加密件 17,030,865 B `a93832d2…5238` 上 Drive 私有回读一致，明文未落 VM、手机明文保留待确认删除，口令 VM 单副本待用户抄存；★残余仅 userdata 核心集。
- 签名 (a) 定版、探针第一段 FD 已授权待主机执行（第二段未授权）；三门残余：运行时验证、userdata、探针执行。NO-GO/UNVERIFIED 不变。

## 2026-12-25 电源/suspend/充电预备批量记账（append-only）

- 电源：闭包 55 件/3,558,416 B、零拒载面（继承全集结论），快充/无线策略件拖入不等于启用；遥测+guard L0 IN 待标定（G-C2/G-C3）、P1 idle L1 验收、suspend L2/G6 默认禁用、快充 L2 末评审、无线排除。依据 [POWER_PREP_2026-12-25.md](docs/hardware/POWER_PREP_2026-12-25.md)（`283d7ff8…694d1`）。
- 三门残余：运行时验证、userdata 核心集、探针第一段执行（已授权待主机）。NO-GO/UNVERIFIED 不变，未碰设备。

## 2026-12-25 SBOM 接线/manifest 转换批量记账（append-only）

- SBOM manifest 68 条落盘、generate-sbom 自测 13/13、check_sbom 接入回归（105/0/17）；schema 校验 SKIP。依据 [CI_SBOM_PREP_2026-12-25.md](docs/ci/CI_SBOM_PREP_2026-12-25.md) §6。
- 待办不变：CI 公开边界/aarch64 builder 待拍板；新物料 SBOM.md 与 manifest 双同步。三门/NO-GO 不变。

## 2026-12-25 上游贡献预备批量记账（append-only）

- 上游 U1–U5 就绪度/阻塞/建议顺序（U2→U1→U3→U5→U4）已登记；预备 only，未提交未联系上游，对外逐项批准门禁不变。依据 [UPSTREAM_PREP_2026-12-25.md](docs/UPSTREAM_PREP_2026-12-25.md)（`1f1d9891…0c44d`）。
- 待拍板新增：是否批准 U2 先行 Issue（文本版本/公开范围逐项确认）；U1 load_uA 口径。三门/NO-GO 不变，未碰设备。

## 2026-12-25 LSM/SiPolicy 决策材料批量记账（append-only）

- LSM A/B/C（推荐 A 显式 bpf-only）与 SiPolicy A/B+pstore 双 guard（推荐 A 介质纪律+双 guard 定版）一页纸已登记；均未定版，第二段 UKI 授权前拍板，第一段 FD 不受影响。依据 [LSM_ABC_DECISION_2026-12-25.md](docs/nixos/LSM_ABC_DECISION_2026-12-25.md)（`093ab926…433`）、[SIPOLICY_PSTORE_DECISION_2026-12-25.md](docs/boot-chain/SIPOLICY_PSTORE_DECISION_2026-12-25.md)（`407b65b4…0ed`）。
- 待拍板新增：LSM 选 A/B/C、SiPolicy A/B、pstore 双 guard 及附带 panic 秒数/ramoops 覆盖接受。三门/NO-GO 不变，未碰设备。

## 2026-12-25 备用钥双钥方案批量记账（append-only）

- 备用钥对已生成（`muse-onyx-spare`，指纹 `SHA256:<redacted>`，私钥 VM 600 不入仓）；双钥注入设计=下次重组真源追加一行、三消费者跟随、UKI 换哈希重新登记。故障域：同 VM 只防单钥损坏，须用户离线抄存。依据 [SPARE_KEY_DUAL_2026-12-25.md](docs/nixos/SPARE_KEY_DUAL_2026-12-25.md)（`f32a19c0…653c`）。
- 待拍板新增：是否启用双钥、备用私钥离线抄存方式（与两口令同批）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 aarch64 builder 方案材料批量记账（append-only）

- builder 五方案（GitHub Actions arm/nixbuild.net/Oracle A1/nix-community/本机 binfmt）额度、门槛与推荐顺序已登记；推荐 nixbuild.net 免费额度首验、GitHub Actions 公开仓长期、Oracle A1 备选。依据 [AARCH64_BUILDER_OPTIONS_2026-12-25.md](docs/nixos/AARCH64_BUILDER_OPTIONS_2026-12-25.md)（`f7a4a3ba…7a9e`）。
- 待拍板新增：builder 选型（nixbuild.net 开通/公开仓与否/Oracle 卡验证），额度开通时复核、设硬上限防超额；未开通账号未上传。三门/NO-GO 不变，未碰设备。

## 2026-12-25 LSM/SiPolicy/pstore 定版（append-only）

- 定版落地待办：探针下次重组加 `lsm=bpf`+双钥（若启用）一并换哈希重登记，第二段授权绑新哈希并附带确认 `panic=` 秒数；SiPolicy B 补丁排 FD 下次重建。pstore 双 guard 已在 UKI v3，无动作。
- 待拍板移除：LSM A/B/C、SiPolicy A/B、pstore 三选一（均已定版）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 登记漂移修正（伊蕾娜审阅，append-only）

- 顶层标题日期为创建日期，现行口径见各文件 2026-12-25 末尾节。五看板同文节为重复登记，指针以双索引为准。RISK 编号至 R-072，「至少 72 条」为编号上限口径，本文件唯一编号出现 22 个。V23 入包，研究包 529 条目。

## 2026-12-25 UKI v4+伊蕾娜结论批量记账（append-only）

- UKI v4 重组完成（`c4c84aed…83f1b`，accept 17/17 静态 only）；第二段授权绑 v4 哈希，v3 授权口径作废。伊蕾娜审阅漂移修正已落地，mainline/Mu-Silicium 两线待回。依据 [PROBE_UKI_V4_LSM_2026-12-25.md](docs/kernel/PROBE_UKI_V4_LSM_2026-12-25.md)（`e037a351…40a9`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 stage2 lsm+正午总结批量记账（append-only）

- stage2 `security.lsm=["bpf"]` 落地并求值复验（断言 1534/0），与 UKI v4 对齐；toplevel drvPath xattr 阻塞、全构建等 builder。依据 [STAGE2_LSM_BPF_2026-12-25.md](docs/nixos/STAGE2_LSM_BPF_2026-12-25.md)（`1bdbbb44…a46bc`）。
- 正午总结 [NOON_SUMMARY_2026-12-25.md](docs/NOON_SUMMARY_2026-12-25.md)（`d4da4c23…d9c07`）已落盘，待拍板清单以该文为准。三门/NO-GO 不变，未碰设备。

## 2026-12-25 Mesa 825 overlay 草案批量记账（append-only）

- Mesa 825 overlay 草案物化+求值完成（patch `4231f677…5f0` + mesa-onyx.nix `df04bfd9…88a`，未接线、差集恰一件补丁、mesonFlags 相等）；M0 A/B 待用户拍板，选 A 后桌面 host 接线、选 B 归档草案。依据 [MESA825_OVERLAY_DRAFT_2026-12-25.md](docs/hardware/MESA825_OVERLAY_DRAFT_2026-12-25.md)（`6315f933…984`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 CI 本地化批量记账（append-only）

- CI 本地 cron 入口完成（ci-local-cron.py `a1beb948…b321`，自测 6/6、全量 107/0/17）；crontab 仅示例未安装，失败通知通道与 CI 公开边界待拍板。依据 [CI_LOCAL_CRON_2026-12-25.md](docs/ci/CI_LOCAL_CRON_2026-12-25.md)（`cef9c4cf…d8`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性审计 V24 批量记账（append-only）

- V24 全绿（证据哈希 60/0/1、回归 107/0/17、链接 2282/0、docs 284/284、指针 538 一致）；V23-01/02 指针层与 V23-04/08 关闭，R-072 结构未关闭，存量重复 25 条只报不删。依据 [CONSISTENCY_V24_2026-12-25.md](docs/audit/CONSISTENCY_V24_2026-12-25.md)（`20aa73b9…2d3a`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 探针第一段预检演练批量记账（append-only）

- 预检合成演练完成（probe-stage1-preflight-synth.py `e1a675c9…f0ea`，自测 23/23、10 类失败全拦、真载荷复算一致）；现场仍须执行主机复算哈希并勾 P-05M/06/07/08，第一段待有电脑执行，第二段未授权。依据 [PROBE_STAGE1_PREFLIGHT_SYNTH_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_PREFLIGHT_SYNTH_2026-12-25.md)（`55ed5f66…63b`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 userdata 采集草案批量记账（append-only）

- WiFi/USB 采集草案完成（userdata-collect-wifi-usb.py `34d0060a…3f78`，dry-run 默认、--execute 拒绝 rc=2、合成 16/16、relay 拒绝）；真执行须单独授权+WiFi/USB 现场，残余 su 侧 rsync/存储授权与口令抄存。依据 [USERDATA_COLLECT_WIFI_USB_DRAFT_2026-12-25.md](docs/recovery/USERDATA_COLLECT_WIFI_USB_DRAFT_2026-12-25.md)（`d593006a…71fe`）。三门/NO-GO 不变，未碰设备未采集。

## 2026-12-25 下午总结批量记账（append-only）

- 下午总结一页纸落盘（正午后增量+待拍板合并清单附推荐），后续主机侧自动补线、真机动作等单独授权。依据 [AFTERNOON_SUMMARY_2026-12-25.md](docs/AFTERNOON_SUMMARY_2026-12-25.md)（`6a25bf9e…585a`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 双钥 UKI v5 草案批量记账（append-only）

- v5 双钥草案组装+静态校验完成（UKI `8195d082…59ab`，assemble 21/21、accept 17/17、key_count=2）；真源未动、启用待用户定版，第二段仍绑 v4、不得沿用 v4 授权执行 v5。依据 [PROBE_UKI_V5_DUALKEY_DRAFT_2026-12-25.md](docs/kernel/PROBE_UKI_V5_DUALKEY_DRAFT_2026-12-25.md)（`6d806bbb…aa39`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 builder 首验清单批量记账（append-only）

- 首验清单细化完成（25 免费 CPU 小时/免绑卡/未启用 billing 不收费、上传面实查、分级冒烟、删钥回退）；注册待用户拍板选型后本人完成，未注册未上传。依据 [BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md](docs/nixos/BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md)（`58360f99…8fe`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 上游 U2 草稿批量记账（append-only）

- U2 Issue 草稿细化完成（92 份 toml 普查 78 gzip/13 none、build_uefi.py 无 ABL 协商、四问一事一帖）；发送须用户逐项批准+发送前复核上游，未发送未联系上游，建议 U2 先行。依据 [UPSTREAM_U2_ONYX_TOML_ISSUE_DRAFT_2026-12-25.md](docs/UPSTREAM_U2_ONYX_TOML_ISSUE_DRAFT_2026-12-25.md)（`b696e467…7894`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 L1 WiFi 固件复核批量记账（append-only）

- WiFi 五件六源复扫无同名、供给无变化，仅 config.ini 降为日志文案残留；athwlan/athsetup 潜在阻塞与 R-070 未满足不变，运行时定性待 L0 后。依据 [L1_WIFI_FIRMWARE_SUPPLY_RECHECK_2026-12-25.md](docs/kernel/L1_WIFI_FIRMWARE_SUPPLY_RECHECK_2026-12-25.md)（`8aded959…9828`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 btqca load_uA 复核批量记账（append-only）

- load_uA 公开依据复核完成（上游三表模板沿袭、八轨仅五轨有先例、allow-set-load 门控语义）；维持 0+TODO，阻塞降为 L2 功能定版，L2 先查八轨 DT allow-set-load 实况。依据 [BTQCA_LOAD_UA_RECHECK_2026-12-25.md](docs/hardware/BTQCA_LOAD_UA_RECHECK_2026-12-25.md)（`090901af…8cc2`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 触控固件选份复核批量记账（append-only）

- 选份映射静态解明（选名只看 GPIO27=value1：0→tm、非 0→csot，Unknown 仍按 value1 选并告警）；阻塞降为本机 GPIO27 电平一采即定，采前不得反推 42 供↔tm/csot，未试错。依据 [TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md](docs/hardware/TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md)（`a6b29c37…183d`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 音频 H-PD-2 用户态复核批量记账（append-only）

- 用户态复核完成（pd-mapper/adsprpcd 均有开源实现、「全缺」口径修正、charger_pd 非 adsprpcd 实例、三 PD 拆两层计账）；H-PD-2 仍 BLOCKED，阻塞降为有件无 onyx 数据，残余 servreg JSON/rfsa-ACDB 对账/stock 参数/DT 绑定/时序定版，音频 L2 OUT 不变。依据 [AUDIO_HPD2_USERSPACE_RECHECK_2026-12-25.md](docs/hardware/AUDIO_HPD2_USERSPACE_RECHECK_2026-12-25.md)（`6fbb526f…d9358`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 传感器 L2 预备复核批量记账（append-only）

- 传感器复核完成（闭包 29 件复算一致、odm 条数更正 74→64、libssc/iio-sensor-proxy pin 求值桥接可用、stock 链清单在册）；残余 H-PD-2 onyx 数据/SSC 枚举定版/PD 裁剪，L2 可预备、L0 OUT 不变。依据 [SENSORS_L2_PREP_RECHECK_2026-12-25.md](docs/hardware/SENSORS_L2_PREP_RECHECK_2026-12-25.md)（`1f30e4a7…d593`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 基带只读枚举预备复核批量记账（append-only）

- 基带复核完成（闭包并集 77 件复算一致、config 三项未设须走 fragment/KMI 复核、用户态阻塞降级仅缺 pd-mapper、只读枚举六门缺一不开）；基带 L0/L1 OUT、移动数据后置、语音/IMS 排除不变。依据 [MODEM_READONLY_ENUM_RECHECK_2026-12-25.md](docs/hardware/MODEM_READONLY_ENUM_RECHECK_2026-12-25.md)（`856c56ec…d30`）。三门/NO-GO 不变，未碰设备、未启动 MPSS。

## 2026-12-25 相机 RAW 后置清单复核批量记账（append-only）

- 相机复核完成（闭包 67 件复算一致、供给计数两处 vendor+odm 合计归属更正、三摄无主线驱动命中、ov08x40 不得混同）；RAW 五前置缺一不开，RAW 单独立项 L2 后评估、可用相机排除不变。依据 [CAMERA_RAW_DEFERRED_RECHECK_2026-12-25.md](docs/hardware/CAMERA_RAW_DEFERRED_RECHECK_2026-12-25.md)（`6f99b831…21b0`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 电源遥测标定预备复核批量记账（append-only）

- 电源复核完成（闭包 55 件复算一致、battery-guard 合成 47/47、阈值口径未漂移、guard 未进 NixOS 模块、G-C2/G-C3 协议补齐）；遥测+guard L0 IN 待标定，suspend/快充 OUT 不变。依据 [POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md](docs/hardware/POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md)（`ab32c7f1…babd9c`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 battery-guard NixOS 服务单元物化草案批量记账（append-only）

- battery-guard 服务单元物化草案完成（模块+守护未接线、enable 默认 false、双重防误武装、求值三形态与断言门实测、守护自测 4 例、合成 47/47、ci-local 109/0/17）；残余构建/sysfs 标定/poweroff 真机行为与单源化，遥测+guard L0 IN 待标定、suspend/快充 OUT 不变。依据 [BATTERY_GUARD_SERVICE_DRAFT_2026-12-25.md](docs/hardware/BATTERY_GUARD_SERVICE_DRAFT_2026-12-25.md)（`4d9fbe4d…673`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 NFC 后置清单复核批量记账（append-only）

- NFC 复核完成（闭包 26 件复算一致、ST21NFC 字符设备与 dtbo 节点不匹配绑不上、双栈装配未知、qsn 固件选份未知、neard 有件不可用）；维持单独立项后置、L0 OUT，开工前置缺一不开。依据 [NFC_DEFERRED_RECHECK_2026-12-25.md](docs/hardware/NFC_DEFERRED_RECHECK_2026-12-25.md)（`99e0d0a4…9057`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 显示面板选择机制复核批量记账（append-only）

- 面板复核完成（选供由 ABL cmdline 决定、有参数不回退 default-panel、驱动不读 strap/panel-id、mi 枚举与 sysfs 不同命名空间）；推荐 L1 cmdline 显式带本机面板参数、备选修正 default-panel，均未实施，L0 不受影响。依据 [PANEL_SELECTION_RECHECK_2026-12-25.md](docs/hardware/PANEL_SELECTION_RECHECK_2026-12-25.md)（`72dca86e…6251`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性审计 V25 批量记账（append-only）

- V25 轻量审计完成（证据哈希 60/0/1、回归 109/0/17、链接 2398/0、docs 302/302 入包与 RESEARCH_INDEX、指针 560 一致、UKI v4/FD 绑定复算一致）；索引并集口径与重复存量 25 条只报不删，R-072 结构未关闭。依据 [CONSISTENCY_V25_2026-12-25.md](docs/audit/CONSISTENCY_V25_2026-12-25.md)（`87183abf…f0`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 13 点阶段小结批量记账（append-only）

- 13 点小结完成（12:31 后增量、三门与待拍板合并、真机三步顺序）；主机侧自动补线不停工，真机动作等单独授权。依据 [SUMMARY_1300_2026-12-25.md](docs/SUMMARY_1300_2026-12-25.md)（`d9a71912…db0b`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 GPU kgsl 闭包复核批量记账（append-only）

- GPU 复核完成（五根闭包并集 88 件复算一致、来源/vermagic 两形态、protected 交集 0、固件引用面收窄）；M0 待拍板、builder 与运行时未验，L0 GPU 硬件渲染 OUT 不变。依据 [GPU_KGSL_CLOSURE_RECHECK_2026-12-25.md](docs/hardware/GPU_KGSL_CLOSURE_RECHECK_2026-12-25.md)（`a5f1b331…acff9`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 L0 89 件闭包复算复核批量记账（append-only）

- L0 复核完成（25 根闭包 89 件复算一致、CRC/protected 双向 0、v3/v4/v5 staging 一致、v5 未替换 v4 绑定）；残余 DT 供应商闭包与运行时加载/绑定未证，探针实测前不进 L1。依据 [L0_CLOSURE_RECHECK_2026-12-25.md](docs/kernel/L0_CLOSURE_RECHECK_2026-12-25.md)（`6f67cebc…d7ae`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 KMI 签名 (a) 残余清单复核批量记账（append-only）

- KMI 复核完成（CRC/kmi-check 静态闭合、protected 两表入档、L0 交集双向 0、(a) 对探针/L0 代价零）；残余六项含运行时拒载/CFI、30 模块清单、rfkill/libarc4 本体、btqca load_uA，(b)/(c) 保留至 L1/L2 前，R-064 不得称全关闭。依据 [KMI_SIGNING_A_RESIDUAL_RECHECK_2026-12-25.md](docs/kernel/KMI_SIGNING_A_RESIDUAL_RECHECK_2026-12-25.md)（`5360ed90…04c4`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 恢复骨干清单复核批量记账（append-only）

- 恢复复核完成（官方包/A 集 10/10/B 集与异地加密件复算一致；G-D5/G-D8 时点/G-D3 大部关闭，G-D1/G-D6/G-D7 开放、G-D2 部分、G-D4 未演）；恢复骨干仍未成立，不得承诺刷官方包即可恢复。依据 [RECOVERY_BACKBONE_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_BACKBONE_RECHECK_2026-12-25.md)（`a0bb7516…ffd3`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 RECOVERY_STATUS 漂移回填批量记账（append-only）

- RECOVERY_STATUS 漂移回填完成（末节「B 集仅哈希」过时登记已被 append-only 新节取代：B 集加密上云完成、★残余仅 userdata、异地时点/G-D/三门口径同步）；恢复骨干仍未成立，口令抄存与 userdata 采集仍待用户侧条件。依据 [RECOVERY_BACKBONE_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_BACKBONE_RECHECK_2026-12-25.md)（`a0bb7516…ffd3`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 UEFI FD 静态复核复跑批量记账（append-only）

- FD 复核完成（FD/img 复算与授权绑定一致、accept 14/14、FV/内嵌 FD/DTB 结构核查全过）；只证打包形态，ABL/SEC/HOB/GOP/返回运行时未验，第一段待主机现场执行。依据 [UEFI_FD_STATIC_RECHECK_2026-12-25.md](docs/boot-chain/UEFI_FD_STATIC_RECHECK_2026-12-25.md)（`368f7678…b20`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 UKI v4 静态复核复跑批量记账（append-only）

- UKI v4 复核完成（目录 6/6、UKI/initrd/Image 复算与授权绑定一致、accept 17/17、cmdline/marker/闭包核对全过）；只证打包形态，运行时未验，第二段授权仍须绑 v4 哈希。依据 [UKI_V4_STATIC_RECHECK_2026-12-25.md](docs/kernel/UKI_V4_STATIC_RECHECK_2026-12-25.md)（`f600c4ce…533`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 NixOS minimal 求值复跑复核批量记账（append-only）

- NixOS 复核完成（断言 1534/0、kernelParams/lsm 与登记一致、公钥真源仍单钥、双钥 v5 未接线）；toplevel drvPath 仍被 xattr 写失败挡住，构建等 aarch64 builder。依据 [NIXOS_MINIMAL_EVAL_RECHECK_2026-12-25.md](docs/nixos/NIXOS_MINIMAL_EVAL_RECHECK_2026-12-25.md)（`2fb7f2e8…00f`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 R-064 至 R-072 风险复核批量记账（append-only）

- 风险复核完成（九条无一整体关闭；R-064/R-067/R-069 因定版降残余，R-065/R-071 子项关闭，R-066/R-068/R-070/R-072 不变；编号至 R-072、唯一编号 22 个，不得称登记 72 条）。依据 [RISK_R064_R072_RECHECK_2026-12-25.md](docs/risk/RISK_R064_R072_RECHECK_2026-12-25.md)（`0b19c1b2…ef84`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 R-070 固件供给清单复核批量记账（append-only）

- R-070 复核完成（清单哈希/六源复算一致、口径漂移只报不改、子集 MISSING 11 实质未决 10、BO §6 仍 6/7）；R-070 仍未满足不预关，关闭须清单全闭+运行时。依据 [FIRMWARE_SUPPLY_R070_RECHECK_2026-12-25.md](docs/risk/FIRMWARE_SUPPLY_R070_RECHECK_2026-12-25.md)（`fcfd6298…9ed`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 分区 PL 门清单复核批量记账（append-only）

- PL 复核完成（PL-01..09 无一整体满足、划区评审不可开；PL-01/06/07 子项推进，PL-02/03/04/05/08/09 不变；ESP 1 GiB + linux 64 GiB 仍设计取值）。依据 [PARTITION_PL_GATES_RECHECK_2026-12-25.md](docs/recovery/PARTITION_PL_GATES_RECHECK_2026-12-25.md)（`8d31f1f3…e5c6`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 决策日志定版项复核批量记账（append-only）

- 决策复核完成（用户拍板三项与现行产物一致、无越界冒充；设计定版未漂移；Mesa M0/双钥/builder/CI 公开/U2/battery-guard/第三方/GPT/探针第二段等未定版不冒充，待逐项拍板；12:22 分享规则未入日志为漂移观察）。依据 [DECISION_LOG_FINALIZED_RECHECK_2026-12-25.md](docs/audit/DECISION_LOG_FINALIZED_RECHECK_2026-12-25.md)（`f7d47ca0…edbb`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 13 点半阶段小结批量记账（append-only）

- 13 点半小结完成（13:01 后增量汇总、真机三步顺序、待拍板清单附推荐）。依据 [SUMMARY_1330_2026-12-25.md](docs/SUMMARY_1330_2026-12-25.md)（`12db5bfb…a73`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性审计 V26 批量记账（append-only）

- V26 全绿（证据哈希 60/0/1、回归 109/0/17、链接 2489/0、docs 316/316 入包与 RESEARCH_INDEX、指针 574 一致、UKI v4/FD 绑定复算一致；索引并集口径观察、重复存量 25 条只报不删、R-072 结构未关闭）。依据 [CONSISTENCY_V26_2026-12-25.md](docs/audit/CONSISTENCY_V26_2026-12-25.md)（`545d5ec3…a6a9`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 SBOM 清单复核批量记账（append-only）

- SBOM 复核完成（manifest 68 条/生成器自测 13/13/CycloneDX 69 组件两跑字节一致、license 7/sha256 3 口径未破；覆盖增量与 SBOM.md 尾节漂移只报不改，schema 未官方校验、CI/公开边界待拍板）。依据 [SBOM_MANIFEST_RECHECK_2026-12-25.md](docs/ci/SBOM_MANIFEST_RECHECK_2026-12-25.md)（`bba5e3c7…9b43`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 SBOM.md 漂移回填批量记账（append-only）

- SBOM.md 漂移回填完成（953→993 行，尾节 B 集/探针/513 条目与 §20 未拍板口径被现行口径取代；manifest 覆盖未完备、schema/CI/公开边界未关闭）。依据 [SBOM_MANIFEST_RECHECK_2026-12-25.md](docs/ci/SBOM_MANIFEST_RECHECK_2026-12-25.md)（`bba5e3c7…9b43`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 路线图 S 阶段复核批量记账（append-only）

- 路线图复核完成（S 编号/依赖/关键路径仍成立，ROADMAP §18 口径滞后约一天、引用须以复核+看板为准；S0/S1 DONE 静态级、S2 CRC 闭合残余运行时、S3 大部齐探针未执行、S4/S5 待探针上机、S6 等 builder、S7 PL 无一满足、S8 设计级，M2–M5 未达成）。依据 [ROADMAP_S_STAGES_RECHECK_2026-12-25.md](docs/audit/ROADMAP_S_STAGES_RECHECK_2026-12-25.md)（`709b3e8b…d3cd`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 ROADMAP 现行口径补节批量记账（append-only）

- ROADMAP 补节完成（docs/ROADMAP.md 552→583 行 §19 现行口径，§9–§18 时点口径被取代；路线不改线、S0–S8 现行位置与真机三步同步）。依据 [ROADMAP_S_STAGES_RECHECK_2026-12-25.md](docs/audit/ROADMAP_S_STAGES_RECHECK_2026-12-25.md)（`709b3e8b…d3cd`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 builder/Mesa 结论批量记账（append-only）

- 伊蕾娜结论落盘完成（builder：公开仓 arm64 免费不限量、nixbuild.net 一次性 25 CPU 小时口径修正；Mesa：A825 进 main 未进 26.3、推荐最小适配 (b)；均为转达未本地复核，builder/CI 公开/M0 待拍板、未注册未提交）。依据 [ELAINA_BUILDER_MESA_2026-12-25.md](docs/ELAINA_BUILDER_MESA_2026-12-25.md)（`48bfca8c…83e2`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 builder 首验清单 nixbuild 口径回填批量记账（append-only）

- 首验清单口径回填完成（docs/nixos/BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md 54→62 行，边界节「25 小时/月」被不绑卡一次性口径取代；分级冒烟按一次性预算、余量非月度刷新；转达未本地复核，builder/CI 公开待拍板、未注册未绑卡）。依据 [ELAINA_BUILDER_MESA_2026-12-25.md](docs/ELAINA_BUILDER_MESA_2026-12-25.md)（`48bfca8c…83e2`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 Mu-Silicium 结论批量记账（append-only）

- 伊蕾娜结论落盘完成（onyx Inactive/Linux Boot ❌ 与本地一致、先例查不到 ≠ 不存在、USB Host 片段未验证；无 CONTRIBUTING/BSD-2-Clause、PR Checklist 与实测宣称门槛；转达未本地复核，U2 发送须逐项批准、未提交）。依据 [ELAINA_MU_SILICIUM_2026-12-25.md](docs/ELAINA_MU_SILICIUM_2026-12-25.md)（`13e4329d…8076`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 postmarketOS 结论批量记账（append-only）

- 伊蕾娜结论落盘完成（onyx/SM8735 pmOS 无公开支持记录、带 Anubis+快照局限；SM8750 仅 pagani 初始启动、仅模板价值；前置为内核上游化+固件可再分发，downstream 未推荐、路线不变；转达未本地复核、未提交）。依据 [ELAINA_POSTMARKETOS_2026-12-25.md](docs/ELAINA_POSTMARKETOS_2026-12-25.md)（`736b345e…1706`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 firmware 结论批量记账（append-only）

- 伊蕾娜结论落盘完成（A825/SM8735 无公开可再分发 firmware 来源、A830 不可替代、路径仅厂商提交或自有提取个人用；转达未本地复核，未下载/使用 firmware、未提交）。依据 [ELAINA_FIRMWARE_2026-12-25.md](docs/ELAINA_FIRMWARE_2026-12-25.md)（`066e2531…b767`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 mobile-nixos 结论批量记账（append-only）

- 伊蕾娜结论落盘完成（mobile-nixos 无 SM8735/onyx 条目、Snapdragon 转 mainline；aarch64 cache full set、用户态非瓶颈，瓶颈在内核/DT/firmware；UEFI 路径不必先做 device port、路线不变；转达未本地复核、未提交）。依据 [ELAINA_MOBILE_NIXOS_2026-12-25.md](docs/ELAINA_MOBILE_NIXOS_2026-12-25.md)（`539620c5…359e`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 ABL/UKI 结论批量记账（append-only）

- 伊蕾娜结论落盘完成（Poco F7 UEFI 本体可运行/Linux Boot ❌、卡点在 OS 引导层，国行覆盖未确认；peridot v0 header 先例不得套用 onyx、ARB 仍生效；UKI 无条件 `.dtb`/Type 1 建议未实施不改 v4 绑定、显示非成功判据、无 Mu 手机 UKI 成功先例；转达未本地复核、未提交）。依据 [ELAINA_ABL_UKI_2026-12-25.md](docs/ELAINA_ABL_UKI_2026-12-25.md)（`6af1c962…4e7`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜上游化结论批量记账（append-only）

- 伊蕾娜结论落盘完成（按子系统拆分并行 series、SM8750 流程先例；bindings 先行、不复用 sm8750 compatible 冒充；可审查硬件依据为最大门槛、先最小基础平台分批；转达未本地复核、未提交）。依据 [ELAINA_UPSTREAMING_2026-12-25.md](docs/ELAINA_UPSTREAMING_2026-12-25.md)（`a712aae9…b1aa`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜音频/WiFi/蓝牙结论批量记账（append-only）

- 伊蕾娜结论落盘完成（ath11k/ath12k+hci_qca 覆盖 WCN6855/WCN7850、WCN7880 未进 ath-next；onyx 无线本地样本 WCN7750、主线/供给状态未知，固件五件未决不变；音频框架在主线但整机逐设备工程、ADSP 固件不可再分发，H-PD-2 BLOCKED/L2 OUT 不变；转达未本地复核、未提交）。依据 [ELAINA_AUDIO_WIRELESS_2026-12-25.md](docs/ELAINA_AUDIO_WIRELESS_2026-12-25.md)（`d5e13b89…7ea`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜显示/触控+电源结论批量记账（append-only）

- 伊蕾娜结论落盘完成（SoC DPU/DSI 非瓶颈、panel/DSC/触控 IC 为瓶颈，本地面板/NT38771 口径修正、DSC 前提须核实；电源骨架主线完整、90W/deep 推断与本地分级一致；转达未本地复核、未提交）。依据 [ELAINA_DISPLAY_POWER_2026-12-25.md](docs/ELAINA_DISPLAY_POWER_2026-12-25.md)（`9c1b3efa…5041`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 UFS/USB 结论批量记账（append-only）

- 伊蕾娜结论落盘完成（SM8750 UFS/USB 仅参考板层面、Pad 3 最强零售先例未确认合入；PHY 初始化表最高风险、SM8750 表不得套 SM8735，DP/PD/suspend 仍在修、ICE 需显式配置；L0 vendor 闭包路线不变；转达未本地复核、未提交）。依据 [ELAINA_UFS_USB_2026-12-25.md](docs/ELAINA_UFS_USB_2026-12-25.md)（`8343c493…9282`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜相机/传感器结论批量记账（append-only）

- 伊蕾娜结论落盘完成（相机主线最靠后、SM8750 CAMSS 未合入、现实路径 raw+soft ISP，三颗 sensor 无主线驱动且主摄型号以本地 IMX882 为准、LYT-600 未证实；传感器 SSC 链与本地 pin 求值一致、L2 等 H-PD-2；指纹排除一致、NFC 前提本地未成立后置不变；转达未本地复核、未提交）。依据 [ELAINA_CAMERA_SENSORS_2026-12-25.md](docs/ELAINA_CAMERA_SENSORS_2026-12-25.md)（`46eab013…3bc0`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 modem/GNSS 结论批量记账（append-only）

- 伊蕾娜结论落盘完成（栈两端成熟、断点在 IPA 未上游与固件不可再分发，SM8735 IPA 版本查不到；GNSS 先行/数据次之/语音不列近期目标与本地分级一致；转达未本地复核、未提交）。依据 [ELAINA_MODEM_GNSS_2026-12-25.md](docs/ELAINA_MODEM_GNSS_2026-12-25.md)（`6a51fa19…c83`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜指纹/NFC/震动结论批量记账（append-only）

- 伊蕾娜结论落盘完成（震动最易/NFC 中等/指纹最难；本地样本 AW8697/SIH6887 双供与 ST21NFC 不匹配口径修正，不得称芯片未知；指纹排除一致、NFC 后置不变、AW86927 与 AW8697 不得混同；转达未本地复核、未提交）。依据 [ELAINA_FINGERPRINT_NFC_HAPTICS_2026-12-25.md](docs/ELAINA_FINGERPRINT_NFC_HAPTICS_2026-12-25.md)（`0a543d33…7c7e`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜调频/热管理结论批量记账（append-only）

- 伊蕾娜结论落盘完成（框架齐备策略靠固件、LMH 闭环与本地骨架/QMI 未知对照；本地 EPSS 四域口径修正不得称路径未知，校准/LMH/A825 OPP 仍未知；A830 devfreq 不得套 A825、默认固定频率与 M1 一致；转达未本地复核、未提交）。依据 [ELAINA_CPUFREQ_THERMAL_2026-12-25.md](docs/ELAINA_CPUFREQ_THERMAL_2026-12-25.md)（`03d58f50…522b`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜结论汇总批量记账（append-only）

- 伊蕾娜结论汇总落盘完成（14 份结论 543 行小结、公开侧与本地路线一致、瓶颈在专属数据与 firmware 再分发、本地口径修正清单单列；转达未本地复核、未提交）。依据 [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`011aefcd…ba5e`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 TEE/NPU/虚拟化三结论批量记账（append-only）

- 伊蕾娜三结论合并落盘完成（TEE 保留原厂 QTEE 只做 EL1 客户端、qcomtee 不得预设可用、不支持清单与 OP-TEE 排除；NPU 链路成形卡固件再分发、不得按 SM8750 v79 假设、可选增强定位；Gunyah 占 EL2 无原生 KVM、虚拟化不列近期目标；转达未本地复核、未提交）。依据 [ELAINA_TEE_NPU_VIRT_2026-12-25.md](docs/ELAINA_TEE_NPU_VIRT_2026-12-25.md)（`cb1ee16a…2489`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性审计 V27 批量记账（append-only）

- V27 全绿（证据哈希 60/0/1、回归 109/0/17、链接 2609/0、docs 335/335 入包与 RESEARCH_INDEX、指针 593 一致、UKI v4/FD 绑定复算一致；索引并集口径观察、重复存量 25 条只报不删、R-072 结构未关闭）。依据 [CONSISTENCY_V27_2026-12-25.md](docs/audit/CONSISTENCY_V27_2026-12-25.md)（`77384344…2756`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜视频编解码结论批量记账（append-only）

- 伊蕾娜结论落盘完成（iris 覆盖至 SM8750、stateful V4L2 路径成形与本地无 SM8735 资源一致；固件签名门槛与默认禁用+staging 建议、Pad 3 固件名不得套用；SM8735 VPU 参数未知、600MB 边界不得照抄；转达未本地复核、未提交）。依据 [ELAINA_VIDEO_CODEC_2026-12-25.md](docs/ELAINA_VIDEO_CODEC_2026-12-25.md)（`60ed100f…ad2e4`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 PCIe/SMMU 结论批量记账（append-only）

- 伊蕾娜两结论合并落盘完成（PCIe 控制器成熟、手机价值等同无线链路；本地 WCN7750/icnss2 口径修正、PCIe disabled 不阻塞 L1；SMMU 为 MMU-500 非 smmu-v3、SM8735 数据不得照抄 SM8750；转达未本地复核、未提交）。依据 [ELAINA_PCIE_SMMU_2026-12-25.md](docs/ELAINA_PCIE_SMMU_2026-12-25.md)（`612300a0…c470`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜时钟结论批量记账（append-only）

- 伊蕾娜结论落盘完成（GCC/RPMh/TCSR 与子控制器 SM8550–8750 先后上游、每代时钟表数据量极大错一项可硬复位；本地 gcc_tuna/dispcc_tuna/gpucc-tuna 样本级已知缺主线数据表；顺序第一批 GCC/RPMh/TCSR、clk_ignore_unused 本地未定版不改 v4、corner 未采集；转达未本地复核、未提交）。依据 [ELAINA_CLOCK_2026-12-25.md](docs/ELAINA_CLOCK_2026-12-25.md)（`7c2eb6b2…ba1d`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 待拍板合并清单批量记账（append-only）

- 待拍板合并清单落盘完成（已定版单列避免重复拍板；13 项待决分五组：真机关键路径、安全抄存、主机建设、上游、非 ONYX，每项附推荐与延后影响，推荐不等于定版、未实施）。依据 [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md)（`91636e22…7082`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 pinctrl/TLMM 结论批量记账（append-only）

- 伊蕾娜结论落盘完成（pinctrl-msm 通用框架、适合基础平台第一批上游；本地 tuna 供应商样本级已知缺主线数据表；保留 pin/XPU 与远程所有权共存风险、SM8735 数据不得套 SM8750；转达未本地复核、未提交）。依据 [ELAINA_PINCTRL_TLMM_2026-12-25.md](docs/ELAINA_PINCTRL_TLMM_2026-12-25.md)（`6e5984a1…8e6e`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜结论汇总更新批量记账（append-only）

- 伊蕾娜结论汇总更新完成（99→137 行，新增 5 份结论并入，合计 19 份/720 行，取代 14 份/543 行口径；研究包 599 条目不变；转达未本地复核、未提交）。依据 [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`aacb83e7…44ff`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜电源域/中断结论批量记账（append-only）

- 伊蕾娜两结论合并落盘完成（rpmhpd 框架成熟、板级 rail 靠 RPMh 投票、数据表不可跨代复制、三坑验收单列；本地 pmk8550/spmi 形态样本级已知口径修正；中断框架有基础、SM8735 数据表阻塞不可抄 SM8750；转达未本地复核、未提交）。依据 [ELAINA_POWERDOMAIN_IRQ_2026-12-25.md](docs/ELAINA_POWERDOMAIN_IRQ_2026-12-25.md)（`e2c773d3…b7d8`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 DMA 结论批量记账（append-only）

- 伊蕾娜结论落盘完成（GPI DMA 驱动成熟、三条路径分清；本地 SE4 GPI-only 无 FIFO 兜底须逐 SE 核、SE4/SE11 仅样本点不得外推；SE 固件所有权 TZ 决定、本地 eSE 占用 SE 未判明；转达未本地复核、未提交）。依据 [ELAINA_DMA_2026-12-25.md](docs/ELAINA_DMA_2026-12-25.md)（`7659f8b0…622`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 interconnect/QUP 结论批量记账（append-only）

- 伊蕾娜两结论合并落盘完成（icc-rpmh+bcm-voter 框架成熟、SM8735 拓扑表查不到投错不报错、sync_state/保活坑；本地 qnoc-tuna 样本级已知缺主线拓扑表、PCIe disabled 不阻塞 L1；QUP 框架非阻塞、SE 所有权 TZ 决定、本地 SE4/SE11 样本点同向；转达未本地复核、未提交）。依据 [ELAINA_INTERCONNECT_QUP_2026-12-25.md](docs/ELAINA_INTERCONNECT_QUP_2026-12-25.md)（`07b39b82…8c38`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 14 点小结批量记账（append-only）

- 14 点小结落盘完成（13:30 后伊蕾娜各线增量、结论汇总 19 份/720 行、V27 全绿、待拍板 13 项五组；转达未本地复核、未实施）。依据 [SUMMARY_1400_2026-12-25.md](docs/SUMMARY_1400_2026-12-25.md)（`6c025ead…f57`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜结论汇总再更新批量记账（append-only）

- 伊蕾娜结论汇总再更新完成（137→170 行，新增 3 份结论并入，合计 22 份/815 行，取代 19 份/720 行口径；研究包 603 条目不变；转达未本地复核、未提交）。依据 [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`77c8a927…87d`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V28 批量记账（append-only）

- 一致性 V28 全绿（证据哈希 60/0/1、回归 109/0/17、链接 2673/0、docs 345/345 入包与 RESEARCH_INDEX、EVIDENCE 命中 175/345 并集口径、重复存量 25 条只报不删、UKI v4/FD 绑定复算一致、R-072 未关闭）。依据 [CONSISTENCY_V28_2026-12-25.md](docs/audit/CONSISTENCY_V28_2026-12-25.md)（`dd203dab…5bb7`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 remoteproc/SCM 结论批量记账（append-only）

- 伊蕾娜两结论合并落盘完成（remoteproc 框架成熟、SM8735 平台数据与 Gunyah 预启动状态阻塞、零售顺序 ADSP→CDSP→MPSS；本地 vendor 加载链样本级已知、ADSP 交接状态未知、rmtfs 命中 0 不构成引入授权；SCM 接口长期 mainline 缺平台数据、驱动存在≠secure-world 权限、保留 QTEE/Gunyah、Mu PAS 转发未确认探针不依赖；转达未本地复核、未提交）。依据 [ELAINA_REMOTEPROC_SCM_2026-12-25.md](docs/ELAINA_REMOTEPROC_SCM_2026-12-25.md)（`0c799786…a44`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 RPMh 结论批量记账（append-only）

- 伊蕾娜 RPMh 结论落盘完成（rpmhpd/regulator/clk-rpmh/BCM 全经 RPMh 投票、框架成熟只需 DTS；本地供应商样本级已知、资源 ID 未采集；cmd-db UEFI 保留未核、TCS sleep/wake 投票失效风险、readback 默认不依赖；转达未本地复核、未提交）。依据 [ELAINA_RPMH_2026-12-25.md](docs/ELAINA_RPMH_2026-12-25.md)（`9748ef00…aa4b`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜结论汇总再更新批量记账（append-only）

- 伊蕾娜结论汇总再更新完成（170→204 行，新增 2 份结论并入，合计 24 份/878 行，取代 22 份/815 行口径；研究包 606 条目不变；转达未本地复核、未提交）。依据 [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`28f8bc61…d99e`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 cpuidle 结论批量记账（append-only）

- 伊蕾娜 cpuidle 结论落盘完成（cpuidle-psci+OSI+genpd 框架成熟、启用分级 WFI→单核→cluster→s2idle；本地样本 OSI/suspend-param 已登记口径修正、未转录复核 U1 未证；UEFI/Gunyah 下 PSCI/OSI 未验、L0 深 idle 关 suspend 默认禁用；转达未本地复核、未提交）。依据 [ELAINA_CPUIDLE_2026-12-25.md](docs/ELAINA_CPUIDLE_2026-12-25.md)（`7f687737…c697`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 AOSS/QMP 结论批量记账（append-only）

- 伊蕾娜 AOSS/QMP 结论落盘完成（`qcom_aoss` 长期 mainline、SM8735 平台数据缺；本地 `aoss-qmp@c300000` 样本级已知、候选 config 未设、AOP QMP 与 QMP PHY 不得混同；QMP/cpuidle/深睡职责划分与本地同口径、suspend 默认禁用；residency 验收未采集未入 G6；转达未本地复核、未提交）。依据 [ELAINA_AOSS_QMP_2026-12-25.md](docs/ELAINA_AOSS_QMP_2026-12-25.md)（`80e4d1e4…a249`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 SMEM/IPCC/SMP2P 结论批量记账（append-only）

- 伊蕾娜 SMEM/IPCC/SMP2P 结论落盘完成（三驱动成熟只需 DTS 数值、门槛在数值查不到/EL1 stage-2 映射/outbound 单写者所有权；本地 `smem_region@81d00000` 样本级已知、候选 config 未设、EL1 可见性未验；SMP2P v2 early-attach 前提未证、内存图对齐运行时 diff 待探针；转达未本地复核、未提交）。依据 [ELAINA_SMEM_IPCC_SMP2P_2026-12-25.md](docs/ELAINA_SMEM_IPCC_SMP2P_2026-12-25.md)（`a4cafd00…e085`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 watchdog 结论批量记账（append-only）

- 伊蕾娜 watchdog 结论落盘完成（所有权/接口模式阻塞、SM8550–8750 SMC-only、SM8735 归属查不到须实测；本地 `QCOM_WDT` 未设全未知已登记；DTS reserved 姿势与判定顺序、本地未实施不改 v4、探针回退不依赖 watchdog；转达未本地复核、未提交）。依据 [ELAINA_WATCHDOG_2026-12-25.md](docs/ELAINA_WATCHDOG_2026-12-25.md)（`b00deb55…4542`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 hwspinlock 结论批量记账（append-only）

- 伊蕾娜 hwspinlock 结论落盘完成（驱动长期 mainline、SMEM 3 号锁为协议常量；本地 vendor 件在 L0 闭包、候选 config 未设、锁号未登记；SSR/bust 前提 host_id 本地未采集；双 OS 同身份所有权未定版未接管；转达未本地复核、未提交）。依据 [ELAINA_HWSPINLOCK_2026-12-25.md](docs/ELAINA_HWSPINLOCK_2026-12-25.md)（`5529ef88…54c`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 SPMI 结论批量记账（append-only）

- 伊蕾娜 SPMI 结论落盘完成（框架成熟、三代已接入，门槛在 PMIC 型号/SID、EL1 可见性、APID 所有权；本地 `spmi@c42d000/pmk8550@0` 样本级已知、SID/APID/EL1 未采集未验；APID 写错外设整机崩、子节点须逐个确认、SID 不可照抄，本地未实施未试写；SPMI/PMIC GLINK/RPMh 分工别混；转达未本地复核、未提交）。依据 [ELAINA_SPMI_2026-12-25.md](docs/ELAINA_SPMI_2026-12-25.md)（`c8623006…d49`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 RTC 结论批量记账（append-only）

- 伊蕾娜 RTC 结论落盘完成（驱动成熟读时间可随基础平台、offset 策略决定双系统一致性，本地 RTC 可读性未知/节点 SID 未登记/offset 未定版；suspend alarm 链路齐、关机闹钟 mainline 无等价、单 alarm 双系统无法同时排队；alarm 所有权固件决定须实测、退路 `qcom,no-alarm` 只读，本地未采集未验未实施；转达未本地复核、未提交）。依据 [ELAINA_RTC_2026-12-25.md](docs/ELAINA_RTC_2026-12-25.md)（`ffa51cb1…e4a9`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 TCSR 结论批量记账（append-only）

- 伊蕾娜 TCSR 结论落盘完成（四角色 syscon/clkref/mutex/secure IO、clkref 归属逐代翻转 SM8735 不可类推；本地 `tcsrcc-tuna` 样本级已知、草案 compatible 仅 PROPOSAL、clkref 归属未登记；整块 syscon 后置先描述确认子窗口、clkref 与 UFS 同内建/initramfs，本地未实施未定版不改 v4；dload 双系统共享偏移确认前禁用 download mode，本地偏移未登记未实施；转达未本地复核、未提交）。依据 [ELAINA_TCSR_2026-12-25.md](docs/ELAINA_TCSR_2026-12-25.md)（`e76e5bd3…b505`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 ADC 结论批量记账（append-only）

- 伊蕾娜 ADC 结论落盘完成（Gen3 SDAM+PBS 主驱动已合入、Gen4 从属仍在评审未确认合并；本地 `qcom,spmi-adc5-gen3` 样本级已知、主线匹配未验、Gen4 有无未登记；SDAM 数量不可跨 SoC 抄、DTS 逐通道清洗坏通道整 ADC 不 probe，本地 SDAM 拓扑未采集清洗未实施；先即时读验证换算、ADC_TM 最后启用、双系统阈值互相覆盖，本地标定未做 guard 未武装阈值所有权未定版；转达未本地复核、未提交）。依据 [ELAINA_ADC_2026-12-25.md](docs/ELAINA_ADC_2026-12-25.md)（`37bcc1c4…796d`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 temp-alarm 结论批量记账（append-only）

- 伊蕾娜 temp-alarm 结论落盘完成（报告型 zone 兜底为主、无 ADC 时阶段估计，本地 `qcom,spmi-temp-alarm` 14+2 区样本级已知、主线匹配未验；父节点 disabled 时 zone 静默缺失须逐颗核对，本地 7 区 disabled 超集已登记、本机对账未完成；某些 GEN2 revision 强制 stage2 硬件关机 DTS 无法覆盖、早期只报告不改阈值，本地 revision 未登记、145 °C trip 与 stage2 关系未验；转达未本地复核、未提交）。依据 [ELAINA_TEMP_ALARM_2026-12-25.md](docs/ELAINA_TEMP_ALARM_2026-12-25.md)（`7c61eef8…c560`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 PON 结论批量记账（append-only）

- 伊蕾娜 PON 结论落盘完成（框架三件套齐、近代 PON 管按键 SDAM 管 reboot reason、写错通道不报错只普通重启；本地 `pon_hlos@1300/pwrkey` 样本级已知、主线匹配未验、SDAM 通道未登记；reboot reason 三路径只留一个权威写入者，本地读取位置未知未定版未实施、探针回退不依赖；按键混合接线逐键确认、验收看下一次启动实际落点，本地其余按键未逐键登记；转达未本地复核、未提交）。依据 [ELAINA_PON_2026-12-25.md](docs/ELAINA_PON_2026-12-25.md)（`076c41b3…061`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 PMIC GPIO 结论批量记账（append-only）

- 伊蕾娜 PMIC GPIO 结论落盘完成（驱动统一、三代已支持大概率只需 DTS 数据，SID 写错读写正常但中断静默失效；本地 `pinctrl-spmi-gpio/mpp` 样本级已知、SID/APID/EL1 未采集未验、验收须逐引脚验中断；egpio 为 TLMM 所有权机制与 PMIC 无关、远程归属引脚早期留空，本地清单未采集留空策略未定版；func1-func4 逐引脚不同不可抄、只初始化实际使用引脚，本地 func 表未登记未实施；转达未本地复核、未提交）。依据 [ELAINA_PMIC_GPIO_2026-12-25.md](docs/ELAINA_PMIC_GPIO_2026-12-25.md)（`3630365d…34ab`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 SDAM 结论批量记账（append-only）

- 伊蕾娜 SDAM 结论落盘完成（驱动/binding/PMK8550 先例成熟不需新驱动、风险在实例分配与固件协议，onyx 布局查不到；本地 `pmk8550@0` 与 pon-log/LPG nvmem 样本级已知、SDAM 实例清单未登记；跨重启跨 OS 共享状态不能当私有 scratch、先只读诊断写路径待协议确认，本地 reboot/RTC offset/阈值所有权均未定版未实施写入；lemans PSCRR 未启用时 reboot-mode 静默普通重启配置须同步，本地配置状态未采集验收须看启动落点；转达未本地复核、未提交）。依据 [ELAINA_SDAM_2026-12-25.md](docs/ELAINA_SDAM_2026-12-25.md)（`5c78f20a…1538`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 LPG 结论批量记账（append-only）

- 伊蕾娜 LPG 结论落盘完成（驱动成熟、compatible fallback 先例多大概率只需 DTS 数据，onyx 通道接线查不到；本地基底 `qcom,pm8350c-pwm` 节点样本级已知、装配未证、与 AW21024 功能重叠未判别，不得预设已接线；pattern 活在 PMIC 跨交接存活、按通道划分所有权、PPG 走 SDAM/PBS 缺一静默不可用，本地 nvmem 已登记、所有权未划分未定版未实施写入；2026-12-11 RGB 颜色缩放修复合入未确认，本地基线是否含修复未核、相关性待装配判别；转达未本地复核、未提交）。依据 [ELAINA_LPG_2026-12-25.md](docs/ELAINA_LPG_2026-12-25.md)（`35cbbeb7…13f`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 LED/闪光灯结论批量记账（append-only）

- 伊蕾娜 LED/闪光灯结论落盘完成（flash 驱动成熟、PM8550 有 compatible，flash/LPG/WLED 勿混、WLED 对 AMOLED 非目标；本地 `qcom,qti-pm8350c-flash-led` 节点样本级已知、主线匹配未验，背光 DCS 不走 WLED 已登记；电流/timeout 上限须来自本机规格/downstream DT、他机参数不可移植，本地 dtbo 口径 flash/torch 均 300 mA、丢 overlay 禁止点亮，safety timer 形态未验；风险 SPMI ownership/charger/热联动/双系统残留、顺序只读识别→保守 torch→短 strobe→V4L2 同步，本地 SID/APID/EL1 未采集、`flash_therm` 已登记，顺序未实施、点亮须单独授权；转达未本地复核、未提交）。依据 [ELAINA_LED_FLASH_2026-12-25.md](docs/ELAINA_LED_FLASH_2026-12-25.md)（`aaf4f95c…4716`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V29 轻量复核批量记账（append-only）

- 一致性 V29 轻量复核完成（证据哈希 60/0/1、回归 109/0/17、链接 2769/0、研究包 621 条目双索引指针一致、五看板包内逐字节一致；docs 363/363 在包内且入 RESEARCH_INDEX、EVIDENCE 命中 193/363 双索引并集覆盖；重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4；R-072 结构未关闭）。依据 [CONSISTENCY_V29_2026-12-25.md](docs/audit/CONSISTENCY_V29_2026-12-25.md)（`ab30be54…45f`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜结论汇总再更新批量记账（append-only）

- 伊蕾娜结论汇总再更新完成（204→260 行，新增 cpuidle、AOSS/QMP、SMEM、watchdog、hwspinlock、SPMI、RTC、TCSR、ADC、temp-alarm、PON、PMIC GPIO、SDAM、LPG、LED/flash 共 15 份并入，合计 39 份/1318 行，取代 24 份/878 行口径；框架普遍成熟、阻塞转到每代数据与 TZ/Gunyah/PMIC 所有权，本地样本级口径修正已并入；转达未本地复核、未提交）。依据 [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`8778f536…2230`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 14 点半小结批量记账（append-only）

- 14 点半小结完成（续 14 点小结：14:00 后伊蕾娜 15 份结论并入汇总、合计 39 份/1318 行，remoteproc/SCM/RPMh 至 LPG/LED 各线要点，一致性 V29 全绿，研究包当时 622 条目、回归 109/0/17、链接 2780/0；三门/待拍板不变，探针第一段已授权待主机、第二段绑 v4 哈希未授权，userdata 核心集残余）。依据 [SUMMARY_1430_2026-12-25.md](docs/SUMMARY_1430_2026-12-25.md)（`9294166a…d587`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 待拍板清单复核更新批量记账（append-only）

- 待拍板清单复核更新完成（13:51 后无新增拍板，A–E 共 13 项与推荐不变，无一项被实施/接线/发送/注册；研究包指针更新为当时 623 条目，回归 109/0/17、链接 2785/0，V29 全绿；伊蕾娜 39 份结论转达未本地复核、不新增即时拍板项）。依据 [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md)（`4dd693f5…9fba1`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 风险登记复核批量记账（append-only）

- 风险登记复核完成（`RISK_REGISTER.md` 523 行、编号至 R-072 唯一编号 22 个不得称登记 72 条，文首「共 63 条」为 12-24 历史口径；正文尾部停在今晨 V23 回填、下午定版未回填，B 集已上云/签名 (a) 定版/探针第一段已授权待主机第二段绑 v4 未授权/LSM/SiPolicy/pstore 定版/v4 accept 17/17 以现行口径为准；R-064..R-072 九条无一整体关闭、仅 R-072 指针更新结构未关闭；登记缺口只报未编号：所有权类风险面正文命中 0 未入登记、口令/备用私钥单副本三件+手机 B 集明文待删、builder 上传面未同步，建议下批评估所有权类是否新增编号）。依据 [RISK_REGISTER_RECHECK_2026-12-25.md](docs/risk/RISK_REGISTER_RECHECK_2026-12-25.md)（`504ea8b9…e69`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 风险登记下午定版回填批量记账（append-only）

- 风险登记下午定版 append-only 回填完成（`RISK_REGISTER.md` 523→599 行 `5bca20ed…ed27`、历史正文未改、新增下午定版节冲突以新节为准；签名 (a) 09:49 定版 R-064 残余不预关、B 集 10:01 加密上云★残余仅 userdata、探针第一段 11:41 已授权待主机第二段绑 v4 未授权 v5 不得沿用、LSM/SiPolicy/pstore 11:59 定版 v4 accept 17/17；缺口只报未编号：所有权类转达未复核/口令备用私钥三件单副本+手机 B 集明文待删/builder 上传面待拍板；计数口径不变、R-064..R-072 无一整体关闭）。依据 [RISK_REGISTER.md](RISK_REGISTER.md)。三门/NO-GO 不变，未碰设备。

## 2026-12-25 决策日志漂移回填批量记账（append-only）

- 决策日志漂移 append-only 回填完成（`DECISION_LOG.md` 296→327 行 `d7307d68…d2d5bd`、历史正文未改；补登记用户 12:22 研究包分享规则：更新包可直接发伊蕾娜无需每次确认、整包内部资料不公开转发，协作规则不改变三门/探针授权边界；历史决策队列已被尾三节与本节取代、风险计数唯一编号 22 个不得称登记 72 条；11:59 后除分享规则外无新增技术定版、下午草案未接线/发送/注册、待拍板 A–E 13 项不变）。依据 [DECISION_LOG.md](DECISION_LOG.md)。三门/NO-GO 不变，未碰设备。

## 2026-12-25 路线图漂移复核批量记账（append-only）

- 路线图漂移复核完成（只报不改：`docs/ROADMAP.md` 583 行 `912fc2c2…d0be` 与 13:26 补 §19 时一致未再追加，§9–§18 为 12-24 时点口径引用须带时点；§19 后增量为伊蕾娜结论 24→39 份、V29 全绿、风险/决策日志回填、待拍板 13 项不变，均为登记/公开研究层不改关键路径不折算门禁；§19.3 计数滞后研究包 577→当时 624 条目/链接 2515→2814/0、回归 109/0/17 不变，R-072 结构未关闭，建议下批 append 时点行未实施；阶段 M1 静态达成、M2–M5 未达成无漂移）。依据 [ROADMAP_DRIFT_RECHECK_2026-12-25.md](docs/audit/ROADMAP_DRIFT_RECHECK_2026-12-25.md)（`74c6fb32…e19`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 SBOM 漂移复核批量记账（append-only）

- SBOM 漂移复核完成（只报不改：manifest 68 条/29,130 B 与生成器哈希同 13:22 登记、自测 13/13、两跑 CycloneDX 1.5 字节一致 69 组件/license 恰 7；`SBOM.md` 尾节三门/定版口径与现行一致；尾节研究包计数 576 滞后当时 625 仅指针层、时点行未 append；覆盖未完备无 Mesa/btqca 条目不得称物料完备、schema 未官方校验、CI/公开边界/builder 待拍板不变）。依据 [SBOM_DRIFT_RECHECK_2026-12-25.md](docs/ci/SBOM_DRIFT_RECHECK_2026-12-25.md)（`1dacabfc…e075`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 恢复状态漂移复核批量记账（append-only）

- 恢复状态漂移复核完成（只报不改：`RECOVERY_STATUS.md` 626 行 `904d327b…b08df` 与 13:08 回填后一致未再追加、末节为现行口径；★A 集 manifest 10/10 OK、B 集/异地加密件复算一致明文未落 VM、官方同版包在位未重哈希全包；残余漂移仅指针层 565/496 时点计数滞后当时 626、异地不含增量、R-072 结构未关闭；G-D5 关闭自洽级 FEC 抽样、G-D3 残余 userdata、G-D2 部分、G-D4 未演、G-D1/G-D6/G-D7 开放、☆双槽/GPT 未满足，口令单副本/手机 B 集明文待删不变；通道零验证实刷零次、恢复骨干仍未成立）。依据 [RECOVERY_DRIFT_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_DRIFT_RECHECK_2026-12-25.md)（`14bba61f…d5c`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V30 轻量复核批量记账（append-only）

- 一致性 V30 轻量复核完成（只报不改：证据哈希 60/0/1、回归 109/0/17、链接 2831/0、研究包当时 627 条目双索引指针一致、五看板包内逐字节一致；docs 369/369 在包内且入 RESEARCH_INDEX、EVIDENCE 命中 199/369 双索引并集覆盖；重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4；R-072 结构未关闭）。依据 [CONSISTENCY_V30_2026-12-25.md](docs/audit/CONSISTENCY_V30_2026-12-25.md)（`35689825…8b77a`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 构建矩阵漂移复核批量记账（append-only）

- 构建矩阵漂移复核完成（只报不改：`BUILD_MATRIX.md` 358 行 `3d387eac…8d1f` 包内逐字节一致、尾节停在今晨 V23 回填，正文 12-24 变体表引用须带时点、旧口径已被尾节取代；尾节后 UKI v4/v5、FD、stage2/草案/CI、定版与授权状态增量未入矩阵且未改变已授权载荷哈希，V3–V6 变体仍未构建、builder 未开通、NixOS 全构建仍不可达无漂移；计数指针当时 628 条目/109/0/17/链接 2837/0、R-072 结构未关闭，时点行未 append）。依据 [BUILD_MATRIX_DRIFT_RECHECK_2026-12-25.md](docs/ci/BUILD_MATRIX_DRIFT_RECHECK_2026-12-25.md)（`0490b3be…ef47`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 驱动矩阵漂移复核批量记账（append-only）

- 驱动矩阵漂移复核完成（只报不改：`DRIVER_MATRIX.md` 696 行 `651ab661…e369c` 包内逐字节一致、尾节停在今晨 V23 回填，正文 12-24 总矩阵与追加节引用须带时点；总矩阵 PMIC/相机/显示/触控行已被本地样本/静态实证取代未回填，均为样本/静态级；尾节后闭包复算、Mesa/btqca 状态、伊蕾娜 39 份结论所有权类风险与定版授权状态增量未入矩阵，L0 冻结与 L1/L2 分级不变、运行时验证仍为零、R-070 6/7 未满足；计数指针当时 629 条目/109/0/17/链接 2842/0、R-072 结构未关闭，时点行未 append）。依据 [DRIVER_MATRIX_DRIFT_RECHECK_2026-12-25.md](docs/hardware/DRIVER_MATRIX_DRIFT_RECHECK_2026-12-25.md)（`e8e32f39…04bc704a`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 主线迁移路线漂移复核批量记账（append-only）

- 主线迁移路线漂移复核完成（只报不改：`MAINLINE_MIGRATION_ROADMAP.md` 507 行 `a782425a…e8275` 包内逐字节一致、尾节停在今晨 V23 回填，正文 12-24 §0–§8 与追加节引用须带时点；尾节 B 集/签名/探针/UKI v3 口径已滞后不得再引，正文 PMIC/相机/显示/触控/WiFi/SMMU 行已被样本/静态实证或转达修正方向取代，均为样本/静态级；尾节后伊蕾娜 39 份结论、上游化/postmarketOS/mobile-nixos/firmware/Mesa 与所有权类风险增量未入路线图，双轨/门禁/L0 冻结不变、M0 未关闭、运行时验证仍为零、R-070 6/7 未满足；计数指针当时 630 条目/109/0/17/链接 2847/0、R-072 结构未关闭，时点行未 append）。依据 [MAINLINE_MIGRATION_DRIFT_RECHECK_2026-12-25.md](docs/kernel/MAINLINE_MIGRATION_DRIFT_RECHECK_2026-12-25.md)（`18942700…43b2c`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 项目状态看板漂移复核批量记账（append-only）

- 项目状态看板漂移复核完成（只报不改：五看板与研究包当时 631 条目内副本逐字节一致、看板内链接 1287/0、docs 双索引并集覆盖；文首 12-24 里程碑/任务表已被尾节取代、引用须带时点、旧 FD/img 哈希不得当授权载荷；尾节三门与现行一致，计数指针滞后一批、631 指针仅在双索引、R-072 结构未关闭，重复长行组数 19/37/11 只报不删；三门/L0/L1/L2 分级/M2–M5 未达成/运行时零验证/R-070 6/7/恢复骨干未成立无漂移，时点指针行未 append）。依据 [PROJECT_STATUS_BOARD_DRIFT_RECHECK_2026-12-25.md](docs/audit/PROJECT_STATUS_BOARD_DRIFT_RECHECK_2026-12-25.md)（`810af7f6…d813`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 15 点阶段小结批量记账（append-only）

- 15 点阶段小结完成（14:30 后增量以登记漂移复核与回填为主：待拍板 13 项不变、风险/决策日志下午定版回填且所有权类风险只报未编号、各矩阵/路线图/看板漂移均为指针层滞后无实质漂移、V30 全绿；小结时点研究包 632 条目、回归 109/0/17、链接 2868/0；伊蕾娜三线结论未回）。依据 [SUMMARY_1500_2026-12-25.md](docs/SUMMARY_1500_2026-12-25.md)（`e85f18b2…0cc16`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 证据索引漂移复核批量记账（append-only）

- 证据索引漂移复核完成（只报不改：`EVIDENCE_INDEX.md` 1719 行 `f71c214a…cc3be` 与研究包当时 633 条目内副本逐字节一致、索引内链接 151/0、尾部指针 633 与 RESEARCH_INDEX 一致；docs 双索引并集覆盖、勿称每份 docs 均入 EVIDENCE，伊蕾娜 40 份结论转达未本地复核；根文档现行哈希登记不齐不得称现行哈希全集，文首 12-24 口径已被尾节取代引用须带时点，重复长行只报不删；三门/分级/运行时零验证/R-070 6/7/恢复骨干未成立无漂移，R-072 结构未关闭）。依据 [EVIDENCE_INDEX_DRIFT_RECHECK_2026-12-25.md](docs/audit/EVIDENCE_INDEX_DRIFT_RECHECK_2026-12-25.md)（`75f56278…37db`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 研究索引漂移复核批量记账（append-only）

- 研究索引漂移复核完成（只报不改：`RESEARCH_INDEX.md` 1898 行 `ab2e58e5…0552` 与研究包当时 634 条目内副本逐字节一致、索引内链接 532/0、尾部指针 634 与 EVIDENCE_INDEX 一致；docs 双索引并集覆盖、勿称每份 docs 均入 EVIDENCE，伊蕾娜 40 份结论转达未本地复核；根文档现行哈希登记不齐不得称现行哈希全集，文首 12-24 口径已被尾节取代引用须带时点，重复存量只报不删；三门/分级/运行时零验证/R-070 6/7/恢复骨干未成立无漂移，R-072 结构未关闭）。依据 [RESEARCH_INDEX_DRIFT_RECHECK_2026-12-25.md](docs/audit/RESEARCH_INDEX_DRIFT_RECHECK_2026-12-25.md)（`60d0390a…db67`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 变更日志漂移复核批量记账（append-only）

- 变更日志漂移复核完成（只报不改：`CHANGELOG.md` 703 行 `b5396e19…c140e` 与研究包当时 635 条目内副本逐字节一致、日志内链接 138/0、尾条与上批记账一致；本日志不载现行计数、计数以双索引指针为准，旧包名 21 处为历史登记，无日期标题/重复标题/重复长行只报不删；历史口径已被尾部定版条目取代引用须带时点，docs 链接非全量索引、伊蕾娜 40 份结论转达未本地复核；三门/分级/运行时零验证/R-070 6/7/恢复骨干未成立无漂移，R-072 结构未关闭）。依据 [CHANGELOG_DRIFT_RECHECK_2026-12-25.md](docs/audit/CHANGELOG_DRIFT_RECHECK_2026-12-25.md)（`bfc3b07f…0faf5`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 任务板漂移复核批量记账（append-only）

- 任务板漂移复核完成（只报不改：`TASK_BOARD.md` 1341 行 `746e3fc6…42281` 与研究包当时 636 条目内副本逐字节一致、板内链接 218/0、尾节与上批记账一致；本板不载现行计数、计数以双索引指针为准，重复节标题/重复长行只报不删，「风险登记至少 72 条」为 12-24 历史口径、现行唯一编号 22 个不得称登记 72 条；历史口径已被尾节定版取代引用须带时点，docs 链接非全量索引、伊蕾娜 40 份结论转达未本地复核；三门/分级/运行时零验证/R-070 6/7/恢复骨干未成立无漂移，R-072 结构未关闭）。依据 [TASK_BOARD_DRIFT_RECHECK_2026-12-25.md](docs/audit/TASK_BOARD_DRIFT_RECHECK_2026-12-25.md)（`1d186a20…8b548e`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 项目状态漂移复核批量记账（append-only）

- 项目状态漂移复核完成（只报不改：`PROJECT_STATUS.md` 1324 行 `0f16c2d1…588b1` 与研究包当时 637 条目内副本逐字节一致、文件内链接 268/0、尾节与上批记账一致；本文件不载现行计数、计数以双索引指针为准，重复节标题/重复长行只报不删且风险计数历史口径已更正，历史口径已被尾节定版取代引用须带时点、旧哈希不得当授权载荷、docs 链接非全量索引、伊蕾娜 40 份结论转达未本地复核；三门/分级/运行时零验证/R-070 6/7/恢复骨干未成立无漂移，R-072 结构未关闭）。依据 [PROJECT_STATUS_DRIFT_RECHECK_2026-12-25.md](docs/audit/PROJECT_STATUS_DRIFT_RECHECK_2026-12-25.md)（`ee63c35b…1ee69`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V31 轻量复核批量记账（append-only）

- 一致性 V31 轻量复核完成（只报不改：证据哈希 60/0/1、回归 109/0/17、链接 2898/0、研究包当时 638 条目双索引指针一致、五看板包内逐字节一致；docs 380/380 在包内且入 RESEARCH_INDEX、EVIDENCE 命中 210/380 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4；R-072 结构未关闭）。依据 [CONSISTENCY_V31_2026-12-25.md](docs/audit/CONSISTENCY_V31_2026-12-25.md)（`a77e1113…a933`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 15 点半阶段小结批量记账（append-only）

- 15 点半阶段小结完成（15 点后证据/研究双索引与变更日志/任务板/项目状态漂移复核均为本体一致、历史口径已被尾节取代、重复存量只报不删，一致性 V31 全绿；小结时点研究包 639 条目、回归 109/0/17、链接 2904/0，伊蕾娜三线结论未回；三门/分级/M2–M5 未达成/运行时零验证/R-070 6/7/恢复骨干未成立/待拍板 13 项无漂移，R-072 结构未关闭）。依据 [SUMMARY_1530_2026-12-25.md](docs/SUMMARY_1530_2026-12-25.md)（`9d53acac…9e71`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 待拍板清单复核更新批量记账（append-only）

- 待拍板清单复核更新完成（14:27 后无新增拍板，A–E 共 13 项与推荐不变，无一项被实施/接线/发送/注册；研究包指针更新为当时 640 条目，回归 109/0/17、链接 2909/0，V31 全绿；其间增量均为登记/复核层不新增即时拍板项，伊蕾娜 40 份结论转达未本地复核、MPP/WLED/charger 三线未回，所有权类风险只报未编号；三门/NO-GO 不变）。依据 [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md)（`9af81ee9…516f`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 风险登记复核更新批量记账（append-only）

- 风险登记复核更新完成（上轮建议已落地：`RISK_REGISTER.md` 523→599 行 `5bca20ed…ed27` 与研究包当时 640 条目内副本逐字节一致、登记内链接 113/0，编号至 R-072 唯一编号 22 个不得称登记 72 条；尾部口径已现行化、14:27 后无新增拍板待拍板 13 项不变，R-064..R-072 九条无一整体关闭、R-072 仅指针层推进结构未关闭，所有权类风险只报未编号、伊蕾娜 40 份结论转达未本地复核三线未回，口令/备用私钥单副本与 builder 上传面待拍板；三门/NO-GO 不变）。依据 [RISK_REGISTER_RECHECK_2026-12-25.md](docs/risk/RISK_REGISTER_RECHECK_2026-12-25.md)（`1bfafe76…5f37`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 16 点阶段小结批量记账（append-only）

- 16 点阶段小结完成（15 点半后待拍板清单复核 13 项不变无一项实施与风险登记复核尾部口径现行化、R-064..R-072 九条无一整体关闭、所有权类只报未编号；小结时点研究包 640 条目、回归 109/0/17、链接 2921/0，伊蕾娜三线结论未回；三门/分级/M2–M5 未达成/运行时零验证/R-070 6/7/恢复骨干未成立/待拍板 13 项无漂移，R-072 结构未关闭）。依据 [SUMMARY_1600_2026-12-25.md](docs/SUMMARY_1600_2026-12-25.md)（`b5925623…b5d8`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 MPP/AMUX、WLED、charger/FG 三结论批量记账（append-only）

- 伊蕾娜三结论落盘完成（她已核对 640 条目版为基准，结论 39→42 份、汇总 260→297 行；MPP 近代无节点替代 ADC AMUX 经 SDAM、onyx 不预留，WLED 停 PM8150L/AMOLED 走 DDIC 默认不 bring-up，charger/FG 无 SPMI 直驱走 pmic-glink+battmgr/ADSP、90W 非目标先 PD 风险在状态机所有权；本地口径修正与分级不变，均为转达未本地复核原文，16 点小结上批已记账不重复；新三线 USB Type-C/PD、TSENS、DDR devfreq/bwmon 已在跑）。依据 [ELAINA_MPP_AMUX_2026-12-25.md](docs/ELAINA_MPP_AMUX_2026-12-25.md)（`b75dde10…fd4c`）、[ELAINA_WLED_2026-12-25.md](docs/ELAINA_WLED_2026-12-25.md)（`6226b4b0…a2c4`）、[ELAINA_CHARGER_FG_2026-12-25.md](docs/ELAINA_CHARGER_FG_2026-12-25.md)（`2f0afc4f…37d6`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`0963d8c4…25f`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V32 轻量复核批量记账（append-only）

- 一致性 V32 轻量复核完成（只报不改：证据哈希 60/0/1、回归 109/0/17、链接 2946/0，研究包当时 644 条目双索引指针一致、五看板包内逐字节一致；docs 386/386 在包内且入 RESEARCH_INDEX、EVIDENCE 命中 216/386 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，伊蕾娜 42 份结论转达未本地复核，R-072 结构未关闭）。依据 [CONSISTENCY_V32_2026-12-25.md](docs/audit/CONSISTENCY_V32_2026-12-25.md)（`db752031…3def`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 TSENS、USB Type-C/PD 两结论批量记账（append-only）

- 伊蕾娜两结论落盘完成（她已核对 644 条目版为基准，结论 42→44 份、汇总 297→333 行；TSENS qcom-tsens 成熟/v2 fallback/自校准、DCVS 闭环在 LMH+EPSS Linux 只留 critical、onyx critical-only 不抄下游降频表，USB Type-C/PD 非 AP tcpm 直驱走 PMIC GLINK+ucsi_glink+altmode+battmgr、PD 状态机在固件/aDSP、ishtar 他机先例、suspend 插拔 dwc3 reset 坑 freezable wq 合入未确认、onyx 顺序固件可见→UCSI→peripheral→保守 PD sink→OTG；本地口径对照与分级不变，均为转达未本地复核原文；DDR devfreq/bwmon 在跑，perf PMU/CoreSight、CPU 拓扑与能效模型两线已补维持三线并行）。依据 [ELAINA_TSENS_2026-12-25.md](docs/ELAINA_TSENS_2026-12-25.md)（`abb7d983…6036`）、[ELAINA_USB_TYPEC_PD_2026-12-25.md](docs/ELAINA_USB_TYPEC_PD_2026-12-25.md)（`96339053…34ee`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`9390790b…4412`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 DDR devfreq/bwmon 结论批量记账（append-only）

- 伊蕾娜 DDR 结论落盘完成（结论 44→45 份、汇总 333→368 行；主线无 DDR 控制器/PHY 驱动与经典 devfreq 设备、XBL 初始化 interconnect→RPMh BCM 投票定频，CPU OPP `opp-peak-kBps` 静态聚合与 icc-bwmon 动态投票两路径、下游 memlat/bw_hwmon 数值勿搬，投票不回落/sdm845 fallback 封顶/bwmon 缺席 INT_MAX 满速三坑，SM8735 需数据不需新驱动、门槛在 EL1 接受度与 HyperOS 所有权划分；本地 qnoc-tuna/qcom-dcvs 样本级在册、拓扑/OPP/bwmon/LLCC 表未采集、所有权未定版、suspend 默认禁用不变，均为转达未本地复核原文；perf PMU/CoreSight、CPU 拓扑与能效模型、DSI PHY/MDSS/DPU 三线并行）。依据 [ELAINA_DDR_DEVFREQ_BWMON_2026-12-25.md](docs/ELAINA_DDR_DEVFREQ_BWMON_2026-12-25.md)（`ff962a15…b228`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`d8d40334…d8a`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 CPU 拓扑与能效模型结论批量记账（append-only）

- 伊蕾娜 CPU 拓扑结论落盘完成（她已核对 645 条目版为基准，结论 45→46 份、汇总 368→401 行；框架成熟数值是难点、capacity 归一 1024 全有全无，厂商初始值不可信/SM8550 误派与功率计修正/SM8650 基准推翻，SM8735 推断无小核四档、域划分先于数值勿抄相邻表、公开数值查不到；本地 cpu-map/四域/capacity 样本级在册、样本值近拉平只作锚点、coeff 未登记，均为转达未本地复核原文；已补 thermal cooling 一线，与 perf PMU/CoreSight、DSI PHY/MDSS/DPU 维持三线并行）。依据 [ELAINA_CPU_TOPOLOGY_EM_2026-12-25.md](docs/ELAINA_CPU_TOPOLOGY_EM_2026-12-25.md)（`bddb2c99…59a`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`df5c4020…30e`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 DSI PHY/MDSS/DPU、perf PMU/CoreSight 两结论批量记账（append-only）

- 伊蕾娜两结论落盘完成（DSI 线核对 647 条目版、perf 线核对 648 条目版为基准，结论 46→48 份、汇总 401→465 行；DSI 同 drm/msm 框架但 8750 PHY 与 8650 quite different 不能只改 compatible、PLL/digital top 黑屏坑、零售验证薄弱 catalog 合入≠点亮、DSC/TE 修复须在基线、onyx 先固定 60/120+GOP 保底，perf CPU PMU 通用 armv8-pmuv3/DTS 只中断、私有事件表查不到 SPE 勿预设、L2/LLCC 无专用 PMU、CoreSight 缺 DTS 拓扑与电源域、onyx PMU 先行 CoreSight 后置默认不描述；本地面板已闭合按 DSC 核实/GOP 未知显示不作探针判据、ARM_PMUV3 在册节点未验/vendor llcc_pmu 样本级、CORESIGHT 未启用不盲 probe，均为转达未本地复核原文；Adreno GMU/GPU devfreq、thermal cooling、USB PHY 三线并行）。依据 [ELAINA_DSI_MDSS_DPU_2026-12-25.md](docs/ELAINA_DSI_MDSS_DPU_2026-12-25.md)（`563669c7…51a`）、[ELAINA_PERF_PMU_CORESIGHT_2026-12-25.md](docs/ELAINA_PERF_PMU_CORESIGHT_2026-12-25.md)（`57c0718e…fe67`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`bd1bc56d…a79`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V33 轻量复核与伊蕾娜 thermal cooling 结论批量记账（append-only）

- 一致性 V33 轻量复核完成（只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3002/0，研究包当时 651 条目双索引指针一致、五看板包内逐字节一致；docs 393/393 在包内且入 RESEARCH_INDEX、EVIDENCE 命中 223/393 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭）；伊蕾娜 thermal cooling 结论落盘完成（她已核对 651 条目版为基准，结论 48→49 份、汇总 465→501 行；CPU 交 LMH 硬件闭环/GPU 交 Linux devfreq cooling/其余 hot/critical、8650 删 CPU passive 与 GPU trip 上调数值不抄，cpufreq cooling 框架在但 mainline DTSI CPU 未声明/GPU 唯一 Linux 限频对象/GMU 不管温/GPU 误压最低 OPP 先例，power_allocator 三代查不到使用/EM 不可信/sustainable_power 无来源 onyx 不上不抄 HyperOS 多级表，推断 CPU critical+LMH 与 GPU step_wise、skin 策略无人管需单独测；本地 vendor 骨架 64 zone/87 maps 样本级在册与 mainline 不同层、L0 不改 trip、框架 config 在册、skin 在 dtbo 丢 overlay fail-closed 未立项，均为转达未本地复核原文；UFS PHY/host、USB PHY、Adreno GMU/GPU devfreq 三线并行）。依据 [CONSISTENCY_V33_2026-12-25.md](docs/audit/CONSISTENCY_V33_2026-12-25.md)（`72ef8444…1b9f0`）、[ELAINA_THERMAL_COOLING_2026-12-25.md](docs/ELAINA_THERMAL_COOLING_2026-12-25.md)（`dc4696e6…625`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`8700ca2a…20d`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 USB PHY（QMP/eUSB2/HS）结论批量记账（append-only）

- 伊蕾娜 USB PHY 结论落盘完成（结论 49→50 份、汇总 501→538 行；8550/8650 SNPS eUSB2+PMIC repeater+QMP、8750 M31 eUSB2+repeater+QMP v8，init/tuning/swing 表逐 SoC/PMIC 不可复制、probe 出链路≠模拟正确，现代 HS 非经典 D+/D- PHY、qusb2 不套 8550 后、枚举≠眼图裕量，warm reboot repeater 残留/OTG CM.Lx 时序/suspend 插拔 dwc3 reset/QMP suspend 时钟泄漏四坑，onyx 标称 USB2 规格不能证明无 QMP/DP 布线、SM8735 数据全查不到；本地 dtbo repeater 节点与 vendor SNPS 模块名样本级在册指向 SNPS 形态、表数值未采集、L0 PHY 供应商缺口已登记、`repeater.ko`≠dtbo repeater 驱动、探针 RAM-only 与 suspend 默认禁用下四坑未实施未验、PMIC 实例/EL1/QMP 布线未判明，均为转达未本地复核原文；音频 codec WCD/WSA、Adreno GMU/GPU devfreq、UFS PHY/host 三线并行）。依据 [ELAINA_USB_PHY_2026-12-25.md](docs/ELAINA_USB_PHY_2026-12-25.md)（`b91168cb…fe8a`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`e1665656…255`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 Adreno GMU/GPU devfreq 结论批量记账（append-only）

- 伊蕾娜 Adreno GMU 结论落盘完成（结论 50→51 份、汇总 538→578 行；三代共 drm/msm 框架 a6xx GMU 被 a7xx/a8xx 复用、GMU 管 GX 电源/频率电压/DDR 带宽/空闲塌陷 Linux 走 HFI/OOB、A830 合入版本未核，SQE/GMU/AQE/zap 分开 zap 走 MDT+PAS+保留内存每 boot 一次，A830 14 OPP 与 sync_state 前 clamp 致 ACD 减半坑 disable_acd 绕过，A825 门槛在 catalog/OPP/ACD/固件命名/zap PAS/Gunyah 放行且 zap/PAS 权限最大风险、SM8735 数据查不到 Mesa A825 ≠ 内核支持；本地 vendor kgsl 闭包 88 件与 mainline 不同层、仅 gen80600_gmu.bin 一名在表无 sqe/aqe/zap 名、zap 保留区无 firmware-name、SQE/AQE 形态未知、OPP 数值未采集 A830 不套、Mesa 草案未接线 M0 待拍板、保守 OPP/disable_acd/关 IFPC 未实施未定版、GPU 硬件渲染 L0 OUT 不变，均为转达未本地复核原文；已补 WiFi ath12k/WCN 一线，与 UFS PHY/host、音频 codec WCD/WSA 维持三线并行）。依据 [ELAINA_ADRENO_GMU_DEVFREQ_2026-12-25.md](docs/ELAINA_ADRENO_GMU_DEVFREQ_2026-12-25.md)（`c09fce4b…2889`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`d41da960…103f`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜音频 codec WCD/WSA、WiFi ath12k/WCN 两结论批量记账（append-only）

- 伊蕾娜两结论落盘完成（音频线核对 653 条目版、WiFi 线核对 654 条目版为基准，结论 51→53 份、汇总 578→663 行；音频框架成熟零售卡板级型号/port/topology/校准、扬声器保护能出声≠有保护先低音量限增益、onyx 不预设 WCD9395+WSA8845 且 ACDB≠.tplg，WiFi 7850+ath12k 先例与 7880 不支持、board 匹配丢 5GHz/SAR 无 mainline 通道可能超认证功率、s2idle 断电无 WoWLAN；本地口径修正：onyx 音频拓扑已定版 WCD9378+2×AW882xx+2×SIA91xx、WSA 节点 disabled 疑超集不得认定有 WSA、WCD9378 主线仅 SDCA，WiFi 已定 WCN7750+icnss2/PCIe disabled、786x 推断不采信、闭包基线 75 件固件五件未决 R-070 未满足，H-PD-2 BLOCKED/音频 L2 OUT/WiFi L1 预备/suspend 默认禁用不变，均为转达未本地复核原文；蓝牙 hci_qca/WCN、触控、UFS PHY/host 三线并行）。依据 [ELAINA_AUDIO_CODEC_WCD_WSA_2026-12-25.md](docs/ELAINA_AUDIO_CODEC_WCD_WSA_2026-12-25.md)（`9f154677…a2ef`）、[ELAINA_WIFI_ATH12K_WCN_2026-12-25.md](docs/ELAINA_WIFI_ATH12K_WCN_2026-12-25.md)（`7cc2ccc8…f781`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`7307e567…393`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 UFS PHY/host 结论批量记账（append-only）

- 伊蕾娜 UFS PHY/host 结论落盘完成（结论 53→54 份、汇总 663→710 行；8550/8650/8750 qmp-ufs 表+ufs-qcom host+core/ICE 框架成熟，8750 新寄存器布局表非改 compatible、Pad 3 DTS 未合入，QMP 表静态序列逐 SoC（Rate B 破坏 Gear5 Rate A、缺 PLL_CNTL 决定启动、错表 timeout），8550 legacy 无 MCQ/8750 未默认启用、ICE 端到端有先例 HWKM 6.16 TZ 不可用有 SCM 限，无 PHY retention suspend 全下电全 reinit，onyx 保守 Gear legacy 先行、ICE 三阶段不复用 HyperOS 密钥、SM8735 数据全查不到；本地 L0 vendor 闭包含 ufs_qcom+phy-qcom-ufs+qmp-v4-niobe、ufshc 靠 dtbo 启用、qcom_ice 样本在册运行时零验证，表数值/Gear/Rate/MCQ 未采集不得抄相邻代、PL-05 FBE 未实测、suspend 默认禁用、UFS L0 IN 不变，均为转达未本地复核原文；相机 CAMSS、蓝牙 hci_qca/WCN、触控三线并行）。依据 [ELAINA_UFS_PHY_HOST_2026-12-25.md](docs/ELAINA_UFS_PHY_HOST_2026-12-25.md)（`70e12407…abf1`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`8bf1c1e2…cfcf`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜蓝牙 hci_qca/WCN、触控两结论批量记账（append-only）

- 伊蕾娜两结论落盘完成（蓝牙线核对 655 条目版、触控线核对 657 条目版为基准，结论 54→56 份、汇总 710→837 行；蓝牙 7850 UART hci_qca H4 IBS 先例与 btmgmt 设地址、786x 推断与 brh 固件、IBS 残留快速上电 crash 与 8 Mbps 静默回落、coex 无 mainline 通道 2.4 GHz 满载 A2DP 断续、LHDC ADSP offload 无通道，触控零售先例薄、Berlin/NT36xxx 两家、no-flash SRAM 下载须原厂提取、先确认 IC/总线/flash 与先恢复后双击；本地口径修正：蓝牙已定 WCN7750/786x 不采信/orn*10 已闭 hmt*20 禁用/btqca 草案未进主候选/load_uA 0+TODO，触控已定 NT38771 SPI+THP/SE4 GPI-only/主线无 NT38771 与 THP/双供选名只看 GPIO27 电平一采即定/93 件闭包运行时零验证，H-PD-2 BLOCKED/音频 L2 OUT/触控 L0 OUT L1 预备/suspend 默认禁用不变，均为转达未本地复核原文；GNSS/定位、相机 CAMSS、modem IPA 三线并行）。依据 [ELAINA_BLUETOOTH_HCI_QCA_WCN_2026-12-25.md](docs/ELAINA_BLUETOOTH_HCI_QCA_WCN_2026-12-25.md)（`8762e81c…7356`）、[ELAINA_TOUCH_2026-12-25.md](docs/ELAINA_TOUCH_2026-12-25.md)（`53ffd1c4…12ef`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`a951b7f3…b9e9`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 modem IPA 数据面结论批量记账（append-only）

- 伊蕾娜 modem IPA 结论落盘完成（她已核对 658 条目版为基准，结论 56→57 份、汇总 837→894 行；8550 IPA v5.5、8650 fallback+QRD DTS 细化此前「8650 以后未上游」口径仍非零售整链，8750 节点/零售查不到、ishtar 无 modem/IPA，MHI 外置 SDX 错位、内置走 remoteproc/rmnet、QRTR≠WDS≠IPA 分层故障，GSI loader 错则 rmnet_ipa0 不出、守护进程缺一不全、先单卡单 APN 数据≠电话，IPA resume TX 停滞、s2idle 唤醒仍 RFC；本地对照：闭包 77 件/MODEM-FW 530 文件在册供给≠可打包，config 未设，pin 内仅 pd-mapper 缺、rmtfs 命中 0 不构成引入授权、NV 写面须先定版、只读枚举六门不变，X75 转达推断本地未证实不得套配置，B 集五分区已加密上云回读一致不得称未备份、口令待抄存，基带 L0/L1 OUT/移动数据后置/语音排除/suspend 默认禁用不变，均为转达未本地复核原文；NFC、相机 CAMSS、GNSS/定位三线并行）。依据 [ELAINA_MODEM_IPA_2026-12-25.md](docs/ELAINA_MODEM_IPA_2026-12-25.md)（`52a1bc9d…bf68`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`4a5ff2c8…55d7`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V34 轻量复核与伊蕾娜 GNSS/定位 LOC 结论批量记账（append-only）

- 一致性 V34 轻量复核完成（只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3088/0，研究包当时 661 条目双索引指针一致、五看板包内逐字节一致；docs 403/404 在包内且入 RESEARCH_INDEX、EVIDENCE 命中 233/404 双索引并集覆盖，差 1 份为并发 GNSS，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭）；伊蕾娜 GNSS/定位 LOC 结论落盘完成（她已核对 660 条目版为基准，结论 57→58 份、汇总 894→956 行；GNSS 在 modem 固件 AP 无内核驱动、MPSS→QRTR→QMI LOC→libqmi→MM→GeoClue、LOC 不依赖 IPA standalone 可先于数据面，8550/8650/8750 零售/参考实测查不到先例不得推断 SM8735，整机双频 L1+L5 无气压计只作待核线索、XTRA/SUPL 竞态与 Start 成功无 NMEA、默认链 QRTR LOC→MM→GeoClue2；本地 MM/libqmi 在 pin 求值级、geoclue2 接线未核、config 未设通路未裁决六门未满足、LOC 不绕过 PAS/守护进程/NV 门禁不提前立项、rmtfs 命中 0 pd-mapper 不在 pin、suspend 默认禁用、基带 L0/L1 OUT 不变，均为转达未本地复核原文；指纹、相机 CAMSS、NFC 三线并行）。依据 [CONSISTENCY_V34_2026-12-25.md](docs/audit/CONSISTENCY_V34_2026-12-25.md)（`f51d2deb…9274`）、[ELAINA_GNSS_LOC_2026-12-25.md](docs/ELAINA_GNSS_LOC_2026-12-25.md)（`ebcc9ed0…a69ed`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`751959b6…f68f`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜相机 CAMSS 结论批量记账（append-only）

- 伊蕾娜相机 CAMSS 结论落盘完成（她已核对 661 条目版为基准，结论 58→59 份、汇总 956→1008 行；8550 CAMSS Gen2 stable、8650 match+v3/TPG、8750 官方 v8 与 Y700 Gen4 v2 两路线并行合入/零售验收未确认，IFE/OPE/ICP 全 2026 RFC、ICP 缺 YAML/uAPI、CAMX CHI 专有，onyx 推断 RDI Bayer+libcamera Soft ISP、sensor 第一关，SM8735 代际/CCI/供电/OIS/EEPROM/ICP PAS 查不到；本地口径修正：样本登记 IMX882/OV08F/OV20B40 双供以本地为准、转达 LYT-600 未证实不得立项、超广不得称未确认，三颗无主线驱动、`ov08x40`≠OV08F，闭包 67 件、ICP 固件供给≠可加载，RAW 后置/可用相机排除/L0/L1 OUT 不变，均为转达未本地复核原文；震动马达、NFC、指纹三线并行）。依据 [ELAINA_CAMERA_CAMSS_2026-12-25.md](docs/ELAINA_CAMERA_CAMSS_2026-12-25.md)（`ee9c3054…f40`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`5ae131a0…e71`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜指纹结论批量记账（append-only）

- 伊蕾娜指纹结论落盘完成（回传未注明基准版，结论 59→60 份、汇总 1008→1060 行；8550/8650/8750 主线屏下光学可用先例查不到、阻塞在 QSEE 独占/无 QSEECOM 用户态 TA ABI/无生物识别子系统，onyx 光学非超声、厂商型号公开查不到、PixelOS DTS 入口本地未核，采集/模板/匹配全在 QTEE 签名 TA、qcomtee 与旧 TA 不兼容、OP-TEE 不替代，社区树外光学全零/FP5 Broken/6T 不可用，独立子项目短期不可；本地口径修正：样本供给面已收窄为 Goodix FOD + jiiov 双 HAL、与 dtbo 单供声明关系未裁决、本机装配未知、不得称供应商完全未知也不得认定本机 Goodix，`mi_fp` 闭包 5 件在册、无传感器固件供给件、排除不立项不变，均为转达未本地复核原文；视频 Iris、NFC、震动三线并行）。依据 [ELAINA_FINGERPRINT_2026-12-25.md](docs/ELAINA_FINGERPRINT_2026-12-25.md)（`eccd6ebd…2ced`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`978957fa…367a`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 NFC 结论批量记账（append-only）

- 伊蕾娜 NFC 结论落盘完成（她已核对 663 条目版为基准，结论 60→61 份、汇总 1060→1117 行；料号是前提、ishtar ST54K/F7 Pro SN220T 不能推 onyx，mainline nxp-nci/st-nci 家族在但 SN2xx/ST54 无 binding 走厂商 HAL、8550 后零售主线先例查不到，第一目标读卡 NDEF/LLCP、支付/eSE/HCE 不可达，PN5xx 签名固件私有再分发查不到；本地口径修正：双栈并存装配未知、ST21NFC 字符设备与 `qcom,sn-nci` 节点不匹配绑不上、stock 未开 NFC_NCI、qsn*.bin 18 件选份未知、neard 有件不可用通路二选一未立项、NFC 单独立项后置 L0 OUT 不变，均为转达未本地复核原文；传感器 SSC、震动、视频 Iris 三线并行）。依据 [ELAINA_NFC_2026-12-25.md](docs/ELAINA_NFC_2026-12-25.md)（`53830ec8…a7a`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`d267681c…985`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜震动马达结论批量记账（append-only）

- 伊蕾娜震动马达结论落盘完成（她已核对 664 条目版为基准，结论 61→62 份、汇总 1117→1172 行；8550/8650/8750 中仅 8750 PMIH0108 HAP530_HV 有 qcom-spmi-haptics binding、binding 已主线驱动 v7 RESEND 未合 DTS v2 撤下非开箱可用，8550 后零售 mainline/pmOS 震动实测查不到，onyx 0809 X 轴线性公开参数/IC 查不到通用参数不套、小米 PMIH 与 AW8697/AW86927 两路线并存，PMIH0108 DIRECT_PLAY/FIFO 无 brake API、period/vmax 须实测过压风险 MTP 量级不套，先确认驱动形态 FF 先 memless 再 FIFO/RTP；本地口径修正：AW8697/SIH6887 双供二选一同总线同 reset/IRQ 加 PMIC/SWR 四件与 LDO 节点、装配与实际通路判别未知不得称 IC 完全未知、NV 来源与升压编码未知、AW86927≠AW8697 不得混同、震动不进 L0 维持 L2/后置不变，均为转达未本地复核原文；PCIe、视频 Iris、传感器 SSC 三线并行）。依据 [ELAINA_HAPTICS_2026-12-25.md](docs/ELAINA_HAPTICS_2026-12-25.md)（`59c67475…d724`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`0d06b234…eda0`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V35 轻量复核与伊蕾娜视频 Iris 深查、传感器 SSC 两结论批量记账（append-only）

- 一致性 V35 轻量复核完成（只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3144/0，研究包当时 667 条目双索引指针一致、五看板包内逐字节一致；docs 409/409 在包内且入 RESEARCH_INDEX、EVIDENCE 命中 239/409 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭）；伊蕾娜视频 Iris 深查、传感器 SSC 两结论落盘完成（均已核对 667 条目版为基准，结论 62→64 份、汇总 1172→1252 行；Iris 三代主线 VPU3x HFI Gen2 解四编二、代际 VPU30/33/35 与驱动/data 版本、零售默认 disabled 签名固件齐才启用通用文件≠TZ 接受、用户态成熟度与 EL1 PAS/EL2 不可用、SM8735 代际/pipe/固件/PAS 查不到不预选，SSC 非 AP 直连 sensor PD+hexagonrpcd/libssc/proxy 链、proxy 3.9 四类 gyro 无 D-Bus 默认关须显式启用、8550 sheng 实机而 8650/8750 手机查不到、推断无独立 SLPI onyx 预期四类、芯片/config/compatible 查不到；本地对照：iris 无 SM8735 资源、EVA/VPU 19 件只登记、R-070 未满足、视频未立项不进分级，stock 传感器链在册 config 64 件、pin 求值级、pd-mapper/fastrpc 不在 pin、H-PD-2 BLOCKED、传感器 L2 可预备 L0 OUT 不变，均为转达未本地复核原文；VoLTE/IMS、eSIM/UIM、PCIe 三线并行）。依据 [CONSISTENCY_V35_2026-12-25.md](docs/audit/CONSISTENCY_V35_2026-12-25.md)（`cc316701…b507`）、[ELAINA_VIDEO_IRIS_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_IRIS_DEEP_2026-12-25.md)（`410ad62f…2544`）、[ELAINA_SENSORS_SSC_2026-12-25.md](docs/ELAINA_SENSORS_SSC_2026-12-25.md)（`5e6ff20b…b5e8`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`3d77eae8…5df`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 PCIe 深查结论批量记账（append-only）

- 伊蕾娜 PCIe 深查结论落盘完成（她已核对 667 条目版为基准，结论 64→65 份、汇总 1252→1317 行；8550/8650 双 RC WiFi+NVMe、8750 单 pcie0 PHY Gen3x2/DTS x1 MTP WCN7850，共用 `qcom,pcie-sm8550` binding 8650/8750 fallback、PHY 表逐 SoC 不可抄，WCN7850 ath12k 有参考、786x PCI 查不到、7880 ath-next 无零售树外，上电顺序与 PERST/WAKE/CLKREQ/PMU 板级不可抄，SAR/coex 无通道扫描≠合规、suspend 断电冷恢复无 WoWLAN，`pcie-sm8735` compatible/PHY 表查不到；本地口径修正：WCN7750+icnss2 集成、PCIe disabled、ath12k 无条目、单 RC/7850 复用推断不采信不得称芯片未知，无 PCIe 上电面、等价风险在 WPSS/PAS 与固件选份、SAR 未采集、suspend 默认禁用、WoWLAN 未立项、L1 预备不变，均为转达未本地复核原文；panel/DDIC、VoLTE/IMS、eSIM/UIM 三线并行）。依据 [ELAINA_PCIE_DEEP_2026-12-25.md](docs/ELAINA_PCIE_DEEP_2026-12-25.md)（`26fc4308…e8a`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`b0fb8299…2f8`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V36 轻量复核与伊蕾娜 VoLTE/IMS 结论批量记账（append-only）

- 一致性 V36 轻量复核完成（只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3175/0，研究包当时 671 条目双索引指针一致、五看板包内逐字节一致；docs 413/414 在包内且入 RESEARCH_INDEX、EVIDENCE 命中 243/414 双索引并集覆盖，差 1 份为并发 VoLTE/IMS，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭）；伊蕾娜 VoLTE/IMS 结论落盘完成（她已核对 670 条目版为基准，结论 65→66 份、汇总 1317→1386 行；两条路 imsd 用户态 FP6 实测与 modem 内 81voltd/OpenIMSd、8550/8650/8750 VoLTE 实测查不到零售多 data-only、imsd 链 MM ims PDN+UIM AKA+P-CSCF+IPsec+PipeWire AMR 系 EVS/VoWiFi/VoNR 查不到需自打包、onyx 双 Nano/三网/双 VoLTE 与 mbn/EFS 本机绑定；本地语音/IMS/紧急呼叫排除不变、imsd 只登记远期候选不立项、pin 求值级、H-PD-2 BLOCKED 音频 L2 OUT、前置链全未证、不读身份信息不枚举 SIM、eSIM 待核对，均为转达未本地复核原文；SMMU 深查、eSIM/UIM、panel/DDIC 三线并行）。依据 [CONSISTENCY_V36_2026-12-25.md](docs/audit/CONSISTENCY_V36_2026-12-25.md)（`cf6f9b2d…dcf2`）、[ELAINA_VOLTE_IMS_2026-12-25.md](docs/ELAINA_VOLTE_IMS_2026-12-25.md)（`7c99c00f…d6e`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`34cac763…535`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 panel/DDIC 结论批量记账（append-only）

- 伊蕾娜 panel/DDIC 结论落盘完成（她已核对 671 条目版为基准，结论 66→67 份、汇总 1386→1464 行；无通用 panel 驱动、DDIC 按 compatible 独立 drm_panel 逐屏识别，NT37801/37810、R66451、NT37705 先例与零售靠 framebuffer，DSC slice/TE bug 在途、LTPO 现实为固定档+self idle、FOD/HBM 无通用 UAPI 且 DCS 逐屏私有，onyx 规格转达与 LTPO 1Hz 未证、先 60Hz 冷启动 DSC 推断，dtsi/DDIC/init/TE/slice 查不到；本地对照：面板 `mdss_dsi_o10u_42_02_0a_dsc_vid`/`panel_id=1` 已闭合按 DSC 核实、42 变体不硬编码，选供 ABL cmdline 决定找不到不回退，DDIC/strap/slice/TE/LTPO 未定版、先例不推断本机、onyx-v-oss/lmdpdg 未核未采用，L0 framebuffer IN/触控 OUT、L1 预备、显示不作探针判据不变，均为转达未本地复核原文；时钟深查、eSIM/UIM、SMMU 深查三线并行）。依据 [ELAINA_PANEL_DDIC_2026-12-25.md](docs/ELAINA_PANEL_DDIC_2026-12-25.md)（`6284781e…e81`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`e855952f…fb9`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 eSIM/UIM 结论批量记账（append-only）

- 伊蕾娜 eSIM/UIM 结论落盘完成（她已核对 671 条目版为基准，结论 67→68 份、汇总 1464→1526 行；lpac SGP.22/QMI QRTR 后端与 lpa-gtk、MM 有 Eid/SimType/EsimStatus/primary slot 但无 profile 管理且 lpac 绕 MM，MM Multi SIM 为 Single Standby 切换非 DSDS/DSDA、同代 lpac eUICC 实测查不到，onyx 双版本双 Nano 无 eSIM、双实体卡为转达推断验收目标原生 eSIM 非目标；本地对照：pin 内 MM/libqmi 求值级、lpac 在 pin 未核、不发 UIM 身份类请求 profile 写面未定版不接入，口径更新为转达已核查无 eSIM 本地未独立复核、先单卡单 APN 六门未满足、基带 L0/L1 OUT 移动数据后置不变，均为转达未本地复核原文；pinctrl 深查、SMMU 深查、时钟深查三线并行）。依据 [ELAINA_ESIM_UIM_2026-12-25.md](docs/ELAINA_ESIM_UIM_2026-12-25.md)（`a8417817…4e65`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`c446c422…54e`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V37 轻量复核与伊蕾娜时钟深查结论批量记账（append-only）

- 一致性 V37 轻量复核完成（只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3211/0，研究包当时 675 条目双索引指针一致、五看板包内逐字节一致；docs 417/418 在包内且入 RESEARCH_INDEX、EVIDENCE 命中 247/418 双索引并集覆盖，差 1 份为并发时钟深查，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭）；伊蕾娜时钟深查结论落盘完成（她已核对 674 条目版为基准，结论 68→69 份、汇总 1526→1592 行；三代 compatible 齐与 dispcc PLL 代际不同先判类型、corner 坑 required-opps/ACD peak/缺 LOW_SVS_D1/欠压、splash RCG park 与 clk_ignore_unused 掩盖 parking、下游 onyx-v-oss tuna 入口对应关系查不到与提取推断、SM8735 compatible/PLL/corner 查不到；本地 tuna 供应商样本级在册但 PLL 未判别 corner 未采集、不得套相邻代时钟表、clk_ignore_unused 未定版不改 v4、onyx-v-oss 未核未采用、L0 vendor 闭包不变，均为转达未本地复核原文；电源域/regulator 深查、SMMU 深查、pinctrl 深查三线并行）。依据 [CONSISTENCY_V37_2026-12-25.md](docs/audit/CONSISTENCY_V37_2026-12-25.md)（`719ba286…30bf`）、[ELAINA_CLOCK_DEEP_2026-12-25.md](docs/ELAINA_CLOCK_DEEP_2026-12-25.md)（`d3a0a839…f70`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`ca3ef97c…661`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 SMMU 深查结论批量记账（append-only）

- 伊蕾娜 SMMU 深查结论落盘完成（她已核对 675 条目版为基准，结论 69→70 份、汇总 1592→1666 行；8550/8650/8750 apps/Adreno 均 MMU-500 SMMUv2 写 SMMUv3 为错、compatible 三代齐 Adreno `qcom,adreno-smmu`，compute-cb 属性与 LLCC DTS 实例查不到靠 reg/session SID 编码，SID/LLCC 写错致 Iris TZ fatal 与 ISLAND1 suspend reset，llcc-qcom.c 三代 data 齐 slice 逐 SoC 表不可抄，Gunyah EL2+Linux EL1 stage1 CB 归 Linux stage2 归 Gunyah、`qcom,skip-init` 查不到，推断框架绑定可复用而 compatible/基址/SID/slice 须从 onyx-v-oss 提取、sm8735-smmu/llcc/dtsi 与 SID/slice 全表查不到；本地对照：草案 `qcom,sm8735-smmu-500` 同向未定版、原厂 GPU SMMU 样本级在册，compute-cb/SID/slice 未采集，suspend 默认禁用视频未立项不变，EL1 推断非实测探针未假设 EL2，onyx-v-oss 未核未采用提取非授权，均为转达未本地复核原文；中断深查、pinctrl 深查、电源域深查三线并行）。依据 [ELAINA_SMMU_DEEP_2026-12-25.md](docs/ELAINA_SMMU_DEEP_2026-12-25.md)（`939f963c…21d8`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`ba9c9c25…1201`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 pinctrl 深查结论批量记账（append-only）

- 伊蕾娜 pinctrl 深查结论落盘完成（她已核对 677 条目版为基准，结论 70→71 份、汇总 1666→1735 行；三代表 8550 v6.3/8650 v6.8（211 pin）/8750 v6.13（215+4，ranges 216）、LPASS 23 pin，功能表逐代变 egpio/gp_mn/i2c_pull bit13 与位定义，egpio 为 remote enable、`qcom,remote-owned` 提案未合入现行靠 `gpio-reserved-ranges`，reserved pin 碰触 XPU crash/hang 级先例，sleep state 写法，`sm8735-tlmm`/`tuna-tlmm` driver/binding 与 pinctrl-tuna dtsi、s2idle pin 实测查不到；本地对照：vendor `pinctrl-msm/tuna` 与 `pinctrl-spmi-gpio/mpp` 样本级在册但 pin 数/功能表/PDC/保留清单未采集、三代数值不套 SM8735，remote-owned 不得写进草案当已支持、远程所有权清单未采集留空未定版、GPIO27/46 个例不构成保留清单依据，suspend 默认禁用只登记不实施，onyx-v-oss 未核未采用、L0 vendor 闭包不变，均为转达未本地复核原文；DMA 深查、电源域深查、中断深查三线并行）。依据 [ELAINA_PINCTRL_DEEP_2026-12-25.md](docs/ELAINA_PINCTRL_DEEP_2026-12-25.md)（`61657d1f…216`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`10d63a43…fe`）。三门/NO-GO 不变，未碰设备。
## 2026-12-25 伊蕾娜电源域/regulator 深查结论批量记账（append-only）

- 伊蕾娜电源域/regulator 深查结论落盘完成（她已核对 677 条目版为基准，结论 71→72 份、汇总 1735→1812 行；rpmhpd 三代落地 8550 2022-11、8650 v6.7 GMXC、8750 v6.13 CX/MX/MMCX 与 GFX/GMXC/GX 分域，LCX/CSIPHY MXC 逐代差异；corner 三坑实证 sync_state clamp 使 8750 GPU ACD 减半 disable_acd 绕行、OPP power_on 误选 Retention、2026 stable 提案需核树；GDSC 标志 RETAIN_FF/MEM/PERIPH、PWRSTS_RET_ON、VOTABLE/POLL/HW_CTRL 逐项区分；板级 rail 走 RPMh VRM、SPMI 只管 AP 侧 PMIC 子外设，ARC/headroom/XOB 细节；onyx-v-oss pm7550/pmiv 目录线索、90W/22.5W 与 xm_power 相关，8750 PMIC 不等于 onyx；SM8735 corner/GDSC/SID/regulator 表与 tuna compatible 查不到，8750 fallback/Halliday command DB 不可套；本地对照：pmk8550 形态样本级已知，但 domain/corner/GDSC/SID/APID/regulator 表未采集、三代分域不套 SM8735，disable_acd 未定版不实施，suspend 默认禁用、快充 L0/L1 OUT、H-PD-2 BLOCKED 不变，onyx-v-oss 未核未采用、pm7550/pmiv 与 pmk8550 关系未判别，L0 vendor 闭包不变，均为转达未本地复核原文；interconnect/NoC 深查、中断深查、DMA 深查三线并行）。依据 [ELAINA_POWERDOMAIN_DEEP_2026-12-25.md](docs/ELAINA_POWERDOMAIN_DEEP_2026-12-25.md)（`11544e24…d8`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`59fe5c68…a5d0`）。三门/NO-GO 不变，未碰设备。


## 2026-12-25 伊蕾娜中断深查结论批量记账（append-only）

- 伊蕾娜中断深查结论落盘完成（她已核对 679 条目版为基准，结论 72→73 份、汇总 1812→1884 行；`arm,gic-v3`+ITS、qcom-pdc pass-through、TLMM summary/wake 三代框架齐，8650/8750 GIC 基址与 pdc-ranges 映射；PDC 8550 v3.0、8650/8750 v3.2，8650 147 ranges、8550/8750 ranges/wakeirq 查不到；MSI DeviceID/SID 与 swapped BDF/SID 坑、PME/AER 绕行；wake DT 写 pdc、PMIC latched、pmic_glink `IRQF_NO_SUSPEND`、PDC hibernation restore 系列；SM8735/tuna dtsi 数据、onyx DTB/dtbo、Gunyah 下 PDC/ITS 归属查不到；本地对照：SM8735 GIC/PDC/ranges/wakeirq 未采集、三代数值不套 SM8735，WCN7750+icnss2/PCIe disabled 故 MSI 只登记不套用，suspend 默认禁用、H-PD-2 BLOCKED 不变，wake/hibernation 只登记不实施，onyx-v-oss 未核未采用、EL1 推断非实测，L0 vendor 闭包不变，均为转达未本地复核原文；QUP I2C/SPI/UART 深查、DMA 深查、interconnect 深查三线并行）。依据 [ELAINA_IRQ_DEEP_2026-12-25.md](docs/ELAINA_IRQ_DEEP_2026-12-25.md)（`1a37fcfa…a8`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`9c1d8567…10`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 DMA 深查结论批量记账（append-only）

- 伊蕾娜 DMA 深查结论落盘完成（她已核对 680 条目版为基准，结论 73→74 份、汇总 1884→1962 行；GPI 驱动 `qcom,sm8x50-gpi-dma` fallback sm6350、ee_offset `0x10000`、SE 用 gpi_dma0/1+seid，SE 所有权由 TZ QUPAC 决定 DT 不能改、动态加载 SE firmware 合入查不到零售只能用 TZ 预配置，无 dmas 即 FIFO PIO、GPI channel 与 SE DMA 分开，三代 QUPAC SE 表/CDSP owner SE/owner 查询 API 与 sm8735/tuna dtsi、compatible、GPI IRQ/wrapper/SE 表查不到，onyx-v-oss 有 tuna/onyx/kera 目录线索；本地对照：NT38771 挂 QUPv3 SE4 SPI 且 SE4 为 GPI-only，FIFO 兜底须逐 SE 核 bAllowFifo、不得默认全 SE 可兜底，转达「SE 默认 FIFO」推断与 SE4 冲突不采信，eSE 占用 SE 未判明、本地仅 SE4/SE11 两样本点，onyx-v-oss 未核未采用，L0 vendor 闭包、触控 L0 OUT/L1 预备不变，均为转达未本地复核原文；remoteproc 深查、interconnect 深查、QUP 深查三线并行）。依据 [ELAINA_DMA_DEEP_2026-12-25.md](docs/ELAINA_DMA_DEEP_2026-12-25.md)（`47e5c2d8…ffa`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`64fc8635…e2b`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 interconnect/NoC 深查结论批量记账（append-only）

- 伊蕾娜 interconnect/NoC 深查结论落盘完成（她已核对 681 条目版为基准，结论 74→75 份、汇总 1962→2035 行；三代 RPMh NoC+BCM voter 共用 `icc-rpmh.c`/`bcm-voter.c`、6.19 起 dynamic node IDs，TAG_ALWAYS 进 sleep bucket、ACTIVE_ONLY 只投 active、WAKE/SLEEP 两套 TCS，sync_state boot floor/consumer 未齐零投票坑与 GPU TCU/crypto TAG_ALWAYS（v5 合入查不到），拓扑 8650 14 provider、8750 14 NoC/120 nodes 与 LLCC→EBI 路径，SM8735/tuna compatible/ID/links/BCM/LLCC slice 全表查不到，onyx-v-oss 提取与分步验为转达推断；本地对照：`qnoc-tuna`/`icc-rpmh` 样本级已知且在 L0 89 件闭包内，但 ID/links/BCM/slice/consumer 清单未采集、三代数值不套 SM8735，suspend 默认禁用、sleep 语义只登记不实施，TAG_ALWAYS/v5 未核不得写进草案，onyx-v-oss 未核未采用、提取非实施授权，L0 vendor 闭包不变，均为转达未本地复核原文；SCM 深查、QUP 深查、remoteproc 深查三线并行）。依据 [ELAINA_INTERCONNECT_DEEP_2026-12-25.md](docs/ELAINA_INTERCONNECT_DEEP_2026-12-25.md)（`4751ca0a…7018`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`1b45724d…eb74`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 QUP I2C/SPI/UART 深查结论批量记账（append-only）

- 伊蕾娜 QUP I2C/SPI/UART 深查结论落盘完成（她已核对 682 条目版为基准，结论 75→76 份、汇总 2035→2109 行；QUPv3 wrapper `qcom,geni-se-qup` 每 wrapper 8 SE 与 geni-se+i2c/spi/serial 驱动、SE firmware 定协议，SE 所有权由 TZ QUPAC policy 决定 DT 不能改归属、non-AP 访问 abort/TZ panic，FIFO 与 GPI/GSI DMA 分开 I2C 32B 切 DMA、ICC qup-core/config/memory 与 UART deep idle RX 坑、I2C13 bias-pull-up 2200，转达更正称代号 kera 非 tuna 与 kera 2 wrapper/16 SE、UART SE13/SE5 数值，onyx SE 表 overlay/Debug UART GPIO/QUPAC 表/ABL·Gunyah 归属查不到；本地口径优先：tuna 系供应商命名登记在册且 kera/sun 变体并存、关系未判别，不改 tuna 登记、不认定 kera 定版、kera 数值不套写 onyx，本地仅 SE4/SE11 两样本点 eSE 占用未判明，vendor `spi_msm_geni` 与主线 `spi-geni-qcom` 不同驱动不得混同，onyx-v-oss 未核未采用，L0 vendor 闭包、触控 L0 OUT/L1 预备不变，均为转达未本地复核原文；RPMh RSC/cmd-db 深查、remoteproc 深查、SCM 深查三线并行）。依据 [ELAINA_QUP_DEEP_2026-12-25.md](docs/ELAINA_QUP_DEEP_2026-12-25.md)（`1f61c489…661a`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`a352caaf…f75d`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 SCM/secure monitor 深查结论批量记账（append-only）

- 伊蕾娜 SCM/secure monitor 深查结论落盘完成（她已核对 683 条目版为基准，结论 76→77 份、汇总 2109→2196 行；SCM binding 三代 compatible 齐 + `qcom,scm` fallback，2026 generic PAS 与 SCM/PAS 分层、assign_mem VMID 转移与 8750 heap/CMA 先例、VMID32 扩展，secure IO MMIO allowlist 与 secure-boot/debug 受限，SM8735/tuna compatible、PAS ID/VMID/allowlist 查不到，转达称 auto-platform 为 sun、tuna 与 8735 对应查不到，推断 DT 顺序与逐个探 PAS、QSEECOM 单独验；本地对照：vendor `qcom-scm` 已在 L0 89 件闭包内且 alias 命中、形态样本级已知，但 SM8735 compatible/PAS ID/VMID/carveout/allowlist 未采集、三代数值不套，vendor `q6v5_pas` 与主线 generic PAS 不同实现不得混同，逐个探 PAS 未定版未授权真机探测、探针不依赖 PAS，tuna/kera/sun 本地并存关系未判别不改登记不认定代号定版，onyx-v-oss 未核未采用，dload 禁用、指纹排除、H-PD-2 BLOCKED、音频 L2 OUT、基带六门不变，均为转达未本地复核原文；cpuidle/AOSS 深查、remoteproc 深查、RPMh 深查三线并行）。依据 [ELAINA_SCM_DEEP_2026-12-25.md](docs/ELAINA_SCM_DEEP_2026-12-25.md)（`a4b12428…6c0`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`c4397a71…090`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 remoteproc 深查结论批量记账（append-only）

- 伊蕾娜 remoteproc 深查结论落盘完成（她已核对 684 条目版为基准，结论 77→78 份、汇总 2196→2274 行；PAS ID 通用表 ADSP 1/CDSP 18/MPSS 4、DTB co-firmware 36/37/38，三代差异在 memory-region/assign/power-domain/IOMMU stream/carveout，8550 DTB co-firmware 成熟、assign 写错 EINVAL；SMP2P entry 状态机、v2+irqchip-state、late-attach 系列；零售 ishtar ADSP+modem、Pad 3 ADSP attach/restart，8650/8750 CDSP/MPSS 整链查不到；SM8735 compatible/PAS ID/carveout/iommus/power-domain/Gunyah VM 配置查不到，推断顺序 ADSP→CDSP→MPSS；本地对照：vendor 加载链与固件名/dtb 段集样本级在册，但 PAS ID/carveout 等未采集、通用表数值不套写定版，UEFI 交接 ADSP 状态未知、不假设 attach 语义，基带六门、`rmtfs` 命中 0、H-PD-2 BLOCKED、音频 L2 OUT、R-070 未满足不变，推断只登记非实施授权，tuna/kera/sun 关系未判别，均为转达未本地复核原文；SMEM/IPCC/SMP2P 深查、RPMh 深查、cpuidle/AOSS 深查三线并行）。依据 [ELAINA_REMOTEPROC_DEEP_2026-12-25.md](docs/ELAINA_REMOTEPROC_DEEP_2026-12-25.md)（`16592673…c7ae`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`f980e1ab…b914`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V38 轻量复核批量记账（append-only）

- 一致性 V38 轻量复核完成（只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3317/0，研究包当时 686 条目双索引指针一致、五看板包内逐字节一致；docs 428/428 在包内且入 RESEARCH_INDEX、EVIDENCE 命中 258/428 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 78 份、汇总 2274 行已入 686 包）。依据 [CONSISTENCY_V38_2026-12-25.md](docs/audit/CONSISTENCY_V38_2026-12-25.md)（`b8af0f99…31e5`）。三门/NO-GO 不变，未碰设备。


## 2026-12-25 伊蕾娜 RPMh/cpuidle/SMEM 三深查结论批量记账（append-only）

- 伊蕾娜 RPMh/cpuidle/SMEM 三深查结论落盘完成（她已核对 686 条目版为基准，结论 78→81 份、汇总 2274→2365 行；重要更正：tuna 是 onyx base DT + onyx overlay、kera 为 vendor 侧参考，此前「kera 非 tuna」作废，与本地 tuna 命名同向登记不改、onyx-v-oss 未核未采用不认定定版；RPMh RSC v3/v4/TCS 三类/cmd-db no-map/readback write-only、kera cmd-db 数值只登记不套写、8735/tuna RSC/TCS 查不到，cpuidle-psci+OSI/QMP side channel/CXSD·AOSD 投票清零/qcom_stats 验收与 sync_state 等坑、8735 idle/AOSS 查不到而本地样本 OSI/suspend-param 已登记 U1 未证，SMEM+TCSR hwlock3/IPCC/SMP2P v2 early-attach/EL1 stage-2、kera SMEM 与本地样本一致样本级不套写、tuna/onyx 表与 Gunyah assignment 查不到；suspend 默认禁用、L0 深 idle 关、单写者所有权未定版不变，均为转达未本地复核原文；watchdog/hwspinlock、SPMI、RTC/TCSR 三线并行）。依据 [ELAINA_RPMH_DEEP_2026-12-25.md](docs/ELAINA_RPMH_DEEP_2026-12-25.md)（`d0d59dee…0282`）、[ELAINA_CPUIDLE_AOSS_DEEP_2026-12-25.md](docs/ELAINA_CPUIDLE_AOSS_DEEP_2026-12-25.md)（`ca7dd748…627f`）、[ELAINA_SMEM_DEEP_2026-12-25.md](docs/ELAINA_SMEM_DEEP_2026-12-25.md)（`a46cb456…5246`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`5a19670c…4cbf`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V39 轻量复核批量记账（append-only）

- 一致性 V39 轻量复核完成（只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3343/0，研究包当时 690 条目双索引指针一致、五看板包内逐字节一致；docs 432/432 在包内且入 RESEARCH_INDEX、EVIDENCE 命中 262/432 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 81 份、汇总 2365 行已入 690 包）。依据 [CONSISTENCY_V39_2026-12-25.md](docs/audit/CONSISTENCY_V39_2026-12-25.md)（`f7513c54…f117`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 RTC/TCSR 深查结论批量记账（append-only）

- 伊蕾娜 RTC/TCSR 深查结论落盘完成（她已核对 690 条目版为基准，结论 81→82 份、汇总 2365→2404 行；8550/8650 PMK8550 `rtc@6100`（`qcom,pmk8350-rtc` fallback）、alarm `0x6200` wakeup-source、8750 PMIC RTC 查不到，alarm 所有权分化与 `qcom,no-alarm`/pmic_glink relay，offset 三路写错双系统漂移，clkref 8550/8650 TCSRCC、8750 TLMM 且 dload offset 逐代不同，tuna PMIC 线索 pm7550ba/pmic-overlay/pmiv0108、pm8550ve_f/pmk8550_sdam，tuna/onyx RTC/TCSR 数据查不到；本地对照：pmk8550 形态样本级已知但 RTC 节点/SID/IRQ/offset 未登记、可读性未知不套写数值，alarm 归属未验、no-alarm 未实施、offset 未定版、DXE 写面未排除，suspend 默认禁用、关机闹钟未立项不变，tcsrcc-tuna 样本级已知、clkref/dload 偏移未登记、download mode 禁用不变，pm7550/pmiv 与 pmk8550 关系未判别、onyx-v-oss 未核未采用，均为转达未本地复核原文；PMIC ADC/temp-alarm、watchdog/hwspinlock、SPMI 三线并行）。依据 [ELAINA_RTC_TCSR_DEEP_2026-12-25.md](docs/ELAINA_RTC_TCSR_DEEP_2026-12-25.md)（`de8dbd48…f37`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`8177df4d…a3`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 SPMI/PMIC arbiter 深查结论批量记账（append-only）

- 伊蕾娜 SPMI/PMIC arbiter 深查结论落盘完成（她已核对 690 条目版为基准，结论 82→83 份、汇总 2404→2444 行；spmi-pmic-arb v3/v5/v7/v8 与 APID/PPID 固件表映射、DT 字段面，写非 APPS 外设整机崩与 IRQ owner ENODEV，ishtar/caihong/erhai EL1 零售先例与 SID 逐板不同不可照抄，onyx PMIC 线索 PMK8550/PM8550VE/PM7550BA/PMIV0108、tuna-pmic-overlay，SID/EE/版本与 Gunyah assignment 查不到；本地对照：pmk8550 形态与子节点样本级在册但 SID/APID/EL1 未采集未验、数值不套写，DTS 分级未实施未试写，PMIC 关系未判别、onyx-v-oss 未核未采用，EL1 推断非实测，L0 vendor 闭包不变，均为转达未本地复核原文；PMIC PON/GPIO/SDAM、watchdog/hwspinlock、PMIC ADC/temp 三线并行）。依据 [ELAINA_SPMI_DEEP_2026-12-25.md](docs/ELAINA_SPMI_DEEP_2026-12-25.md)（`cbced699…b3f`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`aeee4556…bfe`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V40 与伊蕾娜 watchdog/hwspinlock 深查结论批量记账（append-only）

- 一致性 V40 轻量复核与伊蕾娜 watchdog/hwspinlock 深查结论落盘完成（V40 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3369/0，研究包当时 693 条目双索引指针一致、五看板包内逐字节一致；docs 435/436 在包内且入 RESEARCH_INDEX、EVIDENCE 命中 265/436 双索引并集覆盖，差 1 份为并发 watchdog 深查，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭。watchdog 她已核对 692 条目版为基准，结论 83→84 份、汇总 2444→2488 行；三代 Gunyah SMC-only 与 usable 节点 MMIO external abort/抑制 SMC 注册、DT 先 reserved，GUNYAH_WATCHDOG v7.2/UID 判定/reserved 姿势落地 8650/8750，hwspinlock SMEM lock3/TCSR mutex 地址/bust/owner APPS=1 双 OS 互放风险，onyx 顺序推断与 tuna/onyx compatible/reg/IRQ/TCSR/UID 查不到；本地对照：`CONFIG_QCOM_WDT` 未设、watchdog 状态未知、reserved 未实施、探针回退不依赖 watchdog，vendor `qcom_hwspinlock` 在 L0 闭包内而 `HWSPINLOCK_QCOM` 未设、TCSR 未登记不套写地址、smem_host_id 未采集、所有权未定版，EL1 推断非实测、顺序推断非授权，均为转达未本地复核原文；PMIC LPG/LED/flash、PMIC ADC/temp、PON/GPIO/SDAM 三线并行）。依据 [CONSISTENCY_V40_2026-12-25.md](docs/audit/CONSISTENCY_V40_2026-12-25.md)（`0d063fc2…860f`）、[ELAINA_WATCHDOG_HWSPINLOCK_DEEP_2026-12-25.md](docs/ELAINA_WATCHDOG_HWSPINLOCK_DEEP_2026-12-25.md)（`02de46c7…c5f7`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`03b272bf…1e0`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 PMIC ADC/temp-alarm 深查结论批量记账（append-only）

- 伊蕾娜 PMIC ADC/temp-alarm 深查结论落盘完成（她已核对 693 条目版为基准，结论 84→85 份、汇总 2488→2533 行；Gen3 ADC+ADC_TM 主线、SDAM+PBS immediate read，Gen4 2026-11 v2 未合入、8750 Gen3 master+Gen4 slave，temp-alarm stage2 部分 revision 强制保留、父节点 disabled zone 静默缺席，io-channels 缺失 deferred probe 先例、report-only 95/115，tuna PMIC 全表 SID/vadc 与 trip 95/115/145，PMXR2230/PMD802X compatible、8735 PBS SDAM 数、thermistor 表查不到；本地对照：`vadc@9000` Gen3、temp-alarm 14+2 区与 trip 数值、PMIC 名称面样本级同向，但 SID 未采集不套写、7 区 disabled 超集装配未逐颗核、zone 对账未完成，revision 未登记、145 °C trip 与 stage2 关系未验，io-channels 未核清洗未实施、report-only 未定版，SDAM 拓扑未采集、thermistor 标定未做，onyx-v-oss 未核未采用，均为转达未本地复核原文；PMIC MPP/WLED/charger、PON/GPIO/SDAM、LPG/LED 三线并行）。依据 [ELAINA_PMIC_ADC_TEMP_DEEP_2026-12-25.md](docs/ELAINA_PMIC_ADC_TEMP_DEEP_2026-12-25.md)（`e9fb14a1…52f`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`60ec0cc5…2df`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 PMIC PON/GPIO/SDAM 深查结论批量记账（append-only）

- 伊蕾娜 PMIC PON/GPIO/SDAM 深查结论落盘完成（她已核对 695 条目版为基准，结论 85→86 份、汇总 2533→2578 行；reboot reason 现代路径 PMK8550 SDAM nvmem cell + nvmem-reboot-mode、PON spare 旧路径别双写，mode-* 写错 PON 探针 -17/sysfs 重复先例与 lemans PSCRR/CONFIG 同步，PMIC GPIO6 音量键混合接法与 egpio TLMM 所有权/remote-owned 未合入/reserved-ranges，SDAM cell 跨 OS 共享只读诊断先行，tuna cell 细节与 onyx 实际落点查不到；本地对照：`pon_hlos@1300/pwrkey` 与 pon-log/LPG nvmem 样本级已知但 SDAM cell 落点未登记、数值不套写、权威写入者未定版不写任何一路、探针回退不依赖 reboot reason，PSCRR/mode-* 配置未采集验收看启动落点，按键未逐键登记 GPIO6 不套写、远程清单未采集留空未定版，三例所有权未定版未实施 SDAM 写入、onyx-v-oss 未核未采用，均为转达未本地复核原文；reserved-memory/carveout、LPG/LED、MPP/WLED/charger 三线并行）。依据 [ELAINA_PON_GPIO_SDAM_DEEP_2026-12-25.md](docs/ELAINA_PON_GPIO_SDAM_DEEP_2026-12-25.md)（`8c284785…e6e0`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`b2ea5869…f0f8b`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V41 轻量复核批量记账（append-only）

- 一致性 V41 轻量复核完成（只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3405/0，研究包当时 697 条目双索引指针一致、五看板包内逐字节一致；docs 439/439 在包内且入 RESEARCH_INDEX、EVIDENCE 命中 269/439 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 86 份、汇总 2578 行已入 697 包）。依据 [CONSISTENCY_V41_2026-12-25.md](docs/audit/CONSISTENCY_V41_2026-12-25.md)（`812f9415…b5b8`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 LPG/LED/flash 与 PMIC MPP/WLED/charger 深查结论批量记账（append-only）

- 伊蕾娜 LPG/LED/flash 与 PMIC MPP/WLED/charger 深查结论落盘完成（均已核对 697 条目版为基准，结论 86→88 份、汇总 2578→2675 行；LPG：tuna flash 在 PMXR2230（SID1，`flash_led@ee00`，4 通道）而非 PM8550 本体，LPG 入口 PMK8550 两通道 PWM 无 LED 子节点/pattern，pattern PMIC 自治播放与 UEFI 交接残留，电流三层取最小与硬钳位、tuna 基础值不得当零售值，零售启用滞后，板级覆写/颗数/channel 映射/PMK8550 pattern 查不到；本地 flash 节点样本级同向但 SID 不套写，LPG 入口两说并存不裁决、装配未证、AW21024 重叠未判别，nvmem 已登记所有权未划分，dtbo 电流覆写已登记、丢 overlay 禁止点亮不变。MPP：MPP 否定维持不预留、AMUX 正道 ADC5 Gen3 坏通道拖垮 VADC probe，WLED 非目标、AMOLED regulator 两套禁用，charger/battmgr 固件状态机+pmic-glink 与 property 语义漂移，onyx vendor 不用 battmgr 走 MCA+SC8581+BQ27Z561+SMB1500、主线 battmgr 与 MCA 互斥第一阶段只读 90W 非目标，PM8010_M disabled 修正；本地 mpp 形态样本级在册 mainline 未验，DCS 背光在册面板电源轨未采集，H-PD-2 BLOCKED，SMB1500 本地未登记 buck 本体未知不套写，快充 OUT、battery-guard 未武装，pm8010 M/N status 未逐颗核；均为转达未本地复核原文；pinctrl sleep/wakeup、reserved-memory、CMA/ION heap 三线并行）。依据 [ELAINA_LPG_LED_FLASH_DEEP_2026-12-25.md](docs/ELAINA_LPG_LED_FLASH_DEEP_2026-12-25.md)（`6345b754…b9b3`）、[ELAINA_MPP_WLED_CHARGER_DEEP_2026-12-25.md](docs/ELAINA_MPP_WLED_CHARGER_DEEP_2026-12-25.md)（`a29a6a7b…7638`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`ac7c4b6f…569b`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V42 与伊蕾娜 reserved-memory/carveout 深查结论批量记账（append-only）

- 一致性 V42 轻量复核与伊蕾娜 reserved-memory/carveout 深查结论落盘完成（V42 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3427/0，研究包当时 700 条目双索引指针一致、五看板包内逐字节一致；打包时点 docs 442/442 在包内，审计中并发落盘 reserved-memory 深查后 442/443、RESEARCH 命中 442/443、EVIDENCE 命中 272/443 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭。reserved-memory 她已核对 698 条目版为基准，结论 88→89 份、汇总 2675→2729 行；UEFI 定 System RAM 全集与 DT carve 两层叠加、`/memory` 丢弃/memreserve 删除，UEFI 报 Conventional+DT 漏节点最危险，reusable+assign_mem 冲突，tuna 清单近 SM8750 细粒度与三静态 reusable/PIL 三地址与三代均不同，tuna 缺项与 onyx UEFI map 查不到不得填空；本地对照：样本 `/memory` 全零/reserve map 为空同向、运行时 FDT 未采集，no-map 段已登记但 UEFI 内存图标记未验（R-055），reusable 池形态同类 assign 顺序未采集、H-PD-2 BLOCKED 不变，三静态/PIL 与本地样本表逐项一致样本≠本机，splash 在 dtbo 注入基底无不得称 onyx 无 splash 区，均为转达未本地复核原文；timer/clocksource、CMA/ION heap、pinctrl sleep/wakeup 三线并行）。依据 [CONSISTENCY_V42_2026-12-25.md](docs/audit/CONSISTENCY_V42_2026-12-25.md)（`2b1e2589…fbe3`）、[ELAINA_RESERVED_MEMORY_DEEP_2026-12-25.md](docs/ELAINA_RESERVED_MEMORY_DEEP_2026-12-25.md)（`c6394d14…509`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`7fa60170…3fb`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 pinctrl sleep-state/wakeup 深查结论批量记账（append-only）

- 伊蕾娜 pinctrl sleep-state/wakeup 深查结论落盘完成（她已核对 700 条目版为基准，结论 89→90 份、汇总 2729→2771 行；近代 mainline SoC 绝大多数单 default、成对主要 CCI 与 SDC2，定义 sleep ≠ 切换须驱动调 `pinctrl_pm_select_sleep_state()`、缺 sleep 只漏电悬空，推断三代 TLMM 未挂 `msm_pinctrl_dev_pm_ops`、hog 双态 suspend 不自动切且 `.pm` 原文查不到，TLMM wake 经 dedicated SPI+PDC、summary 非 wake、PDC 版本/secondary mode 与 egpio/remote-owned 状态，tuna TLMM reg/SPI208/wakeup-parent 与 `gpios-reserved` 和 QUP 重叠在用不可直译 ranges、PDC ranges 36 三元组 port≠GPIO，vendor 双态完整、NFC gpio55/114/115 无 wakeup-source 不能宣称唤醒、PMIC GPIO 只有 default；本地对照：suspend L2/G6 默认禁用只登记不实施，`qcom,tuna-pdc` 形态/reg 已登记但版本/mode 不套写、ranges 未转录，TLMM 数值未逐项转录复核、保留清单仍未明，NFC 三线与双态 pinctrl 离线样本一致但 ST21NFC 与 `qcom,sn-nci` 不匹配、NFC 后置 L0 OUT 不变，均为转达未本地复核原文；USB gadget/configfs、CMA/ION heap、timer/clocksource 三线并行）。依据 [ELAINA_PINCTRL_SLEEP_WAKEUP_DEEP_2026-12-25.md](docs/ELAINA_PINCTRL_SLEEP_WAKEUP_DEEP_2026-12-25.md)（`bc41c1de…a97c6`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`d4b024b6…a02c6`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 CMA/ION/dmabuf heap 深查结论批量记账（append-only）

- 伊蕾娜 CMA/ION/dmabuf heap 深查结论落盘完成（她已核对 702 条目版为基准，结论 90→91 份、汇总 2771→2803 行；mainline heap 极简 system+default_cma_region+每 reusable shared-dma-pool 同名 heap、无 system-uncached 合并/无 `qcom,secure-heap`/无 gunyah heap、ION 已移除，camera/GPU/video/display 全 SMMU 后不需 CMA/secure heap、iris secure stream 不存在、Widevine L1 无整链，mainline 无 gunyah driver、零售 ACK `/dev/gunyah` 只 protected VM、RM parcel 与 SCM assign 两路勿混，tuna `system_cma` 36 MiB default 与八动态池全 reusable、两 include 原文查不到，reusable remote 整区 assign 页 allocator 硬锁改 no-map 或先 claim、onyx 照抄正中；本地对照：动态池数值与本地样本表逐项一致样本≠本机、运行时落位与 overlay 增量仍开，mainline heap 清单未定版 vendor 池不照搬，assign 顺序未采集、claim/no-map 未定版未实施，H-PD-2 BLOCKED 不变、EL1 推断非实测，均为转达未本地复核原文；SDC/microSD、timer/clocksource、USB gadget 三线并行）。依据 [ELAINA_CMA_ION_HEAP_DEEP_2026-12-25.md](docs/ELAINA_CMA_ION_HEAP_DEEP_2026-12-25.md)（`c761bdb7…00ed`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`6cc01b60…b739`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V43 与伊蕾娜 timer/clocksource、USB gadget/configfs 深查结论批量记账（append-only）

- 一致性 V43 轻量复核与伊蕾娜 timer/clocksource、USB gadget/configfs 深查结论落盘完成（V43 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3463/0，研究包当时 704 条目双索引指针一致、五看板包内逐字节一致；docs 446/446 在包内，RESEARCH 命中 446/446、EVIDENCE 命中 276/446 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭。timer/gadget 均已核对 703 条目版为基准，结论 91→93 份、汇总 2803→2844 行；timer：三代 PPI 13/14/11/10、tuna 第 4 位 12 非 10 与 mask/19.2 MHz/mem frame0、onyx 零覆写，PPI12 语义异常不可照抄不可未测改 10，CNTFRQ/CNTVOFF 查不到勿默认 0，suspend 冻结/offset/wakeup 查不到与 PDC/RTC/PPI 分工；本地样本 PPI 与 19.2 MHz 逐项一致草案写 12 标注、CNTFRQ/CNTVOFF/冻结未采集、suspend 默认禁用、EL1 推断非实测。gadget：DWC3+HS eUSB2+SS QMP+GLINK/UCSI role、分水岭 role/glue/VBUS 与 peripheral 最稳、零售 HS 先例 SS 实测查不到，configfs/MTP ffs/pullup 先 bind，suspend 插拔时序与修复合入查不到，onyx HS peripheral/OTG 非 SS/DP 与门序 G0–G6；本地 L0 闭包与 config 同向、探针强标记不变运行时零验证，实机 FDT hsphy okay/ssphy disabled 一致、DP 非目标，H-PD-2 BLOCKED 不变、repeater 未逐项转录；均为转达未本地复核原文；I3C、QRTR/QMI、SDC/microSD 三线并行）。依据 [CONSISTENCY_V43_2026-12-25.md](docs/audit/CONSISTENCY_V43_2026-12-25.md)（`ff71b57c…a74f6`）、[ELAINA_TIMER_CLOCKSOURCE_DEEP_2026-12-25.md](docs/ELAINA_TIMER_CLOCKSOURCE_DEEP_2026-12-25.md)（`f3bf9a65…04a4`）、[ELAINA_USB_GADGET_CONFIGFS_DEEP_2026-12-25.md](docs/ELAINA_USB_GADGET_CONFIGFS_DEEP_2026-12-25.md)（`b9d5f810…5cef`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`b3ceef18…861b`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 SDC/microSD 深查结论批量记账（append-only）

- 伊蕾娜 SDC/microSD 深查结论落盘完成（她已核对 704 条目版为基准，结论 93→94 份、汇总 2844→2870 行；onyx 中国/国际版均无 microSD、SDC2 disabled 非目标无改 DT 路径，三代 SDCC v5 驱动成熟差异在 DT/板级/level、caps 禁 SDR 逐版核，CQ/HS400 零售无落点，UHS/电源/CD/suspend 坑仅登记，onyx 原文 sdhc2 reg/IRQ/OPP 与 mtp 注释不生效、CMD gpio51 被占；本地对照：fstab 残留条目与 OPP 样本同向、残留不作有槽证据，IRQ/引脚未逐项转录，SdccDxe 绑定未知，L0 UFS IN、SDC2 不立项不变，均为转达未本地复核原文；ramoops/pstore、I3C、QRTR/QMI 三线并行）。依据 [ELAINA_SDC_MICROSD_DEEP_2026-12-25.md](docs/ELAINA_SDC_MICROSD_DEEP_2026-12-25.md)（`72a003fc…f3db`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`0b752e81…ea54`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V44 与伊蕾娜 I3C 深查结论批量记账（append-only）

- 一致性 V44 轻量复核与伊蕾娜 I3C 深查结论落盘完成（V44 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3495/0，研究包当时 708 条目双索引指针一致、五看板包内逐字节一致；docs 450/450 在包内，RESEARCH 命中 450/450、EVIDENCE 命中 280/450 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭。I3C 她随后确认 708 条目版为准，结论 94→95 份、汇总 2870→2895 行；`i3c-qcom-geni` v8 未合入 binding 质疑未决、master/SDR-only PIO 无 IBI/HDR、legacy I2C 走 SE-DMA，TZ QUPAC 决定 SE 归属 onyx 分配查不到，零售触控 SPI 主 I3C 查不到、传感器 SSC 在 DSP AP 走 QMI，onyx AP 无 I3C 节点/从/pinctrl、vendor binding 示例非实例；本地对照：无 I3C 驱动/节点登记不写 DTS，NT38771 SE4 与 SE11 两样本点同向，NFC ST21NFC 与 `qcom,sn-nci` 不匹配后置不变，H-PD-2 BLOCKED、QUPAC 未采集不默认改派，onyx-v-oss 未采用、I3C 非 bring-up 前置未立项，均为转达未本地复核原文；kdump/crash、QRTR/QMI、ramoops/pstore 三线并行）。依据 [CONSISTENCY_V44_2026-12-25.md](docs/audit/CONSISTENCY_V44_2026-12-25.md)（`f52accab…995e`）、[ELAINA_I3C_DEEP_2026-12-25.md](docs/ELAINA_I3C_DEEP_2026-12-25.md)（`15620444…6264`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`9c0520db…35e0e`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V45 批量记账（append-only）

- 一致性 V45 轻量复核落盘完成（V45 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3511/0，研究包当时 710 条目双索引指针一致、五看板包内逐字节一致；docs 452/452 在包内，RESEARCH 命中 452/452、EVIDENCE 命中 282/452 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭）。依据 [CONSISTENCY_V45_2026-12-25.md](docs/audit/CONSISTENCY_V45_2026-12-25.md)（`73cc00b5…7548a`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 ramoops/pstore、QRTR/QMI 深查结论批量记账（append-only）

- 伊蕾娜 ramoops/pstore、QRTR/QMI 深查结论落盘完成（ramoops 她随后确认 710 条目版为准、QRTR 已核对 710 条目版为基准，结论 95→97 份、汇总 2895→2950 行；ramoops：tuna 静态固定 `0xa3500000`+4MiB console2+pmsg2、mtdoops 同址别名 overlay 零覆写，mainline 裸 ramoops/qcom minidump 非标准，warm 存活冷不保、UEFI 分类决定成败、efi-pstore 不可靠，推断同址改名 no-map A/B 与 G0–G7 门序；本地样本同址逐项一致、config 内建、pstore 双 guard 定版 fail-closed，内存图未验、运行时 FDT 未采集、改名/门序未实施未定版。QRTR：核心成熟集成走 GLINK/SMD 非 MHI、retail 全链查不到，pd 表 8735 查不到、tqftp/rmtfs 先行 EFS 不直写，suspend HELLO 丢 crash、modem 最后验收，tuna 拓扑 overlay 零覆写数值不可抄；本地 vendor 件齐但 `CONFIG_QRTR` 未设，pin 内 pd-mapper 不在、`rmtfs` 命中 0、NV 写面未定版，H-PD-2 BLOCKED、六门未满足，均为转达未本地复核原文；GLINK/RPMsg、kdump/crash、earlycon/debug UART 三线并行）。依据 [ELAINA_RAMOOPS_PSTORE_DEEP_2026-12-25.md](docs/ELAINA_RAMOOPS_PSTORE_DEEP_2026-12-25.md)（`df6754dd…638c`）、[ELAINA_QRTR_QMI_DEEP_2026-12-25.md](docs/ELAINA_QRTR_QMI_DEEP_2026-12-25.md)（`edda74ad…28d`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`b4555e16…cd3e`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 kdump/crash 深查结论批量记账（append-only）

- 伊蕾娜 kdump/crash 深查结论落盘完成（她交付前已确认 711 条目版为准，结论 97→98 份、汇总 2950→2979 行；arm64 kexec/kdump 机制成熟 FILE 优先、墙在 ITS/LPI/SMMU adopt/子系统 DMA/Gunyah 所有权状态继承，retail 完整实测查不到、8750 kexec ITS/LPI 坏、EnableLPIs 正道 EFI persistent/bootloader，onyx 无 crashkernel 新增而 ramoops/dload/gh-watchdog 现成，256M,high 预算与 P0–P3 分期、G0–G6 门序为推断；本地 kdump/kexec/crashkernel 零登记零实施，pstore 双 guard 定版先行，dload 偏移未登记 download 禁用不变，MMU-500 v2 不默认 adopt，内存图未验运行时 FDT 未采集，256M 不写 cmdline、UKI v4 绑定不变、P1–P3 未立项，均为转达未本地复核原文；simpledrm/framebuffer、earlycon/debug UART、GLINK/RPMsg 三线并行）。依据 [ELAINA_KDUMP_CRASH_DEEP_2026-12-25.md](docs/ELAINA_KDUMP_CRASH_DEEP_2026-12-25.md)（`4f1d02a7…4581`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`d8ab1669…47e3`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V46 与伊蕾娜 earlycon/GLINK 深查结论批量记账（append-only）

- 一致性 V46 轻量复核与伊蕾娜 earlycon/debug UART、GLINK/RPMsg 深查结论落盘完成（V46 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3543/0，研究包当时 714 条目双索引指针一致、五看板包内逐字节一致；docs 456/456 在包内，RESEARCH 命中 456/456、EVIDENCE 命中 286/456 双索引并集覆盖，重复存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭。earlycon/GLINK 均以 713 条目版为基准，结论 98→100 份、汇总 2979→3029 行；earlycon：SE7 geni-debug-uart serial0/stdout 115200 overlay 零覆盖、SE14 disabled，earlycon=qcom_geni 裸靠 stdout、SPCR 无 GENI，UEFI 输出≠交接可用，QUPAC 前级预配置 DT 不断定所有权，GPIO30/31 引出最大未知、G1–G7 推断；本地 SE7/SE14/GPIO 未登记数值不套写、UKI v4 无 earlycon 绑定不变、ttyGS0 不可用、探针判据不变、不拆机不猜电平。GLINK：PAS glink-edge+SMEM 非 smd-edge，pmic_glink ADSP 单通道多路、ADC 走 SPMI，intent qcom,intents 与 pmic 默认 5×1K，retail modem 查不到、suspend 不唤醒修复未合入，迁移/门序/单 owner 推断；本地样本同向但 MCA 互斥只读、H-PD-2 BLOCKED、D-USB-1 不平移、pid/intents 未转录、suspend 禁用六门不变，均为转达未本地复核原文；simpledrm/framebuffer、ACPI/DT 双轨、IOMMU fault 三线并行）。依据 [CONSISTENCY_V46_2026-12-25.md](docs/audit/CONSISTENCY_V46_2026-12-25.md)（`ae5761f1…7601`）、[ELAINA_EARLYCON_UART_DEEP_2026-12-25.md](docs/ELAINA_EARLYCON_UART_DEEP_2026-12-25.md)（`aaeb9106…f2`）、[ELAINA_GLINK_RPMSG_DEEP_2026-12-25.md](docs/ELAINA_GLINK_RPMSG_DEEP_2026-12-25.md)（`dd2f0836…3793`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`e867268c…7249`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 simpledrm/framebuffer 深查结论批量记账（append-only）

- 伊蕾娜 simpledrm/framebuffer 深查结论落盘完成（她以 714 条目版为基准，结论 100→101 份、汇总 3029→3052 行；ishtar ABL simple-fb/Pad 8 下游 simpledrm、8650/8735 查不到，mainline 无 cont-splash、msm reset 黑闪，Mu GOP stub sysfb、DT 节点盖 GOP，onyx splash FC 区继承、b800 禁抄，park/sweep/SMMU 坑，sysfb 不写址与 G0–G4 推断；本地 dtbo 同址登记但直写非 scanout，GOP 几何/交接未知，UKI v4 绑定不变，PLL 未判别、`clk_ignore_unused` 未定版，面板闭合 DSC、DDIC/供应商未定版，显示不作探针判据、G0–G4 未立项，均为转达未本地复核原文；ACPI/DT 双轨、IOMMU fault、EFI runtime 三线并行）。依据 [ELAINA_SIMPLEDRM_FRAMEBUFFER_DEEP_2026-12-25.md](docs/ELAINA_SIMPLEDRM_FRAMEBUFFER_DEEP_2026-12-25.md)（`dc2dbc2b…c3d2`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`47a92ce3…0fc`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V47 批量记账（append-only）

- 一致性 V47 轻量复核落盘完成（V47 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3575/0，研究包当时 718 条目双索引指针一致、五看板包内逐字节一致；docs 460/460 在包内，RESEARCH 命中 460/460、EVIDENCE 命中 290/460 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 101 份、汇总 3052 行已入 718 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V47_2026-12-25.md](docs/audit/CONSISTENCY_V47_2026-12-25.md)（`6a728e37…c85`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V48 与伊蕾娜 ACPI/DT 双轨深查结论批量记账（append-only）

- 一致性 V48 轻量复核与伊蕾娜 ACPI/DT 双轨深查结论落盘完成（V48 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3581/0，研究包当时 719 条目双索引指针一致、五看板包内逐字节一致；docs 461/461 在包内，RESEARCH 命中 461/461、EVIDENCE 命中 291/461 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭。ACPI 她交付前最近明确核对 718 条目版、结论未明示基准版，结论 101→102 份、汇总 3052→3083 行；DT 优先 ACPI 兜底、墙在 DT 供给 EFI table，Mu ACPI 中心不供给 mainline DT、缺口在表/绑定，SPCR 不识 GENI，必需八表+IORT P0，纯 ACPI/Mu 逐表查不到，UKI 单 .dtb+acpi=off 为推断；本地定版只发布 DT 不发布 ACPI、运行时 FDT 唯一来源 fail-closed、探针禁 .dtb/.dtbauto 段，转达收口与定版冲突不采信不实施、采用须评审+重打包+重绑授权，UKI v4 绑定不变，onyx 无 ACPI 表源、RSDP 未知须探针枚举，均为转达未本地复核原文；IOMMU fault、EFI runtime、Secure Boot 三线并行）。依据 [CONSISTENCY_V48_2026-12-25.md](docs/audit/CONSISTENCY_V48_2026-12-25.md)（`58e76efa…7828`）、[ELAINA_ACPI_DT_DEEP_2026-12-25.md](docs/ELAINA_ACPI_DT_DEEP_2026-12-25.md)（`36a131f9…7fa`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`57fd226b…728`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 EFI runtime 深查结论批量记账（append-only）

- 伊蕾娜 EFI runtime 深查结论落盘完成（结论未明示基准版，caveat：未独立打开 tuna 原文逐项复核、ramoops/splash 沿用不升级，结论 102→103 份、汇总 3083→3111 行；原厂 RPMB/QTEE 与 Mu 自建 runtime 两套分开、Mu 易失/持久未证不依赖 BootOrder/Token/MOK/db/efi_pstore、ESP 文件权威，capsule 非目标不能更新 abl/xbl/tz，onyx Mu Inactive 无 SB，G0–G7 推断；本地 uefivarstore 只读永不写、Mu RAM 仿真整机零写未证，pstore 双 guard 入 UKI v4、ESP 分区仅设计 PL 无一满足，capsule 禁止未立项、F-4 永不选、G0–G7 未立项、UKI v4 绑定不变，均为转达未本地复核原文；IOMMU fault、Secure Boot、TPM/measured boot 三线并行）。依据 [ELAINA_EFI_RUNTIME_DEEP_2026-12-25.md](docs/ELAINA_EFI_RUNTIME_DEEP_2026-12-25.md)（`51b81c28…912e`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`2ed3ead0…316`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 IOMMU/SMMU fault 深查结论批量记账（append-only）

- 伊蕾娜 IOMMU/SMMU fault 深查结论落盘完成（她以 719 条目版为基准，结论 103→104 份、汇总 3111→3138 行；推断 onyx arm-smmu+MMU-500/v2 非 v3，context/global 无 SMR 打印、secure TZ fatal 不可见，Adreno stall 关冷却防 GMU wedge，三代 CB 表与 tuna 数值查不到，优先级 SID 完整>global/secure>stall、缺 SID 常 fatal 为推断；本地草案/样本同向但形态推断非实测、compatible 自拟未定版，CB/SID/slice 未采集不照抄，fault 日志未采集、探针判读不变、不试写 SID/secure，GPU kgsl 闭包 L0 OUT、stall 数值未采集不套写，优先级只登记不定版，均为转达未本地复核原文；RAS/SError、Secure Boot、TPM 三线并行）。依据 [ELAINA_IOMMU_FAULT_DEEP_2026-12-25.md](docs/ELAINA_IOMMU_FAULT_DEEP_2026-12-25.md)（`867576ba…26d3d`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`bfb94561…ceb4`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 Secure Boot 深查结论批量记账（append-only）

- 伊蕾娜 Secure Boot 深查结论落盘完成（她以 721 条目版为基准、722 已分享待核对，结论 104→105 份、汇总 3138→3164 行；Mu v4.2 No SB Builds、onyx 未验收，零售完整 PK/shim/MOK 查不到，UKI 单 PE 覆盖 dtb、SB 忽略外部 cmdline，纠偏 SB⇒lockdown 非主线、NixOS 显式，AVB/Mu SB/UKI 三层与 orange 不恢复 green 为推断；本地 Mu Inactive/FD 静态级、SiPolicy 探针期 A，不假设 SB，无 shim/MOK、ESP 文件权威，模块签名 (a) 与 SB PK/db 不混同，探针禁 .dtb 段、DT 唯一固件来源，转达内嵌 dtb 不采信不实施，cmdline 内嵌同向、UKI v4 绑定不变，lockdown 未设、LSM bpf-only，R-001 已解锁绝不为 green 重锁，均为转达未本地复核原文；initramfs/UKI 构建、TPM、RAS/SError 三线并行）。依据 [ELAINA_SECUREBOOT_DEEP_2026-12-25.md](docs/ELAINA_SECUREBOOT_DEEP_2026-12-25.md)（`88a8c42c…4ffc`）、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)（`0395e6ad…0681`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V49 批量记账（append-only）

- 一致性 V49 轻量复核落盘完成（V49 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3627/0，研究包当时 724 条目双索引指针一致、五看板包内逐字节一致；docs 466/466 在包内，RESEARCH 命中 466/466、EVIDENCE 命中 296/466 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 724 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V49_2026-12-25.md](docs/audit/CONSISTENCY_V49_2026-12-25.md)（`b0f1e599…2dc`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V50 批量记账（append-only）

- 一致性 V50 轻量复核落盘完成（V50 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3633/0，研究包当时 725 条目双索引指针一致、五看板包内逐字节一致；docs 467/467 在包内，RESEARCH 命中 467/467、EVIDENCE 命中 297/467 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 725 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V50_2026-12-25.md](docs/audit/CONSISTENCY_V50_2026-12-25.md)（`20ec5308…f3c5`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V51 批量记账（append-only）

- 一致性 V51 轻量复核落盘完成（V51 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3639/0，研究包当时 726 条目双索引指针一致、五看板包内逐字节一致；docs 468/468 在包内，RESEARCH 命中 468/468、EVIDENCE 命中 298/468 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 726 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V51_2026-12-25.md](docs/audit/CONSISTENCY_V51_2026-12-25.md)（`4a769712…a225`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V52 批量记账（append-only）

- 一致性 V52 轻量复核落盘完成（V52 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3645/0，研究包当时 727 条目双索引指针一致、五看板包内逐字节一致；docs 469/469 在包内，RESEARCH 命中 469/469、EVIDENCE 命中 299/469 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 727 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V52_2026-12-25.md](docs/audit/CONSISTENCY_V52_2026-12-25.md)（`64eb24fd…32b0`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V53 批量记账（append-only）

- 一致性 V53 轻量复核落盘完成（V53 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3651/0，研究包当时 728 条目双索引指针一致、五看板包内逐字节一致；docs 470/470 在包内，RESEARCH 命中 470/470、EVIDENCE 命中 300/470 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 728 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V53_2026-12-25.md](docs/audit/CONSISTENCY_V53_2026-12-25.md)（`c83034ee…28eb`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V54 批量记账（append-only）

- 一致性 V54 轻量复核落盘完成（V54 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3657/0，研究包当时 729 条目双索引指针一致、五看板包内逐字节一致；docs 471/471 在包内，RESEARCH 命中 471/471、EVIDENCE 命中 301/471 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 729 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V54_2026-12-25.md](docs/audit/CONSISTENCY_V54_2026-12-25.md)（`2b6fbc36…b075`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V55 批量记账（append-only）

- 一致性 V55 轻量复核落盘完成（V55 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3663/0，研究包当时 730 条目双索引指针一致、五看板包内逐字节一致；docs 472/472 在包内，RESEARCH 命中 472/472、EVIDENCE 命中 302/472 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 730 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V55_2026-12-25.md](docs/audit/CONSISTENCY_V55_2026-12-25.md)（`fb4e8e17…ebc`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V56 批量记账（append-only）

- 一致性 V56 轻量复核落盘完成（V56 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3669/0，研究包当时 731 条目双索引指针一致、五看板包内逐字节一致；docs 473/473 在包内，RESEARCH 命中 473/473、EVIDENCE 命中 303/473 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 731 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V56_2026-12-25.md](docs/audit/CONSISTENCY_V56_2026-12-25.md)（`1eae7727…ca20`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V57 批量记账（append-only）

- 一致性 V57 轻量复核落盘完成（V57 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3675/0，研究包当时 732 条目双索引指针一致、五看板包内逐字节一致；docs 474/474 在包内，RESEARCH 命中 474/474、EVIDENCE 命中 304/474 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 732 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V57_2026-12-25.md](docs/audit/CONSISTENCY_V57_2026-12-25.md)（`a35dd403…a025`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V58 批量记账（append-only）

- 一致性 V58 轻量复核落盘完成（V58 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3681/0，研究包当时 733 条目双索引指针一致、五看板包内逐字节一致；docs 475/475 在包内，RESEARCH 命中 475/475、EVIDENCE 命中 305/475 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 733 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V58_2026-12-25.md](docs/audit/CONSISTENCY_V58_2026-12-25.md)（`73b80a42…9ab`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V59 批量记账（append-only）

- 一致性 V59 轻量复核落盘完成（V59 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3687/0，研究包当时 734 条目双索引指针一致、五看板包内逐字节一致；docs 476/476 在包内，RESEARCH 命中 476/476、EVIDENCE 命中 306/476 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 734 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V59_2026-12-25.md](docs/audit/CONSISTENCY_V59_2026-12-25.md)（`a279bb18…be88`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V60 批量记账（append-only）

- 一致性 V60 轻量复核落盘完成（V60 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3693/0，研究包当时 735 条目双索引指针一致、五看板包内逐字节一致；docs 477/477 在包内，RESEARCH 命中 477/477、EVIDENCE 命中 307/477 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 735 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V60_2026-12-25.md](docs/audit/CONSISTENCY_V60_2026-12-25.md)（`6f559162…ac4`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V61 批量记账（append-only）

- 一致性 V61 轻量复核落盘完成（V61 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3699/0，研究包当时 736 条目双索引指针一致、五看板包内逐字节一致；docs 478/478 在包内，RESEARCH 命中 478/478、EVIDENCE 命中 308/478 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 736 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V61_2026-12-25.md](docs/audit/CONSISTENCY_V61_2026-12-25.md)（`eff981fc…5396`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V62 批量记账（append-only）

- 一致性 V62 轻量复核落盘完成（V62 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3705/0，研究包当时 737 条目双索引指针一致、五看板包内逐字节一致；docs 479/479 在包内，RESEARCH 命中 479/479、EVIDENCE 命中 309/479 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 737 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V62_2026-12-25.md](docs/audit/CONSISTENCY_V62_2026-12-25.md)（`e3c838a3…dd3`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V63 批量记账（append-only）

- 一致性 V63 轻量复核落盘完成（V63 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3711/0，研究包当时 738 条目双索引指针一致、五看板包内逐字节一致；docs 480/480 在包内，RESEARCH 命中 480/480、EVIDENCE 命中 310/480 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 738 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V63_2026-12-25.md](docs/audit/CONSISTENCY_V63_2026-12-25.md)（`99f17ce6…78a8`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V64 批量记账（append-only）

- 一致性 V64 轻量复核落盘完成（V64 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3717/0，研究包当时 739 条目双索引指针一致、五看板包内逐字节一致；docs 481/481 在包内，RESEARCH 命中 481/481、EVIDENCE 命中 311/481 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 739 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V64_2026-12-25.md](docs/audit/CONSISTENCY_V64_2026-12-25.md)（`8d74ef76…ffc4`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V65 批量记账（append-only）

- 一致性 V65 轻量复核落盘完成（V65 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3723/0，研究包当时 740 条目双索引指针一致、五看板包内逐字节一致；docs 482/482 在包内，RESEARCH 命中 482/482、EVIDENCE 命中 312/482 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 740 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V65_2026-12-25.md](docs/audit/CONSISTENCY_V65_2026-12-25.md)（`648c5597…3d46`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V66 批量记账（append-only）

- 一致性 V66 轻量复核落盘完成（V66 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3729/0，研究包当时 741 条目双索引指针一致、五看板包内逐字节一致；docs 483/483 在包内，RESEARCH 命中 483/483、EVIDENCE 命中 313/483 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 741 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V66_2026-12-25.md](docs/audit/CONSISTENCY_V66_2026-12-25.md)（`e3340e00…1534`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V67 批量记账（append-only）

- 一致性 V67 轻量复核落盘完成（V67 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3735/0，研究包当时 742 条目双索引指针一致、五看板包内逐字节一致；docs 484/484 在包内，RESEARCH 命中 484/484、EVIDENCE 命中 314/484 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 742 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V67_2026-12-25.md](docs/audit/CONSISTENCY_V67_2026-12-25.md)（`64f8b7ad…8cf2`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V68 批量记账（append-only）

- 一致性 V68 轻量复核落盘完成（V68 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3741/0，研究包当时 743 条目双索引指针一致、五看板包内逐字节一致；docs 485/485 在包内，RESEARCH 命中 485/485、EVIDENCE 命中 315/485 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 743 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V68_2026-12-25.md](docs/audit/CONSISTENCY_V68_2026-12-25.md)（`f4b35f2d…4edc`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V69 批量记账（append-only）

- 一致性 V69 轻量复核落盘完成（V69 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3747/0，研究包当时 744 条目双索引指针一致、五看板包内逐字节一致；docs 486/486 在包内，RESEARCH 命中 486/486、EVIDENCE 命中 316/486 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 744 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V69_2026-12-25.md](docs/audit/CONSISTENCY_V69_2026-12-25.md)（`eba0c7cb…7917`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V70 批量记账（append-only）

- 一致性 V70 轻量复核落盘完成（V70 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3753/0，研究包当时 745 条目双索引指针一致、五看板包内逐字节一致；docs 487/487 在包内，RESEARCH 命中 487/487、EVIDENCE 命中 317/487 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 745 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V70_2026-12-25.md](docs/audit/CONSISTENCY_V70_2026-12-25.md)（`5b0c2608…1be5`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V71 批量记账（append-only）

- 一致性 V71 轻量复核落盘完成（V71 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3759/0，研究包当时 746 条目双索引指针一致、五看板包内逐字节一致；docs 488/488 在包内，RESEARCH 命中 488/488、EVIDENCE 命中 318/488 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 746 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V71_2026-12-25.md](docs/audit/CONSISTENCY_V71_2026-12-25.md)（`508bb5c8…620b`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V72 批量记账（append-only）

- 一致性 V72 轻量复核落盘完成（V72 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3765/0，研究包当时 747 条目双索引指针一致、五看板包内逐字节一致；docs 489/489 在包内，RESEARCH 命中 489/489、EVIDENCE 命中 319/489 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 747 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V72_2026-12-25.md](docs/audit/CONSISTENCY_V72_2026-12-25.md)（`6ba7b0ba…3800`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V73 批量记账（append-only）

- 一致性 V73 轻量复核落盘完成（V73 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3771/0，研究包当时 748 条目双索引指针一致、五看板包内逐字节一致；docs 490/490 在包内，RESEARCH 命中 490/490、EVIDENCE 命中 320/490 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 748 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V73_2026-12-25.md](docs/audit/CONSISTENCY_V73_2026-12-25.md)（`d95dd099…f5a6`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V74 批量记账（append-only）

- 一致性 V74 轻量复核落盘完成（V74 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3777/0，研究包当时 749 条目双索引指针一致、五看板包内逐字节一致；docs 491/491 在包内，RESEARCH 命中 491/491、EVIDENCE 命中 321/491 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 749 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V74_2026-12-25.md](docs/audit/CONSISTENCY_V74_2026-12-25.md)（`b0b5b5ac…4b21`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V75 批量记账（append-only）

- 一致性 V75 轻量复核落盘完成（V75 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3783/0，研究包当时 750 条目双索引指针一致、五看板包内逐字节一致；docs 492/492 在包内，RESEARCH 命中 492/492、EVIDENCE 命中 322/492 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 750 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V75_2026-12-25.md](docs/audit/CONSISTENCY_V75_2026-12-25.md)（`73c0724a…692e`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V76 批量记账（append-only）

- 一致性 V76 轻量复核落盘完成（V76 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3789/0，研究包当时 751 条目双索引指针一致、五看板包内逐字节一致；docs 493/493 在包内，RESEARCH 命中 493/493、EVIDENCE 命中 323/493 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 751 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V76_2026-12-25.md](docs/audit/CONSISTENCY_V76_2026-12-25.md)（`7fec01b4…071b`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V77 批量记账（append-only）

- 一致性 V77 轻量复核落盘完成（V77 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3795/0，研究包当时 752 条目双索引指针一致、五看板包内逐字节一致；docs 494/494 在包内，RESEARCH 命中 494/494、EVIDENCE 命中 324/494 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 752 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V77_2026-12-25.md](docs/audit/CONSISTENCY_V77_2026-12-25.md)（`aed60960…8966b`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V78 批量记账（append-only）

- 一致性 V78 轻量复核落盘完成（V78 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3801/0，研究包当时 753 条目双索引指针一致、五看板包内逐字节一致；docs 495/495 在包内，RESEARCH 命中 495/495、EVIDENCE 命中 325/495 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 753 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V78_2026-12-25.md](docs/audit/CONSISTENCY_V78_2026-12-25.md)（`284796a4…6d620`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V79 批量记账（append-only）

- 一致性 V79 轻量复核落盘完成（V79 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3807/0，研究包当时 754 条目双索引指针一致、五看板包内逐字节一致；docs 496/496 在包内，RESEARCH 命中 496/496、EVIDENCE 命中 326/496 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 754 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V79_2026-12-25.md](docs/audit/CONSISTENCY_V79_2026-12-25.md)（`0ef70bf1…75205`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V80 批量记账（append-only）

- 一致性 V80 轻量复核落盘完成（V80 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3813/0，研究包当时 755 条目双索引指针一致、五看板包内逐字节一致；docs 497/497 在包内，RESEARCH 命中 497/497、EVIDENCE 命中 327/497 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 755 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V80_2026-12-25.md](docs/audit/CONSISTENCY_V80_2026-12-25.md)（`a60ea91f…50e3`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V81 批量记账（append-only）

- 一致性 V81 轻量复核落盘完成（V81 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3819/0，研究包当时 756 条目双索引指针一致、五看板包内逐字节一致；docs 498/498 在包内，RESEARCH 命中 498/498、EVIDENCE 命中 328/498 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 756 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V81_2026-12-25.md](docs/audit/CONSISTENCY_V81_2026-12-25.md)（`6c0309aa…bea3`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V82 批量记账（append-only）

- 一致性 V82 轻量复核落盘完成（V82 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3825/0，研究包当时 757 条目双索引指针一致、五看板包内逐字节一致；docs 499/499 在包内，RESEARCH 命中 499/499、EVIDENCE 命中 329/499 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 757 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V82_2026-12-25.md](docs/audit/CONSISTENCY_V82_2026-12-25.md)（`42d4df9d…2803`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V83 批量记账（append-only）

- 一致性 V83 轻量复核落盘完成（V83 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3831/0，研究包当时 758 条目双索引指针一致、五看板包内逐字节一致；docs 500/500 在包内，RESEARCH 命中 500/500、EVIDENCE 命中 330/500 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 758 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V83_2026-12-25.md](docs/audit/CONSISTENCY_V83_2026-12-25.md)（`bea385f7…5232`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V84 批量记账（append-only）

- 一致性 V84 轻量复核落盘完成（V84 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3837/0，研究包当时 759 条目双索引指针一致、五看板包内逐字节一致；docs 501/501 在包内，RESEARCH 命中 501/501、EVIDENCE 命中 331/501 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 759 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V84_2026-12-25.md](docs/audit/CONSISTENCY_V84_2026-12-25.md)（`71628289…d95f`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V85 批量记账（append-only）

- 一致性 V85 轻量复核落盘完成（V85 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3843/0，研究包当时 760 条目双索引指针一致、五看板包内逐字节一致；docs 502/502 在包内，RESEARCH 命中 502/502、EVIDENCE 命中 332/502 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 760 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V85_2026-12-25.md](docs/audit/CONSISTENCY_V85_2026-12-25.md)（`95459147…d3ed`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V86 批量记账（append-only）

- 一致性 V86 轻量复核落盘完成（V86 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3849/0，研究包当时 761 条目双索引指针一致、五看板包内逐字节一致；docs 503/503 在包内，RESEARCH 命中 503/503、EVIDENCE 命中 333/503 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 761 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V86_2026-12-25.md](docs/audit/CONSISTENCY_V86_2026-12-25.md)（`db561a3c…a258`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V87 批量记账（append-only）

- 一致性 V87 轻量复核落盘完成（V87 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3855/0，研究包当时 762 条目双索引指针一致、五看板包内逐字节一致；docs 504/504 在包内，RESEARCH 命中 504/504、EVIDENCE 命中 334/504 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 762 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V87_2026-12-25.md](docs/audit/CONSISTENCY_V87_2026-12-25.md)（`1ea3435c…1036`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V88 批量记账（append-only）

- 一致性 V88 轻量复核落盘完成（V88 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3861/0，研究包当时 763 条目双索引指针一致、五看板包内逐字节一致；docs 505/505 在包内，RESEARCH 命中 505/505、EVIDENCE 命中 335/505 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 763 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V88_2026-12-25.md](docs/audit/CONSISTENCY_V88_2026-12-25.md)（`651fb768…fe08`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V89 批量记账（append-only）

- 一致性 V89 轻量复核落盘完成（V89 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3867/0，研究包当时 764 条目双索引指针一致、五看板包内逐字节一致；docs 506/506 在包内，RESEARCH 命中 506/506、EVIDENCE 命中 336/506 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 764 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V89_2026-12-25.md](docs/audit/CONSISTENCY_V89_2026-12-25.md)（`e1ca4db4…fec0`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V90 批量记账（append-only）

- 一致性 V90 轻量复核落盘完成（V90 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3873/0，研究包当时 765 条目双索引指针一致、五看板包内逐字节一致；docs 507/507 在包内，RESEARCH 命中 507/507、EVIDENCE 命中 337/507 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 765 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V90_2026-12-25.md](docs/audit/CONSISTENCY_V90_2026-12-25.md)（`52c539b2…640a3`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V91 批量记账（append-only）

- 一致性 V91 轻量复核落盘完成（V91 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3879/0，研究包当时 766 条目双索引指针一致、五看板包内逐字节一致；docs 508/508 在包内，RESEARCH 命中 508/508、EVIDENCE 命中 338/508 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 766 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V91_2026-12-25.md](docs/audit/CONSISTENCY_V91_2026-12-25.md)（`9b77ef3c…04d9`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V92 批量记账（append-only）

- 一致性 V92 轻量复核落盘完成（V92 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3885/0，研究包当时 767 条目双索引指针一致、五看板包内逐字节一致；docs 509/509 在包内，RESEARCH 命中 509/509、EVIDENCE 命中 339/509 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 767 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V92_2026-12-25.md](docs/audit/CONSISTENCY_V92_2026-12-25.md)（`77ddf69d…db88`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V93 批量记账（append-only）

- 一致性 V93 轻量复核落盘完成（V93 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3891/0，研究包当时 768 条目双索引指针一致、五看板包内逐字节一致；docs 510/510 在包内，RESEARCH 命中 510/510、EVIDENCE 命中 340/510 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 768 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V93_2026-12-25.md](docs/audit/CONSISTENCY_V93_2026-12-25.md)（`097bbfb2…24db`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V94 批量记账（append-only）

- 一致性 V94 轻量复核落盘完成（V94 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3897/0，研究包当时 769 条目双索引指针一致、五看板包内逐字节一致；docs 511/511 在包内，RESEARCH 命中 511/511、EVIDENCE 命中 341/511 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 769 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V94_2026-12-25.md](docs/audit/CONSISTENCY_V94_2026-12-25.md)（`078d06bd…a548e`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V95 批量记账（append-only）

- 一致性 V95 轻量复核落盘完成（V95 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3903/0，研究包当时 770 条目双索引指针一致、五看板包内逐字节一致；docs 512/512 在包内，RESEARCH 命中 512/512、EVIDENCE 命中 342/512 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 770 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V95_2026-12-25.md](docs/audit/CONSISTENCY_V95_2026-12-25.md)（`c016fb4c…1fff`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V96 批量记账（append-only）

- 一致性 V96 轻量复核落盘完成（V96 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3909/0，研究包当时 771 条目双索引指针一致、五看板包内逐字节一致；docs 513/513 在包内，RESEARCH 命中 513/513、EVIDENCE 命中 343/513 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 771 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V96_2026-12-25.md](docs/audit/CONSISTENCY_V96_2026-12-25.md)（`60ff3845…daa0`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V97 批量记账（append-only）

- 一致性 V97 轻量复核落盘完成（V97 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3915/0，研究包当时 772 条目双索引指针一致、五看板包内逐字节一致；docs 514/514 在包内，RESEARCH 命中 514/514、EVIDENCE 命中 344/514 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 772 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V97_2026-12-25.md](docs/audit/CONSISTENCY_V97_2026-12-25.md)（`e20ec214…35998`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V98 批量记账（append-only）

- 一致性 V98 轻量复核落盘完成（V98 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3921/0，研究包当时 773 条目双索引指针一致、五看板包内逐字节一致；docs 515/515 在包内，RESEARCH 命中 515/515、EVIDENCE 命中 345/515 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 773 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V98_2026-12-25.md](docs/audit/CONSISTENCY_V98_2026-12-25.md)（`303a5387…b105`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V99 批量记账（append-only）

- 一致性 V99 轻量复核落盘完成（V99 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3927/0，研究包当时 774 条目双索引指针一致、五看板包内逐字节一致；docs 516/516 在包内，RESEARCH 命中 516/516、EVIDENCE 命中 346/516 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 774 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V99_2026-12-25.md](docs/audit/CONSISTENCY_V99_2026-12-25.md)（`888575d9…40c9d`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V100 批量记账（append-only）

- 一致性 V100 轻量复核落盘完成（V100 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3933/0，研究包当时 775 条目双索引指针一致、五看板包内逐字节一致；docs 517/517 在包内，RESEARCH 命中 517/517、EVIDENCE 命中 347/517 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 775 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V100_2026-12-25.md](docs/audit/CONSISTENCY_V100_2026-12-25.md)（`9b4e5b71…3000`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V101 批量记账（append-only）

- 一致性 V101 轻量复核落盘完成（V101 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3939/0，研究包当时 776 条目双索引指针一致、五看板包内逐字节一致；docs 518/518 在包内，RESEARCH 命中 518/518、EVIDENCE 命中 348/518 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 776 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V101_2026-12-25.md](docs/audit/CONSISTENCY_V101_2026-12-25.md)（`1e189d47…01c2`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V102 批量记账（append-only）

- 一致性 V102 轻量复核落盘完成（V102 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3945/0，研究包当时 777 条目双索引指针一致、五看板包内逐字节一致；docs 519/519 在包内，RESEARCH 命中 519/519、EVIDENCE 命中 349/519 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 777 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V102_2026-12-25.md](docs/audit/CONSISTENCY_V102_2026-12-25.md)（`2831e386…6198`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V103 批量记账（append-only）

- 一致性 V103 轻量复核落盘完成（V103 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3951/0，研究包当时 778 条目双索引指针一致、五看板包内逐字节一致；docs 520/520 在包内，RESEARCH 命中 520/520、EVIDENCE 命中 350/520 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 778 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V103_2026-12-25.md](docs/audit/CONSISTENCY_V103_2026-12-25.md)（`7ab05f0e…3308`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 一致性 V104 批量记账（append-only）

- 一致性 V104 轻量复核落盘完成（V104 只报不改：证据哈希 60/0/1、回归 109/0/17、链接 3957/0，研究包当时 779 条目双索引指针一致、五看板包内逐字节一致；docs 521/521 在包内，RESEARCH 命中 521/521、EVIDENCE 命中 351/521 双索引并集覆盖，重复记账存量 25 条未增；UKI v4/FD 复算与授权绑定一致、v5 未替换 v4，R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 779 包，均为转达未本地复核原文）。依据 [CONSISTENCY_V104_2026-12-25.md](docs/audit/CONSISTENCY_V104_2026-12-25.md)（`8b42be68…45e4`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 备份恢复演练 + FD/UKI 内存布局 dry-run 批量记账（append-only）

- 备份恢复演练落盘完成（主机侧实测：B 集与异地 A 集加密件 VM 副本均可解密、明文流式哈希未落盘，B 集 5/5、A 集 7/7 与登记一致；Drive 本次未回读、真机恢复零演练、口令单副本、userdata 核心集仍缺）。依据 [RESTORE_DRILL_2026-12-25.md](docs/recovery/RESTORE_DRILL_2026-12-25.md)（`794bb32c…d3765`）。三门/NO-GO 不变，未碰设备。
- FD/UKI 内存布局 dry-run 落盘完成（静态实读+样本依据：FD/Kernel/DXE Heap/splash 与样本 reserved 44+2 项无冲突性重叠、仅两处同区两名；容量非约束，运行时落位与内存图未知，FD 无余量）。依据 [MEMORY_LAYOUT_DRYRUN_2026-12-25.md](docs/boot-chain/MEMORY_LAYOUT_DRYRUN_2026-12-25.md)（`3279e68b…95f6`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 Drive 回读校验补节批量记账（append-only）

- Drive 回读校验补节落盘完成（主机侧实测：异地 A 集与 B 集两件 Drive 私有加密件实际回读流式哈希，回读哈希/Drive 元数据 `sha256Checksum`/登记哈希三方一致、大小一致 2/2，`shared=false`、未入回收站，未落盘副本、未解密；关闭「Drive 副本未本次回读」残余，真机恢复零演练、口令单副本、userdata 核心集仍缺、手机 B 集明文待删不变）。依据 [RESTORE_DRILL_2026-12-25.md](docs/recovery/RESTORE_DRILL_2026-12-25.md) §4（`4b2cd418…7240`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 探针第一段主机接入包批量记账（append-only）

- 探针第一段主机接入包落盘完成（文档预备、未执行：主机要求、官方 platform-tools+哈希核对、USB 驱动/udev、Tailscale+SSH 只认密钥远程陪跑、载荷传输后现场复核 3,645,440 B/`64ae5dd9…31178`、预检清单与执行包 §2 同口径、判读回退摘要；不新增授权，执行仍以执行包为准）。依据 [PROBE_STAGE1_HOST_SETUP_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_HOST_SETUP_2026-12-25.md)（`a8f2c4b9…75a0`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 18 点晚间小结批量记账（append-only）

- 18 点晚间小结落盘完成（卡点只剩真机：探针第一段已授权待电脑执行、第二段未授权；DSH 独立审查后转向实质项，恢复演练+Drive 回读通过、内存布局 dry-run 无冲突、主机接入包就绪；研究包当时 783 条目，伊蕾娜三线结论未回；待用户事项与待拍板 13 项在册）。依据 [SUMMARY_1800_2026-12-25.md](docs/SUMMARY_1800_2026-12-25.md)（`d8a9751b…aaf6`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 主机接入包 DSH 审查补节批量记账（append-only）

- 主机接入包 §7 补节落盘完成（手机 DSH 只读审查适用项：借机管理员/受管机确认、Tailscale 临时授权+ACL、事后清理、本地中止权与断链自动停、命令白名单禁 flash 先 dry-run、`getvar unlocked`/`anti` 只读基线建议且冲突以执行包为准、USB 直连非 hub 单设备、证据链归档留存；Knox/FRP 不适用不采；不新增授权）。依据 [PROBE_STAGE1_HOST_SETUP_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_HOST_SETUP_2026-12-25.md) §7（`cb244109…9829`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 RAS/SError 深查批量记账（append-only）

- 伊蕾娜 RAS/SError 深查落盘完成（转达未本地复核原文，结论 105→106 份、汇总 3195 行；推断主敌同步 SEA `0x96000010` panic EL1 不可恢复、kernel-first DT `arm,ras` 不造 HEST/BERT/GHES 空表、SM8735 record 数/FHI/Gunyah 查不到禁抄 EVK、LPDDR ECC 不报、QEMU soft 验收不真机注入；本地 pstore 双 guard 已定版、探针判读不变、watchdog reserved 未实施、RAS 不进分级）。依据 [ELAINA_RAS_SERROR_DEEP_2026-12-25.md](docs/ELAINA_RAS_SERROR_DEEP_2026-12-25.md)（`d58df50c…7eb2`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 TPM 深查 + 探针第二段 USB 预备清单批量记账（append-only）

- 伊蕾娜 TPM/measured boot 深查落盘完成（转达未本地复核原文，结论 106→107 份；推断无可用 TPM 不 PCR sealing、QTEE TA 前置 dTPM/fTPM、tpm_qcom v6 未合、手机接口/Mu Tcg2 查不到、AVB≠PCR、替代 LUKS 口令；本地 SiPolicy 探针期 A、签名 (a) 与 SB/TPM 不混、ESP 文件权威、LUKS 未立项）。依据 [ELAINA_TPM_MEASURED_BOOT_DEEP_2026-12-25.md](docs/ELAINA_TPM_MEASURED_BOOT_DEEP_2026-12-25.md)（`ab6bf6d4…21d3`）。探针第二段 USB 介质预备清单落盘完成（文档预备未制备未执行：授权绑 v4 全哈希+`panic=` 秒数、唯一登记 U 盘 FAT32 仅 BOOTAA64.EFI、F-4 永不选、强标记 gadget+SSH）。依据 [PROBE_STAGE2_USB_PREP_2026-12-25.md](docs/boot-chain/PROBE_STAGE2_USB_PREP_2026-12-25.md)（`8e895a48…efc7`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜 initramfs/UKI 构建与固件加载深查批量记账（append-only）

- 伊蕾娜 initramfs/UKI 构建深查落盘完成（转达未本地复核原文，结论 107→108 份；NixOS 26.11 只 systemd-initrd、推断裁剪+zstd+真 UKI 自研重打包、onyx 闭环先例查不到、SoC built-in/UFS·USB·根 FS 进 initrd、includeDefault=false 最小；本地 UKI v4 无 `.dtb` 段 DT 唯一固件来源定版、转达单 dtb 冲突不采、L0 89 件闭包现行口径）。依据 [ELAINA_INITRAMFS_UKI_DEEP_2026-12-25.md](docs/ELAINA_INITRAMFS_UKI_DEEP_2026-12-25.md)（`7a7247b3…d0a2`）。伊蕾娜固件加载深查落盘完成（转达未本地复核原文，结论 108→109 份、汇总 3265 行；loader 不验签 PAS 验、sysfs fallback 须关 60 秒超时掩盖、GPU 三件套、dtb co-firmware、推断零分发 Tier1 三件套、sm8735/A825 查不到；本地 R-070 未满足、固件零分发、WCN7750 口径优先）。依据 [ELAINA_FIRMWARE_LOADING_DEEP_2026-12-25.md](docs/ELAINA_FIRMWARE_LOADING_DEEP_2026-12-25.md)（`5af77ca0…9e2`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜根文件系统深查批量记账（append-only）

- 伊蕾娜根文件系统深查落盘完成（转达未本地复核原文，结论 109→110 份、汇总 3297 行；推断落点整块 userdata/切尾部新 GPT/外置不借 super、首阶段 ext4 f2fs 第二阶段、不复用 HyperOS 加密独立 LUKS2 或不加密、dm-verity 只读完整性非可信启动、SM8735 UFS/LUN 布局查不到；本地 super 尾部 3.5 GiB 禁用、分区仅设计 ESP 1 GiB+linux 64 GiB PL-01..09 无一满足、userdata 核心集未采、不构成 GPT 授权）。依据 [ELAINA_ROOTFS_DEEP_2026-12-25.md](docs/ELAINA_ROOTFS_DEEP_2026-12-25.md)（`d81c07bf…70ba`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 探针证据归档合成演练批量记账（append-only）

- 探针证据归档合成演练落盘完成（主机侧合成自测 23/23 PASS，未碰设备；当日七类子目录+MANIFEST/SHA256SUMS、篡改/缺件/多件全检出、判读字段与执行包 §4 同口径、弱/FAIL/INCONCLUSIVE/HARD_STOP 证据 retention=keep 删除门 fail-closed；与 probe-evidence-pack.py 分工，合成不证明 UEFI 执行、不升级判读）。依据 [PROBE_EVIDENCE_ARCHIVE_2026-12-25.md](docs/boot-chain/PROBE_EVIDENCE_ARCHIVE_2026-12-25.md)（`12fe9e10…e4cf`）、`scripts/probe-evidence-archive-synth.py`（`f4dfae39…f00b`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜图形用户态深查批量记账（append-only）

- 伊蕾娜图形用户态深查落盘完成（转达未本地复核原文，结论 110→111 份、汇总 3326 行；Mesa 26.3.3 无 A825 推断首正式 27.0 约 2027-02、NixOS 26.11 stock 无 A825、推断 phoc/Phosh 首选瓶颈 DPU/DSI/panel、onyx LTPS 不按 LTPO、DDIC/DSC/TE 查不到、社区 KGSL≠msm 原生；本地 overlay 草案未接线 M0 未定、面板已闭合 DDIC 未定不采天马说、触控 NT38771 已定、GPU L0 OUT）。依据 [ELAINA_GRAPHICS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GRAPHICS_USERSPACE_DEEP_2026-12-25.md)（`67cffa2b…c9d`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜音频用户态深查批量记账（append-only）

- 伊蕾娜音频用户态深查落盘完成（转达未本地复核原文，结论 111→112 份、汇总 3353 行；PipeWire+WirePlumber+UCM2/ACP 路径、machine/DT/topology/UCM 三件套一致、不消费 ACDB、蓝牙非 A2DP 阻塞 offload 无等价、LE Audio 实验、验收 G0→G7 通话最后；本地 WCD9378 拓扑已定版、H-PD-2 BLOCKED 音频 L2 OUT、WCN7750 已定）。依据 [ELAINA_AUDIO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_AUDIO_USERSPACE_DEEP_2026-12-25.md)（`a7c4e5f2…a062`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜网络、输入用户态深查批量记账（append-only）

- 伊蕾娜网络用户态深查落盘完成（转达未本地复核原文，结论 112→113 份；推断用户态非瓶颈墙在芯片/board/QRTR/IPA/EFS/IMS、NM+wpa 生态 iwd experimental、MM MSSS 单活跃非 DSDS、芯片转达侧查不到、六级分开验收；本地 WCN7750+icnss2 已定 786x 不采、WiFi 基线 75 件固件五件未决 R-070 未满足、基带六门语音排除、B 集已加密上云回读一致）。依据 [ELAINA_NETWORK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NETWORK_USERSPACE_DEEP_2026-12-25.md)（`dc9dd1fa…4810`）。伊蕾娜输入用户态深查落盘完成（转达未本地复核原文，结论 113→114 份、汇总 3386 行；libinput 触摸屏不手势透传掌拒靠固件 MT_TOOL_PALM、推断 Phosh/phoc 基线中文 Plasma、480 采样≠报点、IC 转达侧查不到；本地 NT38771+THP 已定、tm/csot 待 GPIO27、触控 L0 OUT/L1 预备）。依据 [ELAINA_INPUT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_INPUT_USERSPACE_DEEP_2026-12-25.md)（`8a0b258d…0e76`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜相机用户态深查批量记账（append-only）

- 伊蕾娜相机用户态深查落盘完成（转达未本地复核原文，结论 114→115 份、汇总 3409 行；libcamera simple+Soft ISP 可用 camss 专用未合入、libcamera→PipeWire 成型、Soft AE/AWB 有 AF 缺无 tuning 偏绿、三摄驱动/tuning/SM8735 CAMSS 查不到、推断首期单摄 720/1080 预览通话、验收 L0→L6；本地 IMX882/OV08F/OV20B40 双供、闭包 67 件、RAW 后置可用相机排除）。依据 [ELAINA_CAMERA_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CAMERA_USERSPACE_DEEP_2026-12-25.md)（`5f80ce2d…d4c`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜传感器、电源、视频用户态深查批量记账（append-only）

- 伊蕾娜传感器用户态深查落盘完成（转达未本地复核原文，结论 115→116 份；SSC→libssc→proxy 3.9→D-Bus 四类陀螺/气压/步数无、GeoClue 2.8、芯片/registry 查不到；本地 H-PD-2 BLOCKED、传感器 L2 可预备 L0 OUT）。依据 [ELAINA_SENSORS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SENSORS_USERSPACE_DEEP_2026-12-25.md)（`4be4a3ed…3cd`）。伊蕾娜电源用户态深查落盘完成（转达未本地复核原文，结论 116→117 份；UPower 可用 ppd ARM placeholder 无效果、推断 schedutil+EAS 封顶、停充阈值/MCA 查不到；本地 battery-guard 未武装、快充 OUT）。依据 [ELAINA_POWER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_POWER_USERSPACE_DEEP_2026-12-25.md)（`0176cd9f…658`）。伊蕾娜视频用户态深查落盘完成（转达未本地复核原文，结论 117→118 份、汇总 3442 行；venus/iris stateful GStreamer 先验 VA-API qcom-va 桥、AV1 只解、VPU/PAS 查不到；本地 iris 未立项 R-070 未满足）。依据 [ELAINA_VIDEO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_USERSPACE_DEEP_2026-12-25.md)（`d7613bba…56c`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜生物识别用户态深查批量记账（append-only）

- 伊蕾娜生物识别用户态深查落盘完成（转达未本地复核原文，结论 118→119 份、汇总 3461 行；libfprint/fprintd/PAM 成熟 NixOS 一等、无屏下光学/Qualcomm 支持屏下无成功先例、模板不出 TEE 拷 HyperOS 不成立、howdy 照片级不支持 libcamera 不适用、供应商/总线/TA 转达侧查不到；本地 Goodix FOD+jiiov 双 HAL、本机装配未知、指纹排除不立项）。依据 [ELAINA_BIOMETRICS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BIOMETRICS_USERSPACE_DEEP_2026-12-25.md)（`d2c461f9…dad2f`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜固件更新用户态深查批量记账（append-only）

- 伊蕾娜固件更新用户态深查落盘完成（转达未本地复核原文，结论 119→120 份、汇总 3482 行；推断双 OS 单权威 HyperOS 唯一管 vendor 固件 fwupd 只盘点、fwupd 不创造可更新性需 ESRT/capsule/LVFS、Mu v4.2 无 SB onyx Linux 未通、capsule/ESRT 查不到；本地 ESP 文件权威、capsule 非目标 F-4 永不选、SiPolicy 探针期 A）。依据 [ELAINA_FWUPD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FWUPD_USERSPACE_DEEP_2026-12-25.md)（`d232a15a…560b`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜蓝牙用户态深查批量记账（append-only）

- 伊蕾娜蓝牙用户态深查落盘完成（转达未本地复核原文，结论 120→121 份、汇总 3502 行；BlueZ/PipeWire 成熟墙在 hci/固件/BD/IBS/coex、LE Audio experimental 首期 A2DP/HFP、宣称 6.0/5.4 不一致不反推芯片、芯片/固件/BD/UART/coex 转达侧查不到；本地 WCN7750 已定、orn*10 供给已闭、btqca load_uA=0 TODO、蓝牙 L2 预备）。依据 [ELAINA_BLUETOOTH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BLUETOOTH_USERSPACE_DEEP_2026-12-25.md)（`14a4d01b…e41f`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜存储用户态深查批量记账（append-only）

- 伊蕾娜存储用户态深查落盘完成（转达未本地复核原文，结论 121→122 份、汇总 3519 行；周 fstrim 不同步 discard、ext4 基线 btrfs 实验 f2fs 对照、udisks 不决策 automount 内部 UFS 需防线、料号/discard 粒度查不到；本地 ext4 首阶段、分区仅设计 PL 无一满足、super 尾部禁用）。依据 [ELAINA_STORAGE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_STORAGE_USERSPACE_DEEP_2026-12-25.md)（`c3434277…544f`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜时间同步用户态深查批量记账（append-only）

- 伊蕾娜时间同步用户态深查落盘完成（转达未本地复核原文，结论 122→123 份、汇总 3535 行；chrony 优于 timesyncd 离线回退须补、RTC 存 UTC 时区各存、首启时间下限证书先爆、offset/alarm 查不到；本地 RTC 可读性未知 offset 未定版）。依据 [ELAINA_TIME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TIME_USERSPACE_DEEP_2026-12-25.md)（`b5e0f0c1…3abc`）。三门/NO-GO 不变，未碰设备。

## 2026-12-25 伊蕾娜备份用户态深查批量记账（append-only）

- 伊蕾娜备份用户态深查落盘完成（转达未本地复核原文，结论 123→124 份、汇总 3551 行；世代/快照/OTA 三层互不替代、restic/borg 1.4 SSH、不备 store 备 flake/persist/ESP、密钥 escrow 分离；本地 ★A/B 已加密上云回读、userdata 未采口令单副本）。依据 [ELAINA_BACKUP_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BACKUP_USERSPACE_DEEP_2026-12-25.md)（`f8686721…bc86`）。三门/NO-GO 不变，未碰设备。
- 研究包指针更新：806 条目（805+备份用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 805 登记）。

## 2026-12-25 伊蕾娜日志用户态深查批量记账（append-only）

- 伊蕾娜日志用户态深查落盘完成（转达未本地复核原文，结论 124→125 份、汇总 3568 行；用户态成熟墙在保留/reset/内存图、journald persistent 双上限转发关脱敏、动态 ramoops 合入查不到、禁写 HyperOS 先取证；本地 pstore 双 guard 定版、ramoops 同址样本、探针证据归档演练）。依据 [ELAINA_LOG_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LOG_USERSPACE_DEEP_2026-12-25.md)（`a8e9c387…3eec`）。三门/NO-GO 不变，未碰设备。
- 研究包指针更新：807 条目（806+日志用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 806 登记）。

## 2026-12-25 伊蕾娜安全用户态深查批量记账（append-only）

- 伊蕾娜安全用户态深查落盘完成（转达未本地复核原文，结论 125→126 份、汇总 3584 行；AppArmor/Landlock 优先 SELinux 远期、NixOS MAC 非开箱、沙箱默认关覆盖低、补不了启动/LUKS/root；本地 LSM bpf-only/SiPolicy A/签名 (a) 定版）。依据 [ELAINA_SECURITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SECURITY_USERSPACE_DEEP_2026-12-25.md)（`c24966ff…db47`）。三门/NO-GO 不变，未碰设备。
- 研究包指针更新：808 条目（807+安全用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 807 登记）。

## 2026-12-25 伊蕾娜应用生态用户态深查批量记账（append-only）

- 伊蕾娜应用生态用户态深查落盘完成（转达未本地复核原文，结论 126→127 份、汇总 3601 行；应用非主阻塞离线优先、nixpkgs/Flatpak/Waydroid 分工、aarch64 非障碍、中文高风险 Waydroid 内核查不到、推送非 Android 等价；本地用户态非瓶颈、中文输入风险登记）。依据 [ELAINA_APPS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_APPS_USERSPACE_DEEP_2026-12-25.md)（`bbf23662…bfbe`）。三门/NO-GO 不变，未碰设备。
- 研究包指针更新：809 条目（808+应用生态用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 808 登记）。

## 2026-12-25 伊蕾娜通知用户态深查批量记账（append-only）

- 伊蕾娜通知用户态深查落盘完成（转达未本地复核原文，结论 127→128 份、汇总 3618 行；成熟拼图门槛硬件/suspend、suspend 推送不可达、勿扰三套默认放行、PMIC/马达/AOD 查不到；本地 suspend 默认禁用、震动双供、flash 电流登记）。依据 [ELAINA_NOTIFICATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NOTIFICATION_USERSPACE_DEEP_2026-12-25.md)（`3c6eddde…88a5`）。三门/NO-GO 不变，未碰设备。
- 研究包指针更新：810 条目（809+通知用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 809 登记）。

## 2026-12-25 伊蕾娜远程访问+无障碍用户态深查批量记账（append-only）

- 伊蕾娜远程访问用户态深查落盘完成（转达未本地复核原文，结论 128→129 份；console→USB→受限 LAN→WG/Tailscale 二选一不开放公网、CGNAT 入站不可达、无 TPM/SB 时 LUKS 为根私钥不进 store/ESP；本地 SSH 只走 tailnet、suspend 禁用、LUKS 未立项）。依据 [ELAINA_REMOTE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_REMOTE_USERSPACE_DEEP_2026-12-25.md)（`283cb8d1…bbe7`）。三门/NO-GO 不变，未碰设备。
- 伊蕾娜无障碍用户态深查落盘完成（转达未本地复核原文，结论 129→130 份、汇总 3652 行；AT-SPI2/Orca 成熟缺 TalkBack 式手势层、中文语音 sherpa-onnx+Fcitx5；本地 phoc/Phosh 登记、触控 L1 预备、无障碍未立项）。依据 [ELAINA_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md)（`fb401e42…573a`）。三门/NO-GO 不变，未碰设备。
- 研究包指针更新：812 条目（810+远程访问+无障碍用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 810 登记）。

## 2026-12-25 伊蕾娜剪贴板共享用户态深查记账（append-only）

- 伊蕾娜剪贴板共享用户态深查落盘完成（转达未本地复核原文，结论 130→131 份、汇总 3670 行；与 SM8735 解耦、历史需 data-control、无 Share portal/Sheet、局域网 SFTP/SSHFS、HyperOS FBE 不可直挂；本地 FBE 不复用、独立交换区未立项）。依据 [ELAINA_CLIPBOARD_SHARE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CLIPBOARD_SHARE_USERSPACE_DEEP_2026-12-25.md)（`ecd2f79d…8b03`）。三门/NO-GO 不变，未碰设备。
- 研究包指针更新：813 条目（812+剪贴板共享用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 812 登记）。

## 2026-12-25 伊蕾娜国际化用户态深查记账（append-only）

- 伊蕾娜国际化用户态深查落盘完成（转达未本地复核原文，结论 131→132 份、汇总 3687 行；Noto CJK SC+emoji 基线 MiSans 不进镜像、Fcitx5/IBus 成熟竖屏 OSK 中文短板、locale zh_CN+英文回退、initramfs/TTY 中文不可行；本地中文输入高风险、RTC 约定未知）。依据 [ELAINA_I18N_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_I18N_USERSPACE_DEEP_2026-12-25.md)（`3a9b5a09…1dd`）。三门/NO-GO 不变，未碰设备。
- 研究包指针更新：814 条目（813+国际化用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 813 登记）。

## 2026-12-25 伊蕾娜容器用户态深查记账（append-only）

- 伊蕾娜容器用户态深查落盘完成（转达未本地复核原文，结论 132→133 份、汇总 3706 行；Podman/nspawn/Waydroid 分工、瓶颈内核 USER_NS/cgroups/binder、隔离补不了 ESP/无 SB、Waydroid 硬依赖 Wayland 后段；本地 6.6.77 GKI、USER_NS/PID_NS 黑名单、Waydroid 未立项）。依据 [ELAINA_CONTAINER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CONTAINER_USERSPACE_DEEP_2026-12-25.md)（`c86844f0…0b6d`）。三门/NO-GO 不变，未碰设备。
- 研究包指针更新：815 条目（814+容器用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 814 登记）。

## 2026-12-25 伊蕾娜游戏用户态深查记账（append-only）

- 伊蕾娜游戏用户态深查落盘完成（转达未本地复核原文，结论 133→134 份、汇总 3724 行；四道门 MSM/A825 固件/Turnip/Steam 4K 页、Proton 需 FEX、模拟器三档、反作弊逐游戏 opt-in 内核级无解；本地 Mesa M0 未定、GPU L0 OUT）。依据 [ELAINA_GAMING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GAMING_USERSPACE_DEEP_2026-12-25.md)（`ee8bb38b…4415`）。三门/NO-GO 不变，未碰设备。
- 研究包指针更新：816 条目（815+游戏用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 815 登记）。

- [x] 伊蕾娜办公用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 135 份、汇总 3742 行）；办公未立项，三门/NO-GO 不变。

- [x] 伊蕾娜开发用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 136 份、汇总 3759 行）；builder 待拍板、开发未立项，三门/NO-GO 不变。

- [x] 伊蕾娜媒体用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 137 份、汇总 3777 行）；媒体未立项，三门/NO-GO 不变。
- 研究包指针更新：819 条目（818+媒体用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 818 登记）。

- [x] 伊蕾娜导航用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 138 份、汇总 3794 行）；导航未立项，三门/NO-GO 不变。
- 研究包指针更新：820 条目（819+导航用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 819 登记）。

- [x] 伊蕾娜通信用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 139 份、汇总 3812 行）；通信未立项，三门/NO-GO 不变。
- 研究包指针更新：821 条目（820+通信用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 820 登记）。

- [x] 伊蕾娜健康与穿戴用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 140 份、汇总 3829 行）；健康与穿戴未立项，三门/NO-GO 不变。
- 研究包指针更新：822 条目（821+健康与穿戴用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 821 登记）。

- [x] 伊蕾娜支付与金融用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 141 份、汇总 3845 行）；支付与金融未立项，三门/NO-GO 不变。
- 研究包指针更新：823 条目（822+支付与金融用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 822 登记）。

- [x] 伊蕾娜阅读与教育用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 142 份、汇总 3861 行）；阅读与教育未立项，三门/NO-GO 不变。
- 研究包指针更新：824 条目（823+阅读与教育用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 823 登记）。

- [x] 伊蕾娜创作用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 143 份、汇总 3878 行）；创作未立项，三门/NO-GO 不变。
- 研究包指针更新：825 条目（824+创作用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 824 登记）。

- [x] 伊蕾娜生活服务与出行用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 144 份、汇总 3894 行）；生活服务与出行未立项，三门/NO-GO 不变。
- 研究包指针更新：826 条目（825+生活服务与出行用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 825 登记）。

- [x] 技术交接文档落盘记账（2026-12-25 晚间，553 行，`a678ed3b…6c9a`）；仅整理既有资料，三门/NO-GO 不变。
- 研究包指针更新：827 条目（826+技术交接文档，含本批回填；整包哈希以当批汇报为准，取代 826 登记）。

- [x] 伊蕾娜 AI 助手用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 145 份、汇总 3911 行）；AI 助手未立项，三门/NO-GO 不变。
- [x] 伊蕾娜日历任务与联系人用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 146 份、汇总 3927 行）；PIM 未立项，三门/NO-GO 不变。
- 研究包指针更新：829 条目（827+AI 助手与日历任务联系人用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 827 登记）。

- [x] 伊蕾娜摄影与相册用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 147 份、汇总 3943 行）；摄影与相册未立项，三门/NO-GO 不变。
- 研究包指针更新：830 条目（829+摄影与相册用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 829 登记）。

- [x] 伊蕾娜笔记与文档用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 148 份、汇总 3959 行）；笔记与文档未立项，三门/NO-GO 不变。
- 研究包指针更新：831 条目（830+笔记与文档用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 830 登记）。

- [x] 伊蕾娜文件管理用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 149 份、汇总 3977 行）；文件管理未立项，三门/NO-GO 不变。
- 研究包指针更新：832 条目（831+文件管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 831 登记）。

- [x] 伊蕾娜视频播放用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 150 份、汇总 3993 行）；视频播放未立项，三门/NO-GO 不变。
- 研究包指针更新：833 条目（832+视频播放用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 832 登记）。

- [x] 伊蕾娜浏览器用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 151 份、汇总 4008 行）；浏览器未立项，三门/NO-GO 不变。
- 研究包指针更新：834 条目（833+浏览器用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 833 登记）。

- [x] 伊蕾娜音乐与音频用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 152 份、汇总 4024 行）；音乐与音频未立项，三门/NO-GO 不变。
- 研究包指针更新：835 条目（834+音乐与音频用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 834 登记）。

- [x] 伊蕾娜主屏启动器用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 153 份、汇总 4040 行）；主屏启动器未立项，三门/NO-GO 不变。
- 研究包指针更新：836 条目（835+主屏启动器用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 835 登记）。

- [x] 伊蕾娜系统设置与个性化用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 154 份、汇总 4056 行）；系统设置未立项，三门/NO-GO 不变。
- 研究包指针更新：837 条目（836+系统设置与个性化用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 836 登记）。

- [x] 伊蕾娜应用商店与软件更新用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 155 份、汇总 4071 行）；应用商店未立项，三门/NO-GO 不变。
- 研究包指针更新：838 条目（837+应用商店与软件更新用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 837 登记）。

- [x] 伊蕾娜输入法与键盘用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 156 份、汇总 4087 行）；输入法未立项，三门/NO-GO 不变。
- 研究包指针更新：839 条目（838+输入法与键盘用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 838 登记）。

- [x] 伊蕾娜密码与密钥管理用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 157 份、汇总 4103 行）；密码管理未立项，三门/NO-GO 不变。
- 研究包指针更新：840 条目（839+密码与密钥管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 839 登记）。

- [x] 伊蕾娜电话与短信用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 158 份、汇总 4119 行）；电话短信未立项，三门/NO-GO 不变。
- 研究包指针更新：841 条目（840+电话与短信用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 840 登记）。

- [x] 伊蕾娜智能家居与物联网用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 159 份、汇总 4135 行）；智能家居未立项，三门/NO-GO 不变。
- 研究包指针更新：842 条目（841+智能家居与物联网用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 841 登记）。

- [x] 伊蕾娜天气、时钟与小组件用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 160 份、汇总 4151 行）；天气时钟未立项，三门/NO-GO 不变。
- 研究包指针更新：843 条目（842+天气、时钟与小组件用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 842 登记）。

- [x] 伊蕾娜终端与 Shell 用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 161 份、汇总 4167 行）；终端 Shell 未立项，三门/NO-GO 不变。
- 研究包指针更新：844 条目（843+终端与 Shell 用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 843 登记）。

- [x] 伊蕾娜扫码与二维码用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 162 份、汇总 4185 行）；扫码二维码未立项，三门/NO-GO 不变。
- 研究包指针更新：845 条目（844+扫码与二维码用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 844 登记）。

- [x] 伊蕾娜运动与健身记录用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 163 份、汇总 4202 行）；运动健身未立项，三门/NO-GO 不变。
- 研究包指针更新：846 条目（845+运动与健身记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 845 登记）。

- [x] 伊蕾娜计算器与小工具用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 164 份、汇总 4219 行）；小工具未立项，三门/NO-GO 不变。
- 研究包指针更新：847 条目（846+计算器与小工具用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 846 登记）。

- [x] 伊蕾娜桌面模式与外接显示用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 165 份、汇总 4236 行）；桌面模式未立项，三门/NO-GO 不变。
- 研究包指针更新：848 条目（847+桌面模式与外接显示用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 847 登记）。

- [x] 伊蕾娜语音备忘录音用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 166 份、汇总 4252 行）；语音备忘未立项，三门/NO-GO 不变。
- 研究包指针更新：849 条目（848+语音备忘录音用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 848 登记）。

- [x] 伊蕾娜壁纸与锁屏个性化用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 167 份、汇总 4268 行）；壁纸锁屏未立项，三门/NO-GO 不变。
- 研究包指针更新：850 条目（849+壁纸与锁屏个性化用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 849 登记）。

- [x] 伊蕾娜游戏模式与性能调度用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 168 份、汇总 4284 行）；游戏模式未立项，三门/NO-GO 不变。
- 研究包指针更新：851 条目（850+游戏模式与性能调度用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 850 登记）。

- [x] 伊蕾娜多用户与访客模式用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 169 份、汇总 4300 行）；多用户访客未立项，三门/NO-GO 不变。
- 研究包指针更新：852 条目（851+多用户与访客模式用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 851 登记）。

- [x] 伊蕾娜截图与录屏用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 170 份、汇总 4317 行）；截图录屏未立项，三门/NO-GO 不变。
- 研究包指针更新：853 条目（852+截图与录屏用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 852 登记）。

- [x] 伊蕾娜分屏与多窗口用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 171 份、汇总 4334 行）；分屏多窗口未立项，三门/NO-GO 不变。
- 研究包指针更新：854 条目（853+分屏与多窗口用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 853 登记）。

- [x] 伊蕾娜查找设备与防丢失用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 172 份、汇总 4350 行）；查找防丢失未立项，三门/NO-GO 不变。
- 研究包指针更新：855 条目（854+查找设备与防丢失用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 854 登记）。

- [x] 伊蕾娜快捷方式与自动化用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 173 份、汇总 4367 行）；快捷自动化未立项，三门/NO-GO 不变。
- 研究包指针更新：856 条目（855+快捷方式与自动化用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 855 登记）。

- [x] 伊蕾娜应用双开与工作资料用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 174 份、汇总 4383 行）；应用双开未立项，三门/NO-GO 不变。
- 研究包指针更新：857 条目（856+应用双开与工作资料用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 856 登记）。

- [x] 伊蕾娜显示色彩与护眼用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 175 份、汇总 4400 行）；显示色彩护眼未立项，三门/NO-GO 不变。
- 研究包指针更新：858 条目（857+显示色彩与护眼用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 857 登记）。

- [x] 伊蕾娜手势与按键用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 176 份、汇总 4416 行）；手势按键未立项，三门/NO-GO 不变。
- 研究包指针更新：859 条目（858+手势与按键用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 858 登记）。

- [x] 伊蕾娜字体与排版用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 177 份、汇总 4432 行）；字体排版未立项，三门/NO-GO 不变。
- 研究包指针更新：860 条目（859+字体与排版用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 859 登记）。

- [x] 伊蕾娜铃声与震动反馈用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 178 份、汇总 4448 行）；铃声震动未立项，三门/NO-GO 不变。
- 研究包指针更新：861 条目（860+铃声与震动反馈用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 860 登记）。

- [x] 伊蕾娜全局搜索用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 179 份、汇总 4464 行）；全局搜索未立项，三门/NO-GO 不变。
- 研究包指针更新：862 条目（861+全局搜索用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 861 登记）。

- [x] 伊蕾娜主题与图标用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 180 份、汇总 4480 行）；主题图标未立项，三门/NO-GO 不变。
- 研究包指针更新：863 条目（862+主题与图标用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 862 登记）。

- [x] 伊蕾娜状态栏与通知中心用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 181 份、汇总 4496 行）；状态栏通知未立项，三门/NO-GO 不变。
- 研究包指针更新：864 条目（863+状态栏与通知中心用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 863 登记）。

- [x] 伊蕾娜电池与充电管理用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 182 份、汇总 4512 行）；电池充电用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：865 条目（864+电池与充电管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 864 登记）。

- [x] 伊蕾娜应用权限与隐私指示器用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 183 份、汇总 4528 行）；权限隐私用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：866 条目（865+应用权限与隐私指示器用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 865 登记）。

- [x] 伊蕾娜存储管理与清理用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 184 份、汇总 4544 行）；存储清理用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：867 条目（866+存储管理与清理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 866 登记）。

- [x] 伊蕾娜亮度与自动亮度用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 185 份、汇总 4559 行）；亮度用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：868 条目（867+亮度与自动亮度用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 867 登记）。

- [x] 伊蕾娜屏幕旋转与方向锁定用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 186 份、汇总 4574 行）；旋转用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：869 条目（868+屏幕旋转与方向锁定用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 868 登记）。

- [x] 伊蕾娜飞行模式与网络切换用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 187 份、汇总 4589 行）；飞行模式用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：870 条目（869+飞行模式与网络切换用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 869 登记）。

- [x] 伊蕾娜音量与音频输出切换用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 188 份、汇总 4604 行）；音量音频用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：871 条目（870+音量与音频输出切换用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 870 登记）。

- [x] 伊蕾娜锁屏与解锁用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 189 份、汇总 4619 行）；锁屏解锁用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：872 条目（871+锁屏与解锁用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 871 登记）。

- [x] 伊蕾娜 VPN 与代理用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 190 份、汇总 4634 行）；VPN 代理用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：873 条目（872+VPN 与代理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 872 登记）。

- [x] 伊蕾娜勿扰与专注模式用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 191 份、汇总 4649 行）；勿扰专注用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：874 条目（873+勿扰与专注模式用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 873 登记）。

- [x] 伊蕾娜蓝牙配对与连接管理用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 192 份、汇总 4664 行）；蓝牙配对用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：875 条目（874+蓝牙配对与连接管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 874 登记）。

- [x] 伊蕾娜 Wi-Fi 连接管理用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 193 份、汇总 4679 行）；Wi-Fi 连接管理用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：876 条目（875+Wi-Fi 连接管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 875 登记）。

- [x] 伊蕾娜移动数据与 SIM 管理用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 194 份、汇总 4694 行）；移动数据 SIM 用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：877 条目（876+移动数据与 SIM 管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 876 登记）。

- [x] 伊蕾娜热点与共享网络用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 195 份、汇总 4709 行）；热点共享用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：878 条目（877+热点与共享网络用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 877 登记）。

- [x] 伊蕾娜 USB 连接模式用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 196 份、汇总 4724 行）；USB 连接模式用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：879 条目（878+USB 连接模式用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 878 登记）。

- [x] 伊蕾娜账号与同步用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 197 份、汇总 4739 行）；账号同步用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：880 条目（879+账号与同步用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 879 登记）。

- [x] 伊蕾娜位置定位权限用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 198 份、汇总 4754 行）；位置定位权限用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：881 条目（880+位置定位权限用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 880 登记）。

- [x] 伊蕾娜设备管理与企业管控用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 199 份、汇总 4769 行）；设备管理企业管控用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：882 条目（881+设备管理与企业管控用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 881 登记）。

- [x] 伊蕾娜屏幕使用时间与数字健康用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 200 份、汇总 4782 行）；屏幕使用时间数字健康用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：883 条目（882+屏幕使用时间与数字健康用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 882 登记）。

- [x] 伊蕾娜键鼠与外设用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 201 份、汇总 4795 行）；键鼠外设用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：884 条目（883+键鼠与外设用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 883 登记）。

- [x] 伊蕾娜家长控制用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 202 份、汇总 4808 行）；家长控制用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：885 条目（884+家长控制用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 884 登记）。

- [x] 伊蕾娜系统监控诊断用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 203 份、汇总 4821 行）；系统监控诊断用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：886 条目（885+系统监控诊断用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 885 登记）。

- [x] 伊蕾娜文件压缩归档校验用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 204 份、汇总 4834 行）；文件压缩归档校验用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：887 条目（886+文件压缩归档校验用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 886 登记）。

- [x] 伊蕾娜远程桌面远程协助用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 205 份、汇总 4847 行）；远程桌面远程协助用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：888 条目（887+远程桌面远程协助用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 887 登记）。

- [x] 伊蕾娜打印扫描用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 206 份、汇总 4860 行）；打印扫描用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：889 条目（888+打印扫描用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 888 登记）。

- [x] 伊蕾娜任务管理习惯用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 207 份、汇总 4873 行）；任务管理习惯用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：890 条目（889+任务管理习惯用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 889 登记）。

- [x] 伊蕾娜会议视频通话用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 208 份、汇总 4886 行）；会议视频通话用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：891 条目（890+会议视频通话用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 890 登记）。

- [x] 伊蕾娜思维导图白板用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 209 份、汇总 4899 行）；思维导图白板用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：892 条目（891+思维导图白板用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 891 登记）。

- [x] 伊蕾娜个人记账发票管理用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 210 份、汇总 4912 行）；个人记账发票管理用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：893 条目（892+个人记账发票管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 892 登记）。

- [x] 伊蕾娜翻译词典用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 211 份、汇总 4925 行）；翻译词典用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：894 条目（893+翻译词典用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 893 登记）。

- [x] 伊蕾娜日记手账用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 212 份、汇总 4938 行）；日记手账用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：895 条目（894+日记手账用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 894 登记）。

- [x] 伊蕾娜播客制作音频编辑用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 213 份、汇总 4951 行）；播客制作音频编辑用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：896 条目（895+播客制作音频编辑用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 895 登记）。

- [x] 伊蕾娜电子证件票夹用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 214 份、汇总 4964 行）；电子证件票夹用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：897 条目（896+电子证件票夹用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 896 登记）。

- [x] 伊蕾娜宠物植物养护用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 215 份、汇总 4977 行）；宠物植物养护用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：898 条目（897+宠物植物养护用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 897 登记）。

- [x] 伊蕾娜菜谱烹饪用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 216 份、汇总 4990 行）；菜谱烹饪用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：899 条目（898+菜谱烹饪用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 898 登记）。

- [x] 伊蕾娜家庭共享亲情关怀用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 217 份、汇总 5003 行）；家庭共享亲情关怀用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：900 条目（899+家庭共享亲情关怀用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 899 登记）。

- [x] 伊蕾娜车辆出行记录用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 218 份、汇总 5016 行）；车辆出行记录用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：901 条目（900+车辆出行记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 900 登记）。

- [x] 伊蕾娜儿童育儿用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 219 份、汇总 5029 行）；儿童育儿用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：902 条目（901+儿童育儿用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 901 登记）。

- [x] 伊蕾娜健身运动训练用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 220 份、汇总 5042 行）；健身运动训练用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：903 条目（902+健身运动训练用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 902 登记）。

- [x] 伊蕾娜医疗健康记录用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 221 份、汇总 5055 行）；医疗健康记录用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：904 条目（903+医疗健康记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 903 登记）。

- [x] 伊蕾娜睡眠作息用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 222 份、汇总 5068 行）；睡眠作息用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：905 条目（904+睡眠作息用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 904 登记）。

- [x] 伊蕾娜饮食营养记录用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 223 份、汇总 5081 行）；饮食营养记录用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：906 条目（905+饮食营养记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 905 登记）。

- [x] 伊蕾娜经期生殖健康记录用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 224 份、汇总 5094 行）；经期生殖健康记录用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：907 条目（906+经期生殖健康记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 906 登记）。

- [x] 伊蕾娜情绪心理健康用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 225 份、汇总 5107 行）；情绪心理健康用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：908 条目（907+情绪心理健康用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 907 登记）。

- [x] 伊蕾娜习惯打卡戒断用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 226 份、汇总 5120 行）；习惯打卡戒断用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：909 条目（908+习惯打卡戒断用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 908 登记）。

- [x] 伊蕾娜老年与无障碍关怀用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 227 份、汇总 5133 行）；老年与无障碍关怀用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：910 条目（909+老年与无障碍关怀用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 909 登记）。

- [x] 伊蕾娜求职与简历用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 228 份、汇总 5146 行）；求职与简历用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：911 条目（910+求职与简历用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 910 登记）。

- [x] 伊蕾娜工作协作与项目管理用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 229 份、汇总 5159 行）；工作协作与项目管理用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：912 条目（911+工作协作与项目管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 911 登记）。

- [x] 伊蕾娜租房与搬家用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 230 份、汇总 5172 行）；租房与搬家用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：913 条目（912+租房与搬家用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 912 登记）。

- [x] 伊蕾娜二手闲置与回收用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 231 份、汇总 5185 行）；二手闲置与回收用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：914 条目（913+二手闲置与回收用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 913 登记）。

- [x] 伊蕾娜婚礼与活动策划用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 232 份、汇总 5198 行）；婚礼与活动策划用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：915 条目（914+婚礼与活动策划用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 914 登记）。

- [x] 伊蕾娜装修与家居改造用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 233 份、汇总 5211 行）；装修与家居改造用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：916 条目（915+装修与家居改造用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 915 登记）。

- [x] 伊蕾娜园艺与阳台种植用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 234 份、汇总 5224 行）；园艺与阳台种植用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：917 条目（916+园艺与阳台种植用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 916 登记）。

- [x] 伊蕾娜宠物医疗与保险用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 235 份、汇总 5237 行）；宠物医疗与保险用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：918 条目（917+宠物医疗与保险用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 917 登记）。

- [x] 伊蕾娜露营与户外活动用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 236 份、汇总 5250 行）；露营与户外活动用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：919 条目（918+露营与户外活动用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 918 登记）。

- [x] 伊蕾娜收藏品与贵重物品管理用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 237 份、汇总 5263 行）；收藏品与贵重物品管理用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：920 条目（919+收藏品与贵重物品管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 919 登记）。

- [x] 伊蕾娜家庭应急与防灾用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 238 份、汇总 5276 行）；家庭应急与防灾用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：921 条目（920+家庭应急与防灾用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 920 登记）。

- [x] 伊蕾娜钓鱼与水上活动用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 239 份、汇总 5289 行）；钓鱼与水上活动用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：922 条目（921+钓鱼与水上活动用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 921 登记）。

- [x] 伊蕾娜观鸟与自然观察用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 240 份、汇总 5302 行）；观鸟与自然观察用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：923 条目（922+观鸟与自然观察用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 922 登记）。

- [x] 伊蕾娜天文与观星用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 241 份、汇总 5315 行）；天文与观星用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：924 条目（923+天文与观星用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 923 登记）。

- [x] 伊蕾娜骑行与自行车维护用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 242 份、汇总 5328 行）；骑行与自行车维护用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：925 条目（924+骑行与自行车维护用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 924 登记）。

- [x] 伊蕾娜登山徒步与越野跑用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 243 份、汇总 5341 行）；登山徒步与越野跑用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：926 条目（925+登山徒步与越野跑用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 925 登记）。

- [x] 伊蕾娜棋牌与桌游用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 244 份、汇总 5354 行）；棋牌与桌游用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：927 条目（926+棋牌与桌游用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 926 登记）。

- [x] 伊蕾娜滑雪与冬季活动用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 245 份、汇总 5367 行）；滑雪与冬季活动用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：928 条目（927+滑雪与冬季活动用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 927 登记）。

- [x] 伊蕾娜手工与 DIY 制作用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 246 份、汇总 5380 行）；手工与 DIY 制作用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：929 条目（928+手工与 DIY 制作用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 928 登记）。

- [x] 伊蕾娜电影剧集与影音收藏用户态深查落盘记账（2026-12-25 晚间，转达未复核，结论 247 份、汇总 5393 行）；电影剧集与影音收藏用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：930 条目（929+电影剧集与影音收藏用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 929 登记）。

- [x] 伊蕾娜电影剧集、摄影后期、音乐乐器、写作出版、视频剪辑五份用户态深查批量落盘记账（2026-12-25 晚间，转达未复核，结论 251 份、汇总 5445 行）；五项用户态未立项，三门/NO-GO 不变。
- 研究包指针更新：934 条目（929+五份深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 930 登记）。
- [x] aarch64 builder 首验（2026-12-25 夜，nixbuild.net 免费额度未绑卡）：toplevel 全构建成功，额度显示未耗；续建选型（绑卡/GitHub Actions/Oracle）待拍板。依据 [BUILDER_FIRST_TRIAL_RESULT_2026-12-25.md](docs/nixos/BUILDER_FIRST_TRIAL_RESULT_2026-12-25.md)。
- 研究包指针更新：935 条目（934+builder 首验结果，含本批回填；整包哈希以当批汇报为准）。
- [x] Mesa M0 选 A 接线+构建验证（2026-12-26，用户批准）：onyx-graphics 独立 host，mesa-onyx 构建 EXIT 0，额度剩 21.7。依据 [MESA825_BUILD_RESULT_2026-12-26.md](docs/hardware/MESA825_BUILD_RESULT_2026-12-26.md)。
- 研究包指针更新：942 条目（935+Mesa 接线/构建结果、备份收尾、U2 复核、待拍板瘦身等 7 件，含本批回填；整包哈希以当批汇报为准）。
- [x] U-Boot 双轨主机侧推进（2026-12-26）：payload 窗 dry-run、x0 FDT 转交核查、booti 静态验收 14/14。依据 [UBOOT_HOST_PREP_2026-12-26.md](docs/boot-chain/UBOOT_HOST_PREP_2026-12-26.md)。
- 研究包指针更新：946 条目（942+HakiOS 研究/U-Boot 评估/host prep/验收脚本 4 件，含本批回填；整包哈希以当批汇报为准）。
- [x] U-Boot 升首启主线定版+booti 打包草案（2026-12-26，用户确认复现）：静态验收 14/14；U-Boot 构建等批准隔离构建。依据 [UBOOT_MAINLINE_PREP_2026-12-26.md](docs/boot-chain/UBOOT_MAINLINE_PREP_2026-12-26.md)。
- 研究包指针更新：1003 条目（1002+U-Boot 主线准备，含本批回填；整包哈希以当批汇报为准，条目数为 tar 全条目含目录口径，取代 946 登记）。
- [x] 真机只读采集交叉核对（2026-12-26）：GPT 原始条目补齐、PL-02 子项推进、布局依据更新（userdata 末端无空闲 LBA、切分只能缩容）。依据 [LIVE_PROBE_ANALYSIS_2026-12-26.md](docs/boot-chain/LIVE_PROBE_ANALYSIS_2026-12-26.md)。
