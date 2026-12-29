# SiPolicy 删除回调评估（2026-12-24，并行 CA）

> 主机侧只读：未碰设备、未改共享看板/历史文档/构建输入，未运行
> 任何 EFI 二进制。本文评估 [SECUREBOOT_STRINGS_2026-12-24.md](SECUREBOOT_STRINGS_2026-12-24.md)
> §4 邻接发现：`ENABLE_SECUREBOOT=0` 时 SiPolicy 文件系统回调仍
> 注册且可删文件。结论：触发条件窄（须同卷同时存在
> `\EFI\Microsoft\Boot\bootmgfw.efi` 与 `SiPolicy.p7b` 且卷可写），
> onyx 现有 Android 分区面与计划中的 Linux ESP 均不含此组合，
> 实际删除概率低；但它使「RAM-only = 什么都没写」在源码层不
> 成立，探针前须二选一登记：介质纪律（零构建改动）或禁用回调
> 补丁（单文件、推荐长期形态）。探针 NO-GO 不变。

## 0. 输入与方法

- 源码：构建树
  `research/Mu-Silicium-build/Silicon/Silicium/SiliciumPkg/Library/SecureBootHandlerLib/SecureBootHandler.c`
  （SHA256 `0ce82453…a91d`）与
  `Library/BootManagerLib/BootManager.c`（SHA256 `2a9c3d77…89dfd`），
  逐行读 `SetupSecureBoot`/`FileSystemCallback`/`ProcessFileSystem`/
  `ManageSiPolicy` 全链。
- 构建参数：`ENABLE_SECUREBOOT=0`（BU 线实证，
  `artifacts/build-logs/13-build-sec-hob.log`）；DSC
  `SiliciumPkg.dsc.inc:268` 无条件选入 `SecureBootHandlerLib`，
  `:13` 把开关作为 `-D ENABLE_SECUREBOOT=$(ENABLE_SECUREBOOT)`
  注入编译。
- FV 面：`Build/onyxPkg/RELEASE_CLANGPDB/FV/Guid.xref` 核对
  文件系统相关驱动在场性。
- 证据等级：调用链/分支/路径为源码依据；驱动在场为构建产物
  实测；onyx 实际卷枚举与删除是否发生为`未知`（零上机验证）。

## 1. 调用链与时序（源码依据）

1. `PlatformBootManagerBdsEntry()`（BootManager.c:237）第一件事
   无条件调用 `SetupSecureBoot()`，失败仅 `ASSERT_EFI_ERROR`
   （RELEASE 构建断言不生效，不阻断 BDS）。
2. `SetupSecureBoot()`（SecureBootHandler.c:302）：`=1` 时先
   `SetSecureBootConfig(0)` enroll 密钥；**两种取值都**创建
   `EVT_NOTIFY_SIGNAL`/`TPL_CALLBACK` 事件、向
   `gEfiSimpleFileSystemProtocolGuid` 注册 protocol notify，
   并立即 `SignalEvent` 处理已存在的卷。此后任何新 SFS 协议
   安装（USB 枚举、驱动连接）都会再次触发回调；事件从不关闭，
   生命周期覆盖整个 BDS 阶段直至 ExitBootServices。
3. `FileSystemCallback` 以 `ByRegisterNotify` 循环取新句柄，
   对每个卷 `OpenVolume` 后 `ProcessFileSystem`。
4. `ProcessFileSystem`（:189）：先以只读模式打开
   `\EFI\Microsoft\Boot\bootmgfw.efi`，打不开（不存在）即
   返回——这是唯一的卷级门控；再以 `READ|WRITE` 打开同目录
   `SiPolicy.p7b`，`EFI_NOT_FOUND` 时 `=0` 分支直接返回、
   `=1` 分支以 CREATE 新建；其它打开错误（只读卷、权限）
   两分支都返回不处理。
5. `ManageSiPolicy`（:128）：`=1` 分支从 FV 取自定义
   SiPolicy、哈希不同则**覆写**卷上文件；`#else`（`=0`）
   分支只有一行有效逻辑：`FsVolume->Delete(File)`，删除
   `SiPolicy.p7b`，失败仅 DEBUG 日志。

即：`=0` 不是「不碰文件系统」，而是「主动清除 Windows
SiPolicy」——这是 DuoWoA 上游为 Windows 双启动设计的语义
（SecureBoot 关时删策略文件避免 Windows 侧策略残留），对
Linux 探针是无收益的副作用面。

## 2. 触发条件全集（删除发生的充要条件）

以下须**同时**成立，缺一不删：

| # | 条件 | 依据 |
|---|---|---|
| T1 | BDS 入口被执行（FD 真正跑到 PlatformBootManagerLib） | BootManager.c:237 |
| T2 | 某卷安装了 SimpleFileSystem 协议且 `OpenVolume` 成功 | FileSystemCallback |
| T3 | 卷根存在 `\EFI\Microsoft\Boot\bootmgfw.efi` 且可只读打开 | ProcessFileSystem:200 |
| T4 | 同目录存在 `SiPolicy.p7b` 且可以 `READ\|WRITE` 打开（卷可写、文件非只读属性拦截） | :210 |
| T5 | `Delete` 本身成功（FAT 驱动写路径可用） | ManageSiPolicy:180 |

注：T3 打开时传了 `EFI_FILE_READ_ONLY|EFI_FILE_SYSTEM`
属性参数，EDK2 Fat 驱动对打开属性的实际校验强度`未知`，
不据此收窄 T3。路径大小写按 FAT 不敏感处理（理论兼容）。

## 3. onyx 卷面评估

- **驱动面在场（实测）**：FV 内含 `Fat`、`PartitionDxe`、
  `DiskIoDxe`、`UsbMassStorageDxe`，且含厂商 `UFSDxe`/
  `EmmcDxe`。即回调的卷面不止外接介质：**内部 UFS 上任何
  能被 PartitionDxe+Fat 识别的 FAT 卷都会被枚举处理**，
  外接 USB 大容量存储同理。卷是否真被连接/枚举取决于
  BDS 连接策略，`未知`。
- **现有 Android 分区面**：HyperOS 分区布局无 ESP、无
  `\EFI\Microsoft\Boot\` 目录（样本包分区清单与交接资料
  依据），T3 不成立。userdata 为 FBE 加密 ext4/f2fs，
  Fat 驱动不可识别。现状态下删除实际发生概率低，但这是
  「内容恰好不匹配」，不是机制保证。
- **计划中的 Linux ESP**（`linux-boot` 1 GiB FAT32 设计）：
  内容为 systemd-boot/UKI（`\EFI\systemd\`、`\EFI\Linux\`
  类路径），不含 Microsoft 目录，T3 不成立——前提是 ESP
  内容纪律不被破坏（例如用户日后往 ESP 拷 Windows 引导
  文件做双启动实验，T3/T4 立即成立且删除静默发生）。
- **外接介质**：探针若插 Windows 安装 U 盘/含 Windows ESP
  的移动硬盘，其 ESP 恰是 `bootmgfw.efi`+`SiPolicy.p7b`
  的典型共存面，T1–T5 全成立的风险真实存在。介质纪律
  必须覆盖「探针期间不插入任何 Windows 介质」，不止
  「探针介质本身干净」。
- **`=1` 分支对照**：若未来构建改 `ENABLE_SECUREBOOT=1`，
  副作用从删除升级为 enroll 密钥 + 覆写/新建 SiPolicy，
  与 RAM-only 前提冲突更强；本项目构建参数冻结 `=0`，
  变更须单独决策（与 BU §6 口径一致）。

## 4. 处置选项评估

| 选项 | 改动面 | 效果 | 代价/风险 |
|---|---|---|---|
| A. 介质纪律（探针前登记） | 零构建改动；探针清单加一条：所用 ESP/介质及探针期间插入的任何介质不得含 `\EFI\Microsoft\Boot\bootmgfw.efi`+`SiPolicy.p7b` 组合 | 触发条件 T3/T4 人为不成立 | 依赖执行纪律；内部卷内容变化（第三方 ROM/REC 写入 FAT 卷）不在纪律覆盖内；「什么都没写」仍是条件性陈述 |
| B. `SetupSecureBoot` 在 `=0` 时直接返回（推荐长期形态） | 单文件补丁：`SecureBootHandler.c` 中把事件创建/注册段纳入 `#if ENABLE_SECUREBOOT == 1`，或函数首行 `#if == 0 return EFI_SUCCESS;` | `=0` 构建彻底无文件系统副作用；`=1` 行为逐字不变 | 改构建输入，须单独批次+重建+静态验收+新哈希登记；与上游分叉一处（可上游化：语义上 `=0` 本就不该管理 SiPolicy） |
| C. DSC 换 Null 实现 | 新增 Null 库文件 + DSC 条件选择 | 同 B | 文件数与接线面大于 B；BootManager 仍调用空函数，无收益增量 |
| D. 删 BootManager.c 调用点 | 单文件但改 BDS 入口 | 同 B 且 `=1` 也失去 enroll | 破坏 `=1` 语义，未来若启用 SecureBoot 须回滚；不如 B |

评估：探针批次前若不重建 FD，A 为最低成本且足够（触发面
窄、内容可核）；但只要 FD 因其它原因重建（如 SEC/DXE
批次），应顺带落 B 并把 A 降为纵深防御。B 的补丁形态建议
预登记为独立 patch 文件（沿用 patches/ 编号纪律），不在
本线实施——本线只读，未改构建输入。

## 5. 与既有口径的对接

- 本项是文件系统写面，不是 EFI 变量写面；与
  [EFI_VARS_SURFACE_2026-12-24.md](EFI_VARS_SURFACE_2026-12-24.md)
  V-1..V-9 不重叠，建议集成线回填为 V-9 邻接项或独立
  「FS 写面」条目（BU §4 已建议，本文给出触发条件与处置
  选项供回填引用）。
- 探针日志模板建议增记：探针期间插入介质清单、ESP 内容
  清单哈希、是否出现 UFP 界面（BU §3）与本项介质纪律
  核对结果；删除若发生无任何用户可见提示（仅 DEBUG），
  事后只能靠介质内容 diff 发现，故探针前后介质清单 diff
  是唯一观测手段。
- `scan-image-prohibited.py` 现有 WARN 口径不变；本回调
  字符串（`SiPolicy`/`bootmgfw` UTF-16LE 各 1 处，BU §4）
  归因即本文调用链，不必新增扫描项。

## 6. 未关闭

- onyx 上 BDS 实际连接哪些卷（UFSDxe 是否枚举内部 FAT
  卷、USB host 是否可用）`未知`，零上机验证。
- Fat 驱动对 T3 打开属性、T4 只读文件/只读卷的实际
  拒绝行为未核源码细节，按最宽触发面登记。
- 选项 B 补丁未实施、未重建；当前候选 FD/img 哈希与
  UNVERIFIED 禁止刷写口径不变，探针 NO-GO 不变。
