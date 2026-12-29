# SecureBoot 字符串归因（2026-12-24，并行 BU）

> 主机侧只读：未碰设备、未改共享看板/历史文档，未运行任何 EFI
> 二进制。本文关闭 [EFI_VARS_SURFACE_2026-12-24.md](EFI_VARS_SURFACE_2026-12-24.md)
> H-1 中「FVMAIN 内 `SecureBoot` 字符串 6 处须归因」一项（BN 线
> `scripts/scan-image-prohibited.py` 的 WARN）。结论：6 处全部可归因
> 到两个已知模块，**不构成 SecureBoot 已启用的证据**；但归因过程
> 发现一处与 RAM-only 前提相关的邻接副作用（§4），探针 NO-GO 不变。

## 0. 输入与方法

- 对象：未压缩 `FVMAIN.Fv`（6,819,840 B，SHA256
  `9d9fa5f94b04f2af639d79e221d5604bc346568ab2ca18b20d542c60e862f312`，
  `research/Mu-Silicium-build/Build/onyxPkg/RELEASE_CLANGPDB/FV/`）。
  压缩 FD/img 内标记缺席不作模块判定（BN 口径），故只扫未压缩 FV。
- 方法：ASCII + UTF-16LE 双编码计数 → 偏移映射 `FVMAIN.Fv.txt`
  的 FFS 文件表 → GUID 反查 `.inf`/GenFfs 记录 → 源码/二进制上下文
  定性。构建参数实证：`ENABLE_SECUREBOOT=0`
  （`artifacts/build-logs/13-build-sec-hob.log` stuart/build 命令行）。
- 证据等级：偏移/GUID/计数为本机实测；模块行为为源码依据
  （预置二进制 `ufpdevicefw.efi` 无源码，记二进制上下文依据）。

## 1. 六处命中全表

| # | FV 偏移 | 编码 | 上下文 | 所属 FFS（起始偏移） |
|---|---|---|---|---|
| 1 | `0x6a13c` | UTF-16LE | 变量名表：`db`/`PK`/`dbx`/`SecureBoot`/`dbt` 相邻 | `0x62900` CBD2E4D5… |
| 2 | `0x5a814e` | ASCII | `SecGetUefiSecureBootStatus`、`SECURITY_UEFI_SECURE_BOOT: Status…` | `0x566ef0` 643D4788… |
| 3 | `0x5a895f` | ASCII | `Invalid header option when SecureBoot is on`（FFU 头校验） | 同上 |
| 4 | `0x5b2cbc` | UTF-16LE | `OemId`/`SetupMode`/`SecureBoot` 相邻（变量名） | 同上 |
| 5 | `0x5b5bb4` | UTF-16LE | `SecureBootPlatformID`（子串命中） | 同上 |
| 6 | `0x5b5be4` | UTF-16LE | `SecureBootAntiRollbackVersion`（子串命中） | 同上 |

即 2 ASCII + 4 UTF-16LE = 6，与 BN 报告一致；其中 #5/#6 是更长
变量名的子串，并非标准 `SecureBoot` 变量名本身。

## 2. 归因一：VariableRuntimeDxe（#1，EDK2 通用驱动）

- GUID `CBD2E4D5-7068-4FF5-B462-9822B4AD8D60` =
  `MdeModulePkg/Universal/Variable/RuntimeDxe`（OUTPUT `.inf`
  FILE_GUID 实测）；散装 `VariableRuntimeDxe.efi`（34,304 B）内
  UTF-16LE 命中恰 1 处，与 FV 内 #1 对应；构建树全部散装
  `.efi` 中仅此模块命中。
- 源码定性：`EFI_SECURE_BOOT_MODE_NAME L"SecureBoot"`
  （`MdePkg/Include/Guid/GlobalVariable.h:142`）被
  `Measurement.c` 的 `IsSecureBootPolicyVariable`/
  `SecureBootHook`/`RecordSecureBootPolicyVarData` 引用——这是
  变量服务对 SecureBoot 策略变量（PK/db/dbx/dbt/SecureBoot）的
  **通用识别与测量逻辑**，随 VariableRuntimeDxe 无条件编入，
  与 `ENABLE_SECUREBOOT` 开关无关；INF 亦自述
  `SOMETIMES_CONSUMES Variable:L"SecureBoot"`。
- 判读：字符串存在只证明变量服务「认识」该变量名。是否真有
  PK 写入触发 `SecureBoot` 变量更新，取决于写入者（V-9 面），
  本模块自身不主动 enroll。`ENABLE_SECUREBOOT=0` 时
  `AuthVariableLib` 选 Null 实现、`SecureBootKeyStoreLib` 选
  Null 实现、`BaseCryptLib` 选 Null 实现（`SiliciumPkg.dsc.inc`
  条件分支），`DxeImageVerificationLib` 不挂入
  `SecurityStubDxe`，SiPolicy RAW 文件不入 FV
  （`Extra.fdf.inc` 条件段）——镜像验签链未装配。

## 3. 归因二：ufpdevicefw.efi（#2–#6，预置 UEFI 应用）

- GUID `643D4788-63C8-40D2-BD7A-6842E66850D1` =
  `SiliciumPkg/Applications/UFP/ufpdevicefw.inf`，`MODULE_TYPE =
  UEFI_APPLICATION`，`[Binaries.AARCH64] PE32|ufpdevicefw.efi`
  预置二进制（443,904 B，SHA256
  `72de25543341ba515be3872749b5fe7501468019acb6d8d997ae4a5bb19493fa`），
  经 `Extra.fdf.inc` 无条件入 FV（不受 `ENABLE_SECUREBOOT`
  门控）。散装文件内 5 处命中与 FV 内 #2–#6 一一对应。
- 上下文定性（无源码，二进制字符串依据）：UFP/FFU 刷机应用
  读取 UEFI secure boot 状态（`SecGetUefiSecureBootStatus`）、
  FFU 头校验时拒绝 SecureBoot 开启下的某些选项、引用
  `SetupMode`/`SecureBoot`/`SecureBootPlatformID`/
  `SecureBootAntiRollbackVersion` 等变量名。属**读取/校验面**，
  未见 enroll/写 PK 类字符串；但闭源二进制的实际
  `SetVariable` 行为`未知`，不得据字符串宣称只读。
- 执行面：它是应用而非驱动，须经 BDS 启动项或
  `UFPLoader`（同在 FV 内，源码在树：定位 UFP 设备路径、
  `RemoveSecureBootCheck` 打补丁后 `StartImage`）显式启动
  才运行；默认 BDS 路径是否会选中它`未知`，探针日志须记录
  是否出现 UFP 界面/标记，出现即按 V-3 未知写入者面处置。

## 4. 邻接发现：ENABLE_SECUREBOOT=0 仍有文件系统副作用

归因中核对 `SecureBootHandlerLib`（DSC 无条件选入）发现：
`BootManagerLib` 的 `PlatformBootManagerBdsEntry` 无条件调用
`SetupSecureBoot()`；`ENABLE_SECUREBOOT=0` 只关掉
`SetSecureBootConfig(0)` 密钥 enroll 段，**不关**其余部分——
它注册 SimpleFileSystem 协议通知，对每个出现的文件系统检查
`bootmgfw.efi` 是否存在，若存在且同卷有 `SiPolicy.p7b`，
在 `=0` 分支下**删除**该文件（`ManageSiPolicy` 的 `#else`
分支 `FsVolume->Delete`）。FV 内 `SiPolicy`/`bootmgfw`
UTF-16LE 各 1 处与此对应。

- 对 onyx 探针的影响：RAM-only 前提下若某 FAT 卷（ESP/移动
  存储）同时含 Windows `bootmgfw.efi` 与 `SiPolicy.p7b`，
  仅进 BDS 就可能删文件——这不是变量写，但同属「什么都没写」
  前提的破坏面。探针前须登记：所用介质/ESP 不得含
  `bootmgfw.efi`+`SiPolicy.p7b` 组合，或先行评估禁用该回调
  的补丁（改构建输入，须单独批次+静态验收，不在本线做）。
- 此项与 V-9「SecureBoot 类出现即装配错误」判定不冲突：
  字符串归因关闭，副作用面新增登记，建议回填
  EFI_VARS_SURFACE §1 为 V-9 邻接项（集成线执行，本文不改
  历史文档）。

## 5. 旁证计数（同一 FV，双编码）

`MokList` 0/0（无 shim 面，与签名 stub/shim 已否决一致）；
`SetupMode` UTF-16LE 1（ufpdevicefw，见 #4）；`KEK`/`dbx`/
`dbt` UTF-16LE 各 1（VariableRuntimeDxe 变量名表）；
`PK`/`db` 短串噪声大不作判据。合成 UKI 内 1 处 UTF-16LE
`SecureBoot`（与 `LoaderFeatures`/`LoaderSystemToken` 相邻）
为 systemd-stub 变量名表，属 V-6 面预期字符串，同样不证明
SecureBoot 启用。

## 6. 判定与未关闭

- H-1 的 SecureBoot 字符串子项：**归因关闭**。6 处 = EDK2
  变量服务通用逻辑 1 + UFP 预置应用 5；构建参数
  `ENABLE_SECUREBOOT=0`、验签库 Null 化、SiPolicy 不入 FV
  三重实证下，镜像未装配 SecureBoot 验签/enroll 链。
  `scan-image-prohibited.py` 对此保留 WARN 是正确口径
  （字符串扫描无法区分归因），WARN 处置引用本文即可，
  不必改脚本为 FAIL/PASS。
- 仍`未知`：ufpdevicefw 闭源实际变量写行为与默认 BDS
  是否启动它；变量后端是否落 `uefivarstore`（V-3/V-4 面
  不变）；§4 的 SiPolicy 删除回调在 onyx 实际文件系统面
  是否触发。探针中若观测到 `SecureBoot`/`PK`/`db` 类变量
  变化，仍按 EFI_VARS_SURFACE §4 记 FAIL（装配错误），
  本文归因不预先豁免任何运行时变化。
- 探针 NO-GO、UNVERIFIED 禁止刷写、L0 冻结口径不变。
