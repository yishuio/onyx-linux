# ONYX-LINUX：SEC Arg0 管线补丁草案说明（0004 / 0005）

- 日期：2026-12-24（Asia/Shanghai）
- **声明：0004、0005 均为草案文本，未 apply、未构建、未上机，未运行克隆仓库任何代码，未改构建树。** 编号顺延本地补丁 0001–0003（见 [README.md](README.md)）；基线 Mu-Silicium HEAD `96d84def…`。
- 设计依据：[../docs/boot-chain/SEC_ARG0_PIPELINE.md](../docs/boot-chain/SEC_ARG0_PIPELINE.md)（下称「设计」）；现状依据：[../docs/boot-chain/PATCH_0008_ALIGNMENT.md](../docs/boot-chain/PATCH_0008_ALIGNMENT.md)（下称「0008 对齐」）。
- **不可机械 apply**：两片的上下文行均按审计记录的上游形态重构（非逐字上游文本），hunk 偏移/行数为示意，预期 `git apply` 不能干净落位。落位须手工对照真实构建树逐 hunk 安放，并先过设计 §2.3 审计门禁 A1–A6。静态文本检查日志：`../artifacts/build-logs/sec-arg0-static-check.txt`（只查草案文本顺序与标记，不证明可构建/可启动）。

## 总览

| # | 文件 | 目的 | 依赖 | 单独可构建 |
|---|---|---|---|---|
| 0004 | `0004-sec-arg0-pipeline.patch` | x0 捕获管线：入口首指令存 x19、跳 `SecEntry` 前恢复、签名链 `SecEntry(UINT64)→SecMain(Arg0)` | 无（通用机制） | 形态上可（签名自洽），但未构建验证 |
| 0005 | `0005-sec-onyx-handoff-guard.patch` | 守卫接线：调用点、标记、扩展 HOB 发布、`Sec.inf` 源/库、`onyx.dsc` 开关 | 0004 + 0008 H1/H2 整文件移植（`OnyxHandoff.c/h`，不在本草案内） | **否**（缺守卫本体与结果结构体定版） |

应用顺序（未来获批落位时）：0001–0003（既有）→ 0004 → H1/H2 整文件 → 0005 → 构建 + 设计 §8 静态验收。不得跳过 0004 直接落 0005（`Arg0` 无来源）。

## 0004-sec-arg0-pipeline.patch

- **目的**：修复上游 SEC 入口覆写 x0 导致 ABL 运行时 FDT 地址丢失（0008 对齐 §2.3）；为 0008 守卫补齐其隐含前置——该管线不在 UniXNU 27 片补丁系列内。
- **前像**（审计记录形态）：`ModuleEntryPoint.S` 入口即 `bl PlatformAssemblyInitialize`，随后 `EL1_OR_EL2(x0)`、`mrs x0, sctlr_el1`、`MOV64(x0, PcdCPUCoresStackBase)`、`ldr x0, =SecEntry; blr x0`；`Sec.c` 为 `SecMain(VOID)`/`SecEntry(VOID)`，无 `Arg0`。
- **改动**：① 入口首指令 `mov x19, x0`；② 跳转前 `mov x0, x19` + `ldr x1, =SecEntry; blr x1`（原 `ldr x0` 会覆写刚恢复的 x0）；③ `SecEntry/SecMain` 改 `UINT64 Arg0` 并透传，开关关闭时 `(VOID)Arg0`；④ `Sec.h` 声明同步（若存在）。
- **风险**：
  - `PlatformAssemblyInitialize`/EL 切换路径若覆写 x19 且不恢复，Arg0 静默变成垃圾值，守卫将拒绝（fail-closed，不误放，但功能失效）；若 x19 承载某机型入参，覆写可能破坏其启动。门禁 A1–A4 未过不得落位；不过则改设计 §2.2 固定槽备选并重新评审。
  - 恢复点改用 x1：x1 若在该点活跃（如栈/核号暂存），跳转或后续逻辑出错。门禁 A3 核对。
  - `SecEntry` 若有其他旧原型调用方，其传入 x0 为垃圾值。门禁 A5 核对。
  - 共享 SEC 路径：其他机型多传一个被忽略参数，寄存器层面差异见设计 §7；无害性在审计完成前为**未证**。
- **回滚**：手工落位的逆操作——删保存/恢复两处、跳转目标改回 x0、签名改回 `(VOID)`；或整树回退到落位前快照。回滚后回到「x0 丢失」上游状态，守卫接线（0005）必须先行回滚。

## 0005-sec-onyx-handoff-guard.patch

- **目的**：把 0008 守卫接进 SEC 并发布扩展 HOB，供 DXE 消费者（DT 发布 loader）fail-closed 读取；同时提供三态可观测标记（设计 §6）。
- **前像**（审计记录形态）：`Sec.c` 顺序 `PlatformInitialize()` → `SerialPortInitialize()`+版本打印 → `InitializeMemory()` → `BuildCpuHob`，无守卫调用、无 HOB 发布、`#include "Sec.h"` 约第 18 行；`Sec.inf` `[Sources]` 仅 `Sec.c`、`[LibraryClasses]` 有 `MemoryMapHelperLib` 无 `MemoryMapLib/FdtLib`；`onyx.dsc` 无 `[BuildOptions]`、无开关行。0008 的 H3/H4/H5 前像（`mEntryArgHobGuid`、`SecMain(Arg0)`、条件发布点）在上游全部不存在，故本片为重做接线而非移植 hunk；H6/H7 上下文与本地一致、可直接落位（0008 对齐 §1）。
- **改动**：① `Sec.c`：`#ifdef ONYX_FDT_HANDOFF` 内 include 守卫头、自定 GUID `ff0fe7a7-c766-4676-8a80-9b120b2c0316`、静态 `mHandoff/mGuardStatus`、`SerialPortWrite` 标记助手；串口后/`InitializeMemory` 前打 M1 并校验、打 M2/M3；`InitializeMemory` 后发布 64 B 扩展 HOB 并打 M4/M5；拒绝继续启动。② `Sec.inf`：加 `OnyxHandoff.c/h` 源与 `MemoryMapLib`、`FdtLib` 库。③ `onyx.dsc`：新增 `[BuildOptions.common.EDKII.SEC]` 传 `-DONYX_FDT_HANDOFF=1`（0009 耦合子集，不含 FILEALIGN/Brepro）。
- **与 0008 的偏离**（理由见设计 §4–§6）：调用点后移至串口就绪后；HOB 拒绝时亦发布（字段清零）且为扩展结构而非裸 UINT64；标记走 `SerialPortWrite` 非 `DEBUG()`；拒绝串改名（无 `UniXNURamDiskDxe`）；GUID 自定不抄 fork 未知值。
- **风险**：
  - **静默失效**：漏传 `-DONYX_FDT_HANDOFF=1` 不报错、只产出无调用点 FD。验收必须查构建日志编译行 + FD 内 M1/M3 调用点独有串（设计 §8），仅查 `ONYX:` 前缀不够——`Sec.inf` 无条件编译守卫本体时本体串仍在（0008 对齐 §2.2；源文件是否纳入开关未决 U6）。
  - 占位字段：`mHandoff.FdtAddress/FdtSize/Initrd*/Flags` 与 `OnyxHandoffResultCode()` 为草案占位，须与 H1/H2 移植后的 `OnyxHandoff.h` 对齐（未知 U8）；`ONYX_FDT_HANDOFF_HOB` 结构体定义应在该头文件定版，本片只引用。
  - 库依赖：标记助手需 `SerialPortLib`+`PrintLib`，`Sec.inf` 现有清单未核，落位时确认/补加；`FdtLib` 映射经共享 `SiliciumPkg.dsc.inc:322`，对 SEC 生效性须构建日志确认（U9）；`MemoryMapLib` 映射本地已有。
  - 串口初始化若在上游 DEBUG 段内，RELEASE 构建标记通路可能整段消失（U5）；落位时须保证开关开启时串口+标记不受 DEBUG 条件控制。
  - 守卫语义风险不在本片但随接线生效：静态 `Kernel`/`XBL_DT` 区与实机放置一致性未知、initrd 必需的 fail-closed 张力、只校验不保留——见 0008 对齐 §6 与设计 §9。拒绝继续启动后 DXE 无 payload，三态判读靠标记预检（设计 §6）。
- **回滚**：删 `onyx.dsc` 开关行即回到无守卫调用状态（最快回滚，但守卫本体仍被编译，见上）；完整回滚再逆序撤 `Sec.inf` 两行与 `Sec.c` 三处接线。回滚不涉及分区/设备状态（RAM-only 前提下无持久副作用）。

## 未包含 / 后续

- 0008 H1/H2 整文件（`OnyxHandoff.c` 424 行 / `.h` 93 行）移植及其三处已知缺陷修/留决策（U10）不在本草案内，须单独成片记录。
- 0010 host 测试移植、DXE 消费者（loader 读扩展 HOB）、所有权保留（批次 4）均不在本草案内。
- 本说明与两片草案均**未 apply、未构建**；任何落位、构建、上机探针须另行获批并过设计 §2.3 门禁与 §8 验收。
