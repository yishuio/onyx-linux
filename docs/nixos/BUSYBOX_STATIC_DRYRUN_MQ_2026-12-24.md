# pkgsStatic.busybox dry-run 体积/闭包登记（线 MQ，2026-12-24）

- 性质：主机侧 dry-run + 远程 path-info 元数据（便携 Nix
  2.36.1，MD 的 `tools/nix-kv/run-nix-tmpfs.sh` tmpfs 会话
  store，`--max-jobs 1`、`--no-write-lock-file`）。未碰设备，
  未改共享看板/构建输入，未下载 busybox 产物本体，未付费
  （官方免费源 cache.nixos.org / GitHub）。
- 承接：[BUSYBOX_SYSTEMD_PIN_MF_2026-12-24.md](BUSYBOX_SYSTEMD_PIN_MF_2026-12-24.md)
  §1/§5「stage1 busybox 形态定版（动态闭包 vs pkgsStatic）」
  的体积前置登记；pin 为 nixpkgs rev
  `b0447f79471269529c92a48bdf402ffc87ed515c`。
- 判定：**pkgsStatic 形态闭包只有 1 条路径、substitute 全
  覆盖、零本地构建；下载 770,326 B、解包 1,741,568 B。**
  形态取舍仍归接线定版，本线不代选、不宣称 applet 集已证。

## 1. dry-run 结果（2026-12-24 约 12:50 Asia/Shanghai，rc=0）

```sh
tools/nix-kv/run-nix-tmpfs.sh build --dry-run --no-link --max-jobs 1 \
  'github:NixOS/nixpkgs/b0447f79471269529c92a48bdf402ffc87ed515c#legacyPackages.aarch64-linux.pkgsStatic.busybox'
```

输出：`this path will be fetched (752.3 KiB download,
1.7 MiB unpacked)`，唯一路径
`/nix/store/8f4zp2zg8hnidip6pfnk5jbg9wdknhjl-busybox-static-aarch64-unknown-linux-musl-1.37.0`，
**零路径将 built**——x86_64 主机只下载不执行形态成立
（与 MD dropbear A2 dry-run 同口径）。

## 2. 远程闭包元数据

`nix path-info -r -S --json --sigs --store
https://cache.nixos.org <outPath>`（只读元数据，未下载 NAR）：

| 项 | 值 |
|---|---|
| 路径数（闭包） | **1**（references 仅自身） |
| downloadSize / closureDownloadSize | 770,326 B |
| narSize / closureSize | 1,741,568 B |
| compression | zstd |
| narHash | `sha256-tINCLyoy4XIzo9vaikoggxVfEx7wJlg+mpR+5usag8M=` |
| downloadHash | `sha256-WkM1L4WBL1uTB6zwyIo7Y95xRX4egysRwndisHxoQ/w=` |
| signatures | 1 条 `cache.nixos.org-1`（narinfo 登记；签名经 Nix 验证须在实际 substitute 时登记） |
| cache deriver | `/nix/store/l1g4860xz28cap6cfby0ccq08955cq1y-busybox-static-aarch64-unknown-linux-musl-1.37.0.drv` |

身份复核：本地求值 outPath 与上表路径逐字一致；
`derivation show` 本地 drvPath 为
`x4r87fcr3wymndl9qmsgamjrl1khnz1p-busybox-static-aarch64-unknown-linux-musl-1.37.0.drv`，
与 cache deriver 不同、outPath 相同——与 MD §5 dropbear
同型差异，实际获取登记时须双记留痕，substitute 信任锚是
narHash+签名，deriver 差异本身不构成停批项。

derivation env 实证静态形态：`NIX_CFLAGS_LINK=" -static"`、
configurePhase 覆盖项在 MF §2 清单基础上增
`CONFIG_STATIC y`、`CONFIG_FEATURE_UTMP n`、
`CONFIG_FEATURE_WTMP n`，其余 defconfig 覆盖项相同
（含 `CONFIG_TC n`、`CONFIG_INSTALL_NO_USR y`）；
host 为 `aarch64-unknown-linux-musl`。即 applet 配置面与
动态形态同源（defconfig），差异只在链接形态与
UTMP/WTMP 两项。

## 3. 对照：动态形态 dry-run（同 pin、同会话口径）

`legacyPackages.aarch64-linux.busybox` dry-run rc=0：
**5 路径将 fetched（8.9 MiB download，48.8 MiB unpacked）**，
零 built：busybox-1.37.0 本体 + glibc-2.44-79 +
libidn2-2.3.8 + libunistring-1.4.2 + xgcc-16.2.0-libgcc。
与 MF §1「默认动态链接、裸拷不成立」互证：动态形态入
initrd 须带 interp/闭包裁剪，pkgsStatic 形态闭包即单
路径、无 interp 依赖。

体积判读：pkgsStatic 解包 1.74 MB 远在 initramfs
32 MiB 上限（contract 草案登记值）之内，且 applet 链接
不额外占体积；动态形态 48.8 MiB 是 store 闭包口径、
不等于入镜像体积（裁剪后另计），本线不预判裁剪结果。

## 4. 边界与后续

- 未下载/未检查产物本体：applet 集、`busybox --list`
  与 LG 表求交、`grep -E`/`od -An -tx1`/busybox `ip`
  语法冒烟、ash 目标件默认 PATH 均未实证，MF §5
  要求不变；musl 静态件的运行时行为（如 NSS 相关
  applet）未验，stage1 用法以 LG 清单为界。
- 本登记只关闭「pkgsStatic 体积/闭包未知」一项；
  stage1 busybox 形态定版、staging 落点
  （`CONFIG_INSTALL_NO_USR y` 只装 `$out/bin`）归接线批。
- 未碰设备；未加第三方 substituter/公钥；未用
  `--impure`；探针 NO-GO、L0 冻结、空钥 fail-closed、
  UNVERIFIED 禁刷不变；索引/研究包登记待集成线
  （`tools/nix-kv/` 排除承 KV/MD）。
