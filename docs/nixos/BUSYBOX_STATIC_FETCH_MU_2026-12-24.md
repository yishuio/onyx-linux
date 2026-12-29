# pkgsStatic.busybox 获取 + applet 清单求交（线 MU，2026-12-24）

- 性质：主机侧单会话原子获取（便携 Nix 2.36.1，MD 的
  `tools/nix-kv/run-nix-tmpfs.sh --session` tmpfs 会话 store，
  `--max-jobs 1`）+ 产物静态检查。未碰设备，未改共享看板/
  构建输入，未注入真实密钥，未付费（官方免费源
  cache.nixos.org）。
- 承接：[BUSYBOX_STATIC_DRYRUN_MQ_2026-12-24.md](BUSYBOX_STATIC_DRYRUN_MQ_2026-12-24.md)
  §4 后续（下载本体、`--list` 与 LG 表求交）；pin 为 nixpkgs rev
  `b0447f79471269529c92a48bdf402ffc87ed515c`，
  REF `legacyPackages.aarch64-linux.pkgsStatic.busybox`。
- 判定：**本体已获取，LG 必需 applet 并集 15/15 全在，
  `ip`/`sh`/`ash`/`egrep` 亦在；但 `busybox --list` 与
  `od/grep/ip` 语法冒烟未实跑**（x86_64 主机无
  qemu-aarch64），applet 存在 ≠ 语法子集已证，MF §5
  冒烟要求不变。形态定版仍归接线批，本线不代选。

## 1. 获取（2026-12-24 12:54 Asia/Shanghai，rc=0）

会话脚本 `tools/nix-kv/mu-session.sh`（研究包重打包须排除
`tools/nix-kv/`，承 KV/MD）：求值 → derivation show →
`nix build --no-link --max-jobs 1` → path-info → 拷回。

- version 求值 `1.37.0`；本地 drvPath
  `x4r87fcr3wymndl9qmsgamjrl1khnz1p-busybox-static-aarch64-unknown-linux-musl-1.37.0.drv`，
  outPath
  `8f4zp2zg8hnidip6pfnk5jbg9wdknhjl-busybox-static-aarch64-unknown-linux-musl-1.37.0`
  （与 MQ 登记逐字一致）。
- **1 路径 fetched（752.3 KiB download / 1.7 MiB unpacked），
  零 built**，自 `https://cache.nixos.org`，官方钥签名经 Nix
  验证（path-info 登记 1 条 `cache.nixos.org-1` 签名）。
- path-info：narHash
  `sha256-tINCLyoy4XIzo9vaikoggxVfEx7wJlg+mpR+5usag8M=`，
  narSize/closureSize 1,741,568 B，references 仅自身，
  cache deriver `l1g4860x…drv` ≠ 本地 drvPath、outPath
  相同（MQ/MD 同型差异，双记留痕）。
- 产物目录
  `artifacts/busybox-static-pin-2026-12-24-UNVERIFIED/`
  （`output/` 整树拷回 + `command.log`/`derivation.json`/
  `path-info-closure.json`/`applet-list.txt`/
  `applet-intersection.json`；`SHA256SUMS` 9 项复核全 OK）。
  `artifacts/` 不进研究包（既有排除口径）。

## 2. 产物静态检查

- `output/bin/busybox`：1,660,872 B，SHA256
  `5f44d4e681ea8c8a8c412ae26f881f5bfbcf96fa005ee02aa00c9e4870224357`；
  `file` = ELF 64-bit LSB executable, ARM aarch64,
  statically linked, not stripped；readelf 无 INTERP、
  无 dynamic section（静态形态实证，非仅 derivation 推断）；
  二进制内 `BusyBox v1.37.0` 串存在。
- 布局：`output/bin/` 396 条目（busybox 本体 + 395 applet
  链接，其中 265 条 `-> busybox`、130 条 `-> ../bin/busybox`，
  两种相对形态 staging 均可解析，落点定版归接线批）；
  `output/sbin -> bin`、`output/linuxrc -> bin/busybox`、
  `output/default.script`（udhcpc 脚本，内含 store 绝对路径，
  **不得原样拷入 staging**）。
- derivation env 复核：`CONFIG_STATIC y`、`-static`、
  defconfig + MF/MQ 登记覆盖项，configurePhase 原文在
  `derivation.json`。

## 3. applet 求交（LG/LK 清单）

applet 清单取自 `output/bin/` 链接名（395 项，
`applet-list.txt` SHA256 前缀 `e14952fa…`）——这是安装面
实证；`busybox --list` 未实跑（无 qemu-aarch64），两者
理论上应一致但本线不冒充实跑结果。

| 集合 | 结果 |
|---|---|
| init 必需 14（mkdir/od/tr/wc/sha256sum/cut/cp/cat/ls/grep/head/dmesg/mount/sleep） | **14/14 在** |
| gadget 必需 4（mount/mkdir/ln/cat） | **4/4 在** |
| 并集 15 | **15/15，缺失 0** |
| `ip`（LK `/bin/ip` 首选 busybox ip） | 在 |
| `sh`/`ash`/`echo`/`printf`/`test`/`[`/`true`/`egrep`/`fgrep` | 均在 |
| 附带抽查（insmod/modprobe/switch_root/mdev/setsid/cttyhack/getty/ifconfig/udhcpc 等） | 均在（不构成 L0 启用授权） |

`tc` 不在清单内与 `CONFIG_TC n` 一致（抽查一致性，非全表
配置审计）。

## 4. 边界与后续

- **未实证**：`busybox --list` 实跑、`grep -E`/`od -An -tx1`/
  busybox `ip addr add/link set` 语法子集、ash 目标件默认
  PATH、musl 静态件运行时行为——须 qemu-aarch64 或真机
  （探针）冒烟，MF/LG 要求不变；applet 名存在不替代之。
- 本线关闭 MQ §4「未下载/未检查产物本体」与「applet 集
  求交」两项（安装面口径）；stage1 busybox 形态定版、
  staging 落点/链接形态、`default.script` 处置归接线批。
- 未碰设备；未加第三方 substituter/公钥；未用 `--impure`；
  探针 NO-GO、L0 冻结、空钥 fail-closed、UNVERIFIED 禁刷
  不变；索引/证据/研究包登记待集成线。
