# ONYX-LINUX dropbear `-D` 语义核对

- 日期：2026-12-24（Asia/Shanghai）；并行线 CH。
- 性质：**主机侧只读核对。** 未碰设备，未碰共享看板，未改
  stage1 脚本/打包脚本/构建输入。证据为上游手册 + 上游源码
  文本（OSS-Fuzz 覆盖报告内嵌的 `src/svr-authpubkey.c`，
  报告生成 2026-12-07）+ 发行注记；本机无 dropbear 二进制，
  **未做运行时实测**，登录成功与否仍待接线批次主机冒烟。
- 关闭对象：[KEY_INJECTION_2026-12-24.md](KEY_INJECTION_2026-12-24.md)
  §1「`-D` 目录语义仍未核实」、§3 注释行容忍、§8 第 5 项的
  文本核对部分；`../../nixos/stage1/README.md` 未知项同项。
  运行时实测部分不关闭（§6 清单）。

## 0. 结论先行

1. **stage1 现写法正确**：`dropbear -D /etc/onyx` 读取的正是
   `/etc/onyx/authorized_keys`。`-D` 参数是**目录**，文件名
   固定拼 `authorized_keys`（源码 `authorized_keys_filepath()`：
   `snprintf("%s/%s", dir, "authorized_keys")`）。与 BD 真源派生
   路径、打包脚本注入路径三方一致，无需改脚本、无需第二份钥。
2. **版本门是硬条件**：`-D` 是 dropbear **2025.87**
   （2025-03-05）才新增的 server flag。更旧版本不认识该选项，
   stage1 将起不来 SSH（探针通道死、但不开无认证 shell，
   属 fail-closed 方向的失败）。接线批次必须断言
   `dropbear -V` ≥ 2025.87 且 `-h` 含 `-D`，建议直接
   ≥ 2026.95（见 §2 权限检查回归）。
3. **注释行容忍已证**（源码依据）：`#` 注释行、空行、行首
   空白均被跳过。BD §3「字节相等、注释可保留」成立，
   不需要剥注释派生规则。
4. **权限面与现注入兼容，但有一处打包缺口**：文件 0644
   root + 目录 0755 root 满足 dropbear 检查；但打包脚本对
   staging 中**预存**的 `etc`/`etc/onyx` 目录模式不校验
   （只在缺失时以 0755 新建），L3 也只查文件模式。
   若 staging 目录是 0775，dropbear 会拒登录而组装期全绿
   ——接线批次须补目录模式断言（§3）。

## 1. `-D` 语义（手册 + 源码）

| 项 | 语义 | 依据 |
|---|---|---|
| 参数 | authorized_keys 所在**目录**，非文件路径 | 手册 `-D authorized_keys_dir`；源码拼 `dir + "/" + "authorized_keys"` |
| 默认值 | `~/.ssh` | 手册；源码 `svr_opts.authorized_keys_dir = "~/.ssh"` |
| `~/` 展开 | 以**登录用户 passwd 的 home 目录**（`pw_dir`）展开，不是 `$HOME` 环境变量 | 源码 `expand_homedir_path_home(dir, ses.authstate.pw_dir)` |
| 绝对路径 | 原样使用，不依赖 home | 同上；stage1 `-D /etc/onyx` 即此形态 |
| 尾斜杠 | `-D /etc/onyx/` 拼出双斜杠，POSIX 等价，无害；现写法无尾斜杠，保持 | 源码拼接式推导 |
| 相对路径 | 相对 dropbear 进程 cwd，stage1 cwd 未定版——**禁止**，只许绝对路径 | 源码无绝对化处理 |
| 重复 `-D` | 未核（推定后者覆盖）；现脚本只给一次，不依赖此语义 | 未验证 |

## 2. 版本门

- `-D` 引入：2025.87 发行注记「Add -D server flag to specify
  authorized_keys directory」。2024.86 及更旧**没有**此选项；
  旧版对未知选项的处置（退出/忽略）本线未实测，按「起不来」
  保守登记——无论哪种，旧版都读不到 `/etc/onyx/authorized_keys`
  （只读 `~/.ssh/authorized_keys`），探针 SSH 必死。
  备选「旧版改放 root 的 `~/.ssh/`」会引入第二派生路径，
  **不采用**；以版本断言关闭。
- 权限检查回归：2025.87–2026.94 只查父目录、不查
  authorized_keys 文件本身，2026.95 修复。现注入 0644 本就
  合规，该回归对 onyx 无实际暴露，但版本下限建议直接定
  **≥ 2026.95**，与 nixpkgs 现行版对齐（nixpkgs 于
  2026-12-10 合并 dropbear 2026.95，二手记录）。
- flake pin `b0447f79…` 为 2026-12-24 记录的 nixpkgs HEAD，
  按时间推定内含 ≥2025.87 的 dropbear，但**未求值、未实测**，
  不得据此宣称版本已满足；接线批次构建期断言：
  `dropbear -V` 版本 ≥ 2026.95（或至少 ≥2025.87 并登记
  理由）+ `-h` 输出含 `-D`。编译期开关
  `DROPBEAR_SVR_PUBKEY_AUTH` 关闭时 `-D` 同样不存在，
  `-h` 断言一并覆盖。

## 3. 权限检查（`checkpubkeyperms`）

源码行为（2026-12 报告版）：

- 从 authorized_keys 文件起**逐级向上**检查每个路径分量，
  直到登录用户 home 目录（含）为止；路径在 home 之外时
  检查到根为止（`/` 本身不查）。stage1 路径
  `/etc/onyx/authorized_keys` 实际被查三级：文件、
  `/etc/onyx`、`/etc`。
- 每级要求：属主为 root 或登录用户，且**组/其他不可写**
  （`S_IWGRP|S_IWOTH` 任一置位即拒）。可读/可执行不查
  模式位本身，但下条使可读性成为实际要求。
- 多用户构建下，检查与打开文件时进程 `seteuid` 到登录
  用户。因此文件须对**登录用户可读**：现注入 0644 root
  满足 root 与非 root 登录两种形态；若改 0600 root，
  非 root 登录（如 stage2 的 `onyx` 用户形态搬到 stage1）
  将读不到钥。**0644 保持不变**（公钥非秘密，BD §2）。
- 拒绝时只记一行日志（`must be owned by user or root, and
  not writable by group or others`），客户端只见认证失败
  ——探针现场若 SSH 拒钥，先查三级模式/属主，不要先怀疑钥。
- **打包缺口**（§0.4）：`scripts/package-probe-image.py`
  `inject_authorized_keys` 对预存 `etc`/`etc/onyx` 只查
  「是目录」，不查模式；L3 只查文件 0644。接线批次补：
  两级目录模式断言（组/其他不可写，建议精确 0755）+
  属主断言（newc 构造为 uid 0，外国 initrd 须实查）。
  同理 stage1 运行时若有脚本 `chmod`/`mkdir -p` 触碰
  `/etc/onyx`，不得放宽模式（现 init 脚本未触碰，保持）。

## 4. 行解析（与 BD §2 格式规范对账）

- 注释/空行/行首空白：跳过（`checkpubkey_line` 先比算法名，
  不匹配则跳空白与 `#` 注释）。真源注释行可原样派生。
- 行长：现源码 `MIN_AUTHKEYS_LINE 10` /
  `MAX_AUTHKEYS_LINE 3000`，超限行被跳过（不是整文件拒绝）；
  BD 白名单钥型行长远低于此，无冲突。行数上限
  `MAX_AUTHKEYS_LINE_COUNT` 具体值未核，双钥形态无风险。
- 算法名后须恰为单个空格 `' '`（tab 分隔会被拒）；
  BD L1 校验器已拒绝 tab/双空格，口径一致且更严，保持。
- restrictions/options：dropbear **支持子集**
  （`no-port-forwarding`、`no-agent-forwarding`、
  `no-X11-forwarding`、`no-pty`、`restrict`、
  `permitopen=`、`permitlisten=`、`command=`），
  未知 restriction 的整行钥被忽略。BD §2 禁止 options
  前缀的理由因此成立且更具体：`command=` 在 stage1
  会被真实执行，不是无害分叉。禁令保持。
- 钥型：手册列 Ed25519/RSA/ECDSA；sk- 钥（ecdsa-sk/
  ed25519-sk）自 2022.82 起 server 支持，编译开关
  `DROPBEAR_SK_KEYS`。BD 白名单含 sk- 两型——若 pin 的
  nixpkgs dropbear 未编 SK 支持，sk 钥在 stage1 登不进
  而 stage2 OpenSSH 可以，属静默分叉；接线冒烟须含
  一把 sk 钥（若用户定版用 sk）或在 manifest 登记
  「stage1 不支持 sk」。证书型手册未列，BD 拒绝保持。
- comment 首词进 `SSH_PUBKEYINFO` 环境变量（字符集
  `a-zA-Z0-9.,_-+@`，不合规只丢弃该变量不拒钥）。
  BD comment 建议 `user@host` 形态与此兼容。

## 5. `-D` 之外仍须满足的登录前提（登记，非本线关闭）

`-D` 只解决「钥文件在哪」。以下任一不满足，钥对了也登不进，
接线批次 staging 清单须逐项落实：

1. **passwd 条目**：登录用户须有 `/etc/passwd` 条目
   （dropbear 查 `pw_uid/pw_dir/pw_shell`）。stage1 现
   staging 清单未见 passwd 项——root 条目
   （shell `/bin/sh`，busybox）须显式进 initrd，
   不得假设 busybox 自带。
2. **shell 合法性**：用户 shell 须在 `/etc/shells` 中，
   或该文件不存在时为系统默认 shell 之一；否则
   「invalid shell, rejected」。initrd 若带 `/etc/shells`
   须含 `/bin/sh`，或干脆不带（走默认表）——二选一登记。
3. **root 登录开关**：现脚本 `-s -g`（禁密码、禁 root
   密码）且无 `-w`，root 公钥登录允许，与探针形态一致；
   若日后改非 root 登录，§3 的 0644 与 passwd 条目
   随之复核。
4. home 目录存在性：`-D` 绝对路径使钥读取不依赖 home，
   但会话 `HOME`/chdir 行为未核；root home 指向
   存在目录（如 `/root`，initrd 内建）登记为 staging 项。

## 6. 接线批次验收清单（未执行）

1. 构建期：`dropbear -V` ≥ 2026.95（或 ≥2025.87+登记）、
   `-h` 含 `-D`；aarch64 ELF、体积登记（STAGE1_WIRING 既有项）。
2. 打包期：补 `etc`/`etc/onyx` 目录模式+属主断言（§3 缺口），
   合成负例含 0775 目录被拒。
3. 主机冒烟（loopback，非设备）：临时目录作 `-D`，
   真源形态文件（含注释行+双钥）公钥登录成功；
   目录改 0775 后登录被拒且日志命中 §3 文案；
   sk 钥一把（若定版用 sk）；错钥/无钥被拒。
   冒烟通过前，stage1 SSH 仍为**未验证**。
4. staging 清单补 §5 四项（passwd/shells/root 开关/home）。

## 7. 来源

- dropbear(8) 手册（Debian testing）：
  https://manpages.Debian.org/testing/dropbear-bin/dropbear.8.en.html
- 上游源码 `src/svr-authpubkey.c`（OSS-Fuzz 覆盖报告内嵌，
  2026-12-07 生成）：
  https://storage.googleapis.com/oss-fuzz-coverage/dropbear/reports/20261207/linux/src/dropbear/src/svr-authpubkey.c.html
- `-D` 引入与权限回归：上游 CHANGES 转载与 2026.95
  发行注记（oss-sec）：
  https://seclists.org/oss-sec/2026/q4/1091
- sk- 钥支持引入（2022.82 发行注记）：
  https://www.mail-archive.com/dropbear@ucc.asn.au/msg01957.html

## 8. 未关闭

- pin 内 dropbear 实际版本与编译开关（无 nix 求值）；
  主机冒烟未跑（本机无 dropbear）；旧版未知选项处置未实测
  （以版本门规避，不需关闭）；`MAX_AUTHKEYS_LINE_COUNT`
  与重复 `-D` 语义未核（现形态不依赖）。
- 本核对不改变探针 NO-GO、空钥 fail-closed、真源未注入
  现状；stage1 脚本一行未改——现写法经核对正确，
  改动需求只在打包目录断言与 staging 清单（接线批次）。
