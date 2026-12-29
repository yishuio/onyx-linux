# EFI 变量后端持久性源码审计（2026-12-24，并行 KH）

> 主机侧源码/配置/构建报告文本审计：未碰设备、未运行/构建 Mu-Silicium
> 树内任何代码、未改共享看板。本文回答
> [EFI_VARS_SURFACE_2026-12-24.md](EFI_VARS_SURFACE_2026-12-24.md) §0/§5
> 与 R-068 中「Mu-Silicium 变量后端行为未知」这一项的标准后端部分：
> 本树 `VariableRuntimeDxe` 的 NV 存储到底落在哪里。
> 不构成上机授权；探针 NO-GO 不变；候选 FD/img 仍 UNVERIFIED、禁止刷写。

## 0. 结论先行

**标准 EDK2 变量服务在本树当前 onyx 配置下是 RAM 仿真 NV 后端，
源码+配置+构建报告三方一致（源码依据，非真机实测）：**

- `PcdEmuVariableNvModeEnable=TRUE`（SiliciumPkg 层设定，无下层覆盖；
  构建报告确认 FIXED=1），`PcdEmuVariableNvStoreReserved=0`。
- 因此 NV 变量库是 `AllocateRuntimePool(PcdVariableStoreSize=0x10000)`
  分配的 64 KiB 运行时 RAM，初始化为空库（0xff 填充 +
  `gEfiAuthenticatedVariableGuid` 签名头），**不读取、不回写任何
  Flash/UFS 区域**；`SetVariable` 的 NV 路径最终是 `CopyMem` 进这块
  RAM（`UpdateVariableStore` 仿真分支），reclaim 也是 RAM 内
  `SetMem+CopyMem`，不走 FTW/FVB。
- FTW 通知根本不注册（`VariableDxe.c` 仿真分支注释原文：
  "Emulated non-volatile variable mode does not depend on FVB and FTW"）；
  FDF 无 NvVarStore DATA 区，Flash NV/FTW 全部 PCD 基址/大小为 0，
  FV 模块清单无 FTW/FVB 驱动。
- 推论（源码层）：经标准 RuntimeServices `SetVariable` 写入的
  NV 属性变量（BDS 的 `BootOrder` 类、systemd 的 `Loader*`、
  内核 `EFI_VARS_PSTORE` 记录、假想的 `DtAcpiPref`）在本配置下
  **只进 RAM、跨重启不保留、与 HyperOS 的 `uefivarstore`（512 KiB）
  不共存也不冲突**——因为它压根不读那块分区，变量命名空间是
  每次冷启全新空库。

**但这不等于「RAM-only 零写入已证」**，剩余未知面见 §5：
闭源厂商 DXE 二进制（DXE.inc 内 58 条 `Binaries/onyx` INF、
APRIORI.inc 内 54 条）可绕过 `VariableRuntimeDxe` 直达
UFS/`uefivarstore`/TZ-SCM/RPMh 等持久服务，其行为仍全 `未知`；
真机上 ABL 残余、SEC 阶段、候选 FD 是否与审计树逐字节一致，
亦未经真机验证。R-068 应由「后端持久性未知」收窄为
「标准后端=RAM 仿真（源码依据）；厂商二进制旁路+真机行为未知」，
收窄动作留待集成线，本文不改看板。

## 1. 证据链一：PCD 配置（谁设定、谁没覆盖、有效值）

包含链：`Platforms/Xiaomi/onyxPkg/onyx.dsc:28` →
`BonitoPkg/BonitoPkg.dsc.inc` → `QcomPkg/QcomPkg.dsc.inc:10` →
`SiliciumPkg/SiliciumPkg.dsc.inc`。

| PCD | DEC 默认（`Mu_Basecore/MdeModulePkg/MdeModulePkg.dec`） | 本树设定 | 有效值（构建报告） |
|---|---|---|---|
| `PcdEmuVariableNvModeEnable` | FALSE（:2092） | `SiliciumPkg.dsc.inc:83` `\|TRUE` | **FIXED=1**（`BUILD_REPORT.TXT:119`、模块段 :1813，标注 DEC DEFAULT=0） |
| `PcdEmuVariableNvStoreReserved` | 0（:2097） | 无设定 | FIXED=0x0（:121）→ 走动态分配，不用跨复位保留区 |
| `PcdVariableStoreSize` | 0x10000（:1495） | 无设定 | FIXED=0x10000=64 KiB（:193） |
| `PcdMaxVariableSize` | 0x400（:1424） | `SiliciumPkg.dsc.inc:84` `\|0x2000` | FIXED=0x2000=8 KiB（:155） |
| `PcdMaxAuthVariableSize` / `PcdMaxVolatileVariableSize` | 0 / 0（:1429/:1437） | 无设定 | 0 → 回退 `PcdMaxVariableSize`（8 KiB） |
| `PcdMaxHardwareErrorVariableSize` / `PcdHwErrStorageSize` | 0x8000 / 0（:1443/:1450） | 无设定 | 0x8000 / 0（模块段）→ HwErr 无预留配额，与 NV 共用 64 KiB |
| `PcdFlashNvStorageVariableBase(64)/Size` | 0/0（:2042/:2049/:2075） | 无设定 | 全 0（:135–137） |
| `PcdFlashNvStorageFtwSpare/Working Base(64)/Size` | 全 0（:2053–2084） | 无设定 | 全 0（:129–134） |

- 对 onyx/Bonito/Qcom/Silicium 全部 DSC/FDF/include 文本做
  上述 PCD 名全量 grep：除上表两处 SiliciumPkg 设定外**零命中**，
  即无下层覆盖把仿真模式关掉、也无任何 Flash NV 地址被填入。
  （grep 范围与结果为本次审计实测，主机侧文本操作。）
- 构建报告与候选 FD 的对应关系：`Build/onyxPkg/RELEASE_CLANGPDB/FV/SILICIUM_UEFI.fd`
  SHA256 `c3c51e90ac45e29a42d655ef57da8403963a7e7bf00f1ad63d7952f526fa7e3f`，
  与 `artifacts/onyx-fd-sec-hob-UNVERIFIED/` 候选 FD 哈希一致
  （3,145,728 B）；即上表有效 PCD 就是候选 FD 的构建期 PCD。
  `VariableRuntimeDxe.efi` 在构建产物 AARCH64 目录中存在
  （34,304 B），构建报告模块段（:1796 起）File GUID
  `CBD2E4D5-7068-4FF5-B462-9822B4AD8D60` 与 INF 的 `FILE_GUID`
  （`VariableRuntimeDxe.inf:22`）一致，且该 GUID 出现在
  `FV/FVMAIN.Fv.txt` 偏移 `0x00062900`——模块确实进了 FVMAIN，
  不是只声明未打包。FV 文本清单中 `faulttolerant|ftw` 零命中。
- `VariableRuntimeDxe.inf` 在 `APRIORI.inc:56` 与 `DXE.inc:18`
  各出现一次（`BdsDxe.inf` 同样双列）；FDF 同时 include 两表。
  EDK2 对同 INF 双列的去重/调度语义本文未深究，但构建报告
  FV 清单中该 GUID 只出现一次，与「单实例入 FV」相符；
  即使调度两次，第二次初始化面对的仍是同一仿真 RAM 库，
  不改变后端结论。此点记为次要未核项，不影响 §0。

## 2. 证据链二：初始化路径（库从哪来）

入口 `VariableServiceInitialize`
（`Mu_Basecore/MdeModulePkg/Universal/Variable/RuntimeDxe/VariableDxe.c:585`，
INF `ENTRY_POINT`，`MODULE_TYPE=DXE_RUNTIME_DRIVER`）：

1. `VariableCommonInitialize()`（`Variable.c:3933`）→
   `InitNonVolatileVariableStore()`（`VariableNonVolatile.c:304`）：
   `PcdEmuVariableNvModeEnable` 为真 → 走
   `InitEmuNonVolatileVariableStore()`，置 `EmuNvMode=TRUE`；
   为假才走 `InitRealNonVolatileVariableStore()`（读 Flash NV 区、
   校验 `gEfiSystemNvDataFvGuid` FV 头、FTW last-write HOB 等——
   本配置不执行）。
2. `InitEmuNonVolatileVariableStore()`（`VariableNonVolatile.c:44`）：
   `PcdEmuVariableNvStoreReserved==0` →
   `AllocateRuntimePool(VariableStoreLength=PcdVariableStoreSize=64 KiB)`
   （:62–63）；随后 `SetMem(...,0xff)` 全库格式化，写入
   `gEfiAuthenticatedVariableGuid` 签名、`Size=64 KiB`、
   `VARIABLE_STORE_FORMATTED/HEALTHY`（:92–102）。
   **不读任何既有存储**：每次启动 NV 库为空，HyperOS 在
   `uefivarstore` 里的变量对本固件不可见，本固件写的 NV 变量
   也不回写该分区。
   （若 `PcdEmuVariableNvStoreReserved` 非零，源码支持「跨复位
   保留的 RAM 区」仿真——本配置为 0，不适用；将来若有人改此
   PCD，须重新审计，见 §6 护栏。）
3. Volatile 库同样 RAM：`VariableCommonInitialize` 另
   `AllocateRuntimePool(PcdVariableStoreSize + ScratchSize)`
   （`Variable.c:3994`，Scratch=最大变量尺寸），0xff 格式化。
   HOB 变量库若存在则复制进 runtime pool（`Variable.c:3906`）；
   本树 SEC 是否产出变量 HOB 未核——即使有，来源是启动期 RAM
   HOB、去向是 RAM，不构成持久写。
4. 回到 `VariableServiceInitialize`：先把
   `GetVariable/GetNextVariableName/SetVariable/QueryVariableInfo`
   挂入 RuntimeServices（:664–667），然后
   `if (!PcdGetBool(PcdEmuVariableNvModeEnable))` 才注册 FTW
   协议通知 `FtwNotificationEvent`（:670–690）；仿真分支直接
   `VariableWriteServiceInitializeDxe()`（:692–696），注释原文
   "Emulated non-volatile variable mode does not depend on FVB and FTW"。
   对照非仿真路径 `FtwNotificationEvent`（:448 起）：等 FTW 协议、
   取 Flash NV 信息、把 `NonVolatileVariableBase` 指向 Flash 库、
   找 FVB 并标 runtime——本配置整段不执行。

## 3. 证据链三：写入路径（SetVariable 落到哪）

- `VariableServiceSetVariable` → `UpdateVariable`
  （`Variable.c:1760`）→ `UpdateVariableStore`（`Variable.c:148`）。
  后者是唯一落盘分叉点：
  - `!Volatile && !EmuNvMode`（真实 NV）：要求 FVB 非空，
    按 FV block map 逐块 `Fvb->Write`（:251/:261）——**本配置
    `EmuNvMode=TRUE`，此分支不可达**。
  - Volatile 或仿真 NV：边界检查后
    `CopyMem(DataPtr, Buffer, DataSize); return EFI_SUCCESS`
    （:221–225，注释 "just do a simple mem copy"），目标为
    volatile RAM 库或 `mNvVariableCache`（即 §2 的 64 KiB
    runtime pool，`VariableNonVolatile.c:322` 赋值）。
- Reclaim（库满整理）同理：`Variable.c:818` 起
  `if (IsVolatile || EmuNvMode)` → RAM 内 `SetMem(0xff)+CopyMem`
  回写（:819–820）；else 才 `FtwVariableSpace()`（:836，
  `Reclaim.c:104`，内含 FVB 定位与 FTW 写）——仿真模式不可达。
- 容量语义（探针可观测）：NV 库总 64 KiB，单变量上限
  `PcdMaxVariableSize=8 KiB`，`QueryVariableInfo` 报告的
  MaximumVariableStorageSize 应为 64 KiB−库头
  （`Variable.c:3189`）；超限写入返回 `EFI_OUT_OF_RESOURCES`，
  不会溢出到任何持久介质。`EFI_VARS_PSTORE` 记录、BDS 标准变量、
  `Loader*` 若在本固件下写入，争抢的是这 64 KiB RAM——
  pstore 三选一（R-069）的「落盘」担忧在标准后端层被本审计
  化解为「RAM 内占用+跨重启丢失」语义问题，但三选一仍须定版
  （记录丢失是否可接受、与 ramoops 的关系），本文不代选。
- 开源侧写入者复核：对 `SiliciumPkg/Drivers`、`QcomPkg/Drivers`、
  `onyxPkg/Drivers` 全部 `.c` grep `SetVariable` **零命中**
  （本次审计实测）——开源驱动层无直接变量写入者；
  `OnyxDtPublishDxe` 零写入设计与此相符。BdsDxe 本体在
  Mu_Basecore 内、其标准变量写入（V-4）即使触发也只进 RAM 库。

## 4. 证据链四：FDF/模块组成（没有第二后端）

- `onyx.fdf`：FD 只有一个 region（`0x0|$(FD_SIZE)` → FVMAIN_COMPACT），
  **无 NvVarStore/FTW working/spare 的 DATA region**；
  FVMAIN include APRIORI+DXE+RAW 三表 + RamManager/Smbios/
  IortDt/OnyxDtPublishDxe + `QcomPkg/Extra.fdf.inc`
  （仅转 include `SiliciumPkg/Extra.fdf.inc`）。
  对 Extra/Common/RAW/APRIORI 文本 grep
  `faulttolerant|ftw|firmwarevolumeblock|nvvar|uefivar` 零命中。
- `DXE.inc` 全表无 FTW 驱动、无 FVB 驱动、无第二个变量服务
  （无 VariableSmm/EmuVariable 类模块）；变量服务唯一提供者
  即 `VariableRuntimeDxe`。`CapsuleRuntimeDxe` 在表内
  （DXE.inc:17）——胶囊更新路径与变量后端无关，但其在
  RAM-only 探针中的触发条件未审计，列入 §5 未知面备注，
  不在本线展开。
- RAW.inc 只有 `SecParti.cfg`、面板 XML（条件）、`uefipil.cfg`，
  无变量库原始文件——FD 内不预置任何变量内容。

## 5. 仍未知（不得外推的部分）

1. **闭源厂商 DXE 二进制旁路（V-3，最大未知面不变）**：
   DXE.inc 58 条 + APRIORI.inc 54 条 `Binaries/onyx/QcomPkg/...`
   INF（UFSDxe、TzDxe/ScmDxeCompat、RpmhDxe、EnvDxe 等在内）。
   它们完全可以不经 RuntimeServices、直接经 UFS 驱动写
   `uefivarstore` 或其他分区，或经 SCM/TZ、RPMh 写持久状态。
   本审计对二进制内部行为**零证据**；§0 结论只覆盖标准变量服务。
2. **真机行为未验证**：候选 FD 从未上机；ABL 交接、SEC 阶段、
   厂商驱动初始化顺序在真机上的实际副作用未知。源码结论
   ≠ 真机结论（证据等级：源码依据+构建报告静态核对）。
3. **与 HyperOS 的共存语义**：标准后端不读 `uefivarstore`，
   故「共存」问题在标准层消失；但厂商二进制若读写该分区，
   与 HyperOS 变量的相互影响仍未知（同第 1 条）。
4. CapsuleRuntimeDxe 触发面、HOB 变量库是否被 SEC 产出、
   APRIORI/DXE 双列的调度细节（§1 末）未深究，均不改变
   标准后端结论，但探针归因时须在场登记。
5. 64 KiB RAM 库的实际占用/溢出行为（BDS+loader+stub+pstore
   叠加）未经运行验证；`QueryVariableInfo` 数值是探针观测项，
   不是已测事实。

## 6. 对 RAM-only 口径与护栏的含义

- EFI_VARS_SURFACE §0「不得假设大概不落盘」现可更新为：
  **标准后端不落盘有源码+构建证据；整机零持久写仍未证**，
  差额 = §5 第 1/2 条。V-4（BDS 标准变量）、V-5/V-6
  （Loader*）、V-7（pstore）的「落盘」属性在本配置下降级为
  RAM 内写入；其观测价值转为验证后端确实如源码工作
  （见 §7），而非防落盘本身。V-1 `DtAcpiPref` 出现仍=装配错误
  （stock 驱动混入），判读不变。
- **构建护栏（建议集成线登记）**：候选 FD 验收应新增静态断言——
  构建报告中 `PcdEmuVariableNvModeEnable=1`、
  `PcdEmuVariableNvStoreReserved=0`、Flash NV/FTW PCD 全 0、
  FV 清单无 FTW/FVB 模块 GUID。任一漂移（如上游合并改
  SiliciumPkg.dsc.inc、有人填 Flash NV 地址）即后端语义变更，
  须重做本审计后才可继续引用 §0。
- R-068 建议改述（供集成线采用，本文不改看板）：
  「EFI 变量标准后端=RAM 仿真（KH 源码审计，64 KiB runtime pool，
  不落 uefivarstore）；残余风险=闭源厂商 DXE 旁路持久写+
  真机未验证」。

## 7. 探针观测项（在既有清单上增补，不替代）

沿用 EFI_VARS_SURFACE §2–§4 的 H-1..H-4 与判定表，增补
后端验证专属观测（全部待探针授权后执行，本文不授权）：

| # | 时点 | 观测 | 预期（源码推论） | 偏离判读 |
|---|---|---|---|---|
| K-1 | 探针前（主机） | 对将上机的 FD 哈希绑定构建报告，核 §6 四项断言 | 全过 | 任一不过=停，先重审计 |
| K-2 | UEFI 段（若有 shell/loader 观测手段） | `QueryVariableInfo(NV)` 的 Maximum/Remaining | Maximum≈64 KiB−库头量级 | 出现 512 KiB 量级=后端非仿真，与源码不符，停并上报 |
| K-3 | UEFI 段 | 枚举变量名（只记名+属性，不导出敏感内容） | 仅本固件/BDS/loader 当场写入者；无 HyperOS 遗留变量 | 出现来源不明 NV 变量=查 V-3 旁路或库被预置 |
| K-4 | 内核段 | stage-1 回报 pstore 后端与 EFI 变量占用（如可读） | 记录只进 RAM 库 | 与 R-069 三选一合并判读 |
| K-5 | 复位后回 HyperOS | `uefivarstore` 只读元数据 diff（H-4 口径） | 无变化 | 有变化=厂商二进制旁路实锤（标准后端已排除），专项评估后才谈下一次 |
| K-6 | 二次进 UEFI（若授权范围内） | K-3 变量集是否跨重启保留 | 不保留（空库重建） | 保留=存在保留区/旁路回读，与 `Reserved=0` 推论矛盾，停 |

- K-5 是本审计给出的最强归因杠杆：标准后端已被源码排除，
  故 `uefivarstore` 任何变化都可直接归因到闭源二进制/ABL 侧，
  不再有「也许是 VariableRuntimeDxe 落的盘」的歧义。
- 无基线/读不到时维持原口径：记`未知`、子项 INCONCLUSIVE，
  不得用源码结论冒充真机无变化证据。

## 8. 方法与边界

- 材料：本地树 `research/Mu-Silicium-build/` 文本
  （DSC/FDF/INF/DEC/C 源码）、构建产物目录的文本报告
  （`BUILD_REPORT.TXT`、`FV/FVMAIN.Fv.txt`）与文件哈希；
  既有文档 EFI_VARS_SURFACE/RAMOOPS/SIPOLICY_CALLBACK。
- 未运行、未构建、未导入树内任何代码；未碰设备；未改共享看板、
  风险登记与历史文档。行号以审计时本地树文本为准，
  上游合并后可能漂移（§6 护栏覆盖此风险）。
- 证据等级汇总：PCD 有效值=构建报告静态核对；初始化/写入/
  reclaim 路径=源码依据；FDF/模块组成=文本清单核对；
  厂商二进制与真机行为=`未知`。全文无真机实测成分。
