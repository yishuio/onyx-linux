# 闭源厂商 DXE 清单写面分级（2026-12-24，并行 LP）

> 主机侧只读清单/字符串元数据审计：未碰设备、未运行/构建树内代码、
> 未改共享看板。材料为候选构建树 `research/Mu-Silicium-build/`
> 的 onyxPkg 两表、Binaries INF/.efi 字符串与构建产物
> `FV/FVMAIN.Fv.txt`。承 KH
> [EFI_VARIABLE_BACKEND_2026-12-24.md](EFI_VARIABLE_BACKEND_2026-12-24.md)
> §5.1「闭源厂商 DXE 旁路」与 R-068 残余项，把 58+54 条目逐件
> 按写面风险分级。字符串存在只证明代码路径被链接进二进制，
> 不证明探针时必然执行；探针 NO-GO、UNVERIFIED 禁刷不变。

## 0. 结论先行

1. **计数口径修正**：DXE.inc 内 `Binaries/onyx` 共 58 行，其中
   2 行被注释（GpiDxe/GLinkDxe）；APRIORI.inc 54 行。两表并集
   59 件。`USE_CUSTOM_DISPLAY_DRIVER=0`（onyx.dsc:26），故
   CPRDxe/DisplayDxe 条件件不入 FV。APRIORI 仅排序不入包：
   GLinkDxe/GpiDxe/SPSSDxe 只在 APRIORI 列名、DXE.inc 注释或
   缺席，FV 清单 GUID 实查**不在 FVMAIN 内**。最终候选 FV 内
   闭源厂商 DXE 为 **54 件**（W1 11 + W2 27 + W3 16），另有
   5 件未入 FV（见 §4）。KH「58+54」应按此口径理解。
2. **新发现：logfs/blackbox 日志分区写面**。FV 内 7 件模块
   （EnvDxeEnhanced、PILDxe、PmicDxe、QcomChargerDxeLA、
   SdccDxe、UFSDxe、UsbMsdDxe）链接了同一 blackbox 日志库，
   字符串含 `[blackbox] Start write uefi log.`、
   `WriteUefiLogToBlackBoxPartition`、
   `Unable to write complete log to partition`；PmicDxe 另有
   `mount logfs system failed`、`Write Log Buffer to logfs
   partition`，ULogDxe 有 `SpecialLogPartition` 与 `LOGFS:\`。
   官方包 stem 清单含 `logfs_ufs_8mb`，即存在对应日志分区。
   多件另含 `EnableLogFsSyncInRetail`，提示零售同步可能受
   配置门控——门控状态未知。这是此前文档未登记的持久写面：
   即使标准变量后端是 RAM 仿真（KH），UEFI 日志仍可能在
   探针期间写入 logfs 分区。「RAM-only 零写入」口径必须把
   logfs 排除在外或先证门控关闭，不得默认无写。
3. **变量写面**：FV 内 54 件中，字符串层**零命中**
   `SetVariable/GetVariable/uefivarstore/varstore`（DisplayDxe
   的 `Setvariable Logo Image` 与
   `MDP_SaveFirmwareEnvironmentVariable` 只在未入 FV 的条件件
   里）。Binaries 树里虽有 `VariableDxe/`、`VerifiedBootDxe/`、
   `QcomBds/` 目录，但 onyx 两表与 FDF 均未引用，FV GUID
   实查不在 FVMAIN 内——不存在第二变量服务混入。变量旁路
   风险在字符串层未见实证，但 GUID 协议调用不留字符串，
   不能据此宣称零风险（见 §5）。
4. **存储/TZ 直写能力件（W1）共 11 件**，其中 UFSDxe/SdccDxe
   是 BlockIO 提供者且含 RPMB 配置与 `ProvisionRpmbTestKey`
   字符串、UFSDxe 含 storsec TA 的安全写保护配置
   `UFSSetSecureWpConfigBlock`；UsbMsdDxe 含
   `BlkIoProtocol WriteBlocks`（向主机暴露分区读写）；
   TzDxeLA 加载 keymaster TA、ScmDxeCompat 做 QSEE 应用加载
   且有 `ExitBootServicesScmDxeV8EventHandler TZ SMC call`；
   FeatureEnablerDxe 经 Qseecom 加载 TA。这些是探针归因时
   第一梯队嫌疑件。
5. **EnvDxeEnhanced 另有 reset reason 保存/清除字符串**
   （`Failed to save reset reason` / `Unable to clear reset
   reason`），落点（PMIC 寄存器/RTC/SMEM）未知，属持久或
   半持久状态写，须与 logfs 一并登记探针观测。

## 1. 方法与证据等级

- 清单：DXE.inc/APRIORI.inc 文本逐行提取 `Binaries/onyx`
  INF 条目（含注释/条件标注）；INF 取 BASE_NAME/FILE_GUID/
  PE32 文件名；FV 归属以 FILE_GUID 在 `FVMAIN.Fv.txt`
  （104 条 GUID）中出现为准。
- 字符串：对每件 .efi 做 ASCII + UTF-16LE 可打印串提取，
  按 blackbox/分区名/变量词/写词/TZ 词/文件写六类正则命中；
  下表「字符串证据类」即命中类别。未反汇编、未运行。
- 分级是**能力分级**（链接了什么代码路径），不是行为证明：
  W1=字符串实证含持久写/TZ 加载路径；W2=硬件状态/子系统/
  电源类写能力（多为易失或寄存器级，但可改变设备状态）；
  W3=基础服务/信息/总线类，字符串层无持久写证据。
  W3 不等于无写：总线驱动（I2C/SPI/QUP）可写外设寄存器，
  只是无持久落点证据。

## 2. W1 逐件（11 件，探针归因第一梯队）

| 模块 | 写面证据（字符串） | 备注 |
|---|---|---|
| UFSDxe | blackbox 全套；`ConfigRpmbStorPartitions`、`ProvisionRpmbTestKey`、`RPMBReadBlocks`；storsec TA：`UFSSetSecureWpConfigBlock`/`ClearWriteProtect`/`UFSSetLbaWriteProtect` | BlockIO 提供者本身即全盘读写能力；patched 变体入 FV。RPMB provisioning 与安全写保护配置是不可逆类操作，触发条件未知 |
| SdccDxe | blackbox 全套；同 UFSDxe 的 stor/RPMB 配置串；eMMC 分区编程串（`Set GPP partition size`、`boot partition enable` 等） | onyx 为 UFS，Sdcc 实际绑定对象未知；字符串能力面与 UFSDxe 同级 |
| UsbMsdDxe | `BlkIoProtocol WriteBlocks Fails`、`UsbMsdFindPartitions`；blackbox 全套 | USB 大容量存储暴露：主机侧可写分区。探针接 USB 主机时此面打开；patched 变体 |
| EnvDxeEnhanced | blackbox 全套；`save/clear reset reason`；`Refreshing BlockIO Handles` | APRIORI 第二顺位即入场（仅次于 DxeMain/Pcd/IortDt），最早执行的闭源件之一 |
| PmicDxe | `mount logfs system failed`、`Write Log Buffer to logfs partition`；blackbox 全套 | logfs 挂载点实证在此件 |
| ULogDxe | `SpecialLogPartition`、`LOGFS:\` | 日志服务本体；与 blackbox 库是两条日志路径 |
| PILDxe | blackbox 全套；`pil-%s Mount partition`、备份分区镜像加载 | 子系统固件加载（经 TZ 验签），读分区为主、日志写为辅 |
| QcomChargerDxeLA | blackbox 全套 + `logfs`；`MountFatPartition` | 充电路径挂 FAT 分区，目的未知 |
| TzDxeLA | `keymaster` TA 加载、`QseeComDxe.c`、cmnlib 分区加载 | patched 变体。TA 内部持久写（如 keymaster RPMB）不在本审计可见范围 |
| ScmDxeCompat | QSEE 应用加载/请求、ExitBootServices 时 TZ SMC | APRIORI 早期入场；EBS 事件意味着内核交接时仍有 TZ 调用 |
| FeatureEnablerDxe | `FeatureEnablerLoadTA` 经 gQcomQseecomProtocolGuid | patched 变体；TA 用途（显示特性）与持久写关系未知 |

## 3. W2/W3 概要

- W2（27 件）：RPMh 链（RpmhDxe/CmdDbDxe/NpaDxe/VcsDxe/
  ClockDxe/RscDxe/ICBDxe）写电源/时钟投票；PMIC/充电链
  （PmicGlinkDxe/ChargerExDxe/EXFG/EXCP/UsbPwrCtrlDxe）写
  充电与电量计寄存器；电池认证 OneWireDxe/Ds28e30Dxe 与
  认证芯片通信（计数器写未知）；子系统链
  （SSRDxe/PILProxyDxe/Smp2pDxe/IPCCDxe/ShmBridgeDxeLA）
  做重启/共享内存桥；USB 链（UsbConfigDxe 含
  `usb_overwrite_cfg`、UsbInitDxe/UsbDeviceDxe/
  UsbfnDwc3Dxe/XhciDxe/XhciPciEmulation）改控制器状态；
  HALIOMMU/SPMI 为硬件编程面。这些写多为易失/寄存器级，
  但充电参数与认证芯片状态可能跨重启保留，探针前后
  电池/充电状态 diff 应登记。
- W3（16 件）：ButtonsDxe、ChipInfo、DALSys、DDRInfoDxe、
  HWIODxeDriver、PlatformInfoDxeDriver、ProjectInfoDxe、
  PwrUtilsDxe、Qup、I2C、SPI、DALTLMM、TsensDxe、SmemDxe、
  UCDxe（Cipher/Hash/Mac 加密服务）、RngDxe。字符串层无
  持久写证据；ProjectInfoDxe 有 `ProjectInfoStoreSmem`
  （SMEM 易失）。

## 4. 未入 FV 的 5 件（防误判）

| 模块 | 状态 | 若启用写面 |
|---|---|---|
| DisplayDxe | 条件件，`USE_CUSTOM_DISPLAY_DRIVER=0` 不入 FV | W1 级：`Setvariable Logo Image`、`imagefv_b` 加载、blackbox 全套。将来启用自定义显示驱动必须重做本审计 |
| CPRDxe | 同上条件件 | W2（电压/时钟） |
| GpiDxe | DXE.inc 注释、APRIORI 列名，GUID 不在 FV | 含 blackbox 全套字符串，启用即 W1 |
| GLinkDxe | 同上 | W3 倾向 |
| SPSSDxe | 仅 APRIORI 列名，DXE.inc 缺席，GUID 不在 FV | 含 `abl_keymint_shared_info`、`LoadSPSS`，启用即 W2/W1 边界 |

另：Binaries 树内未被引用的 VariableDxe/VerifiedBootDxe/
QcomBds/FvUtilsDxe/QRKSDxe/SecRSADxe/RmVmDxe 等目录不在
onyx 构建引用链内（两表+FDF 文本核对、FV GUID 核对），
不构成当前候选 FD 写面；上游合并若引入须重审计。
表外闭源件 ufpdevicefw（Extra.fdf.inc 引入，GUID
643D4788… 在 FV 内）承 BU 审计：读 SecureBoot 状态与
FFU 头校验，SetVariable 行为未知，维持 W1 观察位，
不在本表 54 件计数内。

## 5. 边界与残留未知

- 字符串缺席不证代码缺席：协议 GUID 调用、SMC 立即数、
  加密/压缩字符串均可无痕。W3 与「变量零命中」只是
  字符串层结论。
- blackbox/logfs 的触发条件（每次启动写、仅异常写、
  `EnableLogFsSyncInRetail` 门控默认值）未知；logfs 分区
  在本机 GPT 中的确切名称/大小未核（官方包 stem 为
  `logfs_ufs_8mb`，本机 by-name 136 条未在本线复核）。
- RPMB provisioning、storsec 写保护、keymaster TA 内部写
  的触发条件全未知；字符串存在可能只是共享库死代码。
- .patched.efi 变体（UFSDxe/TzDxeLA/FeatureEnablerDxe/
  UsbConfigDxe/UsbMsdDxe）与原版差异未在本线审计，
  承既有补丁登记。
- 真机行为零验证；本分级不改变探针 NO-GO 与
  UNVERIFIED 禁刷。

## 6. 对探针口径的建议（供集成线登记，本文不改看板）

1. RAM-only 口径增补 logfs 项：探针前后对 logfs 分区做
   只读哈希/元数据 diff（与 KH K-5 uefivarstore diff 并列）；
   有变化归因 blackbox/ULog 路径，不与变量后端混淆。
2. 探针介质/主机纪律增补 UsbMsd 面：探针期间 USB 主机
   不得对暴露的 MSD 分区做写操作，枚举到 MSD 即登记。
3. R-068 残余项可由「厂商二进制旁路全未知」收窄为
   「W1 11 件能力清单已定版（logfs/RPMB/storsec/keymaster/
   MSD/TA 加载）；触发条件与真机行为未知」。
4. 启用 DisplayDxe/GpiDxe/SPSSDxe 或引入 Binaries 树内
   未引用件（尤其 VariableDxe）即触发本审计重做。

## 附表：59 件全清单（54 入 FV + 5 未入）

表列：D=DXE.inc 列名，A=APRIORI.inc 列名（列名不等于入 FV，
以级列「未入FV」为准）。证据类：blackbox=日志分区写串，
partname=分区名字面命中，varword=变量词，writeword=写词，
tzword=TZ/QSEE 词，filewrite=文件写词。

| 级 | 模块 (BASE_NAME) | 表 | 大小 B | efi | SHA256 前12 | 字符串证据类 |
|---|---|---|---|---|---|---|
| W1 | EnvDxeEnhanced | DA | 73728 | EnvDxeEnhanced.efi | `c4df119ecc81` | blackbox |
| W1 | FeatureEnablerDxe | DA | 32768 | FeatureEnablerDxe.patched.efi | `1b3cb967e236` | tzword |
| W1 | PILDxe | DA | 122880 | PILDxe.efi | `2e3c8f6c8795` | blackbox,tzword |
| W1 | PmicDxe | DA | 270336 | PmicDxeLa.patched.efi | `f75059699531` | blackbox |
| W1 | QcomChargerDxeLA | DA | 135168 | QcomChargerDxeLA.efi | `7d4a2e921ed4` | blackbox,partname |
| W1 | ScmDxeCompat | DA | 53248 | ScmDxeCompat.efi | `0e09a5c37814` | tzword |
| W1 | SdccDxe | DA | 131072 | SdccDxe.efi | `d15dce6c7095` | blackbox,writeword |
| W1 | TzDxeLA | DA | 69632 | TzDxeLA.patched.efi | `f55fadca05bc` | tzword |
| W1 | UFSDxe | DA | 159744 | UFSDxe.patched.efi | `e2b471a48a18` | blackbox,partname,writeword,tzword |
| W1 | ULogDxe | DA | 77824 | ULogDxe.efi | `e0afb3dd9aa5` | blackbox |
| W1 | UsbMsdDxe | DA | 69632 | UsbMsdDxe.patched.efi | `3687db0ce84b` | blackbox,partname,writeword |
| W2 | ChargerExDxe | DA | 32768 | ChargerExDxe.efi | `89415923cd6c` | - |
| W2 | ClockDxe | DA | 376832 | ClockDxe.patched.efi | `342791d7176d` | - |
| W2 | CmdDbDxe | DA | 32768 | CmdDbDxe.efi | `58f1a772475e` | - |
| W2 | Ds28e30Dxe | D- | 53248 | Ds28e30Dxe.efi | `52a9de1d4709` | - |
| W2 | EXCP | DA | 32768 | ExCp.efi | `d5915bee8a2b` | - |
| W2 | EXFG | DA | 40960 | ExFg.efi | `7fa1eb72724c` | - |
| W2 | HALIOMMU | DA | 143360 | HALIOMMUDxe.efi | `f1f3723d635f` | - |
| W2 | ICBDxe | DA | 188416 | ICBDxe.efi | `aadb47fff90a` | - |
| W2 | IPCCDxe | DA | 36864 | IPCCDxe.efi | `79eb532d6774` | - |
| W2 | NpaDxe | DA | 77824 | NpaDxe.efi | `10bed3fcf08c` | - |
| W2 | OneWireDxe | D- | 53248 | OneWireDxe.efi | `89c95f556696` | - |
| W2 | PILProxyDxe | DA | 40960 | PILProxyDxe.efi | `3a079c5736dc` | - |
| W2 | PmicGlinkDxe | DA | 49152 | PmicGlinkDxe.efi | `cf4aa890f69b` | - |
| W2 | RpmhDxe | DA | 65536 | RpmhDxe.efi | `c51d7927cf1f` | - |
| W2 | RscDxe | DA | 36864 | RscDxe.patched.efi | `50816f478551` | - |
| W2 | ShmBridgeDxeLA | DA | 36864 | ShmBridgeDxeLA.efi | `db856e59c5d4` | - |
| W2 | Smp2pDxe | D- | 45056 | Smp2pDxe.efi | `21aa75c8dbe2` | - |
| W2 | SPMI | DA | 49152 | SPMIDxe.patched.efi | `c6008d56d455` | - |
| W2 | SSRDxe | D- | 57344 | SSRDxe.efi | `23c84044895e` | - |
| W2 | UsbConfigDxe | DA | 94208 | UsbConfigDxe.patched.efi | `33c788263ce6` | - |
| W2 | UsbDeviceDxe | DA | 53248 | UsbDeviceDxe.efi | `94a3892ecac9` | partname |
| W2 | UsbfnDwc3Dxe | DA | 98304 | UsbfnDwc3Dxe.efi | `ebe07259506c` | partname |
| W2 | UsbInitDxe | D- | 32768 | UsbInitDxe.efi | `8b63c30df5bf` | - |
| W2 | UsbPwrCtrlDxe | DA | 40960 | UsbPwrCtrlDxe.efi | `a0d7b03112fd` | - |
| W2 | VcsDxe | DA | 69632 | VcsDxe.efi | `6c44404cb140` | - |
| W2 | XhciDxe | DA | 90112 | XhciDxe.efi | `17c307fad7c1` | - |
| W2 | XhciPciEmulation | DA | 40960 | XhciPciEmulationDxe.efi | `b86509f52a54` | - |
| W3 | ButtonsDxe | DA | 40960 | ButtonsDxe.patched.efi | `3ce59496f210` | - |
| W3 | ChipInfo | DA | 49152 | ChipInfoDxe.efi | `3566a54851e3` | - |
| W3 | DALSys | DA | 278528 | DALSYSDxe.efi | `0d980cb31cd3` | partname,tzword |
| W3 | DALTLMM | DA | 49152 | TLMMDxe.efi | `07014ab47a95` | partname |
| W3 | DDRInfoDxe | DA | 45056 | DDRInfoDxe.efi | `825d8b864d78` | - |
| W3 | HWIODxeDriver | DA | 32768 | HWIODxe.efi | `e796851628a3` | - |
| W3 | I2C | DA | 61440 | I2CDxe.efi | `8aeff0f8bbab` | - |
| W3 | PlatformInfoDxeDriver | DA | 32768 | PlatformInfoDxe.efi | `c91caa5a4f7f` | - |
| W3 | ProjectInfoDxe | DA | 49152 | ProjectInfoDxe.efi | `0fb366e48006` | - |
| W3 | PwrUtilsDxe | DA | 32768 | PwrUtilsDxe.efi | `eb4eacfd0ff7` | - |
| W3 | Qup | DA | 28672 | QupDxe.efi | `31c667195ada` | - |
| W3 | RngDxe | DA | 36864 | RngDxe.efi | `ca4c41c05ee6` | - |
| W3 | SmemDxe | DA | 40960 | SmemDxe.efi | `6a7569cb48d1` | - |
| W3 | SPI | DA | 61440 | SPIDxe.efi | `b3a1f5d89014` | - |
| W3 | TsensDxe | DA | 40960 | TsensDxe.efi | `ac678f120639` | - |
| W3 | UCDxe | DA | 192512 | UCDxe.efi | `970d1aa843a7` | - |
| 未入FV | CPRDxe | DA | 69632 | CPRDxe.efi | `7afeab6a9ed9` | - |
| 未入FV | DisplayDxe | DA | 442368 | DisplayDxe.efi | `f361c070a405` | blackbox,partname,varword,tzword |
| 未入FV | GlinkDxe | -A | 61440 | GLinkDxe.efi | `5d574d04ffd0` | - |
| 未入FV | GpiDxe | -A | 90112 | GpiDxe.efi | `84e3c55fde23` | blackbox,tzword |
| 未入FV | SPSSDxe | -A | 36864 | SPSSDxe.efi | `5ab081de753b` | - |
