# pin busybox/systemd 求值：版本、applet 线索、ash PATH（线 MF，2026-12-24）

- 性质：主机侧只读求值（便携 Nix 2.36.1，`tools/nix-kv/run-nix.sh`，
  `--no-write-lock-file`）。未碰设备，未改共享看板/构建输入，
  未构建、未下载 substitute 闭包。pin 为 nixpkgs rev
  `b0447f79471269529c92a48bdf402ffc87ed515c`（与 `nixos/flake.nix`、
  ME 落仓的 `nixos/flake.lock` 一致）。
- 与 ME 的分工：ME 已登记 `pkgs.busybox.version=1.37.0`、
  `pkgs.systemd.version=262.2` 与 onyx-minimal 配置求值；本线补
  busybox 配置形态、applet 线索、ash 默认 PATH 实证与 systemd
  变体（minimal/bootloader）判定，不重复 ME 的配置冒烟。
- 结论先行：**busybox 1.37.0 defconfig 形态、ash 默认 PATH
  `/sbin:/usr/sbin:/bin:/usr/bin`（同版同包定义实证）、systemd
  262.2 且 systemdMinimal 无 bootloader/EFI**。applet 集仍未
  构建实证，LG 的构建期 `busybox --list` 求交要求不变。

## 1. busybox 求值结果（aarch64-linux）

| 项 | 求值结果 |
|---|---|
| `pkgs.busybox.version` / pname | `1.37.0` / `busybox` |
| src | `busybox-1.37.0.tar.bz2`，`https://busybox.net/downloads/`，outputHash `sha256-MxHf8y50ZJn03w1d8E1+s5Y4LX4Qi7klDntRm4NwQ6Q=` |
| meta.position | `pkgs/by-name/bu/busybox/package.nix:293`（pin 树内） |
| passthru | `shellPath="/bin/ash"`，`tests` |
| meta | license GPL-2.0-only，priority 15（注释：低于 systemd/coreutils） |
| `pkgs.busyboxStatic` | **不存在**（`pkgs ? busyboxStatic` = false） |
| `pkgs.pkgsStatic.busybox.version` | `1.37.0`（hostPlatform.isStatic=true） |
| `pkgs.pkgsMusl.busybox.version` | `1.37.0` |
| 普通 `pkgs.busybox` libc | glibc，isStatic=false → **动态链接形态** |
| pkgsCross.aarch64-multiplatform.busybox | `1.37.0`（hostPlatform aarch64-linux） |

包定义参数（pin 树 `package.nix` 原文，经求值 `builtins.readFile`
读取）：`enableStatic ? stdenv.hostPlatform.isStatic`、
`enableMinimal ? false`、`enableAppletSymlinks ? true`、
`extraConfig ? ""`。即默认 `pkgs.busybox` 是 **defconfig +
applet 符号链接 + 动态链接 glibc**；stage1 若直接取用，initrd
必须带其 ELF interp/闭包，或改取 `pkgsStatic.busybox` /
`override { enableStatic = true; }`——取舍属接线定版，本线不代选，
但「裸拷 busybox 二进制即可跑」对默认形态不成立，须在 staging
契约中明示。

## 2. applet 线索（配置形态，非构建实证）

aarch64 `pkgs.busybox.configurePhase` 求值原文要点：

- `make defconfig`（非 allnoconfig；`enableMinimal=false` 默认）；
- 覆盖项仅：`CONFIG_PREFIX "$out"`、`CONFIG_INSTALL_NO_USR y`、
  `CONFIG_LFS y`、modprobe 四项、`CONFIG_FEATURE_MOUNT_CIFS n`、
  `CONFIG_FEATURE_MOUNT_HELPERS y`、`CONFIG_DEFAULT_SETFONT_DIR
  "/etc/kbd"`、`CONFIG_FEATURE_COPYBUF_KB 64`、`CONFIG_TC n`、
  `CONFIG_UDHCPC_DEFAULT_SCRIPT "$out/default.script"`、
  `CONFIG_CROSS_COMPILER_PREFIX ""`（aarch64 原生 stdenv 形态）；
- **无任何 applet 开关覆盖**（无 `CONFIG_ASH*`、无 grep/od/ip/
  sha256sum 相关项），applet 集完全由上游 1.37.0 defconfig 决定。

对 LG 清单的含义（线索等级，禁止升级为已证）：

- defconfig 是上游全功能默认，LG 的 mkdir/mount/cat/ls/grep/head/
  tr/cut/wc/cp/sleep/dmesg/ln/sha256sum/od/ip 在 defconfig 中
  预期开启，但本线未构建、未见 `.config`、未跑 `--list`，
  `grep -E`（EGREP）、`od -An -tx1`、busybox `ip` 的
  ADDRESS/LINK 语法子集仍须构建期冒烟，LG §3 要求不变。
- `CONFIG_TC n` 是唯一被关的网络 applet：stage1 若需 `tc`
  只能走 iproute2（当前脚本未用 tc，仅登记）。
- `CONFIG_INSTALL_NO_USR y`：applet 链接只装 `$out/bin`，
  无 `$out/usr/bin`、无 `$out/sbin` 分工；staging 把链接落到
  `/bin`（或 `/usr/bin`）是组装动作，LK 已定的显式
  `PATH=/bin:/usr/bin:/sbin:/usr/sbin` 覆盖两种落点。
- `busybox-sandbox-shell` 同为 1.37.0 但 `allnoconfig` + 仅
  `CONFIG_ASH*`（求值 configurePhase 实证），store 内现存的
  x86_64 件只有 ash/sh 两个链接、连 `busybox` applet 本身都
  不存在——**不得**拿它当 stage1 busybox 或 applet 集证据。

## 3. ash 默认 PATH 实证

LG 遗留问题「ash 编译期默认 PATH 未求值」现可收窄：

- pin 包定义对 busybox 与 busybox-sandbox-shell 均**无 PATH
  相关 CONFIG 覆盖**（§2 覆盖清单内无此项）。
- store 内同版 1.37.0 sandbox-shell（x86_64 静态件，SHA256
  `22a83acc…a0e84`）实跑：`env -i busybox ash -c 'echo $PATH'`
  输出 **`/sbin:/usr/sbin:/bin:/usr/bin`**；二进制 strings 中
  亦只有此一条 PATH 串。
- 证据等级：同版本、同 `package.nix`、PATH 非配置覆盖项，
  故 defconfig 形态 ash 默认 PATH 与此一致为**强线索**；
  但 aarch64 defconfig 件未构建运行，不记为真机/目标件实证。
- 与 LK 修复的关系：LK 已给两脚本显式
  `PATH=/bin:/usr/bin:/sbin:/usr/sbin`（顺序与 ash 默认不同，
  集合相同），故默认 PATH 即使漂移也不再是单点；本实证的
  价值是确认 dropbear 的 `/usr/sbin` 落点本就在 ash 默认
  集合内，LG 缺口 2 的风险等级可降，但显式 PATH 不撤。

## 4. systemd 求值结果（aarch64-linux）

| 项 | 求值结果 |
|---|---|
| `pkgs.systemd.version` | `262.2`（ME 已登记；Debian stub 257.13 双轨差不变） |
| `pkgs.systemdMinimal.version` | `262.2`，pname `systemd-minimal` |
| passthru.interfaceVersion | 两者均 `2` |
| `pkgs.systemd.passthru.withBootloader/withEfi` | `true` / `true` |
| `pkgs.systemdMinimal.passthru.withBootloader/withEfi` | **`false` / `false`** |
| withCryptsetup/withLogind/withNetworkd（全量） | 均 `true` |
| meta.position | `pkgs/os-specific/linux/systemd/default.nix:885` |
| pkgsCross.aarch64-multiplatform.systemd | `262.2` |
| `pkgs.systemdStage1` | 不存在 |

含义：UKI stub/systemd-boot 若改走 pin 内 systemd，须取全量
`pkgs.systemd`（withBootloader/withEfi=true），`systemdMinimal`
（NixOS initrd 常用形态）不含 bootloader/EFI 件；且 pin 版
262.2 与在手 Debian stub 257.13 差 5 个大版本，双轨登记
（configuration.nix 注释、FLAKE_RECHECK P2）继续有效，
不得把 257.13 stub 的变量集/行为结论平移到 262.2。
`boot.initrd.systemd.enable` 已移除、scripted initrd 已删
（ME §3 实证），本线复核时访问该选项同样抛
"Scripted initrd has been removed"，口径一致。

## 5. 阻塞与边界

- `drvPath` 求值会写 store 新路径，触发 KV 登记的
  `user.hatch_tainted.n` xattr 阻塞（本线 busybox drvPath
  实测失败）；版本/meta/configurePhase 等纯求值不受影响。
  本地 flake `path:` 拉取亦偶发同因失败，onyx-minimal 配置
  求值以 ME 结果为准，本线未复跑。
- 未构建 aarch64 busybox/systemd，未下载 substitute，
  applet 集、ash 目标件 PATH、systemd 262.2 运行时行为
  均未实证；探针 NO-GO、L0 冻结、空钥 fail-closed、
  UNVERIFIED 禁刷不变。
- 后续集成批待办（承 LG/LK/ME）：构建期 `busybox --list`
  与 LG 表求交 + `od/grep/ip` 语法冒烟；stage1 busybox
  形态定版（动态闭包 vs pkgsStatic）；stub 双轨在
  262.2 下重估或维持 Debian 257.13 并登记理由。
