# ONYX-LINUX 公钥单点注入设计

- 日期：2026-12-24（Asia/Shanghai）；并行线 BD。
- 性质：**主机侧设计 only。** 未碰设备，未改任何构建输入
  （`authorized-keys.nix`、`configuration.nix`、stage1 脚本、打包脚本
  均未改），未碰共享看板。本文关闭的是设计口径，不是实现；
  实现属 FLAKE_RECHECK §6 接线批次，依赖 stage1 进 flake（P1-A）
  与有 nix 主机求值验证。
- 前置：`INITRAMFS_USB_DESIGN.md` §3（注入路径 A 首选、禁止项、
  构建断言清单）、`FLAKE_RECHECK_2026-12-24.md` P1-B（公钥双来源）、
  `nixos/README.md`（指纹入 manifest 待实现）。

## 0. 结论先行

1. **唯一真源 = 一个纯文本文件** `nixos/hosts/onyx-minimal/authorized-keys.txt`
   （提议名，未创建）：一行一把 OpenSSH 公钥。stage2（flake）、
   stage1（initrd 内 `/etc/onyx/authorized_keys`）、探针打包脚本
   三个消费者全部由它派生，禁止任何一处手写第二份。
2. 选纯文本而非继续用 `.nix` 列表作真源：三个消费者里两个
   （dropbear、打包脚本）天然吃文本；nix 侧读文本拆行是单向
   派生，反之让 shell/Python 解析 nix 表达式是脆弱方向。
   现 `authorized-keys.nix` 在迁移批次删除或降为转发层（二选一，
   §7），不得与 `.txt` 并存为双真源。
3. **空钥 fail-closed 在四层重复**（真源校验、flake 断言、打包
   脚本、stage1 运行时），任一层单独失效不产出无登录路径镜像；
   现有两层（flake 断言、stage1 运行时门）保持不弱化。
4. 公钥指纹（`ssh-keygen -lf` 口径 SHA256）+ 真源文件哈希进
   构建 manifest，探针日志模板的镜像哈希登记旁加指纹登记；
   换钥 = 改真源一处 + 重建，旧镜像指纹与新真源不一致即视为
   过期产物，不得上机。

## 1. 现状：双来源断点（文本实测）

| 消费者 | 现来源 | 校验现状 |
|---|---|---|
| stage2 OpenSSH（用户 `onyx`，:22） | `authorized-keys.nix` 列表（故意为空）→ `configuration.nix` 断言非空 + `ssh-`/`sk-` 前缀 → `openssh.authorizedKeys.keys` | 求值期 fail-closed ✅；仅前缀检查，不解析钥体 |
| stage1 dropbear（:2222） | initrd 内 `/etc/onyx/authorized_keys` 文件（组装时人工放入，flake 外） | 运行时门：非空 + `grep -qE '^(ssh-\|sk-)'`，否则 park 不开无认证 shell ✅ |
| 探针 initrd 打包 | `scripts/package-probe-image.py --require-authorized-keys` 查 initrd 内任一 `authorized_keys` 结尾条目非空 | 组装期 fail-closed ✅；不核对内容与 stage2 是否同一把钥 |

断点（P1-B）：同一把钥须人工注入两处、无指纹一致性机制；
空钥状态下 flake 求值即失败，探针 initrd 本就不经 flake 产出
（须在探针文档明示，FLAKE_RECHECK §3.2 已登记）。
另：stage1 `dropbear -D /etc/onyx` 的 authorized_keys 目录语义
仍未核实（线 A 遗留），本设计只定文件位置 `/etc/onyx/authorized_keys`，
dropbear 实际读取路径须在接线批次以 dropbear 版本手册/实测关闭，
不得假设 `-D` 即指向该文件。

## 2. 真源格式规范

`authorized-keys.txt`（UTF-8/ASCII，一行一钥）：

- 允许行型：公钥行、空行、`#` 注释行。公钥行格式
  `<type> <base64> [comment]`，与 OpenSSH `authorized_keys` 一致。
- 允许 type（白名单，新增须改本文并记理由）：
  `ssh-ed25519`、`sk-ssh-ed25519@openssh.com`、
  `ecdsa-sha2-nistp256/384/521`、`sk-ecdsa-sha2-nistp256@openssh.com`。
  `ssh-rsa` 默认拒绝（弱算法面 + dropbear 支持差异未核）；
  证书型 `*-cert-v01@openssh.com` 默认拒绝（CA 信任模型未设计，
  不得顺手引入）。
- **禁止 options 前缀**（`command=`、`from=`、`environment=` 等）：
  真源只表达「谁能登」，不表达「登进来执行什么」；options 会让
  stage1 dropbear 与 stage2 OpenSSH 的语义分叉（dropbear 对
  options 支持子集未核），且是静默后门面。校验器见行首非
  type 即拒绝。
- 禁止占位钥、示例钥、他人公钥凑数（沿用现 `.nix` 头注释纪律）；
  comment 建议 `user@host` 形态便于 manifest 辨认，不作校验依据。
- 私钥永不进仓库/镜像/设备/ESP（红线不变）；真源文件本身是
  公开材料，可入仓、可公开、可进 manifest 全文哈希。
- 钥数：至少 1；建议 2（日常钥 + 离线备用钥），备用钥私钥
  离线保管——单钥丢失 = 镜像全废只能重建，双钥把「换钥」降为
  常规重建而非救急。是否双钥由用户定版时决定，校验器不强制。

## 3. 派生路径（三消费者）

```
authorized-keys.txt（唯一真源，入仓）
 ├─ flake: builtins.readFile → 拆行/去注释 → authorizedKeys 列表
 │         → configuration.nix 断言 → openssh.authorizedKeys.keys
 ├─ initrd 组装（flake 内，P1-A 接线后）:
 │         原样复制为 /etc/onyx/authorized_keys（0644，root 拥有）
 │         → stage1 运行时门 + dropbear
 └─ 探针打包（flake 外过渡期）:
           package-probe-image.py 读真源文件注入 initrd 同路径
           → manifest 记指纹（§5）
```

- **过渡期**（stage1 未进 flake）：探针打包脚本新增
  `--authorized-keys <path>` 入参指向真源文件，脚本负责注入
  `/etc/onyx/authorized_keys` 并校验；禁止操作者手工往 staging
  目录塞第二份。`--require-authorized-keys` 现有检查保留为
  组装后复核（查产物，不查入参）。
- **定版期**（P1-A 完成）：initrd 组装进 flake，探针与 NixOS
  initrd 合并为一条组装路径（FLAKE_RECHECK §3.1），打包脚本
  的钥注入退役或只作验收复核；三消费者收敛为同一构建图。
- 派生必须是**字节级可复核**：initrd 内文件与真源逐字节相等
  （注释行可保留，dropbear/OpenSSH 均忽略 `#` 行——此点为
  记忆未验证，接线批次以 dropbear 实测关闭；若 dropbear 不
  容忍注释，派生时剥注释并在 manifest 记录剥离规则，
  仍属单点派生不算双来源）。
- stage2 侧 nix 拆行只做机械变换（去空行/注释、trim），
  不重排、不改写钥体；列表顺序 = 真源行序。

## 4. 校验分层（fail-closed 四层）

| 层 | 时机 | 检查 | 失败动作 |
|---|---|---|---|
| L1 真源校验 | 提交/组装前（脚本，可独立跑） | 非空、每行 type 白名单、无 options、base64 可解码且与 type 对应结构可解析（`ssh-keygen -l` 类解析或等价纯解析）、无重复钥 | 拒绝组装，报错指行号 |
| L2 flake 断言 | 求值期 | 派生列表非空、每条 `ssh-`/`sk-` 前缀（现断言保持） | 求值失败（现状不变） |
| L3 打包复核 | initrd/UKI 组装后 | 产物内 `/etc/onyx/authorized_keys` 存在、非空、与真源字节相等（或剥注释规则下等价） | 拒绝产出镜像 |
| L4 stage1 运行时门 | 上机启动期 | 现有非空+前缀门保持 | park，不开无认证 shell（现状不变） |

- L1 是新增层，补现有「只查前缀、不解析钥体」的缺口：
  前缀正确但 base64 损坏的钥现在能过 L2/L4、到登录时才发现
  登不进——正是 P1-1 死锁的变体，必须在构建期拦截。
- L1 校验器形态：纯标准库 Python 脚本（与项目既有脚本纪律
  一致），合成自测含负例（空文件、占位钥、options 行、
  `ssh-rsa`、坏 base64、重复钥、证书型）；接线批次实现，
  本线只定规范。`ssh-keygen` 是否在构建环境可用未核，
  不得把校验建立在未核工具上——优先纯解析（base64 解码 +
  OpenSSH wire format 首字段 type 字符串与行首 type 一致性）。
- sudo 闭环不变：key-only 模型（`wheelNeedsPassword=false`）
  已定版（INITRAMFS_USB_DESIGN §3.3 选项 1）；换钥不影响
  sudo 路径，校验清单仍含「sudo 模式」登记（§5）。

## 5. 指纹与 manifest

每次组装（探针或定版）manifest 必记：

- 真源文件 SHA256（全文哈希，含注释）；
- 每把钥指纹：`SHA256:<base64>`（`ssh-keygen -lf` 口径，
  无填充 `=` 的 OpenSSH 展示形态）+ type + comment；
- sudo 模式（key-only）、stage1/stage2 端口（2222/22）；
- 派生规则版本（字节相等 / 剥注释）。

用途：①探针日志登记镜像哈希时同行登记指纹，事后能回答
「那次探针认的是哪把钥」；②换钥后旧镜像靠指纹不一致被
识别为过期；③主机侧 `ssh-keygen -lf` 本地复算可独立核对，
不信任构建机自报。指纹是公开信息，进日志/报告无脱敏问题。

## 6. 换钥 / 吊销 / 丢失

- **常规换钥**：改真源 → 重建 → 新 manifest 指纹登记；
  旧 generation/旧探针镜像随之过期（指纹不一致即不得再用）。
  NixOS generation 回滚会带回旧钥——回滚到换钥前 generation
  等于恢复旧钥信任，操作者须知悉（generation 回滚不回滚
  Android 分区，同理不自动吊销钥）。
- **私钥疑似泄露**：立即换钥重建 + 旧镜像全部作废登记；
  已上机持久形态须以新 generation 覆盖后才算吊销完成，
  仅改仓库真源不构成吊销。无远程吊销通道（设备离线形态），
  不得宣称即时吊销。
- **私钥丢失且无备用钥**：无后门、无密码兜底（禁止项不变）；
  恢复路径 = 物理接触 + 重建镜像（RAM-only 探针重刷临时启动，
  持久形态走恢复骨干）。这是 key-only 模型的明示代价，
  双钥建议（§2）即为此设。
- **主机密钥与用户钥分离**：stage1 临时主机密钥（每次生成、
  指纹经 ACM 输出）、stage2 持久主机密钥的生命周期与用户钥
  无关，不进真源文件、不共用注入路径（INITRAMFS_USB_DESIGN
  §3.4 分端口倾向不变）。

## 7. 明确不采用的路径

- **ACM 串口配对注入**（原路径 C）：救急价值真实，但信任窗口
  + 持久化写入 + 一次性语义的复杂度与当前阶段（探针未过、
  无持久 rootfs）不匹配；定版后若转交他人设备再单独立项评审，
  不得作为空钥镜像的默认兜底悄悄上线。
- **ESP/FAT 卷投放**（原路径 D）：FAT 无权限语义，任何能写
  ESP 者可注入钥；且 ESP 明示不存秘密/私钥，公钥投放虽非
  秘密问题但是完整性问题——拒绝。ESP 只放 UKI/loader 条目。
- **cmdline 传钥**（`onyx.authorized_keys=...` 类）：cmdline
  进 UKI `.cmdline` 段与日志、长度受限、ASCII 约束下 base64
  虽可编码但把信任材料塞进启动参数面，拒绝。
- **预置默认钥/共享钥**：禁止项不变，任何形态不例外。

## 8. 迁移与验收（接线批次执行清单，未执行）

1. 创建 `authorized-keys.txt`（用户注入真实公钥；空文件状态
   下 L1/L2 均应失败——迁移不得先于注钥单独合入造成
   「真源存在但为空」的假绿）。
2. `configuration.nix` 改读 `.txt` 派生列表；删除
   `authorized-keys.nix` 或降为 `import` 转发并在文件头明示
   「非真源」——二选一，禁止双真源并存期超过一个批次。
3. L1 校验脚本 + 合成自测（含 §4 负例全集）入库并接静态回归。
4. 打包脚本 `--authorized-keys` 入参 + L3 字节复核 + manifest
   指纹字段；`--require-authorized-keys` 保留。
5. dropbear `-D` 语义与注释行容忍度实测关闭（§1/§3 未核项）。
6. H-3 负向测试：空真源构建失败、坏钥构建失败、正常注钥
   构建成功且 manifest 指纹与 `ssh-keygen -lf` 一致
   （INITRAMFS_USB_DESIGN §7 H-3 原判据，本文补 L1/L3 两层）。
7. stage1 进 flake 后（P1-A）探针打包注入退役，复核三消费者
   同图派生；`nixos/README.md` P1-1 行「指纹入 manifest
   待实现」随之关闭。

## 9. 未关闭 / 待用户定版

- 真实公钥注入本身（用户动作；注钥前一切镜像不可登录，
  fail-closed 保持，探针 NO-GO 不变）。
- 单钥 vs 双钥（§2 建议双钥，用户定版）。
- `ssh-rsa`/证书型是否放行（本文默认拒绝，放行须改 §2 并记理由）。
- dropbear 读取路径与注释容忍（接线批次实测）。
- 本设计未求值、未构建、未上机；nix 读文本拆行与选项语义
  为记忆未验证，首次求值时复核。设备写入/刷写/探针授权
  门禁不变。
