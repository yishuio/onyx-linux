# ONYX-LINUX Nix 可写 store 方案 + dropbear A2 dry-run（线 MD，2026-12-24）

- 性质：主机侧。未碰设备，未改共享看板，未改仓库 flake，
  未付费（官方免费源 cache.nixos.org / GitHub），未下载
  dropbear 产物本体（dry-run + 远程 path-info 元数据 only）。
- 承接：[NIX_ACQUISITION_KV_2026-12-24.md](NIX_ACQUISITION_KV_2026-12-24.md)
  §5 xattr 阻塞；[DROPBEAR_PIN_A_2026-12-24.md](DROPBEAR_PIN_A_2026-12-24.md)
  批 A2 前置「先 dry-run 登记体积」。
- 判定：**可写 store 已定版为 tmpfs 会话 store 并实证；
  A2 dry-run 完成，7 路径全 substitute、零本地构建。
  A2 本体未执行，不宣称 S-C/T5。**

## 1. xattr 阻塞根因（实查）

- workspace 内新建文件带 `user.hatch_tainted` /
  `user.hatch_tainted.n` / `user.hatch_tainted.u` 三个 xattr
  （值 `1`）；`removexattr` 返回 EPERM（Operation not
  permitted），root 亦然。Nix 写入新 store 路径时做路径
  规范化、试图移除 xattr，于是 workspace 后备 store 写失败
  （KV §5 复现口径）。只读求值不受影响。
- `nix config show` 无跳过 xattr 规范化的开关（grep
  xattr 无命中）；substituter/公钥仍官方默认
  `cache.nixos.org` / `cache.nixos.org-1`。
- 未采用伪造 `removexattr` 成功的 LD_PRELOAD 类手段：
  不绕过宿主的来源标记机制。

## 2. 方案评估

| 方案 | 结果 |
|---|---|
| workspace 后备 store（KV 现状） | 写新路径 EPERM，不可写 |
| ext4 镜像 + loop 挂载 | 本机无 `/dev/loop*`，`unshare -rm mount -o loop` 失败；`fuse2fs` 不在位。不可行 |
| bwrap overlay（seed 只读层 + tmpfs 上层） | 本机 bwrap 无 `--overlay-src` 选项（旧版）。不可行 |
| 官方多/单用户安装 | `/nix` 落 6.8G overlay、重启即失、侵入大（KV §2）。不采用 |
| **tmpfs 会话 store（采用）** | bwrap `--size` 限额 tmpfs 挂 `/nix`，会话内把 KV seed（`nix-root/`，约 125M）拷贝入 tmpfs；tmpfs 无 taint xattr，写路径正常。易失，靠单会话原子 copy-out 纪律兜底 |

## 3. 落地：`tools/nix-kv/run-nix-tmpfs.sh`

- SHA256 `6781331e116aee89c2adee1b001a1f811ae33e25a518b71e8577771d65a88453`。
  **研究包重打包须排除 `tools/nix-kv/`**（承 KV）。
- 默认 tmpfs 上限 1.5 GiB（`ONYX_NIX_TMPFS_SIZE` 可调）；
  本机内存 7.8 GiB、available 实查约 2.4–2.8 GiB，seed 占
  125M，会话须单开、`--max-jobs 1`，勿与大构建并行抢内存。
- 用法同 KV：`tools/nix-kv/run-nix-tmpfs.sh <nix 子命令...>`；
  `--session CMD...` 在已 seed 的会话内跑任意命令，供 A2
  本体单会话 `build + path-info + inspect + copy-out` 原子
  完成（tmpfs 退出即消失，产物/哈希必须在会话内拷回
  workspace 并登记）。
- 实证（2026-12-24 约 12:45–12:47 Asia/Shanghai）：
  - seed 后 `df /nix` = tmpfs 1.5G、已用 125M；
    `nix --version` = 2.36.1；
  - `nix store add-file` 成功返回 store 路径
    （workspace 后备时此步 EPERM）；
  - `--session` 探针文件会话内可写、退出后 seed 树无此
    文件（易失性实证）。

## 4. A2 dry-run（体积登记）

命令（attr 用 KV 修正后的 `legacyPackages` 形态，KF 的
`packages.aarch64-linux.dropbear` 不存在）：

```sh
tools/nix-kv/run-nix-tmpfs.sh build --dry-run --no-link --max-jobs 1 \
  'github:NixOS/nixpkgs/b0447f79471269529c92a48bdf402ffc87ed515c#legacyPackages.aarch64-linux.dropbear'
```

结果 rc=0，约 18 s：**7 路径将 fetched（8.6 MiB download，
48.8 MiB unpacked），零路径将 built**——substitute 全覆盖，
x86_64 主机只下载不执行形态成立（KF A2 首选）。

远程闭包元数据（`nix path-info -r -S --json --sigs
--store https://cache.nixos.org <outPath>`，只读元数据、
未下载 NAR）：

| 路径 | narSize | downloadSize |
|---|---:|---:|
| dropbear-2026.95 | 1,300,960 | 245,981 |
| glibc-2.44-79 | 46,943,320 | 7,890,898 |
| libunistring-1.4.2 | 2,128,288 | 605,134 |
| libidn2-2.3.8 | 374,928 | 114,213 |
| xgcc-16.2.0-libgcc | 153,824 | 75,582 |
| libxcrypt-4.5.2 | 159,120 | 70,292 |
| zlib-1.4 | 147,048 | 63,963 |
| **合计 7 路径** | **51,207,488** | **9,066,063** |

- 每路径 1 条 `cache.nixos.org-1` 签名（narinfo 登记；
  签名经 Nix 验证须在 A2 本体 substitute 时以
  `signature_verified_by_nix` 口径登记，KF §1.4）。
- dropbear references = glibc / zlib / libxcrypt，
  **无 libtomcrypt/libtommath 引用**——与 bundled libtom
  相容（推断级）；定版仍须 A3 产物 `DT_NEEDED` 实证
  （KF §1.3），`configureFlags` 为空串（复核一致）。
- 体积判读：下载约 9 MB、解包约 51 MB，远在 1.5 GiB
  tmpfs 会话预算内；initramfs 32 MiB 上限对照属 staging
  闭包裁剪批次（glibc 全量 46.9 MB nar 不等于入镜像
  体积），本线不预判。

## 5. 身份复核与一处差异登记

- 会话内复求值：drvPath
  `/nix/store/amza9llh6xy1ivb393b88z5dal0c4ih1-dropbear-2026.95.drv`、
  outPath `/nix/store/0g8hh5fw08ncqfnklhw3ajn9pr0ffanp-dropbear-2026.95`，
  与 KV 登记逐字一致；`derivation show`：system=
  aarch64-linux、version=2026.95、patches 仅
  `pass-path.patch`、src 为 source 路径（GitHub 归档形态，
  KV §4 验真要求不变）。
- **差异**：cache narinfo 的 deriver 字段为
  `/nix/store/x9vc579akcy227yr9slfnh0srdga14wm-dropbear-2026.95.drv`，
  与本地求值 drvPath 不同，outPath 相同。A2 本体登记
  manifest 时须如实记录两值并注明，不得把本地 drvPath
  冒充 cache deriver；substitute 信任锚是 narHash+签名，
  deriver 差异本身不构成停批项，但须留痕待集成线判读。

## 6. A2 本体执行纪律（下一线）

1. 单会话原子：`run-nix-tmpfs.sh --session sh -c '...'`
   内依次 `nix build --no-link --print-out-paths <REF>`、
   `nix path-info --json --sigs <outPath>`、校验器
   `--inspect-output`、把二进制与登记 JSON 拷回
   workspace（拷回文件带 taint xattr 属正常，哈希登记
   不受影响）。
2. 只认官方 cache + 官方钥；cache 缺路径即停批登记，
   不自动转本地构建（KF A2）。
3. 产物登记后按 KF A3 组 manifest 校验；S-C/T5 裁定
   归集成线，本线不宣称。

## 7. 边界

- 未碰设备；未改共享看板/仓库 flake；未注入真实密钥；
  未加第三方 substituter/公钥；未用 `--impure`。
- tmpfs 会话 store 的 sandbox=false 承 KV 口径，仅限
  本机求值/获取；构建产物身份仍按 KF 五层信任链登记。
- 探针 NO-GO、L0 冻结、空钥 fail-closed、UNVERIFIED
  禁刷不变；索引/研究包登记待集成线（`tools/` 排除）。
