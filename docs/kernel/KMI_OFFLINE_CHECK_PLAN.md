# ONYX-LINUX：KMI 离线 CRC 比对计划（主机侧准备）

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735，HyperOS 3 / Android 16，原厂内核 6.6.77，vendor 模块 vermagic 多为 6.6.57）
- 日期 / 上游访问日期：2026-12-24（Asia/Shanghai）
- 范围：云端/主机侧只读准备。**未接触设备、未 fastboot/adb、未刷写、未登录账号、未下载任何固件、未分享私人信息。** 本文只列原理、数据来源路径与门禁、判据；配套脚本为草案，未用真实模块验证。
- 前置结论（见 [KERNEL_REUSE_FEASIBILITY.md](KERNEL_REUSE_FEASIBILITY.md)）：推荐路线 (a′) = ACK `android15-6.6-2025-03` 精确基线 commit `8d05d8f2439f6a6659b324db458b27fb2f53bb50` 自建 GKI + 布局中性 fragment 补 systemd 缺项 + 原厂 vendor 模块；vermagic 6.6.57/6.6.77 是伪矛盾；**KMI 符号 CRC 全量比对是第一门禁**，在它通过前「驱动可用」结论不成立。
- 证据等级沿用既有约定：`已验证（本项目）` / `已验证（第三方）` / `源码依据` / `理论兼容` / `未知`。本文原理部分为`源码依据`，onyx 实际比对结果目前为`未知`（无输入数据）。

## 0. 一句话

离线比对 = 在主机上把「原厂 vendor 模块构建时记录的每个导入符号 CRC」（`.ko` 的 `__versions` 段）与「候选自建内核导出的每个符号 CRC」（构建产物 `Module.symvers`）逐符号对表。全部相等才允许进入下一门禁；任一不符或缺失即 FAIL 并定位原因（fragment / 工具链 / 基线），**严禁用改 CRC、改 vermagic、强制加载等手段绕过**——那只是把布局不一致从「拒载」变成「运行时崩溃」。

配套草案脚本：[`scripts/kmi-check.py`](../../scripts/kmi-check.py)（UNVERIFIED、只读、仅 Python 标准库、默认拒绝、JSON 输出、绝不调用设备工具）。

## 1. 原理

### 1.1 modversions 与符号 CRC

`CONFIG_MODVERSIONS=y`（onyx 出厂 config 已确认，`已验证（本项目）`）时，内核构建为每个导出符号生成一个 CRC，计算对象是该符号的完整原型（函数签名及其中涉及的结构体布局展开），由 `genksyms` 在编译期算出。它是「简单 ABI 一致性检查」：模块加载时，内核把模块记录的期望 CRC 与自身导出符号的 CRC 逐一比较，不符则拒载（`源码依据`：内核文档 Building External Modules §6 Module Versioning，https://docs.kernel.org/kbuild/modules.html ，访问 2026-12-24；6.6 版同节 https://docs.kernel.org/6.6/kbuild/modules.html ）。

推论（对本项目的含义）：

- CRC 对**布局敏感**：fragment 若改变任一导出结构体大小/字段偏移、内联辅助函数的展开、或相关 config 宏，就会改变一批符号 CRC——这正是比对能证伪「fragment 布局中性」的原因。
- CRC 对**语义不敏感**：函数体行为变化、驱动逻辑、DT 绑定、固件协议都不进 CRC（见 §6 局限）。

### 1.2 `.ko` 侧：`__versions` 段与 `.modinfo` vermagic

`.ko` 是 ELF relocatable 对象（`ET_REL`）。与比对相关的两段：

- **`__versions`**：`struct modversion_info` 数组，每条 64 字节（64 位）：`unsigned long crc`（8 字节，值实际为 32 位 CRC 零扩展）+ `char name[MODULE_NAME_LEN]`（56 字节，`MODULE_NAME_LEN = 64 - sizeof(unsigned long)`，NUL 结尾）。它记录**该模块导入的每个内核/其他模块符号在构建时所见的 CRC**（`源码依据`：`include/linux/module.h` 中 `modversion_info` 定义，公开源码镜像核对，访问 2026-12-24；段布局亦见 https://fileformats.org/code/program/ko/sections/ ，访问 2026-12-24）。
- **`.modinfo`**：NUL 分隔的 `key=value` 串，其中 `vermagic=<release> <flags...>`，如 onyx vendor 模块的 `6.6.57-android15-8-4k SMP preempt mod_unload modversions aarch64`（`已验证（本项目）`，交接资料）。

**vermagic 的判定规则**：在 `CONFIG_MODVERSIONS=y` 下，模块加载的 vermagic 比对跳过 release 版本串、只比对标志后缀（`SMP preempt mod_unload modversions aarch64` 等）；逐符号兼容性改由 CRC 把关。这是 GKI/KMI 的设计本意——KMI 在同一 LTS+Android 世代（`android15-6.6`）内冻结，vendor 模块与 GKI 内核可独立更新（`源码依据`：AOSP https://source.android.com/docs/core/architecture/kernel/stable-kmi ，访问 2026-12-24；前置报告 §2.2）。故：

- release 不同（6.6.57 vs 6.6.77）**本身不构成 FAIL**，只记录；
- 后缀不同（缺 `preempt`/`mod_unload`/`modversions`、架构串不同等）是真不兼容，正式门禁应 FAIL（脚本 `--vermagic-policy fail`；草案默认 `warn` 仅为便于探索，见 §4）。

注：更新的内核有 `CONFIG_EXTENDED_MODVERSIONS`（`__version_ext_crcs`/`__version_ext_names`，长符号名用）。onyx 6.6 世代是否启用`未知`；草案脚本只解析经典 `__versions`，若真实模块带扩展段且符号不在 `__versions` 中，比对会以「缺失」形式暴露，届时再扩展解析器——不得静默忽略。

### 1.3 内核侧：`Module.symvers`

完整内核构建在构建目录生成 `Module.symvers`，列出 vmlinux 与全部已编译模块的导出符号及 CRC，格式为制表符分隔：

```
<CRC>	<Symbol>	<Module>	<Export Type>	[<Namespace>]
0xe1cc2a05	usb_stor_suspend	drivers/usb/storage/usb-storage	EXPORT_SYMBOL_GPL	USB_STORAGE
```

无 `CONFIG_MODVERSIONS` 时 CRC 列为 `0x00000000`（`源码依据`：同上内核文档 §6.1，访问 2026-12-24）。因此比对前必须先确认候选内核确实以 `CONFIG_MODVERSIONS=y` 构建、且 CRC 列非全零；脚本对 CRC=0 的必需符号发警告。

### 1.4 GKI/KMI 背景（为什么「同世代」还不够）

AOSP 对稳定 KMI 的约束包括：单一 `gki_defconfig`、KMI 仅在同 LTS+Android 世代内稳定（如 `android15-6.6`）、必须用该分支指定的 Clang 工具链、只有符号清单（`android/abi_gki_aarch64*`）内的符号被监控为 KMI 符号、分支冻结后变更不得破坏 KMI（`源码依据`：AOSP stable-kmi 文档，访问 2026-12-24）。对 (a′) 的含义：

- 基线必须钉在原厂对应的精确 commit（已定位，见文首），不能用「同为 6.6 的较新 ACK」代替——世代内仍有 KMI 变更窗口与符号增删；
- 工具链版本、`CFI_CLANG`/`LTO`/`SCS` 等构建设置须与 `build.config.constants` 及出厂一致，否则 CRC/CFI type-id 漂移无法归因；
- fragment 是在 `gki_defconfig` 之外的偏离，**每一项都默认有罪**，靠比对逐项洗清（§5）。

## 2. 输入数据：来源选项、合法性与可得性

本阶段**不下载不明固件、不碰设备**。下表只列路径与门禁；任一路径实际执行前须用户知悉，涉及设备的须单独授权。

| # | 数据 | 来源选项 | 合法性/可得性 | 本阶段状态 |
|---|---|---|---|---|
| D1 | 候选内核 `Module.symvers` | 主机侧自建：ACK `android15-6.6-2025-03` @ `8d05d8f2…` + fragment，指定工具链构建 | 公开源码（GPL-2.0），免费可得；构建环境缺口见 BUILD_ENV_AUDIT | 待构建（主机侧可自主推进） |
| D2 | 原厂 vendor `.ko` 全集（`__versions` 来源） | (i) 用户日后从**自有设备**只读导出（需单独授权，见下）；(ii) 小米**官方渠道**发布的对应版本完整固件包离线解包提取 `vendor_dlkm`/`system_dlkm`/`vendor_boot` ramdisk | (i) 自有设备自有副本的本地分析，常规可接受；只读导出、不改设备状态是前提。(ii) 官方包供设备所有者恢复/升级用途；本地提取分析与再分发是两回事——**提取出的专有模块不得再分发/上传**，只在本机比对，报告只记哈希与符号名/CRC 统计 | **卡点：两者都未落实**。本阶段不下载来历不明固件、不碰设备 |
| D3 | 140 个未匹配已加载模块的来源 | 同 D2：须覆盖 `vendor_boot` 第一阶段 ramdisk 等全部来源；或未来只读采集 `modules.load`/`modules.dep` 全文 | 同 D2 | 未落实；样本不全则本门不通过（前置报告 §6.2） |
| D4 | vendor 模块间互引的导出表 | 从 D2 的 `.ko` 导出段（`__ksymtab`/`__kcrctab`）离线生成 vendor-modules symvers，或用构建侧等价清单 | 同 D2（本地分析） | 草案脚本未实现导出段解析；先以多份 `--reference` 并集接口预留（§3.3） |
| D5 | KMI 符号清单 / protected 导出表 | ACK 树内 `android/abi_gki_aarch64*`、`abi_gki_protected_exports_aarch64` 等随 D1 源码取得 | 公开 | 随 D1 |
| D6 | 出厂 config 全量（核对 MODVERSIONS/CFI/EFI 等） | 未来只读采集 `/proc/config.gz`，或官方包内 boot 镜像离线解析 | 需授权/同 D2 | 未落实（前置报告 §6.3） |

门禁（数据侧，全部满足才跑正式比对）：

1. **版本对应**：D2 固件/导出必须与本机当前世代对应（HyperOS 3 / Android 16、内核 6.6.77 世代、机型 `onyx`、区域版本一致）；版本错位样本的 CRC 结论无效。记录来源、版本串、文件哈希清单（SHA-256）入报告。
2. **完整性**：模块集须覆盖 vendor_dlkm 394 + system_dlkm 96 + 140 未匹配来源定位后的全集（数字为交接资料`已验证（本项目）`）；缺任一来源，结论只能标「部分样本」，不得称全量 PASS。
3. **只读与不扩散**：提取/导出只读进行；专有二进制只存本机工作区、不上传、不进公开仓库；对外报告只含哈希、计数、符号名与 CRC（符号名/CRC 本身即比对对象，非私人信息）。
4. **不运行来历不明代码**：解包工具只用公开可审计的格式解析（自写或知名开源工具且核对来源）；绝不执行固件包内任何二进制/脚本。

## 3. 比对流程

### 3.1 步骤

1. **固定基线**：记录 ACK commit、`gki_defconfig`、fragment 内容、工具链版本、构建命令与产物哈希；构建候选内核，取得 `Module.symvers`（D1）。先做无 fragment 的纯基线构建并比对，作为对照组——纯基线若已 mismatch，问题在基线/工具链，不在 fragment。
2. **准备必需集**：对 D2 全集每个 `.ko` 解析 `__versions`（符号→期望 CRC）与 vermagic；同一符号在不同模块出现时 CRC 必须一致，不一致即样本/世代混杂，停下查来源。必需集 = 全部模块导入符号的并集，并保留每符号的来源模块清单（定位影响面）。
3. **准备参考集**：参考 = 候选内核 `Module.symvers` ∪ vendor 模块自身导出表（D4）∪（如纳入）system_dlkm GKI 模块导出。**这一步不可省**：vendor 模块大量互引（如显示/音频/充电子系统内部符号），只拿内核 symvers 比对会把互引误报为「缺失」。草案脚本以可重复 `--reference` 合并多份 symvers，冲突 CRC 直接拒绝。
4. **运行比对**：`kmi-check.py --reference <候选> --reference <vendor导出> --input <模块目录...> --expect-vermagic-suffix "SMP preempt mod_unload modversions aarch64" --vermagic-policy fail`，JSON 报告存档（含输入哈希清单）。
5. **分级处置**：按 §4 判据；FAIL 时先归因（fragment 逐项二分、工具链、基线 commit、样本世代），修复后从步骤 1 重跑，不做局部豁免清单（豁免 = 把未知布局风险带进运行时；如确需豁免，须逐符号写明理由并经用户确认，且该模块默认不加载）。
6. **与 protected 符号门合并**：另核对原厂模块引用的符号是否落在 unprotected 集内、system_dlkm 模块在自建签名下的身份降级影响（前置报告 §2.3/§6.2）。CRC 比对本身不查这一层，报告须分开记述、不得合并成一句 PASS。

### 3.2 脚本接口（草案）

```
kmi-check.py --reference Module.symvers [--reference vendor.symvers]
             --input <x.ko | baseline.symvers | 目录> [--input ...]
             [--expect-vermagic-suffix "..."] [--vermagic-policy warn|fail]
             [--strict-extra]
kmi-check.py --self-test
```

- 输入 (a) 文本 `Module.symvers`（CRC、符号、模块、导出类型、可选 namespace）作基线必需集；(b) `.ko` 文件或目录（递归 `*.ko`）解析 ELF64 小端节头 → `__versions` 条目 + `.modinfo` vermagic。非 ELF64/非小端/非 `ET_REL`/非 aarch64、无 `__versions`、无 vermagic、格式不明、文件缺失、重复符号 CRC 冲突 → 默认拒绝，退出码 2。
- 输出 JSON：`verdict`、`counts`（required/reference/matched/crc_mismatch/missing/extra_in_reference/modules_checked）、`matched`、`crc_mismatch` 与 `missing` 明细（含期望/参考 CRC 与来源模块）、`extra_in_reference`、`vermagic` 逐模块报告、`warnings`。
- 退出码：0=PASS，1=FAIL（CRC 不符/缺失/vermagic policy=fail 时后缀不符/strict-extra 时有额外符号），2=用法/输入/格式错误。
- 只读、仅标准库、无子进程、无网络、绝不调用 fastboot/adb 或任何设备工具。

### 3.3 已知草案局限（实现层）

- 未解析 `.ko` 导出段（`__ksymtab`/`__kcrctab`），D4 的 vendor 导出 symvers 需另行生成后以 `--reference` 并入；在 D4 落实前，真实样本的 `missing` 计数必然虚高，只能作 triage、不能作 FAIL 终判——报告必须注明。
- 未解析 `__version_ext_*` 扩展 modversions（见 §1.2）；未解析模块签名尾部、未定义符号表与 `__versions` 的交叉核对（理论上导入符号应与未定义符号对应，可作样本完整性旁证，后续补）。
- 符号名长度受 `__versions` 56 字节字段限制，长名符号在经典格式下本就截断/缺席，属格式固有盲区。

## 4. PASS / FAIL 判据与分级

| 情形 | 分级 | 理由与处置 |
|---|---|---|
| 必需符号全部 matched（CRC 全等）、无 missing、vermagic 后缀全等 | **PASS**（本门） | 仅表示 CRC 层兼容；仍须过 protected/签名、依赖闭包、DT/firmware 等后续门（§6） |
| 任一 CRC mismatch | **FAIL** | 布局/原型已变，该模块在候选内核上会被拒载或（若强行）崩溃。定位 fragment 项/工具链/基线；不许改 CRC 绕过 |
| 必需符号 missing（参考集含 D4 后仍缺） | **FAIL** | 候选内核未导出或被 `TRIM_UNUSED_KSYMS` 裁剪；查 whitelist/导出配置。D4 未落实前的 missing 只作 triage（§3.3） |
| 参考集多出符号（extra / 新增导出） | **INFO**（默认不 FAIL） | 内核导出面远大于任一模块集的导入面；fragment 新增功能（如 `AUTOFS_FS=m`）带来新导出是预期内的加性变化。逐项扫读确认无「同名符号被 fragment 换掉实现」的可疑项。symvers-vs-symvers 审计时可用 `--strict-extra` 升为 FAIL |
| 同一符号在不同模块期望 CRC 不一致 | **FAIL（样本问题）** | 样本世代混杂或来源错误，先修数据（§2 门禁 1/2），不进入内核归因 |
| vermagic release 不同、后缀相同 | **INFO** | GKI 伪矛盾（6.6.57 vs 6.6.77），记录即可 |
| vermagic 后缀不同 | **FAIL**（正式门禁 `--vermagic-policy fail`；探索期 warn） | SMP/preempt/mod_unload/modversions/架构任一不同都是真 ABI 差异 |
| CRC=0 的必需/参考符号 | **WARN → 查构建** | 提示某侧构建未开 `CONFIG_MODVERSIONS`，比对失去意义，须重建后再比 |
| 输入缺失/格式不明/样本不全 | **拒绝判定（exit 2 / 结论标「部分样本」）** | 默认拒绝；不完整样本的 PASS 不得冒充全量 PASS |

必需集分层（与前置报告 §6.2 一致）：正式 PASS 至少覆盖**必需模块集**（第一阶段 UFS/clk/regulator/pinctrl/USB + 显示/触控/网络），且报告须同时给出全集结果；全集里非必需模块的 mismatch 可记录为「该模块禁用」处置，但不得静默忽略——禁用清单要与 initramfs 模块闭包一致。

## 5. 与布局中性 fragment 的关系

fragment 草案（前置报告 §2.4/§6.1）：`DEVTMPFS=y`、`FHANDLE=y`（systemd 硬性）、`AUTOFS_FS=m`、`CRYPTO_USER_API_HASH/SKCIPHER=m`；明确**不**启用 `USER_NS`/`PID_NS`/`NF_TABLES`/`VT`/`SYSVIPC`（yupei 同 SoC 经验表明其改变内联辅助/布局、破 CRC，`已验证（第三方）`，onyx 上仍须自证）。

比对在 fragment 迭代中的用法：

1. **对照组先行**：纯 ACK 基线（无 fragment）比对结果作为零点。零点不 PASS，则 fragment 无从谈起，先修基线/工具链。
2. **逐项二分**：fragment 每加一项（或每组）重建并重跑比对；mismatch 集合的变化即该项的布局影响面。目标是找到「补齐 systemd 缺项且 mismatch=0」的最小集合；某项若破 CRC，先找等价替代（如 `=m` 而非 `=y`、或 userspace 绕法），实在不行则记录为功能降级（如无 VT 的 seatd 绕法），不硬闯。
3. **yupei 结论不自动转移**：其「布局中性」是在 Pad 8 模块集上证的；onyx 外围与模块集不同（面板/触摸/音频/充电拓扑），每项须在 onyx 样本上重新证伪——这正是本计划存在的原因。
4. **工具链是隐藏变量**：fragment 不变、工具链版本漂移也可能改 CRC（genksyms 展开与内联决策）。构建环境钉版并记录，否则二分结论不可复现。

## 6. 局限：CRC 等 ≠ 功能可用

- **语义与行为**：CRC 只覆盖原型与布局展开。候选内核若改了某导出函数的行为、锁语义、错误码，CRC 不变、模块照样加载、运行时才出问题。(a′) 不改 ACK 源码行为是前提，fragment 只动 config。
- **内联与宏**：模块内已展开的内联函数/宏来自构建时头文件；CRC 通过 genksyms 对相关结构体的展开间接覆盖一部分，但不是完备证明。
- **CFI**：`CONFIG_CFI_CLANG=y` 下间接调用还要过 CFI type-id 检查，CRC 全等不保证 CFI 全等；工具链/CFI 设置一致性是独立要求，必要时另做 type-id 抽查。
- **签名与 protected 符号**：`MODULE_SIG_PROTECT` 机制下未签名 vendor 模块只能解析 unprotected 符号集；自建签名使 system_dlkm 模块身份降级。CRC 层看不见这一层（§3.1 步骤 6 单独核对）。
- **依赖闭包与加载序**：CRC 全等不保证 `modules.dep` 闭包完整、加载顺序正确（yupei 实证 `modules.load` 非依赖序、UFS probe 依赖闭包序，`已验证（第三方）`）。
- **DT / firmware / userspace 闭源件**：模块 probe 还取决于运行时 FDT compatible 与属性、firmware 文件与校准数据、THP/AudioReach 等用户态件——全部在本门之外（前置报告 §2.5）。
- **样本盲区**：140 个未匹配模块来源未明前，任何 PASS 都只是已采样部分的 PASS；`__versions` 长符号名盲区与扩展 modversions 未解析（§3.3）同理。
- **结论边界**：本门 PASS 的准确表述是「在样本集 S 上，候选内核 C 与原厂模块的符号 CRC 全等、vermagic 后缀一致」；不得表述为「驱动可用」「可上机」。上机仍须 UEFI 门禁与用户单独授权（RAM-only 探针）。

## 7. 来源（URL + 访问日期 2026-12-24）

- 内核文档 Building External Modules（Module Versioning / Module.symvers 格式）：https://docs.kernel.org/kbuild/modules.html ；6.6 版：https://docs.kernel.org/6.6/kbuild/modules.html
- AOSP Maintain a stable kernel module interface（KMI 约束）：https://source.android.com/docs/core/architecture/kernel/stable-kmi
- `.ko` 段布局（`__versions`/`.modinfo`，二手整理，与源码定义交叉）：https://fileformats.org/code/program/ko/sections/
- 本项目前置报告：[KERNEL_REUSE_FEASIBILITY.md](KERNEL_REUSE_FEASIBILITY.md)（ACK 基线 commit、vermagic 伪矛盾、fragment、140 模块缺口、protected 符号门）；[RESEARCH_INDEX.md](../../RESEARCH_INDEX.md)

## 附录 A：合成数据自测记录（2026-12-24，主机侧）

脚本 `--self-test` 在临时目录生成合成 `Module.symvers` 与合成 ELF64 小端 `.ko`（自写最小 ELF：`__versions` + `.modinfo` + `.shstrtab`），跑以下用例。**这是合成数据自测，不是真机/真实模块验证。**

命令：

```
cd ~/workspace/onyx-linux
python3 -m py_compile scripts/kmi-check.py
python3 scripts/kmi-check.py --self-test        # exit=0
python3 scripts/kmi-check.py                    # 无参数，exit=2（默认拒绝）
python3 scripts/kmi-check.py --reference /tmp/nonexistent.symvers \
    --input /tmp/nonexistent.ko                 # 输入缺失，exit=2
```

结果：`self_test: PASS`，10/10 用例符合预期：

| 用例 | 预期 | 结果 |
|---|---|---|
| `full_match_pass` | 全匹配 PASS（release 6.6.57、后缀一致；extra=1 只报告不 FAIL） | PASS（matched=3, extra_in_reference=1） |
| `crc_tamper_fail` | 篡改 `_printk` CRC → FAIL 并点名 | FAIL（mismatch=[_printk]） |
| `missing_symbol_fail` | 必需符号不在参考集 → FAIL 并点名 | FAIL（missing=[no_such_export]） |
| `vermagic_mismatch_warns` | 后缀不符 → 警告（默认 policy） | PASS+警告（suffix_status=mismatch） |
| `vermagic_mismatch_fails_under_policy_fail` | 后缀不符 + policy=fail → FAIL | FAIL |
| `symvers_vs_symvers_pass` | 基线 symvers vs 参考 → PASS，extra 报告 | PASS（extra=1） |
| `strict_extra_fail` | `--strict-extra` 时 extra → FAIL | FAIL |
| `missing_input_rejected` | 输入缺失 → 拒绝（CLI exit 2） | InputError |
| `malformed_ko_rejected` | 非 ELF `.ko` → 拒绝 | InputError |
| `malformed_symvers_rejected` | 格式不明 symvers → 拒绝 | InputError |

另核对：脚本无 `subprocess`/网络调用（grep 仅命中文件头注释中的 fastboot/adb 字样），仅用标准库（argparse/json/re/struct/sys/tempfile/pathlib）。

## 附录 B：当前卡点清单

1. **D2 原厂模块样本未落实**（最大卡点）：需用户日后二选一——授权只读导出自有设备模块，或提供/确认小米官方渠道对应版本完整固件包以便离线提取。本阶段不下载不明固件、不碰设备。
2. **D1 候选内核未构建**：ACK 基线 + 工具链 + fragment 的主机侧构建待推进（构建环境缺口见 BUILD_ENV_AUDIT）；无 `Module.symvers` 则无参考集。
3. **D4 vendor 导出表生成未实现**：脚本已预留多 `--reference` 并集接口，导出段解析待真实样本到位后以样本校验再写，避免凭格式猜测。
4. **140 模块来源未明**：完整性门禁（§2）未满足前，结论上限为「部分样本」。
