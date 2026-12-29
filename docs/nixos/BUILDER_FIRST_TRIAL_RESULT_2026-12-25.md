# aarch64 builder 首验结果：nixbuild.net（2026-12-25 夜）

承 `BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md`。用户已注册并粘贴专用公钥；未启用 billing、未绑卡。证据等级：远端构建实测，非真机验证；产物 UNVERIFIED、禁刷，探针 NO-GO 不变。

## 卡点与换路

- 便携 Nix（bwrap）与宿主直跑 Nix 2.36.1 均卡在 spawn ssh：`restoring parent mount namespace: Operation not permitted`——运行时 mount namespace 的父 ns 不可 setns 回去，与是否官方安装无关（官方单用户安装同一二进制同一 spawn 代码，不解决）。
- 换路：LD_PRELOAD shim（`backups/builder-first-trial-2026-12-25/shim/setns-xattr-noop.c`）把 `setns` 变 no-op（子进程本就该留在当前 ns 找 ssh 配置），并拦截 xattr 查询（overlay 上 `user.hatch_tainted*` 令 Nix 求值报 ERANGE）。`NIX_SSHOPTS='-F /home/hatch/.ssh/config'`。
- `/nix` 为 overlay 上种子 store（127M，源 `tools/nix-kv/nix-root`，官方 tarball `nix-2.36.1-x86_64-linux.tar.xz` SHA256 `f2e2db95…e678`）；无 tmpfs 挂载需清理。runtime 重启曾清掉 /nix 与 /tmp 日志，重种子后重跑，远端缓存复用。

## 分级结果

1. 连通：`nix store info --store ssh-ng://eu.nixbuild.net` 通（Version 2.8.0, Trusted 1）；admin shell 账号 Free CPU hours left 起始 25.0。
2. 小构建：aarch64 `runCommand onyx-builder-smoke` 远端建成，out `/nix/store/srkd1hnv0dxb153ij6cmbqlx2hrnzhyz-onyx-builder-smoke`。
3. 单包：aarch64 busybox 1.37.0 substitute 命中，out `/nix/store/lnk32bvsm0lpcmhaahf91rkskmfnfxp4-busybox-1.37.0`。
4. 全构建：`nixosConfigurations.onyx-minimal` toplevel，`--max-jobs 0 --builders 'ssh-ng://eu.nixbuild.net aarch64-linux - 100 1 benchmark,big-parallel,ca-derivations,kvm,nixos-test' --option builders-use-substitutes true`，flake.lock 未更新（SHA256 `4495f180…965f`）。
   - drvPath `/nix/store/0kbljdxgsyxpccj6xkv2x213ngmx17yr-nixos-system-onyx-minimal-27.05.20261223.b0447f7.drv`，与基线一致。
   - outPath `/nix/store/vnavaik0m1l13lj59b5q643m6kw2hvij-nixos-system-onyx-minimal-27.05.20261223.b0447f7`，EXIT 0。
   - 闭包 581 paths，`nix path-info -rS` 1,613,163,680 B；kernel 为通用 linux-6.18.70 Image（UNVERIFIED 警告不变，不能启动 onyx）。

## 额度

构建前后 admin shell 均显示 Free CPU hours left 25.0、Used CPU hours last 30 days 0.0（一位小数显示，本次消耗低于显示精度）；远端 Storage used 1.29 GiB。一次性额度基本未耗；续建仍须另行拍板（绑卡激活或 GitHub Actions 公开仓或 Oracle A1），不得预设月度刷新。

日志：`backups/builder-first-trial-2026-12-25/toplevel2.log`（重跑全程）。
