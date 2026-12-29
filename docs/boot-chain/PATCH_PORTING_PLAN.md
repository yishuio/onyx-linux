# ONYX-LINUX：UniXNU-onyx 补丁移植清单（主机侧准备，未移植、未真机验证）

- 日期：2026-12-24（Asia/Shanghai）
- 范围：云端只读文本核对。**未接触设备、未 fastboot/adb、未刷写、未登录账号、未运行任何仓库脚本、未实际 apply 任何补丁。** 本文件是移植计划，不声称已移植或真机验证。
- 依据：[UEFI_FEASIBILITY_PHASE1.md](UEFI_FEASIBILITY_PHASE1.md)（UniXNU-onyx / BootShim / text_offset·image_size·x0 / DT·ACPI / 验收约束）、[accept-onyx-image.py](../../scripts/accept-onyx-image.py)（验收判据）、[RESEARCH_INDEX.md](../../RESEARCH_INDEX.md)。
- 证据等级沿用可行性报告：`已验证（第三方）` / `源码依据` / `理论兼容` / `未知`。本项目对下列补丁均无自有验证。

## 1. 来源与基线（2026-12-24 核对）

| 仓库 | URL | HEAD（完整 commit） | 说明 |
|---|---|---|---|
| UniXNU-onyx | https://github.com/Firef1yfly/UniXNU-onyx | `e7962aa660c0dba96dfae2c9664f7bea90d58095`（2026-12-06，`onyx: v4 reading recorded; patch tables extended through 0032`） | 浅克隆至 `research/UniXNU-onyx`，与可行性报告记录一致 |
| Mu-Silicium（上游） | https://github.com/Project-Silicium/Mu-Silicium | `96d84defd36bc14748b9d5655cdb9aa9ac7e8035` | 稀疏浅克隆至 `research/Mu-Silicium-patchcheck`（BootShim / onyxPkg / Silicon / Resources/Configs），仅文本核对 |
| onyxPkg 最近提交 | 同上 `Platforms/Xiaomi/onyxPkg` | `97b118203ba3138caec89c6beefb8e5ec593f934`（2026-11-10，`onyx: Update Port`） | 引用可行性报告 §1 的 API 核对结果 |

补丁枚举：`patches/uefi/` 共 **27 片**（0001、0007–0032；0002/0003 已撤回，内容分别被 0007/0009 吸收，见其补丁头 Fold 说明）；`patches/xnu/series` 仅一行注释、无补丁。补丁为带 `#` 说明头的纯 diff（无 Subject/From），累积 apply 到干净 `Firef1yfly/Mu-Silicium` fork（基线约 `1d0f1e41…`，见可行性报告 §3.3），**不是**直接针对上游 HEAD `96d84de…` 生成——这是多处上下文冲突的根源（见 §3）。

分类计数（本计划的移植裁决，合计 27）：

| 类别 | 补丁 | 计数 |
|---|---|---|
| A 必需移植（打包约束 + SEC 守卫，含部分移植） | 0001、0007、0008、0009 | 4 |
| B 主机测试参考（随 A/C 一并移植，不进 FD） | 0010、0013 | 2 |
| C hand-off 经验（需按 loader 目标重设计，不原样移植） | 0014、0016、0017、0018、0019、0020 | 6 |
| D 不移植（已证伪或 UniXNU 专属） | 0012、0015 | 2 |
| E 诊断探针（不进生产 FD；0030–0032 仅作显示定位方法储备） | 0011、0021–0032 | 13 |

## 2. 逐补丁表

改动文件为补丁内路径（相对 Mu-Silicium 树根，0012 除外）。「是否仍需」针对本项目目标（Mu-Silicium FD → loader → Linux/NixOS，RAM-only 优先），非 UniXNU 菜单目标。

| 编号 | 目的（补丁头 Scope 摘要） | 改动文件 | 是否仍需 | 与上游现状的冲突点 | 风险 | 证据等级 |
|---|---|---|---|---|---|---|
| 0001 | BootShim 保留运行时 x0（不再强写 appended DTB）；`image_size = FD_SIZE + (_Payload−_Head)`（shim+FD，不含 appended DTB） | `BootShim/BootShim.S` | **部分**：image_size hunk 必需；x0 hunk 上游已天然满足 | 上游 HEAD 的 BootShim.S 全文件不读不写 x0（文本实查），补丁前像中「强写 appended DTB」是 fork 基线行为，上游无此上下文，x0 hunk 无法/无需 apply；image_size 上游仍为 `.quad FD_SIZE`，hunk 可移植。header `text_offset` 仍写 FD_BASE（packer 校验用），清零不在补丁内 | 若误以为补丁含 text_offset 清零，打包镜像在 onyx ABL 必挂（jump=load+text_offset） | image_size/x0 约束`已验证（第三方）`；上游现状`源码依据` |
| 0007 | BootShim 双向 overlap 拷贝、溢出检查、`dc cvac/dsb/ic iallu/isb` cache 维护、FD_SIZE 16 B 对齐编译期检查、`.ltorg` | `BootShim/BootShim.S` | **必需**（与 0001 合并为完整 BootShim 形态） | 依赖 0001 后的 blob（`a506fa6`）为前像，不能直接 apply 到上游 HEAD，须与 0001 的 image_size hunk 合并重做；上游现为单向拷贝、无 cache 维护 | overlap/cache 错误导致 FD 拷贝损坏或执行旧指令；shim 变大后 `_Payload−_Head` 变化，验收 `--shim-size` 必须用实际值（第三方记录 256 B → image_size `0x300100`，非脚本默认 112） | `已验证（第三方）`（执行到 SEC/DXE）；cache 细节`源码依据` |
| 0008 | SEC FDT/initrd fail-closed 守卫（OnyxHandoff）：仅接受 `Kernel`/`XBL_DT` 保留区、先所有权后解引用、libfdt 全树校验、initrd end 512 B 对齐且留在保留区、发布 entry-argument HOB；`ONYX_FDT_HANDOFF` 开关 | `Silicon/Silicium/SiliciumPkg/Sec/{OnyxHandoff.c,OnyxHandoff.h,Sec.c,Sec.inf}` | **必需**（SEC 守卫批次） | 改的是共享 `SiliciumPkg/Sec`（非 onyxPkg），靠编译开关隔离其他机型；依赖 0009 在 DSC 传 `-DONYX_FDT_HANDOFF=1` + FdtLib 映射，漏传则守卫被静默编译掉（第三方曾因此产出无 guard 标记的 FD 并被其验收脚本拒绝）；守卫用静态 MemoryMapLib 表而非实测内存图 | fail-closed 语义：FDT 无 `/chosen/linux,initrd-start\|end` 即拒绝 handoff——若本机 ramdisk 通道与第三方记录不同（可行性报告 §4：传入 ramdisk 是否保留`未知`），可能把可启动路径误杀；且守卫只校验不保留所有权，FDT/initrd 仍可能被分配器踩踏（未解，见 §4 批次 4） | 守卫设计`源码依据`+host 测试；硬件路径部分`已验证（第三方）`；所有权保留`未知` |
| 0009 | onyx DSC/FDF 集成：UniXNU PCD/库、Advanced Logger、FdtLib、PE `/FILEALIGN:0x1000`+`/Brepro`、SEC `-DONYX_FDT_HANDOFF=1`、帧缓冲 1280×2772、诊断驱动入 DSC/FDF | `Platforms/Xiaomi/onyxPkg/{onyx.dsc,onyx.fdf}` | **部分**：仅取 FdtLib 映射、SEC 开关、FILEALIGN/Brepro（可选）子集 | 上游 onyx.dsc 很薄（主体在 `BonitoPkg/BonitoPkg.dsc.inc`，文本实查），补丁的 DSC 上下文（行号至 127+）与上游不一致，须手工落位；UniXNUPkg/AdvLoggerPkg/QrEncoderLib 依赖不在上游树内，原样移植会引入外部包；帧缓冲 1280×2772 上游 DSC 已是该值，此项无增量；FDF 侧上游 ACPI/DtPlatform/DTB FREEFORM 仍全注释，0009 不触及 DT/ACPI 发布 | 漏 SEC 开关 = 0008 失效（见上）；引入 UniXNU 依赖扩大供应链与构建面 | `源码依据`；帧缓冲几何`已验证（第三方）`（上游已一致） |
| 0010 | BootShim + OnyxHandoff host 测试（mock ABI、board-map 交叉核对） | `Tests/OnyxHandoff/*`、`Tests/test_bootshim.py`（新增） | **参考移植**（随批次 1/2，不进 FD） | 新增文件无上游冲突；测试针对 0001/0007/0008 的 fork 形态，合并重做后须同步改断言 | 误把 host 测试通过当硬件证据（补丁头明示 fixtures，非 device evidence） | `源码依据`（无硬件证据） |
| 0011 | OnyxBringupReportDxe：DEBUG 打印 boot-option 状态、stall 后冷复位 | `onyxPkg/Drivers/OnyxBringupReportDxe/*`（新增） | 不移植（诊断临时驱动，补丁头自述 remove once BDS understood） | 新增文件无冲突；但入 DSC/FDF 的接线在 0009 内，取 0009 子集时须剔除 | stall+reset 行为进生产 FD 会阻断正常启动 | `源码依据` |
| 0012 | UniXNUDxe 直启 fallback：Boot#### 注册不可信时 ReadyToBoot 通知内 LoadImage+StartImage | `UniXNUPkg/Driver/UniXNUDxe/*`（UniXNU 树，非 Mu 树） | **不移植** | 目标文件不在 Mu-Silicium 上游；且 0014 补丁头已证明 ReadyToBoot 在 BDS 无可启动项时永不触发——此 fallback 在它要救的场景里不运行（已证伪触发点） | 保留会给 hand-off 设计错误信心 | 证伪结论`源码依据`+`已验证（第三方）`（未观察到触发） |
| 0013 | UniXNUDxe boot-path host 测试（mock boot/runtime services） | `Tests/OnyxBootPath/*`（新增） | 参考（仅当批次 3 重设计借用其 mock 思路时） | 新增文件无冲突；被测对象 0012 不移植，测试本身随之存疑 | 同 0010 | `源码依据` |
| 0014 | DeviceBootManagerLib hand-off：`DeviceBootManagerAfterConsole()` 内连 block 设备、从 FV 读 PE32、LoadImage+StartImage 应用，绕 BDS option loop | `onyxPkg/Library/DeviceBootManagerLib/*`（新增）、`onyx.dsc` | **经验必需、代码重设计**：本项目目标是 loader（systemd-boot/rEFInd）而非 UniXNU 应用，启动对象与配置发现方式都不同 | onyx.dsc 须把 DeviceBootManagerLib 从继承的 SiliciumNullPkg no-op 改映射到新库（DSC 上下文同 0009 问题）；补丁内含 UniXNU 配置/卷发现假设 | AfterConsole 时机 ConnectAll 未跑，block 连接细节处理不当会挂 dispatch；BDS option loop 被完全绕过后，标准 Boot#### 路径不可用 | hand-off 时机经验`已验证（第三方）`；loader 版`未知` |
| 0015 | OnyxBdsFallbackDxe：等 BdsArch 协议、30 s 超时后 fallback 启动 | `onyxPkg/Drivers/OnyxBdsFallbackDxe/*`（新增）、`onyx.dsc`、`onyx.fdf` | **不移植** | 0016 补丁头已证明：BdsArch 在 BdsDxe dispatch 时即安装（本卷第 52 模块），早于失败点，0015 的 stand-down 使其在此板 inert；timer 通知亦受 TPL 限制（已证伪触发点） | 同 0012 | 证伪`源码依据`+`已验证（第三方）` |
| 0016 | OnyxPreBootDxe：在 dispatch 停点前（GraphicsConsoleDxe 前）直启应用 | `onyxPkg/Drivers/OnyxPreBootDxe/*`（新增）、`Include/DXE.inc`、`onyx.dsc` | 经验参考（位置被 0017–0019 连续修正，勿按 0016 原位移植） | DXE.inc 上游顺序与补丁假设一致（GraphicsConsole → … → SimpleFb → Buttons，文本实查），插入点可落位；DSC 接线同上 | 在 GOP/ramdisk/keypad 就绪前启动 = 无显示/无配置/无输入的菜单（0017–0019 的修正动因） | 排序经验`已验证（第三方）` |
| 0017 | PreBoot 移到显示驱动块之后（SimpleFbDxe 后），报告 GOP 是否安装 | `OnyxPreBootDxe.{c,inf}`、`Include/DXE.inc` | 经验参考（并入批次 3 排序结论） | 依赖 0016 前像；上游 SimpleFbDxe 确在 GraphicsConsoleDxe 之后、ButtonsDxe 之前，顺序假设成立 | 多等三个驱动，dispatch 若更早停则无输出 | `已验证（第三方）`（GOP 报告为事实读数） |
| 0018 | UniXNURamDiskDxe 移入 DXE.inc、PreBoot 之前，先发布 payload ramdisk FAT 卷 | `Include/DXE.inc`、`onyx.fdf` | 经验参考；ramdisk 驱动本身是 UniXNU 专属，本项目 payload/ESP 承载方式未定（`未知`） | 上游 FDF/DXE.inc 无 UniXNURamDiskDxe，移动对象不存在，须等本项目 payload 通道设计后另行落位 | payload 卷未就绪时启动 loader 无配置可读 | 排序经验`已验证（第三方）`；本项目通道`未知` |
| 0019 | PreBoot 移到 ButtonsDxe 之后（最终顺序 Fat→SimpleFb→RamDisk→Buttons→PreBoot） | `Include/DXE.inc` | 经验参考（批次 3 排序终局） | 同 0017，顺序假设与上游一致 | 多等一个模块的 dispatch 风险（补丁头自述 trade-off） | `已验证（第三方）` |
| 0020 | PreBoot LoadImage(TRUE) 被 boot policy 拒绝时以 LoadImage(FALSE) 重试并分别记录 | `OnyxPreBootDxe.c` | 经验参考（批次 3 hand-off 代码可吸收此区分） | 依赖 0016–0019 累积前像 | FALSE 路径绕过 boot policy，生产代码须明确其安全语义，不得默默常开 | `源码依据`（补丁头：未上硬件时点）→ 后续运行`已验证（第三方）`仅证明模块运行 |
| 0021 | GOP 全屏颜色报告 hand-off 结果（绿/品红/黄/红） | `OnyxPreBootDxe.c` | 不移植（诊断编码） | 依赖 PreBoot 累积前像 | 颜色通道后被证明不可见（面板不扫该内存），编码本身无效 | 诊断过程`已验证（第三方）`（结论为通道死亡） |
| 0022 | StartImage 前涂青色，区分「挂在应用内/未到达」 | `OnyxPreBootDxe.c` | 不移植 | 同上 | 同上 | 同上 |
| 0023 | 每步一色（volume scan/section read） | `OnyxPreBootDxe.c` | 不移植 | 同上 | 同上 | 同上 |
| 0024 | 每次 LoadImage 尝试一色（橙/紫/青） | `OnyxPreBootDxe.c` | 不移植 | 同上 | 同上 | 同上 |
| 0025 | 入口涂白 + scan 每卷 3 s stall 计数 | `OnyxPreBootDxe.c` | 不移植（stall 计数方法论可记入观测手段储备） | 同上 | 人为 stall 污染时序基线 | 方法论`已验证（第三方）` |
| 0026 | paint 失败时间码（4/5/7 s）+ 20 s outcome 窗口 | `OnyxPreBootDxe.c` | 不移植 | 同上 | 同上 | 同上 |
| 0027 | outcome 长度码 stall（20/26/32/38 s）+ UnableToBoot 前 30 s 可读日志窗 | `OnyxPreBootDxe.c`、`DeviceBootManagerLib.c` | 不移植；「20 s 窗口无法区分 SUCCESS stall 与倒计时+XNU 尝试+复位」的不可区分结论须保留引用 | 依赖 0014 的 DeviceBootManagerLib | 把 no-return/时长当成功证据是已记录的误判源 | 不可区分性`已验证（第三方）` |
| 0028 | outcome 窗口内直写 Display_Reserved 闪烁探针 | `OnyxPreBootDxe.{c,inf}` | 不移植（已证伪：不闪，非 scanout） | 依赖 MemoryMapHelperLib 接线 | 直写显示保留区可能污染帧缓冲/保留数据 | 证伪`已验证（第三方）` |
| 0029 | Display_Reserved / Display_Demura 双区交替闪烁 | `OnyxPreBootDxe.c` | 不移植（已证伪：两区均非 scanout） | 同上 | 写 Display_Demura 破坏 demura 数据（补丁头自述） | 证伪`已验证（第三方）` |
| 0030 | OnyxDisplayScoutDxe 只读 scout：MDSS `0x0AE00000` 寄存器/SSPP 窗口 dump + MemoryMapLib 加 MDSS 区 | `onyxPkg/Drivers/OnyxDisplayScoutDxe/*`（新增）、`Include/DXE.inc`、`Library/MemoryMapLib/MemoryMapLib.c`、`onyx.dsc` | 不进生产；显示定位方法储备（批次 5 可选诊断构建） | MemoryMapLib/DXE.inc/DSC 插入点与上游结构相容；MDSS 基址为 SM8 家族类推，非 SM8735 实测 | 首读即 bus fault（GDSC collapsed）→ 约 57 s 复位；错误基址读未映射总线 | fault/GDSC 定位`已验证（第三方）`；基址`理论兼容` |
| 0031 | scout 改为先读 DISP_CC GDSCR POWER_ON 门控再碰 MDSS；MDSS 区收缩、加 DISP_CC 区 | `OnyxDisplayScoutDxe.c`、`MemoryMapLib.c` | 同 0030（储备，取代 0030 形态） | 依赖 0030 前像 | GDSCR 位约定引自 Linux qcom gdsc 惯例，原始字打印可回收误判 | `已验证（第三方）`（含一次「存活」结论被撤回改判 inconclusive，见可行性报告 §3.2） |
| 0032 | 清 GDSCR SW_COLLAPSE、轮询 POWER_ON 后再 dump SSPP | `OnyxDisplayScoutDxe.c` | 同 0030（储备；写寄存器，诊断构建亦须单独评估） | 依赖 0031 前像；省略 RETAIN/CXC、interconnect vote、parent-supply（补丁头自述） | 对显示电源域写操作，状态恢复不完整可能影响回 Android 后的显示（`未知`） | 序列`源码依据`（Linux gdsc.c 对照）；生效与否`未知`（v4 读数不能证明） |

补充核对（非补丁、但属打包约束，移植时不可漏）：

- **`text_offset=0` 不在任何补丁内**：header 内仍为 FD_BASE，清零由打包脚本（UniXNU `scripts/make-menu-image.py`，文本核对：`zero_text_offset()` 打包后清零并把原值记入 boot.json）在打包后完成。本项目须自备等价打包步骤。
- **`kernel_compression=none`**：UniXNU `board.toml:61` 为 `none` 且已执行到 SEC/DXE（`已验证（第三方）`）；上游 `Resources/Configs/onyx.toml` 仍为 `gzip`（文本实查），gzip 在 onyx 未验证。移植须改构建配置为 none 变体并记录选择。
- 文档不一致提醒：UniXNU `porting.toml` 仍写 BootShim「overlap 时 fail-closed」，与 0007 的双向拷贝现状不符；引用以补丁文本为准（可行性报告 §3.3 亦有同类提醒）。

## 3. 最大冲突点（与上游现状）

1. **补丁基线是 fork 而非上游 HEAD**：0001 的 x0 hunk、0009/0014/0015/0016/0030 的 DSC 上下文都对不上上游 `96d84de…`（上游 BootShim 已保留 x0、onyx.dsc 为薄文件+BonitoPkg include）。结论：A 类补丁须**按语义手工重做**，不能机械 `git apply`；逐片 apply 失败不等于语义冲突。
2. **0008↔0009 的静默失效耦合**：守卫靠 DSC 的 `-DONYX_FDT_HANDOFF=1` 开关，漏传不报错、只产出无守卫 FD。移植时必须把「guard 标记存在」做成构建后验收项（见 §5 人工核对），不能只验镜像头。
3. **DT/ACPI 发布完全不在补丁系列内**：上游 FDF 中 AcpiTableDxe/AcpiPlatformDxe/AcpiTables、DtPlatformDxe、DTB FREEFORM（GUID `25462CDA-…`）全注释且指向不存在的 `FdtBlob/sm8735-xiaomi-onyx.dtb`；0001–0032 无一片启用它们。UEFI 即使跑到 DXE，也交不出 Linux 可用的硬件描述——这是 Linux 路径的最大未解项（批次 4）。
4. **hand-off 目标错位**：C 类经验全部围绕「启动 UniXNU 应用/菜单」，本项目要启动 loader 并交接运行时 FDT/内存图；排序与时机经验可复用，启动对象、配置发现、payload 通道须重设计。
5. **shim 尺寸与验收默认值错位**：0007 后 shim 约 256 B（image_size `0x300100`），`accept-onyx-image.py` 默认 `--shim-size 112`；不传实际值会把正确镜像判 REJECT（或反之掩盖错误）。

## 4. 移植顺序（分批）

原则：打包约束类优先（不执行则一切无从谈起）→ SEC 守卫 → hand-off 重设计 → DT/ACPI 后置（未解，单独立项）→ 显示诊断储备。所有批次先主机侧构建+静态验收；任何上机探针仍须用户单独授权（可行性报告 §9/§10 A 阶段门禁），本计划不授权。

### 批次 0：打包约束（配置 + 脚本，非补丁）

- `onyx.toml` 构建变体：`kernel_compression="none"`（保留 gzip 为后续单独变量）、`header_version=4`、`append_dtb=true` 仅供 ABL 加载阶段、不作运行时 DT。
- 打包后清零 `text_offset` 并记录原值+镜像 sha256（仿 make-menu-image.py 语义，自备实现，fail-closed）。
- 记录实际 shim 尺寸，作为验收 `--shim-size` 输入。

### 批次 1：BootShim（0001 image_size hunk + 0007 合并重做）

- 在上游 BootShim.S 上落：`image_size = FD_SIZE + (_Payload−_Head)`、双向 overlap 拷贝+溢出检查、cache 维护、FD_SIZE 对齐检查、`.ltorg`；确认全文件不写 x0（保留 ABL 运行时 FDT）。
- 同步移植 0010 中 BootShim 相关 host 测试并改断言至新形态。

### 批次 2：SEC 守卫（0008 + 0009 子集 + 0010 余部）

- 落 OnyxHandoff.c/h、Sec.c 调用、Sec.inf 接线；DSC 子集：FdtLib 映射、`-DONYX_FDT_HANDOFF=1`、（可选）FILEALIGN 0x1000/Brepro；剔除 UniXNU/Advanced Logger/QR/诊断驱动接线。
- 明确 fail-closed 语义与本机 ramdisk 通道未知之间的张力：守卫拒绝无 initrd 的 FDT，移植时保留拒绝但须在探针设计中预置「被守卫拒绝」的可观测区分（DEBUG 标记），不得默默放宽。
- 移植 0010 的 OnyxHandoff host 测试。

### 批次 3：hand-off 重设计（吸收 0014/0016–0020 经验，不原样移植）

- 排序终局：Fat → SimpleFbDxe(GOP) → payload 卷 → ButtonsDxe → hand-off（0017–0019）；时机：dispatch 内直启或 DeviceBootManagerAfterConsole 二选一须实测区分（0014 与 0016 路线之争在本项目未决）；吸收 0020 的 policy/非 policy LoadImage 区分记录。
- 启动对象改为 loader；配置/payload 承载（ramdisk FAT / ESP / UFS 分区）未定，属本批次前置设计项。
- 0013 的 mock 思路可用于新 hand-off 的 host 测试；0012/0015 的已证伪触发点（ReadyToBoot/BdsArch/TPL timer）明文排除。

### 批次 4：DT/ACPI 发布（后置，未解，无现成补丁）

- 现状：上游全注释、无 `EFI_DTB_TABLE_GUID` 发布、静态 `onyx.dtb` 为 Tuna SoC 级（DRAM 全零）不可作运行时 DT、`EnableACPIFallback=0`。
- 未解清单：运行时 FDT 的复制/重定位到声明保留区 + 内存描述符标 Reserved/Runtime（0008 只校验不保留）；GetMemoryMap/RAM-partition 实测与 PrePi arena 不重叠；DtPlatformDxe 启用或 loader 传 DTB 二选一；ACPI 路径暂不启用。
- 本批次完成前，UEFI→Linux 内核交接不成立（可行性报告 C 阶段门禁）。

### 批次 5（可选，诊断构建）：显示定位（0030→0031→0032 形态）

- 仅当需要证明 GOP/菜单可见时，以独立诊断 FD 形态使用 GDSCR 门控 scout；不进生产 FD。0021–0029 的颜色/闪烁编码已证伪，不复用；时间编码方法论（0025–0027）可作无串口观测储备，但时长/no-return 永不作成功证据。

## 5. 每批验收方法（映射 accept-onyx-image.py）

脚本判据（文本核对）：`file_nonempty`、`boot_magic`(ANDROID!)、`header_version_4`、`header_size_sane`、`kernel_size_within_file`、`ramdisk_size_recorded`(恒 PASS 仅记录)、`kernel_not_gzip`、`arm64_magic`(ARM\x64 @56)、`text_offset_zero`、`image_size_shim_plus_fd`、`kernel_payload_covers_image_size`、`appended_dtb_magic`(默认 WARN，`--require-dtb` 时 FAIL)、可选 `--fd` 时 `fd_size_exact`+`fd_sha256_recorded`。任一 FAIL → `verdict:"REJECT"` 退出码 1；全过 → `verdict:"ACCEPT_STATIC_ONLY"`、`unverified:true`，退出码 0。**ACCEPT 只证明静态打包约束，不证明能启动。**

| 批次 | 脚本验收（预期 JSON） | 脚本覆盖不到的人工核对 |
|---|---|---|
| 0 打包约束 | 对打包镜像运行脚本（传实际 `--shim-size`、`--fd <FD>`、`--require-dtb`）：预期 `verdict:"ACCEPT_STATIC_ONLY"`，且 `text_offset_zero`/`kernel_not_gzip`/`header_version_4`/`appended_dtb_magic` 均 PASS；负例自检：未清零镜像应 `text_offset_zero:FAIL`→REJECT，gzip 镜像应 `kernel_not_gzip:FAIL`→REJECT | boot.json 记录的 text_offset 原值应为 FD_BASE `0xA7100000`；压缩选择（none）与构建配置一致；镜像 sha256 与记录一致 |
| 1 BootShim | 同上全 PASS，重点 `image_size_shim_plus_fd`：detail 中 `image_size` 应等于实际 shim+`0x300000`（shim 256 B 时为 `0x300100`），`arm64_magic` PASS | 源码核对：BootShim.S 不写 x0、overlap 双向分支与 cache 序列存在、FD_SIZE 对齐检查存在；0010 BootShim host 测试通过（主机侧，非硬件证据）；shim 实际尺寸与 `--shim-size` 传参一致 |
| 2 SEC 守卫 | 脚本结果与批次 1 相同（守卫不改变镜像头判据），`fd_size_exact` PASS（FD 恰 `0x300000`）、`fd_sha256_recorded` 记录新哈希 | **关键人工项**：FD 内含 SEC guard 标记字符串（`ONYX:` 前缀 DEBUG 标记，仿 UniXNU accept-firmware.py 的 14 查思路）以证明 `-DONYX_FDT_HANDOFF=1` 未漏传；DSC 中 FdtLib 映射与 SEC 开关存在；0010 OnyxHandoff host 测试通过；确认无 UniXNU/诊断驱动被误带入 FD 模块清单 |
| 3 hand-off | 脚本全 PASS（判据不变）；FD 哈希变更须重新记录 | DXE.inc 顺序核对（Fat→SimpleFb→payload→Buttons→hand-off）；模块清单含新 hand-off、不含 0011/0015/PreBoot 诊断形态；host 测试（0013 思路）通过；loader 镜像本身另行静态核对（不在本脚本范围） |
| 4 DT/ACPI | 脚本仅能以 `--require-dtb` 确认 appended DTB magic 存在（WARN→PASS），**不能**证明运行时 DT 发布 | 人工/后续工具核对：EFI_DTB_TABLE_GUID 发布路径存在、所传 DT 为运行时 FDT 而非静态 onyx.dtb、memory/reserved-memory/initrd 字段一致、内存描述符保留标记；此批验收主要靠代码审查+未来 C 阶段探针，静态脚本基本覆盖不到 |
| 5 显示诊断 | 脚本全 PASS；诊断 FD 与生产 FD 哈希/文件名明确区分 | scout 形态为 0031/0032 门控版而非 0030 裸读版；MemoryMapLib 的 MDSS/DISP_CC 区与补丁一致；诊断构建不混入生产清单 |

通用人工项（每批）：构建来源为干净树+已记录补丁集（避免 dirty 树产物，第三方诊断 FD 即 dirty 来源、非 bit-reproducible）；每批产物绑定自身 sha256；不把 `ACCEPT_STATIC_ONLY` 表述为可刷写/可启动。

## 6. 明确不移植 / 存疑补丁及理由

- **0012、0015（不移植，已证伪）**：ReadyToBoot 与 BdsArch/timer 触发点被后续补丁头与实机记录证伪（0014/0016 补丁头给出源码级原因）；0012 另属 UniXNU 树。
- **0011、0021–0029（不移植，诊断编码）**：颜色/闪烁通道已被证明不可见（面板不扫 Display_Reserved/Display_Demura，cmd-mode 面板自刷新 GRAM）；保留的只是结论与时间编码方法论，不是代码。0027 的 outcome 不可区分结论须在探针判读时引用。
- **0018 的 ramdisk 驱动本体（存疑）**：排序经验保留，但 UniXNURamDiskDxe 与 UniXNU payload 格式绑定；本项目 payload/ESP 通道未定（ramdisk 保留`未知`），定版前不移植本体。
- **0009 的 UniXNU/Advanced Logger/QR 接线（不移植）**：外部包依赖 + 诊断用途；仅取 FdtLib/SEC 开关/FILEALIGN 子集。帧缓冲几何上游已一致，无需移植。
- **0013（存疑）**：被测对象 0012 不移植；仅当批次 3 借用 mock 框架时才有价值。
- **0032 的 GDSC 写操作（存疑，限诊断）**：省略了 Linux 序列的 RETAIN/vote/parent-supply，生效与副作用均`未知`；即使诊断构建使用，也须单独评估并与生产 FD 隔离。
- **0008 的 fail-closed initrd 要求（保留但标记张力）**：与本机 ramdisk 通道未知相冲突的可能性未排除；移植时不放宽，但探针须能区分「守卫拒绝」与「未执行」。

## 7. 来源（URL + commit + 日期 2026-12-24）

- UniXNU-onyx：https://github.com/Firef1yfly/UniXNU-onyx @ `e7962aa660c0dba96dfae2c9664f7bea90d58095`。关键文件：`patches/uefi/0001,0007–0032`（逐片补丁头+关键 diff）、`patches/xnu/series`（空）、`board.toml`（kernel_compression=none）、`porting.toml`、`scripts/make-menu-image.py`（text_offset 清零语义，仅文本核对未运行）。
- Mu-Silicium：https://github.com/Project-Silicium/Mu-Silicium @ `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`；onyxPkg 最近 `97b118203ba3138caec89c6beefb8e5ec593f934`。关键文件：`BootShim/BootShim.S`、`Platforms/Xiaomi/onyxPkg/{onyx.dsc,onyx.fdf,Include/DXE.inc}`、`Resources/Configs/onyx.toml`（稀疏克隆 `research/Mu-Silicium-patchcheck`，仅文本核对）。
- 本项目：[UEFI_FEASIBILITY_PHASE1.md](UEFI_FEASIBILITY_PHASE1.md)、[accept-onyx-image.py](../../scripts/accept-onyx-image.py)、[RESEARCH_INDEX.md](../../RESEARCH_INDEX.md)（2026-12-24）。

> 本清单为移植计划：未 apply 任何补丁、未构建 FD、未真机验证。下一步主机侧工作为批次 0–2 的手工重做与静态验收；上机探针仍须用户单独授权并过 A 阶段门禁。
