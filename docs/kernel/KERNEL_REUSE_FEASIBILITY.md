# ONYX-LINUX 预研：内核与 vendor 复用路径

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735 / `tuna` / `sun` 平台，Adreno 825，16 GB RAM，HyperOS 3 / Android 16）
- 日期 / 上游访问日期：2026-12-24（Asia/Shanghai）
- 范围：云端只读研究。**未接触设备，未执行 fastboot/adb，未刷写、未写任何分区，未运行来历不明代码**；仅 `git ls-remote`、GitHub API/MCP 只读、网页搜索与文本核对。文中构建/验证清单均为未来主机侧计划，本报告未执行构建、未做设备测试，不包含可直接刷写的产物。
- 证据等级：`已验证（本项目）`（交接资料只读采集）/ `已验证（第三方）`（公开项目在真机上的记录，本项目未复现）/ `源码依据` / `理论兼容` / `未知`。理论兼容不写成可用。
- 交接资料：`~/workspace/user/files/ONYX_LINUX_PACKAGE.md`（内核/config/模块/multiboot 相关节，尤 COMPATIBILITY_MATRIX §2.1、HARDWARE_INVENTORY §7.2、MULTIBOOT §1.1）；UEFI 结论见 `../boot-chain/UEFI_FEASIBILITY_PHASE1.md`（有条件 GO 主机侧、NO-GO 直接上机；DT/ACPI 发布缺失、FDT/initrd 所有权未解；R-001：Bootloader 已解锁为用户确认，`ro.boot.*`/AVB 属性可被 KSU/SUSFS 伪装）。

## 0. 结论先行

**推荐顺序：(a′) ACK 精确基线自建 GKI + 布局中性 config fragment + 原厂 vendor 模块 ＞ (b) 厂商 BSP/社区树作参考与 vendor config 来源 ＞ (c) 主线内核（长期）。纯 (a)「原厂二进制内核原样跑 NixOS」只适合最小 initramfs 探针，不适合作为 NixOS 内核。**

理由一句话：同 SoC 的 Xiaomi Pad 8（`yupei`）已由第三方实证这条混合路线可跑 systemd userspace（见 §2.4），且 onyx 原厂内核的 ACK 基线 commit 已可精确定位（§2.1）；而纯原厂内核缺 systemd 硬性要求的 `DEVTMPFS`/`FHANDLE`（`已验证（本项目）`），厂商 BSP 源码则停留在 Android 15 世代且不完整（§3），主线对 SM8735 零支持（§4）。

**最大障碍**：不是 vermagic 版本号（那是伪矛盾，§2.2），而是**自建内核与原厂 vendor 模块之间的 KMI 符号 CRC 全量匹配尚未在 onyx 上验证**——605 个已加载模块中 140 个来源未匹配可见清单（`已验证（本项目）`），在拿到全部 `.ko` 的 `__versions` 并与候选内核 `Module.symvers` 逐符号比对之前，任何「驱动可用」结论都不成立；UEFI 侧 DT 发布/FDT 所有权未解是与之并列的第二道门（Phase 1 结论）。

| 路线 | 源码可得性 | 工作量（主机侧，估） | 主要风险 | 与 UEFI 衔接 |
|---|---|---|---|---|
| (a) 原厂 6.6.77 GKI 二进制 + vendor_dlkm | 二进制在设备/官方 ROM 内；对应 ACK 源码可定位（§2.1） | 低（打包 initramfs） | systemd 硬要求缺失；KSU/SUSFS 补丁不可审计；不可复现 | EFI stub 大概率在（`源码依据`，待 config 实证）；须透传运行时 FDT |
| (a′) ACK 精确 commit 自建 + fragment + 原厂模块 | ACK 公开；fragment 有 yupei 先例 | 中（工具链/KMI 校验/打包） | fragment 改动布局即破 CRC；工具链/CFI 一致性 | 同上，且可控 cmdline/initrd/EFI 选项 |
| (b) 厂商 BSP 源码自建 | MiCode `onyx-v-oss`（6.6.56，Android 15 世代）；无 `onyx-w-oss`；社区树 6.6.143/144 | 中高（补齐缺失树/外部模块） | 源码不完整（hwid/mca/KGSL/DT 外置）；与出厂二进制不对应（GPL issue 未决） | 同 GKI 路线；DT 仍为 downstream 格式 |
| (c) 主线 + DT | 主线无 SM8735；SM8750/SM8650 可作模板 | 高（SoC 级 bring-up，月级） | clk/pinctrl/DT/显示/GPU/WLAN 全需新建或适配 | EFI stub/DT 均为标准路径，但无板级 DT 可传 |

## 1. 已知基线（交接资料，`已验证（本项目）`，除非另注）

- `/proc/version`：`6.6.77-android15-8-g8d05d8f2439f6-ab10018436-4k`；`uname` 被 SUSFS 伪装（`CONFIG_KSU=y`、`CONFIG_KSU_SUSFS=y`、`SPOOF_UNAME=y`、`SPOOF_CMDLINE_OR_BOOTCONFIG=y`），故版本/启动参数证据须以 `/proc/version`、`/proc/config.gz`、FDT `chosen/bootargs` 交叉为准，真实 KMI 标 `未知` 待 Phase 4 交叉验证（R-002/R-013）。
- 模块：605 已加载；`/vendor_dlkm/lib/modules` 394 个 `.ko`、`/system_dlkm/lib/modules` 96 个 `.ko`；**140 个已加载模块未匹配可见清单**（来源 `未知`，疑 vendor_boot ramdisk 第一阶段模块等，R-005）；`bluetooth` 未在可见目录找到。
- vendor 模块 vermagic 多为 `6.6.57-android15-8-4k` / `6.6.57-android15-8-gec8b9cedb7ab-4k`（`nt38771_touch` 为 `6.6.57-4k-gec8b9cedb7ab`），均带 `SMP preempt mod_unload modversions aarch64` 后缀。
- 模块机制：`CONFIG_MODVERSIONS=y`、`CONFIG_MODULE_SCMVERSION=y`、`CONFIG_MODULE_SIG=y`、`CONFIG_MODULE_SIG_PROTECT=y`、`CONFIG_MODULE_SIG_FORCE` 未启用、`CONFIG_TRIM_UNUSED_KSYMS=y`、`CONFIG_CFI_CLANG=y`；实际签名链 `未知`。
- 配置摘录：`EXT4_FS=y`、`RD_LZ4=y`、`DM_VERITY=y`、`BLK_DEV_INITRD=y`、`TMPFS_XATTR=y`、`TMPFS_POSIX_ACL=y`、`TUN/VETH/VSOCKETS=y`、`USB_DWC3/GADGET/CONFIGFS/TYPEC=y`、`INITRAMFS_SOURCE=""`、`CMDLINE_EXTEND=y`（`CMDLINE_FORCE` 未设）；`DEVTMPFS`、`FHANDLE`、`AUTOFS_FS`、`CRYPTO_USER_API_HASH/SKCIPHER`、`USER_NS`、`PID_NS`、`NF_TABLES`、`VT` 均未启用；`DRM_MSM` 未启用（显示/GPU 由 vendor 模块 `msm_drm`/`msm_kgsl` 提供）。
- FDT `/chosen` 有 `linux,initrd-start/end`（约 29.12 MiB 区域，来源分区 `未知`）；运行时 FDT 约 846,401 B（Phase 1 引交接资料）。
- 既有决策：ADR-0005 已定 vendor GKI + vendor modules 优先（交接资料兼容矩阵 #37）；本报告为其提供证据复核与细化，不推翻。

## 2. 路线 (a)：复用原厂 GKI + vendor_dlkm 跑 NixOS userspace

### 2.1 原厂内核的源码对应物：ACK 精确 commit 已定位（`源码依据`）

`git ls-remote https://android.googlesource.com/kernel/common`（2026-12-24）显示：`/proc/version` 中的 `g8d05d8f2439f6` 对应完整 commit `8d05d8f2439f6a6659b324db458b27fb2f53bb50`，为 `refs/heads/deprecated/android15-6.6-2025-03` 的 HEAD（亦见于 `refs/changes/04/4010504/1`）。即原厂内核基线是 Google ACK `android15-6.6` 分支 2025-03 世代（KMI generation 8，与版本串 `android15-8` 一致），而非小米自建内核——与 yupei 的发现同构：「设备跑的是 Google 的 GKI，不是 Xiaomi 构建」（`已验证（第三方）`，`KoryoSony/arch-xiaomi-pad8` `docs/PORTING.md`，master `623f98275210b5e65109da1f2cb65686551eaf56`）。

但注意：**当前运行内核 ≠ 纯 ACK**。它含 KSU/SUSFS（`已验证（本项目）` config），即已被第三方补丁过的 GKI；补丁范围除 config 可见项外 `未知`。因此「复用原厂二进制」等于把不可审计的 root/隐藏补丁带进 NixOS 的 PID 1 信任根——功能上可能跑，安全与可复现性上不可接受为正式路线。这正是 (a′) 从 ACK 精确 commit 无 KSU 重建的动机：基线可定位、补丁可控、CRC 可校验。

### 2.2 vermagic 6.6.57 vs 内核 6.6.77：伪矛盾，真门槛是 CRC

- 在 `CONFIG_MODVERSIONS=y` 下，内核模块加载的 vermagic 比对跳过 release 版本串、只比对标志后缀（`SMP preempt mod_unload modversions aarch64` 等）；版本兼容性改由逐符号 CRC（`__versions`）把关。这是 GKI/KMI 的设计本意：KMI 在同一 LTS+Android 世代内冻结（`android15-6.6`），vendor 模块与 GKI 内核可独立更新（AOSP 文档 `源码依据`：https://source.android.com/docs/core/architecture/kernel/stable-kmi ，访问 2026-12-24）。
- 实证旁证：yupei 出厂内核 6.6.118、vendor 模块构建于 6.6.57，852 个模块全部通过其 `check-kmi.py` CRC 比对并在真机加载（`已验证（第三方）`，同上 PORTING.md；其 `config.sh` 注明按 `-g<sha>` 找 ACK tag、从该 tag 构建可得与预编译 vendor 模块相同的符号 CRC）。
- 对 onyx 的推论只能到`理论兼容`：6.6.57 模块在 6.6.77 内核上**已经在 Android 下加载运行**（605 已加载，`已验证（本项目）`），所以「原厂内核 + 原厂模块」这一组合本身的 CRC 兼容性已被 Android 运行事实证明；**未证明**的是「自建内核（哪怕同 commit + fragment）+ 原厂模块」——fragment 或工具链差异只要改变任一导出结构体布局/内联辅助，CRC 即变、模块拒载。这必须靠 §6 的全量 CRC 比对在主机侧先行证伪/证实，不能靠版本号推理。
- 140 个未匹配模块是 CRC 清单的完整性缺口：在其来源（vendor_boot ramdisk / 第一阶段模块 / 其他 dlkm）查清前，KMI 基线不完整，UFS/时钟/regulator 等第一阶段驱动可能恰在其中（yupei 经验：`modules.load` 非依赖序、须按 `modules.dep` 闭包加载，否则 UFS 不 probe，`已验证（第三方）`）。

### 2.3 模块签名与强制：不构成复用障碍，但有符号可见性门

- `MODULE_SIG_FORCE` 未启用 + `MODULE_SIG_PROTECT=y` 是 Android 特有机制：未签名模块**不被拒绝**，但被标记为 vendor 模块，只能解析「其他未签名模块的导出 + unprotected 符号」，且不得导出与 GKI 模块同名的符号（`源码依据`：ACK `kernel/module/` 机制，及第三方对 android15-6.6 的源码分析；onyx 实际签名链 `未知`，交接资料）。
- 对 NixOS 路线的含义：原厂 vendor 模块在自建内核下仍按 vendor 身份加载，不需要小米签名私钥；自建内核的签名密钥不同只会使原厂 GKI 模块（system_dlkm）从「已签名」降为「未签名/vendor」身份，可能触发 protected 符号解析失败——这是 (a′) 的具体风险点，须在 CRC 比对时一并核对 protected/unprotected 符号表（`android/abi_gki_protected_exports_aarch64` 等，MiCode 树中存在 `android/abi_gki_aarch64*`，`源码依据`）。
- `TRIM_UNUSED_KSYMS=y`（出厂内核）意味着非 KMI 符号可能被裁剪；自建时若关闭裁剪，导出面变大不破 CRC，但与出厂行为不一致；若开启，须保证 whitelist 覆盖全部 vendor 模块所需符号。二选一须以 CRC 比对结果为准，`未知`待测。

### 2.4 systemd 内核 config 逐项核对

systemd 上游 README 的硬性要求（`源码依据`，访问 2026-12-24）：`DEVTMPFS`、`CGROUPS`、`INOTIFY_USER`、`SIGNALFD`、`TIMERFD`、`EPOLL`、`UNIX`、`SYSFS`、`PROC_FS`、`FHANDLE`；强推荐 `IPV6`、`AUTOFS_FS`、`TMPFS_XATTR`、`*_POSIX_ACL`、`SECCOMP(_FILTER)`；`PrivateNetwork=` 需 `NET_NS`，`PrivateUsers=` 需 `USER_NS`，systemd-oomd 需 `PSI`+`MEMCG`。下表「onyx 证据」分两层：交接资料实机 config 摘录（`已验证（本项目）`）与 ACK/MiCode `gki_defconfig`+vendor fragment 文本核对（`源码依据`，2026-12-24 以 GitHub API 读取 MiCode `onyx-v-oss`、xiaomi-onyx-dev `lineage-24.0`、konoha `main` 三树，结果一致处合并记述）。**defconfig 中缺项 ≠ 关闭**（Kconfig 默认值可为 y，如 `EFI`），故凡无实机证据者一律标`未知`并入待采集清单（§6.3），不以 defconfig 推断出厂 config。

| 选项 | systemd 定位 | onyx 证据 | 判定 |
|---|---|---|---|
| `DEVTMPFS` | 硬性 | 实机未启用 | **缺失**；纯 (a) 的硬伤，(a′) 以 fragment 补（yupei 已证布局中性，第三方） |
| `FHANDLE` | 硬性（libudev/mount） | 实机未启用；三树 defconfig 显式 `=n` | **缺失**；同上补 fragment |
| `CGROUPS`（v2） | 硬性（控制器可全关） | defconfig `=y`、`CGROUP_BPF=y`、`MEMCG=y`；实机摘录无 | `源码依据`大概率满足，待 config.gz 实证 |
| `INOTIFY_USER`/`SIGNALFD`/`TIMERFD`/`EPOLL`/`UNIX`/`SYSFS`/`PROC_FS` | 硬性 | defconfig 缺项（多为默认 y）；实机摘录无 | `未知`，待采集；Android 正常运行使「全缺」不合常理，但不作证据 |
| `AUTOFS_FS` | 强推荐 | 实机未启用 | 缺失；影响 automount，yupei fragment 以 `=m` 补 |
| `TMPFS_XATTR`/`TMPFS_POSIX_ACL` | 强推荐 | 实机均为 `=y` | 满足（`已验证（本项目）`） |
| `PSI` | oomd 需 | defconfig `=y`；实机摘录无 | `源码依据`，待实证 |
| `NAMESPACES` 总开关 | 基础 | defconfig `=y`；但实机 `USER_NS=n`、`PID_NS=n` | 部分满足；`NET_NS`/`UTS_NS`/`IPC_NS`/`CGROUP_NS` 实机状态`未知` |
| `USER_NS`/`PID_NS` | PrivateUsers/容器 | 实机未启用 | 缺失且**不可轻补**：yupei 明确其改变内联辅助/布局、会破 CRC，故保持关闭；后果：bubblewrap/Flatpak/无特权容器不可用（第三方实证同类后果） |
| `OVERLAY_FS` | NixOS 非硬性（容器/部分服务用） | defconfig `=y`；实机摘录无 | `源码依据`，待实证 |
| `BPF_SYSCALL`/`CGROUP_BPF` | 资源控制/eBPF | defconfig 均 `=y` | `源码依据`，待实证 |
| `SECCOMP`/`SECCOMP_FILTER` | 强推荐（服务沙箱） | defconfig 缺项；实机摘录无 | `未知`，待采集；缺失则大量 unit 的沙箱指令降级/失败 |
| `IPV6` | 强推荐 | defconfig 缺项；实机摘录无 | `未知`，待采集 |
| `WIREGUARD` | 可选 | defconfig `=y` | `源码依据`满足 |
| `NF_TABLES` | 网络（非 systemd 硬性） | 实机未启用 | 缺失且不可轻补（改 `struct net`/`sk_buff` 布局，yupei 同判）；只能 iptables-legacy 路线 |
| `VT` | getty/桌面 | 实机未启用 | 缺失且不可轻补；无 VT 切换，seatd 需 `SEATD_VTBOUND=0` 类绕法（yupei 第三方经验） |
| `CRYPTO_USER_API_HASH/SKCIPHER` | iwd/homed（AF_ALG） | 实机未启用 | 缺失；yupei fragment 以 `=m` 补（布局中性，第三方） |
| `EXT4_FS`/`BLK_DEV_INITRD`/`RD_LZ4` | rootfs/initramfs | 实机均 `=y` | 满足（`已验证（本项目）`）；注意 vendor ramdisk 为 lz4-legacy 格式约束（yupei 第三方，onyx 待证） |
| `EFI`/`EFI_STUB` | UEFI 交接（§5） | defconfig 缺项；arm64 Kconfig：`EFI` 默认 y 且 `select EFI_STUB`（MiCode 树 `arch/arm64/Kconfig` 文本核对） | `源码依据`大概率满足；实机 config 未摘录，**必须实证**后才能写进启动设计 |

小结：纯 (a) 缺两项 systemd 硬性要求。initramfs 阶段手工 `mknod` 预填 `/dev` 或可让最小 shell/SSH 探针跑起来（`理论兼容`，未验证），但 systemd PID 1 + udev 的完整 NixOS stage-2 不应建立在缺 `DEVTMPFS`/`FHANDLE` 的内核上；yupei 的结论相同（「用 ROM 的 GKI Image + 自定义 ramdisk 可避重建，但失去 DEVTMPFS/FHANDLE，而 systemd 需要它们」，`已验证（第三方）`）。(a′) 的 fragment（`DEVTMPFS=y`、`FHANDLE=y`、`AUTOFS_FS=m`、`CRYPTO_USER_API_*=m`，tmpfs xattr/ACL 本已满足）是目前唯一有同 SoC 实证的补法，且其每项都须在 onyx 上以 CRC 比对重新证伪——yupei 的「布局中性」结论不自动转移（外围与模块集不同）。

### 2.5 glibc/userspace 与 Android 内核的已知摩擦

- **无 VT、无 USER_NS/PID_NS、无 NF_TABLES**（实机证据）：桌面会话、沙箱、容器、防火墙均降级，见上表；这是 GKI 路线的长期天花板，不是配置疏忽。
- **SELinux**：Android 内核含 SELinux 且 Android 侧 enforcing（属性证据，但可被伪装，R-001）；NixOS 无对应 policy，userspace 须以 permissive/关闭方式运行或自备 policy，`未知`待设计；不得把 Android policy 误当 Linux policy 复用。
- **binder/ashmem**：defconfig `ANDROID_BINDER_IPC=y`、`ASHMEM=y`（`源码依据`）；对 glibc userspace 基本无害（多余设备节点），个别 Android 专用 ioctl 语义不影响标准 POSIX 路径；`理论兼容`。
- **Android 特有 config/钩子**：vendor hooks、restricted hooks、调度/内存的 vendor 策略模块（`mi_*`、`mca_*` 等）是为 Android userspace 设计的；在 NixOS 下加载全部 605 模块既无必要也可能有害（如充电策略、性能调优脚本依赖 Android 属性/服务）。模块集须做减法：第一阶段（UFS/clk/regulator/pinctrl/USB）+ 显示/触控/网络必需集，其余逐项评估——减法清单本身是工作量与风险源。
- **固件与用户态闭源件**：WLAN（`qca_cld3_wcn7750`+icnss2/cnss2+persist 校准）、蓝牙（Orne 核、`ornbtfw10`）、音频（AudioReach/AGM/PAL 闭源、无 ALSA UCM）、触控（Xiaomi THP 需用户态解码，yupei 自写 touchd；onyx NT38771 同理`未知`）、GPU（KGSL + Mesa Turnip KGSL backend 需自建、Adreno 825 需验证）——均为交接资料已记录的同 SoC 旁证，onyx 上全部`未验证`。内核能启动 ≠ 这些子系统可用。
- **CPU 特征**：yupei 记录 Cortex-A720/A520 的 SVE 被禁用、LLVM 推断导致 llvmpipe JIT SIGILL，须伪装 cpuinfo/MIDR（`已验证（第三方）`）；onyx CPU 构成不同（7×0xd81+1×0xd82，`已验证（本项目）`），是否同坑`未知`，NixOS 构建时须预置检查。
- **页大小/VA**：4 KiB 页、VA 39 位（`已验证（本项目）`），与标准 aarch64 NixOS 兼容，`理论兼容`；16 KiB 页相关 Android 假设不带入。

### 2.6 initramfs / DT 需求（路线 a/a′）

- 内核无内建 initramfs（`INITRAMFS_SOURCE=""`），须外部 initrd：UEFI 路径下由 EFI stub `initrd=` 或 loader 的 LoadFile2 传递（§5）；Android boot 链路径下受 `init_boot`/`vendor_boot` ramdisk 拼接与 lz4-legacy 约束（yupei 第三方，onyx `未知`，且 Phase 1 已记录传入 ramdisk 是否被 ABL 保留无 onyx 内容级证据）。
- DT 必须是**运行时 FDT + dtbo overlay 应用后**的板级树（downstream compatible 串与 vendor 模块绑定）；Mu-Silicium 静态 `onyx.dtb`（Tuna SoC 级、memory 全零）不可作运行时 DT（Phase 1 结论）。UEFI 只透传、不改写，是本路线对固件的硬要求。
- cmdline：`CMDLINE_EXTEND=y` 意味着内核内建 cmdline 会追加（如 `kvm-arm.mode=protected` 等，交接资料）；NixOS 的 `root=`/`console=`/`init=` 须与之共存设计，SUSFS 伪装使现机 cmdline 证据不可全信（R-002）。


## 3. 路线 (b)：厂商 BSP 源码自建内核

### 3.1 发布现状（2026-12-24，`git ls-remote` + GitHub API 只读）

| 仓库 | 分支 | HEAD | 内容判定 |
|---|---|---|---|
| `MiCode/Xiaomi_Kernel_OpenSource` | `onyx-v-oss` | `58e48d87fdc02f1e2978547f75ea524962217cc5`（2025-06-27，提交信息「Kernel: Xiaomi kernel changes for REDMI Turbo 4 Pro Android V」） | 6.6.56（Makefile 核对）；含 `build.config.msm.onyx`（继承 `build.config.msm.sun`）、`arch/arm64/configs/vendor/{sun,onyx}_perf.config`、`gki_defconfig`、`android/abi_gki_aarch64*` |
| 同上 | `yupei-w-oss` | `370782f6fadd2e9cd25d23dc96a325bcb98470a7` | Pad 8 的 Android 16（W）世代分支存在；**onyx 无 `onyx-w-oss`**（全分支 grep `onyx` 仅 `onyx-v-oss`） |
| `MiCode/kernel_devicetree` | `onyx-v-oss` | `2e51db4a1ea216ef69122485bf53161743da55b7` | sun/SM87xx 设备树外置仓 |
| `MiCode/vendor_qcom_opensource_wlan` | `onyx-v-oss` | `2f1b390868195e238cef174951a620599b638a29` | WLAN 外部模块源码 |
| `MiCode/vendor_opensource_display-drivers` | `onyx-v-oss` | `ef1658c69025d9bbc9e5e97e5d0bca43ebbb11d4` | 显示外部模块源码 |
| `MiCode/vendor_qcom_opensource_audio-kernel` | `onyx-v-oss` | `e5ba38a941f1065f0eb984412dfe702e6b0add90` | 音频外部模块源码 |
| `MiCode/vendor_qcom_opensource_camera-kernel` | `onyx-v-oss` | `3a0f200417169e2e37c466516e707dd0459e3d60` | 相机外部模块源码 |
| `MiCode/vendor_xiaomi_proprietary_touch-driver` | 仅 `yupei-w-oss`（`15798a6c73e37643c627c00579932fd483a7fcc8`） | — | **无 onyx 分支**；onyx 触控驱动源码可得性`未知` |
| `xiaomi-onyx-dev/android_kernel_xiaomi_sm8735` | `lineage-24.0` | `17f13b4bd0bec2c2682c05b345213a14b8f2a025`（2026-10-27） | 社区树，6.6.144；含 `sun_perf`/`onyx_perf` fragment；DT 为外置 symlink（`sm8735-devicetrees`） |
| 同上 | `lineage-23.2` / `seventeen` / `20260910` | `09a5a2714470988d6a84f4b3677754af1479b037` / `2428ae12d19c4218a2e5ca36433f1323a665066a` / `bd773f48fac79bbdac9f3a6e0e8ede61dcbb81c2` | 社区维护，非官方 |
| `onyx-oss/konoha-kernel-gki` | `main` | `d6b71af752d00499a238ceff5bab30592cc8d0a8`（2026-08-02） | 社区 GKI，6.6.143，含 KSU/SUSFS 变体发布；base defconfig 不含 KSU（交接资料） |

要点：小米官方只发布到 Android 15（V）世代的 onyx 源码（6.6.56，与 vendor 模块 vermagic 6.6.57 同世代、与出厂 6.6.77 差一个世代）；当前 HyperOS 3 / Android 16 出厂内核无对应官方源码分支。社区树（6.6.143/144）版本更新，但其与出厂 vendor 模块的 CRC 关系、与国行 `25053RT47C` 的对应关系均`未知`（交接资料：xiaomi-onyx-dev 默认 POCO F7 Global）。

### 3.2 完整度：不能从源码重建 vendor 模块集

- 内核树本身不完整：`arch/arm64/boot/dts/vendor` 是指向独立 checkout（`qcom/opensource/devicetree`）的 symlink（GitHub API 核对，MiCode 与社区树皆然）；yupei 实证同类缺失包括 `drivers/misc/hwid/` 未发布却被 Kconfig 引用、`drivers/power/supply/mca` 等为指向 `vendor/xiaomi/proprietary/mca` 的悬空 symlink（`已验证（第三方）`，PORTING.md）。onyx 树是否逐项相同`未知`，但结构同构，须按缺失预设。
- **无 KGSL（GPU）内核源码**（yupei 明示，`已验证（第三方）`）；显示/WLAN/音频/相机以外部模块仓形式部分开源（上表），触控 onyx 分支缺失。techpack 式外部模块的构建依赖完整 BSP 构建环境（`build.config.msm.sun` 引用 `${ROOT_DIR}/msm-kernel/...`、ABL 源码路径、Kleaf/Bazel 等，`源码依据`），单仓不可独立复现出厂构建。
- 与出厂二进制的对应关系已被公开质疑且未决：MiCode issue #41043（2026-06-22 开，2026-12-24 查仍 open）指 `onyx-v-oss` 干净构建的 `qca_cld3_wcn7750.ko` 无法初始化 Wi-Fi、出厂模块引用了未发布符号（`get_hw_country_version`、`get_hw_version_platform`、`icnss_register_driver_async_data_cb`、`cnss_utils_smem_mailbox_write`），要求补齐对应源码（`已验证（第三方声明）`，本项目未复现其构建）。注意该 issue 针对 OS3.0.7.0.WOLMIXM / 6.6.56 世代，与本机 6.6.77 又差一世代。
- 结论：(b) 的正确定位是**参考与配置来源**——`sun_perf`/`onyx_perf` fragment、vendor 模块的 config/符号需求、DT 结构、外部模块接口——而不是「自建一颗能替代出厂的完整 BSP 内核」。若以 (b) 树为内核基线（6.6.56 或社区 6.6.144），仍须面对与 (a′) 相同的 CRC 全量比对，且基线与出厂 commit 的距离比 (a′) 更远、变量更多（小米/社区补丁、KSU 变体、Global/CN 差异），无收益。

### 3.3 工作量与风险

工作量中高且不可控：补齐悬空 symlink/缺失目录的 stub、拼装外部模块仓与 devicetree 仓、复现 Kleaf 构建、再做 CRC 比对——每一步都可能因未发布件卡死（hwid/mca/KGSL）。风险：把「有源码」误读为「可复现出厂」，在 WLAN/触控/充电上逐个撞墙。收益仅在需要改 vendor 模块本身（如触控 THP 解码下沉、充电策略）时才成立，且那时也应以外部模块仓为单位切入，而非整树 BSP。

## 4. 路线 (c)：主线内核 + DT

### 4.1 SM8735 主线支持现状：零（`源码依据`，2026-12-24）

- 主线 HEAD `204d9a62039b78714199e4e77b03d07618af1f3e`（`git ls-remote` kernel.org torvalds/linux）；GitHub code search（torvalds/linux）：`sm8735` 0 命中、`"qcom,tuna"` 0 命中。对照组：`sm8750` 118 命中，含 `drivers/clk/qcom/gpucc-sm8750.c`、`tcsrcc-sm8750.c`、`arch/arm64/boot/dts/qcom/sm8750.dtsi`/`sm8750-mtp.dts`/`sm8750-qrd.dts`、`drivers/pinctrl/qcom/` 的 sm8750 条目；`gcc-sm8650.c` 存在。即相近旗舰 SoC（SM8650 8 Gen 3、SM8750 8 Elite）已有 clk/pinctrl/SoC DT 基础，而 8s Gen 4（SM8735）无人提交。
- 邮件列表旁证一致：SM8750 的 DTS/pinctrl/clk 系列自 2024-10 起持续合入，2025-07 的 qcom DT pull 已含 SM8750 UFS/SoundWire，2026 年仍在补 GPUCC/CAMSS（lore.kernel.org 检索，`源码依据`）；SM8735 无对应系列被检索到。
- downstream DT 不可直接搬：运行时 FDT 的 compatible 串（如 `qcom,adreno-gpu-gen8-6-0`、`novatek,NVT-ts-spi`、`qcom,wcn7750-bt`，`已验证（本项目）`）是 vendor 模块的绑定键，主线驱动不识别；主线路线须新写 SoC dtsi + 板级 dts 并逐驱动适配 binding。

### 4.2 工作量分解（月级，单人估算，`理论兼容`级判断）

1. SoC 基础：GCC/TCSRCC/RPMh clk、TLMM pinctrl、interconnect、SMMU、PDC、SPMI/PMIC——以 SM8750/SM8650 驱动为模板，但寄存器映射/时钟表须从 downstream DT/源码反推，无 datasheet 公开证据。
2. 基础外设：UFS（`qcom,ufshc` + QMP PHY）、USB DWC3+PHY、GENI I2C/SPI/UART、GPIO 按键、PMIC 充电/电量计——部分有主线驱动框架，SoC 级参数与电源域（GDSC/RPMh）须逐个验证。
3. 显示/GPU：主线 msm DRM（DPU）+ freedreno 对 Adreno 825（gen8）无支持证据；downstream SDE/KGSL 与主线栈完全不同，这是最硬的一块，可能长期只能 simplefb/软件渲染。
4. 无线/音频/相机/传感器：WCN7750 WLAN/BT、AudioReach、CAMSS、SSC 均无主线路径证据，基本等于放弃或自研。
5. 板级：面板时序、触控 NT38771、充电 IC 拓扑（bq27z561/sc8581 等）、指纹/NFC——逐项需驱动或适配。

结论：(c) 是正确的长期方向（唯一能摆脱 KMI 天花板、获得 VT/USER_NS/NF_TABLES 与可维护性的路线），但以当前零基础计，它是独立的 SoC bring-up 项目，不是 NixOS 移植的前置步骤。建议仅作背景跟踪（关注 SM8750 驱动成熟度与是否有 SM8735 提交出现），不投入主线工时，直到 (a′) 路线把 NixOS 跑起来、或社区出现 SM8735 主线系列。

## 5. 与 UEFI 交接的衔接（三路线共通与差异）

承 Phase 1：Mu-Silicium onyx 当前 DT/ACPI 发布被注释、无 `EFI_DTB_TABLE_GUID`、FDT/initrd 所有权未解、Linux Boot ❌。内核路线对固件提出的要求如下，固件未满足前任何内核都交不进去：

- **EFI stub**：(a)/(a′)/(b) 的 GKI 内核 `CONFIG_EFI` 默认 y 并 select `EFI_STUB`（`源码依据`，§2.4），理论上可被 systemd-boot/rEFInd/UKI 以 PE/COFF 形式 LoadImage，并经 stub 的 `initrd=`/LoadFile2 接收 initramfs、经 `EFI_DTB_TABLE_GUID` 或 loader 传 DTB 接收设备树；(c) 主线同理且为标准路径。但 onyx 出厂 config 的 `EFI/EFI_STUB` 实机值`未知`，且 stub 在 Mu-Silicium 内存图/ExitBootServices 行为下的实际表现`未验证`（Phase 1 §9）。**不得把「Kconfig 默认 y」写成「UEFI 可启动该内核」。**
- **DT vs ACPI**：三路线一律选 DT。(a)/(a′)/(b) 的 vendor 模块只认 downstream DT；ACPI 路径（Silicium-ACPI）即使补齐表，也无驱动绑定 vendor 模块，且 `EnableACPIFallback=0`（Phase 1）。(c) 主线亦以 DT 为 Qualcomm 平台标准。ACPI 仅在未来主线+通用驱动成熟后才有讨论价值。
- **initrd 传递**：须固件保证三件事——(i) initrd 区域在 ExitBootServices 前不被分配器踩踏且在内存图中正确标注；(ii) `/chosen/linux,initrd-start/end` 或 stub 协议二选一且内容一致；(iii) 运行时 FDT（含 dtbo overlay、memory/reserved-memory、bootargs）原样透传。Phase 1 已记录此三项均未实现/未验证；内核侧对应要求是 initramfs 内含第一阶段模块闭包 + `modules.dep` 顺序逻辑（§2.2），不能依赖 Android first-stage init。
- **内存图**：GKI 内核对 reserved-memory（modem/ADSP/CDSP/TrustZone 等 carveout）的假设来自运行时 FDT；UEFI 的 GetMemoryMap 若与 FDT 描述不一致，轻则驱动 probe 失败、重则踩踏固件区。固件侧测量（Phase 1 C 阶段）是内核工作的前置，不是并行项。

## 6. 主机侧静态验证清单（不碰设备）

以下全部可在云端/主机完成，不需要设备、不写分区；完成前不申请任何设备探针。顺序即依赖顺序。

### 6.1 源码与基线固定

- [ ] 固定 ACK 基线：`android.googlesource.com/kernel/common` @ `8d05d8f2439f6a6659b324db458b27fb2f53bb50`，记录其 `gki_defconfig`、`build.config.constants`（工具链版本）、`android/abi_gki_aarch64*` 符号表哈希。
- [ ] 固定参考树：MiCode `onyx-v-oss` @ `58e48d87…`、kernel_devicetree @ `2e51db4a…`、xiaomi-onyx-dev `lineage-24.0` @ `17f13b4b…`、arch-xiaomi-pad8 @ `623f9827…`；只读文本比对 `sun_perf`/`onyx_perf` fragment 与 ACK defconfig 的差异，产出差异表。
- [ ] 确认 fragment 草案：`DEVTMPFS=y`、`FHANDLE=y`、`AUTOFS_FS=m`、`CRYPTO_USER_API_HASH/SKCIPHER=m`（tmpfs xattr/ACL 已满足）；逐项查 Kconfig 依赖与 select 链，确认 `olddefconfig` 后存活（yupei 方法，`源码依据`），并明确**不**启用 `USER_NS`/`PID_NS`/`NF_TABLES`/`VT`/`SYSVIPC` 的理由记录。

### 6.2 KMI/CRC 全量比对（核心门）

- [ ] 取得全部 `.ko` 样本集：vendor_dlkm 394 + system_dlkm 96 + 140 个未匹配模块的来源定位（官方 ROM 镜像离线解包或交接证据补采；只读文件，不碰设备分区）。样本不全则本门不通过。
- [ ] 对每 `.ko` 提取 vermagic 后缀、`__versions` 符号 CRC 表、未定义符号、签名状态；生成 onyx KMI 基线清单（符号→CRC→所属模块）。
- [ ] 主机侧构建候选内核（ACK 基线 + fragment，工具链与 `build.config.constants` 一致，CFI/LTO/SCS 设置与出厂一致），产出 `Module.symvers`；与基线逐符号比对，输出 mismatch 清单（借鉴 yupei `check-kmi.py` 思路自写，不运行来历不明代码——自写解析器读 ELF `__versions` 段）。
- [ ] 核对 protected/unprotected 符号门：原厂模块引用的符号是否落在 unprotected 集内；system_dlkm 模块在自建签名下的身份降级影响。
- [ ] 判据：必需模块集（第一阶段 + 显示/触控/USB/网络）CRC 全匹配才算 PASS；任一 mismatch 先定位是 fragment、工具链还是基线问题，不以「改 CRC 容忍补丁」绕过（那会把布局不一致变成运行时崩溃）。

### 6.3 待采集清单（需未来只读采集授权，本报告未执行）

- [ ] 完整 `/proc/config.gz` 全量核对 §2.4 表中全部`未知`项（`EFI/EFI_STUB`、`SECCOMP`、`IPV6`、`NET_NS` 等、cgroup 控制器集、Landlock、SYSVIPC）。
- [ ] 140 个未匹配模块的路径/来源、`modules.load`/`modules.dep`/`modules.blocklist` 全文（vendor_boot ramdisk 与 vendor_dlkm 两处）。
- [ ] 运行时 FDT 全量 dump 与 dtbo overlay 清单；`/chosen/bootargs` 与 bootconfig 原文（注意 SUSFS 伪装，交叉记录）。
- [ ] 固件文件清单与加载路径（`firmware_class.path=/odm/firmware/o10u` 等）、persist 校准文件路径（只读枚举）。
- [ ] 出厂 boot/init_boot/vendor_boot/dtbo 镜像的离线结构解析（header v4 字段、ramdisk 拼接与压缩格式、DTB 位置），与官方 ROM 对应版本核对。

### 6.4 NixOS 产物静态验收

- [ ] NixOS aarch64 最小配置（stage-1 initramfs 含模块闭包加载逻辑、stage-2 systemd+SSH+USB gadget 网络）主机侧构建，记录镜像哈希；initramfs 内容清单与模块闭包做静态核对（依赖序、firmware 路径、`/dev` 预填策略）。
- [ ] 内核 Image 静态检查：arm64 header 字段、EFI stub PE 签名头存在性、cmdline 拼接结果、initrd 格式（lz4-legacy 与否按目标启动链分别验收）。
- [ ] 与 UEFI Phase 1 的 A-0/A-1 验收合并成一张门禁表：固件验收 JSON + 内核 CRC 报告 + NixOS 镜像哈希齐备后，才向用户申请 RAM-only 探针授权。

## 7. 风险与未决问题汇总

1. **KMI/CRC 未验证**（最大障碍）：自建内核与原厂模块的逐符号匹配无 onyx 数据；140 模块来源不明使基线不完整。
2. **UEFI 交接未通**：DT 发布、FDT/initrd 所有权、内存图、ExitBootServices 均未实现/未验证（Phase 1）；内核路线再好也进不去。
3. **出厂 config 全貌未知**：§2.4 多项`未知`，含 EFI stub 实机值；SUSFS 伪装使现机证据需交叉。
4. **源码与出厂不对应**：MiCode 停在 V 世代且完整性被公开质疑（issue #41043 open）；社区树与国行机型对应关系未知。
5. **userspace 闭源件**：触控 THP、音频 AudioReach、WLAN 校准、GPU Turnip/KGSL——内核启动后逐个是独立子项目。
6. **GKI 天花板**：无 VT/USER_NS/PID_NS/NF_TABLES 的长期降级须在 NixOS 配置层显式接受并记录，不得假装完整桌面/容器体验。
7. **KSU/SUSFS 现机状态**：当前运行内核含 root/隐藏补丁；任何以现机为基线的采集都须标注污染面，正式路线以无 KSU 自建内核为准。

## 8. 来源清单（URL + commit + 访问日期 2026-12-24）

- 交接资料：`~/workspace/user/files/ONYX_LINUX_PACKAGE.md`（COMPATIBILITY_MATRIX、HARDWARE_INVENTORY、MULTIBOOT_RECOVERY_RESEARCH、RISK_REGISTER 相关节）；`~/workspace/onyx-linux/docs/boot-chain/UEFI_FEASIBILITY_PHASE1.md`。
- ACK：https://android.googlesource.com/kernel/common @ `8d05d8f2439f6a6659b324db458b27fb2f53bb50`（`deprecated/android15-6.6-2025-03`，ls-remote 核对）；AOSP KMI 文档 https://source.android.com/docs/core/architecture/kernel/stable-kmi 。
- MiCode：https://github.com/MiCode/Xiaomi_Kernel_OpenSource @ `onyx-v-oss` `58e48d87fdc02f1e2978547f75ea524962217cc5`、`yupei-w-oss` `370782f6fadd2e9cd25d23dc96a325bcb98470a7`；https://github.com/MiCode/kernel_devicetree @ `onyx-v-oss` `2e51db4a1ea216ef69122485bf53161743da55b7`；vendor 外部模块仓（wlan/display/audio/camera）onyx-v-oss commit 见 §3.1 表；issue https://github.com/MiCode/Xiaomi_Kernel_OpenSource/issues/41043 （open）。
- 社区：https://github.com/xiaomi-onyx-dev/android_kernel_xiaomi_sm8735 @ `lineage-24.0` `17f13b4bd0bec2c2682c05b345213a14b8f2a025`；https://github.com/onyx-oss/konoha-kernel-gki @ `main` `d6b71af752d00499a238ceff5bab30592cc8d0a8`。
- 同 SoC 先例：https://github.com/KoryoSony/arch-xiaomi-pad8 @ `master` `623f98275210b5e65109da1f2cb65686551eaf56`（`docs/PORTING.md`、`config.sh`、`kernel/yupei-linux.fragment` 文本核对）。
- 主线：https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git @ `204d9a62039b78714199e4e77b03d07618af1f3e`（ls-remote）；torvalds/linux code search（sm8735/tuna 0 命中、sm8750 118 命中）；lore.kernel.org SM8750 系列检索。
- systemd 要求：systemd 上游 README（REQUIREMENTS 节，网页检索核对，访问 2026-12-24）。

> 本报告为预研，不含可刷写镜像、不授权设备操作。下一步仅建议 §6 主机侧静态验证；任何设备探针须用户单独明确授权，并先过 UEFI Phase 1 门禁。
