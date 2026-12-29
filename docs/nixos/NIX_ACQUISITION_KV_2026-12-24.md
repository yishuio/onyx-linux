# ONYX-LINUX 本机 Nix 获取（线 KV，2026-12-24）

- 性质：主机侧。未碰设备，未改共享看板，未改 `nixos/flake.nix`。
- 结论：**便携 Nix 2.36.1 已实际落地并求值成功，dropbear pin A0
  的 lock 与版本求值已在副本上完成；A1 derivation 身份部分完成；
  A2 产物获取未执行。** 不宣称 T5 关闭。

## 1. 本机实查（2026-12-24 12:35 Asia/Shanghai 前后）

| 项 | 实查 |
|---|---|
| 系统 | Ubuntu 24.04.5 LTS，x86_64，PID 1 = systemd（running） |
| 身份 | uid=0（root）；无 `nixbld` 用户、无 `/etc/nix`、无 `/nix` |
| 磁盘 | home 卷 150G、可用约 124–126G；根 overlay 7.5G、可用约 6.8–6.9G；`/tmp` tmpfs 512M |
| 内存 | 7.8 GiB，available 约 1.3 GiB（多线并行，load 高） |
| 工具 | curl/wget/xz/tar/sha256sum/gpg/bwrap 在位；nix/qemu-aarch64 缺失 |

## 2. 路径评估

1. **官方多用户（`--daemon`）**：systemd 在位、root 可跑；但会建
   `nixbld*` 系统用户、systemd 服务、`/etc/nix`，且 `/nix` 落在
   6.8G overlay 上、VM 重启即失。回滚需停服务+删用户+删 `/nix`。
   可行但侵入大、持久性差，本线不采用。
2. **官方单用户（`--no-daemon`）**：`/nix` 归调用者；以 root 跑
   脚本有 unsupported 警告，构建无隔离。同样落 overlay。
3. **Ubuntu 包 `nix-bin` 2.18.1+dfsg-1ubuntu5**：apt 候选在位，
   .deb 2,684,388 B，SHA256
   `1aecc4a6435e75791dcd3f0b43992361cfa0f56eaa99ea165a3299725c330947`
   （apt 元数据，Ubuntu archive 签名链）；模拟安装 8 新装+3 升级。
   版本旧（2.18），对 2026-12 的 nixpkgs pin 求值兼容未证；
   store 仍落 `/nix` overlay。作兜底登记，未采用。
4. **便携（采用）**：官方二进制 tarball 解包到 workspace，
   用 bwrap 把 workspace 内的 `nix-root/` bind 为规范 `/nix`。
   store 路径保持 `/nix/store/...` 规范形态（drvPath/outPath 与
   cache.nixos.org substitute 身份一致），数据随 workspace 持久，
   不建系统用户/服务；回滚 = 删 `tools/nix-kv/` 目录。

## 3. 已执行（来源/版本/哈希）

- 来源：`https://releases.nixos.org/nix/nix-2.36.1/`（官方免费源）。
- `nix-2.36.1-x86_64-linux.tar.xz`：28,546,372 B，SHA256
  `f2e2db957cdd61d1553e1080e984044413cf46c714ce06ba2e2cc9b84297e678`，
  与同目录官方 `.sha256` 逐字一致。
- `install` 脚本：4,724 B，SHA256
  `70747cfedea7aa9306e0aed7344736d95602c7c85578a2d4b5f23e9a3f1bcd36`，
  与官方 `install.sha256` 一致；**未运行**（便携路线不需要）。
- 落点：`../../tools/nix-kv/`（tarball、install、`nix-root/`
  store+DB、`nix-home/`、`run-nix.sh`、`a0/`），合计约 224M。
  **研究包重打包须排除 `tools/nix-kv/`**（含二进制与 git cache）。
- 初始化：tarball 内 `.reginfo` 经 `nix-store --load-db` 注册；
  `nix.conf` 仅 `experimental-features = nix-command flakes`、
  `sandbox = false`（bwrap 内嵌套沙箱）、`build-users-group =`。
  substituter/受信公钥为 Nix 默认官方值
  （`cache.nixos.org` / `cache.nixos.org-1`），未加第三方钥。
- 冒烟：`nix --version` = `nix (Nix) 2.36.1`；
  `nix eval --expr '1 + 1'` = `2`。

用法：`tools/nix-kv/run-nix.sh <nix 子命令...>`
（SHA256 `1fcf226c…c33f`）。

## 4. A0/A1 实测（副本，未改仓库 flake）

在 `tools/nix-kv/a0/` 放 `nixos/flake.nix` 副本后：

- `nix flake lock ./a0` 成功，生成 `a0/flake.lock`（593 B，
  SHA256 `4495f180…965f`）：nixpkgs locked rev
  `b0447f79471269529c92a48bdf402ffc87ed515c`，
  narHash `sha256-v8F1byfZA/H5LGWNoQkK5aGYiI6pWx7QeNB4qnnPx1s=`。
  集成线可把该 lock 审后落入 `nixos/flake.lock`（本线未落）。
- KF 文档的 attr 路径需修正：nixpkgs flake 无
  `packages.aarch64-linux.dropbear`，正确形态为
  `legacyPackages.aarch64-linux.dropbear`（实测报错后修正）。
- 只读求值实测：
  - `version = 2026.95`（**pin 内版本达标，KF 的未证项关闭**）
  - `system = aarch64-linux`
  - drvPath `/nix/store/amza9llh6xy1ivb393b88z5dal0c4ih1-dropbear-2026.95.drv`
  - outPath `/nix/store/0g8hh5fw08ncqfnklhw3ajn9pr0ffanp-dropbear-2026.95`
  - `configureFlags = []`；patches 仅 `pass-path.patch`；
    src 为 GitHub 归档
    `https://github.com/mkj/dropbear/archive/refs/tags/DROPBEAR_2026.95.tar.gz`，
    outputHash `sha256-1ZzIZedRlah6WaTBCy7nLAtkwS9gtuUvIKL1OGZX9mg=`。
  - 按 KF §1.2：src 形态与 EQ-1 上游 tarball 不同，哈希必然不同，
    A1 登记时须以 upstream 签名链对 GitHub 归档形态重新验真，
    不得把哈希不同当正常放行。`configureFlags=[]` 时 bundled
    libtom 与否须以产物 `DT_NEEDED` 实证（KF §1.3），未证。

## 5. 已知阻塞：可写 store 的 xattr 问题

- workspace/overlay 后备的 store 在写入新路径时失败：
  `removing extended attribute 'user.hatch_tainted.n' ... Operation not permitted`
  （`nix store add-file` 与非只读 drvPath 求值均复现）。
  只读求值（`nix eval --read-only`）不受影响，A0/A1 身份求值可用。
- tmpfs 后备实测可写（`add-file` 成功），但 `/tmp` 仅 512M 且易失。
  A2 substitute 获取 dropbear 闭包前，集成线须定版可写 store
  方案（tmpfs 会话 / bwrap 内 tmpfs 扩容 / 官方多用户安装），
  并先 `--dry-run` 登记体积。**本线未执行 A2，未下载 dropbear
  产物，未宣称 S-C/T5。**

## 6. 边界

- 未碰设备；未改共享看板与仓库 flake；未注入真实密钥；
  未加第三方 substituter/公钥；未用 `--impure`。
- 便携 store 的 sandbox=false 仅适用于本机求值/获取场景，
  构建产物身份仍须按 KF 五层信任链登记。
- 探针 NO-GO、L0 冻结、空钥 fail-closed、UNVERIFIED 禁刷不变。
