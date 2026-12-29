# ONYX-LINUX 修正对照表（CORRECTIONS）

- 日期：2026-12-24（Asia/Shanghai）
- 性质：云端只读文档落地。**未接触设备，未运行克隆代码，未构建，未下载大固件，未分享私人信息；只新增本文件，未修改、未覆盖任何旧报告正文。**
- 依据：[CONSISTENCY_AUDIT.md](CONSISTENCY_AUDIT.md) §2 冲突清单 C-01–C-18、§3 过时说法 O-01–O-12、§4 数字核对、§5 链接核对、§6 证据等级 E-01–E-10、§7 给索引/汇报稿的 14 条修正建议；命名映射另据 [ROADMAP.md](ROADMAP.md) §1.2–§1.3（S0–S8 主命名）与 §5 决策点 D1–D14。
- 用途：本文件是「摘要层修正的执行清单 + 旧说法→新说法对照表」。它**不替代**对 `RESEARCH_INDEX.md` 与 `docs/TOMORROW_BRIEFING.md` 摘要层的实际修订——那两处是否已改，须以文件现状为准；在此之前，凡索引/汇报稿与本文件冲突的表述，**以本文件的新说法为准**，历史报告正文保留原样、按本文件标注的「判定以何为准」阅读。
- 红线不变：Bootloader 已解锁（用户确认，R-001），KSU/SUSFS 可能伪装 `ro.boot.*`/AVB 属性，不得以属性判锁、不得为验证而重锁；RAM-only 优先；写关键分区、切槽、改 GPT、格式化、禁用 AVB/verity 逐项单独授权；公开免费路线。

## 1. 决策顺序（落实审计 §7 第 1 条，C-01）

旧表述的问题：索引顶部称「唯一需要用户醒来决策的事项：是否授权 A 阶段 RAM-only 上机探针」，汇报稿正文称「醒来只需决策 1 件事：是否明确批准云端处理 Mu-Silicium 克隆内容并实际构建 FD」——两处「唯一」互斥，且全项目实际待决策项不止一个（审计 C-01）。

**新说法：删除两处「唯一」，改称「当前最靠前决策」+ 决策队列。** 队列顺序如下（前项未决不阻塞只读研究，但阻塞其下游执行）：

| 顺序 | 决策 | 内容与出处 | 阻塞什么 | 默认（未决策时） |
|---|---|---|---|---|
| ① 当前最靠前 | 构建放行直接确认 | 主对话 plain words 直接确认处理 Mu-Silicium 克隆内容并实际构建 FD；用户批准转述后重试仍被系统执行风险拦截（审计 C-01/C-11、O-07；ROADMAP D1 / S0） | S1 FD 构建与静态验收，及全部下游上机验证 | 不放行则停在只读研究层，不绕过拦截 |
| ② | 固件包选择与备份采集授权 | 下哪个包（Recovery 9.0 GB 够 KMI / Fastboot 11.6 GB 兼恢复骨干 / 两包都下）、接受 T1 线索+小米域名+全校验链还是先官方入口、存放位置、工具获取、本机只读导出授权（`kernel/FIRMWARE_SAMPLE_SOURCES.md` §7 Q1–Q6）；备份 ★ 项采集方式与异地介质（`risk/RECOVERY_BACKUP_CHECKLIST.md` §2/§4；ROADMAP D2/D3） | S2 KMI 样本比对、S3 探针 ★ 门禁、恢复骨干成立 | 不下载、不碰设备；任一 ★ 缺失默认 NO-GO |
| ③ | RAM-only 探针单独授权 | 单次探针授权，含明示接受 R-033 槽位重试未知、R-034 ramdisk/FDT 交接未知、电量 ≥50%、恢复预案（审计 C-03；ROADMAP D4 / S3）。**探针授权与备份采集授权互不替代**；此后每次上机重新授权 | S3 探针及 S4/S5 全部上机验证 | 不授权不上机；授权单次有效、不沿用 |
| ④ | 存储布局定版 | 独立分区+ESP 倾向（未定版）、payload/ESP 承载通道、COW 预留、userdata 缩容（审计 C-05；ROADMAP D11 / S7） | S7 落盘与双系统共存 | 门禁未齐不落盘；不放 `super`、不占整槽、不动 GPT |

队列之外另有阶段内决策（ROADMAP D5–D10、D12–D14：打包变量 `none`/gzip、D-DT-1、initrd 通道、hand-off 承载、fragment 取舍、nix 环境、OTA 策略、桌面定版、充电边界），在各自阶段入口决策，不与上表四项混称「唯一」。

## 2. 命名映射（落实审计 §7 第 3 条，C-02）

旧问题：阶段/门禁字母多套并行且直接碰撞，裸写「A2/G6/L0/B 阶段」无法判定所指（审计 C-02）。内容本身不矛盾，命名空间冲突。

**新约定：阶段主命名用 S0–S8（ROADMAP §1.2）；其余编号一律带前缀引用；引用旧报告原文时保留原名并括注 S 编号或前缀。**

### 2.1 阶段映射 S0–S8（据 ROADMAP §1.3）

| 主命名 | 描述名 | 第一阶段 A–F（UEFI 报告 §10） | 汇报稿 A0–D | 补丁/DT 批次 | 里程碑 |
|---|---|---|---|---|---|
| **S0** | 主机基线与构建放行 | A 的 A-0/A-1 前置（主机侧部分） | A0 前段 | 批次 0 设计 | — |
| **S1** | FD 构建、补丁批次 0–2 与静态验收 | A 的 A-1（打包检查） | A0 后段 | 批次 0、1、2（+0010 host 测试） | M1 |
| **S2** | KMI 样本、离线比对与候选内核 | （D 的前置门禁，原文未单列） | A1 | —（内核 fragment） | —（M3 前置门） |
| **S3** | 恢复/备份门禁与 RAM-only 探针 | A（A-0 设备侧 + A-2） | A2 | 批次 5 可选诊断形态 | M2 |
| **S4** | UEFI 硬件、hand-off 与 DT/FDT 发布 | B + C | B 前段 | 批次 3、4a–4e（见下注） | —（M3 前置门） |
| **S5** | 内核最小验证、驱动必需集与 USB/SSH 最小系统（RAM 内） | C 后段 + D + E 前段 | B 后段 | 批次 4d/4e | M3 |
| **S6** | NixOS 最小系统定版（构建、求值、generation 边界） | E | C 前段 | — | — |
| **S7** | 存储布局定版与双系统共存 | F | C 后段 | — | M4 |
| **S8** | 桌面（GNOME 先行，桌面门 G1–G6） | （无） | D | 批次 5 显示诊断为桌面 G1 储备 | M5 |

注 1：S2 与 S0/S1 无依赖、可并行；S6 主机侧构建可与 S4/S5 并行准备，上机验收依赖 S5；S3 探针不是一次性事件，S4/S5 每次上机都是新的 RAM-only 探针、须重新授权（ROADMAP §1.3 注）。
注 2：ROADMAP §1.3 表格 S4 行写作「批次 3、4a–4d（4e 回归随 S5）」；按审计 C-18，DT 子步全集为 **4a–4e**（4e 为回归与定版），引用时写全集并注明 4e 随 S5 回归，不得只写 4a–4d 而漏记 4e（见 §3 第 8 条）。
注 3：关键路径 S0→S1→S3→S4→S5→S7→S8；次关键路径 S2→S5（ROADMAP §4）。

### 2.2 其他编号空间的前缀约定（审计 C-02）

| 编号空间 | 出处 | 前缀写法 | 各编号所指（摘要） |
|---|---|---|---|
| 第一阶段测试阶段 A–F | `boot-chain/UEFI_FEASIBILITY_PHASE1.md` §10 | `UEFI-A` … `UEFI-F`（A 内分 A-0 只读检查 / A-1 主机打包 / A-2 探针） | A 临时启动、B 硬件初始化、C 内核交接、D 驱动、E NixOS、F 双系统 |
| 汇报稿路线图 A0–D | `TOMORROW_BRIEFING.md` 路线图 | `ROAD-A0` … `ROAD-D`，或直接换 S 编号 | A0 构建、A1 KMI、A2 探针、B DT/USB、C NixOS+存储、D 桌面 |
| 风险门禁 G1–G6 | `risk/RISK_REGISTER_UPDATE.md` §1（承 UEFI 报告 §9.3） | 「风险门禁 G<n>」 | G1=Bootloader（已部分解除）、G2=fastboot 通道、G3=可用镜像、G4=打包正确性、G5=电量、G6=恢复路径 |
| 桌面门 G1–G6 | `nixos/DESKTOP_PREREQUISITES.md` | 「桌面门 G<n>」或 `DESK-G<n>` | G1=KMS、G6=挂起（其余见该报告）；与风险门禁同名不同义，裸写 G6 禁止 |
| 驱动分层 L0–L2 | `hardware/DRIVER_FEASIBILITY_PHASE2.md` | `DRV-L0/L1/L2` | L0 无头最小系统、L1 桌面最小系统、L2 补齐（以该报告定义为准） |
| 日志级别 L0–L4 | `nixos/INITRAMFS_USB_DESIGN.md` | `LOG-L0` … `LOG-L4` | 日志/降级级别，与驱动分层无关 |
| 补丁批次 0–5 | `boot-chain/PATCH_PORTING_PLAN.md` | 「批次 <n>」 | UniXNU 27 片分类移植批次 |
| DT 子步 4a–4e | `boot-chain/DT_ACPI_PUBLICATION_DESIGN.md` §5 | 「批次 4a」…「批次 4e」 | 4a 源码审计、4b loader 实现、4c 诊断探针、4d 内核最小交接、4e 回归与定版 |
| 音频/充电门禁 | `hardware/AUDIO_CHARGING_DEEPDIVE.md` §4 | `G-A1`…`G-A7`、`G-C1`…`G-C7`（原文已带前缀） | 音频门禁 / 充电门禁 |
| 验收清单 H-/D- 等 | `nixos/INITRAMFS_USB_DESIGN.md`、`nixos/USB_GADGET_CONFIG_AUDIT.md` §4 | 原样保留全称，如 `H-USB-1`、`D-USB-a` | 主机侧/上机/采集验收项，不得截断为裸 H/D |
| 恢复门禁 ★/☆ | `risk/RECOVERY_BACKUP_CHECKLIST.md` §2/§4 | 「探针 ★ 门禁」「破坏性 ☆ 门禁」 | ★=RAM-only 探针最低门禁；☆=破坏性操作全量门禁 |
| 决策点 D1–D14 | `ROADMAP.md` §5 | `ROADMAP D<n>` | 与验收 D- 项、DT 决策 D-DT-1、USB 决策 D-USB-* 区分 |
| 冲突/过时/证据编号 | `CONSISTENCY_AUDIT.md` | `C-01`…`C-18`、`O-01`…`O-12`、`E-01`…`E-10` | 仅指审计清单条目 |

## 3. 14 条修正逐条落实（审计 §7）

每条含：修正内容、适用文件、旧说法→新说法。适用文件只限摘要层（`RESEARCH_INDEX.md`、`docs/TOMORROW_BRIEFING.md`，个别注明 `docs/ROADMAP.md`）；**不改历史报告正文**。

### 第 1 条 唯一决策改决策队列（C-01）

- 适用文件：`RESEARCH_INDEX.md` 顶部与决策顺序段；`docs/TOMORROW_BRIEFING.md` 标题/正文首段。
- 旧说法：索引「唯一需要用户醒来决策的事项：是否授权 A 阶段 RAM-only 上机探针」；汇报稿「醒来只需决策 1 件事：是否明确批准云端处理 Mu-Silicium 克隆内容并实际构建 FD」。
- 新说法：两处统一为 §1 决策队列——①构建放行 plain words 直接确认（当前最靠前）→②固件包选择与备份采集授权→③RAM-only 探针单独授权→④存储布局定版；删除两处「唯一」。探针是构建放行之后的单独决策，不是当前唯一决策。

### 第 2 条 索引顶部状态同步追加段（C-11）

- 适用文件：`RESEARCH_INDEX.md` 顶部状态段；`docs/TOMORROW_BRIEFING.md` 构建状态行。
- 旧说法：「自主推进中 / 下一步自主补齐子模块、尝试自建 FD、过静态验收」（索引顶部）；构建环境「源码就绪到可开始补依赖」被读作可自主构建。
- 新说法：「只读研究可自主推进；拉子模块、装 pip、运行构建脚本待构建放行（系统执行风险拦截未绕过，用户批准转述后重试仍被拦截，需 plain words 直接确认）；当前无 FD、无验收 JSON。」并注明三份克隆目录分工：`research/Mu-Silicium`（就绪核查）、`research/Mu-Silicium-build`（构建尝试）、`research/Mu-Silicium-check`（审计文本核对），HEAD 同为 `96d84def…`，并指明哪份是未来构建树（放行后定版前不得默认任一份）。

### 第 3 条 命名对照表入索引（C-02）

- 适用文件：`RESEARCH_INDEX.md` 新增命名一节；`docs/TOMORROW_BRIEFING.md` 路线图阶段名。
- 旧说法：UEFI A–F、汇报 A0–D、桌面 G1–G6、风险 G1–G6、驱动 L0–L2、日志 L0–L4、批次 0–5/4a–4e 裸写并行。
- 新说法：采用 §2 映射与前缀约定：阶段用 S0–S8，旧名只作括注别名；G/L 类一律带「风险门禁/桌面门/DRV-/LOG-」前缀；汇报稿路线图阶段加 S 编号映射注。

### 第 4 条 探针门禁摘要补全（C-03）

- 适用文件：`RESEARCH_INDEX.md` 决策顺序/探针段；`docs/TOMORROW_BRIEFING.md` 探针段。
- 旧说法：探针前置 = FD 构建+静态验收、电量 ≥50%、恢复预案、接受槽位重试/ramdisk 未知。
- 新说法：补入恢复清单 ★ 门禁摘要——GPT/`super` 元数据、当前槽启动镜像、`persist`/`modemst` 类、userdata 不可替代数据文件级备份、KSU 配置、研究成果异地快照，**任一缺失默认 NO-GO**（豁免须用户明示接受残余风险）；并注明两项现状未满足/未关闭：研究成果目前为同卷快照、异地快照尚未落实（C-12）；登录死锁修复尚在设计层（`FLAKE_STATIC_CHECK.md` P1-1，草案未改）。探针授权与备份采集授权互不替代。

### 第 5 条 fragment 口径改 5+3（O-03）

- 适用文件：`RESEARCH_INDEX.md`、汇报稿 fragment 行；`docs/ROADMAP.md` S2 输入段同口径（该处现写作「fragment 草案 8 项布局中性只加法」）。
- 旧说法：「8 项布局中性只加法」。
- 新说法：「**5 项新增 + 3 项 pin**：新增 `DEVTMPFS=y`、`FHANDLE=y`、`AUTOFS_FS=m`、`CRYPTO_USER_API_HASH=m`、`CRYPTO_USER_API_SKCIPHER=m`；pin `TMPFS`/`TMPFS_XATTR`/`TMPFS_POSIX_ACL`（原厂已 `=y`，相对原厂 no-op）。『布局中性』只是同 SoC 第三方先例支持的假设，onyx 上未经 CRC 比对证实，整体 UNVERIFIED；真实 merge/KMI 未跑，合成自测 15/15 不得表述为真机/真实样本验证。」

### 第 6 条 USB 表述降级（E-01、O-01）

- 适用文件：`RESEARCH_INDEX.md` USB 行；汇报稿 USB 行同理。
- 旧说法：「gki_defconfig 文本实证 CONFIGFS_NCM/ACM=y，F_NCM/F_ACM 由 select 链内建」（易读作 gadget 已可用）；更旧说法以主机侧 `CDCETHER/NCM/EEM=m` 论证 gadget 可用、优先 ECM+RNDIS。
- 新说法：「ACK 基线 defconfig 含 `CONFIG_USB_CONFIGFS_NCM/ACM=y`（源码依据）；`F_NCM/F_ACM` 预期由 select 拉起为内建，**待 olddefconfig 复核存活**；onyx 实机 function 级未采（实机摘录无 `CONFIG_USB_F_NCM/F_ACM`），UDC 注册/角色/ADSP 链须探针。主机侧 `USB_NET_CDC*` 与 gadget 侧无关（命名空间陷阱）；RNDIS 不在基线内，新增须单独布局论证+CRC 比对；fragment 无需为 NCM+ACM 追加项。」

### 第 7 条 子模块表述修正（E-02）

- 适用文件：`docs/TOMORROW_BRIEFING.md` 构建就绪行；索引同类行。
- 旧说法：「6 子模块全必需（约 4.7GB 未拉）」。
- 新说法：「6 子模块为上游入口强制清单（必需性分三档：编译必需 / 构建系统强制 / 条件必需，其中 openssl 仅 SecureBoot 时编译）；合计约 4.7 GB 为推算值（完整源码约 5 GB 上游自述减主仓库浅克隆实测 295 MiB），**未实测**，各子模块单独体积无数据不得推测。」

### 第 8 条 DT 批次与状态（C-09、C-18、E-04）

- 适用文件：`RESEARCH_INDEX.md`、汇报稿 DT 行；`docs/ROADMAP.md` S4 行。
- 旧说法：「DT 设计映射批次 4a–4d」；「DT 单发布、运行时 FDT 唯一来源、fail-closed」以结论语气陈述；更旧说法「DT/ACPI 发布未定、取消注释即可启用、静态 DTB 可作候选」。
- 新说法：「批次 **4a–4e**（4e 为回归与定版：验收脚本判据固化、失败模式演练、冷启复现）；DT 单发布、禁 ACPI/双发布、运行时 FDT 唯一生产来源、静态 DTB 禁作运行时 DT、`/chosen` 净化、fail-closed 为**设计定版、未实现、须探针 dump 证伪**（RamManager 是否尊重保留未知）。凡提『DT/ACPI 未解』须区分设计已定 / 实现未做 / 探针未证三层。」

### 第 9 条 风险引用带时点（C-13、C-14）

- 适用文件：`RESEARCH_INDEX.md` 风险行；`docs/TOMORROW_BRIEFING.md` 风险行；`docs/ROADMAP.md` 风险引用处同理。
- 旧说法：「风险 41 条（高 24/中 13/低 4）」不带覆盖时点；汇报稿「最高残余为 KMI CRC、ramdisk/FDT/DT 交接、槽位重试未知」。
- 新说法：「41 条（**截至前四份报告**+构建审计+索引，后续深挖风险见 [risk/RISK_REGISTER_SUPPLEMENT.md](risk/RISK_REGISTER_SUPPLEMENT.md) R-042 起），**残余仍为高的只有 R-034（ramdisk/FDT/DT 交接）与 R-035（KMI CRC）**；槽位重试 R-033 为高等级（P3×I5）、残余中，影响不可逆，单列说明，不得与残余高混列。」41 条计数本身经复算正确（旧 30 重估 + 新增 11），问题只在覆盖时点。

### 第 10 条 备份表述统一（C-12、O-09）

- 适用文件：`RESEARCH_INDEX.md` 各备份行；汇报稿备份行。
- 旧说法：「产出备份至 `backups/2026-12-24-0217/` 等（SHA256 校验）」「每阶段产出备份」；风险登记 R-038 写作时点「backups 两份快照」。
- 新说法：统一注明「**同卷快照、非异地备份**，不防整卷丢失；异地副本待落实，且为探针 ★ 门禁未满足项」。份数以实际目录为准（审计时 `backups/` 有 6 个目录，含索引/汇报稿未记的 `-0206/`、`-0207/` 早期快照，须补记其定位；`-0226/` 无 `artifacts/` 子目录，须注明是否有意）。汇报稿保留「日后复制到用户存储」建议并标注为 ★ 未满足项。

### 第 11 条 路径基准统一（审计 §5.2）

- 适用文件：`docs/TOMORROW_BRIEFING.md` 全文代码样式路径；`RESEARCH_INDEX.md` 脚本自测行。
- 旧说法：汇报稿代码样式路径混用两种相对基准——项目根相对 11 处（如 `artifacts/build-logs/kmi-selftest.txt`、`backups/`、`kernel/onyx-systemd.fragment`）与 `docs/` 相对 6 处（如 `nixos/USB_GADGET_CONFIG_AUDIT.md`、`boot-chain/DT_ACPI_PUBLICATION_DESIGN.md`）；索引 `kmi-selftest.txt` 未带目录。
- 新说法：汇报稿路径统一为项目根相对（或全部改 Markdown 相对链接，追加段不再只用代码样式）；索引补全为 `artifacts/build-logs/kmi-selftest.txt`。背景：Markdown 相对链接 80 处经核对全部有效，无失效链接；两组代码样式路径目标本身都存在，问题只是单一基准解析会误判一半不存在。

### 第 12 条 initrd 大小口径（审计 §4）

- 适用文件：索引/汇报稿现未引用 initrd 大小，**无须改**；本条为后续引用规范，适用于一切新文档。
- 旧说法：`kernel/KERNEL_REUSE_FEASIBILITY.md` §1 记 initrd 约 29.12 MiB；`/chosen` 记录范围 `0xb5921000–0xb7ffeb18`（end 另有 `0xb7ffeb04` 一记录）。
- 新说法：后续引用用地址范围复算值 **约 38.9 MiB**（40,753,944 B，与 DT 设计稿约 39 MiB 吻合）；29.12 MiB 出处待内核报告复核（可能为另一捕获或压缩后大小，文件内未说明），复核前不得引用。静态 `onyx.dtb` 483,524 B = 472.2 KiB（「473 KiB」宜作约数）；运行时 FDT 846,401 B 与静态 DTB 不是同一文件，引用勿混。

### 第 13 条 汇报稿标题与形态（O-10）

- 适用文件：`docs/TOMORROW_BRIEFING.md` 标题。
- 旧说法：标题称「一页纸」，追加后实际 91 行（审计时 81 行，行数随追加增长）。
- 新说法：改标题为「明日汇报稿（正文+追加）」，或把追加段移入索引式流水；保留正文时点标注。行数/计数类声明引用时一律带时点（如风险 41 条、报告行数清单经复算与审计时文件一致，但不代表现状）。

### 第 14 条 桌面与存储限定词（C-04、C-05、E-05）

- 适用文件：`RESEARCH_INDEX.md`、汇报稿桌面行与 ESP/存储行。
- 旧说法：桌面「先 GNOME/Mutter（yupei 同 SoC 实证）后 KDE」未注 onyx 未实测，早期文件仍呈「GNOME/KDE/wlroots 三选一未定」；存储「长期倾向独立分区+ESP」未带限定，易读作已定版。
- 新说法：桌面行保留「先 GNOME/Mutter、KDE/KWin 第二候选」并加「**yupei 同 SoC 第三方实证（双 DSI 平板），onyx 未实测；wlroots 已排除**（理由见桌面专门报告），早期『未定/含 wlroots』已过时」。ESP 相关表述一律加「**倾向、未定版、payload/ESP 承载通道未定**」；`super`/整槽禁区不变；路线图 S7 工时注明受 GPT/COW/OTA 门禁制约。

## 4. 旧说法→新说法总对照表（速查）

| # | 主题 | 旧说法（出处） | 新说法（判定依据） |
|---|---|---|---|
| 1 | 唯一决策 | 探针是唯一决策（索引顶部）/ 构建批准是唯一决策（汇报稿正文） | 决策队列①构建放行→②固件包/备份授权→③探针→④存储布局，删「唯一」（C-01，§1） |
| 2 | 构建状态 | 自主推进补子模块/自建 FD（索引顶部） | 只读研究可自主；构建待放行，无 FD/验收 JSON；三克隆分工注明（C-11） |
| 3 | 阶段命名 | A–F / A0–D / G1–G6 / L0 裸写 | S0–S8 主命名 + 前缀约定（C-02，§2） |
| 4 | 探针前置 | 构建+验收+电量+预案 | 再加 ★ 门禁全集、异地快照未落实、登录死锁设计层、授权互不替代（C-03） |
| 5 | fragment | 8 项布局中性只加法 | 5 新增+3 pin，布局中性为假设、UNVERIFIED（O-03） |
| 6 | USB gadget | 主机侧 `CDC*=m` 证 gadget 可用；F_* 已内建（结论语气） | 主机侧无关；基线 `CONFIGFS_NCM/ACM=y` 源码依据，F_* 待 olddefconfig 复核，实机 function 级未采，UDC/ADSP 链须探针（O-01/E-01） |
| 7 | 子模块 | 6 个全必需、4.7 GB 未拉 | 上游入口强制清单（分三档），4.7 GB 为推算未实测（E-02） |
| 8 | DT 批次/状态 | 4a–4d；DT 单发布已结论；取消注释可启用 | 4a–4e；设计定版、未实现、须探针 dump；取消注释只会找不存在的静态文件（C-09/C-18/O-05/E-04） |
| 9 | 风险引用 | 41 条（无时点）；最高残余含槽位重试 | 41 条截至前四份报告，后续见补充登记 R-042 起；残余高仅 R-034/R-035，R-033 高等级残余中（C-13/C-14） |
| 10 | 备份 | 已备份/两份快照 | 同卷快照非异地，审计时 6 份，异地为 ★ 未满足项（C-12/O-09） |
| 11 | 路径基准 | 汇报稿混用项目根/`docs/` 两种基准 | 统一项目根相对或 Markdown 链接；索引补全 `artifacts/build-logs/kmi-selftest.txt`（§5.2） |
| 12 | initrd 大小 | 约 29.12 MiB | 约 38.9 MiB（地址范围复算），29.12 MiB 待复核不用（§4） |
| 13 | 汇报稿形态 | 一页纸 | 正文+追加，引用带时点（O-10） |
| 14 | 桌面/存储 | GNOME/KDE/wlroots 未定；独立分区+ESP（似定版） | 先 GNOME 后 KDE、wlroots 已排除、onyx 未实测；ESP 为倾向未定版、payload 通道未定（C-04/C-05） |

## 5. 14 条之外、引用旧报告时仍须注意的修正（附记，不改旧文）

以下为审计 C/O/E 中未单列为 §7 修正条、但转述时最易踩的口径，索引/汇报稿现表述多已跟上，此处登记判定依据防回退：

| 主题 | 旧说法 | 新说法/判定 |
|---|---|---|
| postmarketOS sheng 包（C-06） | NixOS 设计稿：sheng 为 pmOS testing 类设备 | 以驱动/面板报告目录枚举为准：pmaports 无 onyx/yupei/sheng 设备包，sheng pmOS 为非官方社区包 |
| VT 补齐（C-07） | 桌面报告：fragment 缺 `VT` 须先补齐 | 以 fragment/KMI 报告为准：`VT` 明确不补（破 KMI CRC），seatd VT-less 绕法，seat 行为待 DRV-L0 核查；`USER_NS`/`PID_NS`/`NF_TABLES` 同理不补 |
| 内核路线（C-08） | NixOS 设计稿 §4.1：原厂 GKI 二进制、候选源码待 CRC 定版 | 以内核报告为准：(a′) ACK 精确基线自建+fragment+原厂模块；纯原厂二进制只适合最小探针（缺 `DEVTMPFS`/`FHANDLE`、含不可审计 KSU 补丁） |
| DSC 库映射（C-10） | onyx DSC 需新增 DtPlatform/FdtLib 映射 | 以 DT 设计稿文本实查为准：继承链 `SiliciumPkg.dsc.inc` 已映射 `FdtLib` 与默认 loader，组件会被构建但不在 FV 故不 dispatch；需覆盖的是 loader 实现，FdtLib 无需重复添加。「构建了≠发布了」 |
| 固件包证据等级（C-15/E-03/E-08） | 「已知可用完整包」「样本锁定 303 包」 | 303 包仅第三方索引 T1 线索、未核小米官方页、未下载；「候选样本锁定同版本国行包（T1，未核官方）」；305/306/OS4 不得替代 303 做 KMI 样本，CN/Global 绝不混用；大小统一标注 GB 与 GiB 换算（9.0 GB≈8.4 GiB、11.6 GB≈10.8 GiB） |
| 主线 HEAD 快照（C-16） | 多报告主线 HEAD `204d9a62…` | 面板报告为 `c4a6ad67…`；两套均为文本核对快照，核心结论一致，引用须带各自 HEAD 与日期，不得混引行级结论 |
| initramfs 形态（C-17） | 倾向 mobile-nixos stage-1 为骨架 | 以 initramfs 设计为准：探针期极简 busybox init、定版期 NixOS systemd-initrd，mobile-nixos 只借救援网络思想；gadget 先于 rootfs |
| hl7603 定性（O-02） | 充电相关 IC（与 sc8581 并列） | 2.5 MHz 同步升压转换器（I2C 调压，应用含音频 PA 与 USB OTG 供电），非充电 IC；onyx 实际负载未知，确认前禁止改写输出电压/使能 |
| 登录形态（O-04） | SSH 仅密钥+root 锁定+单用户 sudo 已落实 | 草案实际为零登录路径（登录死锁 P1-1）；注入路径与构建期 fail-closed 断言在设计层，草案本身尚未按此修改 |
| 构建环境缺口（O-08） | uuid-dev 缺失、llvm-objcopy 缺失、系统 mkbootimg 必需、限并行 `-j2` | 以就绪核查为准：`uuid-dev` 已装（仅 `uuidgen` 命令缺失）、`llvm-objcopy-23` 本体存在、打包用仓库内 `mkbootimg.py`、构建入口无并行度参数；另有 gettext/python3-git 缺口 |
| 充电/音频难度（O-11/O-12） | 充电厂商路线中（似含快充）；音频为桌面必需 | 只读遥测+低电守护为中，快充高–极高且首发禁止协商/电荷泵使能/JEITA 改写；音频非首发阻塞，无声 DRV-L0 可接受，蓝牙音频替代优先，ACDB 禁跨机型 |
| 模块计数（审计 §4） | 394+96+140 易误读相加 | 三组为不同集合：可见文件 490、已加载 605、未匹配 140；样本门禁表述为覆盖 vendor_dlkm/system_dlkm/vendor_boot 三个来源，不得三数相加为 630 |
| 内存/体积快照（审计 §4、E-02/E-07） | available 约 0.4 GiB、子模块 4.7 GB、合成自测分数与真机结论并列 | 内存为时点快照（334/416/221 MiB 三时点），引用带时点；4.7 GB 为推算；accept/kmi 10/10/fragment 15/15 均为合成数据自测，转述保留「合成」二字 |
| 枚举≠验证（E-06/E-09/E-10） | 「厂商路线驱动现成」「已验证」指交接枚举 | 驱动件存在为枚举/源码依据，onyx Linux 上 probe/modeset/解码零实测；HakiOS 参数为第三方 XNU 线索；转述保留「枚举/零实测」限定 |

## 6. 未发现冲突的核心结论（审计 §8，引用时不得改写）

R-001（已解锁、属性伪装、风险门禁 G1 部分解除其余未解除）；vendor 路线 (a′)；KMI CRC 为真门槛、禁用改 CRC/vermagic/强制加载绕过；`super`/整槽禁区；generation 回滚只回滚 stage-2；RAM-only 优先与逐项授权；打包约束（`text_offset` 清零、`image_size=shim+FD`、保留 x0、压缩先 `none`、header v4）；DT 单发布方向；USB 先行降级与登录死锁构建期 fail-closed（设计层）；充电安全姿态与 hl7603 升压定性；五档证据纪律；CN/Global 不混用。全文见审计 §8，本文件不复述细节以免二次漂移。

> 本文件为修正对照与执行清单，不授权构建、下载、采集或探针。索引/汇报稿摘要层按 §3 逐条修订后，应在本文件 §3 各条后补记修订日期与文件行号；在此之前引用摘要层结论时以本文件新说法为准。
