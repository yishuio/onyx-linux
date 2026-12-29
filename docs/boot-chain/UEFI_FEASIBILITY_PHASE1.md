# ONYX-LINUX 第一阶段：UEFI 可行性研究报告

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735，Adreno 825，16 GB RAM，HyperOS 3 / Android 16，内核 6.6.77 Android GKI）
- 日期：2026-12-24（Asia/Shanghai）；上游源码访问日期同日
- 范围：云端只读研究。**未接触设备，未执行 fastboot/adb，未写入任何分区，未做设备测试。** 本报告不包含可直接执行的刷写操作；文中出现的 `fastboot boot` 仅为未来 RAM-only 探针的设计与门禁，需用户单独明确授权后才可考虑。
- 证据等级：`已验证（本项目）`（交接资料中的只读采集）/ `已验证（第三方）`（公开仓库记录的 onyx 真机结果，本项目未复现）/ `源码依据` / `理论兼容` / `未知`。
- 交接资料：`~/workspace/user/files/ONYX_LINUX_PACKAGE.md`（2486 行），重点为第 5 节 UEFI_PORTING 与第 6 节 UEFI_TEST_MATRIX。本报告在其基础上核对上游现状，不覆盖历史报告。

## 0. R-001 更正说明（重要，先于一切结论）

用户 2026-12-24 明确更正：

> 此前报告的 Bootloader 已解锁是真实设备状态。设备使用 KSU/SUSFS 相关隐藏机制，可能伪装 `ro.boot.*`、AVB 和 Verified Boot 状态。

据此：

1. **R-001 更新为：「Bootloader 已解锁（用户确认）；系统属性存在隐藏/伪装，独立验证待完成」。**
2. 不得仅凭 `ro.boot.flash.locked`、`ro.boot.vbmeta.device_state`、`ro.boot.verifiedbootstate`（交接资料中分别为 `1` / `locked` / `green`，且 `veritymode=enforcing`）判断真实锁定状态——这些是**内核暴露、且可能被隐藏模块修改后的属性**，与真实 Bootloader 状态是三层不同的东西，后续分析必须区分：(a) 真实 Bootloader 状态（用户确认：已解锁）；(b) 内核暴露属性；(c) KSU/SUSFS 隐藏模块修改后的属性。交接资料已记录 `CONFIG_KSU=y`、`CONFIG_KSU_SUSFS=y`、`SPOOF_UNAME=y`、`SPOOF_CMDLINE_OR_BOOTCONFIG=y`，且 `uname` 与 `/proc/version` 不一致，这与「属性可被伪装」互相印证（`已验证（本项目）`，见交接资料 README/PROJECT_STATUS）。
3. 原始证据保留，不覆盖历史报告；本报告仅在结论层重估。
4. **不得为了验证而重新锁定 Bootloader 或关闭安全保护。** 独立验证只能走只读、非破坏路径（见 §9 A 阶段门禁），且需用户批准。
5. 对 A–F 门禁的影响：旧矩阵 G1「Bootloader 状态矛盾 → UNKNOWN → 全部 BLOCKED」**部分解除**——真实状态按用户确认取「已解锁」，不再以属性冲突本身作为阻塞理由；但「独立验证待完成」仍保留为 A 阶段前置核对项（只读确认 fastboot 通道行为与槽位状态），且其余阻塞（无 onyx UEFI 成品、打包缺陷、`fastboot boot` 未在本机验证、电量、recovery/恢复路径未验证）**不因 R-001 更正而解除**。详见 §8/§9 的门禁重估表。


## 1. 项目源码链接及 commit 表（2026-12-24 核对）

| 仓库 | URL | 默认分支 | HEAD（完整） | 与 onyx 的关系 | 证据 |
|---|---|---|---|---|---|
| Mu-Silicium | https://github.com/Project-Silicium/Mu-Silicium | `main` | `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`（2026-12-22，SM7225/kiev，与 onyx 无关） | 上游 EDK2 平台，含 `Platforms/Xiaomi/onyxPkg` | `源码依据`（ls-remote + 浅克隆文本核对） |
| Mu-Silicium 最新 release | 同上 Releases | — | tag `v4.2` → `8c9db110c7676e63c0ced63fe86815028ad84793`（2026-12-01，单资产 `UEFI-Images.zip` 44,966,192 B） | 无 onyx 专属资产；zip 内部未下载实查 | `源码依据` + 资产内部`未知` |
| UniXNU-onyx | https://github.com/Firef1yfly/UniXNU-onyx | `main`（唯一分支，无 tag/release） | `e7962aa660c0dba96dfae2c9664f7bea90d58095`（2026-12-06） | 第三方诊断 FD + 补丁系列 0001、0007–0032 | `源码依据` |
| Device-Binaries | https://github.com/Project-Silicium/Device-Binaries | — | `8a0af9f69b01d126f016753f8909bf2d5b4ed3b0` | `onyx/` 厂商 DXE 二进制（Mu-Silicium `Binaries` 子模块） | `源码依据`（ls-remote） |
| Guides | https://github.com/Project-Silicium/Guides | — | `512f83009c4bd2ddf5c7248663e909d3e9f0a6a4` | Arch-Linux / Porting 指南，交接资料标 Outdated | `源码依据`（ls-remote） |

onyx 相关最近提交（GitHub API 只读，`path=Platforms/Xiaomi/onyxPkg`）：

| 日期 (UTC) | Commit | 信息 | 作者 |
|---|---|---|---|
| 2026-11-10 | `97b118203ba3138caec89c6beefb8e5ec593f934` | `onyx: Update Port` | Robotix22 |
| 2026-08-29 | `a8ca6f0d63709a55f66e8f68b0356da4a7cc75d5` | `Update ACPI Usage` | Robotix22 |
| 2026-08-21 | `debde7c44a1ba848d690f7b15a0c90a10767b526` | `Qcom: Remove useless Drivers` | Robotix22 |
| 2026-05-23 | `ba183b73ebe6210eb8d7af4ce6325b3a28e78333` | `Add Support for onyx` | Robotix22 |

`Resources/Configs/onyx.toml` 最近提交 `ef2be14499e1b5c980b1608dd7b166548ba3f905`（2026-07-16）；`Resources/DTBs/onyx.dtb` 自初始添加 `ba183b73…` 后未更新。

**与交接资料的差异（上游现状核对结论）：基本无变化。** onyx 仍 `Inactive`、Linux Boot ❌、CI 只构建 Active、无 onyx 成品、onyxPkg 最近提交仍为 `97b1182…`；仓库 HEAD 已推进但与 onyx 无关。新增观察点仅两处：v4.2 release notes 出现 “Updated `onyz` Port”（疑 onyx 笔误，未证实，且 zip 内部未实查，不能据此认为含 onyx 镜像）；UniXNU-onyx HEAD 仍为交接资料所记 `e7962aa6…`，自 2026-12-06 静止至今。细节差异见 §3.3。

## 2. Mu-Silicium onyx 现有适配程度与代码结构

### 2.1 Status.md 状态（源码依据）

`Status.md` 以 **Xiaomi Poco F7** 名义列 onyx（未单列 Redmi Turbo 4 Pro；国行 `25053RT47C` 与 Global POCO F7 的差异在上游未区分，`未知`，不得因代号相同认定可互刷——本报告亦不涉及刷写）：

- **State: Inactive**；Codename: `onyx`；Contributors: Robotix（https://github.com/Robotix22/）。仓库无 `CODEOWNERS`，只能确认贡献者，不能确认正式 maintainer 身份。
- Display ✅ / Internal Storage ✅ / Side Buttons ✅ / USB Device Mode ✅ / Mass Storage ✅；USB Host ❌ / USB PD ❌ / Windows Boot ❌ / **Linux Boot ❌**。

注意：Status 的 ✅ 是上游声明，本项目未复现；第三方实测显示面板仅 DEBUG 文本后浅蓝、无菜单（§3），与「Display ✅」之间存在口径差，引用时须注明。

### 2.2 onyxPkg 结构（源码依据，HEAD `96d84de…` 文本核对）

```text
Platforms/Xiaomi/onyxPkg/
├── DeviceBuild.py
├── onyx.dec                 （空文件）
├── onyx.dsc
├── onyx.fdf
├── Include/{APRIORI.inc, DXE.inc, RAW.inc}
└── Library/{ConfigurationMapLib, MemoryMapLib}/
```

无 `FdtBlob/`、无 `Drivers/`、无 ACPI 表目录——onyx 专属代码只有两个 Library，其余全部复用通用包与厂商二进制。

- **`onyx.dsc`**：`PLATFORM_GUID=41AD30D5-DD2C-47BB-8508-0E9BA1CB8E1D`；`USE_CUSTOM_DISPLAY_DRIVER=0`（走 `SimpleFbDxe`，厂商 DisplayDxe/Panel XML 不编译）；`!include BonitoPkg/BonitoPkg.dsc.inc`；`PcdSystemMemoryBase=0x80000000`；主核栈 `0xA760D000+0x40000`；帧缓冲 1280×2772×32；SMBIOS Model `Poco F7` / RetailModel `onyx`；`[Components]` 中 `#onyx/AcpiTables.inf` 被注释。
- **`onyx.fdf`**：`[FD.SILICIUM_UEFI] BaseAddress=$(FD_BASE) Size=$(FD_SIZE) BlockSize=0x1000`（数值由构建系统从 `onyx.toml` 注入）；FvMain 依次 include APRIORI/DXE/RAW，含 `RamManagerDxe`、`SmbiosDxe`、`IortDtDxe`、`QcomPkg/Extra.fdf.inc`；**ACPI 三件套（`AcpiTableDxe`/`AcpiPlatformDxe`/`AcpiTables.inf`，fdf:94-96）、`DtPlatformDxe`（fdf:102）、DTB FREEFORM 段（fdf:103-104，GUID `25462CDA-221F-47DF-AC1D-259CFAA4E326`）全部被注释**，且注释指向的 `onyxPkg/FdtBlob/sm8735-xiaomi-onyx.dtb` 在树中不存在——取消注释也不能直接构建。
- **`Include/APRIORI.inc` / `DXE.inc`**：大量 `Binaries/onyx/QcomPkg/Drivers/*` 厂商二进制（SMEM/DALSYS/HWIO/ChipInfo/HALIOMMU/Clock/Rpmh/Tz/TLMM/Qup/I2C/SPMI/Pmic/UFS/PIL/GLink/Usb*/Buttons/Charger 等）+ EDK2 标准驱动（DiskIo/Partition/Fat、VariableRuntime、BdsDxe、UsbBus/UsbKb/UsbMassStorage、GraphicsConsole 等）。显示二选一：厂商 DisplayDxe（当前关）或 SimpleFbDxe（当前开）。
- **`Include/RAW.inc`**：`SecParti.cfg`、`uefipil.cfg` 无条件包含；Panel XML 仅在自定义显示驱动开启时包含（当前不生效）。
- **`Library/MemoryMapLib.c`**：静态初始映射——`UEFI_FD 0xA7100000+0x300000`、`FD_Reserved 0xA7000000+0x100000`、`UEFI_FD_Reserved 0xA7400000+0x200000`、栈 `0xA760D000+0x40000`、`Kernel 0xA8000000+0x10000000`（256 MiB，Reserv XN，ABL 加载区）、`DXE_Heap 0xBAE40000+0x1D1C0000`、`Display_Reserved 0xFC800000+0x2B00000`，及 SMEM/XBL_DT/AOP/PIL_Reserved 与 USB/TLMM/SMMU/APSS_HM 等 MMIO。**这是早期预留/MMIO/heap 表，不是运行时整机 RAM 描述符**（运行时来自 `EFI_RAMPARTITION_PROTOCOL` + RamManager 扩展，见 §5）。
- **`Library/ConfigurationMapLib.c`**：`NumCpus=8`、`EnableShell=1`、`SharedIMEMBaseAddr=0x14680000`、`EnableUfsIOC=1`、**`EnableACPIFallback=0`**、`ShmBridgememSize=0xA00000` 等约 40 项。
- **`DeviceBuild.py`**：`PackagesSupported=("onyxPkg")`，AARCH64，DEBUG/RELEASE，工具链默认 CLANGPDB；必需子模块 Binaries、Common/Mu、Common/Mu_OEM_Sample、Mu_Basecore、Silicium-ACPI、openssl；`FlashRomImage` 不刷写（交接资料）。
- **`Resources/Configs/onyx.toml`** 全字段：`[boot_shim] requires_kernel_header=true`；`[uefi_fd] base=0xA7100000 size=0x300000`；`[boot_image_kernel] kernel_compression="gzip" append_dtb=true`；`[boot_image] header_version=4`。
- **`Resources/DTBs/onyx.dtb`**：483,524 B（blob `cf2744d5e1e6f89bdfdfcbdadc47f1876b516dab`）；同目录 `onyx.dts` 为 Tuna SoC 级 DT（`compatible="qcom,tuna"`、`qcom,msm-id=<0x28f 0x10000>`、`board-id=<0 0>`、`memory.reg` 全零、含 Adreno 825 节点），非完整板级 DT，板级适用性`未知`。该 DTB 用于 boot image 追加（`append_dtb=true`），不嵌入 FV。
- **`BootShim/BootShim.S`**（上游现状）：`_Head: adr x1,_Payload; b _Start`；kernel header 中 `text_offset` 字段填 `.quad FD_BASE`（绝对地址）、`image_size` 填 `.quad FD_SIZE`、flags=0、magic `ARM\x64`；`_Start` 把 FD_SIZE 字节从 payload（x1）以 16 B 步进拷到 FD_BASE 后 `br` 跳入；**全文件不读不写 x0**（保留 ABL 传入值）。这与 §4 的 onyx ABL 语义冲突，是上游打包在 onyx 上必挂的根源。

### 2.3 CI / release（源码依据）

`.github/workflows/` 仅 `active_devices.yml`：在 ubuntu-24.04 执行 `build_active_devices.sh -r DEBUG`；该脚本从 `Status.md` 解析 `**State:** Active` 的 codename 逐个构建。onyx 为 Inactive ⇒ **CI 不构建 onyx**。最新 release v4.2（2026-12-01）单资产 `UEFI-Images.zip`；notes 含 “onyz” 字样（疑笔误），zip 内部未实查，故「v4.2 无 onyx 镜像」为逻辑推断（Inactive + 只构建 Active），非资产实查，证据等级`源码依据`（推断部分须注明）。

### 2.4 适配程度小结

onyx 在上游是「有平台包、无成品、无 Linux 路径」的 Inactive 移植：FD 布局、内存/配置表、厂商 DXE 驱动集、SimpleFb 显示、UFS/USB device 等 UEFI 阶段组件齐备（源码层面），但 DT/ACPI 发布被注释、BootShim 打包与 onyx ABL 不兼容、显示菜单/GOP 未被第三方实测证实、Linux Boot 明确 ❌。**当前 onyx UEFI 不得直接交给 Linux/NixOS**（`源码依据` + `已验证（第三方）`）。


## 3. UniXNU-onyx 诊断 FD：能提供什么、不能证明什么

仓库 https://github.com/Firef1yfly/UniXNU-onyx ，`main` 唯一分支，HEAD `e7962aa660c0dba96dfae2c9664f7bea90d58095`（2026-12-06），**无 tag、无公开 release、无公开 FD/boot.img 下载**（`源码依据`）。自交接资料记录以来无新提交。

### 3.1 诊断 FD 清单（docs/firmware-acceptance.json）

- `fd_bytes=3145728`（3 MiB），`fd_sha256=19e7be641854c69a320cb6e216003ae4c498180dadef1e5e062c78af3d9f2283`，**`hardware_tested=false`**；FD 本体不在仓库内（本地路径清单）。
- 结构：outer FV 6 个 FFS、LZMA 内层 FV 解码 8,671,240 B / 112 个 inner FFS、9 个必需模块齐全、SEC guard 标记 14 查 0 缺。清单自述仅证明结构与模块存在，不证明认证、dispatch 或 boot。
- 来源为 dirty 工作树（uefi `1d0f1e41018b2519ab9b41b60ac073453e346ba0` dirty、unixnu `fdf81eaa832ce5c850d3c53c698407aa722a4653` dirty），非干净可复现构建；FD 亦非 bit-reproducible（PcdDxe RSDS 8 B 差异）。
- **时效警告**：该清单对应 2026-11-29 的 preboot 诊断 FD；此后已有更新 FD 上过实机（0030/0031/v4 探针等，哈希见仓库 bringup 记录），但清单未更新。引用 `19e7be64…` 时必须注明它不是最新构建，`hardware_tested:false` 只针对该产物。

### 3.2 实机进度（已验证（第三方），含推断降级）

README 头部结论：固件在实机运行、DXE dispatch、从 dispatch 路径直接 `StartImage` UniXNU、到达菜单 10 s 自动启动倒计时；面板不显示菜单、随后复位回 Android；可见数屏 DEBUG 文本后变均匀浅蓝；**从未可见地到达 boot option/菜单/OS，从未刷写，全部 `fastboot boot`**。

证据降级： 「到达倒计时」主要由 USB 离开时长的时间线推断得出，补丁 0028 自述 20 s 窗口无法区分 SUCCESS stall 与「倒计时 + XNU 尝试 + 复位」——即 **StartImage 后是否真正进入菜单倒计时，现有记录不能与 hand-off 成功后 stall 区分**（推断级）。最新 v4 读数（130 s 窗口无返回）同样不能证明驱动已 dispatch 或 GDSC 状态；0031 早期「存活」结论已被仓库 review 记录正式撤回改判 inconclusive。

已实测的终端行为模型（`已验证（第三方）`，hash 绑定 ladder 记录）：SError/bus fault → 约 57 s 复位回 Android；`ResetSystem(EfiResetCold)` 为 no-op（PSCI SMC 不复位）；`CpuDeadLoop` 在约 130 s 窗口内不返回。推论：`no-return` 永不证明到达菜单；面板灰/浅蓝本身 inconclusive（stock dtbo 面板 `dsi_cmd_mode` 自刷新 ABL 最后一帧）。

### 3.3 补丁系列与脚本（源码依据）

`patches/uefi/` 共 27 片（0002/0003 已撤回），累积 apply 到干净 `Firef1yfly/Mu-Silicium`（0012 除外打 UniXNU 树）：

| 编号 | 主题 |
|---|---|
| 0001 | BootShim 保留运行时 x0；`image_size = FD_SIZE + (_Payload−_Head)`（shim+FD） |
| 0007 | BootShim 双向 overlap 拷贝 + `dc cvac/dsb/ic iallu/isb` cache 维护 |
| 0008 | SEC FDT/initrd fail-closed 守卫（OnyxHandoff，仅接受 `Kernel`/`XBL_DT` 保留区，先所有权后解引用，`ONYX_FDT_HANDOFF` 开关） |
| 0009 | DSC/FDF 集成：UniXNU 栈、Advanced Logger、FdtLib、PE `/FILEALIGN:0x1000`、SEC `-DONYX_FDT_HANDOFF=1`、帧缓冲 1280×2772 |
| 0010/0013 | host 测试（mock ABI，无硬件证据） |
| 0011 | bring-up report 驱动（DEBUG checkpoint 后停机） |
| 0014 | DeviceBootManagerLib 内 hand-off（连 block 设备、LoadImage+StartImage） |
| 0015 | OnyxBdsFallbackDxe（后证 BdsArch/TPL 原因在此板无效） |
| 0016–0019 | OnyxPreBootDxe 及其 dispatch 位置排序（SimpleFbDxe → UniXNURamDiskDxe → ButtonsDxe → PreBoot） |
| 0020 | LoadImage 失败后无 boot policy 重试 |
| 0021–0027 | 诊断编码演进（GOP 颜色/时间码/outcome 长度码） |
| 0028–0029 | Display_Reserved/Display_Demura 闪烁探针（均未闪，非 scanout） |
| 0030 | MDSS `0x0AE00000` 只读 scout：首读 fault，显示 GDSC 域 collapsed |
| 0031–0032 | GDSCR POWER_ON gate / 清 SW_COLLAPSE 后再碰 MDSS |

要点澄清（与交接资料旧表述的差异）：

- **`text_offset=0` 不在 BootShim 补丁里**：补丁后 header 该字段仍为 FD_BASE（packer 校验用），清零由打包脚本 `scripts/make-menu-image.py` 在打包后完成，原值记入 `boot.json`。
- **APRIORI 顺序未被补丁系列修改**：交接资料提及的 APRIORI 临时修复是未入系列的诊断实验；现行解法是 DXE.inc 位置排序（0016–0019）。勿把旧修复当现行方案引用。
- 旧审计基线 `664c8412…`/`f77f9457…` 已被补丁系列基线 `1d0f1e41…` 前移；旧审计指出的 BootShim 强写 appended DTB、`image_size` 只写 FD_SIZE、FILEALIGN 0x200、无 AdvancedLogDxe 已被 0001/0007/0009 逐项修正。
- 仓库文档自相矛盾：`board.example` 旧文档写 true、README/board.toml 现为 false，porting.toml firmware 仍 `planned`；引用时以文件实查为准。

`scripts/`（主机侧，本研究未运行）：`accept-firmware.py`（FD 字节级结构验收，仅结构判据）、`check-firmware-inputs.py`（补丁 blob 与 onyx.toml/DSC/FDF 漂移检查，fail-closed）、`make-menu-image.py`（打包 + 清零 text_offset + 记录 boot.json）、`device-ladder.py`（实机证据 harness 设计：拒绝哈希不符/text_offset 非零镜像，verdict 由 USB presence 时间线导出，命令 allowlist 排除分区写；**本项目未运行、未授权运行**）、`onyx-dispatch-probe.py`（dispatch 停点时间编码）等。

### 3.4 价值边界

**能提供**：onyx ABL `text_offset` 跳转语义与清零打包法（实测硬约束）；BootShim 正确形态；SEC FDT/initrd 守卫设计；绕 BDS hand-off 与 dispatch 排序经验及三个已证伪触发点（BdsArch/ReadyToBoot/TPL）；无串口观测方法论（DEBUG→framebuffer、时间编码、hash 绑定）；显示 GDSC collapse 定位；终端行为模型。

**不能证明**：菜单可见/可交互、OS 启动、存储/触摸/GPU/网络/电源可用；倒计时与 stall 的区分；内存安全（守卫用静态 map，x0/FDT/initrd 所有权保留仍未解，DTS DRAM 零占位）；构建可复现性；历史「到达菜单」观察未绑定精确哈希。


## 4. ABL 对 UEFI EFI Image / boot image 的要求

证据分层：`onyx 第三方实测` ≠ 本项目实测；`旁证` = 同 SoC/同厂商/相近 Qualcomm 平台；`规范` = Android/arm64 通用规范。

| 事项 | 结论 | 证据等级 |
|---|---|---|
| Boot image header | 上游 onyx 配置 `header_version=4`、`requires_kernel_header=true`、`append_dtb=true`；UniXNU onyx 实际镜像约 20.8 MB，kernel field 内 FD 在 shim offset 256 并带约 847 KB DTB。header 版本是机型相关参数（pipa v1、kebab v2），不得跨机型照搬 | `源码依据` + `已验证（第三方）` |
| **`text_offset`** | **onyx ABL 跳转地址 = load address + `text_offset`**；stock `boot_a` 该字段为 0；上游 BootShim 写 `FD_BASE=0xA7100000` ⇒ CPU 跳到 RAM 之外、`Booting OKAY` 后不执行回 fastboot；清零后自跳转 shim 能挂住设备，机制得证。通用 arm64 规范要求 Image 放在距 2 MiB 对齐 base 为 text_offset 处调用——onyx ABL 行为与上游 shim 约定冲突，且非 Qualcomm 通用规则（sweet/SM7150 行为不同） | `已验证（第三方）`（onyx）；规范为`源码依据` |
| **`image_size`** | 必须覆盖 shim+FD（UniXNU 记录 `0x300100` = 256 B shim + 3 MiB FD；交接资料另一记录 112 B shim → `0x300070`，以实际 shim 大小为准）；只写 FD_SIZE 会被 packer 驳回 | `已验证（第三方）`（打包值）；是否所有 ABL 版本都要求精确值`未知` |
| shim+FD 模型 | `kernel = BootShim + SILICIUM_UEFI.fd`，shim 把 FD 拷到 FD_BASE 后跳入；FD base/size 由 `onyx.toml` 给出（`0xA7100000`/`0x300000`） | `源码依据` |
| x0 / FDT | ABL 入口 x0=FDT 为 Qualcomm 旁证（sdm845、sweet）；UniXNU onyx 改 BootShim 保留 bootloader x0、SEC 校验 incoming FDT 并发布 entry-argument HOB，但 handoff 链多为 host-tested、部分链接未在硬件运行。SEC 把 incoming FDT 地址存入 GUID `DAEE82E6-8090-4E72-BFB9-78C13CD4E359` HOB 供 ramdisk driver 读 initrd range | `理论兼容`/旁证 + 部分`已验证（第三方）`；完整校验`未知` |
| ramdisk/initrd | ABL 在 FDT `/chosen` 写 `linux,initrd-start/end`（onyx live capture：`0xb5921000–0xb7ffeb18`，另一记录 end `0xb7ffeb04`，initrd 在 `/proc/iomem` reserved）。**但这不能证明 `fastboot boot` 传入镜像的 ramdisk 被原样采用**——也可能来自正常启动时合并的 init_boot+vendor_boot。Pixel、Xiaomi topaz、RedMagic NX809J 均有「忽略传入 ramdisk、改取分区 ramdisk」旁证 | onyx 范围`已验证（第三方）`；传入 ramdisk 保留`未知` |
| 压缩 | UniXNU onyx fork 用 `kernel_compression=none` 且已执行到 SEC/DXE（`已验证（第三方）`）；上游 `gzip` 只有配置 + 同厂商/新平台旁证（redwood、OnePlus 15、enchilada），**不得写成 onyx 已验证**。压缩与 text_offset 耦合：解压后 header 仍决定 jump | 见左 |
| vbmeta/AVB | onyx 第三方记录：签名非早期失败障碍，stock 镜像改 1 字节仍可启动；结合用户确认已解锁，未签名/改动镜像在 RAM 路径未被签名直接拒绝。反例：Xiaomi 17 Pro Max 即使解锁也拒绝 unsigned boot.img——小米新机型行为不一致。本机 vbmeta flags/descriptor chain/rollback index 具体值`未知`。**不得为验证改 vbmeta、重锁或禁用保护**；pipa 的 vbmeta-disabled 是刷写路径处理，不是 RAM-only 证据 | `已验证（第三方）`（限该记录镜像/ABL 状态）+ 旁证 |

补充：UniXNU onyx 记录亦纠正过锁定判断——捕获中 `ro.boot.flash.locked=1`、`verifiedbootstate=green` 为 disguised，fastboot 报告 unlocked，锁定不是其早期失败原因。这与 §0 的 R-001 更正一致（`已验证（第三方）`）。

## 5. `fastboot boot` RAM-only 临时启动：证据与风险

### 5.1 onyx 正证据（第三方，非本项目）

1. **UniXNU-onyx**：错误 text_offset 时 `Booting OKAY` 后回 fastboot；清零后 shim 执行；后续 BootShim/SEC/DXE 到达面板 DEBUG 文本，但 BDS 未被观察到启动应用/菜单，约 44 s 后回 Android；全部测试只用 `fastboot boot`、从未刷写。证明 ABL 接受并执行某种 RAM 载荷，**不证明完整 UEFI OS boot**。
2. **HakiOS-onyx**（https://github.com/defixoff/hakios-onyx ，HEAD `f8ec093db874ff0a0e41bc307a34e4c1609fffa2`，2026-12-24 ls-remote）：声称 2026-12-17 在 live hardware 验证 100% RAM-only `fastboot boot`、nothing flashed、reboot 回 Android；路径为 U-Boot → xnuloader → XNU。边界：这是 U-Boot 载荷而非 Mu-Silicium EDK2 FD 启动 Linux/NixOS，且后续 payload 经 `fastboot stage` 传入，不能证明 boot image ramdisk 字段被保留。证据等级`已验证（第三方声明）`。

Mu-Silicium Status 的 ✅ 未说明经 RAM boot 还是刷写验证，不能当 RAM-only 证据。

### 5.2 风险（逐条标注机型）

| 风险 | 证据 | onyx 状态 |
|---|---|---|
| 假成功：`Booting OKAY` 只覆盖 download，不证明 execution | UniXNU onyx | `已验证（第三方）` |
| 状态污染：前一次失败改变下一次结果（OKAY vs `Load Error`），须记录 image hash 与 bootloader 是否 freshly re-initialised | UniXNU onyx | `已验证（第三方）` |
| 被 ABL 驳回：kebab `Failed to load/authenticate boot image` 只能刷 boot_a；NX809J header v2 被拒、fastboot boot 走不通；Xiaomi 13 Ultra 对 patched init_boot 报 Bad Buffer Size | 旁证 | onyx 未见字面 `Device Error` 可靠记录；已记录的是 silent fallback 与状态依赖的 `Load Error` |
| 槽位重试消耗：Qualcomm A/B retry 初始 7、未标记 successful 递减、归零标 unbootable；venus/elish 有 qbootctl/set_active 旁证 | 旁证/规范 | **onyx 未验证**：`fastboot boot` 是否消耗当前槽 retry、消耗几次、回 Android 后是否被标记 successful 均无直接证据。不得写成「每次必扣 1」。`set_active` 为本项目禁止动作，仅作风险证据 |
| 忽略传入 ramdisk、改取 init_boot/vendor_boot | Pixel/topaz/NX809J 旁证 | onyx 内容级验证缺失（§4） |
| DTB 来源：append DTB 与 x0 live FDT 哪个被 ABL 优先未完全验证；kebab 证明 Mu 自带 DTB 缺 cont_splash_region 时 ABL 不交 framebuffer | 旁证 + UniXNU 记录 | `未知` |
| 持久化副作用：任意 EDK2 载荷若改 NVRAM（`uefivarstore`）/slot metadata/持久分区，则不再是纯 RAM-only；显示/时钟/UFS/USB 被重配后靠复位由 XBL/ABL 重新初始化为理论兼容 | 交接资料 | `未知`/理论 |
| 返回路径：第三方载荷均记录 reboot/超时回 Android；任意载荷不保证。`ResetSystem` no-op、SError 约 57 s 复位、dead loop 不返回为已测终端行为 | UniXNU onyx | `已验证（第三方）` |

**结论**：`fastboot boot` 是唯一可考虑的 RAM-only 验证路径，且 onyx 上已有第三方执行证据；但本机（国行 `25053RT47C`、当前 HyperOS 构建）从未验证，槽位重试与 ramdisk 保留两项关键风险无 onyx 证据。任何探针都必须先过 §9 门禁并取得用户单独授权；本报告不授权执行。

## 6. 可复用的 EDK2 平台代码与复用边界

| 来源 | 可复用 | 边界 |
|---|---|---|
| Mu-Silicium `onyxPkg` + `Resources/Configs/onyx.toml` + `Resources/DTBs/onyx.{dtb,dts}` | onyx DSC/FDF、MemoryMap/ConfigurationMap、FD 布局、DXE 顺序、SoC 级 DT | Inactive、Linux Boot ❌；DT 为 Tuna SoC 级、board-id 0、memory 全零；国行/Global 未区分 |
| Device-Binaries `onyx/`（HEAD `8a0af9f6…`） | 厂商 EFI 二进制清单（约 500 条目/114 个 .efi：QcomPkg 为主，含 MiPkg 等）与补丁驱动（Buttons/Clock/FeatureEnabler/Pmic/Rsc/SPMI/Tz/UFSDxe/UsbConfig/UsbMsd 等，见交接资料） | 厂商专有提取物，来源固件版本（交接资料记 `OS3.0.7.0.WOLMIXM` 等）、许可、与本机 HyperOS 3 构建匹配度未核实；子模块内容本次未实查 |
| annibale / Redmi K90（Active） | 与 onyx 同 FD base/size、header v4、gzip、append DTB 的 Active 配置模板与工程组织 | SoC 不同，Windows/Linux Boot 仍 ❌，ABL text_offset 行为未证明相同 |
| nuwa / Xiaomi 13 Pro SM8550（Active，Linux Boot ✅ 需 mainline kernel） | Xiaomi Active 平台 Linux boot 集成、ACPI/DT 与驱动组织参考 | SoC 不同，Linux 成功不证明 onyx ABL/header/ramdisk 行为 |
| garnet / Redmi Note 13 Pro 5G（Active，Linux ❔） | Active 维护的 Xiaomi 平台结构与 CI 参考 | SoC 差距大，Linux 状态未知 |
| peridot / POCO F6 SM8635（Inactive） | 与 onyx 配置最接近的上一代 8s 平台（同 FD base、header v4、gzip） | Inactive，Windows ✅/Linux ❌，历史不能证明 onyx RAM boot |
| pipa / Xiaomi Pad 6 SM8250（Inactive，Windows/Linux ✅） | 成熟 Xiaomi UEFI/Linux 参考、RAM manager patch 思路 | header v1、FD base 不同；Pocketblue 方案为刷写 + vbmeta-disabled，与 RAM-only 不同 |
| sheng / Xiaomi Pad 6S Pro SM8550（UniXNU 独立 fork `uefi-sheng`） | FDT initrd → RamDiskDxe、GOP handoff、DSC/FDF 集成模式 | fork 非 Mu Active 平台，不证明 SM8735 驱动/内存图 |
| yupei / Xiaomi Pad 8 SM8735（同 SoC） | 仅同 SoC 固件/硬件旁证（如交接资料中的 GKI/vendor module 复用经验） | **无公开 Mu-Silicium yupei 平台**，不得列为可复用 EDK2 平台；平板与手机外围不同 |
| Guides（HEAD `512f8300…`） | Snapdragon porting、ACPI、UFS LUN/Mass Storage、通用 Linux 安装流程 | README 明示 Device Guides: No Guides yet；无 onyx/Xiaomi 设备专用 guide，不能替代实测 |
| Silicium-ACPI（HEAD `5c65aab9…`） | `Platforms/Xiaomi`、`Silicon/Qualcomm` ACPI 路径参考 | onyx 未接表；ACPI 存在 ≠ Linux 支持，当前推荐 DT 路径（§7） |

## 7. 依赖关系

```text
原厂 XBL/ABL/TZ/HYP/AOP（不修改）
  └─ ABL 加载 boot image（header v4, text_offset=0, image_size=shim+FD, x0=FDT, /chosen initrd）
       └─ BootShim（保留 x0、overlap 拷贝、cache 维护）→ FD_BASE 0xA7100000
            └─ SEC（FDT/initrd 守卫、静态 MMU/HOB）→ PrePi/PEI（RamManager 运行时 RAM）
                 └─ DXE（厂商二进制 Device-Binaries/onyx + EDK2 标准驱动；SimpleFb/UFS/USB/Buttons）
                      └─ BDS / hand-off（上游无 onyx 专用 BDS；第三方 PreBoot 直启）
                           └─ [未来] loader（systemd-boot/rEFInd）→ Linux EFI stub → ExitBootServices
                                └─ 内核（原厂 GKI 6.6.77 + vendor modules + 运行时 FDT，KMI 约束）
                                     └─ initramfs → NixOS stage1/2（systemd/SSH/USB 网络）
```

关键依赖与缺失后果：厂商 DXE 二进制缺失/版本不匹配 ⇒ 对应硬件不可用或 dispatch 失败；BootShim 打包错误 ⇒ 不执行（假成功）；SEC 无 FDT/initrd 所有权保留 ⇒ 运行时 FDT/initrd 可能被分配器踩踏；DT/ACPI 未发布 ⇒ EFI stub 内核无硬件描述；内存描述符未测量 ⇒ 内核踩踏保留区风险；ExitBootServices 未验证（UsbConfigDxe 已有移除 IOMMU Detach 补丁，暗示原厂驱动退出行为有坑）；内核 KMI/模块签名（MODVERSIONS/SCMVERSION/SIG_PROTECT/TRIM_UNUSED_KSYMS）⇒ 主线内核不自动获得 vendor 驱动。原厂分区（`uefi_a/b` 5,120 KiB、`uefisecapp_a/b`、`uefivarstore` 512 KiB、`boot_a` 98,304 KiB、`vendor_boot_a`、`dtbo_a`、`vbmeta_a`）在本路线中**只读观察、永不写入**；`uefi_a` 何时被 ABL 启动、`uefisecapp` 用途、dtbo 是否被 UEFI 路径应用均为`未知`。

Linux 路径取舍（理论兼容）：**路径 1（推荐）复用原厂内核/DTB/vendor modules**，UEFI 只负责加载与传递运行时 DT/内存；路径 2 主线内核需从零补 onyx DT/ACPI 与驱动，无现成支持证据。无论哪条，UEFI 识别 UFS/点亮屏幕/USB 工作 ≠ Linux 驱动可用。


## 8. 需要修改的代码文件清单（逐文件：现状 / 问题 / 改法 / 证据等级）

> 本阶段不落代码补丁（避免把未验证代码标为可刷写）；下表具体到可开工。改法以 UniXNU-onyx 补丁系列为已验证参考实现，优先复用/移植而非重写；所有改动先在主机侧构建与静态验收（§9 A-0/A-1），设备探针另需授权。

| # | 文件 | 现状 | 问题 | 改法 | 证据 |
|---|---|---|---|---|---|
| 1 | Mu-Silicium `BootShim/BootShim.S` | header `text_offset=FD_BASE`、`image_size=FD_SIZE`、单向拷贝、无 cache 维护、不动 x0 | onyx ABL `jump=load+text_offset` ⇒ 跳飞；image_size 缺 shim；overlap 拷贝不安全 | 移植 UniXNU 0001+0007：保留 x0、`image_size=FD_SIZE+(_Payload−_Head)`、双向 overlap 拷贝、`dc cvac/dsb/ic iallu/isb`；header text_offset 仍写 FD_BASE 供 packer 校验，**打包后由打包脚本清零**并记录原值 | `已验证（第三方）` + `源码依据` |
| 2 | 打包脚本（新建，主机侧） | 上游 `build_uefi.py` 按 onyx.toml 打包（gzip、append_dtb、header v4），不清零 text_offset | 产出镜像在 onyx 上不执行；gzip 未在 onyx 验证 | 参考 UniXNU `make-menu-image.py`：打包后清零 text_offset、记录原值+新 sha256 到 boot.json、fail-closed 校验 header/image_size/FD 大小；压缩先用 `none`（有 onyx 证据），gzip 作为单独变量后续验证；脚本标注未验证、禁止直接对设备执行 | `已验证（第三方）`（none/清零）；gzip`未知` |
| 3 | `SiliciumPkg/Sec/Sec.c` + 新增 OnyxHandoff | 建静态 MMU/HOB、存 x0 HOB；无 FDT/initrd 范围保留/所有权 | 运行时 FDT/initrd 可能被踩踏；保留 x0 不保证内容保留 | 移植 UniXNU 0008：fail-closed 范围校验、仅接受 `Kernel`/`XBL_DT` 保留区、先所有权后解引用、initrd end 对齐且留在保留区；`ONYX_FDT_HANDOFF` 开关控制。**仍缺**：复制/重定位到声明保留区 + 描述符标 Reserved/Runtime（§5/交接资料要求，未实现） | 守卫`源码依据`；所有权保留`未知` |
| 4 | `Platforms/Xiaomi/onyxPkg/onyx.dsc` | ACPI Tables 注释、无 DtPlatform 库、SimpleFb 1280×2772 | UEFI 不发布 DT/ACPI，Linux 无硬件描述 | 移植 0009 集成（FdtLib、Advanced Logger、PE FILEALIGN 0x1000、SEC `-DONYX_FDT_HANDOFF=1`）；新增 DtPlatform 相关库映射，为发布运行时 FDT 做准备（与 #5 配套）；帧缓冲几何以实测可读值为准 | `源码依据`；DT 发布`未知` |
| 5 | `Platforms/Xiaomi/onyxPkg/onyx.fdf` | ACPI/DtPlatform/DTB FREEFORM 全注释，注释指向不存在的 FdtBlob 文件 | 取消注释也不能构建；无 `EFI_DTB_TABLE_GUID` 发布 | 启用 DtPlatformDxe + 运行时 FDT 发布路径（**不要**把静态 `onyx.dtb` 当运行时 DT 传 Linux：DRAM=0、无 initrd 地址）；或 loader 以 DTB 方式传递。ACPI 路径暂不启用（EnableACPIFallback=0 保持） | `源码依据`；实现`未知` |
| 6 | `Platforms/Xiaomi/onyxPkg/Include/DXE.inc`（及 APRIORI.inc） | 厂商+标准驱动集；无 PreBoot/RamDisk 排序保证 | dispatch 可能停在 BDS 前；payload FAT 卷不可读则菜单无配置 | 参考 0016–0019 的 DXE.inc 位置排序（SimpleFbDxe → UniXNURamDiskDxe → ButtonsDxe → PreBoot/hand-off）；**不改 APRIORI**（旧 APRIORI 修复未入系列）。本项目目标是 loader 而非 UniXNU 菜单，hand-off 驱动需按 systemd-boot/rEFInd 重新设计 | 排序经验`已验证（第三方）`；loader hand-off`未知` |
| 7 | `Platforms/Xiaomi/onyxPkg/Library/MemoryMapLib.c` | 静态初始表（FD/Kernel/DXE_Heap/Display 等） | 静态表 ≠ 运行时描述符；RAM 扩展可能把 FDT/initrd 空隙标为 conventional | 不改静态表数值（无实测依据）；在 SEC/PEI 增加运行时测量与排除逻辑：导出 GetMemoryMap + RAM-partition 结果、确认每页 owner、PrePi arena 不重叠（交接资料 §5.1 要求） | `源码依据`；运行时`未知` |
| 8 | `Platforms/Xiaomi/onyxPkg/Library/ConfigurationMapLib.c` | `EnableACPIFallback=0` 等约 40 项 | ACPI 路径关闭（与 DT 推荐一致，暂不改） | 保持；仅在 ACPI 备选路线立项时再评估 | `源码依据` |
| 9 | `Resources/Configs/onyx.toml` | gzip、append_dtb、header v4、FD base/size | gzip 未验证；append DTB 与 x0 live FDT 优先级未明 | 构建配置增加 none 变体并记录选择；append DTB 仅供 ABL 加载阶段，不作运行时 DT。改动须同步 check 脚本的漂移校验 | `源码依据`；gzip/优先级`未知` |
| 10 | `Resources/DTBs/onyx.dtb`（+ .dts） | Tuna SoC 级、board-id 0、memory 全零、2026-05-23 后未更新 | 不能当运行时/板级 DT | 保留作 append 用；板级 DT 以运行时 FDT（846,401 B，交接资料只读采集）为准，差异分析另立任务 | `源码依据` + `已验证（本项目）`（运行时 FDT） |
| 11 | BDS/hand-off（上游 BdsDxe/DeviceBootManagerLib） | 无 onyx 专用 BDS 逻辑；第三方靠 PreBoot 直启绕过 | 菜单不可见、loader 启动未证 | 设计最小 hand-off：连 block 设备、读 FAT payload/ESP、LoadImage+StartImage loader；吸收 0014 经验，避开已证伪的 ReadyToBoot/BdsArch/TPL 触发点 | 经验`已验证（第三方）`；新设计`未知` |
| 12 | 显示路径（SimpleFbDxe + Clock/FeatureEnabler/Rsc 补丁） | 面板 XML 不编译；第三方仅 DEBUG 文本后浅蓝，MDSS GDSC collapsed，闪烁探针无效 | GOP mode/菜单可见未证；GDSC un-collapse 未证生效 | 参考 0030–0032 scout 方法继续定位（GDSCR gate/un-collapse），先证明 GOP 可画测试图案再谈菜单；不得把 DEBUG 文本当 GOP 可用 | `已验证（第三方）`（问题定位）；修复`未知` |
| 13 | 主机侧验收脚本（新建/移植） | 上游无 onyx 专用验收 | 无法在碰设备前拦截打包错误 | 移植 `accept-firmware.py`（FD 结构/模块/GUID/SEC guard）+ `check-firmware-inputs.py`（补丁 blob/toml/DSC/FDF 漂移 fail-closed）思路；输出 JSON 记录 sha256 | `源码依据` |
| 14 | `DeviceBuild.py` / CI | CI 只构建 Active，onyx 不构建 | 无持续构建回归 | 本地/云端免费构建先行（不用收费 CI）；是否提 PR 改 Status 为 Active 等实机证据齐备后再议，不在本阶段 | `源码依据` |

## 9. 技术障碍与可行性判断

### 9.1 障碍清单（按阻塞程度）

1. **无可用成品 + 上游打包必挂**：onyx Inactive、CI 不构建、无 release 镜像；上游 BootShim text_offset 与 onyx ABL 冲突。必须自建 FD 并按第三方约束打包。（`源码依据`+`已验证（第三方）`）
2. **DT/ACPI 发布缺失 + FDT/initrd 所有权未解**：fdf/dsc 注释、无 EFI_DTB_TABLE_GUID、SEC 无保留、静态 DTB 不可用、内存描述符未测量。UEFI 即使跑起来也交不出 Linux 可用的硬件描述。（`源码依据`）
3. **显示/GOP 未证**：仅 DEBUG 文本+浅蓝，MDSS GDSC collapse，菜单不可见；无串口时观测手段极弱（时间编码推断）。（`已验证（第三方）`）
4. **ramdisk 通道未证**：传入 ramdisk 是否被 ABL 保留无 onyx 内容级证据，旁证多为忽略/合并；payload/ESP 承载方式未定。（`未知`）
5. **槽位重试风险未量化**：fastboot boot 是否消耗 retry 无 onyx 证据，禁止用 set_active 规避；反复探针可能累积风险。（`未知`）
6. **本机未验证**：全部 onyx 实机证据来自第三方（且多为 POCO F7 语境），国行 `25053RT47C` + 当前 HyperOS 构建未复现；电量（交接时 12%）、recovery/恢复路径未验证。（`未知`）
7. **ExitBootServices 与驱动退出行为未验证**，ResetSystem no-op 已知。（`未知`/`已验证（第三方）`）
8. **构建可复现性**：诊断 FD 来自 dirty 树、非 bit-reproducible；厂商二进制版本匹配未核实。（`源码依据`）

### 9.2 可行性判断

**判断：有条件 GO（进入主机侧构建与静态验收），NO-GO（现阶段直接上机探针或投入 NixOS 桌面）。**

- 支持 GO 的依据：onyxPkg 平台包与厂商二进制齐备；第三方已用 `fastboot boot` 在 onyx 上执行到 SEC/DXE（RAM-only、未刷写、复位回 Android）；text_offset/image_size/x0 等关键打包约束已有实测解法与补丁系列；R-001 更正后「已解锁」与第三方 fastboot 报告一致，签名未阻断 RAM 路径。置信度：**UEFI 早期执行（到 DXE）可复现——中高**（第三方多轮记录，但本机未复现、国行差异未知）。
- NO-GO 条件（任一成立即停）：需要写任何关键分区才能继续；主机侧验收不过（FD 结构/text_offset/image_size/哈希不一致）；电量不足或恢复路径未确认；用户未单独授权设备探针；探针出现 Device Error/Load Error/EDL/不可回 Android/槽位异常。置信度：**完整 UEFI 菜单/GOP——低**（未证）；**UEFI→Linux 内核交接——低**（DT 发布与内存保留未实现）；**NixOS 共存——现阶段不可评估**（依赖 C/D/E 阶段与内核 KMI 工作）。
- go/no-go 决策点：A 阶段主机侧部分（A-0/A-1）完成后，凭验收 JSON + 镜像哈希 + 门禁清单向用户申请 A-2 RAM-only 探针授权；A-2 若 PASS，再评估 B/C 的代码投入；A-2 若 FAIL（驳回/不执行/不可回退），停止并复盘打包与 ABL 行为，不重试、不改走刷写。

### 9.3 门禁重估（R-001 更正后）

| 门禁 | 旧状态 | 重估 | 证据 |
|---|---|---|---|
| G1 Bootloader 状态 | 矛盾 UNKNOWN，BLOCKED | **部分解除**：真实状态=已解锁（用户确认）；属性伪装已解释冲突；独立验证待完成（只读，不重锁） | 用户更正 + 第三方 fastboot unlocked 记录 |
| G2 fastboot 通道 | 未建立/未验证 | 未解除：本机 fastboot boot 未验证，ADB 关闭 | 交接资料 |
| G3 可用镜像 | 无成品 | 未解除：须自建 + 验收 | §2/§3 |
| G4 打包正确性 | 上游必挂 | 未解除但有解法：清零 text_offset、image_size=shim+FD、保留 x0、none 压缩 | `已验证（第三方）` |
| G5 电量 | 12% | 未解除：探针前须确认 ≥50%（建议值，交接矩阵） | 交接资料（时效待更新） |
| G6 恢复路径 | 无 recovery | 未解除：恢复主干（官方 Fastboot ROM + 备份）未验证，不得假设 | 交接资料 |

## 10. A–F 阶段测试计划

总原则：RAM-only 优先；禁止 `fastboot flash/erase/format/set_active/--slot/--disable-verity/--disable-verification` 与写任何分区；每阶段先只读、失败即停、不重试；单次 `Booting OKAY` 不构成 PASS；每条结果记录时间、镜像 sha256、命令原文、设备状态、证据等级。A 阶段为 RAM-only；B–F 均以 A 通过为前提，当前全部未执行。

### A 临时启动（RAM-only）

- **目标**：证明 `fastboot boot` 能把 CPU 真正带进 onyx UEFI（DXE 早期），且失败可回 Android/fastboot。
- **前置门禁**：G1 独立只读核对（不重锁、不关保护；区分真实状态/内核属性/隐藏后属性）、G3 自建 FD + 主机验收通过、G4 打包约束满足、G5 电量 ≥50%、G6 恢复预案确认、**用户单独授权 A-2**。G2 在 A-2 中验证。
- **步骤**：A-0 只读检查（槽位、retry 初值若可读、电量、可回 Android、`uefivarstore` 基线元数据、镜像验收 JSON）；A-1 主机打包检查（text_offset=0、image_size=shim+FD、magic/flags、FD 恰 3 MiB、ONYX_FDT_HANDOFF、压缩选择记录、x0 保留、sha256 一致、禁止项扫描）；A-2 经授权后单次 `fastboot boot <image>`（仅此一条），轮询 USB presence/面板/日志时间线，结束后只读核对槽位/retry/uefivarstore 变化。
- **PASS**：有时间线/日志/输出证明执行到 DXE 早期；结束后回 Android/fastboot；未写分区；槽位未切换。
- **FAIL/BLOCKED**：Device Error/Load Error/仅 Booting OKAY 后回 fastboot/无输出复位 ⇒ FAIL 并停；门禁未齐或无授权 ⇒ BLOCKED。
- **停止条件**：EDL/9008、不可回 Android、槽位切换/retry 异常、电量低、需写分区。
- **恢复**：重启回 HyperOS（前提 ABL 未破坏、retry 未耗尽、vbmeta 原厂）；长按电源+音量下进 fastboot 只读确认；EDL 需官方工具（未验证，高风险，立即停并上报）。

### B 硬件初始化（UEFI 视角）

- **目标**：UEFI 内 UFS 枚举 + FAT 可读、GOP 有效 mode + 可见图案、USB device 枚举或按键可操作。
- **门禁**：A PASS；显示 GDSC 问题有定位方案；观测手段（DEBUG/日志/主机枚举）就绪。
- **步骤**：Shell/诊断驱动列块设备与分区；挂 FAT/payload 卷读目录；查 GOP mode 并画图案；主机观察 USB 枚举；按键事件；记录 ResetSystem/SError 行为。
- **PASS**：UFS 可见且至少一 FAT 卷可读；GOP 图案可见；USB 或按键可用；有日志证据。**FAIL**：无块设备/卷不可读/无 GOP/读 MDSS fault。**BLOCKED**：A 未过。
- **停止/恢复**：同 A；UEFI 识别硬件不得推出 Linux 驱动可用。

### C Linux 内核最小验证（UEFI→内核交接）

- **目标**：内存映射、DT 发布、ExitBootServices 三者成立，进入最小 initramfs shell。
- **门禁**：B PASS；#3/#5/#7 代码改动完成（FDT 保留+发布、内存测量/排除）；loader 与内核镜像（EFI stub + initrd + cmdline）主机侧就绪。
- **步骤**：捕获 x0/FDT 大小/`/chosen` 并与运行时 FDT 比对；导出 GetMemoryMap + RAM-partition 并核对 owner；确认 EFI_DTB_TABLE_GUID 与 DT 内容（memory/reserved-memory/initrd 一致、非静态 DTB）；启动内核观察 EFI stub 日志与 ExitBootServices；进 initramfs 稳定 ≥60 s；采集串口/pstore/帧缓冲日志。
- **PASS**：DT 有效、内存一致、ExitBootServices 成功、initramfs shell 稳定。**FAIL**：DT 缺失/静态树、描述符重叠、退出卡死、早期 panic。**BLOCKED**：C 前置未实现。
- **停止/恢复**：同 A；ACPI 备选须单独立项，ACPI 存在 ≠ 驱动可用。

### D Linux 驱动可用性

- **目标**：内核下 UFS/显示/触控/USB 至少 probe 成功可操作（与 B 独立）。
- **门禁**：C PASS；内核路线确定（原厂 GKI + vendor modules KMI 匹配，或主线驱动清单）；固件路径可达。
- **步骤**：只读 `dmesg`/sysfs 核对 ufshcd、msm_drm/SDE、nt38771_touch、dwc3、PMIC/充电、KGSL、WLAN/BT/音频；模块符号版本/签名核对。
- **PASS**：UFS+显示+触控+USB probe 成功有证据。**FAIL/BLOCKED**：KMI 不匹配、固件缺失、C 未过。
- **停止/恢复**：同 A；不为驱动验证写分区。

### E NixOS 启动适配

- **目标**：UEFI 菜单/loader 加载 NixOS 内核+initrd，挂 rootfs 进 systemd multi-user，重启可回 HyperOS。
- **门禁**：D PASS；NixOS ARM64 Flake/initramfs/systemd/SSH/USB 网络最小产物就绪（Phase 5）；ESP/payload 承载方案经 B/C 验证。
- **步骤**：loader 启动项选择；内核+initrd 加载；rootfs 挂载；stage1/2 与 SSH/USB 网络；generation 切换/回滚（仅 NixOS 自身）。
- **PASS**：multi-user 达成且可回 HyperOS。**FAIL/BLOCKED**：rootfs 不可达、D 未过、产物未就绪。
- **停止/恢复**：同 A；generation 回滚不得宣称恢复 Android 分区/Bootloader。

### F 双系统架构

- **目标**：HyperOS 与 NixOS 可切换、OTA 兼容、可恢复、独立更新。
- **门禁**：E PASS；分区/ESP 方案不修改 GPT/动态分区（或另获用户批准的独立方案）；Virtual A/B/COW/super 余量核实；恢复主干验证。
- **步骤**：启动选择机制与 ABL 槽位/AVB 关系确认；OTA 后双系统可用性；vbmeta 原厂保持；retry 不耗尽；备份/恢复演练设计（执行另需授权）。
- **PASS**：双系统均可启动切换、OTA 不破坏、有可验证恢复流程。**FAIL/BLOCKED**：需改 GPT/动态分区、OTA 覆盖、恢复未证。
- **停止/恢复**：任何写分区需求立即停并提交风险评估，等待用户明确授权。

## 11. 未解决问题清单

1. 本机（国行 `25053RT47C`、当前构建）`fastboot boot` 是否接受并执行自建镜像；与 POCO F7 语境证据的差异。`未知`
2. `fastboot boot` 是否消耗槽位 retry、回 Android 后是否标记 successful。`未知`
3. 传入 ramdisk 是否被保留/合并/忽略；payload/ESP 可靠通道。`未知`
4. gzip 压缩在 onyx ABL 的接受度；append DTB 与 x0 live FDT 优先级。`未知`
5. 运行时 FDT 实际地址/大小、与 Kernel 区及 BootShim 拷贝是否重叠；FDT/initrd 所有权保留实现。`未知`
6. 运行时 GetMemoryMap/RAM-partition 描述符实测；PrePi arena 不重叠。`未知`
7. GOP/显示 GDSC un-collapse 是否生效、菜单可见性；无串口观测手段升级。`未知`
8. UFS 分区/FAT 文件系统在 UEFI 内可读性；USB device 枚举细节。`未知`
9. ExitBootServices 成功与退出后 UFS/USB/显示可用性；uefivarstore 是否被写。`未知`
10. vbmeta flags/descriptor/rollback 本机具体值（只读核对，不修改）。`未知`
11. `uefi_a` 启动角色、`uefisecapp` 用途、dtbo 对 UEFI 路径的影响。`未知`
12. v4.2 `UEFI-Images.zip` 内部是否含 onyx（未下载实查）；“onyz”是否为笔误。`未知`
13. Device-Binaries/onyx 二进制来源版本与本机固件匹配、许可。`未知`
14. 电量/recovery/官方 Fastboot ROM 恢复主干的当前状态（交接资料时效更新）。`未知`
15. 内核 KMI/vendor modules 复用与 NixOS 最小产物（第二、三阶段，本报告不展开）。`未知`

## 12. 来源清单（URL + commit + 访问日期 2026-12-24）

- Mu-Silicium：https://github.com/Project-Silicium/Mu-Silicium @ `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`；onyxPkg 最近 `97b118203ba3138caec89c6beefb8e5ec593f934`；release v4.2 @ `8c9db110c7676e63c0ced63fe86815028ad84793`。关键文件：`Status.md`、`Platforms/Xiaomi/onyxPkg/{onyx.dsc,onyx.fdf,DeviceBuild.py,Include/*.inc,Library/*}`、`Resources/Configs/onyx.toml`、`Resources/DTBs/onyx.{dtb,dts}`、`BootShim/BootShim.S`、`.github/workflows/active_devices.yml`、`build_active_devices.sh`。
- UniXNU-onyx：https://github.com/Firef1yfly/UniXNU-onyx @ `e7962aa660c0dba96dfae2c9664f7bea90d58095`。关键文件：`README.md`、`docs/firmware-acceptance.json`、`docs/UEFI-HANDOFF.md`、`docs/MUSILICIUM-ONYX-AUDIT.md`、`patches/uefi/0001,0007–0032`、`scripts/{accept-firmware,check-firmware-inputs,make-menu-image,device-ladder}.py`；另 https://unixnu.com/devices/onyx 、https://unixnu.com/porting/uefi-firmware 。
- Device-Binaries：https://github.com/Project-Silicium/Device-Binaries @ `8a0af9f69b01d126f016753f8909bf2d5b4ed3b0`（`onyx/`）。
- Guides：https://github.com/Project-Silicium/Guides @ `512f83009c4bd2ddf5c7248663e909d3e9f0a6a4`。
- Silicium-ACPI：https://github.com/Project-Silicium/Silicium-ACPI @ `5c65aab91a82952b5556adc38733096f120ac35e`。
- HakiOS-onyx：https://github.com/defixoff/hakios-onyx @ `f8ec093db874ff0a0e41bc307a34e4c1609fffa2`。
- 规范/旁证：https://docs.kernel.org/arch/arm64/booting.html ；https://source.android.com/docs/core/architecture/partitions/vendor-boot-partitions ；https://github.com/stevedang67889/UniXNU-kebab ；https://pocketblue.github.io/devices/xiaomi-pipa/ ；https://github.com/UniXNU/uefi-sheng ；其余旁证 URL 见研究子任务 C 来源清单（Pixel/topaz/NX809J ramdisk、venus/elish 槽位、popsicle AVB 反例等，均已在正文标注机型与证据等级）。
- 交接资料：`~/workspace/user/files/ONYX_LINUX_PACKAGE.md` 第 5 节 UEFI_PORTING、第 6 节 UEFI_TEST_MATRIX 及 README/PROJECT_STATUS UEFI 摘要（2026-12-22/23，只读采集与既有研究；R-001 已按 §0 更正重估，原始证据未覆盖）。

> 本报告为第一阶段研究报告，不含可刷写镜像、不授权设备操作。下一步仅建议主机侧构建与静态验收；A-2 RAM-only 探针须用户单独明确授权。
