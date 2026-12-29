# ONYX-LINUX dropbear 源码自建评估

- 日期：2026-12-24（Asia/Shanghai）；并行线 EQ。
- 性质：**主机侧评估/设计 only。** 未碰设备，未碰共享看板，
  未下载源码包（任务约束：不下载大包；下文 2.3 MB 为上游
  目录页登记值，非本线实测），未编译、未安装、未改
  stage1 脚本/打包脚本/flake/构建输入，未注入真实公钥。
- 承接：[DROPBEAR_KEYS_2026-12-24.md](DROPBEAR_KEYS_2026-12-24.md)
  （线 CH）版本门与权限语义；
  [DROPBEAR_SMOKE_2026-12-24.md](DROPBEAR_SMOKE_2026-12-24.md)
  （线 EK）T5 三档冒烟与关闭口径；
  [STAGE1_WIRING_2026-12-24.md](STAGE1_WIRING_2026-12-24.md)
  stage1 derivation 中 `pkgs.dropbear` 的既有落点。
- 目标形态不变：`../../nixos/stage1/onyx-stage1-init.sh` T6a
  `dropbearkey -t ed25519` + `dropbear -p 2222 -s -g -r <host_key>
  -D /etc/onyx`，key-only、root 公钥登录、空钥 fail-closed。

## 0. 结论先行

1. **自建可行，且是当前解 T5 阻塞的最短路径，但只作
   逻辑冒烟与兜底，不替代 pin 产物。** 上游 2026.95
   tarball 仅约 2.3 MB（目录页登记），autoconf + GNU make
   单包构建、无外部服务依赖；本机有 gcc 13.3 / clang 23.1.8 /
   make（2026-12-24 实测），x86_64 同版本自建可直接喂
   EK 的 S-A/S-B，判定上限 `SMOKE_LOGIC_ONLY`。
2. **最终入 initrd 的二进制首选仍是 pin nixpkgs
   `pkgs.dropbear`（aarch64）**：与 flake pin
   `b0447f79471269529c92a48bdf402ffc87ed515c` 同源、
   derivation 可复现、SBOM 归属清晰。自建 aarch64 静态件
   只在「nix 长时间不可用且探针排期被 dropbear 单点卡住」
   时启用，且须走 §5 全部验收 + DECISION_LOG 登记，
   不得静默替换 pin 路线。
3. **自建三条硬约束**（任一不满足即停，不降级）：
   版本 ≥ 2026.95 且 `-h` 含 `-D`（CH §2/EK §1）；
   **必须 `--enable-bundled-libtom`**（§3，CVE-2026-146431
   修复主体在 libtomcrypt，系统库形态可能仍暴露）；
   源码包 SHA256 + 签名双验后才解包（§2）。
4. **本机现状缺口**：无 `nix`、无 qemu-aarch64、无
   aarch64 交叉工具链、无 musl 工具链（2026-12-24 实测
   `which` 均无命中）；apt 候选 2022.83-4 低于版本门，
   EK 已拒绝，本评估维持拒绝。x86_64 自建不缺任何前置，
   aarch64 自建缺交叉链（§4 路线 C）。

## 1. 路线对比

| 路线 | 产物 | 关闭什么 | 代价/风险 | 裁决 |
|---|---|---|---|---|
| A pin `pkgs.dropbear` aarch64 | 最终 initrd 件 | EK S-C 身份 +（可运行时）S-A/S-B | 依赖 nix 到位与求值；pin 内实际版本/开关未求值 | **首选（最终）** |
| B 上游 tarball 自建 x86_64 | 主机冒烟件，不入仓不入 initrd | EK S-A/S-B 逻辑（`-D`/钥解析/权限拒钥/DE 登录段） | 一次性构建登记；与最终件非同一二进制 | **推荐（解 T5）** |
| C 上游 tarball 交叉自建 aarch64 静态 | 兜底 initrd 件 | 无 nix 时的 stage1 SSH 通道 | 交叉链引入、静态 NSS 面、SBOM/复现自担、与 pin 件双轨 | 兜底，须决策登记 |
| D 发行版包（apt 2022.83-4） | — | 无（无 `-D`） | 版本门不过 | 拒绝（EK §0.1） |
| E stage1 改 OpenSSH | — | — | 体积/闭包远超 dropbear，initramfs 32 MiB 上限（contract 登记）承压；配置面与 stage2 混同 | 不采用 |
| F busybox 内置 | — | — | busybox 无 dropbear applet，此路不存在 | 不适用 |

路线 B 与 A 不冲突：B 先行把登录逻辑与 DE 登录段验真，
A 到位后只需补 S-C 身份登记 + 关键用例复跑（EK §2），
B 的用例矩阵与证据格式直接复用。

## 2. 源码获取与验真（执行批，本文不执行）

- 来源：上游发布目录 `dropbear-2026.95.tar.bz2`
  （2026-12-09 发布，目录页登记约 2.3 MB）+ 同目录
  `.asc` 签名与 `SHA256SUM.asc`。只从上游目录或其
  GitHub release 取，禁止第三方镜像转手件。
- 验真顺序：先验 `SHA256SUM.asc` 签名（Dropbear Signing
  Key，指纹须从上游主页独立渠道核对后登记，不从下载
  页面自证）→ 再比对 tarball SHA256 → 再验 `.asc`。
  二手登记值（FreeBSD ports distinfo，2026-12-24 检索）：
  SHA256 `931b8ed5e8f5493951af656bf0e52164e7cc49a073f8942fabb580472680ad36`，
  **仅作交叉核对线索**，与上游签名清单不一致时以上游
  为准并停批登记，不许「差不多」放行。
- 登记项：URL、下载时间、文件大小、SHA256、签名验证
  输出、验签公钥指纹。源码树不入仓（与 firmware 专有件
  同纪律：只登记哈希与来源，构建在仓外一次性目录）；
  产物二进制不入仓，哈希登记进冒烟证据包（EK §6）。
- 许可证：dropbear 为 MIT 风格宽松许可（随包 LICENSE
  为准，执行批登记原文哈希）；自建件若进 initrd（路线 C），
  许可证文本随 SBOM 登记，不构成再分发障碍，但探针件
  本就不分发（UNVERIFIED 禁刷纪律不变）。

## 3. 构建配置定版（路线 B/C 共用）

### 3.1 configure 层

```sh
./configure \
  --enable-bundled-libtom \
  --disable-zlib \
  --prefix=/nonexistent-onyx-smoke
```

- `--enable-bundled-libtom` **强制**：2026.95 的
  CVE-2026-146431（ECDSA 签名时序泄漏）修复主体在
  libtomcrypt；configure 默认「系统库可用则用系统库」，
  系统 libtomcrypt 未打补丁时即使 dropbear 本体升到
  2026.95 仍暴露。bundled 形态使版本门自包含，
  与 EK SMK-07 的「≥2026.95 才算过」口径一致。
  构建日志须留存 configure 输出的
  `Using bundled libtomcrypt and libtommath` 行作证据，
  无此行即停。
- `--disable-zlib`：stage1 探针流量极小，压缩无收益；
  去掉 zlib 依赖使静态件闭包最小化。代价：客户端须
  禁用压缩（OpenSSH 默认不请求压缩时无感；若客户端
  配置了 `Compression yes` 须在探针手册注明关闭）。
  若执行批实测发现兼容问题，回退为启用 zlib 并登记，
  不 silently 改。
- PAM：configure 默认不启用（`--enable-pam` 才开），
  保持默认关闭——stage1 key-only、无 PAM 栈，
  冒烟件与最终件同口径。构建日志登记 PAM 未启用。
- `--prefix` 指向不存在路径：防 `make install` 误装
  主机系统；冒烟直接用构建目录内 `./dropbear`、
  `./dropbearkey`，不 install。
- 静态（路线 C 追加）：新版用 `configure --enable-static`
  （旧 `make STATIC=1` 已被上游取代，执行批以 tarball 内
  INSTALL/CHANGES 原文为准核对选项名，选项不存在即停，
  不猜）。路线 B 动态链接主机 glibc 即可，静态与否
  不影响逻辑冒烟结论，但须登记 `ldd` 输出。

### 3.2 localoptions.h 层（首建保持默认，硬化另批）

- 自定义编译选项走构建目录 `localoptions.h`
  （上游自 2018.76 起的机制，默认值见 `default_options.h`），
  禁止直接改 `options.h`/`default_options.h`——改动面
  必须可枚举、可登记、可复现。
- **首建（路线 B 第一批）不写 localoptions.h**，用上游
  默认全功能形态验登录逻辑：`DROPBEAR_SVR_PUBKEY_AUTH`
  默认开（`-D` 存在的前提，CH §2）、密码认证代码在
  但运行时 `-s -g` 关闭。理由：先证明「上游默认 +
  stage1 参数」成立，再谈裁剪；裁剪与逻辑验证同批
  进行会使失败归因含糊。
- 硬化裁剪候选（第二批，逐项登记 + 复跑 EK 矩阵后
  才可进路线 C 产物）：
  - 关密码认证编译面（`ENABLE_SVR_PASSWORD_AUTH` 类
    开关以 2026.95 `default_options.h` 原文名为准）：
    注意 `-s`/`-g` flag 是否随之消失——stage1 脚本
    写死了 `-s -g`，若裁剪使 flag 不存在，脚本与构建
    必须同批改并复验，不许只改一边。
  - 关 X11/端口转发/agent 转发服务端面：探针只需
    shell 通道；但转发是排障手段，关前须确认探针
    手册不依赖（当前手册未定版，默认保留）。
  - `DROPBEAR_SK_KEYS`：与用户钥型定版绑定（CH §4）。
    用户定版用 sk 钥则必须开且冒烟 SMK-10 实跑；
    不用 sk 则登记「stage1 不支持 sk」进 manifest，
    且 BD 白名单 sk 两型在 stage1 侧的静默分叉
    须在钥注入时拦截提示。
  - 密码学算法裁剪（只留 ed25519 + curve25519 等）：
    体积收益小、兼容风险大，**不做**；host key 已定版
    ed25519（注意 2026.95 起 `dropbearkey` 默认钥型
    改为 ECDSA P-384，stage1 脚本显式 `-t ed25519`
    不受影响，冒烟命令同样必须显式写 `-t`）。
- multicall（`dropbearmulti` 单二进制 + argv0 分发）：
  体积最优形态，但 stage1 以 `dropbear`/`dropbearkey`
  两名调用，须以 symlink 形态进 staging 且打包断言
  认 symlink；收益（约一个二进制体积）对 32 MiB 上限
  非决定性。**首建不用**，路线 C 若体积超限再评估。

### 3.3 可复现与登记

- 构建环境登记：编译器版本（本机 gcc 13.3.0 /
  clang 23.1.8，执行批二选一并登记，不混用）、
  configure 完整命令行、localoptions.h 全文（首建为
  「无」）、构建目录外产物清单（`dropbear`、
  `dropbearkey` 大小 + SHA256 + `file` 输出）。
- 不追求与上游/nixpkgs 逐字节复现（工具链不同必然
  不同）；追求的是「同输入同命令可重建 + 哈希登记」，
  冒烟证据绑定具体哈希（EK §1 身份登记同口径）。

## 4. 路线 C 交叉构建缺口（兜底启用时）

- 工具链三选（均未在本机就位，引入须登记来源+哈希）：
  1. nixpkgs `pkgsCross.aarch64-multiplatform` /
     musl 形态——与路线 A 同源，到这一步不如直接走 A，
     仅当「nix 可用但 pin 求值卡住」时有意义；
  2. 发行版 `gcc-aarch64-linux-gnu` + 静态 glibc：
     **NSS 警告**——glibc 静态链接下 `getpwnam`/
     `getusershell` 等 NSS 调用可能 dlopen 共享库，
     initramfs 内无对应 `.so` 时行为降级（passwd 解析
     失败 = 登不进）。dropbear 登录强依赖 passwd/shells
     解析（CH §5），此形态必须 S-B chroot 实测通过
     才可信，不许凭「静态」二字宣称自包含；
  3. musl 交叉链（musl.cc 预构建或自建）：静态真自包含、
     NSS 为文件后端与 DE 登录段天然契合，是路线 C
     的技术首选；代价是引入一条仓外工具链供应链，
     来源/哈希/版本登记与 SBOM 归属自担。
- 验收追加项（在 EK 矩阵之上）：ELF machine=aarch64、
  interp 缺失（静态）或 loader 随行清单、体积登记并
  对照 initramfs 32 MiB 上限、qemu-aarch64 或原生
  builder 上 `-V`/`-h` + S-A 关键用例复跑。无 qemu/
  无原生环境时路线 C 产物只能记「身份登记齐全、
  运行未验」，**不得进探针镜像**——兜底路线不降低
  验收门，只换供应来源。

## 5. 执行批次与停止条件

| 批 | 内容 | 关闭口径 |
|---|---|---|
| EQ-1 | 取源码 + 双验（§2）+ 路线 B 首建（§3 默认形态）+ 身份断言（EK §1） | 二进制 ≥2026.95、`-h` 含 `-D`、bundled libtom 日志行在案 |
| EQ-2 | EK S-A 全矩阵（SMK-01..09、12） | 逻辑面 PASS 或 FAIL 分诊登记 |
| EQ-3 | EK S-B chroot staging（materializer 登录段 + 本批 dropbear/busybox 件） | DE 登录段真登录，判定 `SMOKE_LOGIC_ONLY` 上限 |
| EQ-4 | （条件批）硬化裁剪 localoptions + 矩阵复跑 | 裁剪面与 flag 面同批登记 |
| EQ-5 | （条件批）路线 C 交叉静态 + §4 验收 | 仅决策登记后启动 |

停止条件（任一命中记 BLOCKED，不降级执行）：源码验签/
哈希不一致；configure 无 bundled libtom 行；`-V` <2026.95
或 `-h` 无 `-D`；冒烟根祖先权限不合规（EK §3，
`/tmp` 与 workspace 下禁止）；需真实钥才能跑；
路线 C 无运行验证环境却要求进镜像。

## 6. 未关闭 / 边界

- pin 内 dropbear 实际版本与编译开关仍未求值（路线 A
  前置）；本评估不改变「最终件以 pin 为准」。
- 自建件与 pin 件的算法面/开关面差异未对账（pin 件
  到位后逐项比 `-h` 与功能面，差异登记进 S-C 证据）。
- busybox 件来源（S-B 前置）不在本评估范围，与
  dropbear 同为「主机冒烟件 vs pin 件」双轨纪律。
- 本评估不改变探针 NO-GO、L0 冻结、空钥 fail-closed、
  UNVERIFIED 禁刷；T5 即使以路线 B 关闭到
  `SMOKE_LOGIC_ONLY`，也不证明设备上 gadget/SSH
  通道成立，`SMOKE_PASS_T5` 仍需 S-C 身份齐全。

## 7. 来源

- 上游发布目录（2026.95 tarball/签名/SHA256SUM 登记）：
  http://www.ucc.asn.au/~matt/dropbear/
- 2026.95 安全修复与 bundled libtom 说明（oss-sec）：
  https://seclists.org/oss-sec/2026/q4/1091
- tarball SHA256 二手登记（FreeBSD ports distinfo）：
  https://cgit.freebsd.org/ports/commit/?id=fc4218108214b1108be57394d4211f1657a36b79
- 本机工具链/缺口实测：2026-12-24 主机 `which` + 版本
  输出（gcc 13.3.0、clang 23.1.8、make 在位；
  nix/qemu-aarch64/aarch64 交叉链/dropbear 均无）。
- 仓内承接文档见文首三链；stage1 调用形态以
  `../../nixos/stage1/onyx-stage1-init.sh` T6a 原文为准。
