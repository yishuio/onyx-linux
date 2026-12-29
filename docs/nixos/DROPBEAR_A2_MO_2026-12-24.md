# ONYX-LINUX dropbear A2 单会话原子执行 + 身份 manifest（线 MO，2026-12-24）

- 性质：主机侧。未碰设备，未改共享看板，未注入真实密钥，未付费。
  承接 [NIX_WRITABLE_STORE_MD_2026-12-24.md](NIX_WRITABLE_STORE_MD_2026-12-24.md)
  §6 与 [DROPBEAR_PIN_A_2026-12-24.md](DROPBEAR_PIN_A_2026-12-24.md) 批 A2/A3。
- 判定：**A2 substitute 本体完成，manifest 校验
  `SC_IDENTITY_READY_RUNTIME_NOT_RUN`。** 这只是 S-C 身份证据就绪，
  不是 `SMOKE_PASS_T5`（T5 关闭归集成线按 EQ-2/EQ-3 逻辑面 + S-C 裁定），
  探针 NO-GO、UNVERIFIED 禁刷、空钥 fail-closed 不变。

## 1. 执行形态

- tmpfs 会话 store（MD 定版），单会话内依次：求值身份 →
  `derivation show`（含 `-r`）→ `nix build --no-link
  --print-out-paths --max-jobs 1` → `path-info --json --sigs -r -S`
  → 校验器 `--inspect-output` / `--inspect-flake-lock` →
  output 树与 7 路径闭包拷回 workspace。会话脚本
  `tools/nix-kv/mo-session.sh`（研究包重打包须排除 `tools/nix-kv/`）。
- REF：`github:NixOS/nixpkgs/b0447f79471269529c92a48bdf402ffc87ed515c#legacyPackages.aarch64-linux.dropbear`
  （KV 修正 attr；KF 原文 `packages.*` 在此 pin 不存在）。
- 结果：**7 路径全 fetched（8.6 MiB download / 48.8 MiB unpacked），
  零 built**，全自 `https://cache.nixos.org`，官方钥默认未改，
  无 `--impure`、无第三方 substituter。substitute 成功即签名经
  Nix 验证（`signature_verified_by_nix=true` 登记口径）。
- 一处脚本缺陷如实登记：会话尾部 src 路径解析按旧
  `derivation show` JSON 形态写、抛错退出（A2 本体与拷回已完成
  在先）。src 树另以第二会话（`mo-src-session.sh`，同 tmpfs
  纪律）取回；两段日志合并为 `acquisition.log` 并哈希入 manifest。

## 2. 身份登记（manifest）

产物目录 `artifacts/dropbear-pin-2026-12-24-UNVERIFIED/`
（`manifest.json` SHA256
`a800d15ba94c8e50142a71bcfe6946c7b7dc732a41a0c3ea6ec97562e4e8dc6e`；
校验器自测 18/18、manifest 校验 exit 0）：

| 项 | 值 |
|---|---|
| version / system | 2026.95 / aarch64-linux |
| drvPath（本地求值） | `/nix/store/amza9llh6xy1ivb393b88z5dal0c4ih1-dropbear-2026.95.drv` |
| outPath | `/nix/store/0g8hh5fw08ncqfnklhw3ajn9pr0ffanp-dropbear-2026.95` |
| cache deriver（narinfo） | `/nix/store/x9vc579akcy227yr9slfnh0srdga14wm-dropbear-2026.95.drv`（与本地 drv 不同、out 相同，MD §5 差异双记；信任锚 narHash+签名） |
| narHash / narSize | `sha256-PG4Qqvqmog8/nnz0beR6vm4KeRiP/OP8c7gW+kHuEHk=` / 1,300,960 |
| dropbear | 448,672 B，SHA256 `dcd645fa…e1060`，AArch64，needed ld/libc/libcrypt/libz |
| dropbearkey | 228,728 B，SHA256 `979f0170…642b6`，AArch64，needed ld/libc/libz |
| interp | glibc-2.44-79 的 `ld-linux-aarch64.so.1`（在 references 内） |
| references | glibc / zlib-1.4 / libxcrypt-4.5.2；闭包 7 路径 nar 合计 51,207,488 |
| patches | 仅 `pass-path.patch`，SHA256 `1f79da40…aada` |
| configureFlags | 空（derivation env 实查） |

output 含 `bin/{dropbear,dropbearkey,dbclient,dropbearconvert}`、
`sbin -> bin` 与 man 页；闭包 7 路径整树拷回 `closure/`
（约 51M，供 staging loader/libc 批次取用；initramfs 32 MiB
对照属裁剪批次，本线不预判）。

## 3. 源码层验真（形态差异闭合）

- pin 内 src 为 GitHub 归档形态：`mkj/dropbear` tag
  `DROPBEAR_2026.95`，fetchzip hash
  `sha256-1ZzIZedRlah6WaTBCy7nLAtkwS9gtuUvIKL1OGZX9mg=`
  （derivation-recursive 实查），与 EQ-1 上游 tar.bz2 哈希形态不同，
  按 KF §1.2 须重新验真——本线以逐文件比对闭合：
- src 树（967 文件）与 EQ-1 双验 tarball
  （SHA256 `931b8ed5…ad36`，GPG 双验见 EQ-1）解包树
  **967/967 文件集合相同、逐文件 SHA256 全部相同、零差异**
  （`src-compare.json`，SHA256 `7c61e4d1…fbf`，入 manifest
  `upstream_signature.evidence_sha256`）。
- 故 manifest `source` 登记 EQ-1 上游 URL/哈希/大小有据；
  GitHub 归档形态与 fetchzip hash 在本文与
  `derivation-recursive.json` 留痕，不冒充同形态。

## 4. bundled libtom 判据

- `configureFlags` 为空，无 `--enable-bundled-libtom` 明示；
  判据走排除法：buildInputs 仅 zlib-dev + libxcrypt，
  references 与两二进制 DT_NEEDED 均无 libtomcrypt/libtommath；
  上游 configure 默认「system 可用则用 system，否则 bundled」
  （src-tree `configure.ac` 实查），构建环境无系统 libtom 输入，
  故为 bundled 形态，`bundled_libtom=true`。
  CVE-2026-146431 修复主体随 2026.95 内嵌 libtomcrypt 进入，
  与 EQ §3.1 要求相容。证据强度为 derivation+DT_NEEDED 排除法，
  非构建日志明示；如需更强证据走 A5 复现/构建日志批次。

## 5. 校验器修正

- `scripts/check-dropbear-pin-manifest.py` 的 `ATTR` 由
  `packages.aarch64-linux.dropbear` 改为实测存在的
  `legacyPackages.aarch64-linux.dropbear`（仍显式钉 aarch64，
  host-default x86_64 陷阱保持关闭；自测 18/18 不变）。
  KF 文档原文 attr 滞后，待集成线回填口径。

## 6. 边界 / 未关闭

- runtime 未运行（x86_64 主机、无 qemu-aarch64 实跑登记）：
  `-V`/`-h` 断言、登录矩阵、SMK-10 仍待 A4/T5 批次；
  reproducibility `not-run`（A5 未做）。
- 产物 UNVERIFIED、禁刷；进 staging 前仍须 derivation 接线、
  唯一钥源、闭包裁剪与 32 MiB 对照批次。
- 索引/证据/研究包登记待集成线（`artifacts/` 与 `tools/`
  排除口径不变）。
