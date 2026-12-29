# ONYX pstore / EFI_VARS_PSTORE 三选一决策分析（KI，2026-12-24）

> 并行 KI，主机侧独立分析。未碰设备，未改共享看板，未授权探针、故意 panic 或任何刷写。
> 本文给出**默认推荐**，不替用户拍板。探针镜像放行前仍须用户明确选择并把选择绑定到镜像哈希与 cmdline。
> 证据口径：样本 IKCONFIG / 官方样本离线解析 = `离线样本实测`；ACK r15 本地源码文本 = `源码依据`；运行时注册、跨复位保留、变量后端落盘 = `未证`。

## 0. 结论先行

**默认推荐：选 1，且用双保险 cmdline。**

```text
efi_pstore.pstore_disable=1 pstore.backend=ramoops
```

理由：

1. `efi_pstore.pstore_disable=1` 在 ACK r15 源码中使 EFI pstore 初始化直接返回，不注册后端；这是对变量写入面的直接关闭。
2. `pstore.backend=ramoops` 使 pstore 核心拒绝注册任何名字不是 `ramoops` 的后端。即使禁用 token 被误删、拼错或未被解析，EFI 后端也不能趁 ramoops 失败时接管；代价是 ramoops 若失败则**没有 pstore 后端**，崩溃取证降级，但不会 silently 改写 EFI 变量。
3. 样本 ramoops 区为 `0xa3500000 + 0x400000`，内部是 `console-size=0x200000`、`pmsg-size=0x200000`，正好覆盖当前最需要的两条证据链：连续 kernel console 环与 stage-1 pmsg 阶段标记。没有 `record-size`，所以没有 ramoops dmesg crash-record 区；这点必须预先接受，不能在探针后把“无 dmesg-ramoops 文件”误判为 ramoops 完全失效。
4. 选 2 在源码顺序上大概率成立，但它把 RAM-only 前提押在运行时 DT 节点完整、ramoops probe 成功、平台设备在 EFI pstore 初始化前完成 probe 这组条件上。首次探针不应把“失败时自动落入变量写入”作为默认失败模式。
5. 选 3 无论是“EFI 仅作 fallback”还是“EFI 为主后端”，都改变 RAM-only 前提；且 EFI 后端只有 dmesg flag，没有 console/pmsg，取证能力反而弱于 ramoops。默认不选。

一句话取舍：**选 1 是 fail-closed：宁可没有 pstore，也不写变量；选 2 是 fail-open：ramoops 成功时无变量写，失败时可能写变量；选 3 是显式接受变量写。**

## 1. 已核事实

### 1.1 ACK / 样本配置

样本 `artifacts/kmi-2026-12-24/stock-ikconfig.txt`：

| 配置 | 样本值 | 含义 |
|---|---|---|
| `CONFIG_PSTORE` | `y` | pstore 核心内建 |
| `CONFIG_PSTORE_RAM` | `y` | ramoops 后端内建 |
| `CONFIG_PSTORE_CONSOLE` | `y` | console 前端内建 |
| `CONFIG_PSTORE_PMSG` | `y` | pmsg 前端内建 |
| `CONFIG_PSTORE_COMPRESS` | `y` | dmesg record 可压缩 |
| `CONFIG_PSTORE_DEFAULT_KMSG_BYTES` | `10240` | dmesg dump 默认快照上限 |
| `CONFIG_EFI_VARS_PSTORE` | `y` | EFI 变量后端内建 |
| `CONFIG_EFI_VARS_PSTORE_DEFAULT_DISABLE` | 未设 | EFI 后端默认不禁用 |
| `CONFIG_PSTORE_BLK` | 未设 | 无 pstore block 分区路线 |
| `CONFIG_EFIVAR_FS` | 未设 | 无 efivarfs 用户空间变量写路径 |
| `CONFIG_EFI_BOOTLOADER_CONTROL` | 未设 | 无 bootctl / BootOrder 内核钩子 |
| `CONFIG_U_SERIAL_CONSOLE` | 未设 | `console=ttyGS0` 不可用 |
| `CONFIG_QCOM_WDT` | 未设 | 无 KPSS watchdog 驱动假设 |
| `CONFIG_PANIC_ON_OOPS` | `y` | oops 升级 panic |
| `CONFIG_PANIC_TIMEOUT` | `-1` | panic 后行为必须用 cmdline `panic=` 显式定版 |
| `CONFIG_LOG_BUF_SHIFT` | `17` | printk 环 128 KiB |
| `CONFIG_PRINTK_TIME` | `y` | printk 时间戳配置层成立 |

结论：配置层不是 ramoops 阻塞项；阻塞在运行时 DT 交接、后端选择、变量写政策与收割纪律。候选自建内核 final `.config` 必须逐项复核 PSTORE 家族，fragment 不得静默改动。

### 1.2 ramoops 地址与内部分区

官方样本 vendor_boot 两份基底 FDT 离线解析一致：

```text
/reserved-memory/ramoops_region
  compatible = "ramoops"
  reg = <0x0 0xa3500000 0x0 0x400000>
  console-size = <0x200000>
  pmsg-size = <0x200000>
```

即：

- 地址：`0xa3500000`，大小 4 MiB，结束地址（exclusive）`0xa3900000`。
- `console-size=2 MiB`，`pmsg-size=2 MiB`，两者恰好占满 4 MiB。
- 无 `record-size`、无 `ftrace-size`、无 `ecc-size`、无 `no-map` 属性。
- dtbo 全扫描未发现 ramoops 节点或字符串；ramoops 只在基底 DT。
- 与 `wlan_msa_region@a6400000 + 12 MiB`（结束于 `0xa7000000`）及 FD 区（`0xa7000000` 起）不重叠。

源码后果（`research/ack-kmi/kernel-common/fs/pstore/ram.c`）：

- `ramoops_parse_dt()` 读取 `record-size/console-size/ftrace-size/pmsg-size/ecc-size`，缺失项默认为 0。
- `dump_mem_sz = size - console_size - ftrace_size - pmsg_size = 4 MiB - 2 MiB - 0 - 2 MiB = 0`。
- 因此 `max_dump_cnt=0`，不设置 `PSTORE_FLAGS_DMESG`；只设置 `PSTORE_FLAGS_CONSOLE | PSTORE_FLAGS_PMSG`。
- panic/oops 时不会生成 ramoops dmesg record；但 console 前端在后端注册后持续把 printk 写入 2 MiB console 环，pmsg 前端保存 `/dev/pmsg0` 写入。取证设计应围绕这两者，而不是等待 dmesg record。
- 无 ECC：跨复位损坏的检测/纠正能力弱于带 ECC 的布局；收割时必须记录文件大小与 SHA256，并保留原件复读机会。

未证项：运行时 FDT（ABL 合并 dtbo 后）是否原样保留该节点；UEFI 内存图是否把该区标为 Reserved / 不可分配；RamManager / EDK2 分配器是否踩踏；跨 warm reset 后内容是否保留。地址离线关闭不等于运行时可用。

### 1.3 ACK r15 源码：后端选择与注册顺序

本地 ACK r15 源码文本核对结果：

1. **pstore 只有一个活动后端。** `fs/pstore/platform.c:pstore_register()` 在已有 `psinfo` 时返回 `-EBUSY`，并打印 `backend '%s' already loaded: ignoring '%s'`。
2. **可用 cmdline 指定唯一后端。** `fs/pstore/platform.c` 有 `module_param(backend, charp, 0444)`；注册时若 `backend && strcmp(backend, psi->name)`，直接拒绝该后端。ramoops 的 `pstore_info.name` 是 `"ramoops"`，故 `pstore.backend=ramoops` 是精确选择。
3. **EFI 后端禁用参数名已核。** `drivers/firmware/efi/efi-pstore.c` 有 `module_param_named(pstore_disable, efivars_pstore_disable, bool, 0644)`，对象为 `efi-pstore.o`，故 built-in cmdline 形式是 `efi_pstore.pstore_disable=1`。初始化函数在 `efivars_pstore_disable` 为真时直接返回，不调用 `pstore_register()`。
4. **运行时改 sysfs 不能补救。** 该参数虽为 `0644`，但 ACK r15 文本中没有参数回调；启动后写 `/sys/module/efi_pstore/parameters/pstore_disable` 不会注销已注册后端，也不会注册未注册后端。选择必须在启动前进入自包含 loader cmdline。
5. **注册顺序有利于 ramoops，但不是无条件保证。** ramoops 驱动用 `postcore_initcall(ramoops_init)` 注册 platform driver；DT platform device 由 `arch_initcall_sync(of_platform_default_populate_init)` 创建；EFI pstore 用 `module_init(efivars_pstore_init)`，built-in 时为 device initcall，晚于前两者。若运行时 DT 节点存在且 ramoops probe 成功，ramoops 应先注册，EFI 后端随后被 `-EBUSY` 拒绝。若 DT 节点丢失/被改、属性无效、`persistent_ram_new()` 失败或 probe 未在 EFI 初始化前完成，EFI 后端仍可能注册。
6. **EFI 后端只支持 dmesg。** `efi_pstore_info.flags = PSTORE_FLAGS_DMESG`，没有 console/pmsg flag。即使接受变量写，也拿不到连续 console 环和 stage-1 pmsg 标记。
7. **EFI 写入是 NV 变量写。** `efi_pstore_write()` 以 `LINUX_EFI_CRASH_GUID`、`dump-type...` 变量名和 `EFI_VARIABLE_NON_VOLATILE | BOOTSERVICE_ACCESS | RUNTIME_ACCESS` 调用 `efivar_set_variable_locked()`；删除 pstore 文件时 `efi_pstore_erase()` 也通过零长度 `SetVariable` 删除变量。默认 `record_size=1024`、`kmsg_bytes=10240`，单次 dmesg dump 约为 10 KiB 量级、约 10 个变量（压缩后可能更少），但变量开销、剩余空间、垃圾回收、后端是否真落 `uefivarstore`、是否跨重启保留、与 HyperOS 变量共存均未证。`uefivarstore` 记录为 512 KiB，不能据此宣称填满风险可忽略。

### 1.4 RAM-only 与崩溃取证的硬约束

- “RAM-only = 零写”目前只是目标陈述，不是已证事实。禁用 EFI pstore 只关闭 V-7 这一条内核变量写路径；厂商 DXE、EDK2 通用驱动、systemd-boot/stub `Loader*` 变量等仍需变量基线与事后 diff 归因。无基线/diff 时不得宣称零写或无副作用。
- ramoops 本身也不是“零副作用”：它写一块跨复位保留的 RAM carveout，并与 Android/HyperOS 共享。Linux console/pmsg 可能覆盖 Android 旧崩溃日志；探针后若先完整启动 HyperOS，Android 也可能消费或清零该区。收割顺序必须预先定版。
- `console=ttyGS0` 不可用；ACM 只有 getty/SSH 日志，不是 kernel console。USB 拉起前挂死时，ramoops console + pmsg 阶段标记是主要事后证据。
- `CONFIG_QCOM_WDT` 未设，不能假设 watchdog bite 自动回 HyperOS。探针预案必须人工在场，并显式选择 `panic=`。
- 现 stage-1 草案已在 T2 挂载 pstore 并复制到 tmpfs，且不删除原件；但尚未回报活动后端、reserved-memory 节点、逐文件大小/哈希，也未实现 `/dev/pmsg0` 阶段标记。当前标记只进 tmpfs state 与 `/dev/kmsg`，USB 前挂死时证据不足。

## 2. 三选一可执行取舍表

| 维度 | 选 1：禁用 EFI 后端，只留 ramoops（默认推荐） | 选 2：接受 EFI 后端存在，靠 ramoops 先注册成为唯一后端 | 选 3：显式接受 EFI 变量写 |
|---|---|---|---|
| 精确实现 | cmdline 含 `efi_pstore.pstore_disable=1 pstore.backend=ramoops`；保持样本 PSTORE 配置不变 | 不加禁用 token；可不加 `pstore.backend`。若加 `pstore.backend=ramoops`，实质已变成选 1 的 fail-closed 语义，不再是纯选 2 | 3a fallback：不禁用 EFI，ramoops 成功时 EFI 被拒，ramoops 失败时 EFI 接管。3b EFI 主后端：`pstore.backend=efi_pstore` 且不禁用 EFI |
| ramoops 成功时 | console 2 MiB + pmsg 2 MiB；无 dmesg record；EFI pstore 不注册 | 同左；EFI pstore 注册被 `-EBUSY` 拒绝，无 pstore 变量写 | 3a 同选 2；3b 放弃 ramoops，EFI 只收 dmesg |
| ramoops 失败时 | **无 pstore 后端**；取证降级为 USB 枚举时间线、面板最后一帧、人工观察；不写变量 | EFI 后端可能注册；panic/oops dmesg 以 NV 变量写入；无 console/pmsg | 3a 同选 2 失败路径；3b 始终写变量收 dmesg |
| RAM-only 前提 | pstore 面成立；仍需其他变量写面基线/diff 才能谈整体零写 | 条件成立：只在 ramoops 确证先注册且为唯一后端时成立；失败即破前提 | 不成立；必须单独批准并改写 RAM-only 口径 |
| 崩溃取证 | 最强且与需求匹配：连续 console + pmsg 阶段标记；缺 dmesg record 与 ECC | 成功时同选 1；失败时只剩 dmesg 快照，且以变量写为代价 | 3a 成功时同选 1、失败时 dmesg；3b 最弱：无 console/pmsg，只有 dmesg |
| 主要风险 | DT/交接失败时无事后日志，易把探针判为 INCONCLUSIVE；cmdline token 必须精确且自包含 | 把首次探针押在运行时 DT/probe 顺序上；失败模式与 RAM-only 目标相反；事后才发现变量已写 | varstore 容量/持久化/共存/清理未证；重复崩溃累积变量；删除记录也写变量；与 HyperOS 变量面互相影响未知 |
| 可验收性 | 主机侧可精确扫描 cmdline；运行时以 `Registered ramoops as persistent store backend`、ramoops 参数、pstore 文件清单共同证明 | 必须同时证明 ramoops 已注册、EFI 未注册、且无 `dump-type*` 变量新增；单看 `/sys/module/pstore/parameters/backend` 不够 | 必须预登记允许的变量名/GUID/数量/总字节上限、清理与回滚政策，并做基线/diff |
| 适用条件 | 首次 RAM-only 探针默认；用户未另行批准变量写时唯一可放行口径 | 仅当用户明确接受“ramoops 失败可写变量”的 fallback，且运行时证据门禁齐全 | 仅当用户单独批准改变 RAM-only 前提，并完成 varstore 评估；默认不选 |
| 判定 | **推荐** | 不推荐作首次探针默认；可作用户显式接受风险后的备选 | **不推荐**；3b 尤其不推荐 |

### 2.1 选 1 的子变体：cmdline 禁用 vs 配置禁用

- **1a cmdline 双保险（推荐）**：`efi_pstore.pstore_disable=1 pstore.backend=ramoops`。不改候选内核配置，不增加 KMI/config 偏差；但依赖 loader cmdline 自包含、ASCII、未被固件 bootargs 覆盖，且扫描器必须 fail-closed。
- **1b 配置默认禁用**：在 fragment 中设 `CONFIG_EFI_VARS_PSTORE_DEFAULT_DISABLE=y`，或更强地取消 `CONFIG_EFI_VARS_PSTORE`。强度更高，但改变候选 config，需重新做 config diff、构建与 KMI/protected 交集验收；当前关键路径已有候选构建与签名门禁，不建议为此再引入变量，除非 cmdline 无法被证明自包含。即使选 1b，仍建议保留 `pstore.backend=ramoops` 作为后端唯一性约束。

### 2.2 为什么不把选 2 当默认

选 2 的源码顺序论证是真实的：ramoops driver 注册早于 EFI pstore init，pstore 又只允许一个后端。问题不在“通常谁先”，而在首次探针最需要防的正是非通常路径：运行时 FDT 节点被 overlay/ABL 改动、UEFI 内存图踩踏保留区、`persistent_ram_new()` 因内存属性失败、probe 顺序与样本假设不同。选 2 在这些情况下自动切换到 NV 变量写，且写入发生在 panic/oops 时，人工无法拦截。对 RAM-only 探针，这属于失败模式方向错误。

若用户仍选 2，必须在授权文本中明说接受该 fallback，并把“ramoops 未注册或出现 `dump-type*` 变量新增”记为非预期事件，而不是事后解释为正常取证。

### 2.3 为什么选 3 取证上也不划算

EFI 后端只有 dmesg flag。3b 会主动放弃 2 MiB console 环与 2 MiB pmsg，只换取默认 10 KiB dmesg 快照写 NV 变量；USB 前挂死、stage 阶段定位、连续 printk 上下文都变差。3a 只在 ramoops 失败时提供 dmesg fallback，但代价是破 RAM-only 前提。两者都不应作为默认。

## 3. 默认推荐的探针 cmdline 片段

以下仅为 pstore 相关片段，不替代完整探针 cmdline 定版：

```text
efi_pstore.pstore_disable=1 pstore.backend=ramoops printk.time=1 log_buf_len=1M panic=<用户定版秒数>
```

说明：

- 全部 ASCII；loader cmdline 必须自包含，不能依赖固件 bootargs 拼接。
- `log_buf_len=1M` 是建议值：样本 printk 环 128 KiB，console 环 2 MiB；加大 printk 环有助于 panic 前上下文完整进入 console 环。最终值须与完整 cmdline 一并哈希绑定。
- `panic=` 不在本文替用户定秒数。ramoops console/pmsg 是同步写入，不需要为“落盘”留很长窗口；秒数主要影响人工观察、USB 枚举时间线与自动复位节奏。探针授权时必须填具体秒数，禁止沿用 `CONFIG_PANIC_TIMEOUT=-1` 猜测。
- 不加入 `console=ttyGS0`：样本配置已证不可用。
- 不加入 ramoops 地址类模块参数去“手工指定”`0xa3500000`：DT 节点是生产来源；手工参数会掩盖运行时 FDT 交接失败，并可能在地址被踩踏时写错内存。除非另行评审 DT 变更，否则禁止。

## 4. 放行门禁（选 1 时逐项执行）

| 编号 | 门禁 | 通过证据 | 失败处置 |
|---|---|---|---|
| KI-1 | 候选 final `.config` PSTORE 家族与样本逐项 diff | `PSTORE/PSTORE_RAM/PSTORE_CONSOLE/PSTORE_PMSG/PSTORE_COMPRESS/EFI_VARS_PSTORE=y`，`EFI_VARS_PSTORE_DEFAULT_DISABLE/PSTORE_BLK/EFIVAR_FS/EFI_BOOTLOADER_CONTROL` 状态明示 | config 偏差未评审则不放行 |
| KI-2 | UKI `.cmdline` 精确含 `efi_pstore.pstore_disable=1` 与 `pstore.backend=ramoops`，且为 ASCII 自包含 cmdline | 镜像哈希 + cmdline 原文登记；扫描器 exact-token PASS | 缺任一 token、`=0`、拼写变体均 FAIL，不以 WARN 放行 |
| KI-3 | 扫描器收紧为 fail-closed | 正例两 token PASS；负例 `efi_pstore.disable`、裸 `pstore.backend`、`pstore.backend=efi_pstore`、`efi_pstore.pstore_disable=0` 均 FAIL | 现扫描器候选 token 含错误/弱 token 且仅 WARN，未收紧前不得引用其 PASS 作为 pstore 门禁 |
| KI-4 | stage-1 回报运行时 DT ramoops 节点 | `/proc/device-tree/reserved-memory/ramoops_region` 的 `reg/console-size/pmsg-size` 与离线样本 diff；明示无 `record-size/ecc-size/no-map` 是否仍如此 | 节点缺失/地址或尺寸变化记 BLOCKED；不得手工改地址补救 |
| KI-5 | stage-1 证明活动后端确为 ramoops | dmesg `Registered ramoops as persistent store backend` + `/sys/module/ramoops/parameters/{mem_address,mem_size,console_size,pmsg_size}` + pstore 文件清单。注意预设 `pstore.backend=ramoops` 时 `/sys/module/pstore/parameters/backend` 即使未注册也可能显示 `ramoops`，不能单独作证 | 无注册证据记取证门禁 FAIL/BLOCKED；不自动 fallback EFI |
| KI-6 | pmsg 阶段标记落草案并合成自测 | stage-1 每阶段写 `/dev/pmsg0`，内容仅阶段码 + 单调时钟；合成测试证明写入失败不阻断主流程但会记录 | 未实现时，USB 前挂死定位能力降级，探针判据须明示 |
| KI-7 | pstore 收割不删除、带清单与哈希 | 复制到 tmpfs 后回报文件名/大小/SHA256；原件保留；经 ACM/SSH 回传 | 禁止删除原件；禁止先完整启动 HyperOS 再收割，除非用户明确接受共享区被消费/覆盖 |
| KI-8 | 变量基线与事后 diff | 基线元数据、预期变量表、事后 diff；`DtAcpiPref` 或 `dump-type*` 新增按非预期处理 | 无基线/diff 时整体 RAM-only 记 `未知/INCONCLUSIVE`，不得宣称零写 |
| KI-9 | `panic=`、`log_buf_len=`、`printk.time=1` 定版 | 完整 cmdline 哈希绑定探针授权；人工在场预案 | 未填 `panic=` 秒数不放行 |
| KI-10 | 故意 panic 取证验证 | 仅在单独探针授权下执行；预期下一次 stage-1 读回 console + pmsg；无 dmesg-ramoops record 是布局预期，不单独判失败 | 未授权不得故意 panic；读回失败则 ramoops 跨复位保留未证，G6 等依赖项继续关闭 |

## 5. 现有草案缺口（只登记，不在本文改代码）

1. `scripts/scan-image-prohibited.py` 当前候选 token 为 `efi_pstore.disable`、`pstore.backend`、`efi-pstore`、`disable_efivars`，任一出现即满足检查，缺失仅 WARN。其中 `efi_pstore.disable` 不是 ACK r15 精确参数名，裸 `pstore.backend` 不保证值是 `ramoops`。应按 KI-3 收紧并补负例自测。
2. `nixos/stage1/onyx-stage1-init.sh` 已复制 pstore 到 tmpfs 且不删除原件，但未回报后端注册证据、DT 节点、逐文件大小/哈希，未写 `/dev/pmsg0` 阶段标记。应按 KI-4..KI-7 补齐并合成自测。
3. RAMOOPS 旧文 R-2“efivars 禁用机制以 r15 源码核对为准”在本文关闭到源码文本层：精确 token 为 `efi_pstore.pstore_disable=1`，且应叠加 `pstore.backend=ramoops`。运行时是否生效仍须探针证据。
4. RESERVED_MEM 旧文“ramoops 子属性未展开”在本文补齐离线样本层：`console-size=0x200000`、`pmsg-size=0x200000`，无 `record-size/ftrace-size/ecc-size/no-map`。运行时 FDT 与内存图仍未证。

## 6. 需要用户拍板的最小问题

默认推荐已给出；用户只需在探针授权时确认或改选：

```text
pstore 选择：1（默认推荐） / 2 / 3a / 3b
panic= 秒数：__
是否接受 ramoops 共享区可能覆盖 Android 旧崩溃日志：是 / 否
是否接受 ramoops 无 dmesg record 区、无 ECC：是 / 否
探针后收割顺序：先再进 Linux stage-1 收割（推荐） / 先启动 HyperOS（接受共享区被消费风险）
```

未收到明确选择前，探针镜像不得默认放行；收到选择后，须把选择、完整 cmdline 与镜像 SHA256 一并绑定登记。

## 7. 来源

- 样本配置：`artifacts/kmi-2026-12-24/stock-ikconfig.txt`（PSTORE/EFI_VARS_PSTORE/U_SERIAL_CONSOLE/QCOM_WDT/PANIC/LOG_BUF_SHIFT 行）。
- ramoops 地址与 dtbo 面：`docs/hardware/RESERVED_MEM_2026-12-24.md` §2/§4/§6；`docs/hardware/RESERVED_DTBO_2026-12-24.md` §2。
- ramoops 子属性：官方样本 `vendor_boot.img`（SHA256 `4a050d92d149551b3f10ae62c9cc6210fa9b6b81cb01fd9377e1631be8e23136`）两份基底 FDT 离线解析；FDT SHA256 分别为 `8da4e3f8dc6e52498962df3059d54b44619d64d85c725245d78a000de4becd5c` 与 `33891a02d7cd269b751d8d8460695c39a47925ab5f41787cbb3ea781f9635b1a`。
- ACK r15 源码文本：`research/ack-kmi/kernel-common/drivers/firmware/efi/efi-pstore.c`（参数、NV 属性、dmesg flag、init 返回路径）；`research/ack-kmi/kernel-common/fs/pstore/platform.c`（`backend` 参数、单后端注册、sysfs backend 说明）；`research/ack-kmi/kernel-common/fs/pstore/ram.c`（DT 属性解析、console/pmsg flag、`postcore_initcall`）；`research/ack-kmi/kernel-common/drivers/of/platform.c`（`arch_initcall_sync` DT platform populate）。
- 既有设计与风险：`docs/boot-chain/RAMOOPS_2026-12-24.md` §3/§5；`docs/boot-chain/EFI_VARS_SURFACE_2026-12-24.md` V-7/V-8 与基线/diff 判据。
- 现有草案：`scripts/scan-image-prohibited.py` pstore token 检查；`nixos/stage1/onyx-stage1-init.sh` T2 pstore 复制逻辑。

## 8. 未关闭

- [ ] 用户三选一拍板与 `panic=` 秒数。
- [ ] 扫描器 exact-token fail-closed 收紧与负例自测（KI-3）。
- [ ] stage-1 后端/DT/清单/哈希回报与 pmsg 标记实现及合成自测（KI-4..KI-7）。
- [ ] 候选 final `.config` PSTORE 家族复核（KI-1，待候选构建产物）。
- [ ] 运行时 FDT ramoops 节点、UEFI 内存图 Reserved 标记、RamManager/EDK2 不踩踏、跨复位保留（探针证据，未授权前不做）。
- [ ] 变量基线采集方式与事后 diff（KI-8）；Mu-Silicium 变量后端持久化与共存仍未知。
- [ ] 探针 NO-GO 口径不变；本文不构成探针、故意 panic、刷写或变量写授权。
