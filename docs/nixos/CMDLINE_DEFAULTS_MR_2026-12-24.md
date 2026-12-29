# cmdline 默认项审查：root=fstab / lsm= 与样本 config 对照（线 MR，2026-12-24）

- 性质：主机侧只读审查（样本 IKCONFIG + ACK r15 源码 + pin nixpkgs
  求值）。未碰设备，未改共享看板/构建输入，未构建。承接
  [FLAKE_FIX_MM_2026-12-24.md](FLAKE_FIX_MM_2026-12-24.md) §3 残余：
  合并 kernelParams 含 `root=fstab` 与 `lsm=landlock,yama,bpf`
  两个 NixOS 默认项须逐项审查。
- 结论：**`lsm=` 是实质语义项、不是无害默认**——它在样本内核上
  等效为「仅 bpf 初始化、SELinux 被禁用」，且 landlock/yama 两名
  因未编译被静默忽略；现行写法把这一选择藏在 nixpkgs 默认里，
  必须显式定版。**`root=fstab` 对 stage2 systemd initrd 是正确
  形态，但与探针打包的 `root=` 禁词直接冲突**——合并 kernelParams
  不能原样用作探针 UKI `.cmdline`，探针/stage2 两条 cmdline 须
  分开定版。探针 NO-GO、UNVERIFIED 禁刷不变。

## 1. 两项的来源（求值实证）

便携 Nix 2.36.1 只读求值（副本，`--read-only
--no-write-lock-file`），合并值与 MM 一致：
`console=tty0 printk.time=1 root=fstab loglevel=7
lsm=landlock,yama,bpf`。`definitionsWithLocations` 溯源：

| token | 定义文件（pin nixpkgs） | 说明 |
|---|---|---|
| `console=tty0 printk.time=1` | 本仓 `modules/onyx-hardware.nix` | 自有 |
| `root=fstab` | `nixos/modules/system/boot/systemd/initrd.nix` | systemd initrd 模块注入 |
| `loglevel=7` | `nixos/modules/system/boot/kernel.nix` | `boot.consoleLogLevel=7`（MM） |
| `lsm=landlock,yama,bpf` | `nixos/modules/security/default.nix` | `security.lsm` 两段定义 `[landlock yama]` + `[bpf]` |

`security.lsm` 选项求值：`type=listOf`、`default=[]`、
描述「A list of the LSMs to initialize in order」；合并值
`["landlock" "yama" "bpf"]` 全部来自 security 模块默认，
本仓未显式设定。`security.apparmor.enable=false`（求值实证）。

## 2. 样本内核 LSM 形态（离线样本实测）

`artifacts/kmi-2026-12-24/stock-ikconfig.txt`
（SHA256 `4fb30c55…eafd`，本线复算一致）逐字行：

- `CONFIG_LSM="landlock,lockdown,yama,loadpin,safesetid,selinux,smack,tomoyo,apparmor,bpf"`
- 实际编译：`CONFIG_SECURITY=y`、`CONFIG_SECURITY_SELINUX=y`、
  `CONFIG_SECURITY_SELINUX_DEVELOP=y`、`CONFIG_BPF_LSM=y`、
  `CONFIG_BPF_SYSCALL=y`、`CONFIG_BPF_JIT=y`
- 未编译：`# CONFIG_SECURITY_LANDLOCK is not set`、
  `# CONFIG_SECURITY_YAMA is not set`，lockdown/loadpin/safesetid/
  smack/tomoyo/apparmor 同样未设
- `# CONFIG_SECURITY_SELINUX_BOOTPARAM is not set`：`selinux=0/1`
  开关不存在，禁用 SELinux 的唯一 cmdline 手段就是 `lsm=` 不列它

即 `CONFIG_LSM` 串是 GKI 通用清单、不是实编清单；样本实编 LSM
只有 **selinux + bpf** 两件。U1（与本机字节等价）未证，口径同
其它样本结论。

## 3. `lsm=landlock,yama,bpf` 在样本内核上的实际效果（源码实证）

ACK r15 树（`research/ack-kmi/kernel-common`，HEAD
`4a507830d890…`，与样本基线一致）`security/security.c`：

1. `__setup("lsm=", choose_lsm_order)`；`ordered_lsm_init()` 中
   cmdline 给了 `lsm=` 就只解析该串、**不回退**
   `builtin_lsm_order`（即 `CONFIG_LSM`）。
2. `ordered_lsm_parse()`：名单中未编入内核的名字只打
   `init_debug("%s ignored: %s (not built into kernel)")` 后跳过，
   不报错、不 panic——landlock/yama 静默无操作。
3. 解析后「Disable all LSMs not in the ordered list」：
   不在名单的已编 LSM 一律 `set_enabled(lsm, false)`。
   **selinux 因此不初始化**（early LSM 的 capability 不受影响）。
4. 净效果：初始化的 LSM = **仅 bpf**（+ capability）；
   dmesg 预期行 `initializing lsm=capability,bpf` 形态
   （探针判读可核，本文不预称实测）。

对照无 `lsm=` 时：解析 `CONFIG_LSM` 串，未编名同样忽略，
净效果 = **selinux + bpf**；且
`CONFIG_SECURITY_SELINUX_DEVELOP=y` 时
`security/selinux/hooks.c` 的 `selinux_enforcing_boot` 默认 0
（`enforcing=` 可调），即 SELinux 以 permissive 起步、无 policy
时不拦截、只记 AVC。

### 3.1 三个候选定版（待拍板，本文不代选）

| 候选 | 写法 | 样本内核净效果 | 代价/风险 |
|---|---|---|---|
| A 显式 bpf-only | `security.lsm = lib.mkForce [ "bpf" ];` | 与现行默认逐字等效（求值实证生成 `lsm=bpf`） | SELinux 关闭成为显式选择；systemd 沙箱中依赖 landlock/yama 的项静默降级（与现行相同）；vendor 模块若假设 SELinux hook 存在，行为未知 |
| B 回退内建序 | `security.lsm = lib.mkForce [ ];` | 不生成 `lsm=` token（求值实证），内核走 `CONFIG_LSM` → selinux(permissive)+bpf | NixOS 无 SELinux policy：AVC 噪声、文件无标签、systemd 可能尝试加载 policy 失败（未知）；与 Android 侧形态最接近 |
| C 显式 selinux+bpf | `security.lsm = lib.mkForce [ "selinux" "bpf" ];`（可加 `enforcing=0`） | 同 B 净效果但顺序/意图显式 | 同 B；多一个须维护的 token |

注：A 的求值在 /tmp 副本实测（`lsm=bpf`，其余 token 不变）；
B 同样实测（token 消失）。C 未单独求值，机制与 A 同构。
无论选哪个，**不得保留现行隐式默认**：pin 升级时
`security/default.nix` 默认名单变化会静默改变内核安全形态，
且 landlock/yama 两名在样本上是死名、误导审查。

fragment 侧：给候选内核加 `CONFIG_SECURITY_LANDLOCK/YAMA`
属 fragment 增项、须走 KMI/CRC 流程，本文不建议为对齐
nixpkgs 默认而动 fragment；L0 冻结不变。

## 4. `root=fstab` 审查

- 来源是 systemd initrd 模块（§1），语义是给 stage2 的
  systemd initrd：root 设备由 initrd 内 fstab 决定，而非
  cmdline 写死设备。stage2 根文件系统占位为
  `fileSystems."/" = /dev/disk/by-partlabel/linux`（ext4，
  P1-4 占位未定版），`root=fstab` 与该形态相容、无须改。
- **探针通道冲突（实证）**：`scripts/package-probe-image.py`
  的 `FORBIDDEN_CMDLINE_PREFIXES` 含 `root=`（注释：rootfs
  位置是 stage-1 策略、不得烘焙）。合并 kernelParams 原样
  喂探针 UKI 打包会被拒——这是打包器正确行为，不是 bug。
  busybox stage1 也不消费 `root=fstab`。
- 因此 MM 的「合并 kernelParams 是 UKI `.cmdline` 单源」
  口径须收窄为 **stage2 UKI 单源**；探针 cmdline 是另一条
  定版线（stage1 策略 + pstore 双 token 待拍板），两条线
  共享的只有 `console=/printk.time=/loglevel=` 等显式项，
  不得整表复制。contract 草案的
  `kernelParams ++ probe.cmdlineAppend` 形态同样须按此修正
  （probe 侧须先剔除 `root=`，且 `lsm=` 取舍与 stage2
  是否一致须显式决定——探针期 SELinux 开/关影响 vendor
  模块加载行为判读，建议与 stage2 同选、避免两套形态）。
- 内建 cmdline 叠加不变：最终 cmdline = 内建
  `console=ttynull … bootconfig ioremap_guard`
  （`CMDLINE_EXTEND`）+ loader 串，`root=/lsm=` 均在
  loader 段、无同名内建项冲突（样本 `CONFIG_CMDLINE`
  逐字见 IKCONFIG，§2 同源）。

## 5. 残余与下一步

- 拍板项：§3.1 A/B/C 三选一（建议 A：与现行净效果一致、
  改动最小、意图显式；但 SELinux 关闭须作为安全取舍
  记录 DECISION_LOG，不得默认）。拍板前不改构建输入。
- 落地批（拍板后）：`onyx-hardware.nix` 显式
  `security.lsm` + 注释改口径（stage2 单源/探针分线）；
  contract 草案同步；求值复验合并列表。
- 探针判读新增核对项：dmesg `initializing lsm=` 行与
  定版名单比对（不一致即 cmdline 未按定版生效）。
- 未知：vendor 模块对 SELinux 禁用的反应、systemd 262.2
  在 selinux permissive 无 policy 下的启动行为、landlock/
  yama 缺席对 systemd 沙箱项的逐项降级清单——均待真机/
  构建后实证，本文不预判。
- 索引/证据登记待集成线。探针 NO-GO、L0 冻结、空钥
  fail-closed、UNVERIFIED 禁刷不变。
