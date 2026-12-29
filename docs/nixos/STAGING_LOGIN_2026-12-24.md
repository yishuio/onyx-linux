# ONYX-LINUX stage1 staging 登录补齐设计

- 日期：2026-12-24（Asia/Shanghai）；并行线 DE。
- 性质：**主机侧设计 + 合成 staging 实跑。** 未碰设备，未碰共享
  看板，未改打包脚本/stage1 脚本/构建输入，未注入真实公钥。
- 关闭对象：[DROPBEAR_KEYS_2026-12-24.md](DROPBEAR_KEYS_2026-12-24.md)
  （线 CH）§5 staging 清单与 §6.4 的**内容定版**部分；
  [STAGE1_WIRING_2026-12-24.md](STAGE1_WIRING_2026-12-24.md)
  §4.1 staging 表缺登录前提文件一事。打包断言本身已由线 CS
  落入 `../../scripts/package-probe-image.py`（自测 75/75），
  本线只定版 staging 侧应放什么、什么模式、由谁生成，
  并用合成树证明清单可通过组装。
- 不关闭：dropbear 版本门/编译开关、主机 loopback 登录冒烟
  （CH §6.1/§6.3）、真实钥注入（用户动作）、探针 NO-GO。

## 0. 结论先行

1. **真实 staging 树尚不存在**（仓库内只有 stage1 脚本草案，
   无 staging 目录），因此 CS 断言上线后「下次组装被拒」
   不是存量树损坏，而是新树从第一天起就必须带齐 §2 清单。
   本文件即新树的登录段施工图；derivation（STAGE1_WIRING
   §4）或手工 staging 均按此生成，不许靠 busybox 自带假设。
2. **登录段最小集五项**：`/etc/passwd`（单 root 锁定条目）、
   `/etc/shells`（定版为**显式带**，见 §3 二选一裁决）、
   `/root` 目录、`/bin/sh`、`/etc`+`/etc/onyx` 两级目录
   精确 0755。外加推荐项 `/etc/group`（§2.2，脚本不强制）。
3. **authorized_keys 不在 staging 内预置**：唯一钥源经
   `--authorized-keys` 注入为 0644（线 BS/CS）；staging
   预存任何 authorized_keys 即被拒（第二真源）。
   STAGE1_WIRING §2.1/§4.1 写的 0600 **已被 CH §3 推翻**
   （0644 保持：dropbear seteuid 后须可读、公钥非秘密），
   该文两处 0600 以本文件+CH 为准，原文不回改。
4. **合成实跑通过**（§5）：按 §2 造的合成 staging +
   临时 ed25519 钥，`assemble-initrd` 成功且 manifest
   `login_prerequisites` 四项齐全；删 passwd 负例 rc=2
   REJECT 且不产出文件。合成通过 ≠ dropbear 能登录，
   冒烟仍待 CH §6.3。

## 1. 现状对账（证据）

| 项 | 现状 | 依据 |
|---|---|---|
| stage1 登录形态 | root 公钥、dropbear :2222、`-s -g` 无 `-w`、`-D /etc/onyx` | `../../nixos/stage1/onyx-stage1-init.sh` T6a |
| 空钥门 | init 先查 `/etc/onyx/authorized_keys` 非空且 `ssh-`/`sk-` 开头，否则停泊不开 shell | 同上 fail-closed 段 |
| 打包断言 | 目录精确 0755+属主、passwd/shells/home/shell 全查，缺失拒组装、不合成 | 线 CS，`package-probe-image.py` `check_login_prerequisites`/`check_authorized_keys_dirs`，自测 75/75（本线复跑一致） |
| staging 树 | 仓库内不存在；STAGE1_WIRING §4.1 表无 passwd/shells/group/root 行 | 本线目录核查 2026-12-24 |
| 钥文件模式 | 注入 0644；STAGE1_WIRING 0600 为旧口径 | CH §3、线 BS；§0.3 裁决 |

## 2. staging 登录段定版清单

### 2.1 强制项（CS 脚本逐项断言，缺一拒组装）

| 路径 | 类型/模式/属主 | 内容定版 | 理由 |
|---|---|---|---|
| `/etc` | 目录 0755 root:root | — | dropbear `checkpubkeyperms` 逐级查；精确 0755 严于「组/其他不可写」，0700/0775 均拒 |
| `/etc/onyx` | 目录 0755 root:root | 只放 gadget 脚本；authorized_keys 由注入生成、不预置 | 同上；预置钥=第二真源被拒 |
| `/etc/passwd` | 普通文件 0644 root:root，30 B，SHA256 `79492b90…8efa` | 恰一行 `root:x:0:0:root:/root:/bin/sh`（含尾换行） | dropbear 查 `pw_uid/pw_dir/pw_shell`；密码字段只许锁定占位 `x/!/*`，空=无密码、哈希违背 key-only，均拒；重复用户/非 root uid-0/畸形行拒 |
| `/etc/shells` | 普通文件 0644 root:root，8 B，SHA256 `a769faef…ca8ec` | 恰一行 `/bin/sh`（含尾换行） | shell 合法性；§3 裁决显式带 |
| `/root` | 目录 0700 root:root | 空目录 | passwd home 须存在；0700 为本线定版（脚本只要求不可组/其他写；root home 无共享需求，取严） |
| `/bin/sh` | 可执行普通文件或相对 symlink（如 `-> busybox`） | busybox applet 链接形态随 §4.1 定版 | passwd shell 指向；绝对 symlink 被 staging 纪律拒 |

模式纪律：staging 生成端必须**显式 chmod 定版**，不得依赖
umask（CS 首跑即抓到 umask 使 passwd/shells 成 0660 被正确
拒绝）。derivation 生成时以 `install -m` 或等价方式逐项定模；
手工 staging 同理。脚本不静默 chmod、不合成缺失项——
报错即回 staging 修正，不放宽断言。

### 2.2 推荐项（脚本不强制，本线建议带）

| 路径 | 定版 | 理由/边界 |
|---|---|---|
| `/etc/group` | 0644 root:root，10 B，SHA256 `7a696fcf…be8`，内容 `root:x:0:`+换行 | gid 0 名称解析完整性（`initgroups`/提示符等）；dropbear 登录不以它为门，缺失不拒组装。带上成本为零、消除一类「未知是否需要」 |
| `/etc/dropbear/` | **不预置**；init 运行时 `mkdir -p`，host key 临时生成 | RAM-only 形态 host key 本就临时（指纹经 ACM 核对）；预置私钥违红线 |

### 2.3 明确不放

- `/etc/shadow`、`/etc/gshadow`：key-only + passwd 锁定占位
  已足够；shadow 出现只会引入密码面疑问，不放。
- 非 root 用户条目：stage1 探针形态只有 root 登录；
  日后改非 root 须连同 0644/passwd/开关整体复核（CH §5.3），
  不在本清单预埋。
- `/root/.ssh/authorized_keys`：第二派生路径，禁止
  （CH §2 已裁决不采用旧版回退形态）。
- 私钥、密码、telnet 相关文件：红线不变。

## 3. `/etc/shells` 二选一裁决：显式带

CH §5.2 留二选一（带且含 `/bin/sh`，或不带走默认表），
CS 脚本两种都接受并在 manifest 记录选择。本线定版
**显式带**，理由：

1. 默认表内容随 dropbear 构建/版本而变（`getusershell`
   默认集为编译期/库实现相关），探针镜像不应把登录成败
   押在未实测的默认表上；显式文件把行为钉死在镜像内。
2. manifest 记 `shells` 哈希而非 `absent (default table)`，
   探针日志可复核性更强。
3. 成本 8 B，无副作用：表内只有 `/bin/sh`，不扩大合法
   shell 面。

脚本保留「缺席放行」不回收（外国 initrd 验收兼容），
但 onyx 自产 staging 缺席即视为未按本定版施工。

## 4. 生成方式（derivation / 手工 staging 同口径）

1. 登录段文件为**静态定版内容**（§2 哈希即身份），由
   derivation 以字面量生成或从仓库模板复制；不从主机
   `/etc/passwd` 摘抄（防主机用户/哈希混入），不由脚本
   在组装期合成。
2. 建议模板落位（接线批次实施，本线未创建以免与
   derivation 设计双源）：`nixos/stage1/staging-login/`
   下 `etc/passwd`、`etc/shells`、`etc/group` 三文件 +
   生成端负责 `/etc`、`/etc/onyx`、`/root` 目录模式。
   模板入仓后其哈希须与 §2 一致，改内容须改本文件。
3. 组装命令形态不变：`assemble-initrd --staging <树>
   --authorized-keys <唯一钥源> --marker onyx-probe-1`；
   manifest `login_prerequisites`（passwd/shells 模式+哈希、
   root home 模式、两级目录模式）随探针日志归档。
4. 运行时注意：init 现只 `mkdir -p /etc/dropbear`，
   不触碰 `/etc/onyx` 模式（CH §3 要求，保持）；
   日后任何运行时 chmod/mkdir 触碰登录段路径，
   须先过本清单模式复核。

## 5. 合成实跑记录（2026-12-24，主机侧）

- 方法：`/tmp` 合成 staging（§2 全项 + 最小 `/init`、
  marker、`/bin/busybox` 占位文件、`bin/sh -> busybox`
  相对 symlink）+ `ssh-keygen` 临时 ed25519 钥作钥源，
  跑 `assemble-initrd --marker onyx-probe-1
  --authorized-keys <临时公钥>`；临时私钥/产物跑后删除，
  未入仓、未分发。
- 正例：rc=0，`verdict=ASSEMBLED_UNVERIFIED`；
  manifest `login_prerequisites` = passwd 0644/
  SHA256 `79492b90…8efa`、shells 0644/`a769faef…ca8ec`、
  root_home_mode `0o700`、key_dirs 两级 `0o755`，
  与 §2 定版逐项一致；钥注入 0644、指纹入 manifest，
  单钥警告（BD 建议双钥）正常出现。
- 负例：移除 `etc/passwd` 后同命令 rc=2 REJECT
  （`no /etc/passwd in initrd but key login packaged…`），
  不产出文件。
- 脚本自测复跑：75/75 PASS，与 CS 汇报一致。
- 证据等级：合成/静态。占位 busybox 非真二进制，
  未验 dropbear 启动、钥接受、shell 会话——CH §6.3
  loopback 冒烟（真 dropbear ≥2026.95 + `-h` 含 `-D` +
  0775 拒登日志文案 + sk 钥若定版）仍是登录成立的
  唯一主机侧关闭路径，本线不冒充。

## 6. 未关闭 / 接线批次清单

1. 模板文件实际入仓（§4.2 落位）或 derivation 字面量
   生成，二选一登记，避免双源。
2. dropbear 版本门 ≥2026.95 + `-D`/`DROPBEAR_SVR_PUBKEY_AUTH`/
   `DROPBEAR_SK_KEYS` 编译开关构建期断言（CH §2/§4）。
3. loopback 登录冒烟全套（CH §6.3），含本清单 passwd/
   shells 形态的真登录与 0775 负例。
4. 真实唯一钥源注入（用户动作，双钥建议）；在此之前
   组装只能用临时钥合成验证，产物 UNVERIFIED 禁刷。
5. STAGE1_WIRING 0600 两处与 §4.1 表缺行，留集成线
   append-only 同步（本线不改他人文档）。
6. 动态链接形态下 NSS 文件后端（`libnss_files` 等）
   是否需随行，待 busybox/dropbear 静态/动态定版时
   一并核（STAGE1_WIRING §4.1 已登记 loader+libc 面）；
   静态/musl 形态则无此面。本线未核，登记不预判。

探针 NO-GO、L0 冻结、空钥 fail-closed 均不变；
本清单全勾不产生任何设备动作授权。
