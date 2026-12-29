# Rootfs closure 骨架镜像（2026-12-26）

主机侧，零写入、未上机、产物 UNVERIFIED 禁刷。避开 USB 网络分线文件。

## 额度纪律

- nixbuild admin shell 实测：账号 `VLQBBD`，Free CPU hours left **21.7**，Used last 30 days 3.3，Storage used 10.52 GiB，Running builds 0。未启用 billing、未绑卡。
- 本次未触发远端构建，不耗 CPU 额度。

## Closure 来源与缺口

- 基线 toplevel `/nix/store/vnavaik0m1l13lj59b5q643m6kw2hvij-nixos-system-onyx-minimal-27.05.20261223.b0447f7`，drv `/nix/store/0kbljdxgsyxpccj6xkv2x213ngmx17yr-nixos-system-onyx-minimal-27.05.20261223.b0447f7.drv`；本地 tmpfs store eval 复算 drv/out 与基线逐字一致（2838 drvs / 2900 output paths）。
- 已知运行时闭包 581 paths / 1,613,163,680 B（`BUILDER_FIRST_TRIAL_RESULT_2026-12-25.md`）。
- 远端拉取受阻：`ssh eu.nixbuild.net nix-daemon --stdio` 返回 `Authorization failed. The token does not grant the required permissions: run:write.`；本地 Nix spawn ssh 另有 mount namespace 限制。故改走公共 cache 导入。
- 从构建日志 `backups/builder-first-trial-2026-12-25/toplevel2.log` 提取 fetched 清单 408 paths；cache.nixos.org narinfo 408/408 命中，下载 448,814,416 B、NarSize 合计 1,711,666,584 B。NAR 解包导入 staging，NarHash 以 nix base32 解码复核（抽样逐字一致，18 条补导入全量复核）。
- 补导入 narinfo References 中缺失的 18 条 source 路径，合计 **426 paths** 入 `artifacts/rootfs-closure-UNVERIFIED/rootfs/nix/store/`，staging 表观 1,701,296,096 B、53,708 个文件系统条目。
- **缺失自定义路径**（nixbuild 上构建、未 fetched、cache 无）：toplevel 本体、etc、system-path、initrd-linux-6.18.70、system-units、user-units、activate、boot.json 等。故骨架尚不能 switch_root 启动，generation 链接 `nix/var/nix/profiles/system -> system-1-link -> toplevel` 为悬空占位，导入自定义路径后即闭合。

## 骨架与镜像

- 骨架目录：etc/var/home/root/tmp(1777)/proc/sys/dev/run/boot、nix/var/nix/{profiles,gcroots}；根目录 `closure-manifest.json`（426 路径清单+缺口）SHA256 `8ad13c52994d9a1211c04957e060dd724cebd9c76cc0516923f44a7680395bf2`，`ONYX-UNVERIFIED.txt` 标注禁刷。
- ext4 镜像 `artifacts/rootfs-closure-UNVERIFIED/rootfs-skeleton-UNVERIFIED.img`：2,600 MiB，卷标 `onyx-rootfs`，SHA256 `b09fa487b9e13d598ac2ab1098be9bb34bed57a627fbfa5721629183ca8d3125`。
- 静态验收：debugfs 根目录与 /nix/store 可读、目录 mode 40755；dumpe2fs Block count 665,600、Free blocks 175,083（约 716 MiB 空闲）、Inode count 166,656、Free inodes 112,918、Block size 4096。

## ext4 扩容评估

- 现镜像 2.6 GiB 对 1.70 GiB staging 留约 27% 空闲；补齐自定义路径（etc/units/toplevel/initrd 估计数十 MiB 级）仍在余量内。
- 扩容实测：稀疏副本 truncate 到 4 GiB 后 `resize2fs` 成功，Block count 665,600→1,048,576，Free blocks 551,929，Inode count 253,952。离线扩容路径成立；在线扩容（挂载中 resize2fs）未验证，外部存储中间验证阶段再测。
- 建议：中间验证用 4 GiB 镜像起步，内部存储落位时按分区大小扩到 8–16 GiB，inode 比例默认足够（现用约 54k/167k）。
- 注意：staging 文件带 workspace overlay xattr，mkfs.ext4 -d 导入后镜像内文件 mode 已修正（目录 755、tmp 1777），owner 全 root；正式导入须复核 store 只读位（555/444）与 xattr 残留。

## 结论

closure 可替代部分（426/581 路径量级）已导入骨架镜像并静态验收；自定义路径缺口与远端授权问题待解，执行仍 no-go，UNVERIFIED 禁刷。研究包攒批。
