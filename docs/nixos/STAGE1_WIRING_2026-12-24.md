# ONYX-LINUX stage1 接线设计（flake 合并路径）

- 日期：2026-12-24（Asia/Shanghai）；并行线 BC。
- 性质：**主机侧设计 only。** 未碰设备，未 adb/fastboot，未刷写，
  未碰共享看板（PROJECT_STATUS/TASK_BOARD 等），**未改任何构建输入**
  （`nixos/*.nix`、`nixos/stage1/*`、fragment、脚本均未改；本文件为
  唯一新增）。文中 Nix 代码均为**示意草案**，不得直接粘贴启用。
- 承接：[FLAKE_RECHECK_2026-12-24.md](FLAKE_RECHECK_2026-12-24.md)
  P1-A（stage1 未接入 flake）/P1-B（公钥双来源）/P1-C（UKI/ESP 未
  接入）/P2-5（cmdline 双来源）/P2-6（序列号/MAC 单点）；
  [INITRAMFS_USB_DESIGN.md](INITRAMFS_USB_DESIGN.md) §1/§2.6/§3/§7；
  [STAGE1_CHECKLIST.md](STAGE1_CHECKLIST.md) H-2/H-3/H-5。
- **核心声明不变：未求值、未构建、未上机。** 本机无 nix，全部
  NixOS 选项名/类型为记忆未验证，首次求值时逐项复核。探针 NO-GO、
  候选 KMI/protected 两表、存储 PL-01..09 门禁不变。

## 0. 结论先行

1. **不要把 busybox stage1 硬塞进 NixOS 生成的 initrd 当 `/init`。**
   NixOS scripted stage1（`boot.initrd.systemd.enable=false` 现状）
   的 `/init` 是 nixpkgs 生成的挂载脚本，其顺序假设是「挂 rootfs
   为主」；onyx 探针形态的顺序假设相反（gadget 通道先于存储，
   INITRAMFS_USB_DESIGN §0.1）。用 extraFiles/钩子往生成脚本里
   拼 gadget 顺序，等于与上游生成器细节耦合且顺序不可证。
2. **推荐合并形态：单 flake、双输出、单契约源。**
   - `packages.<system>.onyx-probe-initramfs`：busybox 探针
     initramfs 的独立 derivation（staging 树 + 既有
     `scripts/package-probe-image.py assemble-initrd` 确定性组装）；
   - `nixosConfigurations.onyx-minimal`：stage2 toplevel（现状）；
   - 两者共享同一契约模块（公钥、gadget 参数、cmdline、标记），
     由构建系统保证一致，消灭人工同步漂移（P1-A/B、P2-5/6）。
   - UKI 组装（P1-C）后续消费「候选内核 + probe-initramfs 或
     NixOS initrd 二选一 + stub」，不在本设计内定版。
3. **持久形态（switch_root）定版前，NixOS 自带 initrd 不作探针
   通道。** 待 T7–T9 实现且 D-5 接管实测后，再评估三选一：
   (a) 自定义 initramfs derivation 长期化（UKI 构建器引用）；
   (b) 迁 systemd-initrd（依赖 fragment 定版，设计 §1.1 形态 b）；
   (c) 回 NixOS scripted stage1 + 钩子（须先证顺序）。本设计只
   为 (a) 留接口，不预承诺。

## 1. 现状断点（文本实测，承 AE §3）

| 断点 | 现状 | 后果 |
|---|---|---|
| stage1 脚本零引用 | `nixos/stage1/*.sh` 在全部 `.nix` 中无引用；busybox/dropbear 包、initramfs 组装不在 flake 内 | 契约靠人工对齐（IP/MAC/VID:PID/顺序已对齐但无保证） |
| 探针 initrd 外组装 | `package-probe-image.py` 吃手工 staging 目录 | staging 内容来源无清单、无哈希绑定、无体积审计（H-5） |
| 公钥双来源 | stage2 `authorized-keys.nix`（故意为空、断言 fail-closed）；stage1 initrd 内 `/etc/onyx/authorized_keys` | 同钥注入两处无机制；空钥时 flake 求值即失败，探针 initrd 本就不经 flake（须明示而非绕过） |
| 模块闭包未入 | stage1 脚本 T3/T4 占位注释；L0 闭包清单脚本已产出候选 63 模块（线 AO，DRAFT_UNVERIFIED） | H-2 未填实；专有 `.ko` 不入仓，注入方式未定 |
| cmdline 单点已定、未消费 | 线 AX 已钉 `boot.kernelParams` 为单点、compressor=gzip | UKI `.cmdline` 生成/核对尚无构建侧消费者 |
| 序列号/MAC 占位双写 | stage1/stage2 均为 `ONYX-UNVERIFIED-0000` + 固定 MAC | 定版须单点持久化来源（P2-6） |

## 2. 目标结构（示意，未落改动）

```
nixos/
  flake.nix                 # outputs 增加 packages/checks（见 §3）
  lib/onyx-contract.nix     # 新增：契约单点（纯数据，无 derivation）
  hosts/onyx-minimal/       # 现状；authorized-keys.nix 成为唯一钥源
  modules/                  # 现状 stage2 模块；改读 contract（后续批次）
  stage1/
    onyx-stage1-init.sh     # 现状脚本；构建期由 contract 渲染占位符
    onyx-usb-gadget.sh      # 同上
    default.nix             # 新增：probe-initramfs derivation（§4）
```

### 2.1 契约单点 `lib/onyx-contract.nix`

纯 attrset，被 stage1 derivation、stage2 模块、UKI 组装三方 import：

```nix
# 示意：字段名定版时冻结，改字段须同步三方消费者
{
  gadget = {
    vid = "0x1d6b"; pid = "0x0104"; bcdDevice = "0x0100";
    manufacturer = "ONYX-LINUX";
    product = "onyx minimal (NCM+ACM) UNVERIFIED";
    serial = "ONYX-UNVERIFIED-0000";   # TODO(P2-6): 持久化单点
    devMac = "02:00:00:42:00:01";
    hostMac = "02:00:00:42:00:02";
    address = "172.16.42.1/24";        # host 侧 .2/24，无 DHCP/网关
    functionOrder = [ "acm" "ncm" ];   # 顺序即主机侧契约
  };
  ssh = { stage1Port = 2222; stage2Port = 22; };
  marker = "onyx-probe-1";             # 与打包脚本 --marker 一致
  # 公钥不在此复制：唯一来源 hosts/onyx-minimal/authorized-keys.nix，
  # contract 只引用其路径/指纹计算方式，避免第二份钥文本。
}
```

纪律：

- **公钥单点注入（P1-B 关闭方式）**：`authorized-keys.nix` 为唯一
  钥源；stage1 derivation 构建期由同一列表生成
  `/etc/onyx/authorized_keys`（每行一钥、0600），stage2 现有
  `openssh.authorizedKeys.keys` 不变。空列表时 stage1 derivation
  必须构建失败（与 configuration.nix 断言同规则：非空 +
  `ssh-`/`sk-` 前缀），不许「探针先绕过」。钥指纹（SHA256 of
  normalized key lines）写入构建 manifest（§4.3），不记录私钥、
  不记录来源路径以外的环境信息。
- **gadget 参数单点**：stage1 脚本与 `modules/usb-gadget.nix`
  现为双写同值；定版批次改为脚本模板占位符渲染 + 模块读
  contract，渲染后跑 `test-stage1-synthetic.py` 顺序不变量与
  契约一致性检查（§5）。在该批次前，任何一侧改值必须双改并
  在提交说明登记——本设计不假装已单点。
- **cmdline 单点延续线 AX 决策**：`boot.kernelParams` 为唯一
  来源；UKI 组装 derivation 从
  `config.boot.kernelParams` 派生 `.cmdline` 并做 ASCII-only
  校验（线 AK 硬化），禁止第二份手写串。探针特有开关
  （`onyx.stage1.*`）以显式追加列表登记在 contract，追加项
  同样过 ASCII/禁词（`dtb=`/`androidboot.*`）检查。

## 3. flake outputs 增量（示意）

```nix
outputs = { nixpkgs, ... }:
  let
    # hostPlatform 现单写于 modules/onyx-hardware.nix；packages 侧
    # 需要 pkgs 实例时，system 字符串须与该单写一致且只出现于此
    # 一处派生，定版时核对不重开 P0-C1 双写问题。
    pkgs = nixpkgs.legacyPackages.aarch64-linux; # 示意，未验证
    contract = import ./lib/onyx-contract.nix;
    authorizedKeys = import ./hosts/onyx-minimal/authorized-keys.nix;
  in {
    nixosConfigurations.onyx-minimal = /* 现状不变 */;
    packages.aarch64-linux.onyx-probe-initramfs =
      pkgs.callPackage ./stage1 { inherit contract authorizedKeys; };
    checks.aarch64-linux = { /* §5 */ };
  };
```

要点：

- **不新增 input。** busybox/dropbear/python3 均取自已 pin 的
  nixpkgs；mobile-nixos 死 input 不复活。`flake.lock` 生成仍是
  有 nix 后第一步（P2-7 残余不变）。
- packages 输出**不等于可刷写**：命名与 manifest 保留
  UNVERIFIED；无 UKI/ESP 输出、无 bootloader 启用（P1-C 仍待
  存储门禁），避免「能 build = 能启动」误读。
- 交叉/原生构建形态（aarch64 builder vs x86_64 交叉）定版时
  按可用主机决定；busybox/dropbear 须为 aarch64 ELF，构建期
  断言 `file`/ELF machine，防 x86_64 二进制混入 initramfs。

## 4. probe-initramfs derivation 设计

### 4.1 staging 树内容（H-5 审计对象）

| 路径 | 来源 | 说明 |
|---|---|---|
| `/init` | `onyx-stage1-init.sh`（contract 渲染后） | 可执行；shebang 指向 busybox sh |
| `/etc/onyx/onyx-usb-gadget.sh` | 现状脚本（渲染后） | 与 stage2 同契约 |
| `/etc/onyx/authorized_keys` | 唯一钥源生成（§2.1） | 非空断言；0600 |
| `/onyx-probe-marker` | contract.marker | 与打包脚本校验绑定 |
| `/bin/busybox` + applet 链接 | `pkgs.busybox`（定版核静态/动态） | 动态链接须带 loader+libc 并计体积；倾向静态或 musl 变体，定版实测。applet 链接落 `/bin`/`/usr/bin`/`/sbin`，与两脚本显式 `PATH=/bin:/usr/bin:/sbin:/usr/sbin` 对齐（LK，LG §2） |
| `/usr/sbin/dropbear`、`/usr/sbin/dropbearkey` | `pkgs.dropbear` | `-D /etc/onyx` 语义构建期核（stage1 README 未知项）；裸名调用靠显式 PATH 含 `/usr/sbin`，缺失/启动失败打 `S1-NOSSH`（LK） |
| `/bin/ip` | busybox `ip` applet 链接（首选，LK 定版） | T6b 配址 + `ip addr show` 回读校验，失败打 `S2-NOIP` 降级标记。构建期须断言 pin busybox 含 `ip` ADDRESS/LINK 特性且 `addr add/show`、`link set` 语法冒烟通过；不满足则改 iproute2 精简集（含其动态库闭包）替代，二者只能选一并在 manifest 登记来源/哈希。按旧表（无此行）组装必静默无地址（LG §2.3），禁止 |
| 模块闭包 `.ko` + `modules.dep` 等元数据 | §4.2 外部注入 | 清单逐项哈希校验后才入树 |
| 固件文件 | 固件闭包清单定版后 | 只清单哈希、不分发；缺项 fail-closed |

（LK 修订，2026-12-24：上表 busybox/dropbear 两行补显式 PATH
落点、新增 `/bin/ip` 行，关闭 LG §2 三项 PATH/staging 缺口；
脚本侧同步落显式 PATH、`S1-NOSSH`/`S2-NOIP` 降级标记与 T6b
地址回读校验，见
[STAGE1_PATH_DEGRADE_LK_2026-12-24.md](STAGE1_PATH_DEGRADE_LK_2026-12-24.md)。
busybox `ip` 为首选定版、iproute2 为构建期冒烟失败时的唯一
替代，pin 内实际 applet 集仍未求值，不宣称已含。）

不放：私钥、密码、用户数据、stage2 诊断包（vim/htop 等，
configuration.nix 已明示）、RNDIS、显示/GPU 闭包（L0 冻结 OUT）。

体积预算：压缩后 ≤32 MiB（设计 §1.4，H-5）；derivation 构建期
断言超限失败。L0 模块闭包候选约 6.77 MiB 未压缩（线 AO 样本
口径），busybox+dropbear 量级待实测，不预估定版。

### 4.2 专有模块注入（不入仓、fail-closed）

- `.ko` 为专有二进制，**不进仓库、不进 flake source**。注入走
  构建期外部路径：定版二选一并登记——(a) `builtins.fetchurl`
  不适用（无公开源）；(b) 本地路径参数
  （`--arg`/override 传入闭包目录 + 清单 JSON），属 impure
  构建，manifest 必须记录清单哈希与每文件 SHA256 以便复现核对。
- 清单由 `scripts/l0-module-closure.py` 产出（根集/拓扑序/
  来源偏好/watch 项）；derivation 逐项校验文件存在 + SHA256
  与清单一致 + 无 L0-OUT 子系统混入，任一不符构建失败。
- 加载顺序以清单拓扑序为准并复核 stock `modules.load` 相对序
  （PHY/ICE 先于 ufs_qcom，线 AB/AO 登记）；`modules.load` 原序
  照抄禁止（stage1 脚本现注释同口径）。
- 候选 KMI/protected 两表未定版前，闭包清单只是候选；derivation
  产出仍 UNVERIFIED，不得据此宣称模块可加载。

### 4.3 组装与 manifest（单路径）

- staging 树由 derivation 生成后，**组装只走既有
  `package-probe-image.py assemble-initrd`**（确定性 newc cpio、
  gzip mtime0、特殊文件/setuid/绝对 symlink 拒绝、空钥拒绝、
  压缩白名单 none/gzip 与 `boot.initrd.compressor=gzip` 一致）。
  不在 Nix 侧另写 cpio 逻辑，避免双组装路径漂移（P1-A 本意）。
- derivation 内调用该脚本须以 store 路径引用脚本文件并 pin
  python3；脚本自测（现 36/36，线 AK 后）纳入 checks（§5）。
- 产出：`initrd-UNVERIFIED.cpio.gz` + `manifest.json`
  （contract 哈希、钥指纹、模块清单哈希、每文件 SHA256、
  压缩后体积、nixpkgs rev、构建命令）。manifest 不含私钥/
  设备标识/序列号真值。
- 确定性验收：同输入两次构建字节一致（脚本已保证 staging
  确定性；derivation 侧须保证 staging mtime/uid 归一或依赖
  脚本归一，定版实测）。

## 5. checks 设计（有 nix 后，H-3 落点）

| check | 内容 | 关闭项 |
|---|---|---|
| 空钥负向 | authorizedKeys=[] 时 stage1 derivation 与 nixosSystem 求值均失败 | H-3、P1-B |
| 契约一致 | contract 值与 stage1 渲染脚本、usb-gadget.nix 渲染结果逐项相等（IP/MAC/VID:PID/顺序/端口） | P1-A |
| stage1 合成 | `test-stage1-synthetic.py` 20/20 在 check 内实跑 | 线 A 不变量 |
| 打包自测 | `package-probe-image.py --self-test`（36 例）实跑 | 线 K/AK |
| cmdline 派生 | UKI `.cmdline` 候选串 == kernelParams+contract 追加，ASCII-only、无禁词 | P2-5 |
| 体积/内容审计 | initrd ≤32 MiB、无私钥形态、无 OUT 模块、ELF machine=aarch64 | H-5 |
| 通用内核警示 | dry-run 拖入通用内核时 check 明示失败/警告不静默 | P1-2 实证 |

checks 全绿只证明构建侧一致性，不证明 UDC/ADSP（D-USB-1）、
DT overlay 合并、KMI 候选兼容或可启动。

## 6. 落地批次与门禁（未执行）

1. **批次 W1（纯新增、低风险）**：`lib/onyx-contract.nix` +
   `stage1/default.nix` + flake packages/checks 输出；不改
   stage2 模块与脚本本体（渲染占位符为 W2）。前置：有 nix 主机
   求值、选项名复核、flake.lock 生成。
2. **批次 W2（单点化）**：stage1 脚本模板化 + usb-gadget.nix
   读 contract；契约一致 check 上线。前置：W1 checks 绿。
3. **批次 W3（闭包注入）**：模块/固件清单注入与哈希校验。
   前置：候选 KMI 定版（symvers+protected 两表）、固件闭包
   清单定版；在此之前 derivation 只产无模块骨架并明示。
4. **批次 W4（UKI 消费，P1-C）**：UKI 组装 derivation 消费
   内核+initramfs+stub，cmdline 派生校验。前置：存储门禁
   PL-01..09、stub 来源二选一记决策日志、探针授权另行。
5. switch_root/持久形态（T7–T9、D-5）独立批次，不与 W1–W4
   混批；stage2 接管不重建、主机密钥/日志持久化、序列号
   持久化（P2-6）在该批次定版。

每批独立提交、独立静态回归；改构建输入须另行定版授权，
本设计不构成授权。

## 7. 风险与未关闭

- NixOS 选项名（extraFiles 等）本设计**刻意不依赖**；若 W1
  实测发现 packages 路径与 nixosSystem 共享 contract 有求值
  耦合（如空钥断言连带 packages 不可构建），须登记并调整
  断言位置，不得以占位钥绕过。
- busybox/dropbear 在 pin 的 nixpkgs 中 aarch64 可用性、静态
  变体、体积均未实测；dropbear `-D` 语义、熵源阻塞（A10）
  未关闭。
- impure 模块注入使构建不可纯复现；manifest 哈希是补偿而非
  等价物，长期归宿（本地 binary cache/私有 flake input）
  待决策。
- UDC/ADSP、DT overlay 合并、ramoops 保留区、看门狗、ttyGS0
  节点/ACM getty 认证：状态不变，探针/D 项门禁。
- 本设计不改变 L0 冻结、DT 单发布禁令（无 `.dtb` 段/ESP dtb）、
  双 bootloader 关、探针 NO-GO 与 UNVERIFIED 口径。
