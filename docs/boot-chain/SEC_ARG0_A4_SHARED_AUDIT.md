# ONYX-LINUX：SEC Arg0 方案 A（x19）A4 共享机型范围补审计

- 日期：2026-12-24（Asia/Shanghai）
- 性质：**主机侧纯文本核查，未接触设备、未用 ADB/Fastboot、未刷写、未运行克隆代码。** 本轮对构建树 `research/Mu-Silicium-build/` 只做只读文本搜索/读取（`grep`/`find`/`sha256sum`/`cat`/`sed -n`），未构建、未 apply、未改构建树任何文件。本文是 [SEC_ARG0_A1A6_AUDIT.md](SEC_ARG0_A1A6_AUDIT.md) §4/§8 所列唯一未关闭项「A4 共享范围」的补审计；整合（回写 A1–A6 文档结论等）由父级做，本文不改其他文件。
- 审计对象：方案 A——共享 `SiliciumPkg/Sec` 入口首部 `mov x19, x0` 保存、跳 `SecEntry` 前 `mov x0, x19` 恢复。问题：共享该 SEC 的其他机型入口是否以 x19 传参、其 `PlatformSecLib`/`PlatformAssemblyInitialize` 是否写 x19。
- 快照状态（重要）：本轮构建树**已含方案 A 落位**（本地补丁 0004 形态）：`Silicon/Silicium/SiliciumPkg/Sec/AArch64/ModuleEntryPoint.S:19` 为 `mov x19, x0`、`:60` 为 `ldr x1, =ASM_PFX (SecEntry)`、`:66` 为 `mov x0, x19`，`Sec.c:254` 为 `SecEntry (IN UINT64 Arg0)`。下文路径均相对 `research/Mu-Silicium-build/`，除非另注；该文件 sha256 为 `17281d6f4074212c4b65cdfd06e17085ae2e9af2d49781efb80ca7755dd333d6`。A1–A6 文档审计的是落位前形态，本文审计的是当前快照的共享范围，两者结论可对照、不可混引行号。
- 证据分级：`本地文本实查`（本轮 grep/逐文件读到的原文或零命中）/ `源码依据`（由原文推导）/ `未知`。

## 0. 结论先行

| # | 分项 | 判定 | 一句话依据 |
|---|---|---|---|
| A4-1 | 全部 `PlatformSecLib` 实现的 `PlatformAssemblyInitialize` 是否读/写 x19 | **PASS** | 38 个实现、5 种汇编变体，逐变体原文核对 + 全目录 `\bx19\b\|\bw19\b` 零命中（§2） |
| A4-2 | `SecEntry` 模块外调用方/引用 | **PASS** | 全树精确词搜索仅 SEC 模块内 3 处（定义 1 + 入口引用/注释 2），模块外零引用（§3） |
| A4-3 | 各平台 BootShim/入口汇编是否读/写 x19 | **PASS**（树内） | 92 机型共用同一 SEC；88 台共用同一 `BootShim.S`（只用 x1–x6），4 台无 shim；`Platforms/` 无任何汇编文件（§4） |
| A4-4 | 文档/头文件是否表明 x19 为入参通道 | **PASS** | 树内文档类文件 x19 零命中；`PlatformSecLib.h` 两函数均 `VOID … ()` 无参（§4） |
| A4-5 | 树外 ABL/bootloader 是否在 x19 放了需保留的值 | **未知**（但无树内消费方） | ABL 本体不在树内，无法文本证明；树内无任何 x19 消费方且 SEC 入口不返回调用方（§5） |

**总判定：A4 在构建树文本范围内 PASS。** 共享 `SiliciumPkg/Sec` 的全部 92 个机型、38 个 `PlatformSecLib` 实现、唯一 BootShim 与全部入口汇编中，没有任何代码或文档以 x19 传参、读 x19 或写 x19（本机已落位的保存/恢复两行与一处无关的 Errata shellcode 注释除外，见 §4）。A1–A6 文档 §8 卡点 1 所要求「核查全部 `PlatformSecLib` 实现 + 入口约定 + A5 模块外符号复核」至此在文本层面完成；剩余未知只有树外 ABL 本体行为（A4-5），其风险形态与关闭方式见 §5，不构成方案 A 的树内反证。

## 1. 共享范围界定（`本地文本实查`）

- `Platforms/` 下机型包 92 个（`find Platforms -mindepth 2 -maxdepth 2 -type d` = 92），`.fdf` 文件 92 个，且 **92/92 的 FDF 均含 `INF SiliciumPkg/Sec/Sec.inf`**：全部机型共用同一 SEC 模块，不存在机型私有的 SEC 入口实现。
- `Sec.inf` 的 `[LibraryClasses]` 含 `PlatformSecLib`；`[Sources.AArch64]` 为 `ArchSec.c / Exception.S / Helper.S / ModuleEntryPoint.S`。保存—恢复窗口内唯一机型可变的被调用代码即 `PlatformAssemblyInitialize`（`bl` 于入口首部），故 A4 共享核查的核心是其全部实现（§2）。
- `PlatformSecLib` 映射全树（`*.dsc.inc` 中 `PlatformSecLib|` 行）共 **38 条**：37 条 SoC 级映射 + 1 条默认映射 `Silicon/Silicium/SiliciumPkg/SiliciumPkg.dsc.inc:197` 的 `PlatformSecLib|SiliciumNullPkg/Library/PlatformSecLibNull/PlatformSecLibNull.inf`。与之对应，`Silicon/` 下 `Library/PlatformSecLib*` 目录恰 38 个、`.inf` 恰 38 个，一一对应、无映射指向不存在的实现、亦无实现未被映射引用。
- DSC include 链形态一致：机型 `.dsc` → SoC `*.dsc.inc` → 厂商包（`QcomPkg`/`SamsungPkg`/`MediaTekPkg`/`NvidiaPkg`/`HiSiliconPkg`）→ `SiliciumPkg.dsc.inc`（默认 Null 映射所在层）。两个例外机型的 SoC 包无自有映射、链上只有默认 Null 映射，故链接 Null 实现（`源码依据`）：`lavender`（`StarlordPkg`，`Platforms/Xiaomi/lavenderPkg/lavender.dsc:28`）与 `nitrogen`（`BlackboltPkg`，`Platforms/Xiaomi/nitrogenPkg/nitrogen.dsc:28`）；`StarlordPkg.dsc.inc`/`BlackboltPkg.dsc.inc` 全文无 `PlatformSecLib|` 行。
- `nx`（Nintendo）按 `DEVICE_MODEL` 条件二选一 include `EristaPkg`/`MarikoPkg`（`Platforms/Nintendo/nxPkg/nx.dsc:38,46`），两实现均在 §2 覆盖内。

## 2. A4-1：全部 `PlatformSecLib` 实现 —— PASS

### 2.1 `.inf` 映射与源文件形态

38 个实现的 `.inf` 形态完全一致（逐个 grep `[Sources]` 段实查）：`[Sources]` 为 `PlatformSec.c`（Null 为 `PlatformSecNull.c`），`[Sources.AArch64]` 为 `AArch64/PlatformHelper.S`（Null 为 `AArch64/PlatformHelperNull.S`），`LIBRARY_CLASS = PlatformSecLib`。即 `PlatformAssemblyInitialize` 在全部实现中均为手写汇编（`PlatformHelper*.S`），`PlatformInitialize` 为 C（`PlatformSec*.c`）。

- `PlatformAssemblyInitialize` 全树（`Silicon/ Platforms/ BootShim/` + `Mu_Basecore/MdePkg`、`Mu_Basecore/ArmPkg`）文本命中：38 处定义（各 `PlatformHelper*.S:8` 的 `ASM_FUNC (PlatformAssemblyInitialize)`）+ 头文件声明 1 处 + SEC 入口调用 1 处（`ModuleEntryPoint.S:22` 的 `bl ASM_PFX (PlatformAssemblyInitialize)`）。**无第 39 个定义、无机型私有覆写。**
- 头文件 `Silicon/Silicium/SiliciumPkg/Include/Library/PlatformSecLib.h`（sha256 `9194ca076ee21bb70302246503253adf38ff4a5b75cdb66cf734053a0b0f3394`）原文仅两声明：`VOID PlatformAssemblyInitialize ();` 与 `VOID PlatformInitialize ();`——无参数，不存在经 x19（或任何寄存器）传参给平台钩子的约定。
- `PlatformSec*.c`（C 侧 `PlatformInitialize`，38 个文件）grep `x19|w19|__asm|asm\(|Asm` 仅两处误命中常数 `0x19A1` 等（`KaanapaliPkg`/`MolokaiPkg` 的 `MdpStreams[]`），无内联汇编、无 x19。且该函数由 `SecMain` 在恢复点之后调用（`Sec.c:138`），不在保存—恢复窗口内；即便编译器在函数内使用 x19，AAPCS64 callee-saved 亦保证其保存/恢复（`源码依据`）。

### 2.2 `PlatformAssemblyInitialize` 五种变体逐个判定

38 个 `PlatformHelper*.S` 按 sha256 分组恰 **5 种变体**，逐变体原文如下（`本地文本实查`，每变体读一代表文件全文，分组由哈希证明同组文件逐字节相同）：

| 变体 | sha256（前 8 位） | 数量 | 实现（SoC 包） | 函数体原文要点 | 写 x19？ |
|---|---|---|---|---|---|
| V1 空操作 | `a550e226` | 32 | Hi3680、MT6789、Bitra、Bonito（含 onyx）、Cedros、Divar、Hana、Kaanapali、Kailua、Kamorta、Kodiak、Kona、Lahaina、Lanai、Molokai、Moorea、Napali、Nazgul、Netrani、Nicobar、Pakala、Palawan、Palima、Rennell、Strait、Waipio、S5E7870、S5E8895、S5E9810、S5E9820、S5E9830、S5E9945 | `ASM_FUNC (PlatformAssemblyInitialize)` / `// Nothing to do Here.` / `ret` | 否 |
| V2 空操作（注释变体） | `943a6d7c` | 1 | S5E7885 | `ASM_FUNC (PlatformAssemblyInitialize)` / `// Nothing to do`（tab 缩进）/ `ret` | 否 |
| V3 Null | `f9a04adc` | 1 | SiliciumNull（默认映射，含 lavender/nitrogen 回退） | `ASM_FUNC (PlatformAssemblyInitialize)` / `ret` | 否 |
| V4 设 SPSel | `08b184e2` | 2 | Erista、Mariko（nx 两分支） | `// Set Stack pointer to EL2` / `msr SPSel, #1` / `ret` | 否 |
| V5 EL2→EL1 eret | `4a4022d6d` | 2 | MT6735、MT6768 | 见下 | 否（只写 x0） |

V5 原文（`Silicon/MediaTek/MT6735Pkg/Library/PlatformSecLib/AArch64/PlatformHelper.S` 全文要点）：

```asm
ASM_FUNC (PlatformAssemblyInitialize)
  EL1_OR_EL2 (x0)
1:ret
// Switch to EL1
2:mov x0, #(1 << 31)
  msr hcr_el2, x0
  msr elr_el2, x30
  mov x0, #0x3C5 // EL1h
  msr spsr_el2, x0
  isb
  eret
```

判定（`本地文本实查` + `源码依据`）：

- 五变体寄存器写入集合分别为：V1/V2/V3 无写入（仅 `ret` 读 x30）；V4 写 `SPSel` 系统寄存器；V5 写 x0 及 `hcr_el2/elr_el2/spsr_el2`。**无一读/写 x19/w19**；对全部 38 个 `PlatformSecLib*` 目录做 `\bx19\b|\bw19\b` grep（`.S/.c/.h`）结果为零命中，与逐变体阅读一致。
- V5 是 A1–A6 文档未覆盖的新形态，须单独说明：EL2 路径以 `eret` 降到 EL1h，返回地址经 `elr_el2 = x30`。`eret` 不清零通用寄存器（x0–x30 除外仅 sp 按目标 EL 切换），故入口已保存于 x19 的 Arg0 跨 `eret` 存活；该路径覆写的只有 x0（此时 x0 原值已在 x19 中）。此为 ARM 架构语义推导（`源码依据`），非真机实测；MT6735/MT6768 机型（a850lc/lancelot）亦无 shim（§4），其 Arg0 语义与 onyx 无关，但方案 A 对其启动路径的寄存器层面影响仅为 x19 被覆写后无人消费（§5）。
- `ASM_FUNC`/`EL1_OR_EL2` 宏定义（`Mu_Basecore/MdePkg/Include/AArch64/AsmMacroLib.h:17-23,43`）及 `Mu_Basecore/MdePkg/Library/ArmLib/`、`Mu_Basecore/ArmPkg/Include/` 全目录 `\bx19\b|\bw19\b` grep 零命中：宏展开不引入 x19 写入（与 A1–A6 文档 §2 对 onyx 路径的结论一致，现扩展为全部变体共用宏的结论）。

**A4-1 PASS**：全部 38 个实现均不写、不读 x19，保存于 x19 的 Arg0 不会被任何机型的 `PlatformAssemblyInitialize` 破坏，亦无任何实现期待 x19 入参。

## 3. A4-2：`SecEntry` 全树引用 —— PASS（模块外零引用）

- 精确词搜索：`grep -rInIw 'SecEntry'`，范围为全树排除 `.git/`、`Build/`、`Binaries/`（含 `Mu_Basecore/`、`Silicon/`、`Platforms/`、`BootShim/`、`Common/`、`Silicium-ACPI/`、`Resources/` 及根目录文本文件），命中恰 3 处，全部在 SEC 模块内：
  - `Silicon/Silicium/SiliciumPkg/Sec/Sec.c:254` —— 定义 `SecEntry (IN UINT64 Arg0)`；
  - `Silicon/Silicium/SiliciumPkg/Sec/AArch64/ModuleEntryPoint.S:60` —— 唯一调用点 `ldr x1, =ASM_PFX (SecEntry)`（后 `blr x1`）；
  - 同文件 `:65` —— 注释一行。
- 子串搜索（不加 `-w`）在 `Mu_Basecore/` 另有命中，均为 x86 侧无关符号：`Ia32SecEntryOffset`、`SearchForSecEntryPoint`、`SecEntry.nasm`（Intel FSP wrapper 示例）等，与 AArch64 `SiliciumPkg/Sec` 的 `SecEntry` 无链接关系（`源码依据`：不同架构、不同模块、未被任何机型 FDF 引用）。
- `_ModuleEntryPoint`/`MainEntryPoint` 在 `Silicon/ Platforms/ BootShim/`（除 OpensslPkg）亦仅命中 SEC 入口文件自身 4 处，无机型代码跳转或引用 SEC 入口符号。

**A4-2 PASS**：A1–A6 文档 §5「模块外零引用预期无命中」的待复核项关闭。`SecEntry(UINT64)` 签名变更不存在模块外旧原型调用方；全部 92 机型经同一入口汇编以 x0 传 Arg0（开关关闭机型在 `SecMain` 内忽略该参数，形态见管线设计 §7，本文不重复审计 `Sec.c` 内部）。

## 4. A4-3/A4-4：入口约定与文档 —— PASS（树内）

### 4.1 BootShim：88 台共用一份，4 台无 shim

- 全树只有一个 BootShim 源码：`BootShim/BootShim.S`（sha256 `bbefd0aabb94a885f4b10c048315e69c43884df013f28477ad50a1035b10e8fe`；当前为含 onyx 本地补丁注释的形态，寄存器使用与 A1–A6 文档 §4 记录一致）。`build_uefi.py` 以配置中是否存在 `boot_shim` 决定是否编译/拼接 shim（`:497-501`，文本实查，未运行）。
- `Resources/Configs/*.toml` 共 92 份（与 92 机型一一对应），其中 **88 份含 `[boot_shim]` 且均为 `requires_kernel_header = true`**；无 shim 的 4 份为 `a850lc.toml`、`lancelot.toml`、`nx.toml`、`stone.toml`（FD 直接作为 kernel/payload 载入，入口即 FD 首部 SEC 入口，无树内前置代码）。
- `BootShim.S` 全文寄存器使用：x1（`adr x1, _Payload`）、x4（`mov x4, x1`）、x5（`ldr x5, =FD_BASE`、`br x5`）、x6（`ldr x6, =FD_SIZE`、拷贝计数）、x2/x3（拷贝循环 `ldp/stp`）。**不读不写 x0，不读不写 x19**（`本地文本实查`）。故 88 台 shim 机型：shim 既不销毁 ABL 的 x0，也不以 x19 向 SEC 传任何值；SEC 入口覆写 x19 不销毁 shim 语义——此结论由 onyx 一台扩展至全部 88 台（同一文件、仅 `FD_BASE/FD_SIZE/REQUIRES_KERNEL_HEADER` 编译期常数不同，`build_uefi.py:183-195` 文本实查）。

### 4.2 机型/SoC 入口汇编清单

- `Platforms/` 下汇编文件（`.S/.s/.asm/.nasm`）数量为 **0**：机型层无任何入口汇编。
- `Silicon/` 下非 OpensslPkg 汇编文件恰 41 个：38 个 `PlatformHelper*.S`（§2）+ SEC 的 `ModuleEntryPoint.S`/`Helper.S`/`Exception.S`。加上 `BootShim.S`，树内（除 OpensslPkg、Mu_Basecore）全部汇编共 42 个文件，清单封闭、无遗漏的机型入口汇编。
- `Helper.S`/`Exception.S` grep x19/w19 零命中（仅用 x0，原文要点与 A1–A6 文档 §3 一致）。

### 4.3 x19 全树文本命中清点

`grep -rInIw 'x19|w19'`，范围全树排除 `.git/`、`Build/`、`Binaries/`、`Mu_Basecore/`、`OpensslPkg/`，命中仅两组：

1. 本机已落位方案 A 自身：`ModuleEntryPoint.S:17`（注释）、`:19`（`mov x19, x0`）、`:66`（`mov x0, x19`）。
2. `Silicon/Qualcomm/QcomPkg/Library/ErrataPatchesLib/Reference/IRM/ShellCode.c:198-210`：DXE 期 GIC errata shellcode 的机器码注释，其中 x19 以 `stp x19, x20, [sp, #-0x30]!` 保存、`ldp x19, x20, [sp], #0x30` 恢复（AAPCS 合规的 callee-saved 用法），与 SEC 入口窗口、入口约定均无关。

文档类文件（`*.md/*.txt/*.rst`，含根目录 `README.md`/`Building.md`/`Status.md` 及 `Silicon/ Platforms/ BootShim/ Resources/ Common/ Silicium-ACPI/ .github/`）x19/w19 **零命中**：无任何文档表明 x19 为入口入参通道。`PlatformSecLib.h` 无参声明（§2.1）与此一致。

**A4-3/A4-4 PASS（树内）**：树内不存在以 x19 传参的入口约定——无代码生产、无代码消费、无文档记载。AAPCS64 下 x19 为 callee-saved、非传参通道（管线设计 §2.1），文本证据与 ABI 预期一致。

## 5. 残余风险与未知

1. **树外 ABL/bootloader 行为 `未知`（A4-5，唯一残余未知）。** 各机型 ABL（及 nx 的外部 payload 加载方、MediaTek 机型的 LK 等）本体不在构建树内，其是否在 x19 放置任何值无法以文本核查证明。但风险形态已被树内证据收窄为近乎无害（`源码依据`）：(a) 树内无任何 x19 消费方——即使 ABL 放了值，也没有代码读它，覆写不改变任何树内行为；(b) SEC 入口不返回调用方——`blr SecEntry` 后为 `b .` 死循环，`SecMain` 返回亦落入该死循环，不存在「须把 x19 原样还给 ABL」的返回路径；(c) 进入 DXE 后 x19 本就是编译器可自由使用的 callee-saved 寄存器，上游代码在 C 函数中早已可能覆写它（经保存/恢复），ABL 若对 x19 跨 UEFI 生命周期保值有期待，该期待在上游即不成立。故 A4-5 关闭方式不是再做文本审计，而是真机探针观察（与 A1–A6 文档 §8 卡点 3 合并）；在此之前对外声称应表述为「树内已证无 x19 约定，树外 ABL 未实测」，不得表述为「全部机型真机无害已证」。
2. **V5 eret 变体（MT6735/MT6768）为架构推导、非实测。** x19 跨 `eret` 存活是 ARM 架构语义，但该两台机型无 shim、Arg0 语义未经任何验证；方案 A 对其仅增加一条 `mov x19, x0` 与恢复/传参，寄存器层面无树内反证，真机行为 `未知`（同属探针期事项，且非 onyx 路径）。
3. **编译器生成代码不在文本审计范围。** 保存—恢复窗口内被调用的 C 代码只有恢复点之后的 `SecEntry/SecMain` 本体；窗口内汇编路径的寄存器使用已由 A1–A6 文档 §3（onyx 路径）+ 本文 §2（全部平台变体）封闭。窗口外 C 代码对 x19 的使用受 AAPCS 约束，不属 A4。
4. **异常窗口未知不变**：保存—恢复窗口内向量表未装（A1–A6 文档 §3 残余项），本文未新增证据，状态维持 `未知`。

## 6. 覆盖范围（搜了什么 / 没搜什么）

搜了（只读文本，`本地文本实查`）：

- `PlatformSecLib` 映射：全树 `*.inf/*.dsc/*.dsc.inc/*.fdf/*.dec` 中 `PlatformSecLib` 命中（38 条映射 + `Sec.inf` 引用）；38 个实现目录文件清单、`.inf` 的 `[Sources]` 段、38 个 `PlatformHelper*.S` 的 sha256 分组与 5 变体代表全文、38 个 `PlatformSec*.c` 的 x19/内联汇编 grep。
- `PlatformAssemblyInitialize`：`Silicon/ Platforms/ BootShim/ Mu_Basecore/MdePkg Mu_Basecore/ArmPkg` 全文命中清点（38 定义 + 1 声明 + 1 调用）。
- `SecEntry`：全树（排除 `.git/ Build/ Binaries/`）精确词与子串两种搜索，含 `Mu_Basecore/`。
- x19/w19：全树（排除 `.git/ Build/ Binaries/ Mu_Basecore/ OpensslPkg/`）精确词搜索；另单独搜 `Mu_Basecore/MdePkg/Include/AArch64/`、`Mu_Basecore/MdePkg/Library/ArmLib/`、`Mu_Basecore/ArmPkg/Include/`（零命中）；文档类文件单独清点（零命中）。
- 入口汇编清单：`Silicon/ Platforms/ BootShim/` 全部 `.S/.s/.asm/.nasm` 文件枚举（42 个，OpensslPkg 除外）；`BootShim.S` 全文；`Resources/Configs/*.toml` 92 份的 `boot_shim` 有无；92 份 FDF 的 `Sec.inf` 引用；`build_uefi.py` 中 shim 相关行（仅文本阅读，未运行）。
- DSC include 链：全部 `Silicon/*/*/*.dsc.inc` 的 `!include` 行、92 机型 `.dsc` 的 SoC include 行清点、lavender/nitrogen/nx/onyx 四例细查。

没搜 / 不在范围（及理由）：

- `Build/`（构建产物）、`Binaries/`（预编译 `.efi` blob）、`.git/`（版本库内部）：非源码文本，SEC 由源码按 FDF 构建，blob 内寄存器使用不构成入口约定证据；如需二进制层复核，属另一审计（反汇编），本文未做。
- `Mu_Basecore/` 全量 x19：该树为上游 EDK2/Mu 基础包，x19 在大量与 SEC 窗口无关的库中出现属正常 callee-saved 用法；窗口内实际调用的 `ArmLib`/`AsmMacroLib.h` 已单独搜（零命中），`SecEntry` 则已全量搜（含 Mu_Basecore）。
- `Silicon/Silicium/OpensslPkg/` x19：OpenSSL 汇编大量使用 x19/w19（保存/恢复合规），但其不在 `Sec.inf` 的 `[LibraryClasses]` 内、不进 SEC 窗口，与入口约定无关，故排除并在此声明。
- 树外代码：各机型 ABL/LK/bootloader 本体、nx 外部加载方——不在构建树内，文本手段不可达，记为 A4-5 `未知`（§5）。
- 真机行为：x0/x19 实际值、次核进入、eret 变体实测——未上机，全部维持 `未知`，待用户授权 RAM-only 探针。

> 结论重申：A4-1 PASS、A4-2 PASS、A4-3 PASS（树内）、A4-4 PASS、A4-5 未知（树外 ABL，无树内消费方且 SEC 不返回，风险收窄至探针观察项）。**A4 共享范围在构建树文本层面关闭**：92 机型、38 个 `PlatformSecLib` 实现、唯一 BootShim 与全部入口汇编均无 x19 传参/读/写约定，方案 A（`mov x19, x0` 保存、`mov x0, x19` 恢复）对共享机型的树内无害性已证；「真机无害」仍待探针，不得越级声称。全部为文本审计结论，未 apply、未构建、未上机、未改构建树。
