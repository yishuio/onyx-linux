# ONYX-LINUX stage1 staging 组装设计/试装 + 空钥 fail-closed（线 MT，2026-12-24）

- 性质：主机侧试装实跑。未碰设备，未改共享看板/构建输入/脚本本体，
  未注入真实公钥。试装 staging、临时钥与合成 initrd 均在 `/tmp`
  生成，跑后整目录删除，未入仓、未分发；本文为本线唯一新增文件。
- 承接：[STAGING_T3_E2E_2026-12-24.md](STAGING_T3_E2E_2026-12-24.md)
  （线 EE，占位件合成链）；[DROPBEAR_A2_MO_2026-12-24.md](DROPBEAR_A2_MO_2026-12-24.md)
  （线 MO，真 dropbear 2026.95 aarch64 件 + 7 路径闭包拷回）；
  [STAGE1_WIRING_2026-12-24.md](STAGE1_WIRING_2026-12-24.md) §4.1
  staging 表；[BUSYBOX_SYSTEMD_PIN_MF_2026-12-24.md](BUSYBOX_SYSTEMD_PIN_MF_2026-12-24.md)
  （busybox 默认动态链接、裸拷不成立）。
- 与 EE 的增量：staging 内 dropbear/dropbearkey 为 **MO 真件**，
  loader/libc 等运行库为真闭包裁剪集；`/init` 与 gadget 脚本为
  仓内真脚本（非占位）。busybox 仍为占位普通文件（aarch64 静态件
  未取得，MQ dry-run 在途），模块闭包未入（候选 KMI 未定版）。

## 0. 结论先行

1. **空钥 fail-closed 在打包层成立（带钥要求时）**：`--require-authorized-keys`
   无钥、空钥文件、纯注释钥文件三例均 rc=2 REJECT 且不产出 initrd（§3 A/B/C）。
2. **新残余（D 例）**：调用方若既不给 `--authorized-keys` 也不给
   `--require-authorized-keys`，打包层 **rc=0 产出无钥镜像**
   （manifest `authorized_keys: null`、`login_prerequisites: null`）。
   运行时 init 门（`onyx-stage1-init.sh` 空钥检查，`S1-NOKEY` 停泊）
   是唯一兜底——即「构建期断言为首要防线」的设计意图在**默认调用形态**
   下未成立，靠调用纪律而非脚本默认。derivation/组装入口必须无条件
   传钥源（隐含 require），或给打包脚本加「探针形态默认 require」
   的显式开关批次；在此之前不得把 D 例产物当探针镜像（它无登录通道，
   上机只会停泊 `S1-NOKEY`，不构成未授权 shell，但浪费一次探针窗口）。
3. **真件 staging 体积可行**：正例（临时钥）gzip initrd 1,461,726 B，
   staging 未压缩 3,543,008 B / 14 文件（不含 applet symlink 计数），
   距 32 MiB 压缩预算余量充足；模块闭包（候选约 6.77 MiB 未压缩）与
   真 busybox 入树后仍须复测，不预判。
4. **库裁剪形态定版建议**：保留 `/nix/store/<hash>-…/lib/…` 原路径
   入树，不 patchelf、不改二进制字节，interp 与 RUNPATH 天然命中，
   身份哈希与 MO manifest 可逐项对账（§2）。

## 1. 输入哈希（实跑时点复算）

| 输入 | SHA256 |
|---|---|
| `scripts/package-probe-image.py`（1605 行） | `cb3e988e44b6f1d687cb2d06a7d1a38d01357de55e67cde55ac67dbe02930522` |
| `scripts/materialize-staging-login.py` | `f5c3a99443cfa7b0aeded0dea16afc9cba7f7b713aab47a21399ccc6e9cea7e7` |
| `nixos/stage1/onyx-stage1-init.sh` | `5766dc57cddf594ce84e5088c97af0a134d868d74eb4fac246d5fe05770d4822` |
| `nixos/stage1/onyx-usb-gadget.sh` | `62abdd7a073a555b68cf1a9824c1be27a92a23d44940c4f3299faf11dce4e670` |
| `artifacts/dropbear-pin-2026-12-24-UNVERIFIED/manifest.json` | `a800d15ba94c8e50142a71bcfe6946c7b7dc732a41a0c3ea6ec97562e4e8dc6e` |

## 2. staging 组装设计（试装实测形态）

每例独立 staging，组装顺序固定：

1. `materialize-staging-login.py --dest <staging>` 物化登录段
   （`etc`/`etc/onyx` 0755、passwd/shells/group 0644、`root` 0700，
   不预置 `authorized_keys`/`shadow`）。
2. `/init` ← `onyx-stage1-init.sh`（0755）；
   `/etc/onyx/onyx-usb-gadget.sh` ← 真脚本（0755）；
   `/onyx-probe-marker` 内容 `onyx-probe-1`（0644）。
3. `/bin/busybox` 占位文件（0755）+ 相对 symlink applet 集
   （`sh ip mkdir mount cat ls grep head tr cut wc cp sleep dmesg
   sha256sum od ln`，与 LG 清单对齐）；真件批次须换
   `pkgsStatic.busybox` 或动态件+闭包，并做 applet/语法冒烟（LK）。
4. `/usr/sbin/dropbear`、`/usr/sbin/dropbearkey` ← MO output 真件
   （0755，aarch64；裸名调用靠两脚本显式
   `PATH=/bin:/usr/bin:/sbin:/usr/sbin`）。
5. 运行库裁剪集按 **store 原路径** 入树
   `nix/store/<…>/lib/…`（0755），不改字节：

   | 文件 | 大小 B | 依据 |
   |---|---:|---|
   | `ld-linux-aarch64.so.1`（glibc-2.44-79） | 232,792 | ELF interp 实查 |
   | `libc.so.6` | 2,259,008 | DT_NEEDED |
   | `libnss_files.so.2` | 69,688 | getpwnam dlopen 面（推断级，运行时未证） |
   | `libz.so.1`（zlib-1.4） | 143,376 | DT_NEEDED |
   | `libcrypt.so.2`（libxcrypt-4.5.2） | 143,880 | DT_NEEDED（dropbear） |

   闭包其余路径（libgcc/libunistring/libidn2、glibc 47M 全树、
   man 页、dbclient/dropbearconvert）不入树；裁剪集是否完备
   （nsswitch/gconv/locale 面）须 A4 运行时批次实证，本线不宣称。
6. 组装只走 `package-probe-image.py assemble-initrd --marker
   onyx-probe-1`（默认 gzip），输出名含 `UNVERIFIED`。

## 3. 五例实测

| 例 | 构造 | 结果 |
|---|---|---|
| A 要求钥·无钥源 | `--require-authorized-keys`，不给钥 | rc=2 REJECT `no authorized_keys in initrd but key login required`，无产物 |
| B 空钥文件 | `--authorized-keys` 指向 0 B 文件 | rc=2 REJECT，L1 `empty_source … fail-closed by design`，无产物 |
| C 纯注释钥文件 | 钥文件只有注释+空行 | rc=2 REJECT，同 B，无产物 |
| D 无旗标·无钥 | 两旗标都不给 | **rc=0 产出无钥镜像** 1,461,603 B，manifest `authorized_keys: null`（残余见 §0.2） |
| E 正例（临时钥） | 临时 ed25519 公钥作唯一钥源 | rc=0 `ASSEMBLED_UNVERIFIED`，gzip 1,461,726 B，`login_prerequisites` 与 DE 口径一致（passwd/shells 哈希、root 0700、key_dirs 0755） |

E 例产物哈希含临时钥字节、产物已删除，不作可复现产物登记；
临时私钥/公钥随临时目录删除，仓内检索临时钥注释零命中。

## 4. 边界与未关闭

- 证据等级：主机侧合成/静态 + 真件字节入树。未运行 aarch64
  dropbear（无 qemu 实跑登记，A4 待办）、未验登录、未验
  libnss_files 裁剪完备性、busybox 占位非真件、模块闭包未入、
  真实唯一钥源未注入（用户动作，双钥建议）。
- D 例残余的关闭路径二选一（集成批次定版）：(a) derivation/组装
  入口无条件传 `--authorized-keys`（隐含 require），check 断言
  manifest `authorized_keys` 非 null；(b) 打包脚本新增探针形态
  默认 require 开关并同步自测。两案都不得以占位钥绕过。
- T4 derivation 消费、T5 裁定、S-C 身份（MO 已就绪）与运行时
  冒烟的关闭归集成/A4 批次；本线不宣称 `SMOKE_PASS_T5`。
- 探针 NO-GO、L0 冻结、UNVERIFIED 禁刷、空钥 fail-closed
  （运行时门）均不变；本试装不产生任何设备动作授权。
  索引/证据登记待集成线。
