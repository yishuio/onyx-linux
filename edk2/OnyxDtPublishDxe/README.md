# OnyxDtPublishDxe — 自备最小 DT 发布驱动（路线 A，UNVERIFIED）

- 日期：2026-12-24（Asia/Shanghai）
- 性质：**UNVERIFIED 主机侧实现准备。** 未用 EDK2 构建、未运行任何克隆代码、未接触设备/ADB/Fastboot、未刷写、未改分区；尚未接入 `onyx.dsc`/`onyx.fdf`，当前只是工作区 `edk2/OnyxDtPublishDxe/` 下的新增文件。
- 依据：`docs/boot-chain/DT_PLATFORM_AUDIT.md` §5.2 路线 A（自备最小发布驱动，否决 stock DtPlatformDxe 原样启用）、`docs/boot-chain/DT_ACPI_PUBLICATION_DESIGN.md` §2、`docs/boot-chain/HANDOFF_DESIGN.md` §3。
- 静态检查记录：[STATIC_CHECK.md](STATIC_CHECK.md)（主机 stub 语法检查 + 文本检查，非 EDK2 构建、非真机验证）。

## 文件

| 文件 | 内容 |
|---|---|
| `OnyxDtPublishDxe.h` | SEC→DXE 共享扩展 HOB 结构定义（生产端与消费端共用同一份） |
| `OnyxDtPublishDxe.c` | DXE 驱动：读 HOB → 二次校验 → 保留页复制 → `/chosen` 净化 → IORT 幂等 fixup → 发布配置表 |
| `OnyxDtPublishDxe.inf` | `DXE_DRIVER`；库类仅审计确认已映射者；Depex `TRUE` |
| `README.md` / `STATIC_CHECK.md` | 本说明与主机静态检查记录 |

## GUID 记录

| 用途 | 数值 |
|---|---|
| SEC 扩展 HOB GUID `gOnyxFdtHandoffHobGuid` | `ff0fe7a7-c766-4676-8a80-9b120b2c0316` |
| 模块 `FILE_GUID` | `fdefac98-81d9-432d-93a6-58b114d83831` |

生成依据：2026-12-24 在主机侧以 Python `uuid.uuid4()` 随机生成两个 version-4 UUID（版本位 `4`、变体位 `8/9/a/b` 可从数值直接核对），分别用作 HOB GUID 与 FILE_GUID；生成后在 `docs/` 与本目录内 grep 无既有命中。HOB GUID 刻意不同于 UniXNU entry-argument HOB 的 `DAEE82E6-8090-4E72-BFB9-78C13CD4E359`（只存 UINT64，表达不了本结构）。SEC 生产端须用头文件中的 `ONYX_FDT_HANDOFF_HOB_GUID` 宏定义自己的一份 GUID 变量，不要链接 DXE 驱动的定义。

## 共享 HOB 结构（版本 1，48 字节）

| 偏移 | 字段 | 类型 | 语义 |
|---|---|---|---|
| 0 | `Version` | UINT32 | `ONYX_FDT_HANDOFF_VERSION = 1`；未知版本拒绝 |
| 4 | `Status` | UINT32 | 0=未知 / 1=ACCEPTED / 2=REJECTED；只有 ACCEPTED 可发布 |
| 8 | `ResultCode` | INT32 | 生产端细节码；0=干净接受，ACCEPTED 且非 0 视为不一致并拒绝；负值拒绝原因编码待 SEC 生产端定版 |
| 12 | `Reserved` | UINT32 | 版本 1 必须为 0 |
| 16 | `FdtAddr` | UINT64 | 运行时 FDT（x0）物理地址 |
| 24 | `FdtSize` | UINT64 | SEC 校验过的 totalsize；DXE 侧要求与重读的 header totalsize 精确相等 |
| 32 | `InitrdStart` | UINT64 | ABL `/chosen` initrd 范围，仅记录/诊断，永不默认采用 |
| 40 | `InitrdEnd` | UINT64 | 同上 |

## 驱动行为（fail-closed）

1. `GetFirstGuidHob(&gOnyxFdtHandoffHobGuid)`；HOB 缺失/过小/版本未知/非 ACCEPTED/`ResultCode != 0` → DEBUG 标记 `ONYX: dtpublish fail ...` 并返回错误，不发布任何 DT。
2. 二次校验：`FdtAddr` 非零且 8 字节对齐；`FdtSize` 在 (0, 16 MiB] 内；magic 逐字节核对大端 `0xd00dfeed`；`FdtCheckHeader` 通过；header totalsize 与 HOB 精确相等且 ≤16 MiB。
3. `AllocatePages(EfiACPIReclaimMemory, Pages)`（totalsize + 64 KiB fixup slack，页取整）复制 FDT——所有权转移点；原址不动。禁用 pool/BootServices 页（stock 驱动契约正是被否决项之一）。
4. `/chosen` 净化（仅副本）：删除 `linux,initrd-start`、`linux,initrd-end`、`kaslr-seed`、`rng-seed`；`bootargs` 白名单重写（清单与 HANDOFF_DESIGN §3.3 同步；骨架实现：空白分词、含引号 token 整体丢弃、无幸存 token 或不可解析时写兜底 `console=tty0 loglevel=7`；TODO 完整引号感知分词与单值键 last-wins，见源码 `TODO(complete-tokenisation)`）。`/chosen` 缺失 → 失败不发布。
5. IORT 幂等 fixup（骨架）：`/soc/iort/NAMEDNODE_UFS_95MEM` 的 `CacheCoherency` 已为大端 1 则 no-op，否则补写 1；节点缺失仅 DEBUG 告警并继续（TODO 4c 探针后决定是否升级为硬失败）。
6. `FdtPack` 后对将发布的字节做最终 header/totalsize 自检，再 `InstallConfigurationTable(&gFdtTableGuid, Copy)`；成功打 `ONYX: dtpublish published ...` 标记且不释放副本。
7. 任一步失败：DEBUG 标记、`FreePages`（若已分配）、返回错误；**不回退静态 DTB、不写任何 UEFI 变量、无 HII、无 ACPI 分支**（代码/INF 中相应标识符经静态检查确认缺席，见 STATIC_CHECK.md）。

INF 库类仅审计确认已由继承链映射者（DT_PLATFORM_AUDIT §1.2/§5.2 A1）：`DebugLib`、`FdtLib`、`HobLib`、`MemoryAllocationLib`、`UefiBootServicesTableLib`、`UefiDriverEntryPoint`。Depex 为 `TRUE`，不依赖变量/HII 协议；排在 IortDtDxe 之后靠未来 FDF 位置（不进 APRIORI），本子任务未改 DSC/FDF。

## 未决项 / 后续

- SEC 生产端（批次 2）尚未实现：x0 保存、守卫校验、建本 HOB、`ResultCode` 负值编码定版；生产/消费须同批审查。
- 尚未接入构建树：未来把本目录移入/映射到 `Platforms/Xiaomi/onyxPkg/Drivers/OnyxDtPublishDxe/`，DSC `[Components]` 与 FDF DT 段各加一行（FREEFORM 静态段保持注释），并以构建 map/FV 清单验收（不含 `25462CDA-…`、不含 stock `FC097B3C-…`）。
- `FdtLib` 函数面已按锁定版 `FdtLib.h` 文本核对（`FdtCheckHeader/FdtTotalSize/FdtOpenInto/FdtPack/FdtPathOffset/FdtGetProp/FdtSetProp/FdtDelProp`、`FDT_ERR_NOTFOUND` 均存在）；真实 EDK2 编译/链接仍未做，`DEBUG` 格式串、`%lx/%r/%a` 等须以构建为准。
- bootargs 完整分词、IORT 节点缺失的处置、副本内存类型 ACPIReclaim vs Reserved 的最终选择，待 host 单元测试与 4c RAM-only 探针（须单独授权）定版。
- FD 压缩余量、dispatch 时序、配置表唯一性均未验证。

## SHA256（2026-12-24 主机计算）

```text
fe9c00cc792661d1fd81d8816e2fd4ecc9168e8329164c8ef860945fdda06739  OnyxDtPublishDxe.c
09228fd7b709d2a37663a30d45474c828f0bf15f8d9c02d1755874fc24ff7ef4  OnyxDtPublishDxe.h
39596aaf6546206dd7d8592e98a740b28b6606aab4f82a1e286f8d87fbee7fa8  OnyxDtPublishDxe.inf
```

README/STATIC_CHECK 的哈希见 STATIC_CHECK.md（文件不能包含自身哈希，故交叉记录）。

## 整合对齐（2026-12-24）
本目录 GUID/48B HOB 结构为全项目定版，SEC_ARG0_PIPELINE §10 已对齐；旧草案 GUID 作废。

## 2026-12-24 追加：已接入构建
骨架已移入 onyxPkg 并接入 DSC/FDF（patches/0006），RELEASE 构建 Success，
静态验收 14/14，产物 artifacts/onyx-fd-skeleton-UNVERIFIED/（UNVERIFIED）。
首构建修正：`AllocatePages(EfiACPIReclaimMemory, Pages)` 非真实 API，
改 `gBS->AllocatePages(AllocateAnyPages, EfiACPIReclaimMemory, …)`。
SEC HOB 未建，驱动预期 fail-closed。详见
docs/boot-chain/BUILD_SKELETON_2026-12-24.md。
