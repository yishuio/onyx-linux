# ONYX-LINUX dropbear 版本冒烟准备（T5）

- 日期：2026-12-24（Asia/Shanghai）；并行线 EK。
- 性质：**主机侧准备/设计 only。** 未碰设备，未碰共享看板，
  未改 stage1 脚本、打包脚本、模板或构建输入，未下载/安装
  dropbear，未注入真实公钥，未执行登录冒烟。
- 承接：[DROPBEAR_KEYS_2026-12-24.md](DROPBEAR_KEYS_2026-12-24.md)
  （线 CH）§2 版本门、§3 权限检查、§6 验收清单；
  [STAGING_LOGIN_2026-12-24.md](STAGING_LOGIN_2026-12-24.md)
  （线 DE）登录段定版；
  [STAGING_TEMPLATE_2026-12-24.md](STAGING_TEMPLATE_2026-12-24.md)
  （线 DL）§6 批次 T5；
  [STAGING_T3_E2E_2026-12-24.md](STAGING_T3_E2E_2026-12-24.md)
  （线 EE）T3 合成端到端（占位件，未验真登录）。
- 目标形态：`../../nixos/stage1/onyx-stage1-init.sh` T6a 现写法
  `dropbearkey -t ed25519` + `dropbear -p 2222 -s -g -r <host_key>
  -D /etc/onyx`。冒烟只验证这组语义在主机 loopback/chroot
  成立，不产生设备动作授权。

## 0. 结论先行

1. **本机当前不能跑 T5**：2026-12-24 主机实测无 `dropbear`/
   `dropbearkey`/`dbclient`（仅 OpenSSH `ssh`/`ssh-keygen`
   9.6p1），无 `nix`、无 qemu-aarch64；发行版 apt 候选
   `dropbear-bin 2022.83-4`（未安装）**低于 2025.87、无
   `-D`，明确拒绝用作冒烟二进制**，不得为凑数安装。
2. **版本门定版不变**：执行二进制必须 `dropbear -V` 解析出
   版本 **≥ 2026.95** 且 `-h` 含 `-D`。2025.87–2026.94
   即使能登录也不算 T5 通过（权限检查回归，CH §2）；
   版本不可解析、只有字符串含糊匹配，一律 fail-closed。
3. **冒烟分三档，关闭口径不同**（§2）：S-A 主机 loopback
   只关 `-D`/钥解析/权限逻辑；S-B chroot 合成 staging
   关 DE 登录段（passwd/shells/home/shell）真登录；
   S-C aarch64 产物身份（pin 二进制哈希/ELF/动态面，
   能原生或 qemu 运行则加跑 `-V`/`-h`/登录）。
   **T5 关闭 = S-B 通过 + S-C 身份登记齐全**；只有 x86_64
   同版本二进制时记 `SMOKE_LOGIC_ONLY`，不得宣称 stage1
   SSH 已验证。
4. **冒烟目录不能放 `/tmp` 或 workspace 下**（§3，本线
   主机实测新登记）：dropbear 逐级查 authorized_keys
   祖先目录组/其他可写，本机 `/tmp` 为 1777、
   `~/workspace` 为 2770（组可写），`-D` 指向其下会
   被正确拒钥且易误判为钥/版本问题。冒烟根须放在祖先
   全为 root 属主、非组/其他可写的路径（如 `/root` 下
   一次性目录，0700），执行前逐级 `stat` 登记。

## 1. 执行二进制获取与身份登记（执行批前置）

优先级与拒绝项：

| 来源 | 用途 | 要求 |
|---|---|---|
| pin nixpkgs `pkgs.dropbear`（aarch64） | S-C 首选、最终产物 | 登记 nixpkgs rev、store/derivation 路径、`dropbear`+`dropbearkey` SHA256、大小、`file`/`readelf -h` machine=aarch64、interp/动态库清单（静态则登记静态证据） |
| 同版本（≥2026.95）上游源码主机自建 x86_64 | 仅 S-A/S-B 逻辑冒烟 | 登记源码版本、tarball 来源+SHA256、configure/编译开关（尤其 `DROPBEAR_SVR_PUBKEY_AUTH`、`DROPBEAR_SK_KEYS`）、构建命令；产物不入仓、不进 initrd |
| 发行版包 | 仅当候选 ≥2026.95 时考虑 | 本机现候选 2022.83-4 拒绝（§0.1）；日后候选变化须重新登记版本与来源，不沿用本结论 |

身份断言（任一失败即停，不进入登录用例）：

1. `dropbear -V` 合并 stdout+stderr 捕获，原文登记；
   以正则提取 `v?(\d+)\.(\d+)` 后按数值元组比较
   `>= (2026, 95)`，禁止字符串比较、禁止「含 2026 即过」。
2. `dropbear -h` 原文登记，须含 `-D` 行；同时核对
   `-F`（前台）、`-E`（日志到 stderr）、`-s`、`-g`、
   `-r`、`-p` 形态与 §4 命令一致，缺一即停并登记，
   不临时改用未登记 flag 绕过。
3. `dropbearkey -t ed25519 -f <临时 host_key>` 成功，
   `dropbearkey -y -f <host_key>` 指纹登记；host key
   只在冒烟根内临时生成，跑后删除，禁止复用/入仓。
4. aarch64 二进制在 x86_64 主机不能直接执行时，
   `-V`/`-h` 以 qemu-user/native builder 实跑为准；
   只做 `strings` 找版本号不算版本断言通过。

## 2. 三档冒烟与关闭口径

| 档 | 形态 | 关闭什么 | 不关闭什么 |
|---|---|---|---|
| S-A loopback | 主机进程，`-D <冒烟根>/etc/onyx`，登录用户为执行主机 root（host passwd/shells） | `-D` 目录语义、注释/双钥解析、权限拒钥文案、错钥/无钥拒绝、`-s -g` key-only | DE staging 登录段、aarch64/NSS/动态链接、设备 gadget/UDC |
| S-B chroot staging | 合成 staging（materializer 登录段 + 真 busybox/dropbear 件）chroot 内启动，路径即 `/etc/onyx` | DE §2 清单真登录：passwd 单 root 行、`/etc/shells` 显式 `/bin/sh`、`/root` 0700、钥 0644、两级目录 0755 | 内核/init/gadget、aarch64 若用 x86 件、真实唯一钥源 |
| S-C 产物身份 | pin aarch64 二进制登记（§1）；可运行则复跑 S-A 关键用例 | 最终入 initrd 二进制与冒烟对象同一性、ELF/体积/动态面 | 设备上熵源、ttyGS0、NCM 通道 |

S-B 前置细节（执行批逐项登记，不预判）：chroot 内须有
`/bin/sh`（busybox 相对 symlink 形态同 DE）、
`/dev/null`（及按实测需要的 urandom/pts 节点，冒烟根内
新建、跑后删除）、动态链接时的 loader+libc 与 NSS 文件
后端（glibc 形态下 `libnss_files`/`nsswitch.conf` 是否
随行以实测为准，DE §6.6）；静态/musl 形态登记无此面。
禁止 bind-mount 主机 `/etc` 冒充 staging——那会把 S-B
降级为 S-A 且不自知。

## 3. 冒烟根与祖先权限（本线实测登记）

CH §3：`checkpubkeyperms` 从 authorized_keys 逐级向上查
到 home（含），路径在 home 之外查到根（`/` 本身不查）；
每级属主须 root 或登录用户且组/其他不可写。本机
2026-12-24 实测：

| 路径 | 模式/属主 | 作冒烟祖先 |
|---|---|---|
| `/`、`/etc`、`/home` | 0755 root:root | 可 |
| `/tmp` | 1777 root:root | **不可**（其他可写；sticky 不豁免该检查） |
| `/home/hatch`、`~/workspace` | 2770（组可写） | **不可**（组可写即拒） |
| `/root` | 0700 root:root | 可（root 登录可读；非 root 登录形态不适用，另行设计） |

执行纪律：冒烟根建在 `/root/onyx-dropbear-smoke-<随机>`
（0700），其下 `etc`/`etc/onyx` 精确 0755、
`authorized_keys` 0644、属主 root；启动前对
`/`→冒烟根→`etc`→`etc/onyx`→钥文件逐级 `stat`
登记进证据。任一级不合规先修冒烟根，不许改 dropbear
参数、不许放宽断言。S-B chroot 内祖先即 staging 内
路径，同表口径复查。

## 4. 启动与客户端形态（与 stage1 对齐 + 登记偏差）

服务端（S-A 示例形态，S-B 在 chroot 内同形）：

```sh
dropbear -F -E -p 127.0.0.1:22222 -s -g \
  -r <冒烟根>/etc/dropbear/dropbear_ed25519_host_key \
  -D <冒烟根>/etc/onyx
```

- 与 stage1 相同：`-s -g`、`-r` ed25519 host key、
  `-D` 绝对目录、key-only、无 `-w`（root 公钥登录）。
- 登记偏差（仅冒烟）：`-F -E` 前台+stderr 日志便于
  捕获拒钥文案；绑定 `127.0.0.1` 且端口用 22222
  （避开 stage1 2222 与主机既有服务，启动前查端口
  空闲，占用则换端口并登记）；**禁止绑定 0.0.0.0**。
- 进程纪律：记录自有 PID、超时上限、每用例日志分段；
  清理只杀自有 PID，禁止按名批量杀进程。

客户端（OpenSSH，禁止密码回退掩盖失败）：

```sh
ssh -T -p 22222 \
  -o BatchMode=yes -o IdentitiesOnly=yes \
  -o PreferredAuthentications=publickey \
  -o PasswordAuthentication=no \
  -o StrictHostKeyChecking=yes \
  -o UserKnownHostsFile=<冒烟根>/known_hosts \
  -o ConnectTimeout=5 -i <临时私钥> \
  root@127.0.0.1 'echo ONYX_SMOKE_OK; id; pwd'
```

`known_hosts` 由 §1.3 指纹核对后写入（不许
`StrictHostKeyChecking=no` 冒充通过）；正例判据为
rc=0、输出含 `ONYX_SMOKE_OK` 且 `id` 为 uid=0。
临时钥对在冒烟根内 `ssh-keygen` 生成、跑后整目录
删除，私钥/指纹不入仓（指纹可登记于证据，钥本体不）。

## 5. 用例矩阵（执行批逐项跑，缺项记 BLOCKED 不记 PASS）

| ID | 用例 | 期望 |
|---|---|---|
| SMK-01 | 版本/flag 身份断言（§1） | ≥2026.95、`-h` 含 `-D`，原文登记 |
| SMK-02 | 正例：注释行+空行+双 ed25519 公钥（真源形态），第一把登录 | rc=0，标记+uid=0（CH §4 注释容忍实证） |
| SMK-03 | 第二把钥登录 | rc=0（双钥形态，BD 建议） |
| SMK-04 | 错钥（未登记临时钥） | rc≠0，服务端日志记认证失败，无 shell 输出 |
| SMK-05 | 无钥（`IdentitiesOnly` 且无 `-i`） | rc≠0；不出现密码提示（BatchMode+禁密码） |
| SMK-06 | `etc/onyx` 改 0775 后正例钥登录 | rc≠0，日志命中 `must be owned by user or root, and not writable by group or others`（CH §3 文案）；恢复 0755 后复登成功 |
| SMK-07 | `authorized_keys` 改 0664 后登录 | rc≠0 同文案——此例区分 ≥2026.95 与 2025.87–94 回归版；恢复 0644 后复登成功 |
| SMK-08 | `etc` 改 0775 后登录 | rc≠0 同文案；恢复后复登成功 |
| SMK-09 | options 前缀行（`command=`）作唯一钥行 | 该行不被接受为普通登录（BD 禁令实证面）；不得执行命令后冒充正例 |
| SMK-10 | sk- 钥（仅当用户定版用 sk） | 有真实 sk 钥+认证器才跑；无条件记 BLOCKED 并在 manifest 登记 stage1 sk 支持状态（CH §4），禁止合成假 sk 行记 PASS |
| SMK-11 | S-B chroot 正例+SMK-06 负例复跑 | 同 SMK-02/06 期望，且 shell 为 staging `/bin/sh`、home `/root` |
| SMK-12 | 清理复核 | 服务进程退出、端口释放、冒烟根整目录删除、仓内检索临时钥注释零命中 |

每例登记：命令形态（脱敏：不含私钥内容）、rc、客户端
输出摘要、服务端日志对应行、模式变更前后 `stat`。
负例只改模式不改内容，恢复后必须复登成功才算该例
闭合——只拒不恢复无法区分「权限拒钥」与「服务已死」。

## 6. 判定词与证据包

- `SMOKE_PASS_T5`：SMK-01..09、11、12 全过（SMK-10
  按定版适用性过或 BLOCKED 登记）+ S-C 身份登记齐全。
- `SMOKE_LOGIC_ONLY`：仅 x86_64 同版本二进制 S-A/S-B
  通过，aarch64 身份/运行未闭合。
- `SMOKE_FAIL`：任一正例失败或负例未拒（含 0664 被
  接受，指向版本回归）；保留日志，先分诊版本/祖先
  权限/钥形态，不改 stage1 脚本掩盖。
- `SMOKE_BLOCKED`：无合格二进制（本机现状）、无 nix/
  qemu 且无同版本自建、sk 条件缺失等；写明缺什么。

证据包（执行批产出，本文不预造）：二进制身份表（§1）、
`-V`/`-h` 原文、祖先 `stat` 表、用例矩阵实测表、
服务端日志摘录、清理复核。证据只登记哈希/指纹/
模式/文案，不含私钥、真实公钥全文、设备标识。

## 7. 未关闭 / 停止条件

- 本机无合格 dropbear（§0.1）为当前唯一硬阻塞；
  获取路径二选一（pin nix 构建 / 同版本源码自建）
  属执行批，须按 §1 登记来源与哈希，不默认下载。
- pin 内 dropbear 实际版本与编译开关仍未求值；
  aarch64 运行面、NSS 面、熵源阻塞（host key 生成
  耗时）待 S-B/S-C 实测。
- 停止条件：版本 <2026.95 或 `-h` 无 `-D`、祖先权限
  不合规且无法在 `/root` 下建根、端口只能绑非
  loopback、需真实钥才能跑——任一命中记 BLOCKED，
  不降级执行。
- 本准备不改变探针 NO-GO、L0 冻结、空钥 fail-closed、
  UNVERIFIED 禁刷；T5 通过也只关主机登录逻辑，
  不证明设备上 gadget/SSH 通道成立。
