# ONYX-LINUX：SEC x0 捕获管线设计（Arg0 → 守卫 → 扩展 HOB）

- 日期：2026-12-24（Asia/Shanghai）
- 性质：**主机侧设计 + 补丁草案，未 apply、未构建、未上机。** 未接触设备，未运行克隆仓库任何代码，未改构建树。配套草案：`patches/0004-sec-arg0-pipeline.patch`、`patches/0005-sec-onyx-handoff-guard.patch`、`patches/SEC_ARG0_PATCH_NOTES.md`；静态检查日志：`artifacts/build-logs/sec-arg0-static-check.txt`。
- 前置依据：[PATCH_0008_ALIGNMENT.md](PATCH_0008_ALIGNMENT.md) 全文（下称「0008 对齐」）、`patches/README.md`（本地补丁 0001–0003，基线 Mu-Silicium HEAD `96d84def…`）、[DT_ACPI_PUBLICATION_DESIGN.md](DT_ACPI_PUBLICATION_DESIGN.md) §2（HOB 消费者形态）。
- 证据分级沿用 0008 对齐：`本地文本实查` / `源码依据` / `已验证（第三方）` / `未知`。本文新设计内容一律为**设计（UNVERIFIED）**，不构成真机证据。

## 0. 结论先行

1. **x0 丢失点在 SEC 入口汇编，不在 BootShim**（`本地文本实查`，0008 对齐 §2.3）：BootShim 不写 x0；上游 `AArch64/ModuleEntryPoint.S` 入口即 `bl PlatformAssemblyInitialize`，随后 `EL1_OR_EL2(x0)`、`mrs x0, sctlr_el1`、`MOV64(x0, PcdCPUCoresStackBase)`、`ldr x0, =SecEntry; blr x0` 多次覆写 x0。0008 的 `SecMain(Arg0)` 前像在上游不存在，Arg0 管线不在 UniXNU 27 片补丁系列内，必须自备——本文即该前置项的设计。
2. **捕获方案：首指令 `mov x19, x0`，跳 `SecEntry` 前 `mov x0, x19`**（callee-saved 寄存器方案为主选，固定内存槽为备选，取舍见 §2）。落位前必须完成 §2.3 的覆写审计门禁，审计不过则切换备选，不得带病落位。
3. **签名链**：`SecEntry(UINT64 Arg0)` → `SecMain(UINT64 Arg0)`，无条件改签名（不挂 `#ifdef`），守卫调用与 HOB 发布才挂 `ONYX_FDT_HANDOFF` 开关。其他机型仅多传一个被忽略的参数（§7）。
4. **调用点偏离 0008 原位**：守卫校验放在**串口初始化之后、`InitializeMemory()` 之前**；HOB 发布放在 `InitializeMemory()` 之后（HOB arena 建立后）、`BuildCpuHob` 之前。理由见 §4。
5. **HOB 自定 GUID + 64 B 扩展结构体**（§5），不抄 fork 的未知 GUID 值。DT 设计 §2.2 记有 UniXNU HOB GUID `DAEE82E6-…`，但 0008 对齐 §2.3 实查补丁文本未给出 GUID 值、且该 HOB 仅存裸 UINT64；本项目不依赖该值，自行定义并记录如下。
6. **拒绝但继续启动**，三态（守卫拒绝 / 未执行到 SEC / 标记丢失或守卫未编译）靠串口标记 + FD 静态预检区分（§6）。

## 1. 现状链（审计记录形态）

```text
ABL ──x0 = 运行时 FDT 地址（理论兼容 + 部分已验证（第三方），本机未知）──▶
BootShim（本地补丁版：只用 x1–x6，不写 x0，br x5 跳 FD）
  ──▶ ModuleEntryPoint.S：bl PlatformAssemblyInitialize
        → EL1_OR_EL2(x0) → mrs x0, sctlr_el1
        → MOV64(x0, PcdCPUCoresStackBase) 设栈
        → ldr x0, =SecEntry; blr x0        ← x0 在此之前已被多次覆写
  ──▶ SecEntry(VOID) → SecMain(VOID)
        → PlatformInitialize()
        → (DEBUG) SerialPortInitialize() + 版本打印
        → InitializeMemory()（HOB arena / MMU）
        → BuildCpuHob → PlatformPeim → DXE
```

上游无 `Arg0`、无 `mEntryArgHobGuid`、无 entry-arg HOB 发布点（`本地文本实查`）。守卫本体 `OnyxHandoff.c/h`（0008 H1/H2，整文件移植）与 `Sec.inf` 接线（H6/H7）不在本文重做范围，本文只设计其前置管线与接线落位；0005 草案只含接线 hunk，不含守卫本体（见补丁说明）。

## 2. x0 捕获：callee-saved 寄存器 vs 固定内存槽

### 2.1 方案 A（主选）：`mov x19, x0` 首指令保存

```asm
ModuleEntryPoint:            // 锚点形态据审计记录，非上游逐字文本
  mov   x19, x0              // ★ 新增：首指令，先于一切覆写
  bl    PlatformAssemblyInitialize
  EL1_OR_EL2 (x0)            // 覆写 x0，不影响 x19（须审计，§2.3）
  mrs   x0, sctlr_el1
  MOV64 (x0, PcdCPUCoresStackBase)   // 设栈（细节据审计记录概括）
  ...
  mov   x0, x19              // ★ 新增：恢复 Arg0
  ldr   x1, =SecEntry        // ★ 改：原 ldr x0, =SecEntry 会覆写刚恢复的 x0
  blr   x1                   // ★ 改：原 blr x0
```

优点：

- **零内存依赖**：MMU/cache/栈均未建立时即可用；不涉及 FD 是否可写、cache 一致性、地址重定位。
- **每核天然隔离**：寄存器是 per-core 状态，多核同时进入入口也不会互相踩（固定槽有此竞态，见方案 B）。
- x19–x28 为 AAPCS64 callee-saved：任何合规的 C 函数（含 `PlatformAssemblyInitialize` 若为 C 实现）必须保存/恢复，`bl` 调用后 x19 不变是 ABI 保证而非巧合。

风险（均须落位前审计，§2.3）：

- `PlatformAssemblyInitialize` 若为手写汇编且不守 AAPCS，可能把 x19 当 scratch 覆写。
- `EL1_OR_EL2` 宏及 EL 切换路径（异常等级切换、可能的 `eret`、向量表安装）内部可能使用 x19 或其他 callee-saved 寄存器；审计记录只确认其覆写 x0，内部寄存器使用`未知`。
- 入口调用方（ABL/BootShim 链）是否在 x19 里放了 `PlatformAssemblyInitialize` 期望的入参——AAPCS 下 callee-saved 寄存器不是传参通道，理论上不应有此依赖，但共享 SEC 路径的其他机型入口约定`未知`，覆写 x19 即销毁该值。
- 恢复点改用 x1 载入 `SecEntry` 地址：须确认该点 x1 非活跃值（如栈大小/核号暂存）。BootShim 链中 x1 已被 shim 使用、不承载 ABL 语义（`本地文本实查`：shim 用 x1–x6），但 SEC 内部 x1 活跃性`未知`。

### 2.2 方案 B（备选）：固定内存槽

```asm
ModuleEntryPoint:
  adrp  x1, gOnyxSecEntryArg0        // SEC .data/.bss 内的 UINT64 槽（示意）
  str   x0, [x1, :lo12:gOnyxSecEntryArg0]
  bl    PlatformAssemblyInitialize
  ...
  adrp  x1, gOnyxSecEntryArg0
  ldr   x0, [x1, :lo12:gOnyxSecEntryArg0]
  ldr   x1, =SecEntry
  blr   x1
```

优点：不依赖任何被调用代码的寄存器纪律；槽值在 C 侧也可读（`extern UINT64 gOnyxSecEntryArg0`），便于诊断。

风险（故列为备选）：

- **可写性**：onyx 的 FD 在 RAM（`0xA7100000+0x300000`，BsData），可写；但共享 SEC 的其他机型若 XIP 执行于只读 flash，`str` 可能 fault 或静默无效——直接破坏其他机型启动，违背 §7 无害性要求。方案 A 无此问题。
- **重定位**：`adrp/add` 为 PC 相对、不需重定位表，前提是链接器把槽与入口放在同一镜像且汇编器解析符号；SEC PE/COFF 重定位是否已应用`未知`，绝对地址载入（`ldr x1, =gOnyxSecEntryArg0`）在重定位未应用时指向错误地址。方案 A 不涉及。
- **cache/MMU 时序**：保存发生在 MMU/cache 配置之前、恢复在其后，同一物理槽经不同 cache 属性访问可能读到旧值（须 cache 维护或确认属性一致）；方案 A 无此问题。
- **多核竞态**：多核同入时共写一槽，后写者覆盖；若只有 boot core 进 SEC 则无碍，但此前提`未知`。
- 占用 x1 作地址暂存：首指令即覆写 x1，ABL 的 x1（arm64 启动协议下通常为 0）在本链已被 BootShim 使用、无语义，但其他机型入口约定`未知`。

### 2.3 决策与审计门禁

**主选方案 A（x19）**，理由：零内存依赖、per-core、无可写性/重定位/cache 时序问题，对其他机型最无害。落位（未来 apply 时）前必须逐项文本审计，任一不过则改选方案 B 并重新评审 §7：

| # | 审计项 | 通过判据 |
|---|---|---|
| A1 | `PlatformAssemblyInitialize` 实现（C 或汇编）是否写 x19 且不恢复 | C 实现或汇编显式保存/恢复 x19；手写汇编逐指令核对 |
| A2 | `EL1_OR_EL2` 宏展开及 EL 切换路径的全部寄存器使用 | 不写 x19（或写前保存、返回前恢复）；无 `eret` 到不带 x19 的新上下文 |
| A3 | 保存点到恢复点之间全部代码（含宏展开、条件分支、次核路径） | 无 x19 写入；恢复点 x1 非活跃值 |
| A4 | 入口约定：x19 是否承载调用方入参 | 无任何平台/文档表明 x19 为入参通道 |
| A5 | `SecEntry` 的其他调用方/声明 | 仅汇编入口一处调用；`Sec.h` 声明同步改签名，无旧原型残留 |
| A6 | 次核进入路径 | 次核不进 `SecMain`，或进入时 x19 语义无害（各自保存各自 x0） |

注：本轮红线为不运行克隆代码、只新增设计与草案，上述审计**未执行**，列为 apply 前门禁（§9 未决未知 U1–U3）。

## 3. 签名链 SecEntry(UINT64) → SecMain(Arg0)

```c
// Sec.c（设计形态，UNVERIFIED）
VOID
SecMain (
  IN UINT64  Arg0
  )
{
  ...
}

VOID
SecEntry (
  IN UINT64  Arg0
  )
{
  SecMain (Arg0);
}
```

- 签名无条件修改（不挂 `ONYX_FDT_HANDOFF`）：管线是通用机制，守卫是 onyx 专属消费者。开关关闭时 `SecMain` 内 `(VOID)Arg0;` 消未用警告，行为与上游等价（§7）。
- `Sec.h` 若声明 `SecEntry`/`SecMain` 须同步；审计门禁 A5 核对无其他调用方以旧原型调用（旧调用方传的 x0 将是垃圾值——若存在，须一并改或显式传 0 并记录）。
- Arg0 语义在管线层只是「入口 x0 原值」，不预设为 FDT 地址：是否为有效 FDT 由守卫判定（所有权先于解引用，0008 H1 语义不变）。x0=0、x0 非对齐、x0 不在保留区均为合法管线输出、守卫拒绝输入。

## 4. 调用点位置与偏离 0008 原位的理由

0008 H4 把 `OnyxValidateFdtHandoff(Arg0, &mHandoff)` 放在 `SecMain` 入口、`PlatformInitialize()` **之前**。本设计偏离为：

```c
SecMain (Arg0)
{
  PlatformInitialize ();
  SerialPortInitialize ();            // 上游 DEBUG 段内；见下方注意
  // 版本打印（上游）
#ifdef ONYX_FDT_HANDOFF
  OnyxSecMarkerCaptured (Arg0);       // 标记 M1（§6），串口已就绪
  mGuardStatus = OnyxValidateFdtHandoff (Arg0, &mHandoff);
  OnyxSecMarkerVerdict (mGuardStatus, &mHandoff);   // 标记 M2/M3
#endif
  InitializeMemory ();                // HOB arena / MMU
#ifdef ONYX_FDT_HANDOFF
  OnyxPublishHandoffHob (Arg0, mGuardStatus, &mHandoff);  // 标记 M4/M5
#endif
  BuildCpuHob (...);                  // 上游
  ...
}
```

偏离理由（承 0008 对齐 §2.3.3）：

1. **标记可见性**：上游串口在 `PlatformInitialize()` 之后才初始化。照搬 0008 原位，守卫的 `ONYX:` DEBUG 标记在串口就绪前发出而丢失，恰好废掉验收抓手与三态区分（§6）；fork 的 `PlatformInitialize` 是否已含串口初始化`未知`，不能假设。
2. **仍满足守卫本意**：0008 补丁头要求校验「先于 HOB arena」——本落点在 `InitializeMemory()` 之前，HOB arena/分配器尚未建立，守卫只读静态 `MemoryMapLib` 表与 FDT 内存、不分配，满足原意。HOB 发布必须等 arena 建立，故校验与发布拆为两点、结果暂存静态 `mHandoff`/`mGuardStatus`。
3. **平台初始化先行**：`PlatformInitialize()` 可能完成时钟/电源域/串口前置配置，守卫读 FDT 所在 DRAM 的可达性更可预期；但其是否改动 x0 指向内存或内存映射`未知`（U4）。
4. 注意：上游 `SerialPortInitialize()` 在 DEBUG 段内（审计记录形态）。RELEASE 构建若整段编译掉，标记全失。故设计要求：`ONYX_FDT_HANDOFF` 开启时，串口初始化与标记输出**不受 DEBUG 条件控制**（0005 草案以 `#if defined (ONYX_FDT_HANDOFF)` 保证调用点存在；`SerialPortInitialize` 本体是否需移出 DEBUG 段，落位时按上游实际形态决定并记录）。标记输出走 `SerialPortWrite` 直写而非 `DEBUG()` 宏，避免 RELEASE 下 `DEBUG` 字符串被消除、FD 标记验收失效（§8）。

代价/风险：校验时点后移意味着 `PlatformInitialize()` 若踩踏 FDT/initrd 区，守卫看到的是踩踏后状态（拒绝或误放均可能）；原位校验同样防不住其后的踩踏（守卫只校验不保留，0008 对齐 §2.1）。所有权保留是批次 4 未解项，不因本落点改变。

## 5. HOB：自定 GUID 与扩展结构

### 5.1 GUID（本项目自定，2026-12-24）

以 UUIDv5（NAMESPACE_URL）由下列名字串确定性生成，可复算：

| 用途 | 名字串 | GUID | 状态 |
|---|---|---|---|
| 扩展 HOB（主发布） | `onyx-linux/onyx-fdt-handoff-hob/v1` | `ff0fe7a7-c766-4676-8a80-9b120b2c0316` | **发布此一份** |
| 裸 entry-arg HOB（保留） | `onyx-linux/sec-entry-arg-hob/v1` | `FC54B21A-AD9D-50AC-A680-D9BBD959EE26` | 仅保留定义，**默认不发布** |

EDK2 初始化式（扩展 HOB）：

```c
STATIC CONST EFI_GUID  mOnyxFdtHandoffHobGuid = {
  0xff0fe7a7, 0xc766, 0x4676,
  { 0xA2, 0xD7, 0xB8, 0xD8, 0x36, 0x24, 0x89, 0x28 }
};
```

取舍：只发布扩展 HOB 一份，避免裸 UINT64 与扩展结构双份真相不一致；裸 entry-arg GUID 保留给未来确需与「只认 UINT64 的消费者」对接时启用，启用须另行决策并同步消费者。消费者（DT 设计 §2.3 的 loader）读扩展 HOB 并校验 `Version/Size/ResultCode`，与 DT 设计「HOB 含 FDT 地址/大小、initrd 范围、校验结果码」的要求一致。

### 5.2 扩展结构（64 B，8 B 对齐）

```c
// 设计形态，UNVERIFIED。消费者须先校验 Version 与 Size 再读其余字段。
#define ONYX_FDT_HANDOFF_HOB_VERSION  1
#define ONYX_FDT_HANDOFF_FLAG_INITRD_PRESENT      0x00000001
#define ONYX_FDT_HANDOFF_FLAG_INITRD_END_ROUNDED  0x00000002  // end 经 512 B 向上取整
#define ONYX_FDT_HANDOFF_FLAG_FDT_IN_KERNEL       0x00000004  // 命中 Kernel 保留区
#define ONYX_FDT_HANDOFF_FLAG_FDT_IN_XBL_DT       0x00000008  // 命中 XBL_DT 保留区

typedef enum {
  OnyxHandoffAccepted = 0,
  OnyxHandoffRejectedArg0Invalid,     // x0=0 / 非 8 B 对齐
  OnyxHandoffRejectedNotOwned,        // 不在 Kernel/XBL_DT 保留区（未解引用）
  OnyxHandoffRejectedFdtInvalid,      // header / totalsize / fdt_check_full 失败
  OnyxHandoffRejectedInitrdMissing,   // /chosen 无 initrd 范围（fail-closed 核心）
  OnyxHandoffRejectedRangeInvalid,    // 跨区 / 重叠 / 溢出 / 取整后出区
  OnyxHandoffRejectedOther
} ONYX_HANDOFF_RESULT_CODE;

typedef struct {
  UINT32  Version;            // = 1
  UINT32  Size;               // = sizeof (ONYX_FDT_HANDOFF_HOB) = 64
  UINT64  EntryArg0;          // 入口 x0 原值（拒绝时亦保留，供诊断）
  UINT64  FdtAddress;         // 接受时 = EntryArg0；拒绝时 = 0（防误用）
  UINT64  FdtSize;            // 接受时 = FDT totalsize；拒绝时 = 0
  UINT64  InitrdStart;        // 接受时有效；拒绝时 = 0
  UINT64  InitrdEndRaw;      // /chosen 原值（end 语义以守卫实现为准）
  UINT64  InitrdEndRounded512;// 512 B 向上取整后（守卫校验过的界）
  UINT32  ResultCode;         // ONYX_HANDOFF_RESULT_CODE
  UINT32  Flags;              // ONYX_FDT_HANDOFF_FLAG_*
} ONYX_FDT_HANDOFF_HOB;       // 合计 64 B
```

设计要点：

- **拒绝时亦发布**（偏离 0008 H5 的「valid 才发布」）：DT 设计 §2.3 的 loader 已按「HOB 存在但 `Status != ACCEPTED` 则不发布 DT」设计；始终发布使 DXE 侧能区分「守卫拒绝」与「守卫未编译/SEC 未执行」（HOB 缺席），是三态区分在 DXE 侧的延伸（§6）。防误用靠：拒绝时 `FdtAddress/FdtSize/Initrd*` 全部清零、仅 `EntryArg0` 保留，消费者契约强制先查 `ResultCode == OnyxHandoffAccepted`（fail-closed）。
- `ResultCode` 为枚举而非裸 `EFI_STATUS`：跨阶段语义稳定；串口标记同时打印守卫返回的 `EFI_STATUS`（`%r`）供细查，枚举与 EFI 状态的映射在落位时与守卫实现对齐记录（守卫拒绝路径含 `EFI_SECURITY_VIOLATION`/`EFI_NOT_FOUND` 等，见 0008 对齐 §2.1）。
- 结构只记录、不保留：发布 HOB 不解决 FDT/initrd 后续被分配器踩踏（批次 4 所有权未解项，DT 设计 §3）。
- 版本演进：字段只追加、`Version` 递增；消费者遇未知 `Version` 或 `Size < 64` 必须 fail-closed。

## 6. 拒绝继续启动与三态区分

语义保留 0008 H5：守卫拒绝**不停机**，SEC 继续走 `InitializeMemory → BuildCpuHob → PlatformPeim → DXE`，仅 HOB 记拒绝结果、DXE 消费者不发布 DT（fail-closed 在消费者侧）。本项目无 UniXNU 菜单兜底，拒绝后 DXE 将跑到无 payload 状态——故可观测性全靠标记与 HOB。

标记（`SerialPortWrite` 直写，`ONYX_FDT_HANDOFF` 编译时才存在；字符串须与 0005 草案逐字一致，静态检查核对）：

| 标记 | 字符串（前缀定版） | 发出点 |
|---|---|---|
| M1 捕获 | `ONYX-SEC-ARG0: captured arg0=0x...` | 串口就绪后、校验前 |
| M2 接受 | `ONYX: handoff accepted; FDT ...` | 校验返回成功 |
| M3 拒绝 | `ONYX: handoff rejected; FDT HOB not trusted` | 校验返回失败（含状态码） |
| M4 发布 | `ONYX-SEC-ARG0: handoff HOB published result=...` | `BuildGuidDataHob` 成功 |
| M5 发布失败 | `ONYX-SEC-ARG0: handoff HOB publish FAILED` | `BuildGuidDataHob` 返回 NULL |

注：M3 相对 0008 原串 `ONYX: handoff rejected; UniXNURamDiskDxe will not be started` 改名（本项目无该驱动），即 0008 对齐 §5 所述「本项目改名后的等价串」；M2 保留 0008 接受串前缀。

三态判读（探针时，须先完成 §8 的 FD 静态预检）：

| 观测 | 判读 | 区分依据 |
|---|---|---|
| M1 + M3（+M4 result≠0） | **守卫拒绝**，SEC 已执行、管线通 | M1 的 arg0 值再分：arg0=0 → ABL/shim 未传或管线丢值；arg0 非零 → 守卫语义拒绝（看 M3 状态码） |
| 无任何串口输出（版本打印亦无） | **未执行到 SEC 串口点**（或串口本身不通） | 与守卫无关，先查打包/shim/串口通道；不得判为守卫拒绝 |
| 版本打印有、M1 无 | **标记丢失或守卫未编译或调用点未达** | FD 预检已证明标记串在 FD 内且构建日志含 `-DONYX_FDT_HANDOFF=1` 时，排除「未编译」，判为调用点未达/标记通路问题；预检未做则三者不可分——故预检为探针前置门禁 |
| M1+M2 但无 M4 / 有 M5 | 校验接受但 HOB 发布失败（第四态） | DXE 侧 HOB 缺席；查 HOB arena 余量 |
| M1+M2+M4 result=0，DXE 无 DT | SEC 侧成立，问题在 DXE 消费者 | 查 loader 二次校验/排序（DT 设计 §5） |

## 7. 其他机型无害性

共享路径改动只有两处：`ModuleEntryPoint.S` 的 x19 保存/恢复 + x1 载入跳转目标、`SecEntry/SecMain` 签名。守卫、标记、HOB 全部挂 `ONYX_FDT_HANDOFF`，仅 onyx DSC 传 `-DONYX_FDT_HANDOFF=1`（0009 耦合行，0005 草案含此接线）。

- 开关关闭的机型：x0 被保存、恢复、传入 `SecMain` 后被 `(VOID)Arg0` 忽略；无内存写、无 HOB、无标记、无新库依赖。行为差异仅寄存器层面（x19 被覆写、跳转目标改经 x1）。
- 残余风险即 §2.3 门禁 A1–A4、A6：若某机型 `PlatformAssemblyInitialize`/EL 路径依赖 x19 入参或覆写 x19，管线会破坏其启动——审计覆盖共享代码路径后此风险才可关闭；审计未做前不得声称无害已证。
- `Sec.inf` 无条件加入 `OnyxHandoff.c` 的问题（0008 对齐 §2.2：开关关闭仍编译守卫本体、FD 含 `ONYX:` 串）本设计不沿用默认：0005 草案在说明中要求落位时二选一并记录——(a) 源文件亦纳入开关（DSC/INF 条件源，形态落位时定），或 (b) 接受现状但验收改查 M3/M1 调用点独有串（§8 已按此设计）。推荐 (a)，未决（U6）。

## 8. 验收判据映射（PATCH_0008 §5）

| 0008 对齐 §5 判据 | 本设计对应 | 方法 / 预期 |
|---|---|---|
| 镜像静态约束不回退 | 不变 | `accept-onyx-image.py`（`--shim-size 112`、`--fd`、`--require-dtb`）`ACCEPT_STATIC_ONLY`，新 FD 哈希记录 |
| 开关未漏传（防静默失效） | M1/M3 为调用点独有串（守卫本体不含 M1） | 构建日志 SEC 编译命令含 `-DONYX_FDT_HANDOFF=1`；**且** FD 含 `ONYX: handoff rejected; FDT HOB not trusted` 与 `ONYX-SEC-ARG0: captured`——仅查 `ONYX:` 前缀不够（§2.2 无条件编译问题）；缺一 REJECT 该 FD |
| 本体在 FD 内 | M2 接受串 + 守卫各拒绝串 | FD 字符串存在（标记走 `SerialPortWrite`，RELEASE 不消除） |
| DSC/INF 接线 | 0005 草案三处接线 | 文本核对 onyx.dsc 开关行、Sec.inf 两行、FdtLib/MemoryMapLib 映射生效（构建日志链接行；FdtLib 经共享 `SiliciumPkg.dsc.inc:322`，include 链对 SEC 生效性须构建日志确认） |
| 守卫逻辑 | 不变（0010 host 测试） | 全过，含负例：无 initrd 拒绝、跨区拒绝、重叠拒绝、512 B 取整、不在保留区不解引用 |
| 管线顺序（新增，承 §4 批次 2 修订版第 1 步） | §2.1/§4 顺序 | 源码核对：`mov x19, x0` 为入口首指令且在首次 x0 覆写前；恢复在 `blr` 前；校验在串口后、`InitializeMemory` 前；发布在其后。本轮以补丁草案文本静态检查预演（日志见文首），落位后须对真实源码重做 |
| 无误带入 | 不变 | FD 模块清单无 UniXNU/AdvancedLog/OnyxBringupReport 等 0009 剔除项 |
| 真机行为 | §6 三态表 | **不在本批验收内**；x0 实际值、FDT/initrd 落区、标记可见性均`未知`，待用户授权探针 |

## 9. 未决未知

| # | 未知 | 影响 / 关闭方式 |
|---|---|---|
| U1 | `PlatformAssemblyInitialize` 是否覆写 x19 / 是否为 C 实现 | 方案 A 成立与否；落位前文本审计（门禁 A1） |
| U2 | `EL1_OR_EL2` 宏与 EL 切换路径的寄存器使用、是否有 `eret` 新上下文 | 同上（A2/A3） |
| U3 | 恢复点 x1 活跃性、次核进入路径、x19 入参约定 | 同上（A3/A4/A6） |
| U4 | `PlatformInitialize()` 是否改动 FDT/initrd 内存或映射、是否含串口初始化 | 调用点落位与标记可见性；源码审计 + 探针 |
| U5 | 上游 `SerialPortInitialize` 的 DEBUG 条件形态、RELEASE 标记通路 | §4 注意项；落位时按实际形态处理并记录 |
| U6 | `OnyxHandoff.c` 源文件是否纳入开关（§7 二选一） | 静默失效验收强度；落位决策 |
| U7 | 静态 `Kernel`/`XBL_DT` 区与本机 ABL 实际放置是否一致；x0 实际值；initrd 范围是否存在 | 守卫误杀/误放；RAM-only 探针三态区分（用户授权） |
| U8 | `ResultCode` 枚举与守卫 `EFI_STATUS` 的确切映射；守卫结果结构体字段与 §5.2 的对齐 | 落位时与 H1/H2 整文件移植一并核对 |
| U9 | DSC include 链使 FdtLib 映射对 SEC 模块生效与否 | 构建日志链接行确认（0008 对齐 §6.6） |
| U10 | 守卫三处已知缺陷（`DescribeHolder` 桩、未用 magic 宏、注释与取整实现不一致）修/留 | H1/H2 移植决策，本文不代决 |

> 结论：管线设计定版为「x19 首指令保存 → 签名链 → 串口后校验 → arena 后发布扩展 HOB（自定 GUID `ff0fe7a7-…`）→ 拒绝继续启动 + 三态标记」。全部为设计与草案，**未 apply、未构建、未上机**；apply 前须过 §2.3 审计门禁与 §8 静态验收，探针须用户单独授权。

## 10. 整合对齐（2026-12-24，Integration）

SEC 设计与 OnyxDtPublishDxe 骨架并行产出时曾各定一份 HOB GUID/结构；整合定版以已落码骨架为准：GUID `ff0fe7a7-c766-4676-8a80-9b120b2c0316`，结构 `ONYX_FDT_HANDOFF_HOB` 48 B（`edk2/OnyxDtPublishDxe/OnyxDtPublishDxe.h` 为唯一共享定义）。本文 §5 的 64 B 草案字段映射：EntryArg0→FdtAddr、InitrdEndRaw→InitrdEnd；InitrdEndRounded512/Flags 在 v1 不入 HOB（守卫内部计算、日志记录）。拒绝时发布 Status=REJECTED 的 HOB 仍成立，消费者 fail-closed。旧 GUID `ABD034F3-…` 作废，不得再用。
