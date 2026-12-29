# ONYX-LINUX：UniXNU 0008（SEC FDT/initrd 守卫）与本地构建树对齐核对

- 日期：2026-12-24（Asia/Shanghai）
- 范围：云端主机侧只读文本对照。**未接触设备、未 ADB/Fastboot、未刷写、未运行克隆仓库任何代码/脚本、未 apply 任何补丁、未改构建树。** 本文件只写本路径，未改其他文件。
- 对象：
  - 补丁：`research/UniXNU-onyx/patches/uefi/0008-sec-onyx-fdt-handoff-guard.patch`（618 行；UniXNU-onyx HEAD `e7962aa6…`，见 [PATCH_PORTING_PLAN.md](PATCH_PORTING_PLAN.md) §1）
  - 耦合补丁：同目录 `0009-onyx-dsc-fdf-unixnu-integration.patch`（117 行）
  - 构建树：`research/Mu-Silicium-build`（上游 Mu-Silicium `96d84def…` + 本地补丁 0001–0003，见 `patches/README.md`；本地补丁为 BootShim `text_offset=0`、`image_size=FD+112`、`onyx.toml kernel_compression=none`，与 0008 无交集）
- 证据分级：`本地文本实查`（本轮逐文件读/grep 构建树与补丁文本）/ `源码依据`（由文本推导的行为）/ `已验证（第三方）`（UniXNU 记录，本项目未复现）/ `未知`。**不声称真机验证；静态验收 14/14（FD `e71ae14f…`、补丁镜像 `7bed0fa4…`，任务给定）只证明打包约束，不证明守卫存在或能启动。**

## 0. 结论先行

1. **0008 的语义在当前本地构建中零体现**（`本地文本实查`）：`OnyxHandoff.c/h` 不存在，`Sec.c/Sec.inf/onyx.dsc` 无 `ONYX_FDT_HANDOFF`/`OnyxHandoff`/`mEntryArgHob` 任何痕迹，当前 FD（`Build/onyxPkg/RELEASE_CLANGPDB/FV/SILICIUM_UEFI.fd`）与 `Mu-onyx.img` 内 `ONYX:` 标记字符串计数均为 0。这不是「静默失效」，而是**整批未移植**——与 PATCH_PORTING_PLAN 批次 2 未启动一致。
2. **0008 不能机械 apply 到上游 HEAD，且单独 apply 也不够**：其 `Sec.c` 三个 hunk 的前像（`mEntryArgHobGuid`、`SecMain(Arg0)`、无条件发布 entry-arg HOB 的 else 分支）在上游 `Sec.c` 中**全部不存在**（`本地文本实查`，见 §2.3）。更关键：把 ABL 的 x0 一路传到 `SecMain` 的 `Arg0` 管线**不在 27 片补丁系列的任何一片里**（`本地文本实查`：全系列 grep `Arg0|ModuleEntryPoint|SecEntry` 仅 0008 与 0011 命中，0011 无相关行）——它是 fork 基线（约 `1d0f1e41…`）自带改动。移植 0008 必须**先自备 x0 捕获管线**，这是计划 §2/§4 批次 2 未显式列出的前置项。
3. **前置条件有一半已天然就绪**（`本地文本实查`）：BootShim 不写 x0；`MemoryMapLib` 静态表含 `Kernel`/`XBL_DT` 且均为 `Reserv`（=`EfiReservedMemoryType`）；`FdtLib→BaseFdtLib` 映射已在共享 `SiliciumPkg.dsc.inc:322` 中；`fdt_check_full` 符号在本地 `Mu_Basecore` 的 libfdt 中存在。缺的是守卫本体、SEC 接线、DSC 开关与 HOB 消费者。
4. **0009 耦合点在本地同样缺席**：`onyx.dsc` 无 `[BuildOptions]`、无 `-DONYX_FDT_HANDOFF=1`、无 FdtLib 行（靠共享 inc 满足，见 §3）；0009 的其余内容（UniXNU/Advanced Logger/QR/诊断驱动）按计划不移植。静默失效风险在移植时依然成立，须以 FD 标记验收兜底（§5）。

## 1. 0008 逐 hunk 对照总表

补丁共 4 文件 7 hunk：

| # | Hunk | 内容 | 本地构建现状 | 判定 |
|---|---|---|---|---|
| H1 | `Sec/OnyxHandoff.c` 新增 424 行 | fail-closed 校验本体（见 §2.1） | 文件不存在（`Sec/` 仅 `Sec.c/Sec.h/Sec.inf/AArch64/`） | **仍缺，整文件移植** |
| H2 | `Sec/OnyxHandoff.h` 新增 93 行 | `ONYX_HANDOFF_REGION/RESULT` + 两 API 声明；`ONYX_HANDOFF_HOST` 主机测试分支 | 文件不存在 | **仍缺，整文件移植** |
| H3 | `Sec.c @@ -24,6` | `#ifdef ONYX_FDT_HANDOFF` include + `STATIC mHandoff`，锚点为 `mEntryArgHobGuid` 定义后、`#include "Sec.h"` 后 | 上游 `Sec.c` 无 `mEntryArgHobGuid`（全文无 GUID 定义）；`#include "Sec.h"` 在第 18 行附近可作锚点 | **锚点半缺，手工落位** |
| H4 | `Sec.c @@ -102,6` | `SecMain` 入口、PlatformInitialize 前调用 `OnyxValidateFdtHandoff(Arg0,&mHandoff)` | 上游 `SecMain(VOID)` 无 `Arg0` 参数；入口第一句即 `PlatformInitialize()` | **前像不存在，须先建 Arg0 管线（§2.3）** |
| H5 | `Sec.c @@ -127,7` | HOB 发布改为条件式：valid 才 `BuildGuidDataHob(&mEntryArgHobGuid,&Arg0,8)`，否则只打 `ONYX: handoff rejected…` 且继续启动 | 上游无 entry-arg HOB 发布点；`InitializeMemory()` 后直接 `BuildCpuHob` | **前像不存在，须新设发布点+GUID+消费者** |
| H6 | `Sec.inf @@ -15,6` | `[Sources]` 加 `OnyxHandoff.c/h` | 本地 `Sec.inf` `[Sources]` 仅 `Sec.c`，上下文一致 | **可直接落位**（但注意 §4 的无条件编译问题） |
| H7 | `Sec.inf @@ -40,6` | `[LibraryClasses]` 加 `MemoryMapLib`、`FdtLib`（锚点 `MemoryMapHelperLib` 后） | 本地 `Sec.inf` 有 `MemoryMapHelperLib`，无此两行；上下文一致 | **可直接落位** |

## 2. 逐项细节

### 2.1 H1/H2：守卫本体语义（移植时原样保留与须知缺陷）

语义（`源码依据`，读补丁文本）：

- **所有权先于解引用**：`OnyxValidateFdtHandoff` 先从静态 `MemoryMapLib` 表收集名为 `Kernel`/`XBL_DT` 且 `MemoryType==EfiReservedMemoryType` 的区（上限 16 个），x0 的前 40 B（FDT 头）不在任一区内即 `EFI_SECURITY_VIOLATION` 且**不读 x0**；之后才 `FdtCheckHeader` → `totalsize` 界限（≥16 B、≤16 MiB）→ `fdt_check_full` 全树校验 → 读 `/chosen/linux,initrd-start|end`（大端，32/64 位均可）。
- **范围校验** `OnyxValidateHandoffRanges`：x0 非零、8 B 对齐、FDT 大小界限、溢出检查；**initrd 缺失即 `EFI_NOT_FOUND` 拒绝**（fail-closed 核心，与本机 ramdisk 通道`未知`的张力见计划 §6）；initrd end 向上取整到 512 B 扇区且取整后仍须落在同一保留区内（注释称实测 end 未扇区对齐、尾部只读不写——`已验证（第三方）`）；FDT 与 initrd 各须**整体落入单个**保留区（跨区拼接不接受）；两区不得重叠；结果含 `InitrdPages`（4 KiB 页数）。
- **只校验不保留**：无拷贝/映射/分配（头文件自述），不解决 FDT/initrd 被后续分配器踩踏（计划批次 4 未解项）；拒绝时 SEC 继续启动、仅不发布 HOB（H5），靠日志可达性而非停机。
- 标记：所有拒绝路径与接受路径均打 `ONYX:` 前缀 DEBUG 行，接受行为 `ONYX: handoff accepted; FDT …`——这是 0009 耦合的验收抓手（§5）。

须知缺陷/不一致（`源码依据`，移植时决定修或留并记录）：

- `DescribeHolder()` 是桩函数，恒返回 fallback `"unmapped"`，拒绝日志的 "nearest:" 永远无信息——补丁注释承诺的定位能力未实现。
- `ONYX_HANDOFF_FDT_MAGIC` 定义未用（magic 校验实际靠 `FdtCheckHeader`）。
- 头文件注释称 initrd「must be a whole number of 512-byte sectors」，实现却是向上取整后接受——以实现为准，注释误导。
- 校验用**静态** MemoryMap 表而非实测内存图（补丁头 Limits 自述）；本地表 `Kernel=0xA8000000+0x10000000`、`XBL_DT=0x81A00000+0x40000`（`本地文本实查`）是否与本机 ABL 实际放置一致`未知`，守卫可能把真实 handoff 误杀或误放，须探针区分（计划批次 2 已要求预置可观测区分）。

### 2.2 H6/H7：Sec.inf 接线

两 hunk 上下文与本地 `Sec.inf` 一致，可直接落位（`本地文本实查`）。但注意：`[Sources]` 无条件加入 `OnyxHandoff.c`，而该文件**不受 `ONYX_FDT_HANDOFF` 开关保护**——漏传开关时守卫函数仍被编译链接（只是无人调用），`MemoryMapLib/FdtLib` 依赖也仍在。后果双面：① 静默失效的 FD 仍可能含 `ONYX:` 字符串，**仅查标记存在不足以证明开关已传**（见 §5 验收须查接受/拒绝调用点标记或构建日志）；② 其他机型共用 `SiliciumPkg/Sec` 时也会多编一份守卫代码（靠 DSC 开关隔离的只是调用点，不是本体）。重做时建议把源文件也纳入开关或接受此现状并明文记录。

### 2.3 H3/H4/H5：Sec.c 与缺失的 Arg0 管线（最大卡点）

上游现状（`本地文本实查`）：

- `Sec.c`：`SecMain(VOID)`、`SecEntry(VOID)`，无 `Arg0`、无 `mEntryArgHobGuid`、无 entry-arg HOB；顺序为 `PlatformInitialize()` →（DEBUG）`SerialPortInitialize()`+版本打印 → `InitializeMemory()`（HOB arena/MMU）→ `BuildCpuHob` → `PlatformPeim` → DXE。
- `AArch64/ModuleEntryPoint.S`：入口即 `bl PlatformAssemblyInitialize`，随后 `EL1_OR_EL2(x0)`、`mrs x0,sctlr_el1`、栈设置 `MOV64(x0,PcdCPUCoresStackBase)`、`ldr x0,=SecEntry; blr x0`——**x0 在到达 C 代码前被多次覆写**，ABL 传入的运行时 FDT 地址在上游路径中直接丢失。
- BootShim（本地补丁版）全程不写 x0（`本地文本实查`：仅用 x1–x6），`br x5` 跳 FD 时 x0 仍为 ABL 值——**丢失点在 SEC 入口汇编，不在 shim**。
- 全补丁系列无 Arg0 管线（§0.2），故 fork 基线必含未入系列的改动（推测：`ModuleEntryPoint.S` 保存 x0 + `SecEntry(UINT64)` + `mEntryArgHobGuid` 定义 + DXE 侧消费者 `UniXNURamDiskDxe` 读 HOB；具体形态`未知`，补丁文本未给出 GUID 值）。

重做建议（主机侧设计，非已实施）：

1. `ModuleEntryPoint.S` 首指令保存 x0 到 callee-saved 寄存器（如 x19，需确认 `PlatformAssemblyInitialize`/异常等级切换不覆写）或固定内存槽；`MainEntryPoint` 跳 `SecEntry` 前恢复到 x0，`SecEntry(UINT64 Arg0)`→`SecMain(Arg0)`。此改动在共享 SEC 路径上，须保证其他机型 x0 语义无害（仅多传一个参数）。
2. 自行定义 entry-arg HOB GUID 并记录（不能抄 fork 的未知值）；消费者为本项目未来的 loader/ramdisk 驱动（计划批次 3/4），在消费者存在前 HOB 只是发布不用。
3. 调用点位置：0008 放在 `PlatformInitialize()` **之前**，但上游串口在 `PlatformInitialize()` 之后才初始化——原样照搬则 `ONYX:` DEBUG 标记可能在串口就绪前发出而丢失，恰好废掉 §5 的验收抓手（fork 的 `PlatformInitialize` 是否已含串口初始化`未知`）。建议落点为串口初始化之后、`InitializeMemory()` 之前（仍在 HOB arena/分配器建立前，满足补丁头「先于 HOB arena」的本意），并把这一偏离 0008 原位的理由写入移植记录。
4. H5 的「拒绝但继续启动」语义保留；但本项目无 UniXNU 菜单兜底，拒绝后 DXE 仍会跑到无 payload 状态——探针判读须能区分「守卫拒绝 / 未执行到 SEC / 标记丢失」三态。

## 3. 与 0009 的耦合点逐项

0009 中与 0008 相关的只有三处（`本地文本实查`读补丁文本）：

| 0009 内容 | 作用 | 本地现状 | 判定 |
|---|---|---|---|
| `[LibraryClasses]` 加 `FdtLib\|MdePkg/Library/BaseFdtLib/BaseFdtLib.inf` | 满足 H7 的 FdtLib 依赖 | `onyx.dsc` 无此行，但共享 `Silicon/Silicium/SiliciumPkg/SiliciumPkg.dsc.inc:322` 已有同一映射，且 `Mu_Basecore/MdePkg/Library/BaseFdtLib/` 与 `FdtLib.h`（`FdtCheckHeader/FdtGetProperty/FdtPathOffset` 声明齐全）、libfdt `fdt_check_full` 定义均在树内 | **语义已满足**（经共享 inc，非 onyx.dsc）；移植时仍建议在 onyx.dsc 显式写一行防共享 inc 变动，但非必需。注：DSC include 链为 onyx.dsc→`BonitoPkg/BonitoPkg.dsc.inc`（位于 `Silicon/Qualcomm/BonitoPkg/`）→`QcomPkg.dsc.inc`，SiliciumPkg.dsc.inc 的实际引入点本轮未逐级追完，FdtLib 映射对 SEC 模块是否生效须在构建日志中确认（§5） |
| `[BuildOptions.common.EDKII.SEC]` `*_CLANGPDB_AARCH64_CC_FLAGS = -DONYX_FDT_HANDOFF=1` | 打开 H3/H4/H5 的 `#ifdef`，**静默失效耦合核心** | `onyx.dsc` 无任何 `[BuildOptions]` 段 | **仍缺，必需**；漏传不报错、只产出无调用点 FD（补丁头与计划 §3.2 一致） |
| 同段 SEC `/ALIGN:0x1000 /FILEALIGN:0x1000 /Brepro` 及全局 `FILEALIGN:0x1000/Brepro`（原 `0x200`） | 可复现链接/对齐，与守卫逻辑无关 | 本地无 | 可选（计划批次 2 列为可选）；引入会改变 FD 布局与哈希，须与守卫移植分开记录变量 |

0009 其余内容（PcdDebugPrintErrorLevel、UniXNU PCD、Advanced Logger/QR 库、OnyxBringupReportDxe/AdvancedLogDxe 入 DSC/FDF、帧缓冲注释）与 0008 无耦合，按计划不移植；本地帧缓冲已是 1280×2772（`本地文本实查` onyx.dsc），无增量。0009 的 DSC 上下文（UniXNU 组件行等）在本地薄 DSC 中不存在，不可机械 apply——与计划 §3.1 一致。

另：`MemoryMapLib` 映射本地已在 `onyx.dsc [LibraryClasses]` 中（`onyxPkg/Library/MemoryMapLib/MemoryMapLib.inf`，`本地文本实查`），H7 的该依赖天然满足；守卫收集的 `Kernel`/`XBL_DT` 两区在该表内均为 `Reserv`，与守卫过滤条件（名字 + `EfiReservedMemoryType`，`Reserv` 宏定义于 `SiliciumPkg/Include/Library/MemoryMapLib.h:92`）匹配——**这是 0008 前置条件中唯一已完整对齐的一项**（静态表与实机放置是否一致仍`未知`）。

## 4. 移植/重做建议（批次 2 修订版）

顺序（每步主机侧构建+静态验收，不上机）：

1. **先建 Arg0 管线**（§2.3.1）+ entry-arg HOB GUID 定义，单独成片记录（这是对计划批次 2 的增补前置）；验收：源码核对 x0 保存/恢复点在首次覆写之前。
2. 落 H1/H2 整文件（决定 §2.1 三处缺陷修/留）、H6/H7、H3；H4 落点按 §2.3.3 调整并记录偏离；H5 条件发布。
3. onyx.dsc 只加 `[BuildOptions.common.EDKII.SEC]` 的 `-DONYX_FDT_HANDOFF=1`（FILEALIGN/Brepro 另行决定、单独变量）；FdtLib 显式行可选。
4. 同步移植 0010 的 OnyxHandoff host 测试（`ONYX_HANDOFF_HOST` 分支即为此设），断言覆盖：无 initrd 拒绝、跨区拒绝、重叠拒绝、512 B 取整、x0 不在保留区时不解引用。
5. 明确 fail-closed 张力不放宽：本机 ramdisk 通道`未知`，若探针显示 FDT 无 initrd 属性，守卫将拒绝——届时是改守卫语义还是改 payload 通道，须用户决策，不在移植时默默放宽。

## 5. 验收判据映射

现有 `scripts/accept-onyx-image.py` 14 项判据（计划 §5）**无一覆盖守卫**：当前无守卫镜像即 14/14 `ACCEPT_STATIC_ONLY`，移植后判据结果不变、仅 FD 哈希变化。守卫验收须全部靠新增人工/脚本项：

| 判据 | 方法 | 预期 | 证据等级 |
|---|---|---|---|
| 镜像静态约束不回退 | accept 脚本传实际 `--shim-size 112`、`--fd`、`--require-dtb` | `ACCEPT_STATIC_ONLY`，新 FD 哈希已记录 | 主机静态 |
| 开关未漏传（防静默失效） | 查构建日志 SEC 模块编译命令含 `-DONYX_FDT_HANDOFF=1`；**且** FD 内含 H4/H5 调用点独有标记 `ONYX: handoff rejected; UniXNURamDiskDxe will not be started`（或本项目改名后的等价串）——仅查 `ONYX:` 前缀不够，因 H1 本体无条件编译（§2.2） | 两者皆有；缺一即 REJECT 该 FD | 主机静态 |
| 本体在 FD 内 | FD 含 `ONYX: handoff accepted` 与各拒绝串 | 存在 | 主机静态 |
| DSC/INF 接线 | 文本核对 onyx.dsc 开关行、Sec.inf 两行、FdtLib/MemoryMapLib 映射生效（构建日志链接行） | 齐全 | `本地文本实查` |
| 守卫逻辑 | 0010 host 测试通过（含负例） | 全过 | 主机测试，非硬件证据 |
| 无误带入 | FD 模块清单无 UniXNU/AdvancedLog/OnyxBringupReport 等 0009 剔除项 | 无 | 主机静态 |
| 真机行为 | — | **不在本批验收内**；x0 实际值、FDT/initrd 实际落区、标记可见性均`未知`，待用户授权探针（计划 A 阶段门禁） | `未知` |

## 6. 卡点清单

1. **Arg0 管线缺失**（§2.3）：0008 的隐含前置不在补丁系列内，须自备汇编保存/传参 + GUID + 消费者设计——移植工作量与风险主要在此，不在守卫本体。
2. **静态内存表 vs 实机放置**：`Kernel`/`XBL_DT` 区间为上游静态表，未实测；守卫 fail-closed 可能误杀真实 handoff，探针须预置三态区分（§2.3.4）。
3. **initrd 必需语义 vs ramdisk 通道未知**：同计划 §6 张力，未解。
4. **标记可见性**：调用点与串口初始化的相对顺序（§2.3.3）决定 `ONYX:` 标记是否可观测；无串口时靠什么观测`未知`（显示通道已证伪，见计划 0021–0029）。
5. **所有权保留未解**：守卫只校验不保留，FDT/initrd 后续被踩踏的风险仍在（计划批次 4）。
6. 本轮未做：未追完 DSC include 链确认 FdtLib 映射对 SEC 生效、未核 0010 测试文本、未复算 FD/镜像哈希（采用任务给定值）——均列为移植实施时的核对项，不影响上述结论。

> 结论：0008 在本地构建中**未移植、且不可原样 apply**；可原样落位的是 H1/H2/H6/H7 与 0009 的开关行，前置已对齐的是 MemoryMap 保留区与 FdtLib 供给，须重做的是 Arg0 管线、Sec.c 三处落位与 HOB 发布/消费。全部为`本地文本实查`+`源码依据`，无真机验证。
