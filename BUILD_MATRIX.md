# ONYX-LINUX BUILD_MATRIX（草案，2026-12-24）

> 草案状态：仅 V1/V2 实际构建过；其余为设计行，未构建不得声称可用。
> 证据等级 A=本轮实测复算 / B=日志或纯文本核对 / C=源码依据 / D=未知。
> 全部产物 UNVERIFIED、禁止刷写；静态验收 ≠ 真机可启动。探针/刷写/
> 分区操作另需用户单独授权，本表不构成授权。
> 依据：docs/boot-chain/BUILD_AUDIT_2026-12-24.md、BUILD_RESULT_2026-12-24.md、
> SBOM.md、patches/README.md。

## 构建变体矩阵

| ID | 变体 | 命令（入口） | 本地补丁 | 产物 | 验收 | 状态 |
|---|---|---|---|---|---|---|
| V1 | 上游默认 RELEASE（gzip+上游 BootShim） | `build_uefi.py -d onyx -r RELEASE`（venv+taskset 2 核；内部 stuart TARGET=RELEASE ENABLE_SECUREBOOT=0 FD_BASE=0xa7100000 FD_SIZE=0x300000 FD_BLOCKS=0x300 DEVICE_MODEL=0，B） | 0001（nasm extdep 禁用） | SILICIUM_UEFI.fd 3,145,728 B `e71ae14f…`；Mu-onyx.img 1,622,016 B `946fe75e…`（A 复算） | 静态验收 **REJECT**（gzip/header 5 项 FAIL，B） | 已构建（08 日志，73s）；**已知缺陷，禁止上机** |
| V2 | 补丁版 RELEASE（none+BootShim 修正） | 同 V1 重跑（增量 23s，B：09 日志） | 0001+0002+0003 | FD 同 V1（哈希不变，A）；Mu-onyx-patched-UNVERIFIED.img 3,645,440 B `7bed0fa4…`（A） | **ACCEPT_STATIC_ONLY 14/14**（B：acceptance-patched.json，本轮未重跑） | 已构建；当前唯一候选，仍 UNVERIFIED |
| V3 | 干净重建 V2（删 Build/Conf 后全量） | 同 V2 + `-c` 或手动清 Build（C：build_uefi.py 参数） | 0001+0002+0003 | 预期 FD/img，哈希是否与 V2 一致 D | 静态验收 + 与 V2 哈希比对 | **未构建**；且当前 gcc-aarch64/nasm/mono 缺失（A），须先重装+放行执行 |
| V4 | DEBUG 变体 | `build_uefi.py -d onyx -r DEBUG`（C） | 0001+0002+0003 | Build/onyxPkg/DEBUG_CLANGPDB/FV/SILICIUM_UEFI.fd（C 路径） | 静态验收（FD 尺寸可能溢出 3 MiB，D） | 未构建；FVMAIN RELEASE 已 99%Full（B），DEBUG 溢出风险高 |
| V5 | SecureBoot 变体 | `build_uefi.py -d onyx -r RELEASE -s`（C） | 0001+0002+0003 | 含 OpensslLib 的 FD（D） | 静态验收+密钥/签名流程未设计 | 未构建；首发不建议（READINESS §2） |
| V6 | DT/ACPI 修正变体（DtPlatformDxe 等） | 待设计（见 DT_ACPI_PUBLICATION_DESIGN 批次 4a–4d） | 待定 | D | 静态验收扩展项待定 | 设计-only，未构建 |
| V7 | NixOS 最小系统 / ACK GKI 内核 | nix 缺失未求值；内核未构建（B：既有报告） | kernel/onyx-systemd.fragment（草案） | 无 | KMI CRC 门禁未跑 | 设计-only |

## 通用前置（V1–V5，B/C）

- 源码：Mu-Silicium `96d84def…` + 6 子模块按 commit 浅拉取
  （清单见 BUILD_AUDIT §1）；禁用 `-u`（移动 HEAD）。
- 环境：venv（pip 包见 SBOM §3）+ venv/bin 在 PATH 前（含
  llvm-objcopy/aarch64-* 链接）+ `CLANGPDB_AARCH64_PREFIX=aarch64-linux-gnu-`；
  系统 clang/LLD 23.1.8、gcc-aarch64 13.3.0 系、nasm 2.16.01、
  mono-devel 6.8.0.105、Python 3.12.3。
- 限并行：taskset 2 核（内存约束，B）；入口无并行参数（C）。
- 不运行上游 `setup_env.sh` 原样脚本（SBOM §6-5）。

## 验收门禁（每变体产物，静态层）

1. `sha256sum`+大小记录并与本表比对（A 方法已验证）。
2. `scripts/accept-onyx-image.py` 静态验收 JSON 存档：要求
   ACCEPT_STATIC_ONLY（text_offset=0、image_size=shim+FD、非 gzip、
   ARM64 magic、header v4、FD 3 MiB、appended DTB magic）。
   本轮未重跑脚本（拦截），V2 结果引既有 JSON（B）。
3. 构建日志存档至 artifacts/build-logs/ 并编号；失败日志保留不覆盖。
4. 真机门禁不在本表内：备份/样本/KMI/电量/恢复预案/用户单独授权
   RAM-only 探针，任一缺失 NO-GO（既有报告结论）。

## 状态汇总

已构建 2（V1 缺陷/V2 候选）、未构建 5；当前主机因工具链漂移
（gcc-aarch64/nasm/mono 缺失，A）**不能直接执行 V3–V5**。
下一步主机侧顺序建议：①用户放行 git diff/pip list 补审计 →
②重装 apt 缺口并做 V3 干净重建复现性比对 → ③再评估 V4/V6。

## 2026-12-24 追加：V6 前置状态
- OnyxDtPublishDxe 骨架接入（V6 子集）未构建：克隆树执行风险拦截，git/复制骨架/DSC-FDF接入/构建均待用户针对执行风险 plain-words 确认；gcc-aarch64/nasm/mono 实测缺失须 apt 重装。纯文本核对与 A1–A6 审计已完成（见 TASK_BOARD 本批）。FVMAIN 余量1,496B，骨架接入溢出风险不变。

## 2026-12-24 追加：V6 骨架子集已构建
| V6a | OnyxDtPublishDxe 接入 RELEASE（增量） | `taskset -c 0,1 python3 build_uefi.py -d onyx -r RELEASE`（venv PATH+CLANGPDB_AARCH64_PREFIX） | 0001+0002+0003+0006 | FD 3,145,728B `54b14818…`；img 3,645,440B `b919ad95…`；OnyxDtPublishDxe.efi 11,264B | ACCEPT_STATIC_ONLY 14/14 | 已构建 Success 51 images；FVMAIN 6,819,840/6,817,416/2,424 free未溢出；UNVERIFIED，SEC HOB未建预期fail-closed |
| V6b | SEC生产端HOB+OnyxDtPublishDxe RELEASE（增量） | 同V6a | 0001+0002+0003+0006+0007（0004/0005落位） | FD 3,145,728B `c3c51e90…`；img 3,645,440B `64ae5dd9…`；Sec.efi 65,536B | ACCEPT_STATIC_ONLY 14/14；M1-M5标记在FD；SEC编译行含-DONYX_FDT_HANDOFF=1 | 已构建 Success 51 images（日志13/14）；FVMAIN_COMPACT used1,168,600/free1,977,128；UNVERIFIED，运行时零验证 |

## 2026-12-24 并行 DG：构建状态 V3（append-only，约 11:54 CST）

> 本节为追加当前口径，不改写上方历史行。依据：[一致性审计 V3](docs/audit/CONSISTENCY_V3_2026-12-24.md) V3-05/V3-06、[阶段报告 V3](docs/STAGE_REPORT_V3_2026-12-24.md)、[决策登记 V3](DECISION_LOG.md) 与下表专题。主机侧登记 only，未碰设备、未刷写。全部产物仍 **UNVERIFIED、禁止刷写**；静态/合成 PASS ≠ 真机执行、KMI 通过或驱动可用。探针 NO-GO 不变。
>
> **取代关系**：顶部「仅 V1/V2 实际构建过 / V2 为当前唯一候选 / 工具链缺失不能执行 V3–V5」及 V7 行「内核未构建、KMI CRC 门禁未跑」均为历史时点，已被 V6a/V6b 追加行与本节取代；引用构建状态以本节为准。V1 已知缺陷禁止上机、V2/V6a 为历史代不变。

### 当前构建线状态

| 线 | 当前状态（11:54 CST 实查/专题登记） | 产物/证据 | 未关闭门禁 |
|---|---|---|---|
| UEFI FD（V6b，当前 FD 候选） | SEC 生产端 HOB + OnyxDtPublishDxe RELEASE 已构建，静态验收 ACCEPT_STATIC_ONLY 14/14，M1–M5 标记在 FD | FD 3,145,728 B `c3c51e90…`；img 3,645,440 B `64ae5dd9…`（`artifacts/onyx-fd-sec-hob-UNVERIFIED/`） | 运行时零验证：x0/FDT、RamManager、GOP/串口可见性均待单独授权的 RAM-only 探针；SiPolicy 二选一与 pstore 三选一须探针授权前定版（见下） |
| SiPolicy 禁用回调补丁（选项 B） | 草案已落盘（[patches-draft/sipolicy-callback.md](patches-draft/sipolicy-callback.md)，单文件、`ENABLE_SECUREBOOT=0` 时提前返回，dry-run/`git apply --check` 通过），**未应用、未构建** | 依据 [SIPOLICY_CALLBACK_2026-12-24.md](docs/boot-chain/SIPOLICY_CALLBACK_2026-12-24.md) | 只能随下一次 FD 重建批次应用，应用后须重跑静态验收 14/14 并登记新 FD/img 哈希，不得沿用 V6b 哈希宣称；落地前以探针介质纪律 + P-05M 子门禁为唯一防线（[PROBE_MEDIA_2026-12-24.md](docs/boot-chain/PROBE_MEDIA_2026-12-24.md)），落地后介质纪律降纵深防御仍全勾 |
| ACK 候选内核（r15，关键路径） | 用户已批准在 `research/ack-kmi` 内 checkout 并构建；stock + fragment 两版构建进行中。11:54 CST 实查 `artifacts/kmi-candidate-2026-12-24/` **仍为空**，无 symvers、无 protected/unprotected 两表落盘，**不得预称 KMI 通过** | 样本侧已闭：925 条 .ko、必需集 3905/3905 CRC 全等、kmi-check 6344/6344（仅样本自洽） | 关闭标准不变：stock 与 fragment 两版 symvers 分别对 3905 必需集全等 + protected/unprotected 两表条数及与 4189 unsigned + 351 降级 signed 导出的交集入档；缺 protected 数据则 KMI 验收不完整（R-064）。fragment 口径 7 新增 + 1 pin，`TMPFS_XATTR/TMPFS_POSIX_ACL` 保留出 symvers、mismatch 时去 TMPFS 两项变体二分，不临场改输入。签名三选一（保留 protected 表 / 清空清单 / 重签 system_dlkm）等两表后定版，不得默认。结果落盘后同批回填本表、SBOM §7、BUILD/EVIDENCE 登记（命令、编译器、config 偏差、哈希、资源/OOM 记录） |
| NixOS / stage1 / UKI 打包 | 设计与工具层推进，未求值、未构建系统镜像：Debian trixie arm64 未签名 systemd stub 已取件登记；打包脚本 `scripts/package-probe-image.py` 已含 authorized-keys 单源注入、ASCII cmdline 硬化、目录模式/属主与 passwd/shells/home 登录前置断言（专题自测 75/75，合成层） | `artifacts/systemd-stub-debian-trixie-UNVERIFIED/`；[DROPBEAR_KEYS_2026-12-24.md](docs/nixos/DROPBEAR_KEYS_2026-12-24.md) | 真实 authorized-keys 真源未创建、真实公钥注入为用户动作，空钥 fail-closed；dropbear 版本门（≥2025.87 硬条件、建议 ≥2026.95，构建期断言 `-V`/`-h` 含 `-D`）未接线断言前不得宣称 stage1 SSH 就绪；真实 staging 须按新清单补 passwd/shells/root，否则组装被拒绝（预期 fail-closed）。InRelease PGP 未验、stub 来源等级不变 |
| Mesa / 图形用户态 | pin 侦察完成（[MESA_PIN_2026-12-24.md](docs/nixos/MESA_PIN_2026-12-24.md)）：flake pin nixpkgs 内 Mesa 26.3.3 默认已含 KGSL 后端选项与 Zink/Turnip/GBM，无需为「启用后端」自建 overlay；但 26.3.3 设备表**无 Adreno 825 条目**，裸 id 通配匹配对 pin 版本不成立（脚本实跑 FAIL） | 源码依据，未求值、未构建 Mesa | overlay 仍需、理由改为回移 825 设备条目，或等含条目 release 进 nixpkgs 后整 pin 升级——二选一为决策项未定版；GL 唯一 Zink→Turnip、Gallium 无 KGSL 后端、llvmpipe 禁静默冒充不变。L0 GPU OUT 冻结，运行时 chip_id/渲染零验证 |
| 固件供给 / hashtree 复算工具 | 需求侧齐（369 token、mdt 契约与对账脚本自测 22/22）；`scripts/check-hashtree-super.py` 已落盘、合成自测 24/24（剩余 6 分区复算执行设计） | [FIRMWARE_CLOSURE_2026-12-24.md](docs/hardware/FIRMWARE_CLOSURE_2026-12-24.md)、[HASHTREE_REST_2026-12-24.md](docs/recovery/HASHTREE_REST_2026-12-24.md) | 11:54 CST 实查 `firmware/vendor-odm-manifest.tsv` **仍不存在**，vendor/odm 与 WiFi/蓝牙供给清单未落盘（W/J 线无产出），mdt 真实对账为 SKIP、hashtree 真实复算仍 2/8、剩余 6 未执行。需求齐/脚本自测过 ≠ 供给闭包，SKIP 不得折入 PASS；专有固件不打包不分发 |
| 静态回归 | 最新实跑口径 2026-12-24 11:47 CST：**70 pass / 0 fail / 4 skip**（含固件包大文件、mdt 真实供给两类 SKIP） | [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md) | 其后新脚本/文档（hashtree 脚本、打包断言等）接线与复跑属集成批，复跑前不得引用新计数；静态/合成 PASS 非构建/启动/KMI/恢复验证 |

### 下一步构建顺序（主机侧）

1. ACK 候选结果落盘 → 按上表关闭标准核两版 symvers + 两表交集 → 签名三选一定版 → 同批回填本表/SBOM/证据登记；失败/OOM/CRC mismatch 如实登记阻塞与部分状态，不静默换基线/config。
2. SiPolicy 选项 B 若定版，随下一次 FD 重建批次应用 + 静态验收 14/14 + 新哈希登记；在此之前不单独为草案重建、不沿用旧哈希。
3. W/J 供给清单落盘后跑 mdt/供给对账与 hashtree 剩余 6 分区真实复算，再回填闭包口径；清单未落盘前维持「未闭包」。
4. Mesa 825 条目回移 vs 整 pin 升级二选一定版后才动 overlay/pin；dropbear 版本断言与真实 staging 补齐随 stage1 接线批落地。

## 2026-12-24 并行 FA：构建状态 V4（append-only，约 12:05 CST）

> 本节为追加当前口径，不改写上方历史行；与 DG V3 节冲突时以本节为准。依据：[阶段报告 V4](docs/STAGE_REPORT_V4_2026-12-24.md)、[简报 V4](docs/BRIEFING_V4_2026-12-24.md)、[一致性审计 V4](docs/audit/CONSISTENCY_V4_2026-12-24.md)、[决策队列](docs/DECISION_QUEUE_2026-12-24.md)。主机侧登记 only，未碰设备、未刷写。全部产物仍 **UNVERIFIED、禁止刷写**；静态/合成 PASS ≠ 真机执行、KMI 通过或驱动可用。探针 NO-GO、三道未跨之门不变，工具层完成度不折算门禁进度。

### 当前构建线状态（V4）

| 线 | 当前状态（12:05 CST 实查/专题登记） | 未关闭门禁 |
|---|---|---|
| UEFI FD（V6b，当前 FD 候选） | 不变：SEC HOB + OnyxDtPublishDxe RELEASE，静态验收 ACCEPT_STATIC_ONLY 14/14，FD `c3c51e90…` / img `64ae5dd9…` | 运行时零验证；SiPolicy 二选一（A 介质纪律+P-05M 为现行唯一防线 / B 禁用回调草案未应用未构建）、pstore 三选一须探针授权前定版；B 只能随下一次 FD 重建批次应用并重跑 14/14 登记新哈希 |
| ACK 候选内核（r15，关键路径） | 12:05 CST 实查 `artifacts/kmi-candidate-2026-12-24/` **仍为空**，无 symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**；样本侧 3905/3905 CRC、kmi-check 6344/6344 仅样本自洽 | 关闭标准不变：stock+fragment 两版 symvers 对 3905 必需集全等 + 两表条数及与 4189 unsigned + 351 降级 signed 交集入档，缺 protected 则验收不完整（R-064）；fragment 7 新增+1 pin，TMPFS 两项 mismatch 时去项二分；签名三选一等两表后定版、不得默认；失败/OOM/mismatch 如实登记不静默换基线 |
| NixOS / stage1 / staging | staging T1 模板入仓、materializer 自测 26/26 并接回归、T3 合成端到端三项满足（[STAGING_T3_E2E_2026-12-24.md](docs/nixos/STAGING_T3_E2E_2026-12-24.md)，占位件+临时钥，跑后删除）；打包脚本自测 75/75 | 未求值、未构建系统镜像；真实公钥注入为用户动作、空钥 fail-closed；T4 derivation 待 nix；dropbear T5 本机 `SMOKE_BLOCKED`（无合格二进制，apt 2022.83-4 已拒绝），自建路线已定版（[DROPBEAR_BUILD_2026-12-24.md](docs/nixos/DROPBEAR_BUILD_2026-12-24.md)：pin aarch64 为最终件、x86_64 自建先行解逻辑冒烟、强制 bundled libtom、版本 ≥2026.95 且 `-h` 含 `-D`），执行批未完成前不得宣称 SSH 就绪，x86_64 成功上限 `SMOKE_LOGIC_ONLY` |
| Mesa / 图形用户态 | pin Mesa 26.3.3 无 Adreno 825 条目不变；825 回移草案已落盘（[mesa-825-backport.md](patches-draft/mesa-825-backport.md)，checker 9/0 静态层），overlay 落地设计完成 | M0 二选一（回移 vs 整 pin 升级）未定版前不物化 overlay/pin；未求值未构建，GL 唯一 Zink→Turnip、llvmpipe 禁静默冒充、L0 GPU OUT 不变 |
| 固件供给 / hashtree | 需求侧与工具推进：mdt 对账、OTA 解析器（自测 22/22 接回归，真实样本 SKIP）、hashtree 执行准备完成（[HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md)） | 12:05 CST 实查 `firmware/vendor-odm-manifest.tsv` **仍不存在**，供给未闭包（R-070）；hashtree 真实复算仍 2/8、剩余 6 未执行、FEC 未验，执行须全六分区 PASS_STATIC_ONLY 才可记 8/8，禁用降级开关；专有固件不打包不分发 |
| dtbo 补扫 / 桌面设计 | dtbo 热区（合并 87 区、NTC 占位 trip）与 reserved-memory（合并固定约 664.3 MiB、无 FD/内核/initrd 重叠）离线补扫关闭；desktop/input 设计落盘 | 均为离线/设计层，运行时合并、battery-guard 真实阈值校准、G 门实测均未关闭；L0 冻结不变 |
| 静态回归 / 研究包 | 回归口径带时点：DR 复跑 **77 pass / 0 fail / 7 skip**（链接 660/0），其后并行接线首跑 77/1/8（唯一 FAIL 为证据登记漂移），以集成复跑为准、不得冒充新计数；研究包 V5 292 条目、11,069,813 B、SHA256 `e29ec4df…3554`（12:02:56 CST 快照，292/292 校验 OK，登记已同步） | 同卷快照不满足异地门禁；快照后新文件不在包内；静态/合成 PASS 非构建/启动/KMI/恢复验证 |

### 下一步构建顺序（主机侧，V4）

1. ACK 候选结果落盘 → 核两版 symvers + 两表交集 → 签名三选一定版 → 同批回填本表/SBOM/证据登记。
2. dropbear 自建执行批（取源双验 → S-A/S-B 冒烟）与供给清单落盘后 mdt/供给对账、hashtree 剩余 6 分区真实复算，互不替代。
3. SiPolicy B 若定版随下一次 FD 重建批次；Mesa M0 定版后才动 overlay/pin。

## 2026-12-24 并行 FP：构建状态 V5（append-only，约 12:08 CST）

> 本节为追加当前口径，不改写上方历史行；与 FA V4 节冲突时以本节为准。依据：[阶段报告 V5](docs/STAGE_REPORT_V5_2026-12-24.md)、[简报 V5](docs/BRIEFING_V5_2026-12-24.md)、[一致性审计 V5](docs/audit/CONSISTENCY_V5_2026-12-24.md)。主机侧登记 only，未碰设备、未刷写。全部产物仍 **UNVERIFIED、禁止刷写**；静态/合成 PASS ≠ 真机执行、KMI 通过或驱动可用。探针 NO-GO、三道未跨之门不变，工具/文档层完成度不折算门禁进度。

### 当前构建线状态（V5）

| 线 | 当前状态（约 12:08 CST 实查/专题登记） | 未关闭门禁 |
|---|---|---|
| UEFI FD（V6b，当前 FD 候选） | 不变：SEC HOB + OnyxDtPublishDxe RELEASE，静态验收 ACCEPT_STATIC_ONLY 14/14，FD `c3c51e90…` / img `64ae5dd9…`，无新 FD 构建 | 运行时零验证；SiPolicy 二选一（A 介质纪律+P-05M 为现行唯一防线 / B 禁用回调草案未应用未构建）、pstore 三选一须探针授权前定版；B 只能随下一次 FD 重建批次应用并重跑 14/14 登记新哈希 |
| ACK 候选内核（r15，关键路径） | 本节实查 `artifacts/kmi-candidate-2026-12-24/` **仍为空**，无 symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**；样本侧 3905/3905 CRC、kmi-check 6344/6344 仅样本自洽 | 关闭标准不变：stock+fragment 两版 symvers 对 3905 必需集全等 + 两表条数及与 4189 unsigned + 351 降级 signed 交集入档，缺 protected 则验收不完整（R-064）；fragment 7 新增+1 pin，TMPFS 两项 mismatch 时去项二分；签名三选一等两表后定版、不得默认；失败/OOM/mismatch 如实登记不静默换基线 |
| NixOS / stage1 / staging | staging T1–T3 合成层满足不变；dtbo reserved/thermal 判据与 battery-guard 阈值登记已接回归（合成级、真实样本 SKIP） | 未求值、未构建系统镜像；真实公钥注入为用户动作、空钥 fail-closed；T4 derivation 待 nix；dropbear T5 仍 `SMOKE_BLOCKED`，自建路线定版（pin aarch64 为最终件、x86_64 自建先行、强制 bundled libtom、版本 ≥2026.95 且 `-h` 含 `-D`）执行批未完成前不得宣称 SSH 就绪，x86_64 成功上限 `SMOKE_LOGIC_ONLY` |
| Mesa / 图形用户态 | 不变：pin Mesa 26.3.3 无 Adreno 825 条目，825 回移草案 checker 9/0 静态层 | M0 二选一（回移 vs 整 pin 升级）未定版前不物化 overlay/pin；未求值未构建，GL 唯一 Zink→Turnip、llvmpipe 禁静默冒充、L0 GPU OUT 不变 |
| 固件供给 / hashtree | vendor/odm 音频清单已落盘（[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)，提取链自校验、odm Fluence 双套 ACDB、AW+SIA 双功放同路径协同）；hashtree 真实六分区执行中（`firmware/scratch-hashtree/super.img` 解包中、约 2.6 GB 仍增长，未出结果） | 本节实查 `firmware/vendor-odm-manifest.tsv` **仍不存在**，全量供给未闭包（R-070），音频清单不替代全量 manifest；hashtree 仍 **2/8**，部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，禁用降级开关，FEC 未验；专有固件不打包不分发 |
| 静态回归 / 研究包 | 回归最新全套实跑（DV，12:07 CST）**80 pass / 0 fail / 9 skip**（链接 880/0，证据哈希 55 PASS / 0 FAIL / 1 SKIP-LARGE），计数带时点、并行追加即漂移（R-072 不关闭）；研究包已滚动至 299 条目、11,138,127 B、SHA256 `3658d883…8100`（12:07:03 CST 快照，299/299 校验 OK，登记同步待集成批） | 同卷快照不满足异地门禁；快照后新文件不在包内；静态/合成 PASS 非构建/启动/KMI/恢复验证；一致性 V5 核心路线无新冲突 |

### 下一步构建顺序（主机侧，V5）

1. ACK 候选结果落盘 → 核两版 symvers + 两表交集 → 签名三选一定版 → 同批回填本表/SBOM/证据登记。
2. hashtree 全六分区结果落盘后按 8/8 标准登记；dropbear 自建执行批与全量供给 manifest 落盘后 mdt/供给对账，互不替代。
3. SiPolicy B 若定版随下一次 FD 重建批次；Mesa M0 定版后才动 overlay/pin。

## 2026-12-24 并行 GE：构建状态 V6（append-only，约 12:11 CST）

> 本节为追加当前口径，不改写上方历史行；与 FP V5 节冲突时以本节为准。依据：[阶段报告 V6](docs/STAGE_REPORT_V6_2026-12-24.md)、[简报 V6](docs/BRIEFING_V6_2026-12-24.md)、[dropbear EQ-1](docs/nixos/DROPBEAR_EQ1_2026-12-24.md)。主机侧登记 only，未碰设备、未刷写。全部产物仍 **UNVERIFIED、禁止刷写**；静态/合成 PASS ≠ 真机执行、KMI 通过或驱动可用。探针 NO-GO、三道未跨之门不变，工具/文档层完成度不折算门禁进度。

### 当前构建线状态（V6）

| 线 | 当前状态（约 12:11 CST 实查/专题登记） | 未关闭门禁 |
|---|---|---|
| UEFI FD（V6b，当前 FD 候选） | 不变：SEC HOB + OnyxDtPublishDxe RELEASE，静态验收 ACCEPT_STATIC_ONLY 14/14，FD `c3c51e90…` / img `64ae5dd9…`，无新 FD 构建 | 运行时零验证；SiPolicy 二选一（A 介质纪律+P-05M 为现行唯一防线 / B 禁用回调草案未应用未构建）、pstore 三选一须探针授权前定版；B 只能随下一次 FD 重建批次应用并重跑 14/14 登记新哈希 |
| ACK 候选内核（r15，关键路径） | 本节实查 `artifacts/kmi-candidate-2026-12-24/` **仍为空**，无 symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**；样本侧 3905/3905 CRC、kmi-check 6344/6344 仅样本自洽 | 关闭标准不变：stock+fragment 两版 symvers 对 3905 必需集全等 + 两表条数及与 4189 unsigned + 351 降级 signed 交集入档，缺 protected 则验收不完整（R-064）；fragment 7 新增+1 pin，TMPFS 两项 mismatch 时去项二分；签名三选一等两表后定版、不得默认；失败/OOM/mismatch 如实登记不静默换基线 |
| NixOS / stage1 / dropbear | staging T1–T3 合成层满足不变；dropbear EQ-1 已关闭：上游 2026.95 tarball 取源、签名钥指纹与独立公告一致、清单/实算/FreeBSD distinfo 三方哈希一致、仓外 x86_64 首建 rc=0（强制 bundled libtom、禁 zlib/PAM），`-V` 为 `Dropbear v2026.95`、`-h` 含 `-D` 及 stage1 所需开关（[DROPBEAR_EQ1_2026-12-24.md](docs/nixos/DROPBEAR_EQ1_2026-12-24.md)）；源码/产物不入仓不进 initrd | 未求值、未构建系统镜像；真实公钥注入为用户动作、空钥 fail-closed；T4 derivation 待 nix；T5 仍待 EQ-2/EQ-3 逻辑冒烟，x86_64 上限 `SMOKE_LOGIC_ONLY`，pin aarch64 最终件/`SMOKE_PASS_T5` 未关闭，不得宣称 SSH 就绪 |
| Mesa / 图形用户态 | 不变：pin Mesa 26.3.3 无 Adreno 825 条目，825 回移草案 checker 9/0 静态层，未应用未构建 | M0 二选一（回移 vs 整 pin 升级）未定版前不物化 overlay/pin；未求值未构建，GL 唯一 Zink→Turnip、llvmpipe 禁静默冒充、L0 GPU OUT 不变 |
| 固件供给 / hashtree | vendor/odm 音频清单已落盘不替代全量 manifest；hashtree 真实六分区执行中（本节实查 `firmware/scratch-hashtree/super.img` 约 4.2 GB 仍增长，未出结果）；`firmware/scratch-wifi/` 提取中间物续增 | 本节实查 `firmware/vendor-odm-manifest.tsv` **仍不存在**，全量供给未闭包（R-070）；hashtree 仍 **2/8**，部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，禁用降级开关，FEC 未验；专有固件/scratch 不打包不分发 |
| 静态回归 / 研究包 | 回归最新全套实跑（DV，12:07 CST）**80 pass / 0 fail / 9 skip**（链接 880/0，证据哈希 55 PASS / 0 FAIL / 1 SKIP-LARGE），计数带时点、并行追加即漂移（R-072 不关闭）；研究包已滚动至 304 条目、11,166,359 B、SHA256 `be2f9a7f…2965`（12:10:04 CST 快照，304/304 校验 OK，登记同步待集成批） | 同卷快照不满足异地门禁；快照后新文件不在包内；静态/合成 PASS 非构建/启动/KMI/恢复验证；一致性 V5 核心路线无新冲突 |

### 下一步构建顺序（主机侧，V6）

1. ACK 候选结果落盘 → 核两版 symvers + 两表交集 → 签名三选一定版 → 同批回填本表/SBOM/证据登记。
2. hashtree 全六分区结果落盘后按 8/8 标准登记；dropbear EQ-2/EQ-3 逻辑冒烟与全量供给 manifest 落盘后 mdt/供给对账，互不替代。
3. SiPolicy B 若定版随下一次 FD 重建批次；Mesa M0 定版后才动 overlay/pin。

## 2026-12-24 并行 GQ：构建状态 V7（append-only，约 12:13 CST）

> 本节为追加当前口径，不改写上方历史行；与 GE V6 节冲突时以本节为准。依据：[阶段报告 V7](docs/STAGE_REPORT_V7_2026-12-24.md)、[简报 V7](docs/BRIEFING_V7_2026-12-24.md)、[一致性审计 V6](docs/audit/CONSISTENCY_V6_2026-12-24.md)。主机侧登记 only，未碰设备、未刷写。全部产物仍 **UNVERIFIED、禁止刷写**；静态/合成 PASS ≠ 真机执行、KMI 通过或驱动可用。探针 NO-GO、三道未跨之门不变，工具/文档层完成度不折算门禁进度。

### 当前构建线状态（V7）

| 线 | 当前状态（约 12:13 CST 实查/专题登记） | 未关闭门禁 |
|---|---|---|
| UEFI FD（V6b，当前 FD 候选） | 不变：SEC HOB + OnyxDtPublishDxe RELEASE，静态验收 ACCEPT_STATIC_ONLY 14/14，FD `c3c51e90…` / img `64ae5dd9…`，无新 FD 构建 | 运行时零验证；SiPolicy 二选一（A 介质纪律+P-05M 为现行唯一防线 / B 禁用回调草案未应用未构建）、pstore 三选一须探针授权前定版；B 只能随下一次 FD 重建批次应用并重跑 14/14 登记新哈希 |
| ACK 候选内核（r15，关键路径） | 本节实查 `artifacts/kmi-candidate-2026-12-24/` **仍为空**（0 项），无 symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**；样本侧 3905/3905 CRC、kmi-check 6344/6344 仅样本自洽 | 关闭标准不变：stock+fragment 两版 symvers 对 3905 必需集全等 + 两表条数及与 4189 unsigned + 351 降级 signed 交集入档，缺 protected 则验收不完整（R-064）；fragment 7 新增+1 pin，TMPFS 两项 mismatch 时去项二分；签名三选一等两表后定版、不得默认；失败/OOM/mismatch 如实登记不静默换基线 |
| NixOS / stage1 / dropbear | staging T1–T3 合成层满足不变；dropbear EQ-1 关闭承 V6（2026.95 双验、仓外 x86_64 首建、bundled libtom、`-h` 含 `-D`，源码/产物不入仓不进 initrd），本节无新 dropbear 构建 | 未求值、未构建系统镜像；真实公钥注入为用户动作、空钥 fail-closed；T4 derivation 待 nix；T5 仍待 EQ-2/EQ-3 逻辑冒烟，x86_64 上限 `SMOKE_LOGIC_ONLY`，pin aarch64 最终件/`SMOKE_PASS_T5` 未关闭，不得宣称 SSH 就绪 |
| Mesa / 图形用户态 | 不变：pin Mesa 26.3.3 无 Adreno 825 条目，825 回移草案 checker 9/0 静态层，未应用未构建 | M0 二选一（回移 vs 整 pin 升级）未定版前不物化 overlay/pin；未求值未构建，GL 唯一 Zink→Turnip、llvmpipe 禁静默冒充、L0 GPU OUT 不变 |
| 固件供给 / hashtree | vendor/odm 音频清单定版不替代全量 manifest；hashtree 真实六分区执行中（本节实查 `firmware/scratch-hashtree/super.img` 5,466,019,328 B 仍增长，未出结果）；`firmware/scratch-wifi/` 约 4.7G 提取中间物续增 | 本节实查 `firmware/vendor-odm-manifest.tsv` **仍不存在**，全量供给未闭包（R-070）；hashtree 仍 **2/8**，部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，禁用降级开关，FEC 未验；专有固件/scratch 不打包不分发 |
| 静态回归 / 研究包 | 回归 80 pass / 0 fail / 9 skip 已多跑实测（约 12:07–12:09 CST，链接 880–970/0，9 SKIP 不折入），证据哈希同步窗口 55 PASS / 0 FAIL / 1 SKIP-LARGE，计数带时点、并行追加即漂移（R-072 不关闭，一致性 V6 核心路线无新冲突）；研究包已滚动至 308 条目、11,184,943 B、SHA256 `9c8e914f…98d3`（12:12:06 CST 快照，308/308 校验 OK，指针以 EVIDENCE_INDEX 登记处为准） | 同卷快照不满足异地门禁；快照后新文件不在包内；静态/合成 PASS 非构建/启动/KMI/恢复验证 |

### 下一步构建顺序（主机侧，V7）

1. ACK 候选结果落盘 → 核两版 symvers + 两表交集 → 签名三选一定版 → 同批回填本表/SBOM/证据登记。
2. hashtree 全六分区结果落盘后按 8/8 标准登记；dropbear EQ-2/EQ-3 逻辑冒烟与全量供给 manifest 落盘后 mdt/供给对账，互不替代。
3. SiPolicy B 若定版随下一次 FD 重建批次；Mesa M0 定版后才动 overlay/pin。


## 构建状态 HB（dropbear EQ-2/EQ-3 回填，约 12:15 CST，append-only）

> 本节只更正上方 V7 及更早节中“EQ-2/EQ-3 待跑”的时点口径，不改写历史。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。

| 组件 | 当前状态 | 未关闭 / 禁止宣称 |
|---|---|---|
| NixOS / stage1 / dropbear | staging T1–T3 合成层满足不变；EQ-1 仓外 x86_64 dropbear 2026.95 件已完成 EQ-2/EQ-3 S-A loopback + S-B chroot 逻辑冒烟（[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)，SMK-01..09/11/12 全过、SMK-10 BLOCKED），判定 `SMOKE_LOGIC_ONLY`；本批无新取源/构建，源码/产物/临时钥不入仓不进 initrd | 未求值、未构建系统镜像；S-C pin aarch64 身份/运行未闭合，不是 `SMOKE_PASS_T5`；busybox 以 dash 代行、pin 件 NSS 面未测、无设备节点不替代 devtmpfs；T4 derivation 待 nix，真实公钥注入为用户动作、空钥 fail-closed，不得宣称 SSH 就绪 |
| ACK 候选内核（r15，关键路径） | 本节实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/protected 两表 | 不得预称 KMI；两版 symvers + 两表交集齐全后才谈关闭与签名三选一 |
| 固件供给 / hashtree | 音频子清单不替代全量 manifest；hashtree 仍记 2/8 | `firmware/vendor-odm-manifest.tsv` 仍不存在，R-070 未满足；仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，FEC 未验 |

### 下一步构建顺序（HB 更正）

1. ACK 候选结果落盘 → 核两版 symvers + 两表交集 → 签名三选一定版 → 同批回填。
2. pin aarch64 dropbear 身份/运行（S-C）与 busybox 真件齐备后，才可评估 `SMOKE_PASS_T5`；x86_64 `SMOKE_LOGIC_ONLY` 不得升级表述。
3. hashtree 全六分区结果与全量供给 manifest 分别落盘后登记/对账，互不替代。

## 2026-12-24 并行 HD：构建状态 V8（append-only，约 12:15 CST）

> 本节为追加当前口径，不改写上方历史行；与 GQ V7 节冲突时以本节为准。依据：[阶段报告 V8](docs/STAGE_REPORT_V8_2026-12-24.md)、[简报 V8](docs/BRIEFING_V8_2026-12-24.md)、[一致性审计 V7](docs/audit/CONSISTENCY_V7_2026-12-24.md)、[dropbear EQ-2/EQ-3](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)。主机侧登记 only，未碰设备、未刷写。全部产物仍 **UNVERIFIED、禁止刷写**；静态/合成 PASS ≠ 真机执行、KMI 通过或驱动可用。探针 NO-GO、三道未跨之门不变，工具/文档层完成度不折算门禁进度。

### 当前构建线状态（V8）

| 线 | 当前状态（约 12:15 CST 实查/专题登记） | 未关闭门禁 |
|---|---|---|
| UEFI FD（V6b，当前 FD 候选） | 不变：SEC HOB + OnyxDtPublishDxe RELEASE，静态验收 ACCEPT_STATIC_ONLY 14/14，FD `c3c51e90…` / img `64ae5dd9…`，无新 FD 构建 | 运行时零验证；SiPolicy 二选一（A 介质纪律+P-05M 为现行唯一防线 / B 禁用回调草案未应用未构建）、pstore 三选一须探针授权前定版；B 只能随下一次 FD 重建批次应用并重跑 14/14 登记新哈希 |
| ACK 候选内核（r15，关键路径） | 本节实查 `artifacts/kmi-candidate-2026-12-24/` **仍为空**（0 项），无 symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**；样本侧 3905/3905 CRC、kmi-check 6344/6344 仅样本自洽 | 关闭标准不变：stock+fragment 两版 symvers 对 3905 必需集全等 + 两表条数及与 4189 unsigned + 351 降级 signed 交集入档，缺 protected 则验收不完整（R-064）；fragment 7 新增+1 pin，TMPFS 两项 mismatch 时去项二分；签名三选一等两表后定版、不得默认；失败/OOM/mismatch 如实登记不静默换基线 |
| NixOS / stage1 / dropbear | staging T1–T3 合成层满足不变；dropbear EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY`（EQ-1 x86_64 自建 2026.95，SMK-01..09/11/12 全过：双钥/错钥无钥拒登、0775 目录与 0664 钥文件拒登且恢复复登、chroot 真登录；SMK-10 sk 钥型 BLOCKED；临时钥删除不入仓，[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)） | 未求值、未构建系统镜像；真实公钥注入为用户动作、空钥 fail-closed；T4 derivation 待 nix；T5 仍待 S-C pin aarch64 身份/运行 + busybox 真件，`SMOKE_PASS_T5` 未关闭，不得宣称 SSH 就绪；`command=` 前缀注入侧拦截仍必需 |
| Mesa / 图形用户态 | 不变：pin Mesa 26.3.3 无 Adreno 825 条目，825 回移草案 checker 9/0 静态层，未应用未构建 | M0 二选一（回移 vs 整 pin 升级）未定版前不物化 overlay/pin；未求值未构建，GL 唯一 Zink→Turnip、llvmpipe 禁静默冒充、L0 GPU OUT 不变 |
| 固件供给 / hashtree | vendor/odm 音频清单定版不替代全量 manifest；hashtree 真实六分区执行中（本节实查 `firmware/scratch-hashtree/super.img` 6,763,570,688 B 仍增长，未出结果）；`firmware/scratch-wifi/` 约 5.5G 提取中间物续增 | 本节实查 `firmware/vendor-odm-manifest.tsv` **仍不存在**，全量供给未闭包（R-070）；hashtree 仍 **2/8**，部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，禁用降级开关，FEC 未验；专有固件/scratch 不打包不分发 |
| 静态回归 / 研究包 | 回归 80 pass / 0 fail / 9 skip 已多跑实测（约 12:07–12:09 CST，链接 880–970/0，9 SKIP 不折入），证据哈希同步窗口 55 PASS / 0 FAIL / 1 SKIP-LARGE（约 12:15 CST），计数带时点、并行追加即漂移（R-072 不关闭，一致性 V7 核心路线无新冲突）；研究包已滚动至 312 条目、11,214,391 B、SHA256 `cb676176…4157`（12:13:57 CST 快照，312/312 校验 OK，指针以 EVIDENCE_INDEX 登记处为准） | 同卷快照不满足异地门禁；快照后新文件不在包内；静态/合成 PASS 非构建/启动/KMI/恢复验证 |

### 下一步构建顺序（主机侧，V8）

1. ACK 候选结果落盘 → 核两版 symvers + 两表交集 → 签名三选一定版 → 同批回填本表/SBOM/证据登记。
2. hashtree 全六分区结果落盘后按 8/8 标准登记；dropbear pin aarch64（S-C）与全量供给 manifest 落盘后 mdt/供给对账，互不替代。
3. SiPolicy B 若定版随下一次 FD 重建批次；Mesa M0 定版后才动 overlay/pin。

## 2026-12-24 并行 HU：构建状态 V9（append-only，约 12:18 CST）

> 本节为追加当前口径，不改写上方历史行；与 HD V8 节冲突时以本节为准。依据：[阶段报告 V9](docs/STAGE_REPORT_V9_2026-12-24.md)、[简报 V9](docs/BRIEFING_V9_2026-12-24.md)、[一致性审计 V8](docs/audit/CONSISTENCY_V8_2026-12-24.md)、[dropbear EQ-2/EQ-3](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)。主机侧登记 only，未碰设备、未刷写。全部产物仍 **UNVERIFIED、禁止刷写**；静态/合成 PASS ≠ 真机执行、KMI 通过或驱动可用。探针 NO-GO、三道未跨之门不变，登记层完成度不折算门禁进度。V8 后唯一实质增量为 dropbear EQ-2/EQ-3 逻辑面关闭（已在 HB/HD 登记），本节无新构建。

### 当前构建线状态（V9）

| 线 | 当前状态（约 12:18 CST 实查/专题登记） | 未关闭门禁 |
|---|---|---|
| UEFI FD（V6b，当前 FD 候选） | 不变：SEC HOB + OnyxDtPublishDxe RELEASE，静态验收 ACCEPT_STATIC_ONLY 14/14，FD `c3c51e90…` / img `64ae5dd9…`，无新 FD 构建 | 运行时零验证；SiPolicy 二选一（A 介质纪律+P-05M 为现行唯一防线 / B 禁用回调草案未应用未构建）、pstore 三选一须探针授权前定版；B 只能随下一次 FD 重建批次应用并重跑 14/14 登记新哈希 |
| ACK 候选内核（r15，关键路径） | 本节实查 `artifacts/kmi-candidate-2026-12-24/` **仍为空**（0 项），无 symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**；样本侧 3905/3905 CRC、kmi-check 6344/6344 仅样本自洽 | 关闭标准不变：stock+fragment 两版 symvers 对 3905 必需集全等 + 两表条数及与 4189 unsigned + 351 降级 signed 交集入档，缺 protected 则验收不完整（R-064）；fragment 7 新增+1 pin，TMPFS 两项 mismatch 时去项二分；签名三选一等两表后定版、不得默认；失败/OOM/mismatch 如实登记不静默换基线 |
| NixOS / stage1 / dropbear | staging T1–T3 合成层满足不变；dropbear EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY`（SMK-01..09/11/12 全过、SMK-10 BLOCKED，临时钥删除不入仓），本节无新 dropbear 取源/构建 | 未求值、未构建系统镜像；真实公钥注入为用户动作、空钥 fail-closed；T4 derivation 待 nix；T5 仍待 S-C pin aarch64 身份/运行 + busybox 真件，`SMOKE_PASS_T5` 未关闭，不得宣称 SSH 就绪；`command=` 前缀注入侧拦截仍必需 |
| Mesa / 图形用户态 | 不变：pin Mesa 26.3.3 无 Adreno 825 条目，825 回移草案 checker 9/0 静态层，未应用未构建 | M0 二选一（回移 vs 整 pin 升级）未定版前不物化 overlay/pin；未求值未构建，GL 唯一 Zink→Turnip、llvmpipe 禁静默冒充、L0 GPU OUT 不变 |
| 固件供给 / hashtree | vendor/odm 音频清单定版不替代全量 manifest；hashtree 真实六分区执行中（本节实查 `firmware/scratch-hashtree/super.img` 8,561,346,048 B 仍增长，未出结果） | 本节实查 `firmware/vendor-odm-manifest.tsv` **仍不存在**，全量供给未闭包（R-070）；hashtree 仍 **2/8**，部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，禁用降级开关，FEC 未验；专有固件/scratch 不打包不分发 |
| 静态回归 / 研究包 | 回归 GR 约 12:13–12:14 CST 实跑 80 pass / 0 fail / 9 skip、链接 1070/0（9 SKIP 不折入），证据哈希约 12:17 CST 同步窗口 55 PASS / 0 FAIL / 1 SKIP-LARGE，计数带时点、并行追加即漂移（R-072 不关闭，一致性 V8 核心路线无新冲突）；研究包已滚动至 316 条目、11,176,820 B、SHA256 `d59e4ca9…cd20`（12:16:13 CST 快照，316/316 校验 OK，登记已同步，指针以 EVIDENCE_INDEX 登记处为准） | 同卷快照不满足异地门禁；快照后新文件不在包内；静态/合成 PASS 非构建/启动/KMI/恢复验证 |

### 下一步构建顺序（主机侧，V9）

1. ACK 候选结果落盘 → 核两版 symvers + 两表交集 → 签名三选一定版 → 同批回填本表/SBOM/证据登记。
2. hashtree 全六分区结果落盘后按 8/8 标准登记；dropbear pin aarch64（S-C）与全量供给 manifest 落盘后 mdt/供给对账，互不替代。
3. SiPolicy B 若定版随下一次 FD 重建批次；Mesa M0 定版后才动 overlay/pin。

## 2026-12-24 并行 ID：全量 vendor/odm manifest 回填（append-only，约 12:19 CST）

> 本节为追加当前口径，不改写上方历史行；与 HU V9 节「manifest 仍不存在」冲突时以本节为准。主机侧登记 only，未碰设备、未刷写；无新构建，全部产物仍 UNVERIFIED、禁止刷写。

| 线 | 当前状态（约 12:19 CST 实查） | 未关闭门禁 |
|---|---|---|
| 固件供给 | 全量 `firmware/vendor-odm-manifest.tsv` 已落盘（GI，约 12:19 CST 本线复算）：719,991 B、6,196 行（表头+6,195 条），SHA256 `ee15659fce080285d6e5772231dcba29b0cd1641f8138d7b8f165c73c132e3ae`；`vendor_a` 4,033 条（file 3,505/dir 225/symlink 303）、`odm_a` 2,162 条（file 1,990/dir 160/symlink 12），合计 file 5,495/dir 385/symlink 315。汇总 `firmware/vendor-odm-manifest.json` SHA256 `425bd94091adf1779b1ef6fd4fb72719eada001aa169d2c855531c5a3bd6b7bf`，专题 [VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md) SHA256 `ca88f073b2615e2515341c380458a4f0c7bf42da5e7a0bce16a45599efc05db3`。音频子清单 370/370 命中且 size+哈希一致、被全量覆盖；跨源同路径 file 18 个、14 个哈希不一致，取舍须逐项登记、禁止默认 odm 覆盖。抽查在表：`gen80600_gmu.bin`、`aw882xx_acf.bin`、`sipa.bin`、wcn7750 ini；不在 vendor/odm 表内：`bd_o10u.elf`、`ornbtfw10.mbn`/`ornnv10.bin`、任何 `hmt*`（`bt_firmware/` 空目录），供给应在独立镜像/persist，不得宣称 MISSING。 | 369 token 求交、独立镜像成员清单、`.mdt` 枚举、反向表未做，R-070 不关闭；manifest 在 `firmware/` 下，是否入研究包待集成线定版 |
| ACK 候选 / hashtree / dropbear | 候选目录仍空、无 symvers/两表；hashtree 执行中仍 2/8；dropbear 上限 `SMOKE_LOGIC_ONLY` | 互不替代：KMI 关闭标准、hashtree 全六标准、S-C pin/T5 均不变 |

- **manifest 存在 ≠ 供给闭包，R-070 不关闭**：369 token 需求求交分类、NON-HLOS/BTFM/MODEM-FW/dspso 独立镜像成员清单、`.mdt` 分段枚举、反向表、AW PID/面板双供/bd 区域三处分叉定版均未做；供给存在 ≠ 运行时加载成功。候选目录本线实查仍空（0 项），无 symvers/protected 两表，不预称 KMI、签名三选一不得默认；hashtree 执行中仍记 2/8，仅全六 `PASS_STATIC_ONLY` 记 8/8，FEC 未验；dropbear 仍上限 `SMOKE_LOGIC_ONLY`。三道未跨之门不变，②★备份+异地仍为当前唯一需用户拍板项；探针 NO-GO、UNVERIFIED 禁止刷写、R-001 纪律不变。本节不授权任何设备动作；并行追加将致证据登记漂移（R-072 不关闭），须集成批同批同步，manifest 是否入研究包由集成线定版（专有内容未转录、未打包分发）。
- 下一步主机侧顺序不变：ACK 候选落盘后核 symvers+两表；供给侧做 369 token 求交与独立镜像清单；hashtree 结果原样登记。

## 2026-12-24 并行 IM：构建状态 V10（append-only，约 12:21 CST）

> 本节为追加当前口径，不改写上方历史行；与 HU V9 / ID 节冲突时以本节为准。依据：[阶段报告 V12](docs/STAGE_REPORT_V12_2026-12-24.md)、[简报 V12](docs/BRIEFING_V12_2026-12-24.md)、[一致性审计 V10](docs/audit/CONSISTENCY_V10_2026-12-24.md)。主机侧登记 only，未碰设备、未刷写。全部产物仍 **UNVERIFIED、禁止刷写**；静态/合成 PASS ≠ 真机执行、KMI 通过或驱动可用。探针 NO-GO、三道未跨之门不变，登记层完成度不折算门禁进度。V9 后唯一实质增量为全量 vendor/odm manifest 落盘（ID 已回填），本节无新构建。

### 当前构建线状态（V10）

| 线 | 当前状态（约 12:21 CST 实查/专题登记） | 未关闭门禁 |
|---|---|---|
| UEFI FD（V6b，当前 FD 候选） | 不变：SEC HOB + OnyxDtPublishDxe RELEASE，静态验收 ACCEPT_STATIC_ONLY 14/14，FD `c3c51e90…` / img `64ae5dd9…`，无新 FD 构建 | 运行时零验证；SiPolicy 二选一（A 介质纪律+P-05M 为现行唯一防线 / B 禁用回调草案未应用未构建）、pstore 三选一须探针授权前定版；B 只能随下一次 FD 重建批次应用并重跑 14/14 登记新哈希 |
| ACK 候选内核（r15，关键路径） | 本节实查 `artifacts/kmi-candidate-2026-12-24/` **仍为空**（0 项），无 symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**；样本侧 3905/3905 CRC、kmi-check 6344/6344 仅样本自洽 | 关闭标准不变：stock+fragment 两版 symvers 对 3905 必需集全等 + 两表条数及与 4189 unsigned + 351 降级 signed 交集入档，缺 protected 则验收不完整（R-064）；fragment 7 新增+1 pin，TMPFS 两项 mismatch 时去项二分；签名三选一等两表后定版、不得默认；失败/OOM/mismatch 如实登记不静默换基线 |
| NixOS / stage1 / dropbear | staging T1–T3 合成层满足不变；dropbear EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY`（SMK-01..09/11/12 全过、SMK-10 BLOCKED，临时钥删除不入仓），本节无新 dropbear 取源/构建 | 未求值、未构建系统镜像；真实公钥注入为用户动作、空钥 fail-closed；T4 derivation 待 nix；T5 仍待 S-C pin aarch64 身份/运行 + busybox 真件，`SMOKE_PASS_T5` 未关闭，不得宣称 SSH 就绪；`command=` 前缀注入侧拦截仍必需 |
| Mesa / 图形用户态 | 不变：pin Mesa 26.3.3 无 Adreno 825 条目，825 回移草案 checker 9/0 静态层，未应用未构建 | M0 二选一（回移 vs 整 pin 升级）未定版前不物化 overlay/pin；未求值未构建，GL 唯一 Zink→Turnip、llvmpipe 禁静默冒充、L0 GPU OUT 不变 |
| 固件供给 / hashtree | 全量 `firmware/vendor-odm-manifest.tsv` 已落盘（本节复算 719,991 B、SHA256 `ee15659f…e3ae`，6,196 行），音频子清单被覆盖、`gen80600_gmu.bin` 在表；hashtree 真实六分区执行中（本节实查 `firmware/scratch-hashtree/super.img` 10,193,028,608 B 仍增长，未出结果） | **manifest 存在 ≠ 供给闭包，R-070 不关闭**：369 token 求交、独立镜像成员清单、`.mdt` 枚举、反向表未做，`bd_o10u.elf`/orne/`hmt*` 不在表内不得宣称 MISSING；hashtree 仍 **2/8**，部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，禁用降级开关，FEC 未验；专有固件/scratch 不打包不分发，manifest 本体未入研究包 |
| 静态回归 / 研究包 | 回归 HN 约 12:18–12:19 CST 实跑 79/1/9、链接 1229/0（唯一 FAIL 为登记漂移，80/0/9 仅同步窗口口径）；证据哈希 IF 约 12:21 CST 同步后 55 PASS / 0 FAIL / 1 SKIP-LARGE，计数带时点、并行追加即漂移（R-072 不关闭，一致性 V10 核心路线无新冲突）；研究包 HX 版 324 条目、11,248,506 B、SHA256 `468ad3e5…22e98`（12:19:30 CST 快照，原子落盘，324/324 校验 OK，登记已同步，指针以 EVIDENCE_INDEX 登记处为准） | 同卷快照不满足异地门禁；快照后新文件不在包内；静态/合成 PASS 非构建/启动/KMI/恢复验证 |

### 下一步构建顺序（主机侧，V10）

1. ACK 候选结果落盘 → 核两版 symvers + 两表交集 → 签名三选一定版 → 同批回填本表/SBOM/证据登记。
2. hashtree 全六分区结果落盘后按 8/8 标准登记；供给侧做 369 token 求交与独立镜像清单；dropbear pin aarch64（S-C），互不替代。
3. SiPolicy B 若定版随下一次 FD 重建批次；Mesa M0 定版后才动 overlay/pin。

## 2026-12-24 并行 JE：构建状态 V11（append-only，约 12:24 CST）

> 本节为追加当前口径，不改写上方历史行；与 IM V10 节冲突时以本节为准。依据：[阶段报告 V14](docs/STAGE_REPORT_V14_2026-12-24.md)、[简报 V14](docs/BRIEFING_V14_2026-12-24.md)、[一致性审计 V13](docs/audit/CONSISTENCY_V13_2026-12-24.md)、[固件供给对账](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)。主机侧登记 only，未碰设备、未刷写，本节无新构建。全部产物仍 **UNVERIFIED、禁止刷写**；静态/合成 PASS ≠ 真机执行、KMI 通过或驱动可用。探针 NO-GO、三道未跨之门不变，登记层完成度不折算门禁进度。V10 后唯一实质增量为 369 token 供给对账完成（供给仍未闭包）。

### 当前构建线状态（V11）

| 线 | 当前状态（约 12:24 CST 实查/专题登记） | 未关闭门禁 |
|---|---|---|
| UEFI FD（V6b，当前 FD 候选） | 不变：SEC HOB + OnyxDtPublishDxe RELEASE，静态验收 ACCEPT_STATIC_ONLY 14/14，FD `c3c51e90…` / img `64ae5dd9…`，无新 FD 构建 | 运行时零验证；SiPolicy 二选一（A 介质纪律+P-05M 为现行唯一防线 / B 禁用回调草案未应用未构建）、pstore 三选一须探针授权前定版；B 只能随下一次 FD 重建批次应用并重跑 14/14 登记新哈希 |
| ACK 候选内核（r15，关键路径） | 本节实查 `artifacts/kmi-candidate-2026-12-24/` **仍为空**（0 项），无 symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**；样本侧 3905/3905 CRC、kmi-check 6344/6344 仅样本自洽 | 关闭标准不变：stock+fragment 两版 symvers 对 3905 必需集全等 + 两表条数及与 4189 unsigned + 351 降级 signed 交集入档，缺 protected 则验收不完整（R-064）；fragment 7 新增+1 pin，TMPFS 两项 mismatch 时去项二分；签名三选一等两表后定版、不得默认；失败/OOM/mismatch 如实登记不静默换基线 |
| NixOS / stage1 / dropbear | staging T1–T3 合成层满足不变；dropbear EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY`（SMK-01..09/11/12 全过、SMK-10 BLOCKED，临时钥删除不入仓），本节无新 dropbear 取源/构建 | 未求值、未构建系统镜像；真实公钥注入为用户动作、空钥 fail-closed；T4 derivation 待 nix；T5 仍待 S-C pin aarch64 身份/运行 + busybox 真件，`SMOKE_PASS_T5` 未关闭，不得宣称 SSH 就绪；`command=` 前缀注入侧拦截仍必需 |
| Mesa / 图形用户态 | 不变：pin Mesa 26.3.3 无 Adreno 825 条目，825 回移草案 checker 9/0 静态层，未应用未构建 | M0 二选一（回移 vs 整 pin 升级）未定版前不物化 overlay/pin；未求值未构建，GL 唯一 Zink→Turnip、llvmpipe 禁静默冒充、L0 GPU OUT 不变 |
| 固件供给 / hashtree | 369 token × vendor_a+odm_a 6,195 条目对账完成（IC，判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`）：SUPPLIED 23 / SUPPLIED-AMBIG 0 / MISSING 323 / TEMPLATE-INST 10 / PERSIST-ONLY 2 / OUT-OF-SCOPE 11；onyx 子集 49 项 SUPPLIED 11 / PERSIST 1 / MISSING 37，其中 27 件预期在 NON-HLOS/BTFM 等独立镜像、不得宣称真缺失；新发现 aw882xx PID monitor 八件 vendor/odm 全无（L0 静默不受影响、扬声器保护 L1/L2 阻塞）；反向表已做（`firmware/` 356 件命中 54、未命中 302）。manifest 本节复算 719,991 B、SHA256 `ee15659f…e3ae`。hashtree scratch `super.img` 本节实查 10,196,658,420 B、大小短时稳定但无全六结果登记 | **对账完成 ≠ 供给闭包，R-070 不关闭**：独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso）成员清单+重跑求交、`.mdt` 分段枚举、PID monitor 供给源、RTP 映射证明、AW PID/面板双供/bd 区域三处分叉定版未做；供给存在 ≠ 运行时加载；对账三件与 manifest 本体未入研究包、入包口径待集成线定版。hashtree 仍 **2/8**，部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，禁用降级开关，FEC 未验；专有固件/scratch 不打包不分发 |
| 静态回归 / 研究包 | 回归 IE 约 12:21–12:22 CST 全套实跑 **80/0/9**、链接 1298/0（9 SKIP 不折入 PASS，取代 HN 79/1/9 口径）；证据哈希约 12:23 CST 同步窗口 55 PASS / 0 FAIL / 1 SKIP-LARGE（其间曾 54/1/1 漂移复发），计数带时点、并行追加即漂移（R-072 不关闭，一致性 V13 核心路线无新冲突）；研究包 IO 版 329 条目、11,280,999 B、SHA256 `2940ef89…35f85`（12:22:30 CST 快照，原子落盘，329/329 校验 OK，登记已同步，指针以 EVIDENCE_INDEX 登记处为准；对账文档/manifest 本体不在包内） | 同卷快照不满足异地门禁；快照后新文件不在包内；静态/合成 PASS 非构建/启动/KMI/恢复验证 |

### 下一步构建顺序（主机侧，V11）

1. ACK 候选结果落盘 → 核两版 symvers + 两表交集 → 签名三选一定版 → 同批回填本表/SBOM/证据登记。
2. hashtree 全六分区结果落盘后按 8/8 标准登记；供给侧做独立镜像成员清单+重跑求交与 `.mdt` 枚举；dropbear pin aarch64（S-C），互不替代。
3. SiPolicy B 若定版随下一次 FD 重建批次；Mesa M0 定版后才动 overlay/pin。

## 2026-12-24 并行 ML：构建状态 V12（append-only，约 12:46 CST）

> 本节为追加当前口径，不改写上方历史行；与 V11 节冲突时
> 以本节为准（V11「未求值、T4 待 nix」「hashtree 仍
> 2/8」「旧对账 SUPPLIED 23」「回归 80/0/9」均已被下述
> 取代）。主机侧登记 only，未碰设备、本节无新构建；
> 全部产物仍 **UNVERIFIED、禁止刷写**。

| 线 | 当前状态 | 未关闭门禁 |
|---|---|---|
| NixOS / stage1 / dropbear | 便携 Nix 2.36.1 已落地并求值成功（KV，官方 tarball 哈希与官方 `.sha256` 一致、bwrap bind `tools/nix-kv/` 为规范 `/nix`、不建系统用户/服务）；pin 内 dropbear 求值为 **2026.95 达标**（KF 未证项关闭，attr 路径修正为 `legacyPackages.aarch64-linux.dropbear`）；`nixos/flake.lock` 已落仓（593 B，SHA256 `4495f180…965f`，rev `b0447f79…515c`，narHash 已登记）。不得再以「无 nix/未求值」述阻塞：现阻塞为可写 store 的 xattr 方案、A2 产物获取与 S-C 身份/运行未闭合，`SMOKE_LOGIC_ONLY` 上限、T5 未关闭、空钥 fail-closed 不变。依据 [NIX_ACQUISITION_KV_2026-12-24.md](docs/nixos/NIX_ACQUISITION_KV_2026-12-24.md)。 | 可写 store 方案 + A2 产物获取（先 dry-run 登记体积）+ S-C 身份/运行；T5/`SMOKE_PASS_T5` 未关闭，不得宣称 SSH 就绪；真实公钥注入为用户动作 |
| 固件供给 | 供给口径更新（IW/LM/LZ）：369 token × 六源 7,102 条合并求交 SUPPLIED 48 / AMBIG 2 / MISSING 296，LZ 将 aw882xx PID 八 token 改判 **SUPPLIED-EMBEDDED 8**（ACF 内嵌 type-0xa monitor 条目 2 条实证，不并入 SUPPLIED 冒充独立文件）后 MISSING **288**，分布 48/2/8/288/10/2/11；onyx 子集 49 项为 SUPPLIED 27 / AMBIG 2 / PERSIST 1 / EMBEDDED 8 / MISSING **11**（WiFi 5+远程 4+lt9611+NV）。R-070 由 4/7 推进至 **6/7 仍未满足**：子集 MISSING 11 归宿、RTP 映射、AMBIG/bd 分叉、mdt 完整性、`/lib/firmware` 布局、未清单化来源未决；供给存在 ≠ 运行时加载。依据 [FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md) §7。 | R-070 未满足（见左）；manifest/对账表本体入包口径仍待显式定版、不得默认 |
| hashtree | hashtree **8/8**（EC 六分区+回归两分区真实复算全部 PASS、全量 `PASS_STATIC_ONLY` exit 0，LT 已回填），G-D5 hashtree 部分关闭；`fec_verified=false` 边界保留（FEC 只登记哈希、未复算纠错），G-D5 另一半包内 CRC/MD5 清单仍未关闭、G-D5 不整体关闭；只证同版官方样本内部自洽，不证信任根/U1/ARB/可刷。依据 [HASHTREE_EXEC_RESULT_2026-12-24.md](docs/recovery/HASHTREE_EXEC_RESULT_2026-12-24.md)。 | FEC 真实验证与包内 CRC/MD5 清单未关闭 |
| 静态回归 | 静态回归现行口径为 KT 约 12:40–12:42 CST 全套 **87 pass / 0 fail / 10 skip**、相对链接 1632/0，取代 IE 80/0/9；10 SKIP（含 env:nix 系回归未接 KV 路径、非 nix 不存在）须连同 PASS 引用、不折入 PASS，计数为时点量、R-072 不关闭。依据 [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md) KT 节。 | 登记漂移 R-072 不关闭，引用带时点 |
| ACK 候选内核（r15，关键路径） | 不变：本节实查候选目录仍空（0 项），无 symvers/两表，不得预称 KMI 通过 | 关闭标准不变（两版 symvers 对 3905 必需集全等 + 两表交集入档，R-064）；签名三选一不得默认 |

三道未跨之门不变：① 候选 symvers CRC + protected 交集（本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍空 0 项，不预称 KMI、签名三选一不得默认）；② ★备份整镜像 + 异地快照（当前唯一需用户拍板项）；③ 绑镜像哈希的探针单独授权。探针 **NO-GO**、全部产物 UNVERIFIED 禁止刷写不变；本段不授权任何设备动作。依据 [CONSISTENCY_V19_2026-12-24.md](docs/audit/CONSISTENCY_V19_2026-12-24.md) V19-01/03/05/08。

## 2026-12-24 并行 NB：构建状态 V13（append-only，约 12:58 CST）

- **Nix 链增量（取代 ML「可写 store/A2/S-C 未闭合」口径）**：ME `flake.lock` 落仓并只读求值成功，MM 三修复（删失效 `boot.initrd.systemd.enable`、journald 新名、`loglevel` 去重至单个 7）后断言失败 3→2、余两条均为空钥同根 fail-closed；MD 定版 tmpfs 会话 store（xattr 阻塞根因实查，不伪造移除）；MO dropbear A2 substitute 本体执行成功，身份 `SC_IDENTITY_READY_RUNTIME_NOT_RUN`（pin 2026.95、src 与上游 tarball 967/967 逐文件相同、bundled libtom 排除法成立），**非 `SMOKE_PASS_T5`**，runtime `-V`/`-h`（A4）与 reproducibility（A5）未跑。依据 [FLAKE_FIX_MM_2026-12-24.md](docs/nixos/FLAKE_FIX_MM_2026-12-24.md)、[NIX_WRITABLE_STORE_MD_2026-12-24.md](docs/nixos/NIX_WRITABLE_STORE_MD_2026-12-24.md)、[DROPBEAR_A2_MO_2026-12-24.md](docs/nixos/DROPBEAR_A2_MO_2026-12-24.md)。
- **busybox**：MF 实证 pin 默认动态链接、裸拷不成立；MU 已获取 `pkgsStatic.busybox` 1.37.0 静态件（1 路径 substitute、applet 并集 15/15 缺失 0），但 `grep -E`/`od -An -tx1`/busybox `ip` 语法冒烟未实跑（无 qemu-aarch64），applet 存在 ≠ 语法已证，形态定版归接线批。依据 [BUSYBOX_STATIC_FETCH_MU_2026-12-24.md](docs/nixos/BUSYBOX_STATIC_FETCH_MU_2026-12-24.md)。
- **LSM 待拍板（新）**：MR 实证合并 `lsm=landlock,yama,bpf` 净效果为仅 bpf（+capability）、**SELinux 被禁用**（landlock/yama 未编译、死名静默忽略），非无害默认；候选 A `mkForce ["bpf"]`（与现净效果等效、建议项）/ B `mkForce []` / C `mkForce ["selinux" "bpf"]` 待用户拍板，未代选、未改构建输入，不得保留隐式默认。`root=fstab` 与探针打包禁词冲突，探针 cmdline 须与 stage2 分线定版。依据 [CMDLINE_DEFAULTS_MR_2026-12-24.md](docs/nixos/CMDLINE_DEFAULTS_MR_2026-12-24.md)。
- **无钥残余关闭**：MT 试装发现打包器默认调用可产无钥镜像，MV 已修复为三入口默认 require 唯一钥源、无 opt-out（自测 79/79、变异校验真能失败）；真实钥注入仍为用户动作，空钥 fail-closed 不变。依据 [PACKAGER_DEFAULT_REQUIRE_MV_2026-12-24.md](docs/nixos/PACKAGER_DEFAULT_REQUIRE_MV_2026-12-24.md)。
- **mdt/供给**：LQ 判在表七集（adsp/cdsp/modem/wpss/三 dtb）分段完整、编号跳号对应 `p_filesz==0` 空段，wcnss/slpi/spss1t 六源零供给仍未决；BO §6.4 推进，**R-070 仍 6/7 未满足**，分段完整 ≠ PAS/加载证明。依据 [MDT_COMPLETENESS_LQ_2026-12-24.md](docs/hardware/MDT_COMPLETENESS_LQ_2026-12-24.md)。
- **写面**：LP 闭源 DXE 实为 FV 内 54 件、blackbox/logfs 日志写面新登记，MJ 观测纪律已回填 runbook §12；RAM-only 零写入仍为目标表述、未证，SFN PASS 不替代 P-05M/探针授权。依据 [CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md](docs/boot-chain/CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md)。
- **回归（取代 KT 87/0/10）**：LV/MS 终跑约 12:52–12:56 CST **99 pass / 0 fail / 14 skip**（total 113，链接 1772→1798/0，证据哈希 57/0/1），时点量、SKIP 不折入 PASS、R-072 不关闭。依据 [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md) LV 节。
- 三道未跨之门不变：① 候选 symvers CRC + protected 交集（本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍空 0 项，不预称 KMI、签名三选一不得默认）；② ★备份整镜像 + 异地快照（当前唯一需用户拍板项，LSM 为可延后子决策、不连带）；③ 绑镜像哈希的探针单独授权。探针 **NO-GO**、全部产物 UNVERIFIED 禁止刷写不变；本段不授权任何设备动作。依据 [CONSISTENCY_V20_2026-12-24.md](docs/audit/CONSISTENCY_V20_2026-12-24.md) V20-01/03/07/08。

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

## 2026-12-25 今晨口径回填（V23 修复，append-only）

FAIL-5 已用官方 clang r510928 清零（3905/3905、kmi-check 6344/6344）；探针 UKI v3（89 件供应商闭包）静态 ACCEPT；★A 集 7/7 整镜像采集+异地 Drive 加密快照完成，残余 B 集内容与 userdata 核心集（中继停滞，等 WiFi/USB）；L1 WiFi 推荐基线 75 件、显示/触控 93 件、音频 63 件、btqca .ko 静态通过；NixOS minimal 断言 2→0、全构建等 aarch64 builder。三门：①KMI CRC 闭合残余签名定版+运行时 ②★残余 B 集+userdata ③探针绑哈希授权未给。探针 NO-GO，UNVERIFIED 禁刷；本节取代此前「候选目录仍空/★为唯一待拍板」口径，历史正文保留不改。构建面：候选 Image/UKI v3、btqca .ko 已静态产出；NixOS 全构建等 aarch64 builder。
