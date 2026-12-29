# ONYX-LINUX：GKI EFI stub config 核查（ACK 精确基线）

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735，HyperOS 3 / Android 16，原厂内核 6.6.77 GKI）
- 日期：2026-12-24（Asia/Shanghai）
- 范围：云端/主机侧公开源码文本核查。**未接触设备，未执行 adb/fastboot，未刷写、未写分区，未下载固件，未构建内核。** 本文不授权任何上机操作。
- 基线：ACK `android15-6.6-2025-03` commit `8d05d8f2439f6a6659b324db458b27fb2f53bb50`（原厂 `/proc/version` 的 `g8d05d8f2439f6`，见 [KERNEL_REUSE_FEASIBILITY.md](KERNEL_REUSE_FEASIBILITY.md) §2.1）。
- 前置设计：[../boot-chain/HANDOFF_DESIGN.md](../boot-chain/HANDOFF_DESIGN.md)（UEFI→Linux 交接、LoadFile2 initrd 通道、`/chosen` 净化）、[ACK_FRAGMENT.md](ACK_FRAGMENT.md)（systemd fragment 不动 EFI 项）。
- 证据等级沿用既有约定：`已验证（本项目）` / `已验证（第三方）` / `源码依据` / `理论兼容` / `未知`。

## 0. 一句话结论

**该基线的 GKI 内核按 Kconfig 推导带完整 arm64 EFI stub（`EFI=y` 默认开启并 select `EFI_STUB`/`EFI_GENERIC_STUB`/`EFI_RUNTIME_WRAPPERS`），LoadFile2 与 `initrd=` 两条 initrd 通道在 stub 源码中均存在且不依赖额外 config；但 `dtb=` DTB loader 被 defconfig 显式关闭——DT 只能经固件配置表 `EFI_DTB_TABLE_GUID`（`DEVICE_TREE_GUID`）进入 stub，loader 侧任何 `dtb=`/devicetree 覆盖都是无效且会被 stub 打印忽略。** 交接设计的三条假设需按本文修正：① stub 不写 `/chosen/linux,initrd-*`，而是装 `LINUX_EFI_INITRD_MEDIA_GUID` 配置表，且残留的 chosen initrd 范围会**优先于** LoadFile2 被内核采用（净化删除是优先级要求，不只是卫生要求）；② loader cmdline 非空时**整体覆盖**固件 `bootargs`，为空时固件 `bootargs` 原样保留，最终 cmdline = 内建 `CONFIG_CMDLINE` + 上述其一；③ 内建 cmdline 含 `console=ttynull … bootconfig …` 且 `CMDLINE_EXTEND=y`，loader 参数只能追加、不能删除内建项。

三层证据必须分清（全文遵守）：

| 层 | 内容 | 证据强度 |
|---|---|---|
| A. defconfig 文本 | `arch/arm64/configs/gki_defconfig`（785 行）逐字行 | `源码依据`（原文） |
| B. 推导 final `.config` | A + 同 commit Kconfig 的 `default`/`select`/`depends`，即纯 ACK `gki_defconfig` + `olddefconfig` 的预期结果 | `源码依据`（推导，未实际跑 olddefconfig/构建） |
| C. onyx 实机 config | 原厂运行内核（另含 KSU/SUSFS 补丁）的真实值 | **未采集**（仅有交接摘录的少数项）；A/B 不得冒充 C |

## 1. 方法与来源

- 经 GitHub 只读接口（`get_file_contents`）在镜像仓 `aosp-mirror-neo/kernel_common` 以 ref = 精确 commit `8d05d8f2439f6a6659b324db458b27fb2f53bb50` 读取下列文件；commit hash 本身内容寻址，文件 blob SHA 一并记录以便复核。未遇 403/限流。
- 读取文件：`arch/arm64/configs/gki_defconfig`（blob `4d4a5b2827157f253ef1c9baafa6e600e362b936`）、`arch/arm64/Kconfig`（`d8a41303f9fd964f9e328d33b3e574b0512b177c`）、`drivers/firmware/efi/Kconfig`（`231f1c70d1db548566b56a63bc52dcbe324a4a3d`）、`init/Kconfig`（`c45670c1d85c3a7502c6c0e5fa81c64125543412`）、`usr/Kconfig`（`8bbcf699fe3bebecca9436167a2c57a24d505215`）、`fs/efivarfs/Kconfig`（`edec8a19c894402d3092b6c33ad506facae9f133`）、`drivers/acpi/Kconfig`（`cee82b473dc50921c31e6dcfc0b573cdcf0962e9`）、libstub 源码 `efi-stub.c`/`efi-stub-entry.c`/`efi-stub-helper.c`/`fdt.c`/`file.c`/`arm64-stub.c`/`efistub.h`/`Makefile`、`drivers/firmware/efi/efi.c`、`drivers/of/fdt.c`、`arch/arm64/kernel/setup.c`。
- 局限：镜像仓为第三方镜像；以 commit hash 锚定内容，但未与 `android.googlesource.com/kernel/common` 逐文件交叉比对。B 层为文本推导，未运行 `olddefconfig`；vendor fragment（`sun_perf`/`onyx_perf`）与 systemd fragment 叠加后的最终值不在本文范围（fragment 明确不动 EFI 项，见 ACK_FRAGMENT §3）。

## 2. 逐项核查表

defconfig 中与 EFI/initrd/cmdline 相关的**全部**行只有以下 9 行（全文 grep `EFI|INITRD|INITRAMFS|RD_|CMDLINE|EFIVAR`，除 `KEYBOARD_GPIO`/`SERIAL_SPRD_CONSOLE` 的子串误命中外）：

```text
41:# CONFIG_RD_BZIP2 is not set
42:# CONFIG_RD_LZMA is not set
43:# CONFIG_RD_XZ is not set
44:# CONFIG_RD_LZO is not set
45:CONFIG_BOOT_CONFIG=y
70:CONFIG_CMDLINE="console=ttynull stack_depot_disable=on cgroup_disable=pressure kasan.stacktrace=off kvm-arm.mode=protected bootconfig ioremap_guard"
71:CONFIG_CMDLINE_EXTEND=y
327:# CONFIG_EFI_ARMSTUB_DTB_LOADER is not set
657:# CONFIG_EFIVAR_FS is not set
```

逐项判定（A = defconfig 原文，B = 推导 final，C = 实机）：

| 选项 | A. defconfig | Kconfig 依据（同 commit） | B. 推导 final | C. 实机 |
|---|---|---|---|---|
| `CONFIG_EFI` | 无行 | `arch/arm64/Kconfig:2334-2346`：`depends on OF && !CPU_BIG_ENDIAN`、`depends on KERNEL_MODE_NEON`、`default y`；`OF` 由 `config ARM64` select（:247），`KERNEL_MODE_NEON` 为 `def_bool y`（:359-360），defconfig 无 `CPU_BIG_ENDIAN` | **`=y`** | 未摘录，`未知` |
| `CONFIG_EFI_STUB` | 无行 | `arch/arm64/Kconfig:2331-2332` 无提示 bool；`EFI` 以 `select EFI_STUB` 拉起（:2343） | **`=y`**（select） | `未知` |
| `CONFIG_EFI_GENERIC_STUB` | 无行 | `drivers/firmware/efi/Kconfig:72-73` 无提示 bool；`EFI` select（arm64 Kconfig:2344）；libstub Makefile:85 `lib-$(CONFIG_EFI_GENERIC_STUB) += efi-stub.o … efi-stub-entry.o` | **`=y`**（select） | `未知` |
| `CONFIG_EFI_RUNTIME_WRAPPERS` | 无行 | `drivers/firmware/efi/Kconfig:69-70` 无提示 bool；`EFI` select（arm64 Kconfig:2342） | **`=y`**（select） | `未知` |
| `CONFIG_EFI_PARAMS_FROM_FDT` | 无行 | `drivers/firmware/efi/Kconfig:62-67` 无提示 bool；`EFI` select（arm64 Kconfig:2341）；libstub Makefile:79 据此编入 `fdt.o` | **`=y`**（select） | `未知` |
| `CONFIG_EFI_MIXED` | 无行 | 在已查的 `arch/arm64/Kconfig` 与 `drivers/firmware/efi/Kconfig` 中**无此符号定义**（mixed mode 为 x86 32 位 UEFI/64 位内核概念，arm64 stub 为原生 64 位） | **不适用** | 不适用 |
| `CONFIG_EFI_ARMSTUB_DTB_LOADER` | **`:327 # CONFIG_EFI_ARMSTUB_DTB_LOADER is not set`** | `drivers/firmware/efi/Kconfig:94-107`：`depends on EFI_GENERIC_STUB && !RISCV && !LOONGARCH`、`default y`，help 明言提供 `dtb=` 参数——defconfig 显式覆盖默认值关闭 | **`=n`** | `未知`（但若实机源于此基线则同为关） |
| `CONFIG_EFI_BOOTLOADER_CONTROL` | 无行 | `drivers/firmware/efi/Kconfig:109-122`：tristate、`default n` | **`=n`** | `未知` |
| `CONFIG_EFIVAR_FS` | **`:657 # CONFIG_EFIVAR_FS is not set`** | `fs/efivarfs/Kconfig`：tristate、`depends on EFI`、`default m`——defconfig 显式关闭 | **`=n`** | `未知` |
| `CONFIG_EFI_ESRT`（附带） | 无行 | `drivers/firmware/efi/Kconfig:5-8`：`depends on EFI && !IA64`、`default y` | `=y` | `未知` |
| `CONFIG_EFI_VARS_PSTORE`（附带） | 无行（`CONFIG_PSTORE=y` 在 :658） | `drivers/firmware/efi/Kconfig:10-14`：`depends on PSTORE`、`default y` | **`=y`**（见 §5 变量写入面） | `未知` |
| `CONFIG_ACPI`（附带） | 无行 | `drivers/acpi/Kconfig`：`depends on ARCH_SUPPORTS_ACPI`、`default y if X86`；`EFI` 只 select `ARCH_SUPPORTS_ACPI`（arm64 Kconfig:2338），不 select `ACPI` 本身 | **`=n`**（arm64 非 X86 无默认） | `未知` |
| `CONFIG_CMDLINE` | **`:70` 全文见上** | `arch/arm64/Kconfig:2293-2295` string、`default ""`，defconfig 给出非空值 | 内建串如 :70 | 摘录未含原文；SUSFS 可伪装 cmdline（R-002），实机值`未知` |
| `CONFIG_CMDLINE_EXTEND` | **`:71 CONFIG_CMDLINE_EXTEND=y`** | `arch/arm64/Kconfig:2301-2329` choice，默认 `CMDLINE_FROM_BOOTLOADER`，defconfig 选 EXTEND；`CMDLINE_FORCE` 无行 | **EXTEND**（FORCE 关） | 摘录 `CMDLINE_EXTEND=y`、`CMDLINE_FORCE` 未设（`已验证（本项目）`，与 B 一致） |
| `CONFIG_BLK_DEV_INITRD` | 无行 | `init/Kconfig:1313-1314` bool **无 default**；但 `init/Kconfig:1334-1336` `config BOOT_CONFIG … select BLK_DEV_INITRD if !BOOT_CONFIG_EMBED`，defconfig `CONFIG_BOOT_CONFIG=y`（:45）且无 `BOOT_CONFIG_EMBED` 行（默认 n） | **`=y`**（经 BOOT_CONFIG select，非默认） | 摘录 `BLK_DEV_INITRD=y`（`已验证（本项目）`，与 B 一致） |
| `CONFIG_INITRAMFS_SOURCE` | 无行 | `usr/Kconfig:6-8` string、`default ""`（`usr/Kconfig` 仅在 `BLK_DEV_INITRD` 时 source，`init/Kconfig` `if BLK_DEV_INITRD` 块） | **`""`**（无内建 initramfs） | 摘录 `INITRAMFS_SOURCE=""`（`已验证（本项目）`，与 B 一致） |
| `CONFIG_RD_GZIP` | 无行 | `usr/Kconfig:55-58` `default y` | **`=y`** | `未知` |
| `CONFIG_RD_BZIP2/LZMA/XZ/LZO` | **`:41-44` 全部 `is not set`** | `usr/Kconfig:63-93` 四者均 `default y`，被 defconfig 显式关闭 | **`=n`** | `未知` |
| `CONFIG_RD_LZ4` | 无行 | `usr/Kconfig:95-98` `default y` | **`=y`** | 摘录 `RD_LZ4=y`（`已验证（本项目）`，与 B 一致） |
| `CONFIG_RD_ZSTD` | 无行 | `usr/Kconfig:103-106` `default y` | **`=y`** | `未知` |
| `CONFIG_EFI_GENERIC_STUB_INITRD_CMDLINE_LOADER` | 无行 | 在已查 `drivers/firmware/efi/Kconfig` 中**无此符号**（该开关为后世版本引入；6.6 的 `initrd=` loader 无独立 config 门，见 §4） | **不存在** | 不适用 |

要点：defconfig 缺行 ≠ 关闭。`EFI` 家族靠 `default y` + select 链成立，`BLK_DEV_INITRD` 靠 `BOOT_CONFIG` 的 select 成立——这两条正是此前报告标 `未知`、待离线核查的项（HANDOFF_DESIGN §11 第 4 项），现以同 commit 源码文本闭合到 B 层；C 层（实机）仍未采，不得冒充。

## 3. DT 通道：只有配置表一条路

- `EFI_ARMSTUB_DTB_LOADER=n` 的直接后果在 libstub `fdt.c` `allocate_new_fdt_and_exit_boot()`：`if (!IS_ENABLED(CONFIG_EFI_ARMSTUB_DTB_LOADER) || efi_get_secureboot() != efi_secureboot_mode_disabled)` 时，cmdline 含 `dtb=` 只打印 `Ignoring DTB from command line.` 并跳过加载；否则才 `efi_load_dtb()`。即本基线下 `dtb=` **恒被忽略**（与 Secure Boot 状态无关）。
- 唯一 DT 来源：`get_fdt()` 读配置表 `DEVICE_TREE_GUID`（`include/linux/efi.h:383`，即设计稿所称 `EFI_DTB_TABLE_GUID` `b1b621d5-f19c-41a5-830b-d9152c69aae0`），校验 FDT header 后采用，日志 `Using DTB from configuration table`；配置表无 DT 时 stub 生成**空 DTB**（`Generating empty DTB` + `fdt_create_empty_tree`）继续启动——不会报错停机。这意味着固件漏发布 DT 时内核会带着空树进 proper 并大概率在驱动 probe 阶段以误导性症状失败，探针必须以 stub 日志/配置表枚举区分，不得以「内核启动了」反推 DT 已发布。
- stub 自行分配新 FDT 缓冲（`MAX_FDT_SIZE` 缺省 `SZ_2M`，fdt.c:208-209；运行时 FDT 约 846 KB，装得下）、`fdt_open_into` 复制固件 DT、删除全部 FDT memory reserve map 条目（注释：UEFI 启动时内核以 UEFI 内存图找保留区）、写入 `/chosen` 的 `linux,uefi-system-table/mmap-*` 与 `kaslr-seed`（`RANDOMIZE_BASE=y` 在 defconfig:67 且未 `efi=nokaslr` 时由 stub 随机生成——设计稿「删除 kaslr-seed/rng-seed、stub 自行处理」与此一致）、`fdt_pack` 后 ExitBootServices 并以新 FDT 地址进内核 proper。推论：固件发布的 DT 副本只需存活到 stub 复制完成（EBS 前），内核 proper 消费的是 stub 的副本；但设计稿对 DT 副本描述符类型的保守要求（ACPIReclaim/Reserved）不因此放松——复制前被踩踏的风险不变，且内存图一致性仍是独立门禁。
- `ACPI=n`（B 层）：即使固件误发布 ACPI RSDP，本内核无 ACPI 子系统消费它，DT 模式不会被 ACPI 抢占。这降低了双发布的最坏后果，但不构成允许双发布的理由（配置表枚举仍须恰一份 DT、无 RSDP，探针判据不变）。

## 4. initrd 通道：LoadFile2 与 `initrd=` 均在，且无额外 config 门

- 入口：`efi-stub.c` `efi_stub_common()` 无条件调用 `efi_load_initrd(image, ULONG_MAX, efi_get_max_initrd_addr(image_addr), NULL)`（返回值被忽略——加载失败不阻止进内核，症状为无 initrd 启动，探针须查 stub 日志 `Loaded initrd from …`/`Failed to load initrd`）。
- `efi-stub-helper.c` `efi_load_initrd()` 的唯一 config 门是 `if (!IS_ENABLED(CONFIG_BLK_DEV_INITRD) || efi_noinitrd) return EFI_SUCCESS;`（`efi=noinitrd` 为 cmdline 选项）。B 层 `BLK_DEV_INITRD=y`（§2，经 BOOT_CONFIG select），故通道开启。**注意这条依赖链的脆弱性**：若未来 fragment/基线改动关掉 `BOOT_CONFIG` 且未显式开 `BLK_DEV_INITRD`，initrd 通道会静默消失。建议（仅建议，未改 fragment）：在 fragment 审查清单中把 `BLK_DEV_INITRD=y` 列为 pin 候选，或至少在构建后 `.config` 核对中列为必查项——pin 的布局中性论证须另行走 KMI 流程，本文不擅自添加。
- 通道顺序：先 LoadFile2 设备路径（`LINUX_EFI_INITRD_MEDIA_GUID` vendor media device path + `EFI_LOAD_FILE2_PROTOCOL_GUID`，`efi_load_initrd_dev_path()`），成功日志 `Loaded initrd from LINUX_EFI_INITRD_MEDIA_GUID device path`；返回 `EFI_NOT_FOUND`（无 LoadFile2 协议）时才回退 cmdline `initrd=` 文件加载（`efi_load_initrd_cmdline()` → `handle_cmdline_files(image, L"initrd=", …)`，file.c 实现，无 Secure Boot 门——与 `dtb=` 不同）。即 systemd-boot 的 `initrd=` 条目（经 LoadFile2 暴露）与 UKI `.initrd` 段（由 loader 同样经 LoadFile2 暴露）都落在第一通道；直接在内核 cmdline 写 `initrd=\path` 是第二通道。HANDOFF_DESIGN §4.1「LoadFile2 为正式通道」的定版与源码顺序一致。
- **交接机制修正**：stub 不写 `/chosen/linux,initrd-start/end`（fdt.c 全文无 initrd 处理）。加载成功后 stub 把 `{base,size}` 装入 `LINUX_EFI_INITRD_MEDIA_GUID` 配置表（`install_configuration_table`）；内核 proper 在 `drivers/firmware/efi/efi.c` 解析该表，且**仅当 `phys_initrd_size == 0` 时才采用**（`IS_ENABLED(CONFIG_BLK_DEV_INITRD) && initrd != EFI_INVALID_TABLE_ADDR && phys_initrd_size == 0`）。而 `arch/arm64/kernel/setup.c` `setup_arch()` 先 `setup_machine_fdt()`（:318，内含 `early_init_dt_scan_chosen` → `early_init_dt_check_for_initrd` 读 chosen 的 `linux,initrd-start/end` 并置 `phys_initrd_start/size`），后 `efi_init()`（:343）。**推论：固件 DT 中残留的 ABL `linux,initrd-*` 若未删除，将使 LoadFile2 initrd 被内核静默忽略**——HANDOFF_DESIGN §3.2「默认删除 chosen initrd 范围」由此从卫生要求升级为正确性要求，4c 探针的 chosen dump 判据须包含此项。反之，ABL 通道若将来启用，其 chosen 范围天然优先于 LoadFile2，两通道不可同时供数。
- 格式：外部 initrd 解包格式由 `RD_*` 决定，B 层仅 **gzip / LZ4 / ZSTD**（及未压缩 cpio）；bzip2/LZMA/XZ/LZO 被 defconfig 显式关闭，NixOS stage-1 initramfs 打包不得选 XZ（NixOS 默认压缩偏好须显式改 gzip/zstd/lz4）。注：vendor ramdisk 的 lz4-legacy 约束是 Android boot 链事项，与 EFI 通道下内核 `RD_LZ4` 解压器接受的标准 LZ4 frame 是两回事，勿混。

## 5. cmdline 来源与最终拼接

三段来源，顺序与覆盖规则均已源码核实：

1. **内建**：`CONFIG_CMDLINE="console=ttynull stack_depot_disable=on cgroup_disable=pressure kasan.stacktrace=off kvm-arm.mode=protected bootconfig ioremap_guard"`（defconfig:70）。
2. **loader / 固件 bootargs 二选一**：stub `efi_handle_cmdline()`（efi-stub.c:113-148）从 LoadedImage LoadOptions 取 loader cmdline；`update_fdt()`（fdt.c）仅当 loader cmdline 非空时以其**整体覆盖** `/chosen/bootargs`，为空时固件发布的 bootargs 原样保留。stub 阶段对 cmdline 的解析（`efi_parse_options`）只提取 `efi=` 类选项，不做拼接。
3. **内核 proper 拼接**：`drivers/of/fdt.c` `early_init_dt_scan_chosen()` 在 `CMDLINE_EXTEND` 下 `concat_cmdline=1`：先放 `CONFIG_CMDLINE`，再以空格追加 bootargs（即第 2 步胜出者）。

最终 cmdline = `console=ttynull … bootconfig ioremap_guard` + ` ` + （loader cmdline 非空 ? loader cmdline : 固件 bootargs）。

对交接设计的影响：

- HANDOFF_DESIGN §3.3「loader 参数为主、固件 bootargs 白名单兜底」成立，但兜底的触发条件是 **loader cmdline 为空**，不是「loader 未覆盖的键由固件补」。loader 一旦给出任意非空 cmdline，固件白名单 bootargs 整体失效——关键参数（如 `console=`）必须由 loader 给出，不能指望固件兜底补位；反之 loader 配置丢失 cmdline 时固件兜底才生效。loader 条目静态审查须把「cmdline 非空且自包含」列为判据。
- 内建 `console=ttynull` 在前、loader 的 `console=tty0` 等在后：多 `console=` 并存时内核逐个注册、最后一个为首选 console（通用语义，`理论兼容`，本机未验）；`ttynull` 不会吞掉后续 console，但早期日志去向须在探针中实测，不得假设。
- 内建 `bootconfig` token + `BOOT_CONFIG=y`：内核会期待 initrd 尾部附 bootconfig trailer。Android 路径下 bootconfig 由 bootloader 拼接；EFI 路径下 loader 提供的 initrd 若无 trailer，预期行为为警告后继续（`理论兼容`，未查 `init/main.c` bootconfig 处理原文，标 `未知` 待核）。stage-1 设计须决定：自备 bootconfig trailer、或以 loader cmdline 追加参数覆盖、或接受警告——不得默认 Android 的 `androidboot.*` bootconfig 参数存在。
- `kvm-arm.mode=protected`、`ioremap_guard`、`stack_depot_disable=on` 等内建项无法经 loader 删除（EXTEND 只能追加；同名参数后值覆盖的逐项语义未逐项核，`未知`）。NixOS 侧若与之冲突，须在 config 层评估改 `CONFIG_CMDLINE` 的 KMI 影响（字符串常量不改结构体布局，预期布局中性，但仍须走 fragment/KMI 流程，本文不预判）。

## 6. EFI 变量面

- `EFIVAR_FS=n`、`EFI_BOOTLOADER_CONTROL=n`（B 层）：userspace 无 efivarfs、无 systemd-boot `LoaderEntryOneShot` reboot 钩子。NixOS/systemd 的 EFI 变量相关功能（bootctl 写 BootOrder、systemd-boot 更新、Secure Boot 密钥管理）在此内核上不可用，generation/启动项管理必须走文件系统（ESP 文件）而非变量——与 NixOS 设计衔接时须显式记录，不得假设 efivarfs 存在。
- 但变量**写入面并非为零**：`EFI_VARS_PSTORE=y`（B 层，`PSTORE=y` + default y）使 pstore 可把 console/crash 记录写入 EFI 变量（`EFI_VARS_PSTORE_DEFAULT_DISABLE` 无 defconfig 行、Kconfig default n，即默认启用）。在 Mu-Silicium 的 uefivarstore 行为未明（HANDOFF_DESIGN §11 第 7 项）的前提下，这是内核侧可能写变量存储的路径，探针/首启设计须纳入观测（或以 cmdline/模块参数禁用，机制细节未核，`未知`）。
- `EFI_RUNTIME_WRAPPERS=y` + `EFI_PARAMS_FROM_FDT=y`：runtime services 经 chosen 的 `linux,uefi-*` 参数接入，SetVirtualAddressMap 由 stub 在 EBS 后调用（fdt.c `allocate_new_fdt_and_exit_boot`），`efi=novamap` 类选项可影响之。固件 runtime 实现质量仍为 `未知`，config 层无额外门。

## 7. 与交接设计的对齐清单

| 设计假设（HANDOFF_DESIGN） | 本核查判定 |
|---|---|
| §4.1 LoadFile2 为正式 initrd 通道，stub 配置 `未知` 待离线核查 | **闭合（B 层）**：通道存在、无额外 config 门，唯一门 `BLK_DEV_INITRD=y` 经 BOOT_CONFIG select 成立；实机 C 层仍待 config.gz |
| §1/§6 stub 写 `/chosen` 的 cmdline/initrd 范围/`linux,uefi-*` | **部分修正**：cmdline 与 `linux,uefi-*` 属实；initrd 范围不写 chosen，走 `LINUX_EFI_INITRD_MEDIA_GUID` 配置表（§4） |
| §3.2 chosen 删除 `linux,initrd-*` | **升级为正确性要求**：残留范围优先于 LoadFile2（§4 顺序证据） |
| §3.3 bootargs 白名单兜底、loader 为主 | **成立但触发条件修正**：loader 非空即整体覆盖固件 bootargs（§5） |
| §1 loader 配置无 `devicetree`/`dtb=` 覆盖 | **强化**：`dtb=` 在本基线恒被 stub 忽略，DT 只能经配置表；loader 带 dtb 文件不仅危险且无效（§3） |
| §5.2 stub 读 GOP 生成 simplefb 信息，目标内核配置 `未知` | **仍未知**：libstub 含 `gop.c`/`screen_info.o`（Makefile:70,85-86），但 defconfig 无 `SIMPLEFB`/`FB_EFI`/`DRM_SIMPLEDRM`/`FRAMEBUFFER_CONSOLE` 行（grep 无命中），其 Kconfig 默认未在本文核查范围；GOP 仍为机会性通道 |
| §11 第 4 项「目标 GKI stub 配置离线核查」 | **本文完成 B 层**；C 层待实机 config 采集 |

## 8. 未解与卡点

1. **C 层实机 config 未采**：`EFI/EFI_STUB/EFI_ARMSTUB_DTB_LOADER/EFIVAR_FS` 等实机值仍 `未知`。现机内核含 KSU/SUSFS 补丁，其 config 可能偏离纯 ACK 推导；正式路线以自建内核为准时 B 层即设计依据，纯原厂二进制探针路线则必须先采 config.gz 才能引用本文结论。
2. **B 层未跑 olddefconfig 实证**：推导链每步有原文，但 `depends` 的传递闭包（如 `EFI` 的 `KERNEL_MODE_NEON` 在特定配置下）未以工具验证。主机侧构建环境落实后，第一项静态验收应为 `gki_defconfig` + fragment 的 final `.config` 与本文 B 层逐项 diff。
3. **`BLK_DEV_INITRD` 依赖链脆弱**（§4）：靠 `BOOT_CONFIG` select 而非显式行；fragment pin 与否待 KMI 流程决定，本文只登记风险。
4. **bootconfig trailer 缺失行为**、多 `console=` 实际去向、pstore-efivars 禁用机制：均标 `未知`，属主机侧可继续文本核查或探针观测项，不阻塞本文结论。
5. 镜像仓与 googlesource 的逐文件一致性未交叉比对（以 commit hash 锚定，风险低但如实记录）。

> 本文档为文本核查记录，不含可刷写镜像、不授权设备操作。下一步仅建议主机侧：构建环境落实后以 olddefconfig 实证 B 层、把 §4/§5 判据同步进 loader 配置静态审查与 4c 探针清单；任何设备探针须用户单独明确授权。

---

## 追加（2026-12-24 并行 U）：r15 基线复核指针

本文 B 层推导以 `8d05d8f2…` defconfig 为据；样本原厂基线实为 r15 `4a507830…`。以样本 IKCONFIG 文本逐项复核见 [R15_BASELINE_RECHECK_2026-12-24.md](R15_BASELINE_RECHECK_2026-12-24.md) §2：EFI stub 家族、`EFI_ARMSTUB_DTB_LOADER=n`、cmdline 内建串、RD 压缩面、LoadFile2 门均升级样本实测且与推导一致；补实样本无 simpledrm/simplefb 通道。本文 defconfig 行号引用不得当作 r15 行号；运行时未知项不变。
