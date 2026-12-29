# F-3..F-7 写面源码审计（2026-12-24，并行 LN）

> 主机侧源码/手册审计：未碰设备、未改共享看板/历史文档/构建
> 输入，未运行任何 EFI 二进制。本文逐项复核
> [PROBE_MEDIA_2026-12-24.md](PROBE_MEDIA_2026-12-24.md)（CU）§1
> 登记的 F-3..F-7：源码依据、触发条件、介质纪律（P-05M/M-X/
> M-P/M-A）覆盖程度。结论先行：**F-3 回退路径自动执行由
> 「理论兼容」升级为本树源码实证**（默认启动链必然逐卷尝试
> `\EFI\BOOT\BOOTAA64.EFI`）；F-4 默认不自动执行（隐藏+非
> 活动项），风险转到菜单误选；F-5 写集可条件枚举，探针 ESP
> 可通过省略种子文件与计数后缀做到实际只读；F-6 当前 stage1
> 草案无自动挂载面；F-7 本树 EnhancedFatDxe 打开/读卷不写
> 元数据。探针 NO-GO、UNVERIFIED 禁止刷写不变；CA 选项 A/B
> 二选一仍待用户定版，本文不代选。

## 0. 输入与证据等级

- 本树源码（只读文本）：`SiliciumPkg/Library/BootManagerLib/
  BootManager.c`、`MsBootOptionsLib/MsBootOptionsLib.c`、
  `Common/Mu/PcBdsPkg/MsBootPolicy/MsBootPolicy.c`、
  `Mu_Basecore/MdeModulePkg/Universal/BdsDxe/BdsEntry.c`、
  `Library/UefiBootManagerLib/BmBoot.c`、
  `SiliciumPkg/Applications/UFPLoader/UFPLoader.c`、
  `Applications/MassStorage/MassStorage.c`、
  `Mu_Basecore/FatPkg/EnhancedFatDxe/{Init,Open,OpenVolume,
  Flush}.c`。行号以审计时本地树为准。
- 既有文档：CU 介质纪律、CA SiPolicy 回调、BU SecureBoot
  字符串归因、KH 变量后端（标准后端=RAM 仿真）、LC Fat 名字
  匹配、KP 介质扫描负例。
- stage1 草案：`nixos/stage1/onyx-stage1-init.sh`（审计时
  SHA256 `5766dc57…822`）、`onyx-usb-gadget.sh`
  （`62abdd7a…670`）；LK 修复线在跑，后续版本须复核本文
  F-6 结论是否仍成立。
- systemd 257.13 写集：上游手册依据（systemd-boot(7)/
  systemd-stub(7)/systemd-boot-random-seed.service(8)），
  非 257.13 源码逐行核对，集合完整性记`手册依据`。
- 等级沿用项目口径：`源码依据`/`手册依据`/`二进制上下文`/
  `未知`。零上机验证；闭源厂商 DXE/SFS 提供方行为全程
  `未知`，不因本文收窄。

## 1. 总表（升级后口径）

| # | 写面 | 触发 | 证据（本文后） | 介质纪律覆盖 | 残余缺口 |
|---|---|---|---|---|---|
| F-3 | 默认链逐卷自动执行 `BOOTAA64.EFI`；BDS 变量写集 | 进 BDS 且超时/无菜单干预 | `源码依据` | 外接卷 M-X3/M-X6 覆盖；变量面靠 KH RAM 后端+基线 diff，非介质纪律 | **内部卷** `BOOTAA64.EFI` 不在清单可核范围（M-P5 假设）；SFN 别名（LC） |
| F-4 | `ufpdevicefw.efi` 刷机应用；邻接 Mass Storage 暴露 UFS | 菜单/BootNext 显式选中（默认隐藏+非活动，不自动跑） | `源码依据`（注册/启动链）+`二进制上下文`（应用内部） | FFU 载荷 M-X4 + UFP 界面即停 | 菜单误选无硬防线；应用内部扫描/写行为`未知`；Mass Storage 选中后主机侧写 |
| F-5 | systemd-boot/stub ESP 文件写 + `Loader*` 变量 | 经 loader/UKI 从 ESP 启动，且种子/计数条件成立 | `手册依据` | M-P7 预期写集登记 | 257.13 集合未源码逐项核；UI 按键写（d/超时）靠操作纪律 |
| F-6 | stage1 自动挂载/journal/fsck | 内核启动后 userspace | `源码依据`（当前草案） | 窗口内热插拔禁止 + 镜像审查 | 模块闭包 TODO、紧急 shell/SSH 人工操作、内核驱动层设备写`未知` |
| F-7 | Fat 打开卷元数据写 | 卷被枚举/打开/读 | `源码依据`（EnhancedFatDxe） | diff 非空仍记非预期（不变） | 厂商 SFS 提供方`未知`；真写后的脏位/FSInfo 回写属预期副作用须归因 |

## 2. F-3 BDS 回退路径与变量写（源码实证）

### 2.1 默认启动链必然逐卷尝试 BOOTAA64.EFI

1. `PlatformBootManagerBeforeConsole()`（BootManager.c）调用
   `MsBootOptionsLibRegisterDefaultBootOptions()` 注册四项：
   `Internal Storage`（MsBootPolicy 应用，参数 `SSD`，
   `LOAD_OPTION_ACTIVE`）、`USB Storage`（参数 `USB`，
   ACTIVE）、`FFU Mode`（UFPLoader，HIDDEN）、
   `Mass Storage Mode`（HIDDEN），外加平台项
   `GetPlatformBootOptions()`（内容未核，见 §6）。
   注册走 `EfiBootManagerAddLoadOptionVariable`，即写
   `Boot####`+`BootOrder` 变量（不存在时；RAM 空库下每次
   冷启必然不存在）。
2. `BdsEntry`（BdsEntry.c）顺序：`PlatformBootManagerBdsEntry`
   （含 F-1 回调注册）→ 变量形式化 → BeforeConsole（注册
   上述启动项、写 `ConIn/ConOut/ErrOut` 控制台变量）→
   AfterConsole → `BdsWait` 超时等待（`PcdPlatformBootTimeOut`
   值未核）→ 热键/`PlatformBootManagerPriorityBoot`
   （音量上进 Boot Manager 菜单）→ BootNext 消费（先删
   `BootNext` 变量再启动其指向项）→ `BootBootOptions`
   按 BootOrder 逐项尝试 ACTIVE 且类别为 BOOT 的项。
3. `Internal Storage` 项执行 MsBootPolicy（参数 `S`→
   `mSddBootSequence`，仅 HDD）：先 `EfiBootManagerConnectAll()`
   连接全部驱动（触发 USB/内部卷枚举与 F-1 回调），
   `CleanLoadOptions` 删除不在 BootOrder 内的悬空
   `Boot####` 变量，然后 `SelectAndBootDevice(SFS,
   FilterNoUSB)`：枚举**全部非 USB 的 SimpleFileSystem
   卷**，排序后逐卷以卷设备路径构造临时 load option 并
   `EfiBootManagerBoot`。卷级路径在
   `BmGetNextLoadOptionDevicePath`/`BmExpandMediaDevicePath`
   （BmBoot.c）中展开为追加
   `EFI_REMOVABLE_MEDIA_FILE_NAME`，即
   `\EFI\BOOT\BOOTAA64.EFI`。**不查卷标、不查 ESP 类型、
   不需用户选择**：任一内部 FAT 卷含该文件即被执行；
   执行返回失败则继续下一卷，全部失败后 BDS 转
   `USB Storage` 项，同理逐卷尝试 USB 卷的
   `BOOTAA64.EFI`（无 USB 卷时等 6 秒再试一次）。
4. 因此 CU 原登记「含回退引导文件的介质在场→可能自动
   发现/启动」的`理论兼容`可升级：**只要 BDS 走完默认链，
   在场卷的 BOOTAA64.EFI 必然被尝试执行**，顺序为内部卷
   先于 USB 卷。探针若以 ESP/介质上的 BOOTAA64.EFI
   （systemd-boot 回退名）为预期入口，这正是其机制依据；
   反之任何未登记 BOOTAA64.EFI 都是确定性执行面，
   不是概率面。

### 2.2 BDS 变量写集（标准后端下只进 RAM）

进 BDS 即无条件发生的变量写（源码依据）：`Timeout`
（PCD 非 0xFFFF 时，NV 属性）、`BootOptionSupport`、
`OsIndicationsSupported`、语言变量（`InitializeLanguage`）、
`ConIn/ConOut/ErrOut`（BeforeConsole 更新）、
`Boot####`/`BootOrder`（默认项注册）、悬空 `Boot####`
删除（CleanLoadOptions）、`BootNext` 删除（存在时）、
`OsIndications` 清位（BootFwUi/PlatformRecovery 时）。
按 KH 审计，标准变量服务为 64 KiB RAM 仿真后端，上述
NV 属性写只进 RAM、跨重启不保留、不落 `uefivarstore`；
介质纪律不覆盖变量面，覆盖手段是 KH §6 构建护栏+
探针前后变量基线 diff（K-5 强归因）。厂商二进制旁路
仍`未知`（V-3）。

### 2.3 纪律覆盖与缺口

- 外接介质：M-X3（未登记 BOOTAA64.EFI/.efi 硬禁止）+
  M-X6（未知介质）+ KP 扫描器（任意条目类型、casefold、
  ESP profile 仅放行登记路径）覆盖确定性执行面。
- **内部卷缺口（主要残余）**：内部 UFS 的 FAT 卷同样在
  FilterNoUSB 枚举内，且排在 USB 之前。现分区面无 ESP、
  无 `\EFI\Microsoft\` 的假设靠 M-P5 登记，内部卷内容
  不在主机清单可核范围；刷第三方 ROM/REC、改 GPT、
  建 ESP 后 M-P5 自动失效的条款是唯一防线。未来
  `linux-boot` ESP 一旦含 BOOTAA64.EFI，默认链将自动
  执行它——这是设计预期，但意味着 ESP 内容变更等同
  启动代码变更，须走 CU §6 清单更新纪律。
- SFN 别名面（LC §2）：LFN 无害名+规范 SFN 字节的
  目录项可被 FatDxe 打开，主机清单扫描看不见；对
  BOOTAA64.EFI 同理（8.3 合法名，SFN 通道开启）。
  缓解仍是零外接/白名单+介质来源纪律。
- 操作面：音量上菜单、BootNext 指向未知项均可绕过
  默认顺序；CU §4「未知启动项不选」覆盖，靠执行纪律。

## 3. F-4 UFP/FFU 与 Mass Storage（默认不自动跑）

- 注册形态：`FFU Mode`（UFPLoader）与 `Mass Storage
  Mode` 均为 `LOAD_OPTION_HIDDEN` 且**无**
  `LOAD_OPTION_ACTIVE`；`BootBootOptions` 只尝试
  ACTIVE 项，故默认链**不会**自动执行二者。BU 原登记
  「默认 BDS 是否选中它未知」可收窄为：默认链不选，
  仅菜单显式选择、BootNext 指向、或平台项
  （GetPlatformBootOptions 未核）可能启动。
- 启动链：UFPLoader.c 无条件 `LoadImage` FV 内的
  `ufpdevicefw.efi`（`PcdUfpDeviveFwFile`）、
  `ApplyUfpPatches`（BU 记为 RemoveSecureBootCheck 类
  补丁）后 `StartImage`，无参数门控、无介质预检。
  应用内部是否扫描 FFU 载荷、写变量/分区：闭源，
  `二进制上下文`+`未知`（BU §3 不变）。
- 邻接面 MassStorage.c：选中后把 UFS LU0（及
  eMMC/SD GUID 候选）BlockIo 分配为 USB MSD LUN
  暴露给主机，音量上退出。**主机 OS 一旦自动挂载
  即可写内部存储**，此面不在 CU 介质纪律覆盖内
  （纪律管设备侧枚举的介质，不管设备被当介质暴露）。
- 纪律覆盖：M-X4 禁 FFU/UFP/capsule 载荷介质在场、
  CU §4 UFP 界面即停，覆盖「应用被启动后有载荷可刷」
  的组合；不覆盖菜单误选本身。建议集成线在探针
  runbook 增记：Boot Manager 菜单出现时只选登记项、
  永不选 FFU Mode/Mass Storage Mode、菜单截图入
  证据包（本文不改 runbook）。

## 4. F-5 systemd-boot/stub ESP 写集（条件枚举）

手册依据（257 档行为，集合未对 257.13 源码逐项核）：

| 写 | 触发条件 | 探针 ESP 可否避免 |
|---|---|---|
| 启动计数改名（`foo+3.efi`→`foo+2-1.efi` 类） | 条目/UKI 文件名含 `+N`/`+N-M` 计数后缀，且经 systemd-boot 启动 | 可：文件名不带计数后缀则不改名 |
| `/loader/random-seed` 原地更新 | ESP 存在该文件；loader（或无 loader 时 stub）读种子、哈希后回写新种子，OS 启动前完成 | 可：探针 ESP 不放 random-seed 文件 |
| `LoaderEntryDefault` 写 | 菜单按 `d` 键，或 OS 侧 bootctl（本内核无 efivarfs，OS 侧不可达） | 操作纪律：不按 d |
| `LoaderConfigTimeout`/OneShot 等 | 菜单 +/- 改超时、OS 侧设置 | 操作纪律 |
| `Loader*`/`Stub*` 变量集（LoaderInfo、LoaderEntrySelected、LoaderEntries、LoaderDevicePartUUID、LoaderImageIdentifier、StubInfo、时间戳类等，volatile 为主） | loader/stub 每次启动设置（stub 仅补未设项） | 不可避免；KH 后端下只进 RAM，基线 diff 归因 |
| `LoaderSystemToken`（NV） | 由 OS 侧 systemd-boot-random-seed.service 生成一次，非 loader/stub 写；本内核无 efivarfs 则不可达 | 首探不涉及 |

- 判定：CU §6「登记 F-5 预期写集前不得宣称 ESP 只读」
  可具体化为：**探针 ESP 若无 random-seed、无计数后缀
  文件名、无未审查 drop-in（`.extra.d`/`loader/addons`/
  `credentials`，只读收集面），且菜单不做 d/+/- 操作，
  则 loader/stub 对 ESP 文件的预期写集为空**；变量写集
  非空但只进 RAM 后端。此结论为手册依据，ESP 首次
  上机仍须 M-P7 对账+前后 diff 实证，不得预称已证。
- 直接以 BOOTAA64.EFI 回退名启动 UKI（无 loader）时：
  无计数改名（计数是 loader 功能），stub 变量与
  random-seed（文件存在时）面仍在。

## 5. F-6 stage1 自动挂载面（当前草案无）

- 脚本审计（哈希见 §0）：挂载仅 proc/sysfs/devtmpfs/
  devpts/tmpfs/configfs/pstore 六类伪文件系统；无块设备
  挂载、无 fsck、无 udev/mdev 自动挂载守护、无
  switch_root；RAM-only 形态停留在 initramfs；
  持久形态未实现、落入紧急 shell（人工面）。
  模块闭包为 TODO 占位，实际模块集未定版。
- 热插拔：窗口内插入 USB 存储，内核只枚举设备节点
  （devtmpfs），busybox init 无自动挂载逻辑，journal
  replay/fsck 无触发者；CU §4 热插拔禁止仍保留为
  纵深防御（防 F-1/F-3 在 BDS 段、及人工误操作）。
- 残余：紧急 shell 与 SSH 登录后的人工挂载属操作者
  行为，靠探针纪律与日志；内核驱动 probe 层的设备
  级写（UFS/充电/PMIC 等）不在 F-6 范围，属驱动面
  未知；pstore 挂载+`/dev/pmsg0` 标记写、dropbear
  临时 host key 均在 RAM/pstore 面，不写块设备。
- stage2（NixOS systemd）将引入 gpt-auto/automount/
  random-seed/bless-boot 等写面，属落盘阶段设计，
  不得沿用本文 F-6 结论。

## 6. F-7 FatDxe 打开卷元数据写（本树不写）

- 枚举/挂载：`FatAllocateVolume`→`FatOpenDevice`
  （Init.c）只读 BPB、读脏位字（`FatAccessVolumeDirty
  ReadDisk`，初始值存为 NotDirtyValue）、读 FAT32
  FSInfo；不写脏位、不写时间戳。随后安装 SFS 协议
  并注册 BeforeExitBootServices flush 事件。
- 打开/读：`FatOpenVolume`（OpenVolume.c）与
  `FatOFileOpen`（Open.c）不置 Dirty；只读打开不更新
  访问时间。`FatOFileFlush`（Flush.c）仅当
  `OFile->Dirty`（发生过写/创建/删除/改名/SetInfo）
  时才回写目录项（访问/修改时间、Archive 位）。
- 真写之后：`FatCleanupVolume`→`FatFlushDirtyCache`
  在每次操作收尾回写 FSInfo 免费簇提示（FAT32 且
  FreeInfoValid）、把脏位字写回 NotDirtyValue、刷
  脏缓存页；BeforeExitBootServices 事件同理。
  注意：若卷入场时已脏，NotDirtyValue 即入场脏值，
  回写为同值扇区写（物理写、逻辑无变化），diff
  不可见但不构成内容变化。
- 判定：CU 原登记「打开卷本身元数据写未知」对
  EnhancedFatDxe 可关闭为**不写**；F-1 删除、F-3
  执行 BOOTAA64.EFI（只读加载）、F-5 改名/种子更新
  触发的回写属各自写面的预期副作用，归因时按
  F-1/F-5 记，不另记 F-7。残余：厂商 UFSDxe 等若
  自带 SFS 提供方服务非 FAT 卷，其打开语义`未知`
  （LC §4 同口径）；PartitionDxe/DiskIo 层无写
  依据但未逐行审计，记次要未核。

## 7. 纪律覆盖汇总与建议（集成线执行，本文不改）

1. F-3 证据等级升级回填 CU §1/§8：回退执行为源码
   实证的确定性面；M-X3 处置强度与 F-1 同级。
2. runbook 增菜单纪律：永不选 FFU Mode/Mass Storage
   Mode，菜单截图入证据包；M-P5 内部卷假设失效
   条件保持硬性。
3. ESP 首次上机预期写集按 §4 表登记；探针 ESP
   默认省略 random-seed 与计数后缀，使文件写集
   预期为空，diff 非空即非预期。
4. F-7 对 EnhancedFatDxe 关闭，CU §5 diff 判定
   不变（非空仍降级 RAM-only 口径、逐项归因）。
5. 未核项：`PcdPlatformBootTimeOut` 值、
   `GetPlatformBootOptions` 平台项清单、
   Boot Manager Menu 应用内部行为、257.13 变量集
   源码逐项核对、厂商 SFS/DXE 旁路。均不阻塞
   P-05M 执行，阻塞「零写已证」宣称。
6. 探针 NO-GO、UNVERIFIED 禁止刷写、L0 冻结、
   CA A/B 与 pstore 三选一待拍板，均不变；索引/
   证据登记待集成线。
