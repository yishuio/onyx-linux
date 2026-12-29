# ONYX-LINUX：SEC Arg0 方案 A（x19）A1–A6 寄存器覆写审计

- 日期：2026-12-24（Asia/Shanghai）
- 性质：**主机侧纯文本审计，未 apply、未构建、未上机、未接触设备。** 本轮硬约束：对克隆树 `research/` 只用 `muse.read` 纯文本逐级列目录/读文件，未用 exec 触碰 `research/`（无 git/grep/find/cat/构建/复制/apply）。因此「全树不存在 X」类命题本轮无法以全树搜索证明，凡涉及者如实标 `未知` 并给出关闭方式，不以抽查冒充全查。
- 审计对象：[SEC_ARG0_PIPELINE.md](SEC_ARG0_PIPELINE.md) §2.3 门禁表 A1–A6（方案 A：入口首指令 `mov x19, x0`，跳 `SecEntry` 前 `mov x0, x19` + `ldr x1, =SecEntry; blr x1`）；前置依据 [PATCH_0008_ALIGNMENT.md](PATCH_0008_ALIGNMENT.md)。
- 证据分级：`本地文本实查`（本轮逐文件读到的原文）/ `源码依据`（由原文推导）/ `未知`。下文路径均相对 `research/Mu-Silicium-build/`，除非另注。

## 0. 结论先行

| # | 审计项 | 判定 | 一句话依据 |
|---|---|---|---|
| A1 | `PlatformAssemblyInitialize` 是否写 x19 不恢复 | **PASS**（onyx/Bonito 实现） | 实现体只有 `ret`，逐指令无 x19 |
| A2 | `EL1_OR_EL2` 宏及 EL 切换路径寄存器使用 | **PASS** | 宏只写传入的 SAFE_XREG（此处 x0），无 `eret`、无新上下文 |
| A3 | 保存点到恢复点全部代码无 x19 写入；恢复点 x1 非活跃 | **PASS** | 全路径寄存器枚举仅 x0–x3/sp/x29/x30（见 §3 表）；x1 在 `add x2, x0, x1` 后死亡 |
| A4 | 入口约定：x19 是否承载调用方入参 | **未知**（onyx 链 PASS，共享平台未全查） | BootShim 只用 x1–x6、不写 x19；但其他共享 SEC 机型的入口约定本轮无全树搜索手段，未证 |
| A5 | `SecEntry` 其他调用方/声明 | **PASS**（SEC 模块范围） | `Sec.inf` 枚举的全部源文件中仅入口汇编引用 `SecEntry`；`Sec.h` 无其声明，无旧原型残留问题 |
| A6 | 次核进入路径 | **PASS**（x19 语义） | 入口无次核分流；x19 为 per-core 寄存器，各核各自保存各自 x0，语义无害（次核是否实际进入 `未知`，且那是上游既有栈竞态、与 x19 无关） |

**总判定：方案 A（x19）对 onyx 可落位，不须改方案 B。** A1/A2/A3/A5/A6 在 onyx 构建实际链接的代码路径上全部 PASS，A4 在 onyx 入口链（ABL→BootShim→SEC）上 PASS。唯一未关闭项是 A4 的共享范围：若把改动作为共享 `SiliciumPkg/Sec` 代码对外/上游提交、或声称「其他机型无害已证」，须先补一次全树文本审计（各平台 `PlatformSecLib` 实现 + 入口约定文档），在补完前该声称状态为 `未知待补`。方案 B（固定内存槽）对其他机型的风险（XIP 只读 fault、重定位、cache 时序、多核竞态，见管线设计 §2.2）显著大于 A4 残余风险，故不因 A4 共享范围未全查而改选 B。

## 1. 源码定位（逐级目录确认，`本地文本实查`）

SEC 入口源码位于 `Silicon/Silicium/SiliciumPkg/Sec/`，目录内容仅：

```text
Sec/
  AArch64/ArchSec.c
  AArch64/Exception.S
  AArch64/Helper.S
  AArch64/ModuleEntryPoint.S
  Sec.c
  Sec.h
  Sec.inf
```

- `Sec.inf`：`[Sources] Sec.c`；`[Sources.AArch64]` 为 `ArchSec.c / Exception.S / Helper.S / ModuleEntryPoint.S`；`[LibraryClasses]` 含 `ArmLib`、`PlatformSecLib` 等。此枚举是 A5「模块范围」的边界依据。
- 入口汇编 `AArch64/ModuleEntryPoint.S` 全文要点（原文逐行）：

```asm
#include <AsmMacroLib.h>
#include <Library/ArmLib.h>
ASM_FUNC (_ModuleEntryPoint)
  bl    ASM_PFX (PlatformAssemblyInitialize)
  EL1_OR_EL2 (x0)
1:mrs   x0, sctlr_el1
  orr   x0, x0, #CTRL_SPAN_BIT
  msr   sctlr_el1, x0
2:nop
  bl    ASM_PFX (ArmEnableVFP)
  EL1_OR_EL2 (x0)
1:bl    ASM_PFX (SetupExceptionLevel1)
  b     ASM_PFX (MainEntryPoint)
2:bl    ASM_PFX (SetupExceptionLevel2)
  b     ASM_PFX (MainEntryPoint)
ASM_PFX (MainEntryPoint):
  MOV64 (x0, FixedPcdGet64 (PcdCPUCoresStackBase))
  MOV32 (x1, FixedPcdGet32 (PcdCPUCorePrimaryStackSize))
  add   x2, x0, x1
  mov   sp, x2
  mov   x3, xzr
0:stp   x3, x3, [x0], #16
  cmp   x0, x2
  b.lt  0b
  ldr   x0, =ASM_PFX (SecEntry)
  mov   x29, xzr
  blr   x0
  b     .
```

注：`ASM_FUNC` 宏（见 §2）展开含 `AARCH64_BTI(c)`，故拟新增的 `mov x19, x0` 实际位置为 BTI 指令之后、`bl PlatformAssemblyInitialize` 之前，仍先于一切 x0 覆写，满足「首指令保存」的实质要求（`源码依据`）。

- `Sec.c`：`SecMain (VOID)` 为 `STATIC`，`SecEntry (VOID)` 非静态、函数尾调用 `SecMain ();`；顺序 `PlatformInitialize()` →（`#ifndef MDEPKG_NDEBUG`）`SerialPortInitialize()`+版本打印+DebugAgent → `InitializeMemory()` → `BuildCpuHob` → …，与 0008 对齐 §2.3 记录一致（`本地文本实查`）。
- `Sec.h` 全文仅声明 `SecVectorTable`、`SecCommonExceptionEntry`、`MemoryPeim`、`PlatformPeim`、`ProcessLibraryConstructorList`，**无 `SecEntry`/`SecMain` 声明**（`本地文本实查`）。
- onyx 链接的 `PlatformSecLib` 实现定位链（逐级文本确认）：`Platforms/Xiaomi/onyxPkg/onyx.dsc` 含 `!include BonitoPkg/BonitoPkg.dsc.inc`；`Silicon/Qualcomm/BonitoPkg/BonitoPkg.dsc.inc` 的 `[LibraryClasses]` 含 `PlatformSecLib|BonitoPkg/Library/PlatformSecLib/PlatformSecLib.inf`（且 PCD 标明 SM8735，与 onyx 一致）；该 `.inf` 的 `[Sources.AArch64]` 为 `AArch64/PlatformHelper.S`、`[Sources]` 为 `PlatformSec.c`（仅 `PlatformInitialize`，做 SMMU detach，与汇编入口无关）。
- `EL1_OR_EL2` 宏定义定位：入口文件 `#include <AsmMacroLib.h>`，实查定义在 `Mu_Basecore/MdePkg/Include/AArch64/AsmMacroLib.h`（`Mu_Basecore/ArmPkg/Include/Library/` 下无 `ArmLib.h`/`AsmMacroLib.h`，`Library/ArmLib.h` 位于 `Mu_Basecore/MdePkg/Include/Library/ArmLib.h`；宏本体在 AsmMacroLib.h，见 §2）。

## 2. A2：`EL1_OR_EL2` 宏与 EL 切换路径 —— PASS

`Mu_Basecore/MdePkg/Include/AArch64/AsmMacroLib.h` 原文：

```c
// CurrentEL : 0xC = EL3; 8 = EL2; 4 = EL1
// This only selects between EL1 and EL2, else we die.
// Provide the Macro with a safe temp xreg to use.
#define EL1_OR_EL2(SAFE_XREG)        \
        mrs    SAFE_XREG, CurrentEL ;\
        cmp    SAFE_XREG, #0x8      ;\
        b.gt   .                    ;\
        b.eq   2f                   ;\
        cbnz   SAFE_XREG, 1f        ;\
        b      .                    ;// We should never get here
```

判定（`本地文本实查` + `源码依据`）：

- 宏只写调用方传入的 `SAFE_XREG`；入口两处均传 `x0`（`EL1_OR_EL2 (x0)`），故只覆写 x0，不触 x19。
- 无 `eret`、无异常等级实际切换、无新上下文：它只是读 `CurrentEL` 后分支到调用点预置的数字标签 `1:`（EL1）/`2:`（EL2），EL3 或异常值原地死循环（`b .`）。x19 在分支前后是同一上下文的同一寄存器。
- EL 分支落点代码亦已实查：第一处落点为 `mrs/orr/msr x0, sctlr_el1` 与 `nop`；第二处落点为 `bl SetupExceptionLevel1/2`（见 §3），均不写 x19。
- 同文件 `MOV64/MOV32` 宏只写目标寄存器（`movz/movk Reg, …`），入口以 x0/x1 为目标，不触 x19。

## 3. A1 + A3：保存点到恢复点全路径寄存器枚举 —— PASS

拟保存点（`_ModuleEntryPoint` 首部）到拟恢复点（`MainEntryPoint` 的 `ldr x0, =SecEntry` 之前）之间，全部直达代码与被调用函数逐项实查如下：

| 段 | 位置 | 寄存器写入（实查原文） | 写 x19？ |
|---|---|---|---|
| `bl PlatformAssemblyInitialize` | `Silicon/Qualcomm/BonitoPkg/Library/PlatformSecLib/AArch64/PlatformHelper.S` 全文：`ASM_FUNC (PlatformAssemblyInitialize)` / `// Nothing to do Here.` / `ret` | 无（仅 `ret` 读 x30） | 否 |
| `EL1_OR_EL2 (x0)` + SPAN 段 | `ModuleEntryPoint.S` | x0 | 否 |
| `bl ArmEnableVFP` | `Mu_Basecore/MdePkg/Library/ArmLib/AArch64/AArch64Support.S` 的 `ArmEnableVFP`：`mrs/orr/msr x0, cpacr_el1`、`mov x1, #AARCH64_CPTR_TFP`、`EL1_OR_EL2(x2)`、EL2 路径 `mrs x0, cptr_el2; bic x0, x0, x1; msr cptr_el2, x0; ret` | x0、x1、x2 | 否 |
| `EL1_OR_EL2 (x0)` + `bl SetupExceptionLevel1` | `Sec/AArch64/Helper.S`：`mov x0, #CPACR_DEFAULT; b ArmWriteCpacr`；`ArmWriteCpacr`（`Mu_Basecore/MdePkg/Library/ArmLib/AArch64/ArmLibSupport.S`）：`msr cpacr_el1, x0; ret` | x0 | 否 |
| `bl SetupExceptionLevel2`（EL2 路径） | `Helper.S`：`msr sctlr_el2, xzr; mrs/orr x0, hcr_el2; msr hcr_el2, x0; tst x0, #ARM_HCR_E2H; b.ne SetupExceptionLevel1; mov x0, #AARCH64_CPTR_DEFAULT; msr cptr_el2, x0; ret` | x0 | 否 |
| `MainEntryPoint` 设栈/清栈 | `ModuleEntryPoint.S`：`MOV64(x0,…)`、`MOV32(x1,…)`、`add x2, x0, x1`、`mov sp, x2`、`mov x3, xzr`、清栈循环 `stp x3, x3, [x0], #16; cmp x0, x2; b.lt 0b` | x0、x1、x2、x3、sp | 否 |
| 跳转段（拟改） | 现：`ldr x0, =SecEntry; mov x29, xzr; blr x0`；拟：`mov x0, x19; ldr x1, =SecEntry; mov x29, xzr; blr x1` | x0、x29（拟另加 x1） | 否（只读 x19） |

判定：

- **A1 PASS**：onyx 实际链接的 `PlatformAssemblyInitialize` 是手写汇编但函数体只有 `ret`，逐指令核对无 x19 写入、无需保存/恢复。声明在 `Silicon/Silicium/SiliciumPkg/Include/Library/PlatformSecLib.h`：`VOID PlatformAssemblyInitialize ();`，无参数——不存在经 x19 传参给它的约定（同时支撑 A4 的 onyx 侧）。
- **A3 PASS**：全路径写入寄存器集合 = {x0, x1, x2, x3, sp, x29}，外加 `bl` 隐式写 x30；无 x19 写入，含 EL1/EL2 两条条件分支与 `SetupExceptionLevel2→SetupExceptionLevel1` 的尾跳。无次核专用分支（见 A6）。
- **恢复点 x1 非活跃 PASS**（`源码依据`）：x1 最后一次被读是 `add x2, x0, x1`（栈顶计算）；其后清栈循环只用 x0/x2/x3，`sp` 已由 x2 设定。拟改的 `ldr x1, =SecEntry` 位于清栈循环之后，覆写 x1 不影响任何活跃值。
- 残余未知（不属 A1–A6 判据、记录备查）：保存—恢复窗口内异常向量表尚未安装（`SecEntry` 内才 `ArmWriteVBar`，`Sec.c` 实查），若窗口内发生同步异常/中断，落点为调用方（ABL）向量，其寄存器行为 `未知`；上游既有代码在同一窗口同样无向量保护，方案 A 未新增此类暴露面之外的风险，但 x19 值的存活在该极端情形下无保证。

## 4. A4：入口约定 x19 是否承载入参 —— 未知（onyx 链 PASS）

onyx 入口链实查：

- `BootShim/BootShim.S`（本地补丁版）全文只用 x1–x6：`adr x1, _Payload`、`mov x4, x1`、`ldr x5, =FD_BASE`、`ldr x6, =FD_SIZE`、拷贝循环 `ldp x2, x3, [x4], #16; stp x2, x3, [x5], #16; subs x6, x6, #16`、`br x5`。**不读不写 x0，也不读不写 x19**（`本地文本实查`）。故 shim 既不销毁 ABL 的 x0，也不向 SEC 以 x19 传任何值；SEC 入口覆写 x19 不销毁 shim 语义。
- SEC 侧唯一在入口被调用的平台钩子 `PlatformAssemblyInitialize` 声明无参、实现为 `ret`（§3），不消费 x19。
- AAPCS64 下 x19 为 callee-saved、非传参通道（管线设计 §2.1 已述，属 ABI 依据）。

未关闭部分：共享 `SiliciumPkg/Sec` 的其他机型各自链接不同的 `PlatformSecLib` 实现、经各自的 shim/ABL 进入，其入口是否以 x19 传参、其 `PlatformAssemblyInitialize` 是否写 x19，本轮受硬约束（禁止 exec/grep 触碰 `research/`）无法全树核查，逐平台目录抽查不能证明全称命题。故 A4 共享范围判定为 `未知`，关闭方式：apply 作为共享改动前，在允许全树文本搜索的环境中核查全部 `PlatformSecLib` 实现与各平台入口约定；在此之前不得声称其他机型无害已证（与管线设计 §7 一致）。此未知不影响 onyx 本机构建落位。

## 5. A5：`SecEntry` 其他调用方/声明 —— PASS（SEC 模块范围）

- `Sec.inf` 枚举的模块全部源文件（§1）逐个实查：`ModuleEntryPoint.S` 以 `ldr x0, =ASM_PFX (SecEntry); blr x0` 为唯一引用点；`Sec.c` 为定义点（`VOID SecEntry (VOID)`，尾调用 `STATIC SecMain (VOID)`）；`ArchSec.c` 只定义 `SecCommonExceptionEntry`；`Helper.S` 只定义 `SetupExceptionLevel1/2`；`Exception.S` 只定义向量表并引用 `SecCommonExceptionEntry`。模块内无第二调用方（`本地文本实查`）。
- `Sec.h` 无 `SecEntry`/`SecMain` 声明（§1），故改签名不存在头文件旧原型残留；`SecMain` 为 `STATIC`，其签名修改的影响面限于 `Sec.c` 内部一处调用。
- 边界说明：`SecEntry` 为非静态符号，理论上模块外代码可 extern 引用；本轮无法全树搜索证明模块外零引用。但 SEC 为独立模块、其内部函数无对外头文件声明，模块外引用无正常链接路径（`源码依据`）。apply 前建议顺带做一次全树符号搜索复核（与 A4 关闭动作合并），预期无命中；若有命中，须按管线设计 §3 一并改或显式传 0 并记录。

## 6. A6：次核进入路径 —— PASS（x19 语义）

- `ModuleEntryPoint.S` 全文无 MPIDR 读取、无主/次核判定、无次核停泊（wfe/自旋）分支：任何进入 `_ModuleEntryPoint` 的核都走同一路径——设同一 `PcdCPUCoresStackBase` 栈、清同一栈区、`blr SecEntry` 进 `SecMain`（`本地文本实查`）。即上游设计隐含前提是只有 boot core 进入 SEC，次核由 ABL/PSCI 侧停泊、不进此入口；次核实际是否进入本机 SEC 为 `未知`（无真机证据）。
- 就 x19 语义而言判据第二分句成立：x19 是 per-core 寄存器，拟新增的 `mov x19, x0` 每核各自保存各自入口 x0、恢复时各自取回，不存在固定内存槽式跨核踩踏（`源码依据`）。即使次核误入，x19 保存/恢复本身不新增危害；误入的既有危害是同栈竞态与重复 `SecMain`，为上游现状、与方案 A 无关，亦非方案 B 能解决（B 的共享槽反而更差）。
- 故 A6 PASS；「次核不进 SEC」这一上游前提本身仍属探针期观察项，不构成本门禁卡点。

## 7. 落位形态复核（与管线设计 §2.1 对照）

审计支持的落位形态（设计复述，非已 apply）：

```asm
ASM_FUNC (_ModuleEntryPoint)
  mov   x19, x0                          // 新增：先于一切 x0 覆写（BTI 之后）
  bl    ASM_PFX (PlatformAssemblyInitialize)
  ...                                    // 原路径不变（§3 枚举无 x19 写入）
  // MainEntryPoint 清栈循环之后：
  mov   x0, x19                          // 新增：恢复 Arg0
  ldr   x1, =ASM_PFX (SecEntry)          // 改：原 ldr x0（x1 此处已死亡，§3）
  mov   x29, xzr
  blr   x1                               // 改：原 blr x0
```

签名链 `SecEntry(UINT64 Arg0) → SecMain(UINT64 Arg0)` 的改动面：`Sec.c` 两处定义 + 一处内部调用，`Sec.h` 无声明需同步（§5）。其余管线事项（守卫落点、HOB、标记）不在本审计范围，见管线设计 §3–§6。

## 8. 卡点与待补

1. **A4 共享范围未知**（唯一未关闭门禁项）：全平台 `PlatformSecLib` 实现与入口 x19 约定未全查。影响：仅阻断「共享改动/其他机型无害已证」的声称，不阻断 onyx 落位。关闭：在允许全树搜索时核查全部实现 + A5 模块外符号复核，一并完成。
2. **异常窗口未知**（§3 残余项）：保存—恢复窗口内向量表未装，异常落点行为未知；上游既有暴露，探针期观察。
3. **真机未知不变**：x0 实际值、次核是否进入 SEC、ABL 是否以 x19 携带任何值（onyx 链文本上无消费方，但 ABL 本体不在树内）均无真机证据，待用户授权 RAM-only 探针三态区分（管线设计 §6）。本审计只证明「若 x0 在入口为 FDT 地址，方案 A 能原样把它送到 `SecEntry`」，不证明 x0 实际为何值。

> 结论重申：A1 PASS、A2 PASS、A3 PASS、A4 未知（onyx 链 PASS / 共享未全查）、A5 PASS（模块范围）、A6 PASS（x19 语义）。**方案 A（x19）对 onyx 可落位，不须改方案 B**；作为共享 SEC 改动对外前须补 A4 全树审计，在此之前共享无害性为未知待补。全部为文本审计结论，未 apply、未构建、未上机。
