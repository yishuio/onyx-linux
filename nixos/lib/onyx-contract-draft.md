# ONYX-LINUX `lib/onyx-contract.nix` 草案（设计 only）

- 日期：2026-12-24（Asia/Shanghai）；并行线 BG。
- 性质：**主机侧设计 only。** 本文件为唯一新增；**未创建
  `onyx-contract.nix` 本体，未改任何构建输入**（`flake.nix`、
  `modules/*.nix`、`hosts/**`、`stage1/*` 哈希与开工前一致，
  见 §8），未碰设备/共享看板。文中 Nix 代码为示意草案，
  不得直接粘贴启用；本机无 nix，未求值。
- 承接：[STAGE1_WIRING_2026-12-24.md](../../docs/nixos/STAGE1_WIRING_2026-12-24.md)
  §2.1（契约单点）/§5（checks）/§6 批次 W1–W2；
  [FLAKE_RECHECK_2026-12-24.md](../../docs/nixos/FLAKE_RECHECK_2026-12-24.md)
  P1-A/B、P2-5/6。探针 NO-GO、L0 冻结、UNVERIFIED 口径不变。

## 0. 定位与纪律

`lib/onyx-contract.nix` 定版形态 = **纯数据 attrset + 纯校验
函数**，三方消费者 import 同一份：

1. stage1 probe-initramfs derivation（渲染脚本占位符、生成
   `/etc/onyx/authorized_keys`、marker、manifest）；
2. stage2 模块（`modules/usb-gadget.nix` 等改读 contract）；
3. UKI 组装 derivation（`.cmdline` 派生与校验，W4）。

纪律（承 BC §2.1，本草案细化）：

- **纯数据**：contract 本体不含 derivation、不读环境、不
  `builtins.readFile` 设备/主机文件；唯一例外是引用公钥源
  **路径**（§3），钥文本不复制进 contract。
- **字段冻结**：字段名/类型定版时冻结；新增字段须登记消费者，
  删除/改名须三方同步同一批次。未知字段出现即 check 失败
  （§6），防拼写漂移静默失效。
- **值只搬不改**：首版全部值逐字搬自现状双写处（§2 出处表），
  单点化批次不顺带改值；改值另批并登记（接口顺序/VID:PID
  变更须 bump `bcdDevice` + 主机侧文档，现状注释同口径）。
- **不放秘密**：无私钥、无密码、无设备真序列号/IMEI/MAC
  真值；serial/MAC 为占位/本地管理地址（P2-6 持久化定版前）。

## 1. 草案全文（示意）

```nix
# lib/onyx-contract.nix — ONYX-LINUX shared contract (DRAFT, UNVERIFIED)
# Single source for stage1 probe initramfs, stage2 modules, UKI assembly.
# Pure data only: no derivations, no environment reads. Field names are
# frozen once landed; changing a value is a separate, logged batch.
{
  # Bump on any field add/remove/rename; consumers assert equality.
  contractVersion = 1;

  gadget = {
    # Linux Foundation multifunction composite ID; never impersonate
    # Xiaomi/Google. Own VID/PID required before any distribution.
    idVendor = "0x1d6b";
    idProduct = "0x0104";
    bcdDevice = "0x0100"; # bump on interface-order/VID:PID change
    manufacturer = "ONYX-LINUX";
    # NOTE: stage1/stage2 product strings differ today (see draft §2);
    # per-stage fields preserve both until a unification decision.
    productStage1 = "onyx stage1 (NCM+ACM) UNVERIFIED";
    productStage2 = "onyx minimal (NCM+ACM) UNVERIFIED";
    configuration = "NCM+ACM";
    # TODO(P2-6): per-install persisted serial; never IMEI/real serial.
    serialPlaceholder = "ONYX-UNVERIFIED-0000";
    # Locally administered unicast MACs, stable across boots.
    # TODO(P2-6): derive from persisted serial hash; never reuse
    # WLAN/Bluetooth MACs.
    devMac = "02:00:00:42:00:01";
    hostMac = "02:00:00:42:00:02";
    # Host-facing contract: ACM first, NCM second. Bind UDC last;
    # an already-bound gadget is adopted, never rebuilt.
    functionOrder = [ "acm" "ncm" ];
    gadgetName = "onyx0"; # /sys/kernel/config/usb_gadget/onyx0
  };

  network = {
    # Gadget link is not the host uplink: no DHCP, no gateway/DNS.
    deviceAddress = "172.16.42.1/24";
    hostAddress = "172.16.42.2/24"; # documentation/host setup only
  };

  ssh = {
    stage1Port = 2222; # dropbear, key-only
    stage2Port = 22;   # OpenSSH, key-only
    # Single key source; contract carries the path only, never key text.
    authorizedKeysPath = ../hosts/onyx-minimal/authorized-keys.nix;
  };

  probe = {
    # Content marker bound by scripts/package-probe-image.py
    # (--marker / onyx-probe-marker file). Changing it invalidates
    # previously packaged probe images by design.
    marker = "onyx-probe-1";
    # Probe-only cmdline additions, appended to boot.kernelParams
    # (the single source, line AX) by the UKI consumer. ASCII-only,
    # no dtb=/androidboot.* (validated, §5). Empty until a probe
    # switch is actually needed; do not pre-populate guesses.
    cmdlineAppend = [ ];
  };

  limits = {
    # Compressed probe initramfs budget (design §1.4 / H-5);
    # derivation asserts and fails the build when exceeded.
    probeInitramfsMaxMiB = 32;
  };
}
```

设计取舍说明：

- **`productStage1/Stage2` 分字段**：现状两处 product 串不同
  （stage1 `onyx stage1 …`、stage2 `onyx minimal …`，§2
  实测）。BC §2.1 示意写成单串，与现状不符；单点化若强行
  统一等于改值且丢失阶段可辨识性（主机侧枚举即可区分
  stage1/stage2，有诊断价值）。故首版保留双字段，统一与否
  另行决策登记，不在 W1/W2 顺带做。
- **`serialPlaceholder` 命名带 Placeholder**：防误读为真序列号
  来源；P2-6 定版（rootfs 状态持久化随机 serial）后此字段
  应删除或改名为 fallback，届时 bump `contractVersion`。
  stage1 脚本现支持 `ONYX_GADGET_SERIAL` 环境覆盖，渲染后
  覆盖入口保留与否 W2 定版时登记（保留则 check 须覆盖
  覆盖路径不绕过脱敏纪律）。
- **`hostAddress` 只作文档值**：设备侧不配置 .2；字段存在是
  为了主机侧设置文档与 check 能引用单点，避免第三份手写。
- **`cmdlineAppend = [ ]`**：探针开关（如 `onyx.stage1.*`）
  现无实需，不预填猜测值；UKI 消费者（W4）派生 =
  `boot.kernelParams ++ contract.probe.cmdlineAppend`。
- **不收录**：`boot.kernelParams` 本体（单点在
  `modules/onyx-hardware.nix`，线 AX 已钉，contract 不复制）、
  compressor（同上，gzip 已钉）、hostPlatform（单写于
  onyx-hardware.nix，P0-C1）、模块闭包清单（外部注入，
  BC §4.2）、固件清单。contract 只收「多消费者手写同值」
  的项，单消费者值留在原地，防 contract 膨胀成第二配置源。

## 2. 值出处表（文本实测，2026-12-24）

| contract 字段 | 现状出处（双写处） | 一致性 |
|---|---|---|
| idVendor/idProduct/bcdDevice | `stage1/onyx-usb-gadget.sh`、`modules/usb-gadget.nix` | 一致 `0x1d6b/0x0104/0x0100` |
| manufacturer/configuration | 同上两处 | 一致 |
| productStage1/Stage2 | 同上两处 | **不一致**（见 §1 取舍） |
| serialPlaceholder | stage1 默认值（可 env 覆盖）、usb-gadget.nix 写死 | 值一致，覆盖面不一致 |
| devMac/hostMac | 同上两处 | 一致 |
| functionOrder | 两处注释+ln 顺序（acm→ncm） | 一致 |
| deviceAddress | stage1 init `ip addr add`、usb-gadget.nix networkd | 一致 `172.16.42.1/24` |
| hostAddress | 两处注释（主机侧静态 .2） | 一致（仅注释） |
| ssh.stage1Port | stage1 init dropbear `-p 2222` | 单写 |
| ssh.stage2Port | configuration.nix OpenSSH（默认 22 口径） | 待求值复核是否显式 |
| probe.marker | `package-probe-image.py` 自测/合成值 `onyx-probe-1` | 脚本侧单写，derivation 须引用 contract 传入 `--marker` |
| limits.probeInitramfsMaxMiB | INITRAMFS_USB_DESIGN §1.4（32 MiB） | 设计值，未构建实测 |

## 3. 公钥单点（P1-B 关闭方式细化）

- 唯一钥源：`hosts/onyx-minimal/authorized-keys.nix`（现状
  故意为空、configuration.nix 断言 fail-closed）。
- contract 只带 `ssh.authorizedKeysPath`；消费者
  `import contract.ssh.authorizedKeysPath` 取列表。
  路径相对 contract 文件解析，移动任一文件须同步——check
  以「import 成功且为 list」兜底（§6）。
- stage1 derivation 由同一列表生成 `/etc/onyx/authorized_keys`
  （每行一钥、0600）；空列表或非 `ssh-`/`sk-` 前缀时
  **构建失败**，与 stage2 断言同规则，不许探针绕过。
- 钥指纹（规范化钥行 SHA256）入构建 manifest；contract 与
  manifest 均不记录私钥、不记录钥来源环境信息。
- 本草案不改钥源文件、不注入占位钥；空钥现状下 W1 的
  packages 输出预期构建失败即为正确行为（BC §7 已登记
  求值耦合风险，断言位置调整不得以占位钥绕过）。

## 4. 消费者接线（W1/W2，未执行）

| 消费者 | 读法 | 批次 |
|---|---|---|
| `stage1/default.nix` derivation | flake `callPackage ./stage1 { inherit contract; }`，渲染脚本占位符、生成 authorized_keys/marker/manifest | W1 新增、W2 模板化 |
| `modules/usb-gadget.nix` | 模块参数注入 contract（`specialArgs` 或 import，定版二选一登记），脚本串与 networkd 地址改读字段 | W2 |
| `hosts/onyx-minimal/configuration.nix` | sshd 端口/钥源路径改读 contract（钥列表仍 import 钥源） | W2（可选，防大改） |
| UKI 组装 derivation | `.cmdline` = kernelParams ++ probe.cmdlineAppend，ASCII/禁词校验 | W4 |
| checks | §6 全项 | W1 起 |

注入方式纪律：stage2 侧优先 `specialArgs.contract` 单点注入，
避免各模块各自 `import ../../lib/...` 形成多路径漂移；
定版时若选 import，须全模块统一一种。选项名/参数机制
记忆未验证，有 nix 后求值复核。

## 5. 校验函数设计（纯函数，随 contract 或 lib/validate）

定版二选一并登记：(a) contract 文件内附 `validate` 函数
（数据与校验同文件，import 即得）；(b) 独立
`lib/onyx-contract-validate.nix`（数据文件保持纯字面量，
便于非 Nix 工具解析比对）。**倾向 (b)**：打包脚本/check
可用文本解析核对字面量，函数逻辑不污染数据面。

校验项（全部 fail-closed，任一不过即构建/check 失败）：

1. 字段集精确匹配冻结清单（多/少字段均失败）；
   `contractVersion` 与消费者期望相等。
2. VID/PID/bcd 形如 `0x[0-9a-f]{4}`；MAC 为本地管理单播
   （首字节 `02` 口径）且 dev≠host；地址为 RFC1918 /24
   且 device≠host、同网段。
3. `functionOrder` 为 `[ "acm" "ncm" ]` 的排列且首项 acm
   （顺序契约；改序须 bump bcdDevice 并改本校验，登记后行）。
4. 端口为 1–65535 整数且 stage1≠stage2。
5. marker 非空 ASCII、无空白；`cmdlineAppend` 每项
   可打印 ASCII（0x20–0x7E 内单 token、无空格）、不含
   `dtb=`/`androidboot.` 前缀（线 AK ASCII 硬化同口径）。
6. serialPlaceholder 不得形似真序列号/IMEI（纯数字长串
   拒绝）；product/manufacturer/configuration 非空 ASCII。
7. `authorizedKeysPath` import 结果为 list（内容校验归
   消费者断言，§3，不在 contract 校验内复制钥规则第二份——
   钥前缀规则单点在 configuration.nix 断言与 derivation，
   两处同规则由 check 对照，防三写）。

## 6. checks 落点（承 BC §5，本草案细化 contract 相关项）

- **契约一致**：渲染后 stage1 脚本、usb-gadget.nix 渲染结果
  与 contract 逐项相等（VID:PID/MAC/IP/顺序/端口/product
  分阶段串）；现状双写期（W2 前）先以文本 grep 对照表
  过渡，check 报告明示过渡形态，不假装已单点。
- **字段冻结**：§5.1 精确字段集 + version 断言。
- **负向**：空钥、坏 MAC、cmdlineAppend 含非 ASCII/`dtb=`、
  functionOrder 改序未 bump bcd——各一负例须失败。
- **marker 绑定**：derivation 传入 `--marker contract.probe.marker`
  且打包验收通过；改 marker 后旧镜像验收失败（预期行为，
  check 明示）。
- checks 全绿只证明构建侧一致，不证明 UDC/ADSP、DT overlay、
  KMI 候选或可启动（BC §5 同口径）。

## 7. 落地顺序与未关闭

1. W1：落 `lib/onyx-contract.nix`（§1 全文）+ validate +
   flake packages/checks 骨架；不改 stage2/脚本本体。
   前置：有 nix 求值、flake.lock、选项名复核。
2. W2：stage1 脚本模板化 + usb-gadget.nix 读 contract +
   契约一致 check 上线；product 双串/serial 覆盖入口在此
   批次登记决策。
3. W3/W4 不变（闭包注入、UKI 消费，门禁见 BC §6）。

未关闭：全部 Nix 语义未求值；stage2Port 是否显式配置待
复核；specialArgs vs import 注入方式待定版；P2-6 serial/
MAC 持久化、own VID/PID（分发前）、marker 变更流程均未定版。
本草案不构成改构建输入授权。

## 8. 本线实证（主机侧）

- 只读核对：`docs/nixos/STAGE1_WIRING_2026-12-24.md` 全文；
  `nixos/` 内契约值 grep（IP/MAC/VID:PID/serial/端口/marker/
  kernelParams/compressor）逐项登记 §2。
- 构建输入未改：`flake.nix` `7d20cbab…c003`、
  `modules/onyx-hardware.nix` `fc9ebba5…2871`、
  `modules/usb-gadget.nix` `9dbd4d74…fed3`、
  `hosts/onyx-minimal/configuration.nix` `f4623e9a…d3ed`、
  `stage1/onyx-stage1-init.sh` `64d78883…396`、
  `stage1/onyx-usb-gadget.sh` `505cf76c…b36`（开工前实测，
  本线未写这些文件）。
- 唯一新增本文件；未接静态回归（并行冲突规避，集成线后续
  收录时同步索引/回归口径）。
