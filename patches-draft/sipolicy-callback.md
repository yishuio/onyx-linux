# SiPolicy 删除回调禁用补丁草案（2026-12-24，并行 CN）

> 状态：**草案，未应用、未构建**。本线主机侧只读核对源码并起草，
> 未改构建树 `research/Mu-Silicium-build/`、未碰设备、未改共享
> 看板/历史文档。落实 CA 线
> [SIPOLICY_CALLBACK_2026-12-24.md](../docs/boot-chain/SIPOLICY_CALLBACK_2026-12-24.md)
> §4 选项 B（推荐长期形态）的预登记；触发条件与卷面评估见 CA
> 全文，字符串归因见
> [SECUREBOOT_STRINGS_2026-12-24.md](../docs/boot-chain/SECUREBOOT_STRINGS_2026-12-24.md)
> §4。当前候选 FD/img 哈希与 UNVERIFIED 禁止刷写口径不变，
> 探针 NO-GO 不变。

## 1. 目标与非目标

- 目标：`ENABLE_SECUREBOOT=0` 构建中 `SetupSecureBoot()` 直接
  返回 `EFI_SUCCESS`，不创建事件、不注册 SimpleFileSystem
  protocol notify、不 `SignalEvent`——彻底消除「同卷含
  `\EFI\Microsoft\Boot\bootmgfw.efi` + `SiPolicy.p7b` 时静默
  删除后者」的文件系统写副作用，使 RAM-only 前提在源码层
  成立，不再依赖介质纪律（介质纪律降为纵深防御保留）。
- 非目标：不改 `ENABLE_SECUREBOOT=1` 行为（逐 token 不变）；
  不删 `ManageSiPolicy`/`ProcessFileSystem`/`FileSystemCallback`
  函数体（见 §4 取舍）；不改 DSC/INF/BootManager 调用点；
  不启用 SecureBoot、不 enroll 密钥。

## 2. 基线（本机实测，2026-12-24）

- 目标文件：
  `research/Mu-Silicium-build/Silicon/Silicium/SiliciumPkg/Library/SecureBootHandlerLib/SecureBootHandler.c`
  （334 行，9,573 B，SHA256
  `0ce824532279a85043b0b2dd33efa78b675320ca566a0f58612f01bfaf30a91d`，
  与 CA §0 登记一致）。
- **行尾为 CRLF**（`file` 实测）：物化为 `.patch` 时
  context/added 行须保留 CRLF，否则 `patch` 报
  `different line endings`（本线 /tmp 副本实测，见 §5）。
- 开关注入：`SiliciumPkg.dsc.inc:13`
  `-D ENABLE_SECUREBOOT=$(ENABLE_SECUREBOOT)`；DSC `:268`
  无条件选入 `SecureBootHandlerLib`。本项目构建参数冻结
  `ENABLE_SECUREBOOT=0`（BU 线构建日志实证）。
- 调用点：`BootManagerLib/BootManager.c:237`
  `Status = SetupSecureBoot ();`，失败仅断言（RELEASE 不
  生效）；本补丁 `=0` 返回 `EFI_SUCCESS`，与现成功路径
  同值，调用方行为不变。
- 现函数结构（:301–334）：enroll 段已在
  `#if ENABLE_SECUREBOOT == 1` 内（:307–314），但事件创建/
  注册/`SignalEvent`（:316–333）在条件外——这正是副作用
  来源，本补丁只把条件边界外扩到整个函数体。

## 3. 补丁草案（unified diff，未应用）

单文件、纯插入（+17 行，零删除、零改行）：函数首行插入
`#if ENABLE_SECUREBOOT == 1`，尾部插入 `#else … return
EFI_SUCCESS; #endif`。原有内层 `#if`（enroll 段）保留，
`=1` 时与外层同真、语义不变，避免改动既有行。

```diff
diff --git a/Silicon/Silicium/SiliciumPkg/Library/SecureBootHandlerLib/SecureBootHandler.c b/Silicon/Silicium/SiliciumPkg/Library/SecureBootHandlerLib/SecureBootHandler.c
--- a/Silicon/Silicium/SiliciumPkg/Library/SecureBootHandlerLib/SecureBootHandler.c
+++ b/Silicon/Silicium/SiliciumPkg/Library/SecureBootHandlerLib/SecureBootHandler.c
@@ -301,6 +301,12 @@
 EFI_STATUS
 SetupSecureBoot ()
 {
+#if ENABLE_SECUREBOOT == 1
+  //
+  // SecureBoot enabled: enroll keys and manage SiPolicy.p7b on
+  // filesystems containing bootmgfw.efi (upstream behaviour,
+  // unchanged).
+  //
   EFI_STATUS  Status;
   EFI_EVENT   CallbackEvent;
 
@@ -330,5 +336,16 @@
   // Process Already Present File Systems
   gBS->SignalEvent (CallbackEvent);
 
   return EFI_SUCCESS;
+#else
+  //
+  // SecureBoot disabled: do not register the SimpleFileSystem
+  // protocol-notify callback. Registering it would delete
+  // \EFI\Microsoft\Boot\SiPolicy.p7b from any writable volume
+  // that also contains bootmgfw.efi, a filesystem write side
+  // effect that a SecureBoot-off (e.g. RAM-only Linux probe)
+  // build must not have. (ONYX-LINUX local patch draft)
+  //
+  return EFI_SUCCESS;
+#endif
 }
```

语义核对（源码依据）：

- `=0`：预处理后函数体仅 `return EFI_SUCCESS;`；变量声明
  亦在条件内，无未用变量。`FileSystemCallback` 永不注册、
  永不触发，CA §2 触发条件 T2 起全链不成立。
- `=1`：预处理后与原函数逐 token 相同（仅多注释），
  enroll + SiPolicy 覆写/新建行为不变。
- 开关未定义时：`#if ENABLE_SECUREBOOT == 1` 按预处理
  规则未定义标识符作 0 处理，走 `=0` 分支——与文件既有
  三处同形条件（:27/:139/:216）假设一致，不引入新假设；
  且 DSC 恒注入该宏。
- 注释中 `\EFI\...` 反斜杠在 `//` 注释内无转义问题
  （非字符串字面量）。

## 4. 取舍与已知残余

- **为何不连函数体一起条件化**：`ManageSiPolicy`（:128）、
  `ProcessFileSystem`（:189）、`FileSystemCallback`（:238）
  均为非 `static` 外部链接函数，保留编译不产生未用警告
  （`RegisteredSfsProtocol` 仍被回调引用）；连带条件化会
  扩大 diff 并牵动 `SecureBootHandler.h` 路径宏与 INF
  `[Protocols]` 依赖，收益仅是 FV 内 `SiPolicy`/`bootmgfw`
  UTF-16LE 字符串各 1 处可能消失（链接器死代码消除是否
  实际移除 `未知`）。故本草案取最小面；字符串残留由 BU
  归因文档覆盖，`scan-image-prohibited.py` WARN 口径不变，
  **不得把字符串仍存在判为补丁未生效**。若日后要字符串
  清零，另开批次评估整段条件化。
- **与上游分叉一处**：语义上可上游化（SecureBoot 关时
  本就不应管理 SiPolicy），上游提交须用户逐项批准
  （AJ 线口径），本草案不发送。
- **不覆盖的写面**：EFI 变量写面（V-1..V-9）、
  `ufpdevicefw.efi` 闭源行为、BDS 其它驱动写面均不在
  本补丁范围；「什么都没写」仍须靠探针前后介质/变量
  diff 观测（CA §5），补丁只关闭这一条已确证链。

## 5. 草案验证记录（主机侧合成，非构建）

在 /tmp 副本（已清理）上实测，构建树未动：

- LF 版 diff 对 CRLF 源文件 `patch --dry-run` 失败
  （`different line endings`）；CRLF 版
  `patch --binary --dry-run -p1` 与 `git apply --check`
  均通过。物化 `.patch` 时须保 CRLF，或应用时用
  `git apply`。
- 抽取补丁后 `SetupSecureBoot` 函数体 + 最小 stub，
  `gcc -fsyntax-only` 在 `ENABLE_SECUREBOOT=0` 与 `=1`
  两分支均通过；`=0` 预处理展开确认为仅
  `return EFI_SUCCESS;`。
- 以上仅证 diff 可应用与预处理/语法形态，不证 EDK2
  构建通过、不证运行时行为（零上机验证）。

## 6. 应用批次清单（未来执行，须单独批次）

1. 沿用 `patches/` 编号纪律物化为独立 `.patch`（下一
   空号由集成线定），保 CRLF，登记基线哈希（§2）。
2. 仅在 FD 因其它原因重建时顺带应用（CA §4 评估），
   不为本补丁单独重建；构建参数保持
   `ENABLE_SECUREBOOT=0`，不得借机翻 `=1`。
3. 重建后：静态验收须 `ACCEPT_STATIC_ONLY` 14/14；
   `scan-image-prohibited.py` 复扫（WARN 预期仍在，
   引用 BU/本文处置）；反汇编或符号级核对
   `SetupSecureBoot` 无 `RegisterProtocolNotify` 调用
   引用，作为补丁生效判据（字符串存在与否不作判据）。
4. 新 FD/img 哈希登记、UNVERIFIED 禁止刷写标注延续；
   介质纪律（CA §4 选项 A）保留为纵深防御，不因补丁
   落地而撤销探针清单条目。
5. 回滚：还原单文件至基线哈希后重建，无其它文件牵连。

## 7. 未关闭

- 补丁未应用、未构建、未上机；EDK2 工具链下编译警告
  情况（如 `-Werror` 对保留函数体的态度）`未知`，
  应用批次构建日志为准。
- onyx BDS 实际卷枚举面仍 `未知`（CA §6），补丁落地
  后该未知对本链不再相关，但对其它 FS 写面仍相关。
- 探针 NO-GO、L0 冻结、UNVERIFIED 口径不变。

## 8. KG 静态复核与合成断言（2026-12-24）

> 本节只复核草案与调用链并新增主机侧合成检查；未应用补丁、未改
> 构建树、未构建 FD、未碰设备。补丁仍为草案，候选 FD/img 哈希、
> UNVERIFIED 禁止刷写与探针 NO-GO 均不变。

### 8.1 调用时序修正：注册在 BDS 入口，执行是异步派发

CA §1 的链条成立，但「立即 `SignalEvent` 处理已存在的卷」须收窄
为**排队**而非同步执行（源码依据，本树 EDK2 核心）：

- `PlatformBootManagerBdsEntry()` 仍是唯一调用点
  （`BootManager.c:237`），失败仅 `ASSERT_EFI_ERROR`，RELEASE
  下不阻断 BDS；补丁 `=0` 返回 `EFI_SUCCESS` 与现成功路径同值。
- `CoreSignalEvent()` 对 `EVT_NOTIFY_SIGNAL` 只把通知放入
  `TPL_CALLBACK` 队列（`Event.c:531` 起、`CoreNotifyEvent`）；
  真正派发发生在 `CoreRestoreTpl()` 把 TPL 降到
  `TPL_CALLBACK` 以下时（`Tpl.c:96` 起）。协议安装触发的通知
  同理。故删除若发生，时点是 BDS 期间某次 TPL 派发，不必在
  `SetupSecureBoot()` 返回前，也不必在用户选择启动项前；反之
  若派发在 ExitBootServices 前始终未发生，该次启动也可能不删。
  这不改变风险定级：介质纪律窗口仍须覆盖整个 BDS 阶段，
  且不能用「已过 BDS 入口/已见菜单」推断回调已执行或未执行。
- 多次信号可合并（`SignalCount` 清除在派发开始），但
  `ByRegisterNotify` 位置游标保证已安装卷逐个被取走：
  本树 `CoreGetNextLocateByRegisterNotify` 每次
  `LocateHandleBuffer` 至多返回一个句柄，回调的 `while` 循环
  因此是逐卷排空；派发中新装的 SFS 或被同轮取走、或再次
  信号排队。某一卷 `HandleProtocol`/`OpenVolume` 失败时游标
  已推进，该卷本轮被跳过且不重试（除非协议重装）——这是
  漏删方向的失败模式，不是误删方向。
- `SetupSecureBoot()` 若被重复调用（当前源码无第二调用点），
  全局 `RegisteredSfsProtocol` 会被新登记覆盖、旧事件不关闭；
  补丁 `=0` 时整段不存在，此面一并消失，`=1` 维持上游行为。

### 8.2 失败模式全表（补丁前 / 补丁后）

| 阶段 | 补丁前 `=0` | 补丁后 `=0` | 补丁后 `=1` |
|---|---|---|---|
| enroll | 不执行 | 不执行 | 失败即返回错误，BDS 仅断言、继续 |
| CreateEvent 失败 | 返回错误，无回调（事件未建） | 不调用，恒成功 | 同补丁前 |
| RegisterProtocolNotify 失败 | 返回错误，事件泄漏但无回调 | 不调用，恒成功 | 同补丁前 |
| 卷枚举/OpenVolume 失败 | 该卷跳过、游标推进 | 无枚举 | 同补丁前 |
| `bootmgfw.efi` 不存在/打不开 | 该卷返回，不写 | 无打开 | 同补丁前 |
| `SiPolicy.p7b` 不存在 | 返回，不写 | 无打开 | 新建并写入（上游语义） |
| `SiPolicy.p7b` 只读/卷只读致打开失败 | 返回，不删（Fat 驱动实际拒绝强度仍`未知`，按最宽面登记） | 无打开 | 返回，不写 |
| Delete 失败 | 仅 DEBUG 日志，静默 | 无 Delete | 不适用（覆写失败仅 DEBUG 且句柄未关，属上游既有面） |
| 宏为非 0/1 值或未定义 | 走删除分支（`#if == 1` 为假） | **无回调、恒成功**（fail-safe 方向） | 不适用 |

最后一行是草案相对 CA 原案的实质收紧：条件写成
`#if ENABLE_SECUREBOOT == 1 … #else return` 后，任何非 1 值
（含未定义、误填 `2`/`TRUE`）都不再落入删除分支。代价是误填
时 SecureBoot 会被静默当作关闭——但本项目构建参数冻结 `=0`，
且正常入口 `build_uefi.py:227` 以 `int(ctx.enable_secureboot)`
传参、DSC 仅在 CLANGPDB 旗标注入宏（`SiliciumPkg.dsc.inc:13`），
应用批次仍须以构建日志断言宏值恰为 `0`（见 §8.4），不得靠
补丁的 fail-safe 掩盖构建配置错误。DSC 其它 `!if == 0` 分支
（如 `BaseCryptLib` Null 选择）在宏为非 0/1 时与 C 侧判断
并不一致，更说明宏值必须恰为 0/1 之一并留证。

### 8.3 方案 A / B 取舍（复核结论）

- **A 介质纪律**（P-05M + `scan-probe-media.py` 清单/扫描/diff，
  自测 38/38）：零构建改动、当前候选哈希不变即可执行；但只
  覆盖可登记的外接介质与 ESP 内容，内部 FAT 卷内容、窗口内
  热插拔违规、扫描后内容变更均在覆盖外，RAM-only 仍是
  条件性陈述。适合「用当前候选 FD 探针」这一形态。
- **B 禁用回调补丁**（本草案）：从机制上消除 `=0` 构建的
  这一条删除链，与介质内容、拓扑、派发时点无关；代价是
  改构建输入——新 FD/img 哈希、静态验收与登记全部重做，
  绑旧哈希的探针授权不自动延续，且保留函数体使
  `SiPolicy`/`bootmgfw` 字符串大概率仍在 FV 内（§4），
  不得用字符串存废判补丁生效。适合「FD 因其它原因重建」
  时顺带落地。
- **B 不替代 A 的全部**：Fat 驱动打开卷的元数据写、BDS
  回退启动、UFP 闭源面、loader/ESP 写集、Linux 自动挂载
  等 F-3..F-7 写面均不在补丁范围（PROBE_MEDIA §1）。B
  落地后 P-05M 降为纵深防御仍全勾（runbook §10 既有口径），
  降级修订须单独批次，不预先改口径。
- 二选一仍待用户定版登记（DECISION_LOG 既有行），本复核
  不代选；未定版前探针不放行口径不变。

### 8.4 可测试断言（已落为合成检查脚本）

新增 `scripts/check-sipolicy-callback-draft.py`（488 行，
SHA256 `0c32de48…33d84`，主机侧只读构建树、临时目录内
合成，未接静态回归——接线属集成批）：

- 基线断言：源文件 SHA256/9,573 B/334 行/CRLF 全行尾与
  §2 登记一致；路径宏、单调用点、DSC 宏注入与库选择、
  `Delete`/`CreateEvent`/`RegisterProtocolNotify`/
  `SignalEvent`/`SetSecureBootConfig` 各恰一处、门控与
  回调内顺序、注册段位于条件外（补丁前形态）逐项核对。
- diff 断言：草案 diff 为单文件纯插入 +17 行、零删除，
  对基线逐行 context 校验后内存应用得 351 行；抽去插入行
  逐行还原基线。
- 预处理断言：补丁后 `=0` 函数体仅 `return EFI_SUCCESS;`；
  `=1` 与原函数 token 序列逐一相同（注释不计）。
- mock 执行矩阵：原/补丁两版函数体 × 宏 `0/1/2/未定义`
  以 host gcc 编译运行（计数 enroll/create/register/signal
  并校验参数）：原版四种取值均注册回调（`=1` 另 enroll），
  补丁版仅 `=1` 注册、其余全零调用且返回成功。
- 失败注入：补丁 `=0` 对 enroll/create/register 三步失败
  注入免疫（根本不调用）；补丁 `=1` 三步失败分别按上游
  语义传播（enroll 失败不注册、create 失败不登记、
  register 失败不 signal）。
- 变异自检（`--self-test`）：改坏 diff context、改坏 `=0`
  返回值、改坏源文件 `Delete` 三类变异均被检出，证明
  检查可失败而非恒真。

实跑记录（2026-12-24，主机侧）：gcc 13.3.0
`--self-test` **39/39 PASS**（`PASS_STATIC_SYNTHETIC_ONLY`）；
clang 复跑（不含变异）36/36 PASS。以上只证草案 diff 与
预处理/mock 语义，不证 EDK2 构建通过、不证运行时行为；
应用批次仍须按 §6 做重建、静态验收 14/14 与符号级
`RegisterProtocolNotify` 引用核对，并以构建日志断言
`ENABLE_SECUREBOOT=0` 恰值。研究树缺失时脚本以
`INCOMPLETE`（exit 3）收尾，不冒充 PASS。
