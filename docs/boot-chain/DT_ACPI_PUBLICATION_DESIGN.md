# ONYX-LINUX：DT/ACPI 发布设计稿（DtPlatformDxe 启用 + 运行时 FDT 所有权）

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735，Adreno 825，16 GB RAM，HyperOS 3 / Android 16，内核 6.6.77 Android GKI）
- 日期：2026-12-24（Asia/Shanghai）；上游源码访问日期同日
- 性质：**UNVERIFIED 设计稿，只设计不改代码。** 云端只读文本研究：未接触设备，未执行 adb/fastboot，未刷写、未写任何分区，未运行克隆的上游代码，未装依赖、未构建，未登录账号。本文只新增本文件；文中伪代码/配置片段一律标注 `UNVERIFIED`，不得据此直接打包或上机。
- 前置阅读：[UEFI_FEASIBILITY_PHASE1.md](UEFI_FEASIBILITY_PHASE1.md)（下称「可行性报告」）、[PATCH_PORTING_PLAN.md](PATCH_PORTING_PLAN.md)（下称「移植计划」，批次 0–5）、[../nixos/INITRAMFS_USB_DESIGN.md](../nixos/INITRAMFS_USB_DESIGN.md) §6 假设表 A1–A3/A8（DT 发布、FDT/initrd 所有权、ramdisk 保留）。
- 证据等级：`已验证（本项目）`（交接资料只读采集）/ `已验证（第三方）`（公开仓库真机记录，本项目未复现）/ `源码依据`（2026-12-24 文本核对）/ `理论兼容` / `未知`。
- 红线：RAM-only 先行；不写关键分区、不改槽位、不重锁、不禁用 AVB/verity；一切上机探针需用户单独授权。公开免费路线。

## 0. 核心设计决策（先读）

1. **只发布 DT，不发布 ACPI。** Linux 路径（原厂 GKI 6.6.77 + vendor modules）是 DT 绑定；onyx 无 ACPI 表源、ACPI 完整性`未知`；双发布可能使 arm64 内核切到 ACPI 模式而 vendor 驱动不 probe（§4）。`EnableACPIFallback=0` 保持不变。
2. **DTB 来源：运行时 FDT 优先且为唯一生产来源；静态 DTB 禁止作运行时 DT。** 上游 `Resources/DTBs/onyx.dtb` 是 Tuna SoC 级树（`memory.reg` 全零、board-id 0），只能供 ABL 加载阶段 append 用途；注释里指向的 `onyxPkg/FdtBlob/sm8735-xiaomi-onyx.dtb` 在树中根本不存在（§1）。
3. **启用方式不是「取消注释」**：取消 FDF 注释只会让构建去找不存在的静态文件，且默认 loader 读的是 FV 内嵌静态 DTB，与运行时 FDT 无关。正确形态是：FDF 启用 `DtPlatformDxe` INF（不加 FREEFORM 静态段）+ **自备 `DtPlatformDtbLoaderLib` 实现**，从 SEC 记录的 HOB 取运行时 FDT、校验、**复制**到自有保留页、净化 `/chosen` 后交 DtPlatformDxe 以 `EFI_DTB_TABLE_GUID`（`gFdtTableGuid`）发布（§2）。若审计发现 stock DtPlatformDxe 的 DT/ACPI 偏好变量行为不可接受，降级为自备最小发布驱动（§2.5 决策点 D-DT-1）。
4. **FDT 所有权靠「复制 + 保留描述符」双保险，不靠原地祈祷。** SEC 只校验并记录（移植计划批次 2 的 0008 守卫），DXE 早期把 FDT 复制进 `EfiACPIReclaimMemory`（或 `EfiReservedMemoryType`）页并发布副本；原 FDT/initrd 区域另以内存描述符标 Reserved 兜底。`ExitBootServices` 后 BootServices 内存可被内核回收，发布指针不得指向 BootServices 页（§3）。
5. **`/chosen` 必须净化，禁止原样透传。** 运行时 FDT 的 `/chosen` 带 Android 的 `bootargs` 与 `linux,initrd-start/end`（指向 ABL 的 ramdisk，内容是否保留`未知`）。原样发布会让 Linux 拿到错误 cmdline 和/或错误 initrd。默认策略：删除 initrd 范围、按白名单重写 bootargs；initrd 改由 loader 以 LoadFile2/`initrd=` 正式加载（§2.4、§3.4）。
6. **fail-closed**：运行时 FDT 缺失/校验失败/复制失败时**不发布任何 DT**（尤其不回退静态 DTB），并留下可观测 DEBUG 标记；宁可明确失败，不可交一棵错的树给内核。

## 1. 现状证据表

### 1.1 DSC / FDF / 库映射（Mu-Silicium HEAD `96d84def…`，onyxPkg 最近 `97b11820…`，`源码依据`）

| 项 | 现状（文本实查） | 含义 |
|---|---|---|
| `onyxPkg/onyx.dsc` 本体 | 极薄：`!include BonitoPkg/BonitoPkg.dsc.inc`；`[LibraryClasses]` 仅 `MemoryMapLib`、`ConfigurationMapLib` 两项 onyx 专属映射；`[Components]` 仅一行被注释的 `#onyx/AcpiTables.inf` | onyx.dsc 自身**没有** DtPlatform/FdtLib 映射——背景表述「DSC 缺 DtPlatform 库」在此层成立 |
| 继承链库映射 | onyx → `BonitoPkg.dsc.inc` → `QcomPkg.dsc.inc` → `SiliciumPkg.dsc.inc`；后者第 322–323 行已映射 `FdtLib\|MdePkg/Library/BaseFdtLib` 与 `DtPlatformDtbLoaderLib\|EmbeddedPkg/Library/DxeDtPlatformDtbLoaderLibDefault` | **库映射其实已继承存在**，无需在 onyx.dsc 新增；但默认 loader 实现读 FV 静态 DTB（§2.1），对本设计不可用，须以 onyx 专属映射覆盖（DSC 后定义覆盖先定义，`理论兼容`，构建期验证） |
| 继承链组件 | `SiliciumPkg.dsc.inc` `[Components]` 含 `EmbeddedPkg/Drivers/DtPlatformDxe/DtPlatformDxe.inf`（约第 503 行）及 `AcpiPlatformDxe`/`AcpiTableDxe`/`BootGraphicsResourceTableDxe` | 这些模块**会被构建，但不在 FV 里就不会 dispatch**；「构建了」≠「发布了」。验收时不得以构建产物存在冒充发布成立 |
| `onyxPkg/onyx.fdf` ACPI 段 | 第 94–96 行 `AcpiTableDxe`/`AcpiPlatformDxe`/`RuleOverride = ACPITABLE onyx/AcpiTables.inf` 全注释；树中无 `onyx/AcpiTables.inf`、无 ACPI 表目录 | 无 ACPI 发布，且取消注释也无表可发 |
| `onyx.fdf` DT 段 | 第 102 行 `#INF EmbeddedPkg/Drivers/DtPlatformDxe/DtPlatformDxe.inf` 注释；第 103–105 行 FREEFORM 段（GUID `25462CDA-221F-47DF-AC1D-259CFAA4E326`，即 EDK2 `gDtPlatformDefaultDtbFileGuid`）注释，指向 `onyxPkg/FdtBlob/sm8735-xiaomi-onyx.dtb`，**该文件/目录在树中不存在** | 当前 UEFI **不发布 `EFI_DTB_TABLE_GUID`**；取消注释不能构建，更不能发布运行时 FDT |
| `onyx.fdf` 已启用相关项 | `RamManagerDxe`、`SmbiosDxe`+`SmBiosTableDxe`、**`IortDtDxe`（已启用）** | 见 §1.3：IortDtDxe 是原地改 XBL DT 的驱动，不是 ACPI IORT 表发布 |
| 子模块状态 | 本地克隆 `Mu_Basecore/` 为空（子模块未初始化），`EmbeddedPkg` 源码不在本地树内 | DtPlatformDxe/默认 loader 的确切行为只能引 EDK2 上游公开源码语义（`源码依据`，见 §8），Mu_Basecore 实际版本行为`未知`，实现前必须核对该子模块锁定版本 |

### 1.2 ACPI 表现状

| 项 | 现状 | 证据 |
|---|---|---|
| onyx ACPI 表源（ASL/`.inf`） | 不存在；onyxPkg 只有两个 Library，无表目录 | `源码依据` |
| `ConfigurationMapLib.c` | `{"EnableACPIFallback", 0x0}`（第 45 行） | `源码依据`；厂商配置层面 ACPI fallback 关闭，与 DT 路线一致 |
| Silicium-ACPI 仓库 | 有 `Platforms/Xiaomi`、`Silicon/Qualcomm` 路径参考，HEAD `5c65aab9…`；onyx 未接表 | `源码依据`（可行性报告 §6）；表完整性（DSDT 设备覆盖、_CRS/_PRT、电源方法）`未知` |
| 厂商 DXE 二进制是否自带 ACPI 发布 | Device-Binaries `onyx/` 内容本次未实查；厂商固件原路径（ABL→Android）不用 ACPI，UEFI 分区内厂商驱动是否发布 RSDP `未知` | `未知`；探针须枚举全部 configuration table 核对（§5），不能假设「我们不发就没人发」 |
| BonitoPkg PCD | `PcdAcpiDefaultOemTableId`/`PcdAcpiDefaultOemRevision\|0x8735` 已设 | `源码依据`；只是 OEM 标识 PCD，不构成表存在证据 |

### 1.3 DtPlatform 与 IortDtDxe 现状

- **DtPlatformDxe（EDK2 EmbeddedPkg）语义**（`源码依据`，上游公开源码/补丁说明）：DXE 驱动，经 `DtPlatformDtbLoaderLib` 的 `DtPlatformLoadDtb()` 取得 DTB，按 DT/ACPI 偏好（UEFI 变量 + HII 表单）二选一：偏好 DT 时以 `gFdtTableGuid`（即 Linux 所称 `EFI_DTB_TABLE_GUID`）`InstallConfigurationTable` 发布 DTB；偏好 ACPI 时安装 `gEdkiiPlatformHasAcpiGuid` 空协议，令 AcpiPlatformDxe 放行 ACPI 表。默认 loader 实现 `DxeDtPlatformDtbLoaderLibDefault` 从 FV 中按 `gDtPlatformDefaultDtbFileGuid`（`25462CDA-…`）取 FREEFORM RAW 段——**即静态内嵌 DTB 路径**。分配类型、偏好变量默认值、变量缺失时行为，须以 Mu_Basecore 锁定版本源码为准（`未知`，§7 Q1）。
- **同仓已启用先例**：`nuwaPkg`（Xiaomi 13 Pro SM8550，Active、Linux Boot ✅）的 fdf 已启用 DtPlatformDxe + FREEFORM 静态 `sm8550-xiaomi-nuwa.dtb`，ACPI 三件套同样注释（`源码依据`，文本实查）。这证明「DtPlatformDxe + 静态板级 DTB」是 Mu-Silicium 的既有 Linux 路径；但 nuwa 的 DTB 是主线板级树，onyx 没有等价物——onyx 的静态树是 SoC 级占位（§1.4），故不能照抄 nuwa 形态，只能借驱动、换 loader。
- **IortDtDxe（已启用，`Silicon/Qualcomm/QcomPkg/Drivers/IortDtDxe/IortDtDxe.c`）**：在静态内存表 `XBL_DT` 区（`0x81A00000+0x40000`）内逐 4 字节扫描 DT header，找到后**原地**给 `/soc/iort/NAMEDNODE_UFS_95MEM` 节点写 `CacheCoherency=1`。三点推论：(a) 它证明 XBL DT 在 DXE 阶段预期可达且可写（`源码依据`）；(b) 它改的是**原地 XBL DT**，与 x0 运行时 FDT 是否同一份`未知`——若本设计复制 x0 FDT 发布，须保证复制发生在 IortDtDxe 修改之后，或把等价 fixup 纳入净化步骤，否则 UFS coherency 修正丢失（§2.4）；(c) 它与 ACPI IORT 表无关，勿混淆。
- **SEC 现状**（`Silicon/Silicium/SiliciumPkg/Sec/Sec.c`）：`SecEntry(VOID)` 无参数、不用 x0；建静态 MMU/HOB（DXE Heap 区 HobConstructor、MemoryPeim、Stack/CPU HOB），无 FDT/initrd 校验、无保留。x0 在入口即丢失——保留运行时 x0 需要 BootShim 不动 x0（上游已满足，移植计划 0001）**且** SEC 入口汇编把 x0 传进 C（UniXNU 0008 的形态），缺一不可。

### 1.4 静态 DTB vs 运行时 FDT

| 维度 | 静态 `Resources/DTBs/onyx.dtb` | 运行时 FDT（ABL 经 x0 传入） |
|---|---|---|
| 大小/来源 | 483,524 B，blob `cf2744d5…`，2026-05-23 初始添加后未更新；同目录 `onyx.dts` 可读 | 846,401 B，交接资料只读采集（`已验证（本项目）`） |
| 内容 | Tuna SoC 级：`compatible="qcom,tuna"`、`qcom,msm-id=<0x28f 0x10000>`、`board-id=<0 0>`、**`memory.reg` 全零**、含 Adreno 825 节点；非完整板级 DT | 板级完整树：真实 memory、reserved-memory、`/chosen`（含 initrd 范围记录 `0xb5921000–0xb7ffeb18`，`已验证（第三方）`）、面板/触控/UFS 等板级节点 |
| 当前用途 | boot image append（`onyx.toml append_dtb=true`），供 ABL 加载阶段；不嵌入 FV | Android 正常启动的硬件描述；UEFI 路径下经 BootShim 保留 x0 传入（完整性`未知`） |
| 作 Linux DT 的判定 | **禁止**：DRAM=0 会让内核无内存可用；无 initrd 地址；板级外围缺失 | **唯一候选**：与原厂内核/vendor modules 配套；但 `/chosen` 须净化、所有权须保留（§2.4/§3） |
| 证据 | `源码依据` | 采集`已验证（本项目）`；UEFI 路径下 x0 指向它为`理论兼容`+部分`已验证（第三方）`（UniXNU 守卫 host-tested、硬件链未完整验证） |

补充：append DTB 与 x0 live FDT 哪个被 ABL 优先、ABL 是否以 append DTB 为基合并 dtbo 生成 x0 FDT，均`未知`（可行性报告 §4/§11）。本设计只依赖「x0 指向一棵可校验的板级 FDT」这一可探针证伪的假设，不依赖其生成方式。

## 2. DtPlatformDxe 启用方案

### 2.1 为什么默认路径不可用

取消 FDF 两处注释 + 补一个静态 DTB 文件，走的是 nuwa 形态：默认 loader 从 FV 取静态 DTB 发布。对 onyx 有三个硬伤：(1) 无合格静态板级 DTB（§1.4），把 `onyx.dtb` 塞进 FdtBlob 等于发布一棵 DRAM=0 的树；(2) FD 只有 3 MiB（`0xA7100000+0x300000`），846 KB 级 DTB 压缩后占用 FV 空间须核算（`未知`，可能挤爆）；(3) 静态树与运行时硬件状态（内存布局、reserved 区、面板批次、dtbo 合并结果）脱钩，OTA/批次差异即失效。故**只借 DtPlatformDxe 的发布机制，loader 换成运行时 FDT 实现**。

### 2.2 改动文件清单（设计，未落码）

| # | 文件 | 改动（UNVERIFIED 设计） | 依赖批次 |
|---|---|---|---|
| 1 | `Platforms/Xiaomi/onyxPkg/onyx.fdf` | 启用 `INF EmbeddedPkg/Drivers/DtPlatformDxe/DtPlatformDxe.inf` 一行；**不**启用 FREEFORM 静态段；ACPI 三行保持注释。dispatch 顺序：置于 IortDtDxe 之后、hand-off/loader 启动之前（DXE.inc 排序经验，移植计划批次 3） | 4 |
| 2 | `Platforms/Xiaomi/onyxPkg/onyx.dsc` | `[LibraryClasses]` 增加 onyx 专属覆盖映射 `DtPlatformDtbLoaderLib\|onyxPkg/Library/DxeDtPlatformDtbLoaderLibOnyx/...inf`（覆盖继承的 Default 实现）；FdtLib 映射已继承，无需重复（构建期以 map 文件核对实际生效映射） | 4（+批次 2 的 FdtLib/SEC 开关子集） |
| 3 | 新增 `onyxPkg/Library/DxeDtPlatformDtbLoaderLibOnyx/`（.c/.inf） | 实现 `DtPlatformLoadDtb()`：读 SEC HOB → 校验 → 分配保留页 → 复制 → 净化 `/chosen` → 返回副本指针/大小。伪代码见 §2.3 | 2、4 |
| 4 | `Silicon/Silicium/SiliciumPkg/Sec/`（0008 移植 + HOB 扩展） | SEC 入口保存 x0；OnyxHandoff fail-closed 校验（仅 `Kernel`/`XBL_DT` 保留区、先所有权后解引用）；发布扩展 HOB：FDT 地址/大小、initrd 范围、校验结果码。现有 UniXNU HOB 仅存 UINT64 Arg0（GUID `DAEE82E6-8090-4E72-BFB9-78C13CD4E359`），本设计要求扩展为结构体（新 GUID 或版本字段，UNVERIFIED） | 1、2 |
| 5 | `BootShim/BootShim.S` + 打包脚本 | 不动 x0；`text_offset` 打包后清零；`image_size=shim+FD`（移植计划批次 0/1 已定，本设计只消费其结论） | 0、1 |
| 6 | `onyxPkg/Library/MemoryMapLib/MemoryMapLib.c` | 原则上不改静态数值（无实测依据）；仅当探针证明 FDT/initrd 落在静态表未覆盖区时，才评审新增保留区条目。静态表关键区：`XBL_DT 0x81A00000+0x40000` Reserv、`Kernel 0xA8000000+0x10000000` Reserv XN、`UEFI_FD 0xA7100000+0x300000` BsData、`DXE_Heap 0xBAE40000+0x1D1C0000` Conv、`Display_Reserved 0xFC800000+0x2B00000` Reserv（`源码依据`） | 4（条件） |
| 7 | 主机侧验收脚本（扩展 `accept-onyx-image.py` 思路） | 新增静态判据：FD 内含 DtPlatformDxe 模块、**不含** FREEFORM DTB 段（防静态树误入）、SEC guard 标记存在、loader 库符号/标记存在 | 4 |

库依赖小结：`FdtLib`（BaseFdtLib，含 libfdt；注意 EDK2 未导出 `fdt_check_full` 包装，0008 以自声明原型解决，沿用）、`HobLib`（读 SEC HOB）、`MemoryAllocationLib`（保留页分配）、`DebugLib`（标记输出）。全部为 EDK2 标准库，无新增外部依赖（`理论兼容`）。

### 2.3 Loader 伪代码（UNVERIFIED）

```c
// UNVERIFIED 设计伪代码，未编译、未上机。DtPlatformLoadDtb 语义以
// Mu_Basecore 锁定版 EmbeddedPkg 头文件为准，实现前核对签名。
EFI_STATUS DtPlatformLoadDtb (OUT VOID **Dtb, OUT UINTN *DtbSize)
{
  HOB = GetFirstGuidHob (&gOnyxFdtHandoffHobGuid);   // SEC 批次2 发布
  if (HOB == NULL || HOB->Status != ACCEPTED)
    return EFI_NOT_FOUND;                            // fail-closed: 不发布
  // 二次校验（SEC 已校验，DXE 侧防 HOB 与内存不一致/已被踩踏）
  if (FdtCheckHeader (HOB->FdtAddr) < 0) return EFI_NOT_FOUND;
  Totalsize = FdtTotalSize (HOB->FdtAddr);
  if (Totalsize != HOB->FdtSize || Totalsize > 16MB) return EFI_NOT_FOUND;

  // 分配保留页：ExitBootServices 后仍存活的类型（§3.2）
  Pages = EFI_SIZE_TO_PAGES (Totalsize + FDT_FIXUP_SLACK); // slack 供 chosen 改写
  Copy = AllocatePages (EfiACPIReclaimMemory, Pages);      // 或 EfiReservedMemoryType
  if (Copy == NULL) return EFI_OUT_OF_RESOURCES;           // fail-closed
  CopyMem (Copy, HOB->FdtAddr, Totalsize);
  FdtOpenInto (Copy, Copy, Pages * EFI_PAGE_SIZE);         // 扩容以便改写

  SanitizeChosen (Copy);        // §2.4 策略表
  ApplyPlatformFixups (Copy);   // 如 IORT coherency（若复制源未含 IortDtDxe 修改）
  FdtPack (Copy);
  *Dtb = Copy; *DtbSize = FdtTotalSize (Copy);
  DEBUG (ONYX_DT_PUBLISHED marker + size + hash);          // 探针可观测
  return EFI_SUCCESS;
}
```

要点：复制源是 x0 运行时 FDT 原址；复制时机在 DXE dispatch 内 DtPlatformDxe 入口，须早于任何可能复用 `Kernel`/`XBL_DT` 区的分配（静态表已标 Reserv，RamManager 运行时行为`未知`，故越早越好，排序见 §5）。副本与原址此后解耦：原址被踩踏不再影响已发布 DT。

### 2.4 DTB 来源选择与 `/chosen` 净化策略

来源选择（定版规则）：

| 优先级 | 来源 | 条件 | 判定 |
|---|---|---|---|
| 1 | 运行时 FDT（x0） | SEC 守卫 ACCEPTED 且 DXE 二次校验通过 | 发布净化副本 |
| — | 运行时 FDT 缺失/被拒 | x0=0、不在保留区、header/全树校验失败、无 `/chosen` | **不发布**，DEBUG 标记区分拒绝原因；禁止静默降级 |
| 禁止 | 静态 `onyx.dtb` / FV FREEFORM | 任何情况 | 不作运行时 DT；仅保留 append 用途 |
| 未来可选 | loader 以 `devicetree`/`dtb=` 显式指定 DTB 文件（ESP/payload） | 仅当主线内核路线立项且有合格板级树时 | 届时与本发布并存须定优先级（§4），现阶段不实现 |

`/chosen` 净化策略表（对副本操作，原址不动）：

| 属性 | 策略 | 理由 |
|---|---|---|
| `linux,initrd-start/end` | **默认删除** | ABL ramdisk 内容保留`未知`，且多机型旁证为忽略/合并分区 ramdisk；Linux initrd 应由 loader 经 LoadFile2/`initrd=` 加载，EFI stub 会自行写入正确范围。仅当「payload 即 initrd」被内容标记探针证实（INITRAMFS_USB_DESIGN A3）时，才改为保留并同时做 §3.3 的 initrd 保留 |
| `bootargs` | **白名单重写**：丢弃 `androidboot.*` 等 Android 参数；写入 Linux 最小集（console/loglevel 等由 loader cmdline 为主，此处只放兜底）。loader cmdline 与 chosen bootargs 的合并/覆盖语义以 stub 行为为准（`理论兼容`：stub 以 loader 传入 cmdline 覆盖/合并，须核对目标内核版本） | 防 Android 参数污染 Linux；cmdline 可控性本身是假设 A4（`未知`） |
| `kaslr-seed` | 删除（或由固件重生成） | 原值经 Android 路径生成，复用降低熵质量；stub 可自行处理（`理论兼容`） |
| `rng-seed`（若有） | 删除 | 同上；且不应把 ABL 种子原样暴露给新 OS 会话 |
| `stdout-path`、板级 chosen 属性 | 保留 | 硬件事实，非会话状态 |
| `/memory`、`reserved-memory` | 保留原值，**不**以静态表数值改写；与 GetMemoryMap 描述符的一致性靠探针核对（§3.2） | 运行时树是内存事实来源；两边不一致时先查 RamManager，而非改树掩盖 |
| IORT coherency fixup | 若副本 `/soc/iort/NAMEDNODE_UFS_95MEM` 无 `CacheCoherency=1`，补写（与 IortDtDxe 等价） | 防复制源（x0 FDT）与 IortDtDxe 修改对象（XBL_DT 扫描结果）不是同一份时修正丢失；是否同一份`未知`，补写幂等 |

initrd 范围处理（与 chosen 策略联动）：SEC 守卫现要求 FDT 必须带 initrd 范围否则拒绝 handoff（0008 fail-closed）。本设计保留该校验作为「ABL 交接完整性」信号，但**校验通过 ≠ 采用该 initrd**：范围记录进 HOB 供诊断与保留决策，chosen 中默认删除。张力提示：若本机 ABL 不写 initrd 范围，守卫会把可启动路径误杀（移植计划 §2 0008 行已标注）；探针须能区分「守卫拒绝」与「未执行」（DEBUG 标记），不得默默放宽守卫。

### 2.5 决策点 D-DT-1：stock DtPlatformDxe vs 自备发布驱动

stock 驱动带 HII 表单与 DT/ACPI 偏好 UEFI 变量。风险：(a) 变量缺失时默认值若偏向 ACPI，则 DT 不发布且原因隐蔽；(b) 变量读写触及 `uefivarstore`——RAM-only 探针的前提是「什么都没写」，读变量无碍，但任何路径写变量都破坏该前提（可行性报告 §5.2 持久化副作用`未知`）；(c) HII 依赖增加 dispatch 面。处置：实现前审计 Mu_Basecore 锁定版 DtPlatformDxe 源码三项——默认偏好、变量写路径、DTB 分配/发布细节；任一不可接受则改自备最小驱动 `OnyxDtPublishDxe`（只做 §2.3 + InstallConfigurationTable，无 HII、无变量、无 ACPI 分支），DtPlatformDxe 不入 FV。此决策不改变 §0 其余结论。

## 3. FDT 所有权 / 保留设计

### 3.1 交接链与每跳的所有权

```text
ABL ──x0=FDT, /chosen initrd──▶ BootShim（不动 x0, text_offset=0, image_size=shim+FD）
  ──▶ SEC 入口（保存 x0 → OnyxHandoff 校验 → 扩展 HOB；静态 MMU/HOB）
  ──▶ PrePi/PEI（RamManager 运行时 RAM 扩展 —— 最大踩踏风险窗口）
  ──▶ DXE: IortDtDxe（原地改 XBL DT）→ DtPlatformDxe+OnyxLoader（复制+净化+发布副本）
  ──▶ BDS/hand-off → loader（systemd-boot/rEFInd；可选 devicetree 覆盖，本设计不用）
  ──▶ Linux EFI stub（读 EFI_DTB_TABLE_GUID → 写 chosen: cmdline/initrd/uefi 内存图 → ExitBootServices）
  ──▶ 内核 proper（x0=stub 整理后的 DT；按 EFI 内存图回收 BootServices 页）
```

每跳所有权规则：

- **BootShim**：只保证 x0 原样、FD 拷贝不覆盖 FDT/initrd 区（拷贝目标 `0xA7100000+0x300000` 与 Kernel 区 `0xA8000000+`、initrd 记录区 `0xb5921000+` 不重叠，`源码依据`+`已验证（第三方）`；overlap 双向拷贝为批次 1 内容）。
- **SEC**：先所有权后解引用——先用静态内存表证明 x0 落在 `Kernel`/`XBL_DT` 保留区内，才读 header；校验全树与 initrd 范围；只记录不复制（SEC 阶段分配器未就绪，复制放 DXE）。SEC 静态 MMU 映射须覆盖 FDT/initrd 区为可读（静态表 Reserv 区 WRITE_BACK_XN，`源码依据`；实际页表属性`未知`）。
- **PEI/RamManager**：运行时 RAM 扩展不得把 FDT/initrd 所在页标为 conventional 供分配。静态表已把 `Kernel`/`XBL_DT` 标 Reserv，但 RamManager 依据 `EFI_RAMPARTITION_PROTOCOL` 扩展整机 RAM 时是否尊重静态保留，`未知`——这是所有权未解的核心（可行性报告 §5/§9.1 障碍 2）。设计要求：SEC 以 `BuildMemoryAllocationHob`/`BuildResourceDescriptorHob`（UNVERIFIED，机制待核对 PrePi 语义）为 FDT+initrd 范围预声明保留，使 DXE 核心初始化内存图时即带 Reserved 描述符；RamManager 若覆盖之，探针内存图 dump 必须能暴露（§5）。
- **DXE loader**：复制即取得所有权；副本页类型见 §3.2；发布后不再修改副本（loader/stub 的 chosen 改写由 stub 对其自有副本进行，`理论兼容`）。
- **loader**：不使用 `devicetree` 覆盖项时，systemd-boot 透传固件 DT 配置表（`理论兼容`）；若 loader 配置误带 dtb 文件，将静默替换运行时树——hand-off 配置审查列为静态验收项。

### 3.2 GetMemoryMap 描述符期望表

下表是探针验收的目标形态（UNVERIFIED 期望，非实测）；任一行不符即定位对应阶段，不带病进内核。

| 区域 | 期望 EFI 类型 | 属性要点 | 理由 |
|---|---|---|---|
| 发布 DT 副本 | `EfiACPIReclaimMemory`（首选）或 `EfiReservedMemoryType` | 页对齐；ExitBootServices 后存活 | ACPIReclaim 在内核读完 DT 后可回收，语义贴合；Reserved 更保守但永久占内存（<1 MiB，可接受）。**禁止** `EfiBootServicesData/Code`、`EfiConventionalMemory` |
| 原 FDT 区 / `XBL_DT` | `EfiReservedMemoryType` | 与静态表 Reserv 一致 | 复制前防踩踏；复制后仍保留防 IortDtDxe/厂商驱动再访问 |
| initrd 区（若采用 ABL ramdisk） | `EfiReservedMemoryType` 或 ACPIReclaim | 范围与 HOB 记录一致、512 B 对齐（0008 校验） | 内核解包前不得被分配器复用；约 39 MiB 量级（记录范围推算） |
| initrd（loader LoadFile2 路径） | loader/stub 分配，类型由其决定 | — | 正式路径；chosen 范围由 stub 写入，与 ABL 范围无关 |
| UEFI FD `0xA7100000+0x300000` | BootServicesCode/Data（静态表 BsData） | ExitBootServices 后可回收 | 固件本体不需存活；但注意 FD 内若含 FREEFORM DTB 则 DT 指针指向此处——本设计无 FREEFORM，天然规避 |
| DXE Heap | Conventional 为主（静态表 Conv） | — | 分配器 arena；DT 副本从中分配但类型须为上行保留类型，不得是普通 pool |
| Display_Reserved / 帧缓冲 | Reserved | 与 simple-framebuffer 节点（如有）一致 | GOP 交接与 ramoops/splash 重叠红线（INITRAMFS_USB_DESIGN §4.2） |
| ramoops 保留区 | Reserved | 与 DT reserved-memory 一致 | 假设 A8；位置`未知`待 DT 解包 |
| Runtime Services 区（VariableRuntime 等） | RuntimeServicesCode/Data + `EFI_MEMORY_RUNTIME` | SetVirtualAddressMap 后仍有效 | DT 副本**不**需要 runtime 属性（物理地址经配置表传递，stub 在 EBS 前消费） |

### 3.3 ExitBootServices 前后

- **EBS 前**：stub 读配置表 DT、分配自有 DT 缓冲并写入 chosen（cmdline、initrd 范围、EFI 内存图/系统表指针等 `linux,uefi-*` 属性）、调用 GetMemoryMap 并处理 map key 失效重试、最后 ExitBootServices。固件侧义务：DT 副本在 stub 读取完成前内容稳定；内存图在最后一次 GetMemoryMap 后无驱动再分配（EBS 通知回调中分配内存是经典坑，厂商驱动行为`未知`）。
- **EBS 后**：BootServices 页归内核回收；Reserved/ACPIReclaim/NVS/Runtime 页存活。DT 副本若为 ACPIReclaim，内核 unflatten 后回收；initrd 区在解包后释放。厂商驱动的 EBS 回调（如 UsbConfigDxe IOMMU Detach 补丁暗示的退出 quirk）可能 quiesce 硬件或反之，`未知`，属可行性报告 C 阶段验证项，不在本设计内解决，但 DT 发布不得依赖 EBS 回调做最后修正——发布内容在 DXE 阶段即定版。
- **失败语义**：EBS 失败（map key 过期）由 stub 重试 GetMemoryMap+EBS，固件无需动作；EBS 后无回头路，DT 错误只能靠下次启动修正——故 §5 探针先以诊断驱动 dump 配置表/内存图/DT 哈希，再允许真启动内核。

### 3.4 Linux EFI stub 期望（对固件的契约）

`理论兼容`（arm64 stub 通用语义，目标内核 6.6.77 GKI 的 stub 配置`未知`，须核对 `CONFIG_EFI_STUB` 等）：

1. 配置表存在 `EFI_DTB_TABLE_GUID` 指向有效 FDT（magic、totalsize、结构完整）；无此表且无 ACPI 时 stub 无硬件描述可用（或仅空树），vendor 驱动不 probe。
2. DT 的 `/memory` 与 EFI 内存图大体一致；reserved-memory 与内存图 Reserved 描述符不矛盾——矛盾时内核以内存图 + reserved-memory 并集保留，错误保留会浪费或踩踏，探针须交叉核对。
3. chosen initrd：stub 以 LoadFile2 initrd 为准写入范围；无 LoadFile2 时 chosen 既有范围可能被内核直接采用——这正是 §2.4 默认删除 ABL 范围的原因。
4. cmdline：loader 传入参数经 stub 写入 chosen bootargs；固件预置 bootargs 的命运（覆盖/合并）依 stub 版本，固件侧只放兜底、不放关键参数。
5. DT 副本内存类型：即使 stub 自行复制 DT（部分版本行为），固件仍按 §3.2 保留类型发布——不依赖 stub 复制这一未核对行为。

## 4. ACPI 与 DT 双发布取舍

| 维度 | DT 单发布（本设计） | ACPI 单发布 | 双发布 |
|---|---|---|---|
| 与原厂内核匹配 | vendor modules 以 OF compatible probe，运行时 FDT 即其原生描述（`已验证（本项目）`采集 + `理论兼容`） | qcom vendor 驱动无 ACPI probe 路径预期；主线驱动亦缺 SM8735 板级 ACPI 描述 | 内核二选一，另一份成摆设且可能选错 |
| 表/树来源 | 运行时 FDT 现成 | onyx 无表源；Silicium-ACPI 完整性`未知`，从零补 DSDT 设备树等价于新移植 | 两份都要维护一致性 |
| 内核模式选择 | 无 RSDP → DT 模式确定 | 有 RSDP → ACPI 模式 | arm64：RSDP 存在且未 `acpi=off` 时倾向 ACPI 模式，DT 仅 chosen 被读（`理论兼容`，stub/内核版本相关）；vendor 驱动可能整体不 probe 且症状隐蔽 |
| 厂商固件信号 | `EnableACPIFallback=0` 与 DT 路线一致 | 与厂商配置相悖 | DtPlatformDxe 的设计本意即二选一互斥（PlatformHasAcpi 空协议机制），双发布违背其语义 |
| Windows 路径 | 不支持（Status 已标 Windows Boot ❌） | Windows 需要 ACPI | 未来若立项 Windows，再以偏好变量/构建变体切换，**不在同一镜像双发** |
| 风险 | DT 净化/所有权未解（本设计处理） | 表缺失/错误 → probe 全灭或电源方法异常 | 模式误选 + 双份描述不一致，排障最难 |

结论：**DT 单发布**；固件不得发布 ACPI RSDP 配置表；探针枚举配置表时若发现厂商驱动自发发布 ACPI，须定位并抑制（或以 `acpi=off` 作为临时探针手段并记录为缺陷），不得默认双发布可接受。ACPI 路线仅保留为未来独立立项（主线内核/Windows），届时以构建变体或 DtPlatform 偏好机制切换，并重新评估表完整性。

## 5. 与补丁批次映射表（移植计划批次 0–5）

本设计主体落在**批次 4**（DT/ACPI 发布，后置未解项），前置依赖批次 0–3，批次 5 无关。批次 4 内部再分 4a–4e 子步，每步标注静态可验 / 须 RAM-only 探针。所有上机步均须用户单独授权并过可行性报告 A 阶段门禁；本文不授权。

| 批次/子步 | 内容（对应本文） | 验收判据 | 静态可验 | 须 RAM-only 探针 |
|---|---|---|---|---|
| 0 打包约束 | `kernel_compression=none`、打包后清零 text_offset、记录 shim 尺寸（§3.1 前提） | `accept-onyx-image.py` 全 PASS、boot.json 原值=FD_BASE | ✅ | — |
| 1 BootShim | 0001 image_size + 0007 overlap/cache，确认不写 x0 | 脚本 PASS + 源码核对不写 x0 + host 测试 | ✅ | 执行到 SEC 的时间线证据（A 阶段） |
| 2 SEC 守卫 | 0008+0009 子集；**本设计新增**：扩展 HOB（FDT 地址/大小/initrd 范围/结果码） | FD 含 guard 标记、DSC 开关未漏传、host 测试；HOB 结构定义与 loader 读取端一致（代码审查） | ✅ | 守卫在真机 ACCEPT/REJECT 的 DEBUG 标记区分 |
| 3 hand-off | 排序 Fat→SimpleFb→payload→Buttons→hand-off；**本设计新增**：DtPlatformDxe 排在 IortDtDxe 后、hand-off 前；loader 配置无 dtb 覆盖项 | DXE.inc/FDF 顺序核对、模块清单核对、loader 配置审查 | ✅ | dispatch 到达 hand-off 的证据 |
| 4a 源码审计 | 核对 Mu_Basecore 锁定版 DtPlatformDxe/默认 loader：默认偏好、变量写路径、分配类型、LoadDtb 签名（D-DT-1 输入） | 审计记录落文档，D-DT-1 决策有据 | ✅（文本） | — |
| 4b Loader 实现 | §2.2 文件 1–3 落码（未来任务）：FDF 启用、DSC 覆盖映射、Onyx loader 库 | 构建通过；FD 模块清单含 DtPlatformDxe+loader 标记、**不含 FREEFORM DTB**；map 文件证明覆盖映射生效；host 单元测试（mock HOB/FDT 净化策略表逐行） | ✅ | — |
| 4c 诊断探针构建 | 诊断 DXE 驱动/app：枚举全部 configuration table、dump DT 大小/哈希/chosen 关键属性、dump GetMemoryMap 描述符表、与 HOB 记录交叉核对；只读、不启动内核 | 诊断 FD 与生产 FD 哈希/命名区分 | 部分（构建） | ✅ 判据：存在且仅存在一份 `EFI_DTB_TABLE_GUID`；无 ACPI RSDP；DT 哈希与预期净化结果一致（chosen 无 initrd 范围、bootargs 为白名单）；DT 副本描述符为 ACPIReclaim/Reserved；FDT/initrd 原区描述符为 Reserved；内存图与 DT memory/reserved 一致 |
| 4d 内核最小交接 | loader 启动 EFI stub 内核 + LoadFile2 initrd（内容标记 initramfs），观察 stub 日志与 EBS | 镜像静态验收（哈希、cmdline、initrd 标记） | 部分 | ✅ 判据：stub 采用固件 DT（日志/DT 哈希）、initrd 为标记内容（证伪/证实 A3）、EBS 成功、initramfs shell 稳定 ≥60 s（可行性报告 C 阶段 PASS） |
| 4e 回归与定版 | 净化策略/排序/描述符期望表固化为验收脚本判据；失败模式演练（§6） | 脚本判据更新、文档同步 | ✅ | 至少一次完整冷启复现 |
| 5 显示诊断 | GDSC scout，与 DT 发布无关 | — | — | 不在本设计范围 |

静态验收的边界（重申移植计划 §5）：脚本 `ACCEPT_STATIC_ONLY` 只证明打包约束与模块构成，**不能**证明 DT 已发布、内容正确或内存保留成立；4c 的探针 dump 是 DT 发布成立的最低证据，4d 是交接成立的证据。两者不可互相替代，也不可用「菜单出现/时长/no-return」替代（已证伪观测，移植计划 0027）。

## 6. 失败模式与回滚（不写分区）

总原则：本设计全部动作在 RAM 内（FD 经 `fastboot boot` 载入、DT 副本在 RAM、配置表在 RAM）；不写 boot/dtbo/vbmeta/uefivarstore 等任何分区。回滚 = 复位回 HyperOS 默认启动；无持久状态需要撤销。前提是 D-DT-1 审计确认无变量写路径被触发；若 stock DtPlatformDxe 存在变量写且不可避免，改自备驱动（§2.5），不得以「写个变量没关系」放行。

| 失败模式 | 症状 | 定位手段 | 回滚/处置 |
|---|---|---|---|
| x0=0 或 FDT 不在保留区 | SEC 守卫 REJECT、无 DT 发布、loader 无树 | DEBUG 标记区分拒绝原因；核对 BootShim 是否动 x0、ABL 行为 | 复位回 HyperOS；查打包/ABL，不放宽守卫 |
| FDT 已被踩踏（RamManager/分配器） | DXE 二次校验失败或哈希与 SEC 记录不符 | 4c dump 对比 SEC/DXE 两处哈希；内存图查 FDT 区描述符 | 复位；前移复制时机/补 SEC 保留 HOB（§3.1），不带病发布 |
| 复制分配失败 | loader 返回 OUT_OF_RESOURCES、无 DT | DEBUG 标记；查 DXE Heap 余量与 dispatch 时机 | 复位；提前 dispatch 或减小 slack，不回退静态 DTB |
| 净化错误（initrd 未删/bootargs 污染） | 内核用错 initrd/cmdline，早期异常 | 4c chosen dump 与策略表逐行比对；initrd 内容标记 | 复位；修策略表 + host 测试补用例 |
| IORT fixup 丢失 | UFS coherency 异常（症状可能隐蔽） | 4c 查副本 iort 节点属性 | 复位；补 §2.4 幂等 fixup |
| DT 副本描述符类型错误 | EBS 后 DT 被回收，内核读到垃圾/随机崩溃 | 4c 内存图 dump 查副本所在描述符 | 复位；改分配类型，不依赖 stub 复制 |
| 厂商驱动自发 ACPI 发布 | 双发布，内核可能切 ACPI 模式 | 4c 配置表枚举发现 RSDP | 复位；定位发布者并抑制；`acpi=off` 仅作临时探针手段并记缺陷 |
| DtPlatform 偏好变量偏向 ACPI | DT 不发布、PlatformHasAcpi 出现 | 4a 审计 + 4c 配置表枚举 | 改自备驱动（D-DT-1）；不通过写变量「修正」 |
| EBS 失败/退出回调挂死 | stub 卡在 EBS、超时复位 | stub 日志、终端行为模型（SError 约 57 s 复位，`已验证（第三方）`） | 等待复位/人工长按；记录为 C 阶段缺陷，不重试刷写 |
| 探针后不回 Android | USB 不枚举、面板异常 | 可行性报告 A 阶段停止条件 | 立即停、上报；不切槽、不刷写、不进 EDL 工具 |

## 7. 未决问题清单

1. Mu_Basecore 锁定版 DtPlatformDxe/默认 loader 的确切行为：偏好变量默认值与写路径、LoadDtb 签名、默认 loader 分配类型。`未知`（4a 审计，主机侧可解）
2. x0 运行时 FDT 与 IortDtDxe 扫描的 XBL DT 是否同一份；FDT 实际地址/大小与 `Kernel`/`XBL_DT` 静态区的关系。`未知`（4c 探针）
3. RamManager 运行时扩展是否尊重静态 Reserv 与 SEC 保留 HOB；GetMemoryMap 实测描述符全表。`未知`（4c 探针）
4. ABL 传入 ramdisk 内容是否保留、chosen initrd 范围在本机（国行 `25053RT47C`）的实际值。`未知`（内容标记探针，A3）
5. 厂商 DXE 二进制是否自发发布 ACPI 或改写 DT 配置表。`未知`（4c 配置表枚举）
6. 目标 GKI 内核 stub 配置（`CONFIG_EFI_STUB`、LoadFile2 initrd 支持、cmdline 合并语义、DT 复制行为）。`未知`（主机侧离线核查内核配置）
7. SEC 静态 MMU 对 FDT/initrd 区的映射属性；SEC 保留 HOB 机制（MemoryAllocation/ResourceDescriptor）在 PrePi 的确切语义。`未知`（源码核对 + 探针）
8. FD 3 MiB 空间容纳 DtPlatformDxe+loader+HII（如保留 stock）的余量。`未知`（构建期可验）
9. ramoops/splash 保留区位置与 DT reserved-memory 全表（离线解包运行时 FDT）。`未知`（主机侧可解，H-6）
10. 国行与 POCO F7 运行时 FDT 差异（面板批次等）对净化策略的影响。`未知`
11. `uefi_a` 启动角色、dtbo 对 UEFI 路径的影响（承可行性报告 §11）。`未知`

## 8. 来源清单（URL + commit + 访问日期 2026-12-24）

- Mu-Silicium：https://github.com/Project-Silicium/Mu-Silicium @ `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`；onyxPkg 最近 `97b118203ba3138caec89c6beefb8e5ec593f934`。本文文本实查文件：`Platforms/Xiaomi/onyxPkg/{onyx.dsc,onyx.fdf,Library/MemoryMapLib/MemoryMapLib.c,Library/ConfigurationMapLib/ConfigurationMapLib.c}`、`Silicon/Qualcomm/BonitoPkg/BonitoPkg.dsc.inc`、`Silicon/Silicium/SiliciumPkg/SiliciumPkg.dsc.inc`（FdtLib/DtPlatformDtbLoaderLib 映射约 322–323 行、DtPlatformDxe 组件约 503 行）、`Silicon/Silicium/SiliciumPkg/Sec/Sec.c`、`Silicon/Qualcomm/QcomPkg/Drivers/IortDtDxe/IortDtDxe.c`、`Platforms/Xiaomi/nuwaPkg/{nuwa.dsc,nuwa.fdf}`、`Resources/DTBs/onyx.{dtb,dts}`、`Resources/Configs/onyx.toml`。
- UniXNU-onyx：https://github.com/Firef1yfly/UniXNU-onyx @ `e7962aa660c0dba96dfae2c9664f7bea90d58095`。关键文件：`patches/uefi/0001,0007,0008,0009`（BootShim x0/image_size、SEC OnyxHandoff 守卫与 entry-argument HOB、DSC/FDF 集成子集）。
- Silicium-ACPI：https://github.com/Project-Silicium/Silicium-ACPI @ `5c65aab91a82952b5556adc38733096f120ac35e`（onyx 未接表，完整性未核实）。
- EDK2 EmbeddedPkg DtPlatformDxe 语义（上游公开补丁说明，2026-12-24 检索）：https://www.mail-archive.com/edk2-devel@lists.01.org/msg24195.html （DT/ACPI 二选一、FREEFORM GUID `25462CDA-221F-47DF-AC1D-259CFAA4E326`、偏好变量/HII）；Mu_Basecore 锁定版源码未在本地（子模块空），确切行为待 4a 审计。
- Linux arm64 EFI stub / DT-ACPI 关系（公开讨论与文档，2026-12-24 检索）：https://www.mail-archive.com/qemu-devel@nongnu.org/msg757593.html （stub 以 DT 为与内核 proper 的通信通道、配置表 DT 采用与 chosen 增补）；https://docs.kernel.org/arch/arm64/booting.html （arm64 启动 ABI，承可行性报告引用）。
- 本项目：[UEFI_FEASIBILITY_PHASE1.md](UEFI_FEASIBILITY_PHASE1.md)、[PATCH_PORTING_PLAN.md](PATCH_PORTING_PLAN.md)、[../nixos/INITRAMFS_USB_DESIGN.md](../nixos/INITRAMFS_USB_DESIGN.md) §6 假设表（2026-12-24）；交接资料 `~/workspace/user/files/ONYX_LINUX_PACKAGE.md`（运行时 FDT 846,401 B 只读采集）。

> 本设计稿不含代码补丁、不授权设备操作。下一步主机侧工作为批次 4a 源码审计与 4b 实现准备；4c/4d RAM-only 探针须用户单独明确授权并过 A 阶段门禁。
