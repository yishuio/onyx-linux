# ONYX-LINUX：批次 4a DtPlatformDxe 文本审计

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735）
- 日期：2026-12-24（Asia/Shanghai）
- 性质：**只读文本审计，未改代码、未构建、未运行克隆的上游代码、未接触设备。** 红线：云端非破坏；不碰设备/ADB/Fastboot/刷写/分区/GPT/槽位/重锁/AVB；不上传敏感数据；不绕拦截；不覆盖历史。本文只新增本文件。
- 前置：[DT_ACPI_PUBLICATION_DESIGN.md](DT_ACPI_PUBLICATION_DESIGN.md)（定版：只发布运行时 FDT、禁 ACPI 双发布、静态 DTB 禁作运行时 DT；批次 4a 定义见其 §5，决策点 D-DT-1 见其 §2.5）、[PATCH_PORTING_PLAN.md](PATCH_PORTING_PLAN.md) 批次 4。
- 审计对象：`~/workspace/onyx-linux/research/Mu-Silicium-build`（HEAD `96d84de`，与设计稿 `96d84def…` 一致）。该构建树的 `Mu_Basecore` 子模块**已填充**（`e6a6ed8c952a8562f220365c5a45259b2b105657`），故设计稿 §1.1/§7 Q1 中「Mu_Basecore 本地为空、stock 行为未知」在本树上可解——本文即以该锁定版源码为准。`research/Mu-Silicium`（子模块空）与构建树的 `onyx.dsc`/`onyx.fdf` 经 `diff -q` 无差异。
- 路径约定：下文相对路径均相对构建树根 `research/Mu-Silicium-build/`；行号为 2026-12-24 文本实查。
- 证据分级：`源码依据`（文本实查）/ `理论兼容`（EDK2 通用语义推论，构建/探针待验）/ `未知`。

## 0. 核心结论（先读）

1. **现状与设计稿 §1.1 一致，逐项复核无出入**：onyx.dsc 本体无 DtPlatform/FdtLib 映射；`FdtLib` 与 `DtPlatformDtbLoaderLib`（Default 实现）映射、DtPlatformDxe/AcpiPlatformDxe/AcpiTableDxe 组件均由继承链带入（§1）；FDF 中 DtPlatformDxe INF 与 DTB FREEFORM 段全注释、指向不存在的静态文件（§2）；当前 FD **不发布** `EFI_DTB_TABLE_GUID`，且 DtPlatformDxe.efi 虽已构建（5,632 B）但不在 FV 内（§2.3）。
2. **D-DT-1 审计结论：stock DtPlatformDxe 原样启用不可接受**，三条硬伤均为`源码依据`（§3）：
   - **NV 变量写**：偏好变量 `DtAcpiPref` 缺失/非法、或 loader 失败时，入口无条件 `SetVariable(..., EFI_VARIABLE_NON_VOLATILE | EFI_VARIABLE_BOOTSERVICE_ACCESS, ...)`。RAM-only 探针「什么都没写」的前提被破坏（是否真落 `uefivarstore` 取决于变量后端，`未知`，但不得假设不写）。
   - **fail-open 到 ACPI**：loader 返回错误（本设计的 fail-closed 路径）时 stock 驱动不静默停发，而是默认 ACPI、写 NV 变量、安装 `gEdkiiPlatformHasAcpiGuid` 空协议——与设计稿 §0.1/§0.6「只发 DT、失败不发、禁双发布」直接冲突。
   - **pool 分配契约**：loader 头文件契约是「pool allocated copy」，驱动错误路径 `FreePool(Dtb)`、发布路径原样 `InstallConfigurationTable(&gFdtTableGuid, Dtb)` 不复制。pool 即 `EfiBootServicesData`，与设计稿 §3.2「副本须 ACPIReclaim/Reserved、禁 BootServices 页」冲突；自备 loader 若按设计稿伪代码 `AllocatePages(EfiACPIReclaimMemory)` 返回，驱动的 `FreePool` 即类型错配。
3. **因此 4b 不应是「FDF 启用 stock INF + DSC 覆盖 loader 映射」原样落码**。两条可行路线（§5）：**路线 A（推荐）自备最小发布驱动** `OnyxDtPublishDxe`（设计稿 §2.5 降级形态：只做复制/净化/`InstallConfigurationTable`，无 HII、无变量、无 ACPI 分支）；**路线 B 打补丁的 DtPlatformDxe fork**（删变量/HII/ACPI 分支、改分配契约），改动面等价于 A 且背上游合并负担。stock+自备 loader（设计稿 §2.2 原案）仅在接受 NV 写 + fail-open + BootServices 副本三项时成立——与定版设计冲突，**判定否决**。
4. 好消息两条：`PcdDefaultDtPref` 默认 `TRUE`（变量缺失时偏好 DT，不是 ACPI，§3.2）；IortDtDxe 在 APRIORI 中排第 3 位、远早于任何可能的 DtPlatform dispatch 时机，排序上天然满足设计稿「IortDtDxe 后复制」（§4.2）——但复制源 x0 FDT 与 IortDtDxe 改的 XBL DT 是否同一份仍`未知`，幂等 fixup 仍需保留。

## 1. DSC 与继承链审计

### 1.1 onyx.dsc 本体（`Platforms/Xiaomi/onyxPkg/onyx.dsc`，78 行）

| 行 | 原文摘录 | 判定 |
|---|---|---|
| 25 | `FLASH_DEFINITION = onyxPkg/onyx.fdf` | FDF 入口 |
| 28 | `!include BonitoPkg/BonitoPkg.dsc.inc` | 唯一 include，位于本体 `[LibraryClasses]` **之前**（覆盖映射的落位前提，§5.2） |
| 30–61 | `[PcdsFixedAtBuild]`：`PcdSystemMemoryBase\|0x80000000`、栈、SMBIOS（`Poco F7`/`onyx`）、帧缓冲 1280×2772、`PcdPlatformType\|"LA"` | 无 DT/ACPI 相关 PCD；无 `PcdDefaultDtPref` 覆盖 |
| 63–72 | `[LibraryClasses]` 仅 `MemoryMapLib\|onyxPkg/Library/MemoryMapLib/MemoryMapLib.inf`（67）、`ConfigurationMapLib\|onyxPkg/Library/ConfigurationMapLib/ConfigurationMapLib.inf`（72） | **无** `DtPlatformDtbLoaderLib`、**无** `FdtLib` 本体映射 |
| 74–78 | `[Components]` 仅注释行 `#onyx/AcpiTables.inf`（78） | 本体无任何实际组件；`onyx/AcpiTables.inf` 及 `onyx/` 目录在树中不存在（实查） |

### 1.2 继承链（逐跳`源码依据`）

```text
onyx.dsc:28 ──!include──▶ Silicon/Qualcomm/BonitoPkg/BonitoPkg.dsc.inc:25
  ──!include QcomPkg/QcomPkg.dsc.inc──▶ Silicon/Qualcomm/QcomPkg/QcomPkg.dsc.inc:10
  ──!include SiliciumPkg/SiliciumPkg.dsc.inc──▶ Silicon/Silicium/SiliciumPkg/SiliciumPkg.dsc.inc
      ├─ :124 !include MdePkg/MdeLibs.dsc.inc
      ├─ [LibraryClasses] :126 起
      └─ [Components]（DtPlatformDxe 在 :503）
```

| 文件:行 | 原文摘录 | 判定 |
|---|---|---|
| `BonitoPkg.dsc.inc:34–35` | `gEfiMdeModulePkgTokenSpaceGuid.PcdAcpiDefaultOemTableId\|0x20204F54494E4F42` / `PcdAcpiDefaultOemRevision\|0x8735` | 仅 OEM 标识 PCD，不构成 ACPI 表存在证据 |
| `BonitoPkg.dsc.inc:59` | `PlatformSecLib\|BonitoPkg/Library/PlatformSecLib/PlatformSecLib.inf` | Bonito 层唯一库映射 |
| `BonitoPkg.dsc.inc:61–65` | `[Components]` 仅 `QcomPkg/Drivers/IortDtDxe/IortDtDxe.inf`（65） | IortDtDxe 组件由此带入 |
| `QcomPkg.dsc.inc:19` | `PcdAcpiDefaultOemId\|"QCOM  "` | 同上，标识 PCD |
| `QcomPkg.dsc.inc:21–48` | `PlatformPeiLib`、`RamManagerLib`、`RfsProtectionLib`、`DeviceBootManagerLib`、`ErrataPatchesLib`、`SmBiosTableLib`、`ConfigurationMapHelperLib`、`ArmSmmuDetachLib` | 无 DT 相关映射 |
| `SiliciumPkg.dsc.inc:32–33` | `PcdAcpiDefaultCreatorId\|0x4C495350` / `PcdAcpiDefaultCreatorRevision\|0x00000042` | 标识 PCD |
| `SiliciumPkg.dsc.inc:316–317` | `AcpiTableUpdateLib\|SiliciumNullPkg/.../AcpiTableUpdateLibNull.inf`、`AslUpdateLib\|SiliciumPkg/Library/AslUpdateLib/AslUpdateLib.inf` | ACPI 库映射存在，但无表、无发布驱动入 FV（§2）时不产生 RSDP |
| **`SiliciumPkg.dsc.inc:322`** | `FdtLib\|MdePkg/Library/BaseFdtLib/BaseFdtLib.inf` | **FdtLib 已继承映射**，4b 无需新增（批次 2 的 0009 子集若再加同名映射须防重复定义，以构建结果为准） |
| **`SiliciumPkg.dsc.inc:323`** | `DtPlatformDtbLoaderLib\|EmbeddedPkg/Library/DxeDtPlatformDtbLoaderLibDefault/DxeDtPlatformDtbLoaderLibDefault.inf` | **loader 映射已继承存在，但指向 Default（FV 静态 DTB）实现**——自备 loader 须覆盖此映射（§5.2） |
| `SiliciumPkg.dsc.inc:184` | `HobLib\|MdePkg/Library/DxeHobLib/DxeHobLib.inf` | 设计稿 loader 依赖的 HobLib 已映射（DXE 段） |
| `SiliciumPkg.dsc.inc:359/364/368/375` | `MemoryAllocationLib\|MdePkg/Library/UefiMemoryAllocationLib/UefiMemoryAllocationLib.inf`（多段） | 已映射；其 pool/pages 默认类型 `EfiBootServicesData`（§3.4） |
| `SiliciumPkg.dsc.inc:496–498` | `AcpiPlatformDxe.inf` / `AcpiTableDxe.inf` / `BootGraphicsResourceTableDxe.inf` | 组件被构建；不在 FV 则不 dispatch |
| **`SiliciumPkg.dsc.inc:503`** | `EmbeddedPkg/Drivers/DtPlatformDxe/DtPlatformDxe.inf` | 同上：**已构建、未入 FV、未发布** |

全树核对：`grep DtPlatformDtbLoaderLib|` 于 `Platforms/`+`Silicon/` 的 `.dsc`/`.dsc.inc` 仅命中 `SiliciumPkg.dsc.inc:323` 一处——**没有任何机型做过 loader 覆盖映射，无先例可抄**（`源码依据`）；覆盖语义（后定义胜出）为 EDK2 通用行为`理论兼容`，4b 必须以构建 map/链接结果验证实际生效映射，不得只看 DSC 文本。

### 1.3 FdtLib 本体

`Mu_Basecore/MdePkg/Library/BaseFdtLib/BaseFdtLib.inf`：`LIBRARY_CLASS = FdtLib`、`MODULE_TYPE = BASE`，源含 `FdtLib.c`、`LibFdtWrapper.c` 与 `libfdt/libfdt/fdt*.c`（含 `fdt_check.c`、`fdt_rw.c`）。判定：DXE 侧净化（`FdtOpenInto`/`FdtPack`/`FdtSetProp` 等）有库可用；`fdt_check_full` 是否经 wrapper 导出本次未逐函数核对，沿用设计稿/移植计划「自声明原型」处置，4b 落码时以头文件实查为准（`未知`，主机侧可解）。

## 2. FDF 审计（`Platforms/Xiaomi/onyxPkg/onyx.fdf`，136 行）

### 2.1 相关段逐行

| 行 | 原文摘录 | 现状判定 |
|---|---|---|
| 21–28 | `[FD.SILICIUM_UEFI]`，`Size = $(FD_SIZE)\|gArmTokenSpaceGuid.PcdFdSize`，`BlockSize = 0x1000` | FD 尺寸由 PCD/构建变量决定（设计稿：3 MiB） |
| 61–84 | `[FV.FvMain]`；82 `!include Include/APRIORI.inc`、83 `!include Include/DXE.inc`、84 `!include Include/RAW.inc` | dispatch 排序与 FV 内容主体在这三个 include |
| 87 | `INF SiliciumPkg/Drivers/RamManagerDxe/RamManagerDxe.inf` | 已启用（所有权风险窗口，设计稿 §3.1） |
| 90–91 | `SmbiosDxe.inf` / `SmBiosTableDxe.inf` | 已启用，与 DT 无关 |
| 93–96 | `# ACPI` / `#INF MdeModulePkg/Universal/Acpi/AcpiTableDxe/AcpiTableDxe.inf` / `#INF MdeModulePkg/Universal/Acpi/AcpiPlatformDxe/AcpiPlatformDxe.inf` / `#INF RuleOverride = ACPITABLE onyx/AcpiTables.inf` | **ACPI 三件套全注释**；且表文件不存在，取消注释也无表可发 |
| 98–99 | `# IORT DT` / `INF QcomPkg/Drivers/IortDtDxe/IortDtDxe.inf` | **IortDtDxe 已启用**（FV 入口在此；排序在 APRIORI，§4.2） |
| 101–106 | `# Device Tree` / `#INF EmbeddedPkg/Drivers/DtPlatformDxe/DtPlatformDxe.inf`（102）/ `#FILE FREEFORM = 25462CDA-221F-47DF-AC1D-259CFAA4E326 {`（103）/ `#  SECTION RAW = onyxPkg/FdtBlob/sm8735-xiaomi-onyx.dtb`（104）/ `#  SECTION UI = "DeviceTreeBlob"`（105）/ `#}`（106） | **DtPlatformDxe 与 DTB FREEFORM 全注释**；GUID 即 `gDtPlatformDefaultDtbFileGuid`（`Mu_Basecore/EmbeddedPkg/EmbeddedPkg.dec:60`、`Include/Guid/DtPlatformDefaultDtbFile.h:11–12`，`源码依据`）；`onyxPkg/FdtBlob/` 目录及该 `.dtb` **不存在**（实查），取消注释不能构建 |
| 108 | `!include QcomPkg/Extra.fdf.inc` | 该文件内无 DtPlatform/ACPI/Iort/FREEFORM-DTB 命中（grep 实查） |
| 128–136 | `[FV.FVMAIN_COMPACT]`：`INF SiliciumPkg/Sec/Sec.inf`（128）、GUIDED 压缩 FVMAIN、137 行起 `!include SiliciumPkg/Common.fdf.inc`（136） | SEC 与压缩层；与 DT 发布无直接关系 |

`Include/RAW.inc` 全为面板 XML/`SecParti.cfg`/`uefipil.cfg` 的 FREEFORM（GUID 各异），**无 DTB FREEFORM**（实查）——静态验收「FD 不含 `25462CDA-…` 段」当前应为真，4b 后仍须保持。

### 2.2 先例对照 nuwa（`源码依据`）

`Platforms/Xiaomi/nuwaPkg/nuwa.fdf:94–96` ACPI 三件套同样注释；`:102` `INF EmbeddedPkg/Drivers/DtPlatformDxe/DtPlatformDxe.inf` **已启用**；`:103–104` FREEFORM `25462CDA-…` + `SECTION RAW = nuwaPkg/FdtBlob/sm8550-xiaomi-nuwa.dtb` **已启用**。判定同设计稿 §1.3：nuwa 是「stock 驱动 + Default loader + 静态板级 DTB」形态，且必然承受 §3 的 NV 变量写与 pool 副本——onyx 无合格静态板级树，不能照抄；且 nuwa 的实际变量后端行为不能外推到 onyx（`未知`）。

### 2.3 构建产物侧证（只读列目录/文本，未运行）

- `Build/onyxPkg/RELEASE_CLANGPDB/AARCH64/DtPlatformDxe.efi` 存在，5,632 B；`.../EmbeddedPkg/Library/DxeDtPlatformDtbLoaderLibDefault/` 构建目录存在——组件与 Default loader 确被构建。
- `Build/.../FV/FVMAIN.Fv.txt`：`EFI_FV_TOTAL_SIZE = 0x67e000`、`EFI_FV_TAKEN_SIZE = 0x67da28`（未压缩 FV 几乎填满，压缩后入 3 MiB FD，`SILICIUM_UEFI.fd` 3,145,728 B）；其中含 IortDtDxe FILE_GUID `17F55A7F-DDB8-4152-A280-E3984B6EEA94`（:95，`Guid.xref:50` 对应 `IortDtDxe`），**不含** DtPlatformDxe FILE_GUID `FC097B3C-2EBD-4A75-A3DA-121DCAB365CC`、不含 FREEFORM GUID `25462CDA-…`（grep 实查）。
- 判定：**「构建了」≠「发布了」**在此有产物级证据；FV 余量对新增驱动（stock 5.6 KB 级或自备最小驱动同量级）大概率可容，但压缩后余量须 4b 构建实测（`未知`，设计稿 §7 Q8 部分可解：模块本体小，HII 字符串/表单另计）。

## 3. stock DtPlatformDxe 源码审计（D-DT-1 输入）

对象：`Mu_Basecore/EmbeddedPkg/Drivers/DtPlatformDxe/{DtPlatformDxe.c,DtPlatformDxe.h,DtPlatformDxe.inf,DtPlatformHii.vfr}` + `Mu_Basecore/EmbeddedPkg/Include/Library/DtPlatformDtbLoaderLib.h` + Default loader `Mu_Basecore/EmbeddedPkg/Library/DxeDtPlatformDtbLoaderLibDefault/DxeDtPlatformDtbLoaderLibDefault.c`。版本即构建树锁定子模块 `e6a6ed8…`。

### 3.1 INF 声明

| 文件:行 | 原文摘录 | 判定 |
|---|---|---|
| `DtPlatformDxe.inf:12–15` | `FILE_GUID = FC097B3C-2EBD-4A75-A3DA-121DCAB365CC`、`MODULE_TYPE = DXE_DRIVER`、`ENTRY_POINT = DtPlatformDxeEntryPoint` | — |
| `DtPlatformDxe.inf:17–20` | `[Sources] DtPlatformDxe.c / DtPlatformHii.vfr / DtPlatformHii.uni` | HII 表单随驱动编译 |
| `DtPlatformDxe.inf:27–35` | `[LibraryClasses] BaseLib, DebugLib, DtPlatformDtbLoaderLib, HiiLib, MemoryAllocationLib, UefiBootServicesTableLib, UefiDriverEntryPoint, UefiRuntimeServicesTableLib` | loader 库在此被消费；无 FdtLib（驱动本体不解析 DT） |
| `DtPlatformDxe.inf:37–41` | `[Guids] gDtPlatformFormSetGuid, gDtPlatformDefaultDtbFileGuid, gEdkiiPlatformHasAcpiGuid, gFdtTableGuid` | — |
| `DtPlatformDxe.inf:43–44` | `[Pcd] gEmbeddedTokenSpaceGuid.PcdDefaultDtPref` | 唯一 PCD |
| `DtPlatformDxe.inf:46–48` | `[Depex] gEfiVariableArchProtocolGuid AND gEfiVariableWriteArchProtocolGuid` | **dispatch 前置是变量协议（含写）**——变量子系统未就绪则驱动根本不跑；排序上必然晚于 VariableRuntimeDxe |

### 3.2 偏好变量与默认值

- `DtPlatformDxe.h:14–17`：`DT_ACPI_SELECT_DT 0x0`、`DT_ACPI_SELECT_ACPI 0x1`、`DT_ACPI_VARIABLE_NAME L"DtAcpiPref"`；`DtPlatformHii.vfr:18–31`：`efivarstore DT_ACPI_VARSTORE_DATA, name = DtAcpiPref`，oneof 默认选项为 DT。
- `Mu_Basecore/EmbeddedPkg/EmbeddedPkg.dec:189`：`gEmbeddedTokenSpaceGuid.PcdDefaultDtPref|TRUE|BOOLEAN|0x0000059`；继承链与 onyx.dsc 内**无覆盖**（grep 实查，§1.1）。判定：变量缺失时默认偏好 **DT**（`源码依据`）——设计稿 §2.5 风险 (a)「默认值偏向 ACPI」在锁定版**不成立**。
- 但变量**已存在且为 ACPI** 时驱动遵从变量（`DtPlatformDxe.c:134–150` 只在 GetVariable 失败时用 PCD 默认）：若设备变量库中已有 `DtAcpiPref=ACPI`（来源`未知`，RAM-only 前提下不应预设），DT 不发布且症状隐蔽。4c 配置表枚举须覆盖此情形。

### 3.3 入口逻辑逐段（`DtPlatformDxe.c:106–245`）

| 行 | 行为（原文要点） | 与设计稿的差距 |
|---|---|---|
| 119–120 | `Dtb = NULL; Status = DtPlatformLoadDtb (&Dtb, &DtbSize);` | `DtbSize` 此后**从未被使用**；驱动不校验 DTB 内容/大小，校验全在 loader |
| 121–128 | loader 失败：`DEBUG_WARN "...no DTB blob could be loaded, defaulting to ACPI..."`；`DtAcpiPref.Pref = DT_ACPI_SELECT_ACPI;` | **fail-open**：设计稿 fail-closed（不发 DT）在此被改写为「转 ACPI」 |
| 133–150 | loader 成功才 `gRT->GetVariable(DT_ACPI_VARIABLE_NAME, &gDtPlatformFormSetGuid, ...)`；失败则按 `PcdGetBool (PcdDefaultDtPref)` 选 DT/ACPI | 读变量本身无副作用；问题在下行写回 |
| 153–167 | 偏好值非法（非 0 非 1）→ 按 PCD 默认重选，`Status = EFI_INVALID_PARAMETER; // trigger setvar below` | 非法值也触发写变量 |
| **172–183** | `if (EFI_ERROR (Status)) { Status = gRT->SetVariable (DT_ACPI_VARIABLE_NAME, &gDtPlatformFormSetGuid, EFI_VARIABLE_NON_VOLATILE \| EFI_VARIABLE_BOOTSERVICE_ACCESS, sizeof (DtAcpiPref), &DtAcpiPref); if (EFI_ERROR (Status)) goto FreeDtb; }` | **核心硬伤**：变量缺失/非法/loader 失败三种情形都写 NV 变量；且**写失败则跳 FreeDtb、DT 不发布**——变量后端故障可阻断 DT 发布。是否真落盘取决于 VariableRuntimeDxe 后端与厂商变量驱动，`未知`；RAM-only 探针不得依赖「大概不落盘」 |
| 185–203 | 偏好 ACPI：`InstallMultipleProtocolInterfaces(&ImageHandle, &gEdkiiPlatformHasAcpiGuid, NULL, NULL)` | 本树 `MdeModulePkg/Universal/Acpi/AcpiPlatformDxe/AcpiPlatformDxe.inf:45–46` 的 Depex 仅 `gEfiAcpiTableProtocolGuid`，`grep PlatformHasAcpi` 于 `MdeModulePkg/Universal/Acpi/` **无命中**——即锁定版 AcpiPlatformDxe **不以该空协议为门禁**（与上游旧语义不同，`源码依据`）。当前 ACPI 驱动不在 FV 故无实际后果；但「装了空协议 = ACPI 放行/不装 = 抑制」的心智模型在本树不成立，抑制 ACPI 只能靠不入 FV + 4c 枚举 |
| 204–217 | 偏好 DT：`Status = gBS->InstallConfigurationTable (&gFdtTableGuid, Dtb);`（注释称 copy，代码**不复制**，原样发布 loader 指针） | 发布指针的内存类型完全由 loader 分配决定（§3.4）；`gFdtTableGuid = {0xb1b621d5, 0xf19c, 0x41a5, {0x83,0x0b,0xd9,0x15,0x2c,0x69,0xaa,0xe0}}`（`Mu_Basecore/MdePkg/MdePkg.dec:634`），即 Linux `EFI_DTB_TABLE_GUID` |
| 226–237 | `if (Dtb == NULL) return EFI_SUCCESS;` 否则 `return InstallHiiPages ();`（HII 失败不撤销已装配置表/协议，注释明言） | HII 安装需要 HII 数据库就绪；Depex 未声明 HII 依赖——若 dispatch 早于 HiiDatabaseDxe，`HiiAddPackages` 失败仅使驱动返回错误、DT 表保留（`理论兼容`，以 HiiLib 实现为准，未逐行核）。对探针判据的影响：驱动返回码 ≠ DT 是否发布，4c 必须查配置表本身 |
| 239–244 | `FreeDtb: if (Dtb != NULL) FreePool (Dtb); return Status;` | **pool 契约的另一半**：所有错误路径按 pool 释放 |

### 3.4 loader 契约与 Default 实现

- 头文件 `DtPlatformDtbLoaderLib.h:13–30`：`Return a pool allocated copy of the DTB image...`，签名 `EFI_STATUS EFIAPI DtPlatformLoadDtb (OUT VOID **Dtb, OUT UINTN *DtbSize)`，失败码 `EFI_NOT_FOUND`/`EFI_OUT_OF_RESOURCES`。设计稿 §2.3 伪代码签名与此一致（`源码依据`），但其 `AllocatePages (EfiACPIReclaimMemory, Pages)` 与 pool 契约冲突。
- Default 实现 `DxeDtPlatformDtbLoaderLibDefault.c:39–58`：`GetSectionFromAnyFv (&gDtPlatformDefaultDtbFileGuid, EFI_SECTION_RAW, 0, &OrigDtb, &OrigDtbSize)` 取 FV 静态段，失败返回 `EFI_NOT_FOUND`；`AllocateCopyPool (OrigDtbSize, OrigDtb)` 复制。`AllocateCopyPool`→pool→`EfiBootServicesData`（`Mu_Basecore/MdePkg/Library/UefiMemoryAllocationLib/MemoryAllocationLib.c:385–402` 注释与实现，`源码依据`）。
- 判定：stock 形态下发布 DT 副本必然在 BootServices 页，`ExitBootServices` 后可被内核回收——设计稿 §3.2 明令禁止。nuwa 等既有形态能启动 Linux，靠的应是 stub 在 EBS 前已消费/复制 DT（`理论兼容`），设计稿 §3.4.5 已声明不依赖此未核对行为；本审计维持该立场。

### 3.5 小结：D-DT-1 三问的答案

| 设计稿 §2.5 审计项 | 锁定版答案 | 证据 |
|---|---|---|
| 默认偏好 | 变量缺失 → DT（`PcdDefaultDtPref=TRUE` 无覆盖）；变量已存 ACPI → 遵从 ACPI | `EmbeddedPkg.dec:189`；`DtPlatformDxe.c:134–150` |
| 变量写路径 | 缺失/非法/loader 失败 → NV `SetVariable`；写失败阻断 DT 发布 | `DtPlatformDxe.c:121–183` |
| DTB 分配/发布细节 | loader pool 契约；驱动不复制、不校验、`FreePool` 错误路径；`InstallConfigurationTable(&gFdtTableGuid, Dtb)` | `DtPlatformDtbLoaderLib.h:14`；`DtPlatformDxe.c:209,239–242` |

三项中后两项不可接受 → 按设计稿 §2.5 触发降级：**自备最小发布驱动**（或等价 fork）。

## 4. IortDtDxe 与 EnableACPIFallback

### 4.1 EnableACPIFallback（非 PCD）

- `Platforms/Xiaomi/onyxPkg/Library/ConfigurationMapLib/ConfigurationMapLib.c:45`：`{"EnableACPIFallback", 0x0},`（同表含 `EnableShell 0x1`、`NumCpus 0x8` 等厂商配置项，:5–47）。
- 它是 ConfigurationMap 条目、**不是 PCD**；在 `Silicon/`+`Platforms/` 开源 `.c/.h` 中 grep 仅见各机型 ConfigurationMapLib 的同名条目，**无开源消费者**——消费方应在厂商二进制驱动内（`未知`）。判定：`0x0` 与 DT 单发布路线一致，但不能据此断言厂商驱动不会自发发布 ACPI；4c 配置表枚举仍必需（设计稿 §4/§7 Q5 维持`未知`）。
- 相关 PCD 全表：`PcdDefaultDtPref=TRUE`（§3.2）；ACPI OEM 标识 PCD 三处（§1.2）；onyx.dsc 无 DT/ACPI PCD。4b 若走路线 A，`PcdDefaultDtPref` 不再被任何入 FV 模块消费，可不设；若走路线 B fork 保留 PCD，须在 onyx.dsc 显式固定 `TRUE` 防上游默认漂移。

### 4.2 IortDtDxe（已启用）

| 文件:行 | 原文摘录 | 判定 |
|---|---|---|
| `onyx.fdf:98–99` | `# IORT DT` / `INF QcomPkg/Drivers/IortDtDxe/IortDtDxe.inf` | FV 内 |
| `Platforms/Xiaomi/onyxPkg/Include/APRIORI.inc:1–4` | `APRIORI DXE { INF DxeMain.inf / INF Pcd.inf / INF QcomPkg/Drivers/IortDtDxe/IortDtDxe.inf` | **APRIORI 第 3 位**，DXE 极早期；远早于 VariableRuntimeDxe（APRIORI:56）与 HiiDatabaseDxe（APRIORI:79）——任何依赖变量/HII 的 DT 发布驱动必然在其后 dispatch，排序满足设计稿要求且无需改 APRIORI（路线 A 若无 Depex，须自行保证不早于它：入 FDF 尾部且不进 APRIORI 即可，`理论兼容`） |
| `Silicon/Qualcomm/QcomPkg/Drivers/IortDtDxe/IortDtDxe.inf` | `MODULE_TYPE = DXE_DRIVER`、`ENTRY_POINT = DiscoverDt`、库 `DebugLib/UefiDriverEntryPoint/UefiBootServicesTableLib/MemoryMapHelperLib/FdtLib`、`[Depex] TRUE` | 无条件早期运行；FdtLib 由继承映射供给（§1.2）——FdtLib 映射在当前构建已被实际消费 |
| `IortDtDxe.c:9` | `STATIC CHAR8 *XblDtMemoryName[] = {"DT BLOB", "XBL DT", "XBL_DT"};` | 按内存区名定位 |
| `IortDtDxe.c:49–57` | `for (i...) { LocateMemoryRegionByName (XblDtMemoryName[i], &XblDtRegion); }` 后 `if (!XblDtRegion.Address) return EFI_NOT_FOUND;` | **审计观察（非 4b 修复范围）**：循环不 break、不查状态，末次查找结果胜出；`XblDtRegion` 未初始化，末次查找失败时 `Address` 取值取决于 helper 语义（`未知`）。onyx 静态表区名为 `XBL_DT`（`MemoryMapLib.c:10`：`{"XBL_DT", 0x81A00000, 0x00040000, AddMem, MEM_RES, SYS_MEM_CAP, Reserv, WRITE_BACK_XN}`）恰为末项，故当前形态大概率命中；但此脆弱性应在 4c 探针以 DEBUG 标记（`Successfully Enabled UFS Cache Coherency`，:35）实证，不得假设 |
| `IortDtDxe.c:60–70` | 逐 4 字节扫描区内 `FdtCheckHeader`，首个命中即 `return ModifyDtIort (XblDt);` | 原地修改、只改首个命中树 |
| `IortDtDxe.c:17,26–29` | `FdtPathOffset (XblDt, "/soc/iort/NAMEDNODE_UFS_95MEM")`；`FdtSetProp (..., "CacheCoherency", &CpuToFdt32(1), 4)` | 与 ACPI IORT 表无关；`FdtSetProp` 原地扩写要求树内有 slack，失败仅 DEBUG 报错返回 `EFI_ABORTED`（:30–32） |
| 全文 | 无 `InstallConfigurationTable`、无 `gFdtTableGuid` | 不发布 DT 配置表（grep 实查） |

判定维持设计稿 §1.3：它证明 XBL DT 在 DXE 早期预期可达可写；与 x0 运行时 FDT 是否同一份`未知`；4b 复制净化须含幂等 IORT fixup。

## 5. 与设计方案的差距与 4b 改动清单

### 5.1 差距总表

| # | 设计稿要求 | 现状 | 差距等级 |
|---|---|---|---|
| G1 | FDF 启用 DtPlatformDxe INF、不加 FREEFORM（§2.2-1） | 两者全注释（`onyx.fdf:102–106`）；FREEFORM 指向不存在文件 | 启用动作本身一行；但 stock 驱动不可原样启用（G4–G6），故此项改为启用自备驱动 INF |
| G2 | DSC 覆盖 `DtPlatformDtbLoaderLib` 为 onyx 自备实现（§2.2-2） | 继承映射指向 Default（`SiliciumPkg.dsc.inc:323`）；全树无覆盖先例 | 映射落位可行（include 在前、本体 `[LibraryClasses]` 在后），生效须构建验证；路线 A 下此库类可整体不用，改为驱动内直接实现 |
| G3 | 自备 loader：读 SEC HOB→校验→保留页复制→净化→返回（§2.2-3/§2.3） | 不存在；SEC HOB 亦不存在（批次 2 未落） | 4b 主体工作量；依赖批次 2 扩展 HOB 定版 |
| G4 | fail-closed：失败不发 DT（§0.6） | stock fail-open 转 ACPI + 装空协议（`DtPlatformDxe.c:121–128,185–203`） | **阻断** stock 原样启用 |
| G5 | RAM-only 不写变量（§6） | stock 三情形 NV `SetVariable`，写失败阻断发布（:172–183） | **阻断** stock 原样启用 |
| G6 | 副本 ACPIReclaim/Reserved、禁 BootServices（§3.2） | stock pool 契约 + `FreePool`（头文件:14；`DtPlatformDxe.c:241`） | **阻断** stock 原样启用；自备驱动内自行分配即解 |
| G7 | ACPI 不发布、禁双发布（§0.1/§4） | ACPI 三件套注释、无表（`onyx.fdf:93–96`）；`EnableACPIFallback=0`（`ConfigurationMapLib.c:45`，消费者`未知`）；AcpiPlatformDxe 不以 PlatformHasAcpi 为门禁（§3.3） | 现状合规；保持注释 + 4c 枚举防厂商自发发布 |
| G8 | IortDtDxe 后复制、幂等 fixup（§2.4） | IortDtDxe APRIORI 第 3 位已启用（§4.2）；fixup 未实现 | 排序天然满足；fixup 随 G3 实现 |
| G9 | 静态验收：含发布模块、不含 FREEFORM DTB、loader 标记（§2.2-7） | 当前 FV 不含 DtPlatformDxe/FREEFORM（§2.3） | 4b 同步扩展验收脚本判据 |

### 5.2 4b 实现改动清单（设计，未落码；UNVERIFIED）

**路线 A（推荐）：自备最小发布驱动**

| # | 文件 | 改动 | 验收（静态） |
|---|---|---|---|
| A1 | 新增 `Platforms/Xiaomi/onyxPkg/Drivers/OnyxDtPublishDxe/{OnyxDtPublishDxe.c,.inf}`（路径为建议，落码时定） | 入口：读批次 2 扩展 HOB → 二次校验 → `AllocatePages(EfiACPIReclaimMemory)`（或 Reserved）复制 → `/chosen` 净化（设计稿 §2.4 策略表）→ IORT 幂等 fixup → `InstallConfigurationTable(&gFdtTableGuid, Copy)`；失败只 DEBUG 标记并返回错误，**不写变量、不装 ACPI 协议、不回退静态 DTB**。INF：`MODULE_TYPE=DXE_DRIVER`，库 `FdtLib/HobLib/MemoryAllocationLib/DebugLib/UefiBootServicesTableLib/UefiDriverEntryPoint`（均已继承映射，§1.2），Depex 不依赖变量/HII | 代码审查对照 §2.4 策略表逐行；host 单元测试（mock HOB/FDT） |
| A2 | `Platforms/Xiaomi/onyxPkg/onyx.dsc` `[Components]`（74–78） | 新增自备驱动 INF 一行；**不**新增 `DtPlatformDtbLoaderLib` 覆盖（路线 A 不用该库类；继承的 Default 映射无人消费则不链接，`理论兼容`，以 map 验证）；`FdtLib` 不重复映射 | 构建通过；map 中无 `DxeDtPlatformDtbLoaderLibDefault`、无 `DtPlatformDxe` |
| A3 | `Platforms/Xiaomi/onyxPkg/onyx.fdf:101–106` | DT 段改为启用自备驱动 INF 一行；FREEFORM 段**保持注释**（建议加注「静态 DTB 禁作运行时 DT，见 DT_ACPI_PUBLICATION_DESIGN」防误启）；ACPI 三行（93–96）保持注释 | FV 清单含自备驱动 FILE_GUID、不含 `25462CDA-…`、不含 `FC097B3C-…`（stock DtPlatformDxe） |
| A4 | 排序 | 不进 APRIORI；FDF 尾部位置（现 101–106 处，在 RamManager/Smbios/IortDtDxe 之后）+ 无变量 Depex ⇒ dispatch 在 IortDtDxe（APRIORI 第 3）之后、hand-off 之前（`理论兼容`，4c 以 DEBUG 标记时序实证） | FDF/APRIORI 文本核对 |
| A5 | 主机验收脚本（扩展既有 accept 思路） | 新增判据：FV 含自备驱动、不含 FREEFORM DTB GUID、不含 stock DtPlatformDxe GUID、SEC guard 标记、发布驱动 DEBUG 标记字符串存在 | 脚本 PASS/FAIL 可复现 |

**路线 B（备选）：fork DtPlatformDxe**——复制 `EmbeddedPkg/Drivers/DtPlatformDxe` 到 onyxPkg 并删：变量读写（:133–183）、ACPI 分支（:185–203）、HII（:51–91,226–237 及 .vfr/.uni）、Depex 改 `TRUE` 或最小集；loader 契约改保留页分配 + 错误路径 `FreePages`。改动面与 A 等价且多背上游同步，**不推荐**；仅当团队希望保留 DtPlatform 命名/结构时考虑。DSC 覆盖映射在此路线下仍需要（`DtPlatformDtbLoaderLib|onyxPkg/Library/DxeDtPlatformDtbLoaderLibOnyx/...inf` 落在 `onyx.dsc:63–72` 的 `[LibraryClasses]` 内、include 之后），且必须以 map 证明覆盖生效。

**否决项**：stock INF 取消注释 + 自备 loader 覆盖映射（设计稿 §2.2 原案）——G4/G5/G6 三项与定版冲突，除非设计稿先行修订并接受 NV 写与 BootServices 副本，否则不落码。

### 5.3 依赖与顺序

- 4b 依赖批次 2 扩展 HOB（FDT 地址/大小/initrd 范围/结果码）定版后才能落 A1 的读取端；HOB 结构定义与读取端须同批审查（设计稿 §5 批次 2 判据）。
- 4b 静态验收不证明 DT 已发布；发布成立的最低证据仍是 4c RAM-only 探针 dump（配置表唯一 `EFI_DTB_TABLE_GUID`、无 ACPI RSDP、chosen 净化结果、副本描述符类型），须用户单独授权。
- FD/FV 余量：stock 模块 5,632 B 为量级参照；自备驱动 + FdtLib（IortDtDxe 已链接 FdtLib，增量主要是驱动本体）压缩后余量 4b 构建实测（`未知`）。

## 6. 未决问题（4a 后更新）

1. ~~Mu_Basecore 锁定版 DtPlatformDxe/默认 loader 行为~~ **已解**（§3）：默认偏好 DT；NV 写路径与 pool 契约触发 D-DT-1 降级路线 A。
2. x0 运行时 FDT 与 IortDtDxe 扫描的 XBL DT（`0x81A00000+0x40000`）是否同一份。`未知`（4c 探针；IortDtDxe 成功 DEBUG 标记可作旁证）
3. RamManager 是否尊重静态 Reserv 与 SEC 保留 HOB；GetMemoryMap 实测全表。`未知`（4c）
4. 厂商二进制是否自发发布 ACPI/改写 DT 配置表；`EnableACPIFallback` 消费者语义。`未知`（4c 配置表枚举）
5. 变量后端是否真落盘（影响 stock 方案的实际副作用评估，但路线 A 不依赖此答案）。`未知`
6. `FdtLib` wrapper 是否导出 `fdt_check_full` 等净化所需函数全集。`未知`（4b 落码前头文件实查，主机侧可解）
7. DSC 库覆盖映射的实际生效验证方法（map/链接符号）——路线 A 不需要，路线 B 必需。`理论兼容`，构建期验证
8. FD 压缩余量容纳自备驱动。`未知`（4b 构建实测）

## 7. 证据索引（文件:行速查）

- DSC：`Platforms/Xiaomi/onyxPkg/onyx.dsc:25,28,63–78`；`Silicon/Qualcomm/BonitoPkg/BonitoPkg.dsc.inc:25,34–35,59,61–65`；`Silicon/Qualcomm/QcomPkg/QcomPkg.dsc.inc:10,19,21–48`；`Silicon/Silicium/SiliciumPkg/SiliciumPkg.dsc.inc:32–33,124,184,316–317,322–323,496–498,503`。
- FDF：`Platforms/Xiaomi/onyxPkg/onyx.fdf:82–84,87,90–106,108,128–136`；`Platforms/Xiaomi/onyxPkg/Include/APRIORI.inc:1–4,56,79`；`Platforms/Xiaomi/nuwaPkg/nuwa.fdf:94–96,102–104`。
- stock 驱动：`Mu_Basecore/EmbeddedPkg/Drivers/DtPlatformDxe/DtPlatformDxe.c:119–245`、`.h:14–17`、`.inf:12–48`、`DtPlatformHii.vfr:18–31`；`Mu_Basecore/EmbeddedPkg/Include/Library/DtPlatformDtbLoaderLib.h:13–30`；`Mu_Basecore/EmbeddedPkg/Library/DxeDtPlatformDtbLoaderLibDefault/DxeDtPlatformDtbLoaderLibDefault.c:39–58`；`Mu_Basecore/EmbeddedPkg/EmbeddedPkg.dec:60,189`；`Mu_Basecore/MdePkg/MdePkg.dec:634`。
- Iort/配置：`Silicon/Qualcomm/QcomPkg/Drivers/IortDtDxe/IortDtDxe.c:9,17,26–35,49–70`；`Platforms/Xiaomi/onyxPkg/Library/ConfigurationMapLib/ConfigurationMapLib.c:45`；`Platforms/Xiaomi/onyxPkg/Library/MemoryMapLib/MemoryMapLib.c:10`。
- 产物：`Build/onyxPkg/RELEASE_CLANGPDB/AARCH64/DtPlatformDxe.efi`（5,632 B）；`Build/onyxPkg/RELEASE_CLANGPDB/FV/FVMAIN.Fv.txt:1–2,95`、`FV/Guid.xref:50`、`FV/SILICIUM_UEFI.fd`（3,145,728 B）。
- 版本：Mu-Silicium 构建树 HEAD `96d84de`；Mu_Basecore 子模块 `e6a6ed8c952a8562f220365c5a45259b2b105657`。

> 本审计不含代码补丁、不授权设备操作。下一步主机侧工作为批次 2 HOB 定版与 4b 路线 A 落码准备；4c/4d RAM-only 探针须用户单独明确授权并过 A 阶段门禁。
