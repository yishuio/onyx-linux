# ONYX-LINUX：UEFI → Linux 交接深入设计（FDT 所有权 / initrd 通道 / GOP / 内存布局 / ExitBootServices）

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735，Adreno 825，16 GB RAM，HyperOS 3 / Android 16，原厂内核 6.6.77 Android GKI）
- 日期：2026-12-24（Asia/Shanghai）
- 性质：**UNVERIFIED 设计稿 + 主机侧合成逻辑测试。** 未接触设备，未执行 adb/fastboot，未刷写、未写任何分区，未下载固件。本文不授权任何上机操作；RAM-only 探针仍须用户单独明确授权并过既有门禁。
- 前置阅读：[DT_ACPI_PUBLICATION_DESIGN.md](DT_ACPI_PUBLICATION_DESIGN.md)（DT 单发布、运行时 FDT 唯一来源、`/chosen` 净化、描述符期望表——本文不重复其论证，只在其结论上把交接全链做深）、[PATCH_PORTING_PLAN.md](PATCH_PORTING_PLAN.md)（批次 0–5）、[UEFI_FEASIBILITY_PHASE1.md](UEFI_FEASIBILITY_PHASE1.md)、[../kernel/KMI_OFFLINE_CHECK_PLAN.md](../kernel/KMI_OFFLINE_CHECK_PLAN.md)。
- 配套可执行物：[`scripts/test-handoff-synthetic.py`](../../scripts/test-handoff-synthetic.py)（本文决策逻辑的参考模型 + 合成测试，36/36 通过，见 §9）；[`scripts/vendor-deps.py`](../../scripts/vendor-deps.py)（vendor 模块依赖图工具，补 KMI 计划 D4 缺口，见 §10）。
- 证据等级：`已验证（本项目）` / `已验证（第三方）` / `源码依据` / `理论兼容` / `未知`。同 SoC（yupei/sheng/nuwa 等）经验一律不等于 onyx 实机证据；合成测试通过只证明逻辑自洽，不证明硬件行为。

## 0. 一句话与定版决策

交接 = 五个所有权转移必须同时成立，任一失败都 fail-closed、不带病进内核：

1. **DT**：运行时 FDT（x0）→ DXE 早期复制到 `EfiACPIReclaimMemory`（或 `EfiReservedMemoryType`）页 → 净化 `/chosen` → 以 `EFI_DTB_TABLE_GUID` 单发布；不发布 ACPI RSDP；静态 `onyx.dtb` 永不作运行时 DT。（承 DT 设计稿 §0）
2. **initrd**：正式通道是 loader 经 LoadFile2/`initrd=` 交给 EFI stub（UKI `.initrd` 段等价）；ABL `/chosen` 里的 ramdisk 范围默认删除、永不默认采用，仅当内容标记探针证实 payload 被原样保留后才可作为备选通道采用（§4）。
3. **cmdline**：loader 传入参数为主；固件预置 `bootargs` 只放白名单兜底（§3.3），关键参数不得只放在固件侧。
4. **内存图**：发布 DT 副本、原 FDT/XBL_DT、被采用的 initrd、GOP 帧缓冲在 `GetMemoryMap` 中必须是 EBS 后存活的类型；FD 本体是 BootServices、可回收（§2、§6）。
5. **GOP**：只作为早期 console 的机会性通道设计，**不作为可用性承诺**：onyx 上 GOP mode 可见性未证、Display_Reserved 直写已被第三方证伪为非 scanout（§5）。无显示时交接仍须能靠 USB gadget/SSH 与日志完成验证。

## 1. 交接全链与每跳契约

```text
ABL ──x0=FDT, /chosen{bootargs, linux,initrd-*}──▶ BootShim（不动 x0）
  ──▶ SEC（保存 x0 → OnyxHandoff fail-closed 校验 → 扩展 HOB）
  ──▶ PrePi/PEI（RamManager 运行时 RAM 扩展 —— 最大踩踏窗口）
  ──▶ DXE dispatch: … IortDtDxe（原地改 XBL DT）→ DtPlatformDxe+OnyxLoader
  │                 （复制+净化+发布 DT 副本）→ SimpleFbDxe（GOP?）→
  │                 Fat/payload 卷 → ButtonsDxe → hand-off
  ──▶ loader（systemd-boot / UKI；initrd= LoadFile2；无 devicetree 覆盖）
  ──▶ Linux EFI stub（读 DT 配置表 → 分配自有 DT/initrd →
  │                   写 /chosen → GetMemoryMap → ExitBootServices）
  ──▶ 内核 proper（x0 = stub 整理后的 DT；回收 BootServices 页；
                    simplefb/efifb 接管 GOP 帧缓冲；initramfs stage-1）
```

每跳的输入/输出/失败语义（失败一律停在该跳、留可观测标记、复位回 HyperOS，不写分区）：

| 跳 | 输入契约 | 输出契约 | 失败语义 |
|---|---|---|---|
| BootShim | ABL 以 `text_offset=0`、`image_size=shim+FD` 加载；x0=FDT（`理论兼容`+部分`已验证（第三方）`） | FD 拷至 `0xA7100000`，x0 原样，cache 维护完成 | 打包错误 = 不执行/回 fastboot（假成功）；靠 `accept-onyx-image.py` 静态验收 + 时间线证据区分，不靠时长猜 |
| SEC | x0 落在静态表 `Kernel`/`XBL_DT` 保留区内才解引用（先所有权后解引用） | 扩展 HOB：FDT 地址/大小/initrd 范围/结果码；静态 MMU 覆盖 FDT 区可读 | REJECT 必须有与「未执行」可区分的 DEBUG 标记；不放宽守卫 |
| PrePi/RamManager | 静态 Reserv 区 + SEC 保留声明 | 运行时内存图不把 FDT/initrd 页标 conventional | 若覆盖保留，4c 探针内存图 dump 必须能暴露；暴露前不得进内核 |
| DXE loader | HOB ACCEPTED + 二次校验（magic/totalsize/全树） | DT 副本在保留类型页、`/chosen` 已净化、配置表恰一份 DT GUID、无 RSDP | 任一步失败 = 不发布 DT（尤其不回退静态 DTB） |
| loader | payload 卷可读；配置无 `devicetree`/`dtb=` 覆盖项 | 内核镜像 + LoadFile2 initrd + cmdline 交给 stub | 配置误带 dtb 文件会静默替换运行时树——列为静态审查项 |
| EFI stub | DT 配置表有效；LoadFile2 initrd 可用；GOP 可选 | `/chosen` 写入 cmdline/initrd 范围/`linux,uefi-*`；EBS 成功 | EBS map-key 失效由 stub 重试（§6）；重试耗尽 = 停，不强行进内核 |
| 内核 proper | DT + EFI 内存图一致；reserved-memory 不矛盾 | 回收 BootServices/Conventional；DT/initrd/GOP fb 存活到被消费 | DT 错误在 EBS 后无回头路——故先诊断探针（4c）后真启动（4d） |

## 2. 内存布局：已知量、算术核对与未知量

### 2.1 已知量（静态表，非实测运行时图）

来源：`onyxPkg/Library/MemoryMapLib/MemoryMapLib.c` 静态初始表与 `onyx.toml`（`源码依据`，见可行性报告 §2）；initrd 范围为第三方 live capture 记录（`已验证（第三方）`，内容保留`未知`）。**静态表不是运行时整机 RAM 描述符**——运行时图来自 `EFI_RAMPARTITION_PROTOCOL` + RamManager 扩展，至今未实测（`未知`）。

| 区域 | 基址 | 大小 | 结束（不含） | 静态属性 | 交接含义 |
|---|---|---|---|---|---|
| `XBL_DT` | `0x81A00000` | `0x40000`（256 KiB） | `0x81A40000` | Reserv | IortDtDxe 在此扫描并原地改 DT；与 x0 FDT 是否同一份`未知` |
| `FD_Reserved` | `0xA7000000` | `0x100000`（1 MiB） | `0xA7100000` | — | FD 前垫 |
| `UEFI_FD` | `0xA7100000` | `0x300000`（3 MiB） | `0xA7400000` | BsData | FD 本体；EBS 后可回收；DT 副本禁止落入此 span |
| `UEFI_FD_Reserved` | `0xA7400000` | `0x200000`（2 MiB） | `0xA7600000` | — | FD 后垫 |
| 主核栈 | `0xA760D000` | `0x40000`（256 KiB） | `0xA764D000` | — | 在 `UEFI_FD_Reserved` 结束之后 `0xD000` 处，相邻不重叠 |
| `Kernel` | `0xA8000000` | `0x10000000`（256 MiB） | `0xB8000000` | Reserv XN | ABL 加载区；记录的 initrd 与（推测的）x0 FDT 在此 |
| 记录的 initrd | `0xB5921000` | `0x26DDB18`（≈38.9 MiB） | `0xB7FFEB18` | `/proc/iomem` reserved（第三方） | 完全落在 `Kernel` 区内；与 FD、DXE Heap 均不重叠 |
| `DXE_Heap` | `0xBAE40000` | `0x1D1C0000`（≈466 MiB） | `0xD8000000` | Conv | 分配器 arena；DT 副本从中分配但类型须改保留类 |
| `Display_Reserved` | `0xFC800000` | `0x2B00000`（43 MiB） | `0xFF300000` | Reserv | GOP fb 候选区；但直写此区已被证伪为非 scanout（§5） |
| 帧缓冲几何 | — | 1280×2772×32bpp = `0xD89000`（≈13.5 MiB） | — | DSC 配置（`源码依据`） | 尺寸上装得进 Display_Reserved；装得下 ≠ 面板扫它 |

### 2.2 主机侧已核对的算术（合成脚本 §9 用例）

- 上表各静态区两两不重叠（栈与 `UEFI_FD_Reserved` 相邻不包含）；FD 恰结束于 `UEFI_FD_Reserved` 起点。
- 记录的 initrd 范围完全落在 `Kernel` 保留区内、起点页对齐、与 FD/DXE Heap 不重叠——即 BootShim 的 FD 拷贝（目标 `0xA7100000+0x300000`）在地址算术上不可能覆盖记录的 initrd；x0 FDT 若也在 `Kernel`/`XBL_DT` 内同理。**这只是地址算术，不证明 ABL 实际把 FDT/initrd 放在记录位置**（`未知`，4c 探针核对）。
- **新发现的记录/守卫张力**：记录的 initrd end `0xB7FFEB18`（另一记录 `0xB7FFEB04`）**不是 512 B 对齐**，而移植计划对 0008 守卫的描述是「initrd end 512 B 对齐且留在保留区」。二者至少有一处不准确：或守卫实际校验的是向上取整后的范围、或记录值是精确内容末尾而守卫另有对齐处理、或本机 ABL 写入值与第三方记录不同。处置：采用 ABL 通道时（§4）以精确 end 为解包边界、Reserved 描述符覆盖 end 向上取整到页；守卫移植时必须回源码核对该校验的真实语义，不得按计划文字想当然实现后把可启动路径误杀。合成脚本已把此张力固化为用例 `recorded_initrd_end_not_512_aligned`。
- DT 副本（运行时 FDT 846,401 B + fixup slack，页取整后 ≤1 MiB 量级）与 GOP fb（≈13.5 MiB）分别装得进 DXE Heap 与 Display_Reserved；FD 3 MiB 内再塞静态 DTB 的空间问题因「禁静态 DT」决策而不存在。

### 2.3 描述符期望（探针验收目标形态，UNVERIFIED）

承 DT 设计稿 §3.2，本文补三条可机检规则（已进合成脚本）：

1. **覆盖完整性**：DT 副本/原 FDT/被采用 initrd/GOP fb 的每个字节都必须被允许类型的描述符覆盖，不允许「一半 Reserved 一半 Conventional」或覆盖空洞。
2. **无重叠**：任意两描述符不得重叠；分配器若在 DT 副本上再 carve 一块 conventional，内存图本身即不合格，不进内核。
3. **runtime 属性纪律**：只有 RuntimeServicesCode/Data 可带 `EFI_MEMORY_RUNTIME`；DT 副本不需要、也不得带 runtime 属性（物理地址经配置表在 EBS 前被 stub 消费）。

任一不符即定位对应阶段（SEC 保留声明 / RamManager / DXE 分配类型），不带病进内核、不改 DT 掩盖内存图错误。

## 3. FDT 所有权与 `/chosen` 净化（深化）

### 3.1 所有权状态机

```text
ABL 所有 ──x0──▶ SEC 只读校验+记录（不复制、不改原址）
        ──▶ DXE loader 复制到自有保留页（所有权转移点）
        ──▶ 发布副本（此后固件不再修改副本）
        ──▶ stub 分配自有 DT 缓冲并写 /chosen（内核侧所有权）
        ──▶ 内核 unflatten；ACPIReclaim 页随后可回收
```

- **复制即所有权**：复制完成后原址被踩踏不再影响已发布 DT；复制前靠静态 Reserv + SEC 保留声明 + 尽早 dispatch 三重防护。复制时机须在 IortDtDxe 之后（或把 UFS coherency fixup 幂等补进净化步骤），且早于 hand-off。
- **原址不动**：净化只作用于副本；原 FDT 保持 ABL 交付形态，供诊断比对（SEC/DXE 两处哈希）。
- **发布后冻结**：DXE 阶段定版发布内容；禁止依赖 EBS 通知回调做最后修正（厂商驱动 EBS 回调行为`未知`）。
- **哈希绑定**：SEC 记录原址哈希、loader 记录副本哈希、4c 探针 dump 配置表 DT 哈希，三者关系（原址→净化副本的差异应恰等于净化策略表）是探针判据，不以「能进菜单/时长」替代。

### 3.2 `/chosen` 净化策略（定版，承 DT 设计稿 §2.4 并细化）

| 属性 | 策略 | 备注 |
|---|---|---|
| `linux,initrd-start/end` | 默认删除 | LoadFile2 通道下 stub 自行写入；删除可防无 LoadFile2 时内核误用 ABL 范围 |
| `bootargs` | 白名单重写（§3.3） | 只放兜底；loader cmdline 为主 |
| `kaslr-seed` / `rng-seed` | 删除 | 不复用 Android 路径种子；stub/内核自行处理（`理论兼容`） |
| `stdout-path` 等板级属性 | 保留原值 | 硬件事实，非会话状态 |
| `/memory`、`reserved-memory` | 保留原值，不以静态表改写 | 与内存图不一致时查 RamManager，不改树掩盖 |
| IORT `CacheCoherency=1` | 缺失则幂等补写 | 防 x0 FDT 与 IortDtDxe 修改对象不是同一份时修正丢失 |

### 3.3 bootargs 白名单逻辑（已机检，§9）

黑名单必漏，故用白名单：未列出的参数一律丢弃。当前白名单（合成脚本 `BOOTARGS_WHITELIST`，实现时以同一清单落 C 代码并保持同步）：`console`（可多值）、`earlycon`、`loglevel`、`ignore_loglevel`、`quiet`、`debug`、`rootwait`、`rootfstype`、`init`、`rdinit`、`panic`、`oops`、`earlyprintk`、`keep_bootcon`、`clk_ignore_unused`、`pd_ignore_unused`、`regulator_ignore_unused`、`iommu.passthrough`、`arm64.nopauth`、`kasan.mode`、`nokaslr`、`kaslr`。

细则（均有合成用例）：

- `androidboot.*`、`android.*`、`verity*`、`dm=`、`skip_initramfs`、`initrd=`、`dtb=`、`acpi=`、`mem=`、`memmap=`、`reserved_mem=`、`efi=` 显式禁止，即使将来误扩白名单也不得放行——这些参数要么是 Android 会话状态，要么能改内存/DT/ACPI 模式，属于交接面本身，不许经 bootargs 旁路。
- `root=` 不在白名单：rootfs 定位由 initramfs stage-1 策略决定（NixOS 设计），不接受 ABL 残留值。`init=`/`rdinit=` 保留是为 stage-1 调试，但正式镜像应由 loader cmdline 给出，固件兜底不写。
- 分词须尊重引号，且**含空白的 token 整体丢弃**：否则 `console="tty0 loglevel=0"` 在重组字符串时会走私出额外参数（合成测试实际抓到并修复了这一模型漏洞）。
- 引号不配对等不可解析输入：fail-closed，整串丢弃并用兜底 `console=tty0 loglevel=7`。
- 单值键 last-wins 且位置稳定；`console=` 多值保留顺序。
- 全部被丢弃时写入兜底串，不留空 bootargs（空串与缺失属性在不同 stub 版本下语义可能不同，`未知`，不赌）。

## 4. initrd 通道设计

### 4.1 通道比较与定版

| 通道 | 机制 | 证据/风险 | 判定 |
|---|---|---|---|
| **LoadFile2（loader `initrd=`）** | systemd-boot 按条目加载 initrd 文件，经 LoadFile2 协议交给 stub；stub 写入 chosen 范围 | arm64 stub 通用语义`理论兼容`；目标 GKI stub 配置（`CONFIG_EFI_STUB` 等）`未知`，主机侧可离线核查 | **正式通道** |
| UKI `.initrd` 段 | initrd 内嵌统一内核镜像，stub 从 PE 段取出 | 同上；与 NixOS generation 打包方式需另行设计 | 正式通道的等价变体，后置 |
| ABL ramdisk（chosen 范围） | 保留 ABL 写入的 `linux,initrd-*`，内核直接解包 | 范围记录`已验证（第三方）`；**内容是否保留`未知`**，多机型旁证为忽略传入 ramdisk 改取分区 ramdisk；end 非 512 对齐（§2.2） | 默认禁用；内容标记探针证实后才可作备选 |
| 固件内嵌 initrd（FV） | 把 initramfs 塞进 FD/FV | FD 仅 3 MiB，装不下 NixOS stage-1；且与 generation 更新耦合 | 禁止 |
| 无 initrd 直挂 rootfs | 内核直接挂分区 root | 存储布局未定版、vendor 模块闭包需 stage-1 加载 | 禁止（现阶段） |

### 4.2 采用 ABL 通道的额外门禁（全部满足才可启用）

1. 内容标记探针证实：传入带唯一标记的 ramdisk 后，UEFI 阶段读到的范围内容与标记一致（证伪「改取分区 ramdisk」）。
2. 范围校验：起点 512 B 对齐、范围落在 `Kernel` 保留区内、与 DT 副本/GOP fb/FD 不重叠；end 精确值作解包边界，Reserved 描述符覆盖至页取整（§2.2）。
3. 守卫语义回源码核对（512 对齐张力），探针能区分「守卫拒绝」与「未执行」。
4. 即使采用，chosen 范围也由固件在净化时按校验后的值重写，不原样透传 ABL 值。

合成脚本 `select_initrd` 已机检：LoadFile2 优先且忽略 ABL 范围；ABL 未证实不采用；证实后采用；范围出界/起点不对齐/与 DT 副本重叠均 fail-closed 返回 `none`（loader 层报错，不静默无 initrd 启动——NixOS stage-1 无 initrd 即设计错误）。

### 4.3 initrd 内容侧契约（与 INITRAMFS_USB_DESIGN 衔接）

- stage-1 必须自带 vendor 模块闭包与加载序（依赖图工具 §10 产出候选序，`modules.dep` 闭包另行核对）、USB gadget（NCM/ACM）先行、登录不依赖触摸/显示。
- initrd 镜像哈希与 cmdline 一并进静态验收记录；内容标记版 initramfs 仅用于探针构建，与生产镜像哈希/命名明确区分。

## 5. GOP 交接设计（机会性通道，非承诺）

### 5.1 已知与已证伪

- DSC 配置：`USE_CUSTOM_DISPLAY_DRIVER=0` 走 `SimpleFbDxe`，帧缓冲 1280×2772×32（`源码依据`）；厂商 DisplayDxe/Panel XML 不编译。
- 第三方实测：仅 DEBUG 文本后浅蓝；MDSS GDSC collapsed；GOP 全屏颜色编码不可见；直写 `Display_Reserved`/`Display_Demura` 闪烁探针均未闪——**两区均非 scanout**（`已验证（第三方）`，cmd-mode 面板自刷新 GRAM 的解释与此一致）。
- 排序经验：SimpleFbDxe 在 GraphicsConsoleDxe 之后、ButtonsDxe 之前；hand-off 排在其后才能报告 GOP 是否安装（`已验证（第三方）`的排序事实，不证明 GOP 可见）。
- kebab 旁证：Mu 自带 DTB 缺 `cont_splash_region` 时 ABL 不交 framebuffer——onyx 的 splash 交接条件`未知`。

### 5.2 设计

1. **固件侧**：SimpleFbDxe 若成功安装 GOP，hand-off 只读记录 mode（分辨率/stride/像素格式/fb 基址与大小）进诊断标记；不为「让菜单可见」改写 Display_Reserved/Demura（已证伪且可能污染保留数据）。
2. **stub/内核侧**：stub 按通用语义读 GOP 并生成 simple-framebuffer 信息（`理论兼容`，目标内核配置`未知`）；内核以 simplefb/efifb 作早期 console，vendor 显示驱动 probe 后接管。GOP 不存在或 mode 不合格时，内核照常启动，console 走串口（若有）/USB gadget 日志——**显示失败不得阻塞交接判定**。
3. **mode 合格判据**（合成脚本 `validate_gop` 已机检）：几何须与 DSC 1280×2772 一致（不一致不是自动拒绝启动，而是标记「须重新验证」——面板批次差异`未知`）；像素格式须为 32bpp 直写格式（BGRX/RGBX），`BltOnly` 不合格；stride ≥ width；fb 大小 ≥ stride×height×4；基址页对齐；fb span 落在 Display_Reserved 内且描述符为 Reserved。
4. **明确不做的事**：不以 GOP 颜色/闪烁/时长作成功证据（已证伪观测）；不把 DEBUG 文本当 GOP 可用；不在生产 FD 内放 GDSCR scout（批次 5 诊断构建专用，首读 bus fault 风险已知）。
5. **验证路径**：4c 探针只读报告 GOP 协议存在性与 mode 数值；「可见图案」是 B 阶段独立判据，未过不阻塞 C 阶段交接验证（USB/SSH 通道先行）。

## 6. ExitBootServices 时序设计

### 6.1 时序（stub 侧，固件侧义务在括号内）

```text
T0 loader StartImage 内核镜像，传入 LoadOptions(cmdline) + LoadFile2 initrd
T1 stub 读配置表：DT GUID 恰一份、无 ACPI RSDP（固件保证，§1）
T2 stub 全部分配：自有 DT 缓冲、initrd 落位、内存图缓冲（预留 slack）
T3 stub 写 /chosen：bootargs / linux,initrd-* / linux,uefi-*
T4 stub GetMemoryMap → map key K
T5 stub ExitBootServices(K)
     ├─ 成功 → T6（此后禁止任何 BootServices 调用）
     └─ EFI_INVALID_PARAMETER（key 过期）→ 回 T4 重取图+key，重试
        （重试次数有界；耗尽 = 停机报错，不强行进内核）
T6 内核 proper：按内存图回收 BootServices/Conventional；
   Reserved/ACPIReclaim/NVS/Runtime 存活；SetVirtualAddressMap
   由内核按 runtime 描述符处理（DT 副本不参与）
```

固件侧义务：

- DT 副本内容在 T1–T3 期间稳定；发布后固件不再修改（§3.1）。
- **EBS 通知回调中禁止分配内存**（经典 map-key 失效源）；厂商驱动回调行为`未知`——若探针发现 stub 反复重试仍失败，优先怀疑回调分配/退出 quiesce，而非放宽重试为无限。
- watchdog：loader/stub 阶段须确认 watchdog 状态（`未知`），避免交接中途复位被误判为 EBS 挂死；复位行为模型（SError 约 57 s）仅作观测参考。
- ResetSystem no-op 为已知问题（`已验证（第三方）`）：失败回滚靠人工长按/等待复位，设计不依赖固件复位接口。

### 6.2 已机检的时序规则（合成脚本）

- 步骤顺序 `read_config_tables → allocate → write_chosen → get_memory_map → exit_boot_services → kernel_proper` 不可乱序、不可缺步。
- 最后一次 `GetMemoryMap` 与 EBS 之间出现任何分配 = map key 失效，判不合格 trace。
- EBS 之后出现 BootServices 调用 = 不合格。
- map-key 模拟：每次分配使 key 失效；注入 1,1,0 次回调分配时 stub 第 3 次尝试成功；持续注入时重试预算（模型取 4）耗尽后 fail-closed，不进内核。

### 6.3 EBS 前后内存命运（与 §2.3 联动）

| 对象 | EBS 前类型 | EBS 后命运 | 依据 |
|---|---|---|---|
| FD 本体 `0xA7100000+0x300000` | BootServices | 内核回收 | 静态表 BsData（`源码依据`） |
| DXE Heap conventional 部分 | Conventional | 内核回收 | 同上 |
| DT 副本 | ACPIReclaim（首选）/Reserved | unflatten 后可回收 / 永久保留 | 设计决策（§3） |
| 原 FDT / XBL_DT | Reserved | 保留（防厂商驱动再访问） | 设计决策 |
| LoadFile2 initrd | loader/stub 分配 | 解包后释放 | stub 通用语义`理论兼容` |
| ABL initrd（若采用） | Reserved（页取整覆盖） | 解包后释放 | §4.2 |
| GOP fb | Reserved | simplefb 消费至 vendor 驱动接管 | §5.2 |
| Runtime 服务区 | Runtime + RUNTIME 属性 | SetVirtualAddressMap 后存活 | UEFI 通用语义 |

## 7. 失败模式总表（交接面）

承 DT 设计稿 §6，本文补 initrd/GOP/EBS/内存图四类；回滚一律复位回 HyperOS，不写分区、不切槽、不重锁。

| 失败模式 | 症状 | 定位手段 | 处置 |
|---|---|---|---|
| x0=0 / FDT 不在保留区 | SEC REJECT、无 DT 发布 | DEBUG 标记区分拒绝/未执行 | 查 BootShim/ABL，不放宽守卫 |
| FDT 被 RamManager/分配器踩踏 | DXE 二次校验失败或哈希不符 | SEC/DXE/配置表三处哈希 + 内存图 dump | 前移复制/补 SEC 保留声明 |
| DT 副本描述符类型错误或覆盖不全 | EBS 后 DT 被回收，随机崩溃 | 4c 内存图按 §2.3 机检规则核对 | 改分配类型，不依赖 stub 复制 |
| 描述符重叠 | 内存图自相矛盾 | 同上 | 定位 carve 来源，不进内核 |
| chosen 净化错误（initrd 未删/bootargs 污染） | 内核用错 initrd/cmdline | 4c chosen dump 与策略表逐行比对；initrd 内容标记 | 修策略表 + 合成用例补齐后重跑 |
| bootargs 走私（引号/空白） | 额外参数生效 | 白名单机检用例 | token 含空白整体丢弃（已固化） |
| LoadFile2 不可用（stub 配置缺失） | 无 initrd 或 stub 报错 | 主机侧离线核查目标内核 config；探针 stub 日志 | 换 UKI 变体或修内核配置；不回退 ABL 通道凑数 |
| ABL ramdisk 内容被替换 | initrd 标记不符 | 内容标记探针 | 维持 ABL 通道禁用 |
| 厂商驱动自发 ACPI 发布 | 双发布，内核可能切 ACPI 模式 | 4c 配置表枚举发现 RSDP | 定位并抑制；`acpi=off` 仅临时探针手段并记缺陷 |
| GOP 不存在/mode 不合格/不可见 | 无早期显示 | 4c 只读报告 mode 数值 | 不阻塞交接；USB/SSH 通道验证；不直写保留区 |
| EBS map-key 反复失效 | stub 重试耗尽 | stub 日志计数；怀疑 EBS 回调分配 | 查厂商驱动回调；不无限重试 |
| EBS 回调挂死/退出 quiesce 异常 | 卡在 EBS、超时复位 | 时间线 + 终端行为模型 | 记录 C 阶段缺陷；人工复位；不重试刷写 |
| watchdog 中途复位 | 交接中途回 fastboot/Android | 时间线与 watchdog 状态核对 | loader 阶段处理 watchdog 后再探 |
| 探针后不回 Android | USB 不枚举/面板异常 | 既有停止条件 | 立即停、上报；不切槽/不刷写/不进 EDL |

## 8. 分级验证计划（静态 → 探针）

| 级别 | 内容 | 证据等级上限 | 状态 |
|---|---|---|---|
| L0 主机逻辑 | 本文档 + 合成脚本 36 用例（内存图/chosen/bootargs/initrd/GOP/EBS 时序） | 逻辑自洽 | ✅ 本次完成（§9） |
| L1 主机静态 | 镜像验收脚本、FD 模块清单（DtPlatformDxe 在、无 FREEFORM DTB、guard 标记）、loader 配置审查、目标内核 stub config 离线核查 | `源码依据` | 部分（镜像验收已有；其余待批次 4a/4b） |
| L2 诊断探针（RAM-only） | 枚举配置表、dump DT 哈希/chosen、dump GetMemoryMap 并按 §2.3 机检、只读报告 GOP mode | onyx 实机（只读） | 未授权、未执行 |
| L3 最小交接（RAM-only） | loader + stub + LoadFile2 标记 initramfs，观察 EBS 与 shell ≥60 s | onyx 实机 | 未授权、未执行 |
| L4 系统交接 | NixOS stage-1/2、USB gadget/SSH、generation | onyx 实机 | 依赖 L3 + KMI 门禁 |

L0/L1 通过**不**构成上机理由；L2 是 DT 发布成立的最低证据，L3 是交接成立的最低证据，两者不可互相替代。

## 9. 合成测试记录（本次实际运行）

脚本：`scripts/test-handoff-synthetic.py`（纯标准库、无子进程/网络/设备调用；输入为围绕已知静态地址构造的合成描述符/chosen/GOP/trace）。

```bash
cd ~/workspace/onyx-linux
python3 -m py_compile scripts/test-handoff-synthetic.py   # exit=0
python3 scripts/test-handoff-synthetic.py                 # exit=0
```

结果：`self_test: PASS`，**36/36**（输出存 `artifacts/build-logs/handoff-synthetic-selftest.txt`）。用例分组：静态区算术 4（不重叠、FD 相邻、initrd 落 Kernel 区、initrd 与 FD/Heap 不重叠）；内存图 6（好图接受、DT 副本在 BootServices 拒绝、描述符重叠拒绝、initrd 在 Conventional 拒绝、DT 副本落 FD 内拒绝、EBS 回收模拟）；chosen/bootargs 8（initrd/种子删除、stdout-path 保留、白名单、原址不改、引号走私、不可解析 fail-closed、兜底、last-wins）；initrd 通道 7（含 end 对齐张力用例）；GOP 6；EBS 时序 5（好 trace、最终图后分配拒绝、EBS 后 BS 调用拒绝、map-key 重试成功、重试耗尽 fail-closed）。

开发中合成测试实际抓到的模型问题（已修复并固化为用例）：① 误以为栈落在 `UEFI_FD_Reserved` 内，算术核对后为相邻不重叠；② 合成好图的 heap 分段重叠 DT 副本；③ 记录 initrd end 非 512 对齐与守卫描述的张力（§2.2）；④ bootargs 引号值重组走私（§3.3）。这正是 L0 的价值：把设计错误拦在主机侧。

**证据边界重申**：36/36 只证明参考模型对合成输入行为符合本文设计；对 onyx 的 ABL 实际放置、RamManager 实际内存图、GOP 实际可见性、stub 实际配置**零证据**。

## 10. 配套：vendor 模块依赖图工具（KMI D4 缺口）

`scripts/vendor-deps.py`（UNVERIFIED、只读、标准库、默认拒绝、JSON 输出）：解析 `.ko` 的 `.modinfo`（name/vermagic/depends）、`__versions`（导入 CRC）、`.symtab` 未定义符号（导入）、`__ksymtab_strings`（权威导出表；缺失时回退 defined globals 并警告近似）、`__kcrctab_<sym>` 偏移配对导出 CRC（配对假设未在真实 .ko 上验证）。输出：模块间符号依赖图与边上符号清单、providers-first 加载序、Tarjan SCC 依赖环、缺失符号报告（区分内核 symvers 提供 vs 无人提供）、模块间/对内核 CRC 不符、重复 provider、vermagic 后缀分组与 policy 判定。

与 `kmi-check.py` 的分工：后者比「模块导入 CRC vs 候选内核 symvers」（需把 vendor 导出 symvers 并入 `--reference` 才不误报互引为缺失）；本工具直接从模块集内部求解互引，产出的缺失清单才是需要内核/外部提供的真缺失，加载序可供 initramfs 模块闭包设计参考（仍须与 `modules.dep`/`modules.load` 实测核对，yupei 经验表明 load 序非依赖序）。

合成自测（临时目录合成 ELF64 .ko，**非真实样本**）：

```bash
python3 -m py_compile scripts/vendor-deps.py        # exit=0
python3 scripts/vendor-deps.py --self-test          # exit=0，12/12
python3 scripts/vendor-deps.py                      # exit=2（默认拒绝）
python3 scripts/vendor-deps.py --input /tmp/nope.ko # exit=2
python3 scripts/kmi-check.py --self-test            # exit=0，10/10（回归）
```

12 用例：三模块链图+加载序、缺失符号报告、无 kernel symvers 时内核符号计缺失（演示必须供给参考）、模块间 CRC 不符、依赖环、vermagic 异常 warn/fail、重复 provider、重复模块名拒绝、畸形 .ko/缺失输入/空目录拒绝。

**真实样本状态（如实标注）**：onyx vendor `.ko` 样本**未落实**（KMI 计划 D2：自有设备只读导出需单独授权，或官方固件包离线提取需用户确认包与路径）；本次未下载任何固件。工具在真实样本上的解析正确性（尤其 `__kcrctab` 配对、`__ksymtab_strings` 形态、扩展 modversions）均为`未知`，样本到位后须先以少量模块与 `modinfo`/`nm` 等公开工具交叉核对再跑全集。

## 11. 未解清单与下一步

未解（按阻塞程度）：

1. RamManager 运行时内存图全表与 SEC 保留声明的实际效果（L2 探针；所有权核心）。
2. x0 FDT 实际地址/大小、与 XBL_DT 是否同一份、ABL initrd 内容保留与否（L2/内容标记探针）。
3. 0008 守卫 initrd end 对齐校验的真实语义 vs 记录值张力（主机侧回源码核对，L1 可解）。
4. 目标 GKI 内核 stub 配置（EFI_STUB/LoadFile2/cmdline 合并/DT 复制行为）（主机侧离线核查，L1 可解）。
5. Mu_Basecore 锁定版 DtPlatformDxe 偏好变量/写路径（批次 4a 审计，L1 可解；决定 stock vs 自备发布驱动）。
6. GOP 协议存在性/mode 数值/可见性、splash 交接条件（L2 只读报告；可见性 B 阶段）。
7. 厂商驱动 EBS 回调行为、watchdog 状态、uefivarstore 是否被写（L2/L3 观测）。
8. vendor `.ko` 真实样本与候选内核 symvers（KMI 第一门禁，与交接并行阻塞 L4）。

下一步主机侧（无需设备授权）：批次 4a 源码审计；目标内核 stub config 离线核查；把本文机检规则（§2.3/§3.3/§5.2/§6.2）同步进未来 C 实现的 host 单元测试清单；vendor-deps 待样本到位后交叉核对。L2/L3 探针须用户单独授权，本文不构成授权。

## 12. 修正回填（2026-12-24，GKI stub核查）

> 本节为事后追加修正，不改动上文任何一行；上文与本节冲突时以本节为准。依据：[../kernel/GKI_STUB_CONFIG.md](../kernel/GKI_STUB_CONFIG.md) §0、§3、§4、§5、§7（ACK `android15-6.6-2025-03` 精确基线源码文本核查）。证据边界：stub 行为与 defconfig 原文为 `源码依据`，推导 final `.config` 为该文 B 层（未实际跑 `olddefconfig`/构建），onyx 实机 config 为 C 层、仍 `未知`，不得以 B 层冒充实机已验证。

### 12.1 修正一：initrd 交接不经 `/chosen` 范围，残留范围优先于 LoadFile2

- **原文位置**：§1 交接表「EFI stub」行称 stub 向 `/chosen` 写入「cmdline/initrd 范围/`linux,uefi-*`」；§3.2 净化表称 `linux,initrd-start/end` 默认删除的理由是「LoadFile2 通道下 stub 自行写入；删除可防无 LoadFile2 时内核误用 ABL 范围」；§4.1 通道表称 LoadFile2 下「stub 写入 chosen 范围」；§6.1 时序 T3 称 stub 写 `/chosen` 的 `bootargs` / `linux,initrd-*` / `linux,uefi-*`。
- **修正后结论**：stub **不写** `/chosen/linux,initrd-start/end`（libstub `fdt.c` 无 initrd 处理）；LoadFile2（或回退的 cmdline `initrd=`）加载成功后，stub 把 `{base,size}` 装入 `LINUX_EFI_INITRD_MEDIA_GUID` 配置表，内核 proper 解析该表，且**仅当 `phys_initrd_size == 0` 时才采用**。而 `setup_arch()` 先 `setup_machine_fdt()`（读 chosen 的 `linux,initrd-start/end` 并置 `phys_initrd_start/size`），后 `efi_init()`——故固件 DT 中残留的 ABL `linux,initrd-*` 范围**优先于** LoadFile2，残留未删时 LoadFile2 initrd 会被内核静默忽略。因此 §3.2 的删除从卫生/防误用要求**升级为正确性要求**；ABL chosen 通道若将来启用，其范围天然优先于 LoadFile2，两通道不可同时供数。
- **证据等级**：`源码依据`（同 commit libstub `efi-stub.c`/`efi-stub-helper.c`/`fdt.c`、`drivers/firmware/efi/efi.c`、`arch/arm64/kernel/setup.c` 的调用顺序；LoadFile2 通道唯一 config 门 `BLK_DEV_INITRD=y` 为 B 层推导，经 `BOOT_CONFIG` select 成立；实机 C 层 `未知`）。
- **对探针/loader 判据的影响**：① 4c 探针 chosen dump 判据必须包含「`linux,initrd-start/end` 均不存在」，残留任一即判净化不合格、不得进内核，不得以「LoadFile2 已供数」放行；② 不得再以「stub 写回的 chosen initrd 范围」作为交接成功证据——成功证据改为 stub 日志 `Loaded initrd from LINUX_EFI_INITRD_MEDIA_GUID device path`（加载失败 stub 不阻止进内核，须查 `Failed to load initrd` 类日志，症状为无 initrd 启动）；③ loader/固件审查须保证 LoadFile2 与 ABL chosen 范围二选一、不同时供数。

### 12.2 修正二：loader cmdline 非空时整体覆盖固件 `bootargs`，为空才保留

- **原文位置**：§0 定版决策 3「loader 传入参数为主；固件预置 `bootargs` 只放白名单兜底」；§3.2 净化表 `bootargs` 行「白名单重写，只放兜底；loader cmdline 为主」；§3.3 白名单细则。原文未明言覆盖粒度，易误读为「loader 未覆盖的键由固件白名单逐键补位」。
- **修正后结论**：stub 从 LoadedImage LoadOptions 取 loader cmdline，`update_fdt()` **仅当 loader cmdline 非空时以其整体覆盖** `/chosen/bootargs`；loader cmdline 为空时，固件发布的 `bootargs` 原样保留。不存在逐键合并：loader 一旦给出任意非空 cmdline，固件白名单 `bootargs` 整体失效，关键参数（如 `console=`）必须由 loader 自包含给出，不能指望固件兜底补位；固件兜底只在 loader cmdline 为空（含 loader 配置丢失 cmdline）时才生效。
- **证据等级**：`源码依据`（同 commit libstub `efi-stub.c` `efi_handle_cmdline()` 与 `fdt.c` `update_fdt()`；实机 C 层 `未知`）。
- **对探针/loader 判据的影响**：① loader 条目静态审查新增判据「cmdline 非空且自包含」：非空但缺关键参数即判不合格，不得以「固件白名单里有」放行；② 探针判读 chosen `bootargs` 时须先区分 loader cmdline 空/非空两种情形——非空时 chosen 应恰为 loader 串、固件白名单不出现属预期，空时 chosen 应恰为固件白名单串；③ §3.3 白名单与兜底串设计不变，但其生效条件收窄为 loader cmdline 为空。

### 12.3 修正三：内建 `CONFIG_CMDLINE` + `CMDLINE_EXTEND`，loader 只能追加不能删除

- **原文位置**：§11 未解清单第 4 项把「目标 GKI 内核 stub 配置（EFI_STUB/LoadFile2/cmdline 合并/DT 复制行为）」列为待离线核查；§0 决策 3、§3.3 的 cmdline 设计未纳入内建 cmdline 这一段来源。
- **修正后结论**：内建 `CONFIG_CMDLINE="console=ttynull stack_depot_disable=on cgroup_disable=pressure kasan.stacktrace=off kvm-arm.mode=protected bootconfig ioremap_guard"`，且 `CONFIG_CMDLINE_EXTEND=y`（`CMDLINE_FORCE` 关）。内核 proper 在 EXTEND 下先放内建串、再以空格追加胜出的 bootargs，故 loader 参数**只能追加、不能删除内建项**（同名参数后值覆盖的逐项语义未逐项核，`未知`）。最终 cmdline 拼接公式：

  ```text
  最终 cmdline = CONFIG_CMDLINE（console=ttynull … bootconfig ioremap_guard）
               + " "
               + （loader cmdline 非空 ? loader cmdline : 固件 bootargs）
  ```

- **证据等级**：`源码依据`（defconfig 第 70–71 行原文 + 同 commit `drivers/of/fdt.c` `early_init_dt_scan_chosen()` 的 EXTEND 拼接；多 `console=` 并存时最后一个为首选 console 为通用语义、`理论兼容`，本机未验；实机内建串原文 C 层 `未知`）。
- **对探针/loader 判据的影响**：① loader 审查与探针判读须预期 `console=ttynull`、`bootconfig` 等内建项恒在最终 cmdline 前段，其出现不构成 loader 配置错误，loader 的 `console=` 等只能追加在后，早期日志实际去向须探针实测、不得假设；② 内建 `bootconfig` token 意味着 stage-1 设计须显式决定 bootconfig trailer 的有无（自备 trailer / 追加参数覆盖 / 接受警告），不得默认 Android 的 `androidboot.*` bootconfig 参数存在，trailer 缺失时的内核行为 `未知` 待核；③ 若 NixOS 侧与内建项冲突，只能走 config 层评估改 `CONFIG_CMDLINE` 的 KMI 影响，loader 侧无删除手段。
- **附带注记（initramfs 压缩）**：外部 initrd 解包格式 B 层仅 **gzip / LZ4 / ZSTD**（及未压缩 cpio），bzip2/LZMA/**XZ**/LZO 被 defconfig 显式关闭——NixOS stage-1 initramfs 打包禁止选 XZ，须显式改 gzip/zstd/lz4，loader/镜像静态验收应把压缩格式列为检查项。此为附带注记，不计为第四处修正。

### 12.4 附带强化注记：DT 通道 `dtb=` 恒被忽略（不计为第四处修正）

- **原文位置**：§1 交接表「loader」行与 §0 决策 1 已要求 loader 配置无 `devicetree`/`dtb=` 覆盖、DT 以 `EFI_DTB_TABLE_GUID` 单发布，理由为「配置误带 dtb 文件会静默替换运行时树」。
- **强化结论**：本基线 `CONFIG_EFI_ARMSTUB_DTB_LOADER` 被 defconfig 显式关闭（第 327 行），stub 对 cmdline 中的 `dtb=` 只打印 `Ignoring DTB from command line.` 并跳过加载，与 Secure Boot 状态无关——即 `dtb=` 在本基线**恒被忽略**，loader 带 dtb 文件不仅危险且无效；DT 唯一来源是固件配置表 `EFI_DTB_TABLE_GUID`（`DEVICE_TREE_GUID`），配置表无 DT 时 stub 生成空 DTB 继续启动、不报错停机。
- **证据等级**：`源码依据`（defconfig 第 327 行原文 + 同 commit libstub `fdt.c`；实机 C 层 `未知`）。
- **对探针/loader 判据的影响**：loader 静态审查继续禁止 `devicetree`/`dtb=` 项（防换内核基线后语义变化）；探针不得以「内核启动了」反推 DT 已发布，须以配置表枚举恰一份 DT GUID 与 stub 日志 `Using DTB from configuration table` 为判据，出现 `Generating empty DTB` 即判固件漏发布。
