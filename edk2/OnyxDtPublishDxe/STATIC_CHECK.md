# OnyxDtPublishDxe 主机静态检查记录（UNVERIFIED）

- 日期：2026-12-24（Asia/Shanghai）
- 范围：`edk2/OnyxDtPublishDxe/` 新增文件的主机侧静态检查。
- **边界（重要）：这不是 EDK2 构建，不是真机验证。** 未运行克隆的上游代码、未构建 FD、未接触设备/ADB/Fastboot、未刷写、未改分区。语法检查用的是手写最小 stub 头文件（`/tmp/onyx-dtpublish-stub/`，检查后可弃），只证明源码在 C11 下自洽、标识符与所用库函数名和锁定版 `FdtLib.h` 文本核对一致；不证明 EDK2 编译/链接、dispatch 时序、DT 实际发布或内存描述符类型。

## 检查 1：gcc / clang 语法检查（最小 stub 头）

Stub 提供：UEFI 基本类型与错误码、`EFI_BOOT_SERVICES` 的 `CopyMem`/`InstallConfigurationTable` 函数指针、`EfiACPIReclaimMemory`、`DEBUG` 空宏、`GetFirstGuidHob`/`GET_GUID_HOB_DATA*`（数据大小宏在 stub 中简化为常量 48，仅供语法检查）、`AllocatePages`/`FreePages`、FdtLib 所用 8 个函数原型（签名按锁定版 `Mu_Basecore/MdePkg/Include/Library/FdtLib.h` 文本核对）、`gFdtTableGuid` 声明。

```bash
cd ~/workspace/onyx-linux/edk2/OnyxDtPublishDxe
gcc   -fsyntax-only -std=c11 -Wall -Wextra -I/tmp/onyx-dtpublish-stub -I. OnyxDtPublishDxe.c
# gcc (Ubuntu 13.3.0) exit=0, no warnings
clang -fsyntax-only -std=c11 -Wall -Wextra -I/tmp/onyx-dtpublish-stub -I. OnyxDtPublishDxe.c
# clang exit=0, no warnings
```

结果：**PASS**（两者 exit 0、无警告输出）。

## 检查 2：Python 文本检查（禁词 / 必需标记 / INF 库类）

脚本 `/tmp/onyx-dtpublish-check.py`（纯标准库，只读本目录三文件），实际运行 exit 0、输出 `RESULT: PASS`：

- 禁词在 `.c/.h/.inf` 中全部缺席（21 项）：`SetVariable`、`GetVariable`、`Hii`、`HII`、`gEfiVariable`、`VariableArchProtocol`、`VariableWriteArchProtocol`、`gEdkiiPlatformHasAcpiGuid`、`DtAcpiPref`、`AcpiTableProtocol`、`EFI_ACPI`、`gEfiAcpi`、`InstallMultipleProtocolInterfaces`、`FreePool`、`AllocatePool`、`AllocateCopyPool`、`GetSectionFromAnyFv`、`25462CDA`（静态 DTB FREEFORM GUID）、`FC097B3C`（stock DtPlatformDxe FILE_GUID）、`DtPlatformLoadDtb`。
  - 注：`EfiACPIReclaimMemory` 是设计要求的副本内存类型，不在禁词内；被禁的是 ACPI 协议/分支标识符。README 中为说明而提及变量/HII/ACPI 字样，不在检查范围内。
- 必需标记全部存在（44 项）：三文件均含 `UNVERIFIED`；`.c` 含 `ONYX: dtpublish`、`GetFirstGuidHob`、ACCEPTED 状态门、magic 字节、`FdtCheckHeader`/`FdtTotalSize`、16 MiB 上限宏、`AllocatePages (EfiACPIReclaimMemory`、`FdtOpenInto`、四个待删 `/chosen` 属性名、`bootargs` 白名单与 `TODO(complete-tokenisation)`、IORT 节点名与 `CacheCoherency`、`FdtPack`、`InstallConfigurationTable (&gFdtTableGuid, Copy)`、`FreePages (Copy, Pages)`；`.h` 含 HOB GUID 与 `Version/Status/FdtAddr/FdtSize/InitrdStart/InitrdEnd/ResultCode` 全部字段；`.inf` 含 `DXE_DRIVER`、入口点、FILE_GUID、六个库类、`gFdtTableGuid`、Depex `TRUE`。
- INF `[LibraryClasses]` 恰为审计确认已映射的六项且无多余项：`DebugLib, FdtLib, HobLib, MemoryAllocationLib, UefiBootServicesTableLib, UefiDriverEntryPoint`（对照 DT_PLATFORM_AUDIT §1.2/§5.2 A1）。

## 文件规模与 SHA256（2026-12-24 主机计算）

```text
629 lines  OnyxDtPublishDxe.c
 90 lines  OnyxDtPublishDxe.h
 50 lines  OnyxDtPublishDxe.inf

fe9c00cc792661d1fd81d8816e2fd4ecc9168e8329164c8ef860945fdda06739  OnyxDtPublishDxe.c
09228fd7b709d2a37663a30d45474c828f0bf15f8d9c02d1755874fc24ff7ef4  OnyxDtPublishDxe.h
39596aaf6546206dd7d8592e98a740b28b6606aab4f82a1e286f8d87fbee7fa8  OnyxDtPublishDxe.inf
214dd554eec6ef93b47d63d57a827a37cf054eb5967c7f1659b1c5eef95ba3ce  README.md
```

本文件（STATIC_CHECK.md）不记录自身哈希（自引用不可能）；其哈希可由 `sha256sum STATIC_CHECK.md` 现场复算。

## 未覆盖 / 未决

- 真实 EDK2 编译与链接（库类映射实际生效、DEBUG 格式串、模块大小/FD 余量）——未做，属 4b 构建期验收。
- SEC 生产端 HOB 尚未实现，`ResultCode` 负值编码未定版；生产/消费同批审查未做。
- bootargs 完整引号感知分词与 last-wins、IORT 节点缺失是否硬失败、ACPIReclaim vs Reserved 最终选择——骨架已标注 TODO，待 host 单元测试（mock HOB/FDT）与 4c 探针。
- DT 是否真发布、配置表唯一性、副本描述符类型、dispatch 时序——只能由 4c RAM-only 探针证明，须用户单独授权；本检查零证据。
