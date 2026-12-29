# ONYX-LINUX 路线图：阶段、工时、依赖与决策点（ROADMAP）

- 设备：Redmi Turbo 4 Pro（`onyx`，国行 `25053RT47C`，Qualcomm SM8735，Adreno 825，16 GB RAM，HyperOS 3 / Android 16，内核 6.6.77 Android GKI）
- 日期：2026-12-24（Asia/Shanghai）
- 性质：**整合性计划文件，UNVERIFIED。** 只读研究产出：未接触设备、未运行克隆代码/构建、未下载固件、未刷写/写分区。本文不授权任何构建执行、样本下载、设备探针或分区操作；每项授权见 §3 各阶段与 §5 决策清单，须逐项单独取得。
- 路线前提（既有结论，本文不重新论证）：Mu-Silicium / EDK2 UEFI、RAM-only 优先；厂商 GKI 路线为 ACK 精确基线自建 GKI + 布局中性 fragment + 原厂 vendor 模块；Bootloader 已解锁（用户确认，R-001），KSU/SUSFS 可能伪装 `ro.boot.*`/AVB 属性，不得以属性判锁、不得重锁验证；Linux 不得放 `super`、不得占一整槽；NixOS generation 回滚 ≠ 系统恢复；UEFI 识别硬件 ≠ Linux 驱动可用。
- 依据：[RESEARCH_INDEX.md](../RESEARCH_INDEX.md)、[TOMORROW_BRIEFING.md](TOMORROW_BRIEFING.md)（含粗估表）、[UEFI_FEASIBILITY_PHASE1.md](boot-chain/UEFI_FEASIBILITY_PHASE1.md)（A–F）、[PATCH_PORTING_PLAN.md](boot-chain/PATCH_PORTING_PLAN.md)（批次 0–5）、[DT_ACPI_PUBLICATION_DESIGN.md](boot-chain/DT_ACPI_PUBLICATION_DESIGN.md)（批次 4a–4e，任务简报称 4a–4d，以原文为准）、[KERNEL_REUSE_FEASIBILITY.md](kernel/KERNEL_REUSE_FEASIBILITY.md)、[KMI_OFFLINE_CHECK_PLAN.md](kernel/KMI_OFFLINE_CHECK_PLAN.md)、[NIXOS_MINIMAL_DESIGN.md](nixos/NIXOS_MINIMAL_DESIGN.md)、[DESKTOP_PREREQUISITES.md](nixos/DESKTOP_PREREQUISITES.md)（G1–G6）、[RISK_REGISTER_UPDATE.md](risk/RISK_REGISTER_UPDATE.md)（41 条）、[RECOVERY_BACKUP_CHECKLIST.md](risk/RECOVERY_BACKUP_CHECKLIST.md)（★/☆ 两级门禁）。

> **工时口径（全篇适用）**：所有工时均为**估算，非承诺**。`人日` = 1 人 1 个专注工作日（约 6–8 小时有效投入）；`日历` = 单人近全职推进、含下载/构建等待与常规返工、**不含**等待用户授权/决策/样本到位的停滞时间。业余推进（每周约 5–10 小时）时，日历时长粗略为下表日历值的 4–8 倍。区间下限（乐观）假设对应未知项一次证伪/证实成功、无环境故障；上限（悲观）假设出现 §6 所列变量中的一至两项。**某些失败不是「延期」而是路线否决**（如 KMI 必需集 CRC 不匹配且无法定位、ABL 拒绝 RAM 载荷、RamManager 踩踏 FDT 且无保留手段）——此时工时模型失效，须停下来复盘改线，本文不为改线后的路线估时。

---

## 1. 阶段总览与统一命名

### 1.1 为什么需要调和

项目内现存两套阶段命名，且**同名字母含义冲突**，直接混用必然误读：

- 第一阶段报告 §10 的 **A–F** 是**测试阶段**：A 临时启动（RAM-only）、B UEFI 硬件初始化、C 内核最小验证、D 驱动可用性、E NixOS 启动适配、F 双系统架构。
- 汇报稿粗估表的 **A0/A1/A2/B/C/D** 是**推进阶段**：A0 构建 FD、A1 KMI、A2 探针、B DT/FDT+最小系统、C NixOS+存储、D 桌面。
- 冲突实例：汇报稿 B（DT/FDT+USB/SSH 最小系统）≈ 第一阶段 B+C+D 的并集；汇报稿 C（NixOS+存储定版）≈ 第一阶段 E+F 前段；汇报稿 D（桌面）在第一阶段 A–F 中**根本不存在**（桌面是后续预研）。此外还有补丁批次 0–5、DT 批次 4a–4e、桌面门 G1–G6、恢复门禁 ★/☆、风险 G1–G6（与桌面 G1–G6 同名不同义）等多套编号。

### 1.2 主命名选定：S0–S8

**选定 `S0`–`S8`（Stage）+ 描述名为主命名**，旧名只作括注别名。理由：

1. **消除字母冲突**：S 编号与 A–F、A0–D、批次 0–5、G1–G6 均不重名，引用时无歧义；
2. **顺序即依赖主干**：编号递增对应关键路径顺序（并行支线在 §4 标注），读编号即知先后；
3. **粒度对齐门禁**：每阶段以一个可判定的 PASS 门收尾（§3），与授权点一一对应，便于逐项授权；
4. **可扩展**：桌面之后（主线内核、相机/modem 等已排除首发项）可续 S9+，不挤占旧字母。

约定：今后新文档引用阶段一律用 `S<n> <描述名>`；引用旧报告原文时保留其原名并括注 S 编号。桌面门保留 `G1–G6`（DESKTOP_PREREQUISITES 原名），风险报告的门禁 G1–G6 引用时须写「风险门禁 G<n>」以区别。

### 1.3 映射表

| 主命名 | 描述名 | 第一阶段 A–F | 汇报稿 A0–D | 补丁/DT 批次 | 里程碑 |
|---|---|---|---|---|---|
| **S0** | 主机基线与构建放行 | A 的 A-0/A-1 前置（主机侧部分） | A0 前段 | 批次 0 设计 | — |
| **S1** | FD 构建、补丁批次 0–2 与静态验收 | A 的 A-1（打包检查） | A0 后段 | 批次 0、1、2（+0010 host 测试） | **M1** |
| **S2** | KMI 样本、离线比对与候选内核 | （D 的前置门禁，原文未单列） | A1 | —（内核 fragment） | —（M3 前置门） |
| **S3** | 恢复/备份门禁与 RAM-only 探针 | A（A-0 设备侧 + A-2） | A2 | 批次 5 可选诊断形态 | **M2** |
| **S4** | UEFI 硬件、hand-off 与 DT/FDT 发布 | B + C | B 前段 | 批次 3、4a–4d（4e 回归随 S5） | —（M3 前置门） |
| **S5** | 内核最小验证、驱动必需集与 USB/SSH 最小系统（RAM 内） | C 后段 + D + E 前段 | B 后段 | 批次 4d/4e | **M3** |
| **S6** | NixOS 最小系统定版（构建、求值、generation 边界） | E | C 前段 | — | — |
| **S7** | 存储布局定版与双系统共存 | F | C 后段 | — | **M4** |
| **S8** | 桌面（GNOME 先行，门 G1–G6） | （无） | D | 批次 5 显示诊断为 G1 储备 | **M5** |

注：S2 与 S0/S1 无依赖、可并行（见 §4）；S6 的主机侧构建可与 S4/S5 并行准备，但其上机验收依赖 S5。S3 探针不是一次性事件：S4/S5 的每次上机验证都是新的 RAM-only 探针，须重新授权（恢复清单 §6.4），工时在各阶段内计。

### 1.4 阶段总览表（含粗估汇总）

| 阶段 | 一句话目标 | 乐观–悲观人日（估算） | 日历（估算） | 需用户授权 |
|---|---|---:|---:|---|
| S0 主机基线与构建放行 | 补齐免费构建依赖、固定基线 commit、取得构建执行放行 | 0.5–1 | 0.5–3 天 | **构建放行**（plain words） |
| S1 FD 构建+静态验收 | 自建 FD、手工重做批次 0–2、验收 JSON 全 PASS | 1–3 | 1–5 天 | 随 S0 放行；下载子模块/pip 在放行范围内明示 |
| S2 KMI+候选内核 | 样本全集 CRC 比对 PASS、fragment 定版 | 2–6（样本到位后） | 3–10 天 | **样本下载或只读导出**（二选一） |
| S3 备份门禁+RAM 探针 | ★ 门禁齐备、单次 `fastboot boot` 证明执行到 DXE 早期且可回 Android | 1.5–3.5 | 1–5 天（排期主导） | **备份采集 + 探针**（逐项） |
| S4 hand-off+DT/FDT | 运行时 FDT 净化发布、内存图实测、EFI stub 交接成立 | 5–15 | 1–4 周 | 每次诊断探针单独授权 |
| S5 内核+USB/SSH 最小系统 | initramfs→systemd→USB gadget+SSH 登录（RAM 内） | 5–12 | 1–3 周 | 每次上机单独授权 |
| S6 NixOS 定版 | flake 求值/构建、最小系统产物与回滚边界定版 | 3–8 | 1–2 周 | nix 环境获取方式确认 |
| S7 存储+双系统 | 布局定版、落盘、OTA 兼容与恢复预案成立 | 3–10 | 1–4 周 + OTA 观察期 | **GPT/分区/格式化逐项**（最重） |
| S8 桌面 G1–G6 | GNOME 过 G1–G3，G4/G5 整合，G6 可选 | 10–30+ | 3–10 周+ | 长时运行/充电相关确认 |

**总量（估算，非承诺）**：到 M3（SSH 最小系统）约 **15–41 人日**；到 M4（双系统定版）约 **21–59 人日**；到 M5（桌面 G1–G5，G6 可选另计）约 **31–89 人日**。单人近全职日历：M3 约 3–8 周，M5 约 8–20 周（并行支线已折算，见 §4；不含授权/样本等待与 OTA 观察期）。与汇报稿粗估的对账：汇报稿 A0 0.5–2 天只计「构建+验收」本身，本表 S0+S1 为 1.5–4 人日，多出部分是批次 0–2 按语义手工重做（不能机械 apply，移植计划 §3）与 guard 标记等人工核对；汇报稿 B 1–3 周对应本表 S4+S5 的乐观–中段，悲观端因 RamManager/DT 未知上调至合计 2–7 周日历；汇报稿 C 1–2 周与本表 S6 一致，S7 存储落盘为汇报稿未单列的新增计入；汇报稿 D「数周起」与本表 S8 一致并给出上限参考。**上限不是封顶**：音频拓扑、挂起、THP 标定等可能超出（§6）。

---

## 2. 全局门禁与红线（各阶段共同）

1. **授权分层**：云端/主机侧只读研究可自主推进（用户既有授权）；以下动作**逐项单独授权、互不替代**：运行克隆代码构建、下载大样本包、设备只读导出、每次 RAM-only 探针、任何写分区/GPT/切槽/格式化、长时无人值守运行。一次探针授权不沿用到下一次。
2. **禁止项**（风险登记 §7、恢复清单 §5）：写 boot/init_boot/vendor_boot/dtbo/vbmeta/super/uefi/xbl/abl 等关键分区（S7 定版前）；改 GPT；切槽试错；重锁；禁用 AVB/verity；擦除 persist/modemst；跨 CN/Global 混刷；降级绕 ARB；用改 CRC/vermagic/强制加载绕过 KMI；失败后重试或改走刷写。
3. **证据纪律**：每阶段 PASS 须有落盘证据（哈希、JSON、日志、时间线），标注证据等级；合成自测、主机验收、第三方记录不得表述为本机验证；`Booting OKAY`、面板颜色、USB 时长、no-return 单独均不构成 PASS（R-007/R-040）。
4. **停止条件**（任一成立即停相关阶段、复盘、重新授权）：需写关键分区才能继续；验收/CRC 门不过；电量 <50% 或无法确认；备份/ROM/ARB 未核清；探针出现 Device Error/Load Error/EDL/不可回 Android/槽位或 retry 异常；策略拦截；未脱敏 PII；历史文件被覆盖。
5. **备份先行**：探针前 ★ 门禁、破坏性操作前 ★+☆ 全量门禁（恢复清单 §2/§4）；研究成果每阶段快照+SHA256SUMS，异地副本待用户定介质（R-038）。

---

## 3. 各阶段详情

### S0 主机基线与构建放行

- **目标**：把「不能构建」变成「可构建且基线可复现」：补齐免费依赖、固定全部上游 commit、取得构建执行放行。
- **输入/前置**：BUILD_ENV_AUDIT/BUILD_READINESS 缺口清单（pip 依赖、交叉工具链组件、6 子模块约 4.7 GB 未拉、nix 缺失、内存 available 约 0.2–0.4 GiB）；Mu-Silicium HEAD `96d84def…`、onyxPkg `97b11820…`、UniXNU-onyx `e7962aa6…` 已记录。构建尝试已被系统执行风险拦截两次、无产物（BUILD_ATTEMPT_LOG 及重试日志），转述批准不能覆盖拦截。
- **产出物**：依赖补齐记录（venv pip 包、子模块拉取清单与哈希）、基线锁定表（commit/工具链版本）、构建命令与限并行策略记录。
- **退出判据（PASS 门）**：用户以 plain words 直接确认放行处理 Mu-Silicium 克隆内容（拉子模块、venv 装免费 pip 依赖、运行上游 `build_uefi.py`，产物 UNVERIFIED、只做静态验收、绝不上机）；且主机侧依赖自检通过（工具链/pip/子模块齐备、磁盘与内存预算明确）。无放行 = BLOCKED，停在研究层，不绕过拦截。
- **依赖**：无前置阶段；是 S1 的硬前置。
- **粗估工时（估算）**：0.5–1 人日；日历 0.5–3 天。变量：子模块约 4.7 GB 下载速度与完整性、pip 包与主机 Python 版本兼容、放行确认的等待（不计入日历）。
- **用户授权**：**构建放行（本阶段核心决策 D1）**；放行文本须明示覆盖子模块下载与 pip 安装的来源（公开免费源）。

### S1 FD 构建、补丁批次 0–2 与静态验收

- **目标**：产出第一个自建 onyx FD 并打包为满足 ABL 约束的 boot 镜像，静态验收全 PASS。
- **输入/前置**：S0 PASS；移植计划批次 0（`kernel_compression=none`、打包后清零 `text_offset` 并记录原值、记录实际 shim 尺寸）、批次 1（BootShim：0001 的 `image_size=shim+FD` hunk + 0007 双向 overlap 拷贝/cache 维护合并重做、确认不写 x0）、批次 2（SEC 守卫 0008 + 0009 子集：FdtLib 映射、`-DONYX_FDT_HANDOFF=1`、可选 FILEALIGN/Brepro，剔除 UniXNU/诊断接线）；0010 host 测试随批移植。补丁基线是 fork 而非上游 HEAD，**按语义手工重做，不能机械 apply**。
- **产出物**：FD 文件（恰 3 MiB）+ 打包镜像 + boot.json（text_offset 原值应为 FD_BASE `0xA7100000`、镜像 sha256、压缩选择）+ 验收 JSON + host 测试结果 + 构建日志与补丁集记录（干净树、已记录补丁集，避免 dirty 产物）。
- **退出判据（PASS 门）**：`accept-onyx-image.py`（传实际 `--shim-size`、`--fd`、`--require-dtb`）输出 `verdict:"ACCEPT_STATIC_ONLY"` 且 `text_offset_zero`/`kernel_not_gzip`/`header_version_4`/`image_size_shim_plus_fd`/`appended_dtb_magic`/`fd_size_exact` 全 PASS；负例自检成立（未清零/gzip 镜像应 REJECT）；人工核对：FD 内含 SEC guard 标记（证明 `-DONYX_FDT_HANDOFF=1` 未漏传——漏传不报错、只产出无守卫 FD，是本阶段最隐蔽的失效）、BootShim 源码不写 x0、无 UniXNU/诊断驱动误入模块清单。**ACCEPT 只证明静态打包约束，不证明能启动。**
- **依赖**：S0；与 S2 并行。
- **粗估工时（估算）**：1–3 人日；日历 1–5 天。变量：OOM（主机内存紧张，须限并行、RELEASE 先行；见 §6）、DSC 上下文手工落位返工、子模块版本漂移、构建不可复现排查。
- **用户授权**：在 S0 放行范围内执行；若需更换构建主机/使用外部服务器，另行确认（§7 免费路径优先）。本阶段**不上机**。

### S2 KMI 样本、离线比对与候选内核

- **目标**：证明（或证伪）「ACK 精确基线自建 GKI + fragment」与原厂 vendor 模块的符号 CRC 全量兼容，定版 fragment 与必需模块集。
- **输入/前置**：ACK `android15-6.6-2025-03` @ `8d05d8f2…`；fragment 草案 8 项布局中性只加法（合成自测 15/15，真实 merge/KMI 未跑）；`kmi-check.py` 合成自测 10/10；样本锁定同版本国行 `OS3.0.303.0.WOLCNXM`（Recovery 9.0 GB 够 KMI / Fastboot 11.6 GB 兼恢复骨干），目前仅第三方索引 T1 线索、未核到官方页条目、未下载。模块全集预期：vendor_dlkm 394 + system_dlkm 96 + 140 个未匹配来源（疑 vendor_boot 第一阶段模块，R-005）。
- **产出物**：样本哈希清单与来源等级记录；候选内核 `Module.symvers`（纯基线对照组 + fragment 组）；vendor 导出 symvers（D4，脚本多 `--reference` 接口已预留，导出段解析待样本到位后以样本校验再写）；KMI 比对 JSON 报告（必需集与全集分开）；protected/unprotected 符号门核对记录；fragment 定版与禁用模块清单（与 initramfs 闭包一致）。
- **退出判据（PASS 门）**：必需模块集（第一阶段 UFS/clk/regulator/pinctrl/USB + 显示/触控/网络）符号 CRC 全 matched、无 missing（参考集含 D4 后）、vermagic 后缀全等（`--vermagic-policy fail`）；纯基线对照组先 PASS（零点不 PASS 则问题在基线/工具链，不在 fragment）；fragment 逐项二分后 mismatch=0。样本不全只能标「部分样本」，不得称全量 PASS。CRC PASS 的准确表述仅为「样本集 S 上 CRC 全等」，不等于驱动可用（CFI、签名/protected、依赖闭包、DT/firmware 均在门外）。
- **依赖**：与 S0/S1 并行；是 S5 驱动加载的硬前置（S3 探针本身不依赖 S2，但 S5 前必须 PASS）。
- **粗估工时（估算）**：样本到位后 2–6 人日（其中纯比对运行 0.5–1 天，与汇报稿 A1 一致；其余为样本提取/校验、D4 导出解析、候选内核构建与 fragment 二分重建）；日历 3–10 天。变量：样本来源核实与下载（9–11.6 GB）、140 模块来源定位、mismatch 归因轮次、内核构建环境（工具链钉版、CFI/LTO/SCS 一致性）。
- **用户授权**：**样本路径二选一（D2）**——确认下载哪个包、接受 T1 线索+小米域名+全校验链还是先找官方入口、存放位置；或授权只读导出自有设备模块。专有模块只在本机比对、不再分发/上传；不运行包内任何二进制/脚本。

### S3 恢复/备份门禁与 RAM-only 探针

- **目标**：在门禁齐备下单次 `fastboot boot` 证明 CPU 真正进入 UEFI DXE 早期，且失败可回 Android/fastboot、全程不写分区。
- **输入/前置**：S1 PASS（验收 JSON+镜像哈希）；恢复清单 ★ 最低门禁（GPT/super 元数据、当前槽关键分区、persist/modemst 类、userdata 不可替代数据文件级备份、KSU 配置、研究成果异地快照）任一缺失默认 NO-GO，豁免须明示接受 R-018/R-033 残余；电量 ≥50% 并接稳定电源；恢复预案纸面走通；观测判据预先写明（多证据：时间线/日志/面板/USB 枚举，hash 绑定）。
- **产出物**：探针日志包（命令原文、主机输出、屏幕记录、时间线、探针前后槽位/retry/电量对照、镜像 hash 当日复算记录）；结论标注证据等级；风险登记 R-007/R-033/R-034/R-040 状态建议。
- **退出判据（PASS 门）**：有时间线/日志证据证明执行到 DXE 早期（非仅 `Booting OKAY`）；结束后回 Android/fastboot 且基线功能复验通过；未写分区、槽位未切换。FAIL（Device Error/Load Error/仅回 fastboot/无输出复位）即停，不重试、不改刷写；门禁未齐或无授权 = BLOCKED。
- **依赖**：S1；备份采集可与 S1/S2 并行准备。S4 的一切上机验证以本阶段方法论为模板、逐次重新授权。
- **粗估工时（估算）**：1.5–3.5 人日（门禁准备与备份采集 1–3、探针执行与复盘 0.5）；日历 1–5 天，排期与用户在场主导。变量：备份采集范围（官方样本替代 vs 本机只读导出）、官方包来源核实进度、探针结果判读争议（观测手段弱，R-040）。
- **用户授权**：**逐项**——备份采集（涉设备只读导出）、单次 RAM-only 探针（明示接受槽位 retry 未知 R-033、ramdisk/FDT 交接未知 R-034）；授权不沿用。

### S4 UEFI 硬件、hand-off 与 DT/FDT 发布

- **目标**：UEFI 内硬件可达（UFS/FAT、GOP 或明确降级、USB/按键），且能把**运行时 FDT（净化副本）+ 正确内存图**经 `EFI_DTB_TABLE_GUID` 交给 Linux EFI stub，ExitBootServices 成立。
- **输入/前置**：S3 PASS；补丁批次 3（hand-off 重设计：排序 Fat→SimpleFb→payload 卷→Buttons→hand-off，吸收 0014/0016–0020 经验，排除已证伪的 ReadyToBoot/BdsArch/TPL 触发点；启动对象改为 loader，payload/ESP 承载方式定版）；DT 设计批次 4a（Mu_Basecore 锁定版 DtPlatformDxe 审计：默认偏好、变量写路径、分配类型——决策 D-DT-1）、4b（loader 实现：FDF 启用 DtPlatformDxe 不加 FREEFORM 静态段、DSC 覆盖 `DtPlatformDtbLoaderLib`、复制+净化 `/chosen`+fail-closed）、4c（诊断探针构建：枚举 configuration table、dump DT 哈希/chosen/内存图）、4d（内核最小交接，内容标记 initramfs）。
- **产出物**：hand-off 驱动与 loader 配置（无 dtb 覆盖项）；DT 发布实现与 host 单元测试（净化策略表逐行）；诊断 FD 与生产 FD 哈希/命名区分；4c dump 证据包；内存描述符实测表与期望表对照记录。
- **退出判据（PASS 门）**：4c 判据——存在且仅存在一份 `EFI_DTB_TABLE_GUID`、无 ACPI RSDP（厂商驱动自发发布须定位抑制）、DT 为运行时 FDT 净化副本（chosen 无 ABL initrd 范围、bootargs 白名单、IORT coherency fixup 幂等）、DT 副本描述符为 `EfiACPIReclaimMemory`/`EfiReservedMemoryType`、原 FDT/initrd 区为 Reserved、内存图与 DT memory/reserved-memory 一致；4d 判据——stub 采用固件 DT、initrd 为标记内容（证实/证伪 ramdisk 保留假设）、EBS 成功、initramfs shell 稳定 ≥60 s。静态脚本 PASS 不能替代 4c/4d 探针证据。
- **依赖**：S3；S2 的候选内核供 4d 使用（4a/4b 主机侧可与 S2/S3 并行）。批次 5 显示诊断（GDSC scout）为可选并行储备，不阻塞本阶段（GOP 不可见时以日志/USB 观测降级推进，但须明示）。
- **粗估工时（估算）**：5–15 人日；日历 1–4 周。变量（本阶段是全项目最大未知集中地，R-034 残余高）：RamManager 是否尊重 FDT/initrd 保留（只能探针 dump 证伪）、x0 FDT 与 XBL DT 是否同一份、厂商驱动自发 ACPI、EBS 回调行为、payload 通道选择、每次探针的授权与排期、观测判读返工。
- **用户授权**：每次诊断/交接探针单独授权；若 stock DtPlatformDxe 存在变量写路径，改自备驱动（D-DT-1），不得以写 `uefivarstore` 换取推进。

### S5 内核最小验证、驱动必需集与 USB/SSH 最小系统（RAM 内）

- **目标**：在 RAM 内跑通「内核 + vendor 模块必需集 + initramfs → systemd → USB gadget 网络 + SSH 登录」，显示/触摸非前提（USB/SSH 降级先行）。
- **输入/前置**：S4 PASS（DT/内存图/EBS 成立）；S2 PASS（KMI 必需集）；initramfs/USB 设计（gadget 先于 rootfs、NCM+ACM+SSH、登录死锁构建期 fail-closed 修复、ramoops 降级链、假设表 A1–A12）；USB gadget config 已离线实证 ACK 基线 `CONFIGFS_NCM/ACM=y`（源码依据级），UDC 注册/角色/ADSP 链须探针；模块闭包按 `modules.dep` 顺序（`modules.load` 非依赖序）；电量/电压可读 + battery-guard 低电保护为 L0 前置（R-039），不随桌面后置。
- **产出物**：最小系统镜像（内核+initrd，内容清单与哈希）；模块闭包与 firmware 路径清单；上机证据包（dmesg/sysfs 摘录、USB 枚举、SSH 登录记录、日志持久化/ramoops 记录）；驱动必需集 probe 结果表（UFS/USB/PMIC/充电只读遥测等，逐项标注证据等级）。
- **退出判据（PASS 门）**：冷启动（RAM 路径）进 systemd multi-user、USB gadget 网络通、SSH 密钥登录成功、UFS 只读/读写按设计验证、电量可读且 battery-guard 就绪、重启可回 HyperOS、槽位/retry 无异常。任一桌面相关子系统（显示/触摸/音频）未过不阻塞本门，但不得宣称可用。
- **依赖**：S2 + S4 双硬前置；S6 的 flake/产物准备可并行，但上机验收在本阶段完成。
- **粗估工时（估算）**：5–12 人日；日历 1–3 周。变量：模块闭包/加载序调试（无串口，靠日志回传）、UDC/角色链、firmware 加载顺序（ADSP/CDSP 等）、SELinux permissive 策略、cmdline 与 `CMDLINE_EXTEND` 共存、探针轮次。
- **用户授权**：每次上机单独授权；涉及充电/长时运行的测试须确认 5V 限流与有人值守（快充/PD 协商后置，首发只读遥测+低电守护）。

### S6 NixOS 最小系统定版

- **目标**：把 S5 的最小系统收敛为可复现的 NixOS 产物：flake 求值/构建成立、stage-1/stage-2 边界与 generation 回滚边界定版、凭据不进仓库。
- **输入/前置**：S5 PASS（或主机侧部分与 S5 并行）；nixos/ 草案（UNVERIFIED、未求值未构建，静态自检 P0 确认 0/P1 6/P2 8，含登录死锁与通用内核静默顶替两项须修复）；nix 环境（本机缺失）；nixpkgs pin（草案仍分支名占位）；aarch64 构建方式（原生/远程 builder 优先吃官方 cache，binfmt QEMU 次之，cross 最易踩包级问题）。
- **产出物**：pin 后的 flake + lock；求值检查记录（`nix flake check` 级别起）；最小系统构建产物与哈希、闭包体积记录；stage-1（kernel+DTB+initrd+cmdline 固定）/stage-2（generation 更新）边界文档；SSH 主机密钥持久化与用户凭据离线保管方案。
- **退出判据（PASS 门）**：flake 纯求值通过、最小系统构建成功且产物哈希可复现记录、登录死锁类 P1 项关闭（构建期 fail-closed：空 authorizedKeys+禁密码+root 锁不得产出）、通用内核顶替被显式禁止、generation 回滚边界与 §2 红线一致（只回滚 stage-2）。上机复验沿用 S5 判据（RAM 路径）。
- **依赖**：主机侧与 S4/S5 并行；定版依赖 S5 的内核/模块闭包结论。
- **粗估工时（估算）**：3–8 人日；日历 1–2 周（与汇报稿 C 前段一致）。变量：nix 环境获取与 builder 速度、cache 命中率（自建 Mesa 等不在 cache，但那是 S8）、P1/P2 修复轮次、initrd 体积约束（若走 boot 镜像路径 96 MiB 上限）。
- **用户授权**：nix 环境获取方式确认（本地安装/远程 builder/免费服务器，见 §7）；凭据注入方式由用户保管，不进 flake/仓库。

### S7 存储布局定版与双系统共存

- **目标**：Linux 落盘且与 HyperOS 长期共存：布局定版、启动选择成立、OTA 不破坏、恢复预案可执行（纸面+文件级演练）。
- **输入/前置**：S5/S6 PASS；布局选项结论（长期倾向独立 `linux` 分区 + ESP，门禁最重；super/占槽否决；userdata 文件镜像被 FBE 结构性阻断）；未解项：super 物理尺寸三套值矛盾（R-004）、VAB COW 空间阈值（L-009）、OTA 写入清单（L-006）、FBE 形态实测、ARB 索引；恢复清单 ☆ 全量门禁（双槽启动镜像、动态分区参照、userdata 全量、官方包完整校验链、恢复主机只读识别演练）。
- **产出物**：布局定版文档（GPT 实测依据、分区大小与 COW 预留计算、ESP/payload 承载）；OTA 前检测清单与 OTA 后验证清单；备份集（当前有效集+上一有效集）与版本匹配矩阵；恢复演练记录（纸面+文件级，不含真实刷写）。
- **退出判据（PASS 门）**：双系统均可启动切换（多次冷启复现）、HyperOS OTA（或 OTA 包离线写入集核对）不覆盖 Linux 入口/rootfs、vbmeta 保持原厂、retry 不耗尽、备份集哈希全量校验通过且恢复预案每步文件齐备。**未经历真实 OTA 的，PASS 须标注「OTA 兼容为离线核对级」**，真实 OTA 后复验为后续观察项。
- **依赖**：S6；是全项目授权最重、不可逆性最高的阶段。
- **粗估工时（估算）**：3–10 人日；日历 1–4 周 + OTA 观察期（不可排期）。变量：GPT/COW/OTA 未知项的离线核实难度、备份采集完整度、布局实施窗口与用户在场、OTA 实际到达时间。
- **用户授权**：**逐项单独**——GPT 修改、userdata 缩容、格式化新分区、写 ESP/boot 载体、任何刷写；每项授权前复核 ☆ 门禁与备份有效期（OTA/写分区/切槽后旧备份集失效，恢复清单 §3.4）。

### S8 桌面（GNOME 先行，门 G1–G6）

- **目标**：在 S7（或 RAM/落盘均可的桌面 generation）上过桌面门：G1 KMS modeset → G2 GPU 加速 → G3 触摸 → G4 音频 → G5 电源整合 → G6 挂起（默认禁用，可长期不做）。先 GNOME/Mutter（yupei 同 SoC 厂商栈实证）后 KDE/KWin 对照。
- **输入/前置**：L0 最小系统验收（S5）且 SSH/USB 通道在桌面失败时保持可用；桌面为独立 generation/host 配置，不影响 L0 登录与回滚；自建 Mesa overlay（Turnip KGSL backend + 可能的 Adreno 825 chip-id 补丁）为桌面闭包唯一必须自建的图形组件；THP 解码守护进程（NT38771 原始帧→uinput MT，几何/阈值须 onyx 标定）；音频 AudioReach 拓扑（两组功放 AW882xx/SIA91xx 分工与 PID 未知，ACDB/ACF 禁跨机型）；传感器 SSC 桥接为并行体验项不设门。
- **产出物**：逐门实测记录（判据见 DESKTOP_PREREQUISITES §4：G1 含 DPMS 循环 ≥10 次、G2 含 AddFB 格式清单与 ≥1 h 稳定、G3 含坐标误差与录制回放标定、G4 PipeWire 枚举与播放/录音、G5 UPower 一致性与熄屏电流实测、G6 含 ≥20 次挂起循环）；Mesa overlay 与 THP 解码器等设备层资产（与桌面选择解耦）；降级状态明示（无声、软件渲染、不支持挂起等）。
- **退出判据（PASS 门）**：分门判定，G1→G2→G3 严格串行，G4/G5 可并行，G6 最后且可选。**M5 桌面里程碑以 G1–G3 PASS + G5 安全项 PASS 为最低线**（可用桌面），G4 无声可接受但须明示，G6 未过须明示「不支持挂起、熄屏 idle」。USB 键鼠/外接显示不预设为可靠降级（host 角色链/DP altmode 未实测前只算候选）。
- **依赖**：S5（L0）硬前置；S7 落盘非硬前置（桌面闭包体积 GiB 量级须在 S7 布局预留中计入）；G3 前禁止提前投入项（双桌面并行、Phosh/Plasma Mobile、HDR/VRR、指纹/相机/modem、主线 drm/msm 并行开发等，DESKTOP_PREREQUISITES §6）。
- **粗估工时（估算）**：10–30+ 人日；日历 3–10 周+。分项参考：G1–G2 约 4–10、G3 约 3–8、G4 约 2–8（可放弃至无声 L0/蓝牙音频替代）、G5 约 1–4、G6 约 2–?（可能长期不做）。变量见 §6（THP 解码、音频拓扑、GBM 10 bpc 类坑、背光曲线）。
- **用户授权**：长时运行与充电相关测试确认（battery-guard 失效即停桌面长时运行）；中文输入需求与目标缩放值由用户在 G3 后定版（决策 D13）。

---

## 4. 依赖图、关键路径与可并行项

```text
                         ┌─ S2 KMI样本/比对/候选内核 ──────────────┐
                         │   (样本授权 D2; 与 S0/S1/S3准备 并行)     │
                         │                                          ▼
 S0 放行 ─▶ S1 FD构建/验收 ─▶ S3 ★门禁+RAM探针 ─▶ S4 hand-off/DT-FDT ─▶ S5 内核+USB/SSH ─▶ S7 存储/双系统 ─▶ S8 桌面G1-G6
              │                    ▲                    ▲  (4a/4b主机侧可提前)        ▲                    ▲
              │                    │                    │                            │                    │
              └─ 备份采集准备 ──────┘                    └─ S6 flake求值/构建(主机侧) ─┴─ S6定版 ──────────┘
                                                            (与 S4/S5 并行, 定版依赖 S5)
 可选支线: 批次5 显示诊断(GDSC scout) ──▶ S8/G1 储备, 不阻塞主干
           传感器/Wi-Fi/蓝牙/音频拓扑离线研究 ──▶ S8/G4 并行体验项, 不设门
           主线内核跟踪(SM8735 零支持) ──▶ 背景跟踪, 不投入主干工时
```

- **关键路径**：`S0 → S1 → S3 → S4 → S5 → S7 → S8(G1→G2→G3)`。其中 S4 是关键路径上不确定性最大的一段（R-034），S3/S4/S5 的每次上机都受授权与排期约束，日历时长对探针轮次敏感。
- **次关键路径**：`S2 → S5`。S2 若样本迟迟未落实，将在 S5 入口成为阻塞；故样本决策（D2）应尽早，与 S0 放行并列为第一批决策。S6 主机侧若拖延，将在 S7 入口阻塞。
- **可并行项**（单人推进时为「可交错」而非真并行，但互不阻塞、适合填补等待期）：
  - S2 全部（样本到位后）与 S0/S1/S3 准备；
  - 备份采集与恢复预案（S3 前置）与 S1/S2；
  - DT 批次 4a 审计、4b 实现与 host 测试（S4 主机侧）与 S2/S3；
  - flake 求值/最小系统构建（S6 主机侧）与 S4/S5；
  - 面板/触摸/音频/充电离线深挖、传感器桥接研究与 S5–S7；
  - 研究成果备份/异地快照与全程。
- **不可并行/不可跳步**：S3 探针不得在 S1 验收前；S4 的 4c/4d 不得在 S3 方法论成立前；S5 驱动加载不得在 S2 必需集 PASS 前；S7 落盘不得在 S5/S6 与 ☆ 门禁前；S8 的 G2 不得在 G1 前、G3 不得在 G2 前（判据依赖）；任何阶段失败不得以跳步或刷写绕过。

---

## 5. 决策点清单

> 「最晚不决策的代价」指拖过该时机后，工时/风险的增量或选项的丧失。默认选项 = 用户未另行指示时，计划按此推进（涉及授权的默认一律为「不执行、停在门前」）。

| ID | 决策内容 | 时机 | 最晚不决策的代价 | 默认选项 |
|---|---|---|---|---|
| D1 | 构建执行放行：plain words 确认处理 Mu-Silicium 克隆内容（拉子模块、venv pip、运行上游构建脚本，产物只做静态验收、绝不上机） | S0，当前唯一解锁 FD 构建的决策 | S1 及全部下游停滞；研究层结论随上游漂移贬值（R-031） | 不放行则停在研究层，不绕过系统拦截 |
| D2 | KMI/恢复样本路径：下哪个包（Recovery 9.0 GB / Fastboot 11.6 GB）、接受 T1 线索+小米域名+全校验链还是先官方入口、存放位置；或只读导出自有设备 | 与 D1 并列尽早；S2/S3 门禁前必须定 | S2 阻塞并传导至 S5；恢复骨干（R-018）长期不成立，S3 ★ 门禁可能需豁免 | 不下载、不碰设备；先做来源核实与校验链准备 |
| D3 | 备份采集范围与异地介质：★ 项采集方式（官方样本替代 vs 本机只读导出）、persist/modemst 加密存放、研究成果异地副本介质 | S3 探针前 | 探针 NO-GO 或被迫豁免（残余风险上升）；同卷备份不防整卷丢失（R-038） | 任一 ★ 缺失默认 NO-GO；敏感备份加密、永不外传 |
| D4 | 单次 RAM-only 探针授权（含明示接受 R-033 retry 未知、R-034 交接未知、电量/恢复预案确认） | S1 PASS + ★ 门禁齐备后；此后每次上机重复决策 | S4 以后全部上机验证停滞；主机侧设计无法证伪、返工风险累积 | 不授权不上机；授权单次有效、不沿用 |
| D5 | 打包变量：`kernel_compression=none`（有 onyx 第三方证据）vs 后续单独验证 gzip；append DTB 仅供 ABL 加载、不作运行时 DT | S1 批次 0 定版；gzip 作为独立变量在 S3 后另议 | 混变量探针结果不可归因，浪费探针次数并叠加 R-033 | 先 none；gzip 不与首探针同批 |
| D6 | D-DT-1：stock DtPlatformDxe vs 自备最小发布驱动（取决于 4a 审计：默认偏好、变量写路径、分配类型） | S4 批次 4a 审计后、4b 落码前 | 落码返工；若变量写路径被触发，破坏 RAM-only 前提 | 任一审计项不可接受即自备驱动；不通过写变量「修正」偏好 |
| D7 | initrd 通道：loader LoadFile2/`initrd=` 正式加载（默认）vs 采用 ABL ramdisk（须内容标记探针证实保留后才可切换）；`/chosen` 净化策略随之定版 | S4 批次 4d 前 | chosen 策略与 SEC 守卫 fail-closed 语义冲突未解，内核可能用错 initrd/cmdline | 删除 ABL initrd 范围、白名单 bootargs、LoadFile2 加载 |
| D8 | hand-off 时机与 payload 承载：dispatch 内直启 vs DeviceBootManagerAfterConsole；ramdisk FAT / ESP / UFS 分区承载 loader 与配置 | S4 批次 3 设计定版 | hand-off 代码与排序返工；payload 卷未就绪时 loader 无配置可读 | 排序终局 Fat→SimpleFb→payload→Buttons→hand-off；承载方式以 S3/S4 探针证据定 |
| D9 | fragment 取舍与模块禁用清单：某 fragment 项若破 CRC，找等价替代（`=m`/userspace 绕法）还是记录功能降级；非必需模块 mismatch 的禁用处置 | S2 比对结果出来后、S5 闭包定版前 | systemd 缺项与 KMI 兼容二选一被迫临场决定；禁用清单与闭包不一致致启动失败 | 不硬闯：降级并记录（如无 VT 的 seatd 绕法）；不启用 USER_NS/PID_NS/NF_TABLES/VT |
| D10 | nix 环境与构建方式：本地安装 / 远程 builder / 免费服务器；aarch64 原生 vs binfmt vs cross | S6 主机侧启动前（可提前与 S4 并行准备） | flake 长期未求值，P1 问题累积到 S7 入口爆发 | 免费路径优先（§7）；最小系统压小包集吃官方 cache |
| D11 | 存储布局定版：独立分区+ESP 的大小/位置、COW 预留、是否接受 userdata 缩容与清数据风险 | S7 入口，☆ 门禁与 GPT/COW/OTA 未知项核实后 | 落盘无限期推迟（可长期停在 RAM-only 最小系统）；仓促定版的代价是 OTA 失败或数据丢失 | 门禁未齐不落盘；不放 super、不占整槽、不动 GPT |
| D12 | OTA 策略：HyperOS OTA 前检测、OTA 后双系统复验、备份集失效与重采的执行纪律 | S7 定版时写入清单；每次 OTA 前执行 | OTA 覆盖 Linux 入口或使备份集悄然失效（R-003/R-006） | NixOS 与 HyperOS OTA 完全解耦、互不触发；OTA 后先验 Android 再验 Linux |
| D13 | 桌面定版：GNOME 首试后是否对照 KDE；中文输入需求；目标缩放值（整数先行）；无声接受度；挂起是否投入 | G3 通过后（输入/缩放）；G4 前（无声/蓝牙替代）；G6 前（挂起投入） | 双桌面并行构建浪费闭包工时；OSK/输入法组件选错返工 | 先 GNOME、整数缩放、禁用自动挂起、无声 L0 可接受、蓝牙音频替代优先 |
| D14 | 充电与长时运行边界：5V 外部限流、有人值守、battery-guard 阈值；快充/PD PPS/无人值守插电是否立项 | S5 长时测试前定底线；快充立项在 S8 后另议 | 电池安全风险（R-039，I=5）；hl7603 升压转换器误改写风险 | 首发只读遥测+低电守护+温度告警+5V 限流；快充/PD 后置，确认负载前禁止改写 hl7603 |

---

## 6. 风险驱动的工时变量

下表把主要风险映射为「如何拉长工时」；概率/影响与残余等级引风险登记（41 条，高 24/中 13/低 4；残余高仅 R-034/R-035）。

| 变量 | 关联风险 | 拉长机制 | 工时影响（估算） | 缓解/提前量 |
|---|---|---|---|---|
| 构建 OOM / 环境缺口 | R-037（中） | 主机 7.8 GiB、available 约 0.2–0.4 GiB，EDK2/内核/nix 构建限并行仍可能 OOM 中断、重跑；子模块 4.7 GB 下载失败重试 | S1/S2/S6 各 +0.5–2 天；极端时构建不可完成、须换主机（§7） | RELEASE 先行、限并行、浅克隆、免费服务器（ARM64 4 核+/16 GB）显著改善 |
| 样本下载与来源核实 | R-018/R-023（高） | 9–11.6 GB 下载、T1 线索未达官方条目、校验链（来源交叉/域名/包级哈希/vbmeta 链）任一不过须换源重下；CN/Global 错配样本结论无效 | S2/S3 前置 +1–5 天日历（多为等待）；错源样本使比对工时作废重来 | D2 尽早决策；先 Recovery 包够 KMI、Fastboot 包兼恢复骨干，一次下载两用 |
| KMI 不匹配 | R-035（残余高）、R-005/R-013/R-017 | mismatch 归因（fragment 二分/工具链/基线/样本世代）每轮含内核重建+重比对；140 模块来源不明使基线不完整；protected 符号门另查 | S2 +2–10 人日；必需集 mismatch 无法定位 = 路线 (a′) 否决、改线重估（不在本表） | 纯基线对照组先行；工具链钉版；逐项二分；禁用清单兜底非必需模块 |
| RamManager 保留未知 | R-034（残余高） | 运行时 RAM 扩展若不尊重静态 Reserv/SEC 保留 HOB，FDT/initrd 被踩踏；须前移复制时机、补保留声明、多次 4c dump 证伪 | S4 +3–10 人日；无保留手段 = 交接不成立、改线 | SEC 守卫+复制双保险设计已备；4c dump 先于真启动内核（4d） |
| ramdisk 通道未知 | R-034、R-007（高） | ABL 忽略/合并传入 ramdisk 时，payload 承载须改道（ESP/UFS/LoadFile2），hand-off 与 chosen 策略连带改 | S4/S5 +2–6 人日 | D7 默认 LoadFile2；内容标记 initramfs 一次探针定性 |
| 槽位 retry 未知 | R-033（高，I=5） | 不是工时变量而是**探针预算变量**：每次探针可能消耗未知 retry，限制可试错轮次，迫使主机侧准备更充分、判读更保守 | 间接拉长 S3–S5 日历（准备/复盘占比上升）；retry 异常即全停 | 单次探针、失败不重试、探针前后只读记录；主机侧 host 测试与诊断构建先行 |
| GOP/GDSC 与无串口观测 | R-040（高）、R-019 | 菜单不可见、颜色/闪烁编码已证伪，判读靠时间线/日志多证据；误判 PASS/FAIL 浪费探针轮次 | S3–S5 每轮 +0.5–1 人日复盘；S8/G1 显示定位 +2–5 人日 | hash 绑定+时间编码方法论；批次 5 scout 储备；simpledrm/SSH 降级 |
| THP 触摸解码 | R-019（高） | NT38771 只出原始帧，解码守护进程须自写并按 onyx 几何/固件（tm/csot）标定，边缘/手势/DPMS 恢复逐项调 | S8/G3 +3–8 人日；标定不收敛时桌面停在「显示验收载体」 | yupei/sheng 框架先例；录制回放标定；USB 键鼠/SSH 降级（须实测） |
| 音频拓扑 | R-019、驱动预研 | AudioReach 全栈（ADSP PD+ACDB+mixer）、两组功放分工与 PID 未知、ACDB 禁跨机型（可伤扬声器），配置不可复用 yupei | S8/G4 +2–8 人日或放弃至无声；误配有硬件损伤风险、须保守试探 | 无声 L0 可接受、蓝牙音频替代优先；音频不阻塞 G5 |
| 充电/电池安全 | R-039（高，I=5） | battery-guard 参数须按 onyx 电池重标定；MCA 临界电量无人处理可过放（yupei 实证 2.5 V）；快充门控未解 | S5/S8 长时测试排期受限（有人值守）；标定 +1–3 人日 | L0 即含 guard；5V 限流；快充/PD 后置（D14） |
| 存储/OTA 未知 | R-036/R-004/R-006/R-027（高） | super 尺寸矛盾、COW 阈值、OTA 写入集、FBE 形态四项未解，任一卡住 S7 定版；真实 OTA 观察不可排期 | S7 +3–10 人日 + 不可控日历等待 | 离线解析 OTA 包写入集；布局预留桌面闭包；长期 RAM-only 为可接受停点 |
| 上游 Inactive/漂移 | R-031/R-032（高） | onyx Inactive 无 CI/成品，子模块或上游 HEAD 漂移打破构建须自修；打包缺陷须自备脚本维护 | 全程背景税：每次基线更新 +0.5–2 人日 diff 审查 | 固定 commit、本地免费构建回归、不追上游 HEAD |
| 资料丢失/同卷备份 | R-038/R-014/R-015（中） | 非 git 工作区、backups 同卷，误删/整卷丢失使研究与证据重做 | 事故时数日成果损失；日常快照校验为小额固定成本 | 每阶段快照+SHA256SUMS；异地副本（D3） |

---

## 7. 资源需求与免费路径

| 资源 | 最低可用（估算） | 推荐（估算） | 免费路径 |
|---|---|---|---|
| 构建主机（EDK2 FD + 内核） | x86_64 或 ARM64，4 核、8 GB RAM（限并行）、50 GB 空闲磁盘 | 4 核+、16 GB RAM、100 GB+ 空闲磁盘（子模块 4.7 GB + 内核树 + 构建产物 + 样本包 9–11.6 GB + 备份集并存） | 现主机限并行+RELEASE 先行可试（OOM 风险 R-037）；免费/自有服务器（ARM64 4 核+/16 GB，汇报稿口径）显著改善，非必需；不用收费 CI |
| Nix 环境（S6/S8） | 任一可装 nix 的 Linux 主机，aarch64 产物靠官方 binary cache + binfmt QEMU 兜底 | aarch64 原生/远程 builder（cache 命中最高）；磁盘预留 nix store 数十 GB（桌面闭包 GiB 量级+自建 Mesa） | 官方 cache 免费；最小系统压小包集；首试只构建一个桌面闭包；cross 仅作最后手段 |
| 样本包 | 同版本国行 Recovery 全量包 9.0 GB（KMI 足够） | Fastboot 包 11.6 GB（一包兼 KMI 样本+恢复骨干）+ 校验链全过 | 小米官方渠道免费获取（来源核实见 D2）；不下载 T2 转存/重打包；专有件只本地分析、不分发 |
| 工具链 | clang/lld/python（主机已有）+ venv pip 依赖 + 交叉组件 + mkbootimg/dtc 类离线解析工具 | 与 ACK `build.config.constants` 钉版一致的 Clang（KMI/CFI 可归因） | 全部公开免费源；自写解析器（accept/kmi/fragment 脚本已备，合成自测通过） |
| 设备侧 | 设备本体、电量 ≥50%、已知良好数据线、稳定 USB 口、恢复主机只读识别演练 | 另备异地加密介质（备份集+研究快照）、探针记录手段（拍照/录像/计时） | 无需购买；EDL/付费授权不在预案内（官方售后为最后手段） |
| 存储（主机侧） | 工作区+backups+样本+构建产物约 50 GB（估算） | 100–200 GB（估算，含两代备份集、内核/nix 构建缓存、桌面闭包） | 同卷快照为现状；异地副本介质由用户决定（D3），不默认上传云盘（敏感备份禁止明文外传） |

说明：服务器规格为工程估算，非实测门槛；现主机内存 available 约 0.2–0.4 GiB 是当前最紧约束，S1 首次构建即是对该估算的实测校准点，校准结果应回写本节。

---

## 8. 里程碑定义与证据标准

| 里程碑 | 定义 | 证据标准（全部满足才算达成） | 不算达成的情形 |
|---|---|---|---|
| **M1 首个验收通过 FD**（S1 出口） | 自建 FD 打包镜像静态验收全 PASS | FD 恰 3 MiB+sha256 落盘；验收 JSON `ACCEPT_STATIC_ONLY` 全项 PASS（实际 shim 尺寸）；负例 REJECT 自检成立；guard 标记人工核对通过；构建来源为干净树+已记录补丁集、日志齐备 | 只有 FD 无验收 JSON；用默认 shim 尺寸误判；dirty 树产物；把 ACCEPT 表述为可启动/可刷写 |
| **M2 探针证据**（S3 出口） | RAM-only 探针证明执行到 DXE 早期且可回退 | hash 绑定的时间线/日志多证据（非单一面板颜色/USB 时长）；探针前后槽位/retry/电量对照记录；回 Android 基线复验通过；未写分区声明与命令原文存档；结论标注证据等级 | 仅 `Booting OKAY`；no-return 推断到达菜单；无探针前状态基线；失败后重试得到的结果冒充单次探针 |
| **M3 SSH 最小系统**（S5 出口） | RAM 内 systemd+USB gadget+SSH 可登录，battery-guard 就绪 | 冷启复现 ≥2 次（每次单独授权）；SSH 密钥登录记录+USB 枚举记录；dmesg/模块 probe 表；电量可读+guard 就绪记录；回 HyperOS 验证；KMI 必需集 PASS 报告（S2）与 DT 发布证据（S4 4c/4d）在案 | 靠 ADB/串口等计划外通道登录；显示亮屏冒充系统可用；模块强行加载绕过 CRC；单次成功未复现 |
| **M4 双系统定版**（S7 出口） | 落盘双系统可切换、OTA 兼容、恢复预案成立 | 多次冷启双向切换记录；OTA 离线写入集核对（或真实 OTA 后复验，标注等级）；☆ 备份集哈希全量校验+版本匹配矩阵；vbmeta 原厂、retry 正常记录；恢复演练（纸面+文件级）记录 | 仅 Linux 能启动、HyperOS 未复验；备份集与当前状态版本不绑定；以 generation 回滚冒充系统恢复；OTA 兼容无任何核对证据 |
| **M5 桌面**（S8，G1–G3+G5 安全项） | GNOME 硬件渲染桌面可触摸操作，电源安全底线成立 | G1 modeset/DPMS 循环记录；G2 GBM/EGL 无 llvmpipe 回退+AddFB 格式清单+≥1 h 稳定；G3 坐标误差/双指/手势实测+标定可复现；G5 UPower 一致性+低电链路演练；降级项（无声/不支持挂起等）明示 | 软件渲染冒充硬件加速；触摸未过宣称「可用桌面」；自动挂起未禁用；桌面成为唯一登录路径（SSH/USB 失效） |

里程碑之间的关系：M1→M2→M3 为串行硬链（任一未达成，后续里程碑证据无效）；S2/S6 为 M3/M4 的并行前置门，须在对应里程碑判定前单独 PASS 并留报告。每个里程碑达成时应更新 RESEARCH_INDEX 并做阶段快照备份（SHA256SUMS 校验）。

---

## 9. 当前位置与下一步（2026-12-24）

- **当前位置**：S0 门前。研究与设计层已齐（UEFI 可行性、驱动预研、内核复用、NixOS 设计、补丁/DT/KMI/桌面/恢复设计、风险登记 41 条、验收与比对脚本合成自测）；FD 未构建（拦截两次、无产物）、KMI 真实样本未落实、flake 未求值、设备零接触。
- **下一步决策（按序）**：D1 构建放行（解锁 S1）与 D2 样本路径（解锁 S2 并支撑 S3 恢复骨干）可同批决策、并行推进；其后 S3 探针授权（D4）须待 M1+★ 门禁齐备另行决策。
- **本文维护**：每阶段 PASS/FAIL 后回写实际工时与估算偏差、校准 §7 资源估算；阶段命名以 S0–S8 为准，旧报告不改写、仅在新文档括注映射。

> 本路线图为计划与估算文件，不含可刷写镜像、不授权设备操作。所有工时为估算非承诺；失败分支（KMI 否决、ABL 拒绝、RamManager 踩踏无解等）触发的是停步复盘与改线重估，而非自动延期。

---

## 10. V4 当前口径追加（并行 FD，2026-12-24 约 12:06 CST，append-only）

> 本节为追加的当前口径，不改写 §1–§9 历史正文（原 48,930 B 前缀保留）；与上方冲突时以本节及此后最新追加段为准。依据：[阶段报告 V4](STAGE_REPORT_V4_2026-12-24.md)、[简报 V4](BRIEFING_V4_2026-12-24.md)、[决策队列一页版](DECISION_QUEUE_2026-12-24.md)、[一致性审计 V4](audit/CONSISTENCY_V4_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。本节不授权任何设备动作。

### 10.1 路线与关键路径不变

主路线不变：Mu-Silicium/EDK2 UEFI（RAM-only 优先）→ ACK r15 精确基线自建 GKI + 布局中性 fragment（7 新增 + 1 pin）+ 原厂 vendor modules → NixOS L0 冻结子集 → 独立 ESP+linux 双系统 → 桌面 G1..G6；主线迁移为背景双轨，不阻塞轨 A。关键路径仍为 `S1 → S3 → S4 → S5 → S7 → S8(G1→G2→G3)`，次关键路径 `S2 → S5`。**三道未跨之门不变**：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。工具/设计/合成层完成度不得折算为门禁进度。

### 10.2 S0–S8 阶段位置（取代 §9「S0 门前」与整合版旧状态行）

| 阶段 | V4 位置 | 依据与未关闭项 |
|---|---|---|
| S0 主机基线与构建放行 | **DONE** | D1 已放行并实际构建；基线已纠正为 ACK r15 `4a507830d890…`（旧 `8d05d8f2…` 为设备 KSU 分支，作废） |
| S1 FD 构建+静态验收 | **DONE（静态级）** | 当前候选 SEC HOB 版 FD `c3c51e90…` / img `64ae5dd9…`，静态验收 14/14，SEC 生产端与 OnyxDtPublishDxe 消费端静态闭合；运行时零验证，`Booting OKAY` ≠ UEFI 已执行。SiPolicy 二选一、pstore 三选一须探针授权前定版（草案未应用未构建） |
| S2 KMI+候选内核 | **样本侧闭合、候选未出** | D2 已定并执行：同版本国行 Fastboot 包已下载核验（文件级），925 条 .ko、必需集 3905/3905 CRC 全等、kmi-check 6344/6344（仅样本自洽）。约 12:06 CST 实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空，无 stock/fragment symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**；关闭标准为两版 symvers 分别对 3905 全等 + 两表条数及与 4189 unsigned + 351 降级 signed 导出的交集入档（R-064 残余高），其后签名三选一（保留求交 / 清空清单 / 本机重签 system_dlkm）不得默认 |
| S3 备份门禁+RAM 探针 | **NO-GO** | 只读采集包已整合（槽 `_a`、面板 `o10u_42_02_0a` 本机定版、super 物理 11.0 GiB 子项关闭、COW `none` 时变须当天复测）；但启动链/敏感分区仅哈希，★整镜像/GPT、NV 加密异地、userdata 文件级、异地快照仍缺。P-01..P-05 主机侧就绪（收窄口径）、P-05M 介质门已挂、P-06..P-22 待当天复测；「RAM-only = 零写入」降为目标表述（R-067/068/069） |
| S4 hand-off+DT/FDT | **设计/静态闭合，运行时待探针** | DT 单发布、禁 ACPI 双发布、运行时 FDT 唯一生产源、chosen 净化与白名单 bootargs 已定版；reserved-memory 全表（含 dtbo 补扫，qseecom 池 20→200 MiB 修正）与热区全表离线关闭。x0/FDT 同一性、RamManager 保留、GOP/串口可见性仍只能由 4c/4d 探针证伪（R-034 残余高） |
| S5 内核+USB/SSH 最小系统 | **设计+合成级，未上机** | L0 冻结不变；staging 登录 T1–T3 合成端到端满足（见 [STAGING_T3_E2E_2026-12-24.md](nixos/STAGING_T3_E2E_2026-12-24.md)），dropbear T5 本机无 ≥2026.95 二进制、当前 `SMOKE_BLOCKED`（见 [DROPBEAR_SMOKE_2026-12-24.md](nixos/DROPBEAR_SMOKE_2026-12-24.md)，自建路线已定版、x86_64 上限 `SMOKE_LOGIC_ONLY`）；真实钥为用户动作、空钥 fail-closed。供给未闭包：约 12:06 CST 实查 `firmware/vendor-odm-manifest.tsv` 仍不存在（R-070），需求齐/脚本自测过 ≠ 供给满足 |
| S6 NixOS 定版 | **草案级，未求值未构建** | flake pin 已锁定（nixpkgs `b0447f79…`、Mesa 26.3.3）；pin 内 Mesa 默认含 KGSL/Zink 选项但设备表无 Adreno 825 条目，overlay 理由改为 825 条目回移（草案 checker 9/0）vs 整 pin 升级二选一待 M0 定版（见 [MESA_PIN_2026-12-24.md](nixos/MESA_PIN_2026-12-24.md)）；GL 唯一 Zink→Turnip，Gallium 无 KGSL 后端。登录死锁类构建期 fail-closed 已在打包层合成关闭，NixOS 本体仍未求值 |
| S7 存储+双系统 | **设计定版，未实施** | ESP 1 GiB + linux 64 GiB 为设计值；super 口径更新：用户 11:59 CST 自述官改系统、改动很少、底层与官方通用，7.5 GiB LP metadata 最可信解释为官改制作/刷入时重建（具体环节未证，见 [SUPER_CAUSE_2026-12-24.md](hardware/SUPER_CAUSE_2026-12-24.md) §8），成因排查降为可选；但 U1 逐字节等同未证、3.5 GiB 尾部与声明域余量禁用（R-066）、R-004 不整体关闭（GPT/PL-02 未采）、OTA 前单独评估、★门禁不豁免。OTA 解析器 22/22 接回归但无真实样本，L-006/PL-04 未关闭；hashtree 执行准备完成但仍 2/8（见 [HASHTREE_EXEC_PREP_2026-12-24.md](recovery/HASHTREE_EXEC_PREP_2026-12-24.md)），仅全六分区 PASS 才记 8/8 |
| S8 桌面 G1–G6 | **设计级，门序不变** | desktop 独立 host 与 D0–D3 分级、整数缩放 2、输入默认 Fcitx5+Rime（G3 后定版）已设计；G1→G2→G3 严格串行、G6 默认禁用不变。dtbo 热区 125 °C 占位 trip 不构成自动保护，battery-guard 阈值登记 ≠ 标定；Linux 桌面验证仍为零 |

### 10.3 决策点 D1–D14 的 V4 状态

- **已决策并执行**：D1 构建放行、D2 样本路径（同版本国行 Fastboot 包，CN/Global 不混用）、D5 打包变量（`kernel_compression=none`、`text_offset=0`、`image_size=shim+FD`）、D6 自备 OnyxDtPublishDxe（stock DtPlatformDxe 已否决）、D7 initrd 通道与 chosen 净化、D10 部分（pin 已锁，nix 环境/builder 仍待）。
- **待决策（不得默认）**：D3 ★备份范围与异地介质（决策队列 ②，当前唯一需用户拍板项）、D4 单次探针授权（队列 ③，含 SiPolicy/pstore 子决策）、D9 fragment 取舍与签名三选一（等候选两表，队列 ①）、D11 存储布局实施（队列 ⑤，最后）、D12 OTA 策略（建议 ★备份—探针窗口冻结；官改 OTA 单独评估）、D13 桌面定版（G3 后）、D14 充电边界（首发只读遥测+低电守护+5V 限流，快充/PD 后置）。
- **决策队列五步顺序不变**：① 候选结果 → symvers/protected 交集 → 签名三选一；② ★备份采集 + 异地快照授权；③ RAM-only 探针单独授权（绑镜像哈希）；④ 第三方 ROM/REC 与 Linux 划区先后；⑤ 存储布局/GPT 实施。每步互不替代，报选项字母不连带授权探针或刷写。

### 10.4 工时与计数口径

- §1.4/§3 工时估算**不因主机侧并行而下调**：并行压缩的是设计/工具层日历，S3–S8 的上机轮次、授权排期与未知项（R-034/R-064 等）未被任何主机侧结果消除；实际工时校准待首个上机里程碑（M2）后回写。M1 已达成（静态级）；M2–M5 均未达成，不得以合成/静态 PASS 冒充。
- 计数带时点：静态回归 EB 11:59 CST 实跑 75/0/7、DR 同步后复跑 77/0/7，其后并行接线首跑 77/1/8（唯一 FAIL 为登记哈希漂移），最终计数以集成批复跑实测为准；风险至少 72 条（R-067..R-072），最高残余仍为 R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立。研究包快照约 12:02:56 CST 为 292 条目、11,069,813 B、SHA256 `e29ec4df…3554`，解包校验 292/292 OK；同卷快照不满足异地门禁，快照后文件不在包内。
- 启动链样本区段冻结表已备（见 [BOOT_SEGMENT_FREEZE_2026-12-24.md](evidence/BOOT_SEGMENT_FREEZE_2026-12-24.md)，44/44 交叉核对、vbmeta 盐更正已回填），本机区段采集未授权未执行，U1 等同未证。

---

## 11. V5 当前口径追加（并行 FR，2026-12-24 约 12:09 CST，append-only）

> 本节承接 §10 V4，不改写历史正文；冲突时以本节及此后最新追加段为准。依据：[阶段报告 V5](STAGE_REPORT_V5_2026-12-24.md)、[简报 V5](BRIEFING_V5_2026-12-24.md)、[一致性审计 V5](audit/CONSISTENCY_V5_2026-12-24.md)、[决策队列一页版](DECISION_QUEUE_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。本节不授权任何设备动作。

### 11.1 路线、关键路径与三道门不变

主路线、关键路径 `S1 → S3 → S4 → S5 → S7 → S8(G1→G2→G3)`、次关键 `S2 → S5`、L0 冻结与决策队列五步顺序全部不变。**三道未跨之门不变**：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V4 后增量定性为文档集成 / 判据机检化 / 决策材料层，无新增二进制物料、无门禁跨越；工具/设计/合成层完成度不得折算为门禁进度，工时估算不因主机侧并行下调，M1 达成（静态级）、M2–M5 未达成不变。

本节时点实查（约 12:09 CST）：`artifacts/kmi-candidate-2026-12-24/` 仍为空，无 stock/fragment symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**，签名三选一不得默认；`firmware/vendor-odm-manifest.tsv` 仍不存在，供给未闭包（R-070）。②★备份+异地仍为当前唯一需用户拍板项，回复模板报选项不连带授权探针或刷写。

### 11.2 S0–S8 位置增量（未提及者承 §10.2）

| 阶段 | V5 增量 |
|---|---|
| S2 KMI+候选内核 | 样本侧闭合不变（925 条 .ko、必需集 3905/3905 CRC 全等，仅样本自洽）；候选仍未出，关闭标准不变（两版 symvers 分别对 3905 全等 + 两表与 4189 unsigned + 351 降级 signed 导出的交集入档，R-064 残余高） |
| S3 备份+探针 | NO-GO 不变：采集包已整合、P-05M 已挂，但 ★整镜像/GPT、NV 加密异地、userdata 文件级、异地快照仍缺，P-06..P-22 待当天复测；「RAM-only = 零写入」仍为目标表述（R-067/068/069），SiPolicy 二选一、pstore 三选一须授权前定版 |
| S4 hand-off/DT | 设计/静态闭合不变；dtbo reserved-memory 与 thermal 判据已机检化并接回归（自测 9/9、11/11，真实样本 SKIP），battery-guard 阈值登记表与合成模型常量逐项一致——登记 ≠ 标定，125 °C 占位 trip 禁作电池阈值，运行时合并/标定不免除 |
| S5 最小系统 | 设计+合成级不变；staging T1–T3 合成满足，dropbear 自建路线定版（pin aarch64 为终版、上游 x86_64 自建仅逻辑烟测上限 `SMOKE_LOGIC_ONLY`、强制 bundled-libtom、源码哈希+签名双验），T5 本机仍 `SMOKE_BLOCKED`，真实钥为用户动作、空钥 fail-closed。vendor/odm 音频清单已落盘（370 行、odm Fluence 双套 ACDB、AW+SIA 双功放同路径协同，见 [VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)），但不替代全量 manifest，L0 音频 OUT 不变 |
| S6 NixOS | 草案级未求值不变；Mesa pin 26.3.3 无 825 条目、回移草案 checker 9/0，M0 回移 vs 整 pin 升级待决；GL 唯一 Zink→Turnip |
| S7 存储+双系统 | 设计定版未实施不变；官改口径承 §10（成因收窄、排查可选，U1 未证、3.5 GiB 尾部与声明域余量禁用、R-004 不整体关闭、OTA 单独评估、★不豁免）。hashtree 真实六分区执行中（`firmware/scratch-hashtree/super.img` 约 12:09 CST 约 2.9 GB 仍增长、未出结果），仍记 **2/8**，部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，FEC 仍未验；OTA 解析器接回归但无真实样本，L-006/PL-04 未关闭 |
| S8 桌面 | 设计级、G1→G2→G3 串行、G6 默认禁用不变；Linux 桌面验证仍为零 |

### 11.3 计数口径（带时点）

- 静态回归 DV 约 12:07 CST 全套实跑 **80 pass / 0 fail / 9 skip**（相对链接 880 条 0 断裂），证据哈希 55 PASS / 0 FAIL / 1 SKIP（SKIP-LARGE 专有固件包未复算、不折入 PASS）；计数引用须带时点，后续并行接线/重打包可再致登记漂移（R-072 不关闭），最终以集成批「冻结追加→同步→复跑」实测为准。
- 研究包快照 2026-12-24 12:07:03 CST 为 299 条目、11,138,127 B、SHA256 `3658d883…8100`，解包校验 299/299 OK，专有 `firmware/` 排除（仅 5 个元数据文件）；同卷快照不满足异地门禁，快照后文件不在包内。
- 风险至少 72 条不变；一致性 V5 结论为核心路线无新冲突、探针 NO-GO 不变，登记漂移结构性复发与关键路径无结果为主要残余项。

---

## 12. V6 当前口径追加（并行 GJ，2026-12-24 约 12:12 CST，append-only）

> 本节承接 §11 V5，不改写历史正文；冲突时以本节及此后最新追加段为准。依据：[阶段报告 V6](STAGE_REPORT_V6_2026-12-24.md)、[简报 V6](BRIEFING_V6_2026-12-24.md)、[一致性审计 V6](audit/CONSISTENCY_V6_2026-12-24.md)、[决策队列一页版](DECISION_QUEUE_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。本节不授权任何设备动作。

### 12.1 路线、关键路径与三道门不变

主路线、关键路径 `S1 → S3 → S4 → S5 → S7 → S8(G1→G2→G3)`、次关键 `S2 → S5`、L0 冻结与决策队列五步顺序全部不变。**三道未跨之门不变**：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V5 后增量仍以看板回填/报告简报/登记同步为主，另有 dropbear EQ-1 主机侧执行关闭（见 §12.2 S5），无门禁跨越；工具/设计/合成层完成度不得折算为门禁进度，工时估算不因主机侧并行下调，M1 达成（静态级）、M2–M5 未达成不变。

本节时点实查（约 12:12 CST）：`artifacts/kmi-candidate-2026-12-24/` 仍为空，无 stock/fragment symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**，签名三选一不得默认；`firmware/vendor-odm-manifest.tsv` 仍不存在，供给未闭包（R-070）。②★备份+异地仍为当前唯一需用户拍板项，回复模板报选项不连带授权探针或刷写。

### 12.2 S0–S8 位置增量（未提及者承 §11.2 / §10.2）

| 阶段 | V6 增量 |
|---|---|
| S2 KMI+候选内核 | 样本侧闭合不变（925 条 .ko、必需集 3905/3905 CRC 全等，仅样本自洽）；候选仍未出，关闭标准不变（两版 symvers 分别对 3905 全等 + 两表与 4189 unsigned + 351 降级 signed 导出的交集入档，R-064 残余高） |
| S3 备份+探针 | NO-GO 不变：★整镜像/GPT、NV 加密异地、userdata 文件级、异地快照仍缺，P-05M 已挂、P-06..P-22 待当天复测；SiPolicy 二选一、pstore 三选一须授权前定版，「RAM-only = 零写入」仍为目标表述（R-067/068/069） |
| S4 hand-off/DT | 设计/静态闭合不变；reserved/thermal 判据机检化与 battery-guard 阈值登记承 §11，登记 ≠ 标定，运行时合并/标定不免除 |
| S5 最小系统 | 设计+合成级不变；staging T1–T3 合成满足。dropbear EQ-1 已关闭：上游 2026.95 取源、签名+哈希双验、仓外 x86_64 bundled-libtom 首建与 `-V`/`-h`（含 `-D`）身份断言实跑（见 [DROPBEAR_EQ1_2026-12-24.md](nixos/DROPBEAR_EQ1_2026-12-24.md)），源码/产物不入仓不进 initrd；EQ-2/EQ-3 逻辑冒烟未跑（上限 `SMOKE_LOGIC_ONLY`）、pin aarch64/T5 仍未关闭，不得宣称 stage1 SSH 就绪，真实钥为用户动作、空钥 fail-closed。vendor/odm 音频清单定版承 §11（370 行、Fluence 双套、AW+SIA 双功放协同），不替代全量 manifest，L0 音频 OUT 不变 |
| S6 NixOS | 草案级未求值不变；Mesa pin 26.3.3 无 825 条目、回移草案 checker 9/0，M0 回移 vs 整 pin 升级待决；GL 唯一 Zink→Turnip |
| S7 存储+双系统 | 设计定版未实施不变；官改口径承 §10/§11（U1 未证、3.5 GiB 尾部与声明域余量禁用、R-004 不整体关闭、OTA 单独评估、★不豁免）。hashtree 真实六分区仍执行中（`firmware/scratch-hashtree/super.img` 约 12:12 CST 约 4.4 GB 仍增长、未出结果），仍记 **2/8**，部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，FEC 仍未验；OTA 无真实样本，L-006/PL-04 未关闭 |
| S8 桌面 | 设计级、G1→G2→G3 串行、G6 默认禁用不变；Linux 桌面验证仍为零 |

### 12.3 计数口径（带时点）

- 静态回归 80/0/9 已多跑实测确认（DV 约 12:07 CST、DT/FH 约 12:08 CST，链接约 880–963 条 0 断裂，条数差为并行追加时点差），取代 V5 前「预期 80 待复跑」表述；9 项 SKIP（nix/qemu 环境、SKIP-LARGE、mdt 真实供给、hashtree 真实六分区、calibration 真帧、OTA 真样本、thermal/reserved 真样本）不得折入 PASS。证据哈希在登记同步窗口实跑 55 PASS / 0 FAIL / 1 SKIP，但并行追加/重打包可再致漂移（一致性 V6 时点曾 52/3/1，R-072 不关闭），引用须带时点、最终以集成批终局同步复跑为准。
- 研究包持续滚动：FT 快照（12:10:04 CST）304 条目、11,166,359 B、SHA256 `be2f9a7f…2965` 登记已同步；本节实查时包已再滚动（308 条目，登记待集成批），故汇报件包指针以登记处（EVIDENCE_INDEX/RESEARCH_INDEX）现行口径为准、不以内嵌哈希为定版。同卷快照不满足异地门禁，专有 `firmware/` 排除，快照后文件不在包内。
- 风险至少 72 条不变；一致性 V6 结论为核心路线无新冲突、探针 NO-GO 不变，登记漂移量级与关键路径无结果为主要残余项。

---

## 13. V7 当前口径追加（并行 GV，2026-12-24 约 12:14 CST，append-only）

> 本节承接 §12 V6，不改写历史正文；冲突时以本节及此后最新追加段为准。依据：[阶段报告 V7](STAGE_REPORT_V7_2026-12-24.md)、[简报 V7](BRIEFING_V7_2026-12-24.md)、[一致性审计 V7](audit/CONSISTENCY_V7_2026-12-24.md)、[决策队列一页版](DECISION_QUEUE_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。本节不授权任何设备动作。

### 13.1 路线、关键路径与三道门不变

主路线、关键路径 `S1 → S3 → S4 → S5 → S7 → S8(G1→G2→G3)`、次关键 `S2 → S5`、L0 冻结与决策队列五步顺序全部不变。**三道未跨之门不变**：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V6 后增量仍以状态/风险/构建看板 V7 回填、阶段报告/简报 V7、一致性 V7 与登记同步为主，无门禁跨越；登记层完成度不得折算为门禁进度，工时估算不因主机侧并行下调，M1 达成（静态级）、M2–M5 未达成不变。

本节时点实查（约 12:14 CST）：`artifacts/kmi-candidate-2026-12-24/` 仍为空，无 stock/fragment symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**，签名三选一不得默认；`firmware/vendor-odm-manifest.tsv` 仍不存在，供给未闭包（R-070）。②★备份+异地仍为当前唯一需用户拍板项，回复模板报选项不连带授权探针或刷写。

### 13.2 S0–S8 位置增量（未提及者承 §12.2 / §11.2）

| 阶段 | V7 增量 |
|---|---|
| S2 KMI+候选内核 | 样本侧闭合不变（925 条 .ko、必需集 3905/3905 CRC 全等，仅样本自洽）；候选仍未出，关闭标准不变（两版 symvers 分别对 3905 全等 + 两表与 4189 unsigned + 351 降级 signed 导出的交集入档，R-064 残余高）。候选构建失败/OOM/CRC 不符时须如实登记、不得静默换基线 |
| S3 备份+探针 | NO-GO 不变：★整镜像/GPT、NV 加密异地、userdata 文件级、异地快照仍缺，P-05M 已挂、P-06..P-22 待当天复测；SiPolicy 二选一、pstore 三选一须授权前定版，「RAM-only = 零写入」仍为目标表述（R-067/068/069） |
| S4 hand-off/DT | 设计/静态闭合不变；reserved/thermal 判据机检化与 battery-guard 阈值登记承 §11/§12，登记 ≠ 标定，运行时合并/标定不免除 |
| S5 最小系统 | 设计+合成级不变；staging T1–T3 合成满足。dropbear EQ-1 关闭承 §12（2026.95 取源双验、仓外 x86_64 bundled-libtom 首建、`-h` 含 `-D`，见 [DROPBEAR_EQ1_2026-12-24.md](nixos/DROPBEAR_EQ1_2026-12-24.md)）；EQ-2/EQ-3 逻辑冒烟本节时点未见结果登记（上限 `SMOKE_LOGIC_ONLY`）、pin aarch64/T5 仍未关闭，不得宣称 stage1 SSH 就绪，真实钥为用户动作、空钥 fail-closed。vendor/odm 音频清单定版承 §12，不替代全量 manifest，L0 音频 OUT 不变 |
| S6 NixOS | 草案级未求值不变；Mesa pin 26.3.3 无 825 条目、回移草案 checker 9/0，M0 回移 vs 整 pin 升级待决；GL 唯一 Zink→Turnip |
| S7 存储+双系统 | 设计定版未实施不变；官改口径承 §10–§12（U1 未证、3.5 GiB 尾部与声明域余量禁用、R-004 不整体关闭、OTA 单独评估、★不豁免）。hashtree 真实六分区仍执行中（`firmware/scratch-hashtree/super.img` 约 12:14 CST 约 5.8 GB 仍增长、未出结果），仍记 **2/8**，部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，FEC 仍未验；OTA 无真实样本，L-006/PL-04 未关闭 |
| S8 桌面 | 设计级、G1→G2→G3 串行、G6 默认禁用不变；Linux 桌面验证仍为零 |

### 13.3 计数口径（带时点）

- 静态回归 80/0/9 已多跑实测确认（约 12:07–12:11 CST 多线独立跑，相对链接约 880–970 条 0 断裂，条数差为并行追加时点差），9 项 SKIP 不得折入 PASS。证据哈希在登记同步窗口实跑 55 PASS / 0 FAIL / 1 SKIP（SKIP-LARGE 专有固件包未复算），但并行追加/重打包可再致漂移（一致性 V7 审计时点曾 53/2/1，R-072 不关闭），引用须带时点、最终以集成批终局同步复跑为准。
- 研究包持续滚动：GH 快照（12:12:06 CST）308 条目、11,184,943 B、SHA256 `9c8e914f…98d3`，解包校验 308/308 OK，登记已同步；此后并行文件不在包内、包亦可再滚动，故汇报件包指针以登记处（EVIDENCE_INDEX/RESEARCH_INDEX）现行口径为准、不以内嵌哈希为定版。同卷快照不满足异地门禁，专有 `firmware/` 排除（仅 5 个元数据文件）。
- 风险至少 72 条不变；一致性 V7 结论为核心路线无新冲突、探针 NO-GO 不变，登记漂移与关键路径无结果为主要残余项；索引补收时点口径遗漏 0。

---

## 14. V8 当前口径追加（并行 HJ，2026-12-24 约 12:16 CST，append-only）

> 本节承接 §13 V7，不改写历史正文；冲突时以本节及此后最新追加段为准。依据：[阶段报告 V8](STAGE_REPORT_V8_2026-12-24.md)、[简报 V8](BRIEFING_V8_2026-12-24.md)、[阶段报告 V9](STAGE_REPORT_V9_2026-12-24.md)、[简报 V9](BRIEFING_V9_2026-12-24.md)、[一致性审计 V8](audit/CONSISTENCY_V8_2026-12-24.md)、[决策队列一页版](DECISION_QUEUE_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。本节不授权任何设备动作。

### 14.1 路线、关键路径与三道门不变

主路线、关键路径 `S1 → S3 → S4 → S5 → S7 → S8(G1→G2→G3)`、次关键 `S2 → S5`、L0 冻结与决策队列五步顺序全部不变。**三道未跨之门不变**：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V7 后唯一实质增量为 dropbear EQ-2/EQ-3 逻辑冒烟关闭至上限（见 §14.2 S5），其余为看板 V8 回填、阶段报告/简报 V8–V9、一致性 V8 与登记同步，无门禁跨越；登记/逻辑层完成度不得折算为门禁进度，工时估算不因主机侧并行下调，M1 达成（静态级）、M2–M5 未达成不变。

本节时点实查（约 12:16 CST）：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 stock/fragment symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**，签名三选一不得默认；`firmware/vendor-odm-manifest.tsv` 仍不存在，供给未闭包（R-070）。②★备份+异地仍为当前唯一需用户拍板项，回复模板报选项不连带授权探针或刷写。

### 14.2 S0–S8 位置增量（未提及者承 §13.2 / §12.2）

| 阶段 | V8 增量 |
|---|---|
| S2 KMI+候选内核 | 样本侧闭合不变（925 条 .ko、必需集 3905/3905 CRC 全等，仅样本自洽）；候选仍未出，关闭标准不变（两版 symvers 分别对 3905 全等 + 两表与 4189 unsigned + 351 降级 signed 导出的交集入档，R-064 残余高）。候选构建失败/OOM/CRC 不符时须如实登记、不得静默换基线 |
| S3 备份+探针 | NO-GO 不变：★整镜像/GPT、NV 加密异地、userdata 文件级、异地快照仍缺，P-05M 已挂、P-06..P-22 待当天复测；SiPolicy 二选一、pstore 三选一须授权前定版，「RAM-only = 零写入」仍为目标表述（R-067/068/069） |
| S4 hand-off/DT | 设计/静态闭合不变；reserved/thermal 判据机检化与 battery-guard 阈值登记承 §11–§13，登记 ≠ 标定，运行时合并/标定不免除 |
| S5 最小系统 | 设计+合成级不变；staging T1–T3 合成满足。dropbear EQ-2/EQ-3 逻辑面已关闭至上限 `SMOKE_LOGIC_ONLY`（[DROPBEAR_EQ23_2026-12-24.md](nixos/DROPBEAR_EQ23_2026-12-24.md)：EQ-1 x86_64 2026.95 件 S-A loopback 全矩阵 + S-B chroot 真登录，SMK-01..09/11/12 全过、SMK-10 BLOCKED，临时钥跑后删除不入仓），更正 §13「未见结果登记」时点口径；明确非 `SMOKE_PASS_T5`，S-C pin aarch64 身份/busybox 真件/真实唯一钥源仍缺，R-071/T5 未关闭，不得宣称 stage1 SSH 就绪，空钥 fail-closed。vendor/odm 音频清单定版承 §12/§13，不替代全量 manifest，L0 音频 OUT 不变 |
| S6 NixOS | 草案级未求值不变；Mesa pin 26.3.3 无 825 条目、回移草案 checker 9/0，M0 回移 vs 整 pin 升级待决；GL 唯一 Zink→Turnip |
| S7 存储+双系统 | 设计定版未实施不变；官改口径承 §10–§13（U1 未证、3.5 GiB 尾部与声明域余量禁用、R-004 不整体关闭、OTA 单独评估、★不豁免）。hashtree 真实六分区仍执行中（`firmware/scratch-hashtree/super.img` 约 12:16 CST 实查 7,130,572,288 B 仍增长、未出结果），仍记 **2/8**，部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，FEC 仍未验；OTA 无真实样本，L-006/PL-04 未关闭 |
| S8 桌面 | 设计级、G1→G2→G3 串行、G6 默认禁用不变；Linux 桌面验证仍为零 |

### 14.3 计数口径（带时点）

- 静态回归 80/0/9 多跑实测确认，GR 约 12:13–12:14 CST 实跑 80 pass / 0 fail / 9 skip、相对链接 1070 条 0 断裂，9 项 SKIP 不得折入 PASS。证据哈希在登记同步窗口实跑 55 PASS / 0 FAIL / 1 SKIP（SKIP-LARGE 专有固件包未复算），但并行追加/重打包可再致漂移（本节开工约 12:16 CST 复跑曾 54/1/1，R-072 不关闭），引用须带时点、最终以集成批终局同步复跑为准。
- 研究包持续滚动：GS 快照（12:13:57 CST）312 条目、11,214,391 B、SHA256 `cb676176…4157`，解包校验 312/312 OK，登记已同步；此后并行文件不在包内、包亦可再滚动，故汇报件包指针以登记处（EVIDENCE_INDEX/RESEARCH_INDEX）现行口径为准、不以内嵌哈希为定版。同卷快照不满足异地门禁，专有 `firmware/` 排除（仅 5 个元数据文件）。
- 风险至少 72 条不变；一致性 V8 结论为核心路线无新冲突、探针 NO-GO 不变，登记漂移与关键路径无结果为主要残余项；索引补收时点口径遗漏 0。

---

## 15. V9 当前口径追加（并行 HT，2026-12-24 约 12:18 CST，append-only）

> 本节承接 §14 V8，不改写历史正文；冲突时以本节及此后最新追加段为准。依据：[阶段报告 V10](STAGE_REPORT_V10_2026-12-24.md)、[简报 V10](BRIEFING_V10_2026-12-24.md)、[一致性审计 V9](audit/CONSISTENCY_V9_2026-12-24.md)、[决策队列一页版](DECISION_QUEUE_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。本节不授权任何设备动作。

### 15.1 路线、关键路径与三道门不变

主路线、关键路径 `S1 → S3 → S4 → S5 → S7 → S8(G1→G2→G3)`、次关键 `S2 → S5`、L0 冻结与决策队列五步顺序全部不变。**三道未跨之门不变**：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V8 后**无实质增量**：增量仅为看板回填补齐、阶段报告/简报 V10、一致性 V9、索引补收与研究包再滚动/登记同步等文档集成与登记层工作，无门禁跨越；登记层完成度不得折算为门禁进度，工时估算不因主机侧并行下调，M1 达成（静态级）、M2–M5 未达成不变。

本节时点实查（约 12:18 CST）：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 stock/fragment symvers、无 protected/unprotected 两表，**不得预称 KMI 通过**，签名三选一不得默认；`firmware/vendor-odm-manifest.tsv` 仍不存在，供给未闭包（R-070）。②★备份+异地仍为当前唯一需用户拍板项，回复模板报选项不连带授权探针或刷写。

### 15.2 S0–S8 位置增量（未提及者承 §14.2）

| 阶段 | V9 增量 |
|---|---|
| S2 KMI+候选内核 | 样本侧闭合不变（925 条 .ko、必需集 3905/3905 CRC 全等，仅样本自洽）；候选仍未出，关闭标准不变（两版 symvers 分别对 3905 全等 + 两表与 4189 unsigned + 351 降级 signed 导出的交集入档，R-064 残余高）。候选构建失败/OOM/CRC 不符时须如实登记、不得静默换基线 |
| S3 备份+探针 | NO-GO 不变：★整镜像/GPT、NV 加密异地、userdata 文件级、异地快照仍缺，P-05M 已挂、P-06..P-22 待当天复测；SiPolicy 二选一、pstore 三选一须授权前定版，「RAM-only = 零写入」仍为目标表述（R-067/068/069） |
| S4 hand-off/DT | 设计/静态闭合不变；reserved/thermal 判据机检化与 battery-guard 阈值登记承 §11–§14，登记 ≠ 标定，运行时合并/标定不免除 |
| S5 最小系统 | 设计+合成级不变；staging T1–T3 合成满足。dropbear EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY` 承 §14.2（[DROPBEAR_EQ23_2026-12-24.md](nixos/DROPBEAR_EQ23_2026-12-24.md)），非 `SMOKE_PASS_T5`，S-C pin aarch64 身份/busybox 真件/真实唯一钥源仍缺，R-071/T5 未关闭，不得宣称 stage1 SSH 就绪，空钥 fail-closed。vendor/odm 音频清单定版不替代全量 manifest，L0 音频 OUT 不变 |
| S6 NixOS | 草案级未求值不变；Mesa pin 26.3.3 无 825 条目、回移草案 checker 9/0，M0 回移 vs 整 pin 升级待决；GL 唯一 Zink→Turnip |
| S7 存储+双系统 | 设计定版未实施不变；官改口径承 §10–§14（U1 未证、3.5 GiB 尾部与声明域余量禁用、R-004 不整体关闭、OTA 单独评估、★不豁免）。hashtree 真实六分区仍执行中（`firmware/scratch-hashtree/super.img` 约 12:18 CST 实查 8,269,383,168 B 仍增长、未出结果），仍记 **2/8**，部分文件不得作对账输入，仅全六分区 exit 0 `PASS_STATIC_ONLY` 才记 8/8，FEC 仍未验；OTA 无真实样本，L-006/PL-04 未关闭 |
| S8 桌面 | 设计级、G1→G2→G3 串行、G6 默认禁用不变；Linux 桌面验证仍为零 |

### 15.3 计数口径（带时点）

- 静态回归 80/0/9 多跑实测确认，GR 约 12:13–12:14 CST 实跑 80 pass / 0 fail / 9 skip、相对链接 1070 条 0 断裂，9 项 SKIP 不得折入 PASS。证据哈希约 12:16–12:17 CST 曾漂移至 53/2/1（驱动矩阵追加与研究包再滚动），登记同步后约 12:17 CST 复跑 55 PASS / 0 FAIL / 1 SKIP（SKIP-LARGE 专有固件包未复算）；并行追加可再致漂移（R-072 不关闭），引用须带时点、最终以集成批终局同步复跑为准。
- 研究包持续滚动：HG 快照（12:16:13 CST）316 条目、11,176,820 B、SHA256 `d59e4ca9…cd20`，解包校验 316/316 OK、登记已同步，取代 §14.3 的 GS/V9 312 条目口径；此后并行文件不在包内、包亦可再滚动，故汇报件包指针以登记处（EVIDENCE_INDEX/RESEARCH_INDEX）现行口径为准、不以内嵌哈希为定版。重打包曾出现根目录包短暂 0 B 的竞写窗口（原件保留无丢失），后续宜临时文件+原子改名。同卷快照不满足异地门禁，专有 `firmware/` 排除（仅 5 个元数据文件）。
- 风险至少 72 条不变；一致性 V9 结论为核心路线无新冲突、探针 NO-GO 不变，登记漂移与关键路径无结果为主要残余项；索引补收时点口径遗漏 0。

---

## 16. V10 当前口径追加（并行 IG，2026-12-24 约 12:20 CST，append-only）

> 本节承接 §15 V9，不改写历史正文；冲突时以本节及此后最新追加段为准。依据：[阶段报告 V11](STAGE_REPORT_V11_2026-12-24.md)、[简报 V11](BRIEFING_V11_2026-12-24.md)、[一致性审计 V10](audit/CONSISTENCY_V10_2026-12-24.md)、[全量 vendor/odm manifest](hardware/VENDOR_ODM_MANIFEST_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。本节不授权任何设备动作。

### 16.1 路线不变，唯一实质增量为全量 manifest 落盘

主路线、关键路径 `S1 → S3 → S4 → S5 → S7 → S8(G1→G2→G3)`、次关键 `S2 → S5`、L0 冻结与决策队列五步全部不变。**三道未跨之门不变**：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V9 后唯一实质增量：全量 `firmware/vendor-odm-manifest.tsv` 已落盘（本节约 12:20 CST 实查 719,991 B、6,196 行=表头+6,195 条，vendor_a 4,033 / odm_a 2,162，SHA256 `ee15659f…e3ae`），音频子清单 370/370 被覆盖；但 369 token 求交、独立镜像成员清单、`.mdt` 枚举、反向表未做，**manifest 存在 ≠ 供给闭包，R-070 不关闭**，`bd_o10u.elf`/orne/`hmt*` 不在表内不得宣称 MISSING。登记层完成度不折算门禁进度，工时不下调，M1 达成（静态级）、M2–M5 未达成不变。

本节实查：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/protected 两表，不得预称 KMI，签名三选一不得默认。②★备份+异地仍为当前唯一需用户拍板项。

### 16.2 S0–S8 增量（未提及者承 §15.2）

| 阶段 | V10 增量 |
|---|---|
| S2 KMI+候选 | 样本侧闭合不变；候选仍未出，关闭标准不变（R-064 残余高） |
| S3 备份+探针 | NO-GO 不变；SiPolicy/pstore 待定版，RAM-only 仍为目标表述 |
| S5 最小系统 | dropbear 仍上限 `SMOKE_LOGIC_ONLY` 非 T5，R-071 未关闭，不得宣称 SSH 就绪；全量 manifest 落盘仅供给清单层，L0 冻结不变 |
| S6 NixOS | 草案未求值、Mesa M0 待决不变 |
| S7 存储+双系统 | 设计未实施、官改/super 尾部禁用、OTA 单独评估不变；hashtree 执行中（scratch super.img 约 12:20 CST 实查 9,708,922,368 B 仍增长）仍记 **2/8**，仅全六 exit 0 `PASS_STATIC_ONLY` 记 8/8，FEC 未验 |
| S8 桌面 | 设计级、G6 默认禁用不变；Linux 验证仍为零 |

### 16.3 计数口径（带时点）

- 回归 GR 约 12:13–12:14 CST 实跑 80/0/9（链接 1070/0，9 SKIP 不折入）；HN 约 12:18–12:19 CST 实跑 79/1/9（链接 1229/0，唯一 FAIL 为登记漂移），证据哈希漂移至 52/3/1（约 12:20 CST），55/0/1 仅同步窗口成立，R-072 不关闭，引用须带时点。
- 研究包 HX 版 324 条目 / 11,248,506 B / SHA256 `468ad3e5…e98`（原子落盘，324/324 校验 OK），登记同步待集成批，指针以登记处为准；同卷不满足异地，manifest 按 firmware 排除口径未入包。风险至少 72 条；一致性 V10 核心路线无新冲突。
---

## 17. V11 当前口径追加（并行 IU，2026-12-24 约 12:23 CST，append-only）

> 本节承接 §16 V10，不改写历史正文；冲突时以本节及此后最新追加段为准。依据：[阶段报告 V13](STAGE_REPORT_V13_2026-12-24.md)、[简报 V13](BRIEFING_V13_2026-12-24.md)、[一致性审计 V11](audit/CONSISTENCY_V11_2026-12-24.md)、[固件需求×供给对账](hardware/FIRMWARE_INTERSECTION_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。本节不授权任何设备动作。

### 17.1 路线不变，实质增量为 369 token 对账完成（供给仍未闭包）

主路线、关键路径 `S1 → S3 → S4 → S5 → S7 → S8(G1→G2→G3)`、次关键 `S2 → S5`、L0 冻结与决策队列五步全部不变。**三道未跨之门不变**：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V10 后实质增量：369 token × vendor/odm 全量 manifest 对账已落盘（判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`）——六类闭合 369（`SUPPLIED` 23、`SUPPLIED-AMBIG` 0、`MISSING` 323、`TEMPLATE-INST` 10、`PERSIST-ONLY` 2、`OUT-OF-SCOPE` 11），onyx 子集 49 项为 SUPPLIED 11 / PERSIST-ONLY 1 / MISSING 37，反向表未命中 302 件。`MISSING` 仅表示 vendor/odm 内无同名：WiFi 13 + 远程处理器 12 + 蓝牙 orne 2 预期在 NON-HLOS/BTFM 等独立镜像、不得宣称真缺失；aw882xx PID monitor 八件 vendor/odm 全无为新未决。独立镜像成员清单与重跑求交、`.mdt` 分段枚举、三处分叉定版未做，**R-070 不关闭**，供给存在 ≠ 运行时加载。登记层完成度不折算门禁进度，工时不下调，M1 达成（静态级）、M2–M5 未达成不变。

本节实查（约 12:23 CST）：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/protected 两表，不得预称 KMI，签名三选一不得默认；manifest 复算 719,991 B、6,196 行、SHA256 `ee15659f…e3ae` 一致。②★备份+异地仍为当前唯一需用户拍板项。

### 17.2 S0–S8 增量（未提及者承 §16.2）

| 阶段 | V11 增量 |
|---|---|
| S2 KMI+候选 | 样本侧闭合不变；候选仍未出，关闭标准不变（R-064 残余高） |
| S3 备份+探针 | NO-GO 不变；SiPolicy/pstore 待定版，RAM-only 仍为目标表述 |
| S5 最小系统 | dropbear 仍上限 `SMOKE_LOGIC_ONLY` 非 T5，R-071 未关闭，不得宣称 SSH 就绪；对账完成仅供给判定层，L0 冻结不变（WiFi/蓝牙/音频/振动 OUT） |
| S6 NixOS | 草案未求值、Mesa M0 待决不变 |
| S7 存储+双系统 | 设计未实施、官改/super 尾部禁用、OTA 单独评估不变；hashtree scratch super.img 约 12:23 CST 实查 10,196,658,420 B 且短时大小稳定，但未见全六结果登记，仍记 **2/8**，仅全六 exit 0 `PASS_STATIC_ONLY` 记 8/8，FEC 未验 |
| S8 桌面 | 设计级、G6 默认禁用不变；Linux 验证仍为零 |

### 17.3 计数口径（带时点）

- 回归 IE 约 12:21–12:22 CST 全套实跑 **80/0/9**（链接 1298/0，9 SKIP 不折入，证据哈希子项 55/0/1）；HN 79/1/9 为此前登记漂移时点口径。55/0/1 仅同步窗口成立、并行追加可再漂移，R-072 不关闭，引用须带时点。
- 研究包仍 HX 版 324 条目 / 11,248,506 B / SHA256 `468ad3e5…e98`（本节复算一致，原子落盘，登记已同步）；对账文档落盘于快照后、不在包内，指针以登记处为准，同卷不满足异地，manifest/对账 TSV 按 firmware 排除口径未入包。风险至少 72 条；一致性 V11 核心路线无新冲突。

---

## 18. V12 当前口径追加（并行 JJ，2026-12-24 约 12:25 CST，append-only）

> 本节承接 §17 V11，不改写历史正文；冲突时以本节及此后最新追加段为准。依据：[阶段报告 V15](STAGE_REPORT_V15_2026-12-24.md)、[简报 V15](BRIEFING_V15_2026-12-24.md)、[一致性审计 V13](audit/CONSISTENCY_V13_2026-12-24.md)、[固件需求×供给对账](hardware/FIRMWARE_INTERSECTION_2026-12-24.md)。主机侧登记 only，未碰设备、未 ADB/Fastboot、未刷写/分区/GPT/切槽/重锁；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变。本节不授权任何设备动作。

### 18.1 路线不变，V11 后无实质增量、无门禁跨越

主路线、关键路径 `S1 → S3 → S4 → S5 → S7 → S8(G1→G2→G3)`、次关键 `S2 → S5`、L0 冻结与决策队列五步全部不变。**三道未跨之门不变**：① 候选 symvers CRC + protected 交集；② ★备份整镜像 + 异地快照；③ 绑镜像哈希的探针单独授权。V11 后增量均为登记层：对账回填看板、路线/驱动 V11、风险/决策 V12、构建/恢复/SBOM V11、状态 V14、一致性 V13（核心路线无新冲突）、报告/简报 V15、索引补收与研究包再滚动登记同步。登记层完成度不折算门禁进度，工时不下调，M1 达成（静态级）、M2–M5 未达成不变。

对账口径维持 `INTERSECTION_DONE_SUPPLY_UNCLOSED`（六类 23/0/323/10/2/11，onyx 子集 11/1/37，27 件预期独立镜像不得宣称真缺失，aw882xx PID monitor 八件全无）；独立镜像成员清单与重跑求交、`.mdt` 分段枚举、三处分叉定版未做，**R-070 不关闭**，供给存在 ≠ 运行时加载。

本节实查（约 12:25 CST）：`artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项），无 symvers/protected 两表，不得预称 KMI，签名三选一不得默认；manifest 复算 719,991 B、6,196 行、SHA256 `ee15659f…e3ae` 一致。②★备份+异地仍为当前唯一需用户拍板项。

### 18.2 S0–S8 增量（未提及者承 §17.2）

| 阶段 | V12 增量 |
|---|---|
| S2 KMI+候选 | 样本侧闭合不变；候选仍未出，关闭标准不变（R-064 残余高） |
| S3 备份+探针 | NO-GO 不变；SiPolicy/pstore 待定版，RAM-only 仍为目标表述 |
| S5 最小系统 | dropbear 仍上限 `SMOKE_LOGIC_ONLY` 非 T5，R-071 未关闭，不得宣称 SSH 就绪；L0 冻结不变（WiFi/蓝牙/音频/振动 OUT） |
| S6 NixOS | 草案未求值、Mesa M0 待决不变 |
| S7 存储+双系统 | 设计未实施、官改/super 尾部禁用、OTA 单独评估不变；hashtree scratch super.img 约 12:25 CST 实查 10,196,658,420 B，未见全六结果登记，仍记 **2/8**，仅全六 exit 0 `PASS_STATIC_ONLY` 记 8/8，FEC 未验 |
| S8 桌面 | 设计级、G6 默认禁用不变；Linux 验证仍为零 |

### 18.3 计数口径（带时点）

- 回归现行口径 IE 约 12:21–12:22 CST 全套实跑 **80/0/9**（链接 1298/0，9 SKIP 不折入）；证据哈希本节约 12:25 CST 复跑 55/0/1，仅同步窗口成立、并行追加可再漂移，R-072 不关闭，引用须带时点。
- 研究包 IO 版 329 条目 / 11,280,999 B / SHA256 `2940ef89…f85`（本节复算一致，原子落盘，登记已同步，取代 §17.3 的 HX 324 条目口径）；manifest/对账本体未入包，指针以登记处为准，同卷不满足异地。风险至少 72 条；一致性 V13 核心路线无新冲突。

---

## 19. 现行口径追加（2026-12-25，append-only）

> 本节承接 §18 V12，不改写历史正文；与 §9–§18 的时点口径（KMI 候选未出、★整镜像缺、探针未授权、flake 未求值、回归 80/0/9、研究包 292–329 条目、风险「至少 72 条」）冲突时以本节为准。依据 [路线图 S 阶段复核](audit/ROADMAP_S_STAGES_RECHECK_2026-12-25.md)（59 行，`709b3e8b…d3cd`）与看板现行口径。主机侧登记 only，未碰设备；全部产物 UNVERIFIED、禁止刷写，探针 **NO-GO** 不变；本节不授权任何设备动作。

### 19.1 路线不变，瓶颈转真机三步

S 编号、依赖与关键路径 `S1 → S3 → S4 → S5 → S7 → S8(G1→G2→G3)`、次关键 `S2 → S5` 仍成立，无须改线。M1（静态 FD）达成，M2–M5 均未达成，静态/合成 PASS 不得冒充；工时不因主机侧并行下调，校准待 M2 后回写。当前瓶颈已从主机侧物料转到真机三步，顺序不跳步：①有电脑执行探针第一段 FD（已授权单次）→ ②WiFi/USB 采 userdata 核心集 → ③探针第二段 UKI v4 绑哈希授权（附 `panic=` 秒数）。

三门现行口径：①KMI CRC 层闭合+签名 (a) 保留 protected 表定版，残余运行时拒载/CFI，(b)/(c) 留 L1/L2 前，不得称签名门全关闭；②★A 集 7/7+异地 Drive 加密快照、B 集加密上云完成，残余仅 userdata 核心集（等 WiFi/USB）与口令/备用私钥单副本；③探针第一段 FD 已授权待有电脑执行，第二段 UKI v4 未授权、须绑哈希，v5 双钥草案不得沿用 v4 授权。恢复骨干仍未成立（通道零验证、实刷零次）。

### 19.2 S0–S8 现行位置

| 阶段 | 现行位置 |
|---|---|
| S0 主机基线 | **DONE**（D1 已放行并实际构建，基线 ACK r15） |
| S1 FD 构建+静态验收 | **DONE（静态级，M1 达成）**：FD/img accept 14/14 `ACCEPT_STATIC_ONLY`，只证打包形态，ABL/SEC/HOB/GOP/返回全未验 |
| S2 KMI+候选内核 | **CRC 层闭合，运行时未验**：r510928 下 3905/3905、kmi-check 6344/6344，签名 (a) 定版、L0 交集双向 0 |
| S3 备份门禁+RAM 探针 | **门禁大部齐、探针未执行（M2 未达成）**：★残余 userdata，第一段已授权待主机、第二段未授权绑 v4 |
| S4 hand-off+DT/FDT | **设计/静态闭合，运行时待探针**：x0/FDT 同一性、dtbo 合并、GOP 可见性只能由探针证伪 |
| S5 内核+USB/SSH 最小系统 | **主机侧物料齐、未上机（M3 未达成）**：UKI v4、L0 89 件闭包，加载/绑定/gadget/SSH 全未验；L1/L2 仅闭包复核层，L0 通过前不进 |
| S6 NixOS 定版 | **求值通、未构建**：断言 1534/0、`lsm=bpf` 对齐，全构建等 aarch64 builder；Mesa overlay/battery-guard/双钥未接线，M0 未定版 |
| S7 存储+双系统 | **设计定版，未实施（M4 未达成）**：ESP 1 GiB + linux 64 GiB 仍设计取值，PL-01..09 无一整体满足，实施须逐项单独授权 |
| S8 桌面 G1–G6 | **设计级（M5 未达成）**：G6 默认禁用，Linux 桌面验证仍为零 |

### 19.3 计数口径（带时点）

- 回归现行 109/0/17、相对链接 2515/0（路线图复核批次时点，R-072 结构未关闭）；研究包 577 条目（同批次，指针以登记处现行口径为准）；风险编号至 R-072、唯一编号 22 个，不得称登记 72 条。
- 待拍板不再是「②★备份+异地唯一项」：现为真机三步执行条件、口令抄存/双钥启用、builder、Mesa M0、CI 公开边界、上游 U2 等逐项拍板，不得默认。
