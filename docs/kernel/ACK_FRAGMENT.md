# ONYX-LINUX：ACK 布局中性 systemd fragment 草案

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735，HyperOS 3 / Android 16，原厂内核 6.6.77，vendor 模块 vermagic 多为 6.6.57）
- 日期：2026-12-24（Asia/Shanghai）
- 范围：云端/主机侧草案。**未接触设备、未 fastboot/adb、未刷写、未构建内核、未下载固件。** 产物为 config fragment 文本、本文档与只读核对脚本，全部 **UNVERIFIED**，不含可刷写镜像。
- 前置结论：[KERNEL_REUSE_FEASIBILITY.md](KERNEL_REUSE_FEASIBILITY.md) 路线 (a′)——ACK `android15-6.6` 精确基线 commit `8d05d8f2439f6a6659b324db458b27fb2f53bb50` 自建 GKI + 布局中性 fragment 补 systemd 缺项 + 原厂 vendor 模块；[KMI_OFFLINE_CHECK_PLAN.md](KMI_OFFLINE_CHECK_PLAN.md)——fragment 每一项默认有罪，靠离线 CRC 全量比对逐项洗清。
- 配套产物：[`kernel/onyx-systemd.fragment`](../../kernel/onyx-systemd.fragment)、[`scripts/check-fragment.py`](../../scripts/check-fragment.py)（只读、JSON 输出、默认拒绝）。
- 证据等级沿用既有约定：`已验证（本项目）` / `已验证（第三方）` / `源码依据` / `理论兼容` / `未知`。

## 0. 一句话

fragment 只做加法：`DEVTMPFS=y`、`FHANDLE=y`（systemd 硬性、原厂缺失）、`AUTOFS_FS=m`、`CRYPTO_USER_API_HASH/SKCIPHER=m`（强推荐/userspace 需要、原厂缺失），外加 3 项原厂已 `=y` 的 pin（`TMPFS`/`TMPFS_XATTR`/`TMPFS_POSIX_ACL`）。其余 systemd 相关缺项（`USER_NS`/`PID_NS`/`NF_TABLES`/`VT` 等）**明确不补**——它们会改导出结构体布局、破 vendor 模块 KMI CRC，代价在 NixOS 配置层显式接受。「布局中性」目前只是同 SoC 第三方先例（Xiaomi Pad 8 / `yupei`）支持的假设，onyx 上未经 CRC 比对证实前一律标 UNVERIFIED。

## 1. 依据

1. **基线可定位**：原厂 `/proc/version` 的 `g8d05d8f2439f6` 对应 ACK commit `8d05d8f2439f6a6659b324db458b27fb2f53bb50`（`deprecated/android15-6.6-2025-03` HEAD，KMI generation 8），`源码依据`（前置报告 §2.1）。fragment 叠在该 commit 的 `gki_defconfig` 之上，不叠在小米 BSP 树或社区树上。
2. **systemd 要求**：上游 README REQUIREMENTS（访问 2026-12-24，`源码依据`）：硬性 `DEVTMPFS`、`CGROUPS`、`INOTIFY_USER`、`SIGNALFD`、`TIMERFD`、`EPOLL`、`UNIX`、`SYSFS`、`PROC_FS`、`FHANDLE`；强推荐 `IPV6`、`AUTOFS_FS`、`TMPFS_XATTR`、`*_POSIX_ACL`、`SECCOMP(_FILTER)`；`PrivateNetwork=` 需 `NET_NS`、`PrivateUsers=` 需 `USER_NS`、oomd 需 `PSI`+`MEMCG`。
3. **原厂缺项证据**：交接资料实机 config 摘录（`已验证（本项目）`）：`DEVTMPFS`、`FHANDLE`、`AUTOFS_FS`、`CRYPTO_USER_API_HASH/SKCIPHER`、`USER_NS`、`PID_NS`、`NF_TABLES`、`VT` 均未启用；`TMPFS_XATTR=y`、`TMPFS_POSIX_ACL=y`、`EXT4_FS=y`、`BLK_DEV_INITRD=y`、`MODVERSIONS=y`、`CFI_CLANG=y`、`TRIM_UNUSED_KSYMS=y`。多项（`SECCOMP`、`IPV6`、`NET_NS`、`EFI/EFI_STUB` 等）实机状态`未知`，defconfig 缺项不等于关闭，不得推断（前置报告 §2.4）。
4. **同 SoC 先例**：`yupei`（同 SM8735）以 `DEVTMPFS=y`、`FHANDLE=y`、`AUTOFS_FS=m`、`CRYPTO_USER_API_*=m` 的 fragment 跑起 systemd userspace 且 vendor 模块 CRC 全过（`已验证（第三方）`，`KoryoSony/arch-xiaomi-pad8` @ `623f98275210b5e65109da1f2cb65686551eaf56`）；其同时明确不启用 `USER_NS`/`PID_NS`/`NF_TABLES`/`VT`/`SYSVIPC`，理由即布局/内联辅助变化破 CRC。**先例不自动转移**：onyx 外围与模块集不同（面板/触控/音频/充电拓扑），每项须在 onyx 样本上重新证伪。
5. **KMI 约束**：`CONFIG_MODVERSIONS=y` 下 CRC 由 genksyms 对符号原型及结构体布局展开计算；fragment 改任一导出结构体大小/字段偏移/内联展开即改一批 CRC，模块拒载（KMI 计划 §1）。vermagic release 差异（6.6.57 vs 6.6.77）是伪矛盾，后缀与 CRC 才是门。

## 2. fragment 逐项表

| 选项 | 值 | 用途 / systemd 来源 | 原厂证据 | 布局中性论证 | 风险级 |
|---|---|---|---|---|---|
| `DEVTMPFS` | `y` | systemd 硬性：PID 1/udev 依赖内核填充 `/dev` | 未启用（`已验证（本项目）`） | 新增文件系统 + driver-core 设备节点钩子，不给导出结构体加字段；yupei 同项 CRC 全过 | 低（待 CRC 证） |
| `FHANDLE` | `y` | systemd 硬性：`name_to_handle_at`/`open_by_handle_at`，libudev/mount 路径处理 | 未启用；三树 defconfig 显式 `=n`（`源码依据`） | 新增两 syscall + exportfs 句柄辅助，无导出结构体布局变化预期；依赖/select 链（`EXPORTFS`）须在 ACK 树核对并经 olddefconfig 存活验证 | 低–中（依赖链未核） |
| `AUTOFS_FS` | `m` | systemd 强推荐：`.automount` 单元 | 未启用（`已验证（本项目）`） | 模块化，不进 vmlinux；`mount("autofs")` 触发 autoload，前提是 `.ko` 在 rootfs 模块集内 | 低 |
| `CRYPTO_USER_API_HASH` | `m` | AF_ALG：iwd / systemd-homed 类 userspace（非 systemd 核心硬性） | 未启用（`已验证（本项目）`） | 模块化；`socket(AF_ALG)` 触发 autoload；父项 `CRYPTO_USER_API` 预期由 Kconfig select 拉起，须验证 | 低 |
| `CRYPTO_USER_API_SKCIPHER` | `m` | 同上（对称加密接口） | 未启用（`已验证（本项目）`） | 同上 | 低 |
| `TMPFS` | `y` | systemd 强推荐底座：`/run`、`/dev/shm`、`PrivateTmp=` | 由 `TMPFS_XATTR/ACL=y` 逻辑蕴含（`已验证（本项目）`） | pin：相对原厂是 no-op，仅防基线漂移静默丢项 | 无（pin） |
| `TMPFS_XATTR` | `y` | systemd 强推荐：xattr（凭据/ACL/标签） | `=y`（`已验证（本项目）`） | pin，同上 | 无（pin） |
| `TMPFS_POSIX_ACL` | `y` | systemd 强推荐：POSIX ACL | `=y`（`已验证（本项目）`） | pin，同上 | 无（pin） |

注：pin 的前提是「原厂已 `=y`」。若未来基线（或完整 config.gz 复核）显示任一 pin 项原厂为关，则它立刻从 pin 降级为普通新增项，须单独做布局论证 + CRC 二分，不得沿用本表「无风险」结论。

## 3. 与原厂 config 证据对照（systemd 全表）

下表承前置报告 §2.4，只记本 fragment 的处置；`未知`项一律**不动**——基线有什么就用什么，fragment 不猜、不补。

| systemd 项 | 原厂证据 | 本 fragment 处置 |
|---|---|---|
| `DEVTMPFS` / `FHANDLE`（硬性） | 缺失（实机） | **补 `=y`**（§2） |
| `CGROUPS` v2 / `MEMCG` / `PSI` | defconfig `=y`，实机未摘录 | 不动；待 config.gz 实证 |
| `INOTIFY_USER`/`SIGNALFD`/`TIMERFD`/`EPOLL`/`UNIX`/`SYSFS`/`PROC_FS`（硬性） | defconfig 缺项（多为默认 y），实机`未知` | 不动；待采集。Android 正常运行使「全缺」不合常理，但不作证据 |
| `AUTOFS_FS`（强推荐） | 缺失（实机） | **补 `=m`** |
| `TMPFS_XATTR`/`TMPFS_POSIX_ACL`（强推荐） | `=y`（实机） | pin `=y` |
| `SECCOMP`/`SECCOMP_FILTER`（强推荐） | 实机`未知` | **不补**：seccomp 状态在 `task_struct` 内，新增即改布局。若基线已有则保留；若无，服务沙箱指令降级，NixOS 层记录 |
| `IPV6`（强推荐） | 实机`未知` | **不补**：改 `struct net`/`sock` 布局面过大。同上，基线有则保留 |
| `NET_NS`（`PrivateNetwork=`） | 实机`未知`（`NAMESPACES=y` 见 defconfig） | **不补**：namespace 子项改 `nsproxy` 布局。可用性取决于基线，UNVERIFIED |
| `USER_NS`（`PrivateUsers=`）/ `PID_NS` | 未启用（实机） | **明确不补**（黑名单）：改 cred/nsproxy/task 布局与内联辅助，yupei 同判。代价：无特权容器/bubblewrap/Flatpak 不可用 |
| `NF_TABLES` | 未启用（实机） | **明确不补**（黑名单）：改 `struct net`/`sk_buff`。代价：iptables-legacy only |
| `VT` | 未启用（实机） | **明确不补**（黑名单）：console/tty 结构。代价：无 VT 切换，seatd 需 VT-less 绕法 |
| `CRYPTO_USER_API_HASH/SKCIPHER`（AF_ALG） | 未启用（实机） | **补 `=m`** |
| `OVERLAY_FS` / `BPF_SYSCALL` / `CGROUP_BPF` / `WIREGUARD` | defconfig `=y`，实机未摘录 | 不动；待实证 |
| `EFI`/`EFI_STUB`（UEFI 交接，非 systemd） | defconfig 缺项，arm64 Kconfig 默认 y 且 select stub（`源码依据`） | 不动、不 pin：实机值`未知`，不得以 Kconfig 默认值冒充启动设计依据；待 config.gz 实证后另行处置 |

## 4. KMI 风险分级

| 级 | 含义 | 本 fragment 对应 |
|---|---|---|
| 无 | 相对原厂 no-op | 3 项 pin（前提见 §2 注） |
| 低 | 模块化新增或无导出结构体字段变化预期，有同 SoC CRC 先例 | `AUTOFS_FS=m`、`CRYPTO_USER_API_*=m`、`DEVTMPFS=y` |
| 低–中 | 同上但依赖/select 链或 syscall 面未在 ACK 树核对 | `FHANDLE=y`（`EXPORTFS` 链） |
| 高（禁止） | 已知/强疑改导出结构体布局、内联辅助或 ABI 面 | 黑名单：`USER_NS`、`PID_NS`、`NF_TABLES`、`VT`（原厂已证关）；`SYSVIPC`、`POSIX_MQUEUE`、`SECCOMP(_FILTER)`、`IPV6`、`NET_NS`/`UTS_NS`/`IPC_NS`/`CGROUP_NS`/`TIME_NS`、`AUDIT`、`TASK_XACCT`/`TASK_IO_ACCOUNTING`、`VT_CONSOLE`/`FRAMEBUFFER_CONSOLE`（原厂状态`未知`，新增未证）；调度/页大小/VA/LTO/CFI/`MODVERSIONS`/`TRIM_UNUSED_KSYMS`/`RANDSTRUCT`/debug 家族（基线所有，fragment 不得触碰）；`DEVTMPFS_MOUNT`（行为风险：systemd 自行挂 devtmpfs，内核 automount 不要） |

风险处置规则（承 KMI 计划 §5）：先纯基线（无 fragment）CRC 对照组，再逐项/逐组加 fragment 重建重比；mismatch 集合变化即该项布局影响面。某项破 CRC 时先找等价替代（`=m` 而非 `=y`、userspace 绕法），不行则记功能降级，**严禁用改 CRC/vermagic/强制加载绕过**。

## 5. 合并方法（merge_config，未来主机侧构建时执行；本文未执行）

前提：ACK 树固定在 `8d05d8f2439f6a6659b324db458b27fb2f53bb50`，工具链与 `build.config.constants` 一致，`CFI_CLANG`/`LTO`/`SCS` 等与原厂一致（否则 CRC 漂移无法归因）。

```sh
# 1) 基线 config（对照组与实验组各一份，勿互相覆盖）
make ARCH=arm64 gki_defconfig          # 或 ACK 构建系统等价入口
cp .config config.baseline

# 2) 合并 fragment（-m: 只合并生成 .config，不跑 make；-O 指定输出目录可选）
scripts/kconfig/merge_config.sh -m .config \
    /path/to/onyx-linux/kernel/onyx-systemd.fragment

# 3) 解析依赖：未满足依赖的项会在此被静默丢弃或改值，必须复核
make ARCH=arm64 olddefconfig

# 4) 只读核对：必需项存活且值精确、黑名单未被启用、无重复/冲突
python3 /path/to/onyx-linux/scripts/check-fragment.py \
    --fragment /path/to/onyx-linux/kernel/onyx-systemd.fragment \
    --config .config        # JSON 输出；exit 0=PASS 1=FAIL 2=输入错误

# 5) 差异审计：最终 .config 相对基线的 delta 应仅为 fragment 5 项新增
#    + 其 Kconfig select 拉起的依赖（如 EXPORTFS / CRYPTO_USER_API）；
#    出现任何计划外 delta 即停下归因，不进入构建。
diff <(sort config.baseline) <(sort .config)
```

注意：

- `merge_config.sh` 对「fragment 值与基线相同」会报 redundant 警告（3 项 pin 预期如此），对「请求值未达成」会报 warning——后者即依赖未满足信号，不得忽略，须查 Kconfig `depends on`/`select` 链（尤其 `FHANDLE`→`EXPORTFS`、`CRYPTO_USER_API_*`→`CRYPTO_USER_API`）。
- fragment 是**只加法**的：无 `is not set` 行、不关任何基线项。黑名单排除项在 fragment 中以注释散文记录，checker 以黑名单+allowlist 双重拒绝任何计划外新增。
- `=m` 三项（autofs、AF_ALG×2）的 `.ko` 必须进入 NixOS rootfs/initramfs 模块集并带 `modules.dep`，否则 autoload 失败、功能等于没补；这与 vendor 模块闭包清单是同一份交付物管理。
- checker PASS 只证明「config 文本符合本草案」，**不证明 KMI CRC 兼容**；CRC 门见 KMI 计划，输入样本（原厂 `.ko` 全集）与候选 `Module.symvers` 均未落实。

## 6. 未验证声明与卡点

**未验证（UNVERIFIED）**：本 fragment 未在任何内核树上合并、未 olddefconfig、未构建、未与原厂模块做 CRC 比对、未上机。布局中性仅为同 SoC 第三方先例支持的假设。checker 仅以合成 `.config` 好/坏样本自测（见 `artifacts/build-logs/fragment-selftest.txt`），合成样本不是原厂 config。

卡点（按依赖序）：

1. **ACK 树与工具链未落实**：基线 commit 已定位，但本地构建环境/工具链钉版未做（见构建环境审计）；`FHANDLE`/`CRYPTO_USER_API_*` 的 Kconfig 依赖链须在树内文本核对。
2. **原厂 `.ko` 样本未落实**（KMI 计划 D2）：无样本则 CRC 门无法运行，fragment 无法洗清；140 个未匹配模块来源未明，完整性门未满足。
3. **原厂完整 config 未采集**：§3 中全部`未知`项（`SECCOMP`/`IPV6`/`NET_NS`/`EFI_STUB` 等）决定 NixOS 功能降级清单，须未来只读采集授权或官方包离线解析。
4. **UEFI 交接未通**（Phase 1）：DT 发布、FDT/initrd 所有权、内存图未解；内核 config 再对也进不去，与本 fragment 并列为门。

> 本文档为草案，不含可刷写镜像、不授权设备操作。下一步仅建议主机侧：固定 ACK 基线与工具链、文本核对依赖链、纯基线构建取对照组 `Module.symvers`；任何设备探针须用户单独明确授权。

---

## 追加（2026-12-24 并行 U）：r15 基线复核指针

本文与 fragment 头部以 `8d05d8f2…` 为精确基线的表述已被修正，样本基线为 r15 `4a507830…`。以样本 IKCONFIG 复核见 [R15_BASELINE_RECHECK_2026-12-24.md](R15_BASELINE_RECHECK_2026-12-24.md) §3：五项新增前提复实、`EXPORTFS=y` 补实；**`TMPFS_XATTR/TMPFS_POSIX_ACL` 样本实测为关，两项 pin 前提不成立，按 §2 注降级为普通新增项**，本文 §0/§2 的「pin 无风险」结论对该二项作废；`SECCOMP/IPV6/NET_NS` 等旧未知项样本为 `=y`。fragment 文件本身未改（候选构建输入冻结），修订建议见复核文件 §3。

---

## 追加（2026-12-24 并行 X）：TMPFS pin 修正评估（依 r15 复核）

- 性质：**主机侧评估，仅追加本文。未改构建输入**——`kernel/onyx-systemd.fragment`（SHA256 `c666df86eda60c426006a6a18633fcbea6b2b8ca98b598bc073d0bddcf489351`，与并行 U 复核时一致）、`scripts/check-fragment.py`（SHA256 `73232f9d1fe34054f18c5bb23cc89001eec123d6e778aaea70dac51aae01669f`）均未动；未碰设备、未碰 `research/ack-kmi/` 构建树、未改历史正文。候选构建进行中，输入冻结纪律不变（R15 复核 §3 处置 1）。
- 依据：[R15_BASELINE_RECHECK_2026-12-24.md](R15_BASELINE_RECHECK_2026-12-24.md) §3 与样本 IKCONFIG `artifacts/kmi-2026-12-24/stock-ikconfig.txt`（SHA256 `4fb30c55e3761a1bbe5f24b1dd453763a652907b9e16955156ea7ce6cc3e7afd`，本线复算一致）逐字行：`CONFIG_TMPFS=y`、`CONFIG_SHMEM=y`，`# CONFIG_TMPFS_XATTR is not set`、`# CONFIG_TMPFS_POSIX_ACL is not set`、`# CONFIG_TMPFS_QUOTA is not set`；同时 `CONFIG_FS_POSIX_ACL=y`、`CONFIG_EXT4_FS_POSIX_ACL=y`、`CONFIG_F2FS_FS_POSIX_ACL=y`、`CONFIG_EROFS_FS_XATTR=y`、`CONFIG_EROFS_FS_POSIX_ACL=y`、`CONFIG_SECURITY=y`、`CONFIG_SECURITY_SELINUX=y`（离线样本实测级）。

### X.1 重分类：8 项 = 7 新增 + 1 pin（取代「5 新增 + 3 pin」口径）

| 项 | 旧分类 | 新分类 | 风险级（新） |
|---|---|---|---|
| `TMPFS=y` | pin | **pin 不变**（样本实测 `=y`，确为 no-op） | 无（pin） |
| `TMPFS_XATTR=y` | pin「无风险」 | **普通新增项**（样本实测为关） | 低（待 CRC 证） |
| `TMPFS_POSIX_ACL=y` | pin「无风险」 | **普通新增项**（样本实测为关） | 低（待 CRC 证） |

fragment 总数仍 8 项，但口径由「5 新增 + 3 pin」修正为「**7 新增 + 1 pin**」：新增为 `DEVTMPFS/FHANDLE/AUTOFS_FS/CRYPTO_USER_API_HASH/CRYPTO_USER_API_SKCIPHER/TMPFS_XATTR/TMPFS_POSIX_ACL`。本文 §0/§2/§3/§4 及 `docs/CORRECTIONS.md`、`docs/CONSISTENCY_AUDIT.md` 中旧口径仅作历史时点引用；当前引用以本段与 R15 复核为准。§4 风险表「无」级只剩 `TMPFS` 一项 pin。

证据冲突登记（不裁决、不掩盖）：交接资料实机 config 摘录曾记 `TMPFS_XATTR=y`、`TMPFS_POSIX_ACL=y`（本文 §1.3 旧依据），与同版本官方样本 IKCONFIG 为关矛盾。可能解释包括本机 KSU 内核 config 偏离原厂、摘录口径/转录问题、样本与本机不等同（U1 未证），本线无材料区分。**KMI 判定以样本为准**——vendor 模块样本与样本内核导出 CRC 已全等（KMI 真实分析），候选须对样本口径洗清；即便本机摘录为真，也不构成「相对原厂 no-op」证据。pin 前提按 §2 注既定规则失效，无需等冲突裁决。

### X.2 功能必要性：强推荐，非硬性——可删、删有代价

- systemd 上游 REQUIREMENTS 中 `TMPFS_XATTR`、`*_POSIX_ACL` 为强推荐而非硬性（本文 §1.2，`源码依据`）。两项缺失不构成 systemd 启动硬阻塞，与 `DEVTMPFS/FHANDLE` 的不可删性不同。
- 保留的收益：tmpfs 上的 `trusted.*`/`security.*` xattr 与 POSIX ACL 可用，覆盖 `/run`、`/dev`（devtmpfs 之外由 systemd 挂载的 tmpfs 面）、`/dev/shm`、`PrivateTmp=`、凭据/标签类 xattr 与 logind/udev 的 ACL 场景；这正是上游 Kconfig 帮助文本点名的「distros require POSIX ACL support under /dev」面（`源码依据`，通用上游文本，r15 树内原文待构建线回填）。
- 删除的代价：上述 tmpfs 面 xattr/ACL 静默不可用或降级，NixOS 层须登记功能降级；不影响 L0 冻结子集（UFS/USB gadget+SSH/充电遥测/按键/framebuffer 级显示）中任何一项的成立条件。
- 中间选项（只留 `TMPFS_XATTR`、删 `TMPFS_POSIX_ACL`）：保留 security/trusted xattr、放弃 tmpfs ACL。注意 Kconfig 依赖方向为 `TMPFS_POSIX_ACL` select `TMPFS_XATTR`（见 X.3），故「只留 ACL 删 XATTR」不成立，olddefconfig 会把 XATTR 拉回。

### X.3 布局中性论证（新增项标准，默认有罪待 CRC 洗清）

1. **类型与依赖链**：两项均为 bool，只能 `=y` 进 vmlinux，无 `=m` 退路（与 `AUTOFS_FS=m` 的模块化隔离不同，这点比模块化新增更不利）。上游 `fs/Kconfig`（通用文本，`源码依据`）：`TMPFS_XATTR` depends `TMPFS`、default n；`TMPFS_POSIX_ACL` depends `TMPFS`，select `TMPFS_XATTR` 与 `GENERIC_ACL`；`GENERIC_ACL` select `FS_POSIX_ACL`。样本中 `FS_POSIX_ACL=y` 已由 ext4/f2fs/erofs 的 ACL 项拉起，即 POSIX ACL 基础设施（`struct posix_acl`、`i_acl` 缓存面、VFS ACL 路径）**在原厂构成中已经存在**，本 fragment 不引入新的 ACL 基础设施，只给 tmpfs 接上 handler——这是风险评「低」而非「低–中」的核心依据。r15 树内 Kconfig 原文与 select 链须由构建线文本回填确认，本线未读构建树。
2. **结构体布局面**：现代上游 `include/linux/shmem_fs.h` 中 `struct shmem_inode_info` 的 `struct simple_xattrs xattrs` 字段**无条件存在**（不随 `CONFIG_TMPFS_XATTR` 增删，`源码依据`，通用上游头文件）；xattr handler 表与 `shmem_listxattr` 等实现位于 `mm/shmem.c` 内部，挂在 shmem 自有 inode/super 操作表上。预期不给任何导出结构体（`inode`/`dentry`/`super_block`/`file` 等）加字段、不改内联辅助展开。ACK 6.6 精确头文件是否同形，须构建线在 r15 树内 grep 确认（`shmem_inode_info` 内有无 `CONFIG_TMPFS_XATTR` 条件字段），列入 X.5 回填清单。
3. **导出符号面**：预期至多新增 `generic_acl_*` 类 handler 符号（`GENERIC_ACL` 拉起的代码），新增导出不改既有符号 CRC；但须注意两点残余：① `TRIM_UNUSED_KSYMS=y` 下新符号的保留/裁剪与 abi_symbollist 白名单关系，构建线 config/symvers diff 须登记；② protected/unprotected 两表口径（R-064）下新导出是否入表，属 KMI 关闭标准的一部分，不得因「只是新增」跳过。vendor 模块是否引用 xattr/ACL 相关符号，以既有 required-from-kernel 集为准，CRC 全量比对自动覆盖。
4. **与黑名单的区别**：两项不触碰 cred/nsproxy/task/net 等核心布局面，与 `USER_NS/PID_NS/NF_TABLES/VT` 的已知布局风险不同类；不进黑名单，但也不再享有 pin 的免检地位——与 `DEVTMPFS=y` 同级处置：论证为低风险、结论待 CRC。
5. **先例**：yupei fragment 未包含此二项（其五项为 DEVTMPFS/FHANDLE/AUTOFS/AF_ALG×2，本文 §1.4），故**无同 SoC 第三方 CRC 先例**可借；本项洗清只能靠 onyx 样本两版 symvers 对照。这是与 Group 1/2 五项的证据差距，明确登记。

### X.4 处置选项与推荐

| 选项 | 内容 | 评估 |
|---|---|---|
| A（推荐，暂定） | **保留两项**，按普通新增项随现 fragment 出 stock/fragment 两版 symvers，CRC 全等则洗清定版 | 强推荐功能完整；布局论证低风险；且为冻结中的构建输入，中途删除会使在飞构建的对照口径失效、须重跑 |
| B | 两项全删 | 最小化新增面；代价为 tmpfs xattr/ACL 功能降级登记。仅当 CRC 异常且归因到此二项时启用——删除是低代价止损（R15 复核 §3 处置 1 同判） |
| C | 只留 `TMPFS_XATTR` | 折中；仅当异常被二分定位到 `GENERIC_ACL` 拉起面而 XATTR 本体干净时考虑，默认不选，避免无证据的半删 |

判定规则（预先登记，防事后挪门柱）：两版 symvers 对 vendor 必需集 CRC 全等且 protected 两表入档 → 选项 A 定版，两项按「新增已洗清」登记；CRC 出现 mismatch → 先做「fragment 减 TMPFS 两项」变体二分归因（在 stock/fragment 两版之外追加一版，不预先多跑），归因到此二项则转 B（或证据支持时 C），归因不到则两项保留、按原规则追其他项。严禁用改 CRC/vermagic/强制加载绕过（§4 规则不变）。

### X.5 构建冻结解除后的修订清单（本线不执行）

1. `kernel/onyx-systemd.fragment`：头部基线注释 8d05→r15 `4a507830…`；Group 3 拆分——`TMPFS` 留 pin 组，`TMPFS_XATTR/TMPFS_POSIX_ACL` 移入新增组并补 X.3 论证摘要注释；删除「Stock: TMPFS_XATTR=y verified」类已失效注释。
2. `scripts/check-fragment.py`：`REQUIRED` 注释中两项由「pin: stock =y verified」改新增理由；合成样本不变（值未变）；自测须复跑（本线实跑现状：`--self-test` **15/15 PASS**；无 `--config` 时默认拒绝 exit 2，符合设计）。
3. 构建线回填：r15 `fs/Kconfig` 两项原文与 select 链、`shmem_fs.h` 条件字段 grep 结果、候选 final `.config` 中 `TMPFS_XATTR/TMPFS_POSIX_ACL/GENERIC_ACL/FS_POSIX_ACL` 四项实测值、config delta 是否仅为 fragment 新增 + select 拉起面。
4. 文档口径：后续引用 fragment 构成一律「7 新增 + 1 pin」；`RESEARCH_INDEX`/状态文档下次补收时同步（本线不改共享板，避免并行冲突）。

### X.6 未关闭

候选 symvers/CRC、protected 两表、r15 Kconfig/头文件原文、本机摘录与样本冲突裁决（U1）、tmpfs xattr/ACL 运行时行为——均未因本评估关闭。KMI 门与探针 NO-GO 不变；本段为评估与预登记判定规则，不构成保留两项的最终定版，最终定版以 X.4 判定规则的实测结果为准。
