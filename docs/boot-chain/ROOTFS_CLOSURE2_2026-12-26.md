# Rootfs closure 自定义路径补齐（2026-12-26）

主机侧，零写入、未上机、产物 UNVERIFIED 禁刷。承
`ROOTFS_CLOSURE_2026-12-26.md` 缺口。避开触控分线文件。

## 额度纪律

- nixbuild admin shell 构建后实测：账号 `VLQBBD`，Free CPU
  hours left **21.7**（与构建前一致，一位小数显示内未耗），
  Storage used 10.52 GiB。未启用 billing、未绑卡。

## 补齐方法

- 便携 Nix（bwrap 绑定 nix-root）+ LD_PRELOAD shim
  （setns no-op/xattr 拦截）+ `NIX_SSHOPTS=-F ~/.ssh/config`，
  远端 builder 重建 onyx-minimal toplevel：
  `--max-jobs 0 --builders ssh-ng://eu.nixbuild.net …`
  `--option builders-use-substitutes true`。
- 结果 EXIT 0，outPath 与基线逐字一致
  `/nix/store/vnavaik0m1l13lj59b5q643m6kw2hvij-nixos-system-onyx-minimal-27.05.20261223.b0447f7`；
  日志 `artifacts/rootfs-closure-UNVERIFIED/build-closure2.log`
  （building 488 条多为 unit/etc 小派生，copying path 652 条）。
- 本地 `path-info -r` 闭包 **581 paths**，与基线一致。
  staging 原有 426 条中闭包内 375 条，缺失 **206 条**全部
  从本地 store 导入 `rootfs/nix/store/`（含 toplevel、etc
  `hmh0y5krc0jknk58madwxwjkf4w24i9c-etc`、system-path
  `m8q3524pxb3n1yk4mkdwq1hi09g7y7xh-system-path`、
  initrd `7ynay6kvlx4fnm34b2i4cpqvs5c117gl-initrd-linux-6.18.70`、
  system-units、user-units、activate/boot.json 在 toplevel 内）。
  store 条目合计 632（581 闭包 + 51 既有 source/doc 条目）。

## generation 与链接验收

- `nix/var/nix/profiles/system -> system-1-link -> toplevel`
  已闭合不悬空；`/sbin/init -> toplevel/init`。
- 全 rootfs 符号链接 14,551 条，按 rootfs 命名空间解析
  （store 条目本身为链接时在 staging 内解析）悬空 **11 条**，
  全为运行时提供：`/etc/environment`、`/etc/fonts/fonts.conf`、
  `/etc/localtime`、`/etc/mtab -> /proc/mounts`、
  resolv.conf -> /run/…、disabled unit -> /dev/null 链。
  无闭包内悬空。
- 清单 `rootfs/closure2-manifest.json` SHA256
  `493d92f89252c09b393e5a9689cf4c6bf11578eb5c70c49d85ba2d9cc67a7196`。

## ext4 镜像

- `artifacts/rootfs-closure-UNVERIFIED/rootfs-closure2-UNVERIFIED.img`
  4 GiB，卷标 `onyx-rootfs`，SHA256
  `253dfe1b2a8e62e12c8d80d626b3d3a86f023d604ea96cf03e4e7f2b4889988c`。
- dumpe2fs：Block count 1,048,576、Free blocks 341,646
  （约 1.3 GiB 空闲）、Inode count 262,144、Free inodes
  100,069、Block size 4096。
- debugfs：profiles/system 与 system-1-link、/sbin/init 在；
  toplevel/init mode 0555、owner root、Size 336,656。

## 边界

- 只证明主机侧 closure 完整可打包；switch_root、systemd
  启动、USB host 枚举均未真机验证。kernel 仍为通用
  linux-6.18.70，不能启动 onyx。执行仍 no-go，UNVERIFIED 禁刷。
- 研究包攒批含 USB 网络/rootfs/closure 三线文档。
- 回归：rootfs store 树 .md 链接在宿主命名空间悬空，
  `run-static-checks.py` 与 `check-patches-hob-docs.py`
  窄排除 `artifacts/rootfs-closure-UNVERIFIED/rootfs`，
  EVIDENCE_INDEX 登记哈希同步；静态回归 117 pass / 0 fail /
  17 skip。研究包 1074 条目。
