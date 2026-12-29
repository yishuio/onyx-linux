# ONYX-LINUX qemu-aarch64 获取评估 + busybox/dropbear 冒烟（线 MX，2026-12-24）

- 性质：主机侧（x86_64 Ubuntu 24.04）。未碰设备，未改共享
  看板/构建输入，未注入真实密钥（临时钥用后整目录删除），
  未付费，未系统安装、未注册 binfmt。
- 承接：[BUSYBOX_STATIC_FETCH_MU_2026-12-24.md](BUSYBOX_STATIC_FETCH_MU_2026-12-24.md)
  §4「`--list`/语法冒烟须 qemu-aarch64」、
  [DROPBEAR_A2_MO_2026-12-24.md](DROPBEAR_A2_MO_2026-12-24.md)
  §6「runtime 未运行，`-V`/`-h` 待 A4」。
- 判定：**qemu-aarch64 已获取并实跑；busybox 目标件
  `--list`/`grep -E`/`od -An -tx1`/`ip`/ash 默认 PATH
  冒烟全过；dropbear 目标件 `-V`/`-h` 实跑通过，且
  aarch64 server+dbclient+busybox ash 回环登录成功
  （错钥拒绝）。** 证据等级为 qemu-user（宿主内核）实跑，
  非真机/非 ACK 内核；T5 裁定仍归集成线，本线不宣称
  `SMOKE_PASS_T5`，探针 NO-GO、UNVERIFIED 禁刷、
  空钥 fail-closed 不变。

## 1. 获取评估与落地（2026-12-24 12:56–12:58 Asia/Shanghai）

| 路径 | 评估 |
|---|---|
| apt `qemu-user-static` 1:8.2.2+ds-0ubuntu1.20 | 14.7 MB deb / 133 MB 安装面，含全部架构静态件；本线只需 aarch64，不取 |
| **apt `qemu-user` 同版（采用）** | 9.65 MB deb，动态链接（libc/glib/zlib 宿主已有）；仅 `apt-get download` + `dpkg-deb -x` 解包，不安装、不动系统状态，可逆（删 `tools/qemu-mx/`） |
| apt `qemu-system-arm` | 系统模拟，非 user-mode 冒烟所需，不取 |
| nixpkgs qemu | 未求值：体积/闭包远大于 apt 单包且须走 tmpfs 会话 store；apt 官方源已满足，不引入 |

- 来源：`http://azure.archive.ubuntu.com/ubuntu`
  noble-updates/universe，`qemu-user`
  `1:8.2.2+ds-0ubuntu1.20` amd64；deb 9,651,934 B，
  SHA256
  `f55e603fcebde493eab0b54acd1103df038e99399761e5ae1d9fa8f03c0db9ff`
  与 apt 元数据 `SHA256` 字段逐字一致。
- 落点 `tools/qemu-mx/`（研究包重打包须排除 `tools/`，
  承 KV/MD 口径）：deb 原件保留供复解包，解包树已裁剪
  至单二进制 `extract/usr/bin/qemu-aarch64`
  （4,211,464 B，SHA256
  `ea6fe6e5b3acfa6569d90f45cf790520dafdedb02e70fcd273aec6b4cdce04c0`）；
  `--version` = `qemu-aarch64 version 8.2.2
  (Debian 1:8.2.2+ds-0ubuntu1.20)`，`ldd` 全部命中宿主库。

## 2. busybox 目标件冒烟（MU 静态件 1.37.0）

对象 `artifacts/busybox-static-pin-2026-12-24-UNVERIFIED/output/bin/busybox`，
日志 `artifacts/qemu-smoke-mx-2026-12-24-UNVERIFIED/smoke.log`：

- banner `BusyBox v1.37.0 () multi-call binary.`；
  `--list` **396 行**，与 MU 安装面 `applet-list.txt`
  （395 项）diff 仅多 `linuxrc`（bin 外链接，口径自洽），
  LG 必需并集 15/15 由安装面升级为实跑清单面。
- `grep -E '^[a-z]+[0-9]+$'` 命中 `abc123` rc=0；
  `od -An -tx1` 输出 `01 02 ab ff` rc=0——MF/LG 两项
  语法子集冒烟关闭（qemu-user 等级）。
- `ip`：隔离 netns（`unshare -rn`，不碰宿主网络）内
  `ip link set lo up`、`ip addr add 172.16.42.1/24 dev lo`
  rc=0，`ip addr show` 回读命中；重复 add rc=2
  `RTNETLINK answers: File exists`，与 LK
  「EEXIST+回读存在判成功」逻辑相容。
- ash 目标件默认 PATH 实测（`env -i … ash -c`）：
  **`/sbin:/usr/sbin:/bin:/usr/bin`**——MF 同版
  sandbox-shell 强线索升级为目标件实证；LK 显式 PATH
  不撤（防御纵深）。

## 3. dropbear 目标件冒烟（MO pin 件 2026.95）

对象 MO 闭包（sysroot 以闭包 7 路径软链组
`/nix/store/<basename>`，`qemu-aarch64 -L <sysroot>`，
interp/RUNPATH 原路径命中，不 patchelf）：

- `-V` = `Dropbear v2026.95` rc=0（EK 版本断言形态
  在目标件上成立，≥2026.95）；`-h` 含
  `-D`/`-F`/`-E`/`-s`/`-g`/`-r`/`-p`。MO
  `SC_IDENTITY_READY_RUNTIME_NOT_RUN` 的
  RUNTIME_NOT_RUN 部分至此关闭，身份口径不变。
- 回环登录（脚本
  `artifacts/qemu-smoke-mx-2026-12-24-UNVERIFIED/mx-login.sh`）：
  bwrap guest root（`/root/onyx-mx-XXXXXX` 0700，
  etc/etc-onyx 0755、authorized_keys 0644、
  passwd/shells/group 按 DE 段，闭包 ro-bind 于规范
  `/nix/store/…` 路径），aarch64 dropbearkey 生成临时
  host/identity 钥，server
  `-F -E -s -g -D /etc/onyx -p 127.0.0.1:22222`，
  aarch64 dbclient 登录执行 busybox ash 命令：
  `MX_LOGIN_OK`、pwd `/root`、
  `uid=0(root) gid=0(root)`，client rc=0，server 日志
  `Pubkey auth succeeded for 'root'`；错钥
  `No auth methods could be used` rc=1。临时钥与
  guest root 用后整目录删除，端口释放已复核。
- qemu 专属垫片如实登记（非 staging 形态）：guest
  `/bin/sh` 为 x86 小 wrapper 转
  `/qemu-aarch64 /bin/busybox ash`（无 binfmt 时
  aarch64 shell 直 exec 报 Exec format error，
  dropbear re-exec 同因降级 `fexecve failed, disabling
  re-exec`，真机原生执行无此面）；applet 软链直 exec
  同理，命令内以 `/qemu-aarch64 /bin/busybox id`
  形态取证。wrapper 源码未入仓（/tmp 临时件），
  脚本复跑须先按 §3 形态重建。

## 4. 边界

- qemu-user 跑在宿主 x86_64 内核上：syscall/信号/网络
  语义是宿主的，不证 ACK 6.6 内核、vendor 模块、
  UDC/gadget、NSS 在真机 initramfs 的行为；musl 静态
  busybox 与 glibc dropbear 的真机运行时仍待探针。
- 登录冒烟用临时钥+loopback+guest root 拼装，
  不等于 stage1 staging 定版（applet 链接落点、
  `default.script` 处置、闭包裁剪、唯一钥源仍归
  接线批）；SMK-10（sk 钥）仍 BLOCKED 未触。
- 产物目录 `artifacts/qemu-smoke-mx-2026-12-24-UNVERIFIED/`
  （`smoke.log`/`mx-login.sh`/`SHA256SUMS` 2 项复核 OK；
  `artifacts/`、`tools/` 不进研究包）；索引/证据登记
  待集成线。探针 NO-GO、L0 冻结、UNVERIFIED 禁刷不变。
