# ONYX-LINUX dropbear 自建执行批 EQ-1（取源双验 + 路线 B 首建）

- 日期：2026-12-24（Asia/Shanghai）；并行线 EX。
- 性质：**主机侧执行批。** 未碰设备，未碰共享看板，未改
  stage1 脚本/打包脚本/flake/构建输入，未注入真实公钥，
  未执行登录冒烟（EQ-2/EQ-3 范围）。
- 承接：[DROPBEAR_BUILD_2026-12-24.md](DROPBEAR_BUILD_2026-12-24.md)
  （线 EQ）§2 取源双验、§3 构建配置、§5 批次 EQ-1；
  [DROPBEAR_SMOKE_2026-12-24.md](DROPBEAR_SMOKE_2026-12-24.md)
  （线 EK）§1 身份断言。
- 判定：**EQ-1 关闭。** 二进制 ≥2026.95、`-h` 含 `-D`、
  bundled libtom 日志行在案（EQ §5 关闭口径三项全满足）。
  T5 仍 `SMOKE_BLOCKED`→待 EQ-2/EQ-3 逻辑冒烟；
  本批不证明登录可用，上限仍 `SMOKE_LOGIC_ONLY`。

## 1. 取源登记

| 项 | 值 |
|---|---|
| 版本 | dropbear 2026.95（上游 2026-12-09 发布） |
| 来源 | 上游发布目录 `https://matt.ucc.asn.au/dropbear/releases/`（只取上游，未用第三方镜像） |
| 下载时间 | 2026-12-24T04:05:01Z（12:05 Asia/Shanghai） |
| 构建目录 | `/root/onyx-dropbear-eq1-20261224/`（仓外一次性目录，0700；源码树与产物二进制不入仓、不进 initrd） |

| 文件 | 大小 (B) | SHA256 |
|---|---:|---|
| `dropbear-2026.95.tar.bz2` | 2,388,379 | `931b8ed5e8f5493951af656bf0e52164e7cc49a073f8942fabb580472680ad36` |
| `dropbear-2026.95.tar.bz2.asc` | 833 | `4a85834087edf47a70a15fa6fef43af16b6792194f1fb58d95d16b631f3e86d6` |
| `SHA256SUM.asc`（releases/ 全量版） | 15,476 | `de17f5022118a8267a55340cec2a31117f64c16a2858eb78c48a97a56031da0e` |
| `dropbear-key-2015.asc` | 2,464 | `143397f47ae71f4ec87c3594a18ff42c7b767113f4c566e08876a29db6dddb9a` |

## 2. 双验结果（解包前完成，顺序按 EQ §2）

1. **验签公钥指纹独立核对**：导入的 Dropbear SSH Release
   Signing `<matt@ucc.asn.au>`（rsa4096，2015-06-29）指纹
   `F734 7EF2 EE2E 07A2 6762 8CA9 4493 1494 F29C 6773`，
   与 2015 年 dropbear 邮件列表发布公告独立登记的指纹
   逐字一致（非下载页面自证）。
2. **`SHA256SUM.asc` 签名**：`gpg --verify` rc=0，
   Good signature（2026-12-09），签名钥指纹同上；
   清单内 `dropbear-2026.95.tar.bz2` 行哈希与实算一致。
   （gpg 的「not certified」警告为无信任网常态，
   指纹已由独立渠道核对，不作降级理由。）
3. **tarball `.asc` 签名**：`gpg --verify` rc=0，
   Good signature（2026-12-09），同钥。
4. **二手交叉**：tarball SHA256 与 FreeBSD ports distinfo
   登记值（EQ §2 引）逐字一致，大小 2,388,379 B 亦一致。
5. 解包前查 tar 路径：无绝对路径、无 `..` 穿越。
6. 许可证：随包 `LICENSE` SHA256
   `a99ce657d790b761c132ee7e0de18edb437ae6361e536d991c6a12f36e770445`
   （MIT 风格，与 EQ §2 登记一致）。

## 3. 路线 B 首建登记

- 编译器：gcc 13.3.0（Ubuntu 13.3.0-6ubuntu2~24.04.1），
  GNU Make 4.3，x86_64 主机；`make -j2`，rc=0。
- configure（完整命令行）：
  `CC=gcc ./configure --enable-bundled-libtom --disable-zlib --prefix=/nonexistent-onyx-smoke`
- configure 日志关键行（原文在案）：
  `configure: Disabling zlib`、`configure: Disabling PAM`、
  `configure: Forcing bundled libtom*`、
  **`configure: Using bundled libtomcrypt and libtommath`**
  （EQ §3.1 硬约束满足，无此行即停未触发）。
- `localoptions.h`：**无**（首建上游默认形态，EQ §3.2）。
- 未 `make install`；产物在构建目录内直接使用。
- 默认开关实查：`DROPBEAR_SVR_PUBKEY_AUTH 1`、
  `DROPBEAR_SK_KEYS 1`（`src/default_options.h` 原文）。
  sk 支持面已编译在内，用户钥型定版与 SMK-10 适用性
  仍按 CH §4/EK §5，不因编译开关默认开而预判。

| 产物 | 大小 (B) | SHA256 |
|---|---:|---|
| `dropbear` | 335,896 | `8d63c32ab6fbf3e03ad15a6df8c20a08952f36d89fb9c54f5512062968333fb1` |
| `dropbearkey` | 184,320 | `5530efe3327c5c61f62cb86f3ed2c4c7b34687341aa6cf9150947c3d9f2f1954` |
| `dbclient` | 321,632 | `fcf7b6975874507167d4187e7c6688af381683a37130736c149aaf9ad16d8950` |
| `dropbearconvert` | 189,192 | `0dc3930bc0df3343cedfe4388768ac7db631e99a15431faf3ee41c715832fd41` |

- `file`：四件均为 ELF 64-bit LSB pie executable x86-64，
  dynamically linked（interp `/lib64/ld-linux-x86-64.so.2`），
  not stripped。`ldd dropbear`：仅 `libcrypt.so.1` +
  `libc.so.6`（bundled libtom 为静态归档链入，
  无系统 libtomcrypt 依赖——CVE-2026-146431 修复面
  自包含，EQ §3.1 口径成立）。

## 4. 身份断言（EK §1，逐项实跑）

1. `dropbear -V` rc=0，原文 `Dropbear v2026.95`，
   数值元组 (2026, 95) ≥ (2026, 95) 通过。
2. `dropbear -h` rc=0，含 `-D <dir> Directory containing
   authorized_keys file`；`-F`/`-E`/`-s`/`-g`/`-r`/`-p`
   形态齐全，与 EK §4 命令一致。
3. `dropbearkey -t ed25519` 临时 host key 生成 rc=0，
   `-y` 指纹 `SHA256:<redacted>`
   登记后**钥本体已删除**，不复用、不入仓。

## 5. 边界 / 下一步

- 本批二进制仅供 EQ-2（S-A 全矩阵）/EQ-3（S-B chroot）
  逻辑冒烟，判定上限 `SMOKE_LOGIC_ONLY`；最终 initrd 件
  仍以 pin `pkgs.dropbear` aarch64 为准（路线 A），
  S-C 身份与 `SMOKE_PASS_T5` 未关闭。
- 冒烟根纪律不变：EQ-2/EQ-3 须建在 `/root` 下 0700
  一次性目录，禁止 `/tmp` 与 workspace（EK §3）；
  本批构建目录在 `/root` 下但祖先/模式口径以冒烟根
  逐级 `stat` 登记为准，不沿用构建目录作冒烟根。
- 探针 NO-GO、L0 冻结、空钥 fail-closed、UNVERIFIED
  禁刷不变；本批不产生任何设备动作授权。

## 6. 来源

- 上游发布目录：https://matt.ucc.asn.au/dropbear/releases/
- 签名钥指纹独立登记（2015 邮件列表公告）：
  https://lists.ucc.gu.uwa.edu.au/pipermail/dropbear/2015q3/001777.html
- tarball SHA256 二手登记（FreeBSD ports）：
  https://cgit.freebsd.org/ports/commit/?id=fc4218108214b1108be57394d4211f1657a36b79
- 仓内承接文档见文首二链；构建/验签日志留构建目录
  （`configure.log`/`make.log`/`gpg-verify-*.log` 等），
  本文档登记其结论与哈希，不入仓日志原文。
