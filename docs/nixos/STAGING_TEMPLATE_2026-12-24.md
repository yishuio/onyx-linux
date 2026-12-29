# ONYX-LINUX stage1 staging 登录模板入仓设计

- 日期：2026-12-24（Asia/Shanghai）；并行线 DL。
- 性质：**主机侧设计 only。** 未碰设备，未碰共享看板，未创建模板
  文件，未改任何构建输入（`nixos/flake.nix`、stage1 脚本、打包
  脚本均未改），未注入真实公钥。本文唯一新增即本文件。
- 承接：[STAGING_LOGIN_2026-12-24.md](STAGING_LOGIN_2026-12-24.md)
  （线 DE）§2 登录段定版清单、§4.2 模板落位建议、§6.1
  「模板入仓或 derivation 字面量生成二选一」未决项；
  [STAGE1_WIRING_2026-12-24.md](STAGE1_WIRING_2026-12-24.md)
  （线 BC）§4 probe-initramfs derivation 与批次 W1；
  [DROPBEAR_KEYS_2026-12-24.md](DROPBEAR_KEYS_2026-12-24.md)
  （线 CH）§3/§5；[KEY_INJECTION_2026-12-24.md](KEY_INJECTION_2026-12-24.md)
  （线 BD）唯一钥源纪律。
- 不关闭：模板实际入仓、materializer 实现、derivation 接线、
  dropbear 版本门与 loopback 冒烟、真实钥注入、探针 NO-GO。

## 0. 结论先行

1. **裁决 DE §6.1：模板文件入仓，但模板树本身不是完整契约。**
   采用「模板文件（内容真源）+ MANIFEST.tsv（路径/类型/模式/
   哈希契约）+ materializer（唯一生成端）」三件套；derivation
   字面量生成与手工复制均不作第二路径。理由见 §1：git 无法
   表达本清单的一半信息（空目录、0644/0755/0700 模式），
   只入仓三文件会把模式契约留给 umask，正是 CS 已抓到的
   0660 事故形态。
2. **模板只管登录段**：`etc/passwd`、`etc/shells`、`etc/group`
   三文件内容 + `etc`、`etc/onyx`、`root` 三目录模式。
   `authorized_keys`（唯一钥源注入）、`/bin/sh`（busybox
   derivation）、`/init`、gadget 脚本、dropbear、模块/固件
   均不在模板内（§2.3），模板不得长成第二棵 staging 树。
3. **生成端单路径**：拟新增 `scripts/materialize-staging-login.py`
   把模板物化进目标 staging；手工 staging 与未来
   `stage1/default.nix` derivation 调用同一脚本、同一清单，
   与 BC §4.3「组装只走 package-probe-image.py」同纪律。
   打包脚本不合成登录文件（CS 已定版）不变。
4. 本设计全勾不产生设备动作授权；产物仍 UNVERIFIED 禁刷，
   空钥 fail-closed、L0 冻结不变。

## 1. 方案比较与裁决依据

| 方案 | 内容真源 | 模式/空目录 | 评价 |
|---|---|---|---|
| A 仅模板树入仓，手工/`cp -r` 复制 | 模板文件 | 靠 checkout umask 与人工 chmod；`root/`、`etc/onyx/` 空目录 git 不保存，须 `.gitkeep` 占位且占位文件会进 staging 须再排除 | **否决**：模式契约无载体，CS 0660 先例即此形态；`.gitkeep` 污染面 |
| B derivation 字面量（`writeText`/`install -m` 写死内容） | `.nix` 表达式 | derivation 内可定模 | **否决为唯一路径**：内容藏在 Nix 表达式里不可直接 diff/哈希登记；无 nix 主机时手工 staging 无生成端，与 BC W1 前置（有 nix 才落地）耦合，登录段被 derivation 批次阻塞 |
| C 模板 + MANIFEST + materializer（**选定**） | 模板文件；MANIFEST 记模式与哈希 | materializer 逐项建目录/定模/验哈希，与 umask 无关 | 内容可审、契约可机检、手工与 derivation 共用生成端；代价是多一个脚本与清单同步纪律（§6） |
| D 打包脚本组装期合成 passwd/shells | 脚本常量 | 脚本可定模 | **已否决**（CS/DE）：缺失须拒绝以迫使 staging 施工显式化，不回退 |

git 事实面（设计前提，非本仓实测）：git 只保存可执行位，
不保存 0644/0755/0700 区分与空目录；checkout 模式受 umask
影响；文本文件有 CRLF 转换面（`core.autocrlf`/attributes）。
三文件均为定版字节（DE §2 哈希即身份），任一字节漂移
（多空行、CRLF、无尾换行）都应被哈希门抓住而非靠人眼。

## 2. 模板落位与清单定版

### 2.1 目录布局（落地批次 T1 创建，本线未创建）

```
nixos/stage1/staging-login/
  README.md          # 不安装：指向本文+DE，改内容流程（§6）
  MANIFEST.tsv       # 不安装：§2.2 契约，materializer 唯一清单
  .gitattributes     # 不安装：etc/* 与 MANIFEST.tsv 钉 eol=lf
  etc/
    passwd           # 30 B，内容见 DE §2.1
    shells           # 8 B
    group            # 10 B（DE 推荐项，本设计定版带，见 §2.2 注）
```

- 落位沿 DE §4.2 建议 `nixos/stage1/staging-login/`，与
  stage1 脚本同目录层级、与 flake 同源树；未来
  `stage1/default.nix` 以相对路径引用，不新增 flake input。
- `.gitattributes` 内容定版为两行（相对本目录）：
  `etc/* text eol=lf` 与 `MANIFEST.tsv text eol=lf`。
  它只是防 CRLF 的纵深，**不是**完整性依据——哈希门才是。
- 模板文件在仓内的 checkout 模式不作契约（可能 0644/0664
  随 umask）；契约模式只存在于 MANIFEST，由 materializer
  在目标 staging 上实现。仓内文件不得带可执行位。

### 2.2 MANIFEST.tsv 格式与定版行

格式：UTF-8/ASCII、LF、制表符分隔、首行表头、末行尾换行；
列为 `installed_path  type  mode  size  sha256  source`。
`installed_path` 为 staging 相对路径（无前导 `/`、无 `..`）；
`type` ∈ {`dir`,`file`}；`mode` 为四位八进制；dir 行
`size`/`sha256`/`source` 填 `-`。定版行（哈希为 DE §2 内容
本线复算全值）：

| installed_path | type | mode | size | sha256 | source |
|---|---|---|---|---|---|
| `etc` | dir | 0755 | - | - | - |
| `etc/onyx` | dir | 0755 | - | - | - |
| `etc/passwd` | file | 0644 | 30 | `79492b90d473e2387338ef1518dfbceb9e3392ae5740235a6696621e42218efa` | `etc/passwd` |
| `etc/shells` | file | 0644 | 8 | `a769faefd4d6187be0b7f25439217860168d3c8cb5b6b9e09b5943bef9dca8ec` | `etc/shells` |
| `etc/group` | file | 0644 | 10 | `7a696fcfba89a55a6d73fa1a03c7f071fad2141340027b17a25db249e26b9be8` | `etc/group` |
| `root` | dir | 0700 | - | - | - |

注：`etc/group` 在 DE 为推荐项（脚本不强制）；本设计定版
**带**，使模板成为 DE 清单的完整施工图、消除「带不带」
的逐次判断。日后若移除，须删 MANIFEST 行并同步 DE，
不得只删文件留清单悬空（materializer 对缺源 fail-closed）。

### 2.3 明确不在模板内

- `etc/onyx/authorized_keys`：唯一钥源经 `--authorized-keys`
  注入（BD/BS）；模板预置即第二真源，打包脚本拒绝。
- `bin/sh`、busybox applet 链接：busybox derivation 产物，
  形态（静态/动态、链接集）未定版（BC §4.1），模板不预埋
  symlink 占位。CS 断言只要求 staging 最终存在 `/bin/sh`。
- `init`、`etc/onyx/onyx-usb-gadget.sh`：stage1 脚本经
  contract 渲染后由 derivation/手工流程安装（BC W2）；
  模板只保证其父目录 `etc/onyx` 模式先行定版。
- `etc/shadow`、`etc/gshadow`、非 root 条目、`/root/.ssh/`、
  host key、私钥：DE §2.3 红线不变，模板与 MANIFEST
  均不得出现；materializer 对清单外目标路径一律拒绝。

## 3. materializer 设计（拟 `scripts/materialize-staging-login.py`）

纯标准库、无网络/设备访问，风格对齐既有脚本
（`--self-test` 输出 JSON、fail-closed、拒绝覆盖语义）。

### 3.1 CLI 形态

```
materialize-staging-login.py --dest <staging> [--template <dir>]
materialize-staging-login.py --check-only [--template <dir>]
materialize-staging-login.py --self-test
```

- `--template` 默认仓内 `nixos/stage1/staging-login/`
  （相对脚本位置解析）；显式传入时仍走全套校验。
- `--check-only` 只验模板+MANIFEST 自洽（源文件存在、
  哈希/大小/行格式、清单外文件清点），不写任何目标，
  供静态回归与 T1 落地验收。
- 输出 JSON：`verdict`（`MATERIALIZED_UNVERIFIED`/
  `CHECK_PASS`/`REJECT`）、逐项 `path/type/mode/sha256/
  action`（`created`/`already_present_identical`）、
  MANIFEST 自身 SHA256。退出码：成功 0、拒绝 2、输入损坏 1。

### 3.2 物化语义（fail-closed）

1. **预检全过才写**：MANIFEST 解析严格（表头逐字、列数、
   重复路径、绝对路径/`..`/反斜杠、未知 type、mode 非
   四位八进制均拒绝）；每个 file 源须为普通文件（symlink
   源拒绝）、大小与 SHA256 与清单逐字一致；模板目录内
   清单外文件（README/MANIFEST/.gitattributes 除外）拒绝，
   防模板悄悄长出第二 staging。
2. **目标冲突**：`--dest` 须存在且为目录（staging 根由
   调用方建，根模式不在 initrd 内、无契约）。目标文件
   已存在：字节+模式与清单全等才记
   `already_present_identical` 放行（幂等重跑），否则拒绝；
   目标目录已存在：模式须已精确等于清单（如 `etc` 0775
   直接拒绝、**不静默 chmod 修正**，沿 CS「回 staging
   修正不放宽」纪律），类型不符拒绝。
3. **创建定模**：新目录 `mkdir` 后立即 `chmod` 到清单模式
   （不受 umask 影响，顺序父先于子）；新文件写字节后
   `chmod 0644` 再回读验哈希+模式。属主不 chown（构建
   用户未必 root）；产品侧 uid/gid 由打包脚本 newc
   归一为 0（`package-probe-image.py` `build_newc` 实测
   形态），L3 对成品查属主——staging 文件系统属主不是
   契约面，文档与日志不得宣称 staging 已 root 拥有。
4. **失败回滚**：中途失败只删除本轮新建的路径（逆序），
   预存路径一律不动；回滚后仍报 REJECT 与失败项。
   预检阶段失败零写入。
5. **不做**：不生成/注入钥、不建 `bin/sh`、不 chmod
   清单外路径、不跟随 symlink、不写 MANIFEST/README
   进 staging。

### 3.3 自测清单（实现批次 T2，接入静态回归）

至少覆盖：umask 0077 与 0022 下物化模式逐项精确；
CRLF 篡改模板文件哈希拒绝；缺源/多文件/清单重复行/
路径穿越/未知 type 拒绝；目标预存 0775 `etc` 拒绝且
未被 chmod；目标预存异字节 passwd 拒绝；幂等重跑
全 `already_present_identical`；中途失败回滚只删新建；
`--check-only` 零写入；物化结果无 authorized_keys/
shadow/MANIFEST。变异自检（禁用模式断言副本须真 FAIL）
沿既有脚本纪律。回归接线只跑 `--self-test` 与
`--check-only`（无输入依赖），真实组装不进无输入回归。

## 4. 消费路径

### 4.1 手工 staging（无 nix 现状）

顺序定版：建空 staging → materializer 物化登录段 →
放入 `/init`、gadget 脚本、busybox/dropbear、`/bin/sh`
（各自来源与模式另行登记，安装动作不得改动
`etc`/`etc/onyx` 目录模式）→
`package-probe-image.py assemble-initrd --staging <树>
--authorized-keys <唯一钥源> --marker onyx-probe-1`。
CS 断言（目录 0755、passwd/shells/home/shell、钥注入
0644、L3 回读）是最终门；materializer 通过不替代它，
两者结论分别登记 manifest/探针日志。

### 4.2 derivation（BC W1 落地时）

- `stage1/default.nix` 以 store 路径引用模板目录与
  materializer 脚本，在 staging 生成阶段调用同一 CLI；
  不在 Nix 表达式里复制 passwd/shells 字面量（方案 B
  否决的直接后果），不在 derivation 内另写 chmod 清单
  （模式只在 MANIFEST 一处）。
- flake source 过滤风险登记：模板文件无扩展名
  （`etc/passwd` 等），若 W1 引入 `cleanSource`/
  `filterSource` 白名单，须显式放行 `staging-login/`
  全目录并以 `--check-only` 在 derivation 内复验，
  防「求值绿、模板被过滤、组装期才爆」。
- derivation manifest（BC §4.3）增记 MANIFEST.tsv
  SHA256 与 materializer 输出逐项表，与钥指纹、模块
  清单哈希并列；同输入两次构建 staging 登录段字节+
  模式一致为确定性验收子项。

## 5. 变更控制

- 改任一模板文件内容 = 同批改 MANIFEST 哈希/大小 +
  DE §2 定版表 + 本文 §2.2 表，三处不一致以
  `--check-only` 失败暴露，不许只改一处「先行」。
- passwd 的 home/shell、shells 内容、目录模式任一变更，
  触发 CH §5 登录前提复核（dropbear 语义面），不是
  纯文本改动；非 root 用户引入须整体复核（DE §2.3）。
- MANIFEST 新增行（新文件/目录）须先有设计登记说明
  来源与模式理由；materializer 不接受「清单先加、
  设计后补」的无登记行——评审面纪律，脚本只查自洽。
- 模板目录禁止放私钥、真实钥、设备标识、主机摘抄的
  passwd/group 片段（DE §4.1）；三文件内容为公开定版
  字节，可公开、可进研究包。

## 6. 落地批次与验收（未执行）

| 批次 | 内容 | 验收 |
|---|---|---|
| T1 | 创建 §2.1 模板三文件+MANIFEST+README+.gitattributes | 三文件哈希与 §2.2 逐字一致；`git status` 无模式/行尾意外；不改构建输入 |
| T2 | 实现 materializer + §3.3 自测 + 静态回归接线 | 自测全过+变异真失败；回归计数登记；`--check-only` 对 T1 模板 PASS |
| T3 | 合成 staging 端到端：materializer + 最小占位件 + 临时钥 `assemble-initrd` | 正例 manifest `login_prerequisites` 与 DE §5 口径一致；删 passwd/预存 0775 负例 rc=2；临时钥删除不入仓 |
| T4 | BC W1 derivation 消费模板（有 nix 后） | 求值/构建实测、source 过滤复验、确定性子项；选项名逐项复核不变 |
| T5 | dropbear ≥2026.95 loopback 冒烟（CH §6.3） | 真登录+0775 拒登文案；与模板批次解耦，不冒充 |

T1/T2 可在无 nix 现状先行且互不依赖共享看板；T3 依赖
T1+T2；T4 依赖 BC W1 前置（nix 主机、flake.lock）；
T5 依赖 dropbear 版本门定版。每批独立提交、独立回归。

## 7. 未关闭 / 风险

- 模板与 materializer 均未实现；本文哈希为 DE 定版内容
  复算值，T1 落地时须对仓内文件再验，不以本文代验。
- busybox/dropbear 形态、`/bin/sh` 链接集、动态链接
  NSS 面（DE §6.6）未定版，模板不预判。
- STAGE1_WIRING §2.1/§4.1 的 authorized_keys 0600 旧
  口径与 §4.1 表缺登录行，仍留集成线 append-only 同步
  （DE §0.3/§6.5），本文不改他人文档。
- 真实唯一钥源未注入（用户动作）；在此之前任何组装
  只能临时钥合成验证，产物 UNVERIFIED 禁刷。
- materializer 幂等放行 `already_present_identical`
  的边界：只认字节+模式全等，属主/时间戳不认也不查；
  若日后 staging 需属主契约，须另行设计不静默扩面。

探针 NO-GO、L0 冻结、空钥 fail-closed、DT 单发布
均不变；本设计不产生任何设备动作授权。
