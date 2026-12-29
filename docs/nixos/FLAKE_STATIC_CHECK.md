# ONYX-LINUX NixOS 草案静态自检（无 nix 环境，纯文本核对）

- 日期：2026-12-24（Asia/Shanghai）
- 对象：`../../nixos/` 全部文件（`README.md`、`flake.nix`、`hosts/onyx-minimal/configuration.nix`、`modules/onyx-hardware.nix`、`modules/usb-gadget.nix`），对照设计稿 `NIXOS_MINIMAL_DESIGN.md`（同日）。
- 红线执行情况：主机侧只读核对；未碰设备，未安装任何软件，未修改草案文件（草案保持 UNVERIFIED 原样），本文件为唯一新增。修复建议只写建议，不落改动；如需改草案另行标注、另行授权。
- 环境事实：本机 `command -v nix` 无结果，nix 缺失（与 `../boot-chain/BUILD_ENV_AUDIT.md` §2 记录一致，`已验证（本项目-主机）`）。
- **核心声明：未求值、未构建、未上机。静态核对不能替代 `nix flake check`。** 本稿一切「应可求值/选项名正确」类判断均为文本层面的预测，须在有 nix 的环境复核后才成立。
- 证据分级沿用设计稿：`已验证（本项目）` / `已验证（第三方）` / `源码依据` / `理论兼容` / `未知`。本稿新增一档标注：`记忆未验证` = 凭公开 NixOS 文档/常用写法的记忆对照，本次未查 nixpkgs 源码、未查在线文档，不构成验证。

## 0. 结论先行

1. 文本结构层无明显硬伤：4 个 `.nix` 文件括号/方括号配平、字符串闭合、引用路径全部存在（§1、§2，`已验证（本项目）`，限文本层面）。
2. **静态确认的「阻断求值」问题：0 项。** 但有 2 项条件性风险取决于日后 pin 的 nixpkgs 版本（§5 P0-C1/C2），静态手段无法排除。
3. 真正的问题在求值之后：草案按现状即使求值成功，产出的也是**通用 aarch64 NixOS**（默认内核、无 DT、无 vendor 模块/固件、无 USB gadget 实现、无可用登录路径、rootfs 设备为占位标签、双 bootloader 均关），**不可在 onyx 上启动、不可登录**。这些大多是草案已用 TODO 明示的占位（4 个 `.nix` 共 17 处 TODO），与设计稿的「未验证草案」定位一致，不构成草案与设计稿的矛盾；但有 1 项 TODO 未覆盖的真问题：登录死锁（§5 P1-1）。
4. 问题计数：P0 阻断求值 0（条件性风险 2）/ P1 求值后报错或功能阻断 6 / P2 仅警告 8。最关键单项：P1-1 登录死锁 + P1-2 通用内核冒充 onyx 系统（两者叠加 = 即使建成也既起不来、也登不进）。

## 1. Nix 语法结构纯文本核对

方法（一次性脚本，`/tmp/onyx_nix_static_check.py`，未入库）：Python 3 逐字扫描，先剥离双引号字符串与 `#` 行注释（保留行号），再用栈检查 `{}`/`[]`/`()` 配平与嵌套顺序、统计分号与行首属性赋值个数、检查文件尾换行/制表符/行尾空白。简化前提经 grep 核实成立：4 个文件均无 `''` 多行字符串、无 `${}` 字符串插值，故剥离逻辑对本批文件无盲区。

结果（2026-12-24 实测输出，`已验证（本项目）`，限文本层面）：

| 文件 | 行数 | `{}` | `[]` | `()` | 分号 | 属性赋值（正则计） | 配平 | 尾换行/制表符/行尾空白 |
|---|---|---|---|---|---|---|---|---|
| `flake.nix` | 22 | 5/5 | 1/1 | 0/0 | 8 | 8 | OK | 有 / 无 / 无 |
| `hosts/onyx-minimal/configuration.nix` | 50 | 6/6 | 4/4 | 0/0 | 24 | 23 | OK | 有 / 无 / 无 |
| `modules/onyx-hardware.nix` | 26 | 2/2 | 0/0 | 0/0 | 1 | 1 | OK | 有 / 无 / 无 |
| `modules/usb-gadget.nix` | 15 | 3/3 | 1/1 | 0/0 | 4 | 4 | OK | 有 / 无 / 无 |

- `configuration.nix` 分号比赋值多 1：`environment.systemPackages = with pkgs; [ ... ];` 中 `with pkgs;` 的分号，非多余分号（人工核对）。
- 引号属性名 `fileSystems."/"`、`systemd.network.networks."10-usb-gadget"` 写法与 Nix 语法记忆一致（`记忆未验证`）；连字符属性路径 `boot.loader.systemd-boot.enable`、`inputs.mobile-nixos.url` 合法（Nix 标识符允许 `-`，`记忆未验证`）。
- 模块函数头 `{ config, lib, pkgs, ... }:` 三处一致；flake 顶层为纯属性集（无函数头），与 flake 规范记忆一致（`记忆未验证`）。
- **方法局限（必须明示）**：配平 ≠ 语法正确。本检查不解析 Nix 文法，查不出：缺分号但括号仍配平、属性重复定义（人工扫读未见同层重复，未机器验证）、运算符/优先级错误、类型错误、选项不存在。`nix-instantiate --parse` 级别的结论本稿给不出。

## 2. flake inputs/outputs 引用完整性与 imports 链

引用路径逐条核对（脚本解析相对路径 + 人工复核，`已验证（本项目）`）：

| 引用 | 出处 | 目标存在 | 备注 |
|---|---|---|---|
| `./hosts/onyx-minimal/configuration.nix` | `flake.nix:17` modules 列表 | ✅ | 唯一被 outputs 引用的本地文件 |
| `../../modules/onyx-hardware.nix` | `configuration.nix:6` imports | ✅ | 相对 `hosts/onyx-minimal/`，路径正确 |
| `../../modules/usb-gadget.nix` | `configuration.nix:7` imports | ✅ | 同上 |
| `../docs/nixos/NIXOS_MINIMAL_DESIGN.md` | `flake.nix:3`、`README.md:3` 注释/链接 | ✅ | 脚本曾报 `...md.` 不存在，系注释句末句号被正则吞入，人工复核为误报 |
| `github:NixOS/nixpkgs/nixos-unstable` | `flake.nix:9` inputs.nixpkgs | 未验证 | URL 形态与 flake 引用语法记忆一致（`记忆未验证`）；未 pin rev、无 `flake.lock`（目录实测无此文件），分支浮动 |
| `github:mobile-nixos/mobile-nixos` | `flake.nix:11` inputs.mobile-nixos | 未验证 | 同上；且**从未被引用**：outputs 参数为 `{ self, nixpkgs, ... }`，mobile-nixos 落入 `...`，无 `specialArgs`、无 import（grep 核实）。死 input：求值/锁定仍会 fetch 它，且未设 `inputs.nixpkgs.follows`，将带入其自有 nixpkgs pin（`理论兼容`，行为细节 `记忆未验证`） |

imports 链完整形态：`flake.outputs.nixosConfigurations.onyx-minimal` → `configuration.nix` → {`onyx-hardware.nix`, `usb-gadget.nix`}，无环、无悬空、无未被引用的本地 `.nix` 文件。outputs 仅 `nixosConfigurations.onyx-minimal` 一项：无 `packages`/`checks`/`formatter`/`devShells`，与设计稿 §2「stage-2-only 与 boot 镜像打包输出待补」一致（`已验证（本项目）`，文本对照）。

## 3. 选项名拼写对照（全部 `记忆未验证`）

下表凭公开 NixOS 文档与常用写法的记忆逐项对照，**本次未查 nixpkgs 源码、未查在线选项库**；「一致」只表示未发现拼写级异常，不表示选项在目标 nixpkgs 版本中存在或类型正确。

| 选项（出处） | 对照结论 |
|---|---|
| `description` / `inputs.*.url` / `outputs`（flake） | 与 flake schema 记忆一致 |
| `nixpkgs.lib.nixosSystem { system; modules; }` | 入口形态一致；`system` 参数在新版 nixpkgs 已弃用、推荐 `nixpkgs.hostPlatform`（记忆），弃用程度/是否已移除取决于 pin 版本 → P0-C1 |
| `networking.hostName`（大写 N）/ `networking.useNetworkd` / `networking.useDHCP` | 拼写一致 |
| `services.openssh.enable` / `.settings.PasswordAuthentication`（bool）/ `.settings.PermitRootLogin`（字符串 `"no"`） | 拼写与类型记忆一致；`PermitRootLogin` 取值枚举含 `"no"` |
| `users.users.onyx.isNormalUser` / `.extraGroups` / `.openssh.authorizedKeys.keys` | 一致 |
| `users.users.root.hashedPassword = "!"` | 一致；`"!"` 为锁定密码的惯例写法 |
| `security.sudo.wheelNeedsPassword` | 一致 |
| `services.journald.storage = "persistent"` | 一致；枚举记忆为 `auto/persistent/volatile/none` |
| `environment.systemPackages = with pkgs; [ vim tmux htop iproute2 usbutils ]` | 选项与 5 个包名记忆一致；aarch64 可用性未验证 |
| `fileSystems."/".device` / `.fsType` | 一致 |
| `boot.loader.grub.enable` / `boot.loader.systemd-boot.enable` | 一致 |
| `system.stateVersion = "25.11"` | 选项一致；取值与 pin 版本的关系见 P0-C2 / P1-6 |
| `nixpkgs.hostPlatform = "aarch64-linux"` | 一致；字符串形式会被强制转换（记忆） |
| `systemd.network.networks."10-usb-gadget".matchConfig.Name` / `.address` / `.networkConfig.DHCPServer` | 拼写一致；`DHCPServer = false` 的 bool 取值是否被 networkd 单元渲染接受，未验证（P2-4） |

未发现大小写错误型拼写问题（如 `hostname`、`useNetworkD` 之类）。被注释掉的 TODO 选项名（`boot.kernelPackages`、`boot.kernelPatches`、`boot.initrd.availableKernelModules`、`boot.initrd.kernelModules`、`hardware.firmware`、`hardware.deviceTree`）拼写与记忆一致，但均为注释，不参与求值。

## 4. 与设计稿的一致性

对照 `NIXOS_MINIMAL_DESIGN.md` §2–§4（文本对照，`已验证（本项目）`）：

| 设计要求 | 草案落实 | 判定 |
|---|---|---|
| systemd 为 PID 1、最小服务集、无 NetworkManager/Wi-Fi（§3.2） | 默认 systemd；`useNetworkd=true`、`useDHCP=false`；无 NM | ✅ 落实 |
| SSH 仅密钥登录、禁密码、root 锁定、单用户+sudo（§3.2） | `PasswordAuthentication=false`、`PermitRootLogin="no"`、root `hashedPassword="!"`、用户 `onyx`+`wheel` | ⚠️ 形态落实但 `authorizedKeys.keys = [ ]` 为空且用户无密码 → 无任何登录路径（P1-1）。凭据不进仓库的设计纪律本身 ✅ |
| SSH 主机密钥首次生成并持久化（§3.2） | 未显式配置，依赖 sshd 默认在 rootfs 生成（`记忆未验证`） | △ 隐含依赖 rootfs 持久性，rootfs 本身是占位（P1-4） |
| 日志持久化 `Storage=persistent`（§3.2） | `services.journald.storage = "persistent"` | ✅ 落实（同样依赖 rootfs 落盘） |
| USB gadget 网络 ECM+RNDIS、静态 172.16.42.1/24、stage-1 救援（§3.3） | 仅 networkd 给假想 `usb0` 配静态地址；无 configfs gadget 服务、无内核模块、无 stage-1 实现 | ❌ 未落实（TODO 已明示，P1-3） |
| stage-1/initramfs 职责与 96 MiB 约束（§3.1） | 无 `boot.initrd.*` 任何配置，走 NixOS 默认 initrd | ❌ 未落实（P1-2 的一部分） |
| 原厂 GKI 内核接口、模块闭包、固件、DT（§4.1） | `onyx-hardware.nix` 除 `hostPlatform` 外全为注释 TODO | ❌ 未落实（TODO 已明示，P1-2）；后果是默认通用内核被静默采用，草案文本未点明这一默认行为 |
| 最小 rootfs、包集压小（§2、§3） | 5 个诊断包；但 `fileSystems."/"` 设备为占位标签 `by-partlabel/linux` | △ 包集 ✅ / rootfs 落点 ❌（P1-4） |
| generation 回滚边界、stage-2 独立输出（§2、§4.2） | outputs 只有完整 `nixosConfigurations`，无 stage-2-only 输出 | △ 与设计稿「待补」一致，未超前承诺 |
| inputs pin、mobile-nixos device 定义（§1、§2） | 未 pin、无 lock、mobile-nixos 死引用 | △ 与设计稿占位声明一致（P1-5） |
| 时间同步可选（§3.2） | 未配置 | ✅ 可选项缺省可接受（但无 NTP 时日志时间戳可信度低，P2-7） |

总判定：草案与设计稿**无方向性矛盾**；未落实项基本都在 TODO 明示范围内。例外是 P1-1（登录死锁）与 P1-2 的「默认通用内核」后果——前者 TODO 只写了「注入公钥」、未点明当前组合是零登录路径，后者 TODO 写了「内核包待定」、未点明不定 = 自动用通用内核。这两处是本自检新增的风险标注。

## 5. 问题清单（分级）

分级定义：P0 阻断求值（`nix eval`/`nix flake check` 阶段即失败）；P1 求值后报错（构建/启动/登录阶段失败或功能阻断）；P2 仅警告（不阻断，但应修）。每项标注证据等级；修复只给建议，不改草案。

### P0 阻断求值：静态确认 0 项；条件性风险 2 项

- **P0-C1 `system` 参数弃用**（`flake.nix:16`）：新版 nixpkgs 中 `nixosSystem` 的 `system` 参数已弃用（`记忆未验证`）。若 pin 到已移除该参数的版本，求值直接失败；若只是弃用，则为警告且与 `onyx-hardware.nix:6` 的 `nixpkgs.hostPlatform` 重复定义同一事实（同值，预计不冲突，未验证）。建议：pin 时一并删 `system`、只留 `hostPlatform`。等级：`未知`（取决于 pin 版本）。
- **P0-C2 `stateVersion` 与 nixpkgs 版本关系**（`configuration.nix:49`）：`"25.11"` 若高于 pin 的 nixpkgs 发布版，NixOS 可能报错或警告（`记忆未验证`）；当前 inputs 为浮动 `nixos-unstable`，版本关系不可静态判定。建议：pin 后按 §6 命令核对。等级：`未知`。

除此之外，静态层面未发现必然阻断求值的结构：无悬空引用、无未闭合字符串/括号、无明显选项拼写错误。但「未发现」受 §1 方法局限约束，**不等于求值必过**——选项是否存在、类型是否匹配、模块断言（如 bootloader/用户相关 assertion）是否存在，均须真求值才能判定（`未知`）。

### P1 求值后报错 / 功能阻断：6 项

- **P1-1 登录死锁（本自检最关键发现）**：`authorizedKeys.keys = [ ]`（`configuration.nix:27`）+ 密码认证关（:18）+ root 锁定（:29）+ 用户 `onyx` 未设任何密码 + `wheelNeedsPassword=true`（:30）。组合结果：SSH 无钥可登、控制台无密码可登、sudo 无密码可用——**零登录路径**，且无串口/显示（设计稿 §3.1）时无法现场补救。TODO 只提注入公钥，未标注此组合的死锁性质。建议：注入公钥前不得把此配置当作可登录系统；或预置一次性密码哈希并首登强制改（凭据仍不进仓库）。等级：文本事实 `已验证（本项目）`；「无其他默认登录通道」为 `记忆未验证`。
- **P1-2 通用内核静默顶替**：`onyx-hardware.nix` 无有效内核/DT/模块/固件配置 → NixOS 默认 aarch64 通用内核 + 默认 initrd（`记忆未验证` 的默认行为）。产出与 onyx 硬件无关：无 vendor 模块（KMI 问题被绕过而非解决）、无 stock DT、无 UFS/USB 早期闭包保证。设计稿 §3.1 的内核配置缺口（DEVTMPFS 等）在此路径下不适用、但在 stock GKI 路径下仍全数未解。建议：草案注释补明「未定内核 = 通用内核，不可上机」，防误读为「接近可启动」。等级：`理论兼容`（默认行为）+ 文本事实。
- **P1-3 USB gadget 未实现**：`usb-gadget.nix` 只有 networkd 地址配置，`usb0` 接口无人创建（无 configfs 服务、无 `CONFIG_USB_F_*` 模块加载，设计稿 §3.3 记其可用性 `未知`）。networkd 配置将静默闲置，SSH 无网络可达，stage-1 救援网络不存在。TODO 已明示。等级：文本事实 `已验证（本项目）`。
- **P1-4 无启动/落盘路径**：`fileSystems."/"` 指向占位标签 `by-partlabel/linux`（`configuration.nix:41`，设计稿 §5 存储布局未决，该分区不存在）；无 ESP/`/boot` 文件系统；`grub` 与 `systemd-boot` 均 `false`（:45、:47）。即使 toplevel 构建成功，也无 bootloader 安装、无 rootfs 可挂载，启动期将落入 initrd 紧急状态（`理论兼容`）。与设计稿「布局未决」一致，但意味着当前草案连「主机侧构建出可检查镜像」都谈不上。等级：文本事实 + `理论兼容`。
- **P1-5 inputs 不可复现**：未 pin + 无 `flake.lock` + mobile-nixos 死 input 未 `follows`。同一草案不同日期求值结果漂移；死 input 的 fetch 失败（网络/上游变更）可连带阻断与它无关的求值。建议：首次求值前 pin rev、生成并入库 lock、mobile-nixos 要么真正接入要么暂时移除。等级：文本事实 `已验证（本项目）`；fetch 连带影响 `理论兼容`。
- **P1-6 `stateVersion` TODO 误导**：注释「set to the pinned nixpkgs release」（:49）与 stateVersion 语义相悖——它应记录**首次安装时**的版本、之后不随升级改动（`记忆未验证`）。照注释执行会在每次 pin 更新时误改它，触发有状态服务的兼容分支切换。建议：注释改为「首次安装版本，勿随 pin 更新」。等级：`记忆未验证`。

### P2 仅警告：8 项

- **P2-1 未用参数**：三模块的 `config`/`lib` 全未用，`onyx-hardware.nix`/`usb-gadget.nix` 的 `pkgs` 未用，outputs 的 `self` 未用。Nix 不报错，lint（deadnix/statix）会报。`记忆未验证`。
- **P2-2 `system` 与 `hostPlatform` 双写**：见 P0-C1，重复定义同一事实，改一处漏一处即冲突。
- **P2-3 `usb0` 接口名猜测**：configfs gadget 网卡名取决于 function 类型与命名策略（usb0/rndis0 等），TODO 已标注待确认；match 不中时地址配置静默失效。`理论兼容`。
- **P2-4 `DHCPServer = false` 冗余且类型未验证**：networkd 默认即关 DHCP server（`记忆未验证`）；bool 渲染形式未核。设计稿 §3.3 称 DHCP 可选——若日后要主机自动拿地址，此处需改 true 并补 `dhcpServerConfig` 池段。
- **P2-5 无 carrier 处理**：gadget 接口在主机未连接时无 carrier，networkd 地址配置可能等待 carrier 才生效；可能需要 `linkConfig`/`networkConfig` 的 carrier 相关项（具体选项名 `记忆未验证`，不臆造）。`未知`，须真机/模拟验证。
- **P2-6 sshd 启动顺序**：未显式约束 sshd 与 usb 网络的先后；sshd 默认监听全部地址（`记忆未验证`），预计接口后起也能接入，风险低。`理论兼容`。
- **P2-7 缺省项**：无 `time.timeZone`、locale、控制台/串口 `boot.kernelParams`、swap、NTP。最小系统可接受，但无串口+无 NTP 时事后日志的时间与可达性都打折。建议至少在 TODO 清单中登记。
- **P2-8 包集与体积**：`vim/tmux/htop` 对 96 MiB boot 镜像约束（设计稿 §3.1）而言只应进 stage-2 rootfs、不进 initrd；当前配置无 stage 划分，构建时须人工确认未被拖入 initrd。`理论兼容`。

## 6. 日后有 nix 时的验证命令清单（全部未执行）

以下命令**本次均未执行**（本机无 nix）；列出供日后在有 nix 的主机侧环境按序执行。前三条为只读/求值级，不构建、不上机；`nix flake lock` 会写 `flake.lock`，属草案变更，执行前需确认。

```sh
# 0. 前置：确认 nix 版本（未执行）
nix --version

# 1. 纯语法解析（逐文件，不求值）（未执行）
nix-instantiate --parse nixos/flake.nix
nix-instantiate --parse nixos/hosts/onyx-minimal/configuration.nix
nix-instantiate --parse nixos/modules/onyx-hardware.nix
nix-instantiate --parse nixos/modules/usb-gadget.nix

# 2. flake 元数据与输入解析（会 fetch inputs；先 pin 再跑）（未执行）
nix flake metadata ./nixos
nix flake show ./nixos

# 3. 纯求值：只取 drvPath，不构建（未执行）
nix eval ./nixos#nixosConfigurations.onyx-minimal.config.system.build.toplevel.drvPath
nix eval ./nixos#nixosConfigurations.onyx-minimal.config.networking.hostName
nix eval ./nixos#nixosConfigurations.onyx-minimal.config.boot.kernelPackages.kernel.version

# 4. flake 检查（默认会构建 checks；无 checks 时主要查 outputs 求值）（未执行）
nix flake check ./nixos --no-build

# 5. 构建前干跑：看将构建/下载什么，确认通用内核是否被拖入（未执行）
nix build ./nixos#nixosConfigurations.onyx-minimal.config.system.build.toplevel --dry-run

# 6. 静态 lint（可选工具，未执行）
nixfmt --check nixos/flake.nix nixos/hosts/onyx-minimal/configuration.nix nixos/modules/*.nix
statix check nixos/
deadnix nixos/
```

判读要点（供执行者）：第 3 条第三个 `eval` 若返回通用内核版本，即实证 P1-2；第 5 条干跑清单中若出现大批非 cache 构建，说明 pin 与 cache 不匹配，先停下核对 pin 而非硬构建。任何构建产物在 Phase 1/2 门禁（设计稿 §8）通过前不得上机。

## 7. 红线复述

- 本稿为静态文本核对：未求值、未构建、未上机、未改草案；不能替代 `nix flake check`，更不能作为可启动/可刷写依据。
- 草案保持 UNVERIFIED 原样；§5 修复建议均未落改动，改草案需另行标注与授权。
- 设备写入、分区、刷写、切槽、重锁等破坏性操作不在本稿范围，仍需用户逐项单独授权。
