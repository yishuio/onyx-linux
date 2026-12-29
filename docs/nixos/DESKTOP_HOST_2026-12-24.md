# ONYX desktop host 草案（2026-12-24，并行 DU）

- 范围：主机侧设计 only。未碰设备、未改共享看板、**未改任何构建输入**（`nixos/flake.nix` SHA256 前缀 `7d20cbab…`、`hosts/onyx-minimal/configuration.nix` `f4623e9a…`、`modules/onyx-hardware.nix` `fc9ebba5…`、`modules/usb-gadget.nix` `9dbd4d74…`，开工前复检与 DP 登记一致）；未求值 Nix（本机无 `nix`）、未构建、未物化 `onyx-desktop` host 或任何模块文件。本文 Nix 代码均为示意草案，**不得直接粘贴启用**，选项名须在 pin 的 nixpkgs 下首次求值时逐项复核。
- 定位：把 [DESKTOP_PREREQUISITES.md](DESKTOP_PREREQUISITES.md)（GNOME 首试、KDE 后对照、门禁 G1–G6）与 [DESKTOP_UPDATE_2026-12-24.md](DESKTOP_UPDATE_2026-12-24.md)（面板 DSC / 触摸 18×39 参数冻结、overlay 合并硬前置）的结论，落成一个可分批物化的 NixOS host 结构设计；Mesa 一包的接线面以 [MESA_OVERLAY_LANDING_2026-12-24.md](MESA_OVERLAY_LANDING_2026-12-24.md)（DP）为准，本文只引用不重述其批次。电源面以 [power-policy-draft.md](../../nixos/power-policy-draft.md)（AR）为准。
- 证据等级：`设计`。onyx 本机 Linux 桌面功能验证仍为零；L0 冻结（桌面/触摸/GPU 硬件渲染均 OUT）、G1→G2→G3 串行门序、探针 NO-GO、产物 UNVERIFIED 禁刷口径均不变。本文不构成构建、上机或刷写授权。

## 0. 一句话结论

新增独立 host `onyx-desktop`（与 `onyx-minimal` 并列、共享硬件/网络/登录底座、独占图形闭包），host 内部按门禁分三档启用（探针档 → GNOME 档 → 日常档），每一档的开启都以对应 G 门实测 PASS 为前置，而不是以「配置写好了」为前置。桌面 host 的存在本身不改变 L0：`onyx-minimal` 闭包零图形、SSH/USB 通道独立存活、桌面崩溃不拖垮登录与 generation 回滚，是本设计的硬约束而非优化项。

## 1. 设计原则

1. **配置级隔离**：桌面只进 `onyx-desktop`，`onyx-minimal` 不 import 桌面模块、不引用 Mesa overlay（沿用 CI/DP 的隔离倾向 (a)）。验收以闭包审计为准（§9），不以 import 列表目视为准。
2. **门禁驱动启用**：host 文件可以先于 G 门物化（骨架档），但合成器/DM/触摸守护等服务的 `enable` 必须与 G 门状态绑定；禁止「先全开、再看哪坏」——那会把 G1 modeset 失败、G2 GBM 失败、G3 触摸缺失混成一团不可归因的现象。
3. **单一事实源**：内核参数、钥源、gadget 地址、电源策略只在一处定义，桌面 host 引用不复制。尤其 cmdline 仍以 `modules/onyx-hardware.nix` 的 `boot.kernelParams` 为唯一来源，桌面不得为显示调试私自加参数（`consoleblank=` 等须过 cmdline 白名单评审，AR §3）。
4. **失败可降级且可观测**：每一档都有明确降级形态（§4 表），且降级必须明示（llvmpipe 冒充硬件、固定亮度冒充滑杆、无触摸冒充可用桌面，均禁止，沿用 DESKTOP_PREREQUISITES §4）。
5. **不预装未来**：G3 通过前不进双桌面、主题/扩展、索引服务（Akonadi/Baloo/Tracker）、HDR/VRR/分数缩放调校、Phosh/Plasma Mobile（禁止提前投入清单不变）。

## 2. 文件布局（物化时，本文不物化）

```
nixos/
  flake.nix                          # outputs 增 onyx-desktop 一项（§3），inputs 不动
  hosts/
    onyx-minimal/configuration.nix   # 不动
    onyx-desktop/
      configuration.nix              # 本设计 §5 骨架
  modules/
    onyx-hardware.nix                # 既有，两 host 共享
    usb-gadget.nix                   # 既有，两 host 共享
    power-policy.nix                 # AR 草案落点，L0 起可用，两 host 共享
    desktop-gnome.nix                # 新增：GNOME/Mutter + 会话变量 + dconf 默认
    touch-daemon.nix                 # 新增：THP 解码守护服务化（G3 档才 enable）
  overlays/
    mesa-onyx.nix                    # DP §3/§4，仅 onyx-desktop 引用
    patches/mesa-825-backport.patch  # DP 路径 A 物化时
```

- 共享底座抽取时机：`onyx-minimal` 与 `onyx-desktop` 共用的用户/钥/SSH/journal/时区段，首批允许在桌面 host 内以 import 共享模块的方式复用；若出现第三个 host 或两处开始漂移，再抽 `modules/onyx-base.nix` 并同批改两 host——抽取是重构批次，不与桌面首建混批，避免 minimal 闭包被无意改变。
- 钥源：沿用唯一钥源设计（[KEY_INJECTION_2026-12-24.md](KEY_INJECTION_2026-12-24.md)）；桌面 host 不得新增第二份 authorized_keys、不得为桌面登录另设密码用户。真实钥注入仍是用户动作，空钥 fail-closed 断言在桌面 host 同样生效（§5）。
- 专有固件（GMU、触摸双供 fw/thp、AW/SIA 等）不进 host 闭包、不进 overlay 产物；本机取件、单独登记、运行时路径由模块选项指向（供给侧未闭包，见固件闭包文档口径，本文不预设路径已存在）。

## 3. flake 接线设计

示意（**草案，未求值**）：

```nix
# flake.nix outputs — DRAFT ONLY, not evaluated
outputs = { nixpkgs, ... }: {
  nixosConfigurations.onyx-minimal = nixpkgs.lib.nixosSystem {
    modules = [ ./hosts/onyx-minimal/configuration.nix ];
  };
  nixosConfigurations.onyx-desktop = nixpkgs.lib.nixosSystem {
    modules = [ ./hosts/onyx-desktop/configuration.nix ];
  };
};
```

- 不新增 input、不动 pin（nixpkgs `b0447f79…`）；Mesa 路径 A/B 决策（DP §2 的 M0 门）未定版前，桌面 host 骨架不得引用 overlay——骨架档先以 pin 默认 Mesa（无 825 条目）求值/构建验证结构，图形档开启与 M0 决策绑定。选 B（等 release 升 pin）时桌面 host 结构不变，仅 Mesa 来源回到 `pkgs.mesa`。
- overlay 引用落点二选一，物化批定版并登记：(i) 桌面 host 内 `nixpkgs.overlays = [ (import ../../overlays/mesa-onyx.nix) ];`（配置级隔离最直观，倾向此项）；(ii) flake 层传 `pkgs` 实例。无论哪种，`onyx-minimal` 求值结果不得出现 `mesa-onyx` 属性被实际构建的路径（闭包审计 §9.5）。
- `flake.lock` 生成、aarch64 求值、cache 命中实测属 DP 的 M1 批次，桌面 host 首建与之同批验收，不另起一套构建记录。

## 4. 分档启用（与 G 门绑定）

| 档 | 开启内容 | 前置（实测，非配置） | 降级形态 |
|---|---|---|---|
| D0 骨架档 | host 结构、共享底座、power-policy、SSH/gadget；无合成器、无 DM | L0 minimal 验收通过（冷启动 systemd、gadget+SSH、UFS、电量可读+battery-guard） | 即 minimal 本身；此档只证明 host 结构可求值/可构建/可回滚 |
| D1 显示探针档 | 图形模块指向 Mesa（DP M4）、手动启动 Mutter（无 DM、autologin 或 SSH 拉起）、整数缩放 2、llvmpipe 可观测降级 | G1 前置：运行时 FDT 含 o10u 面板+`novatek@0`+`xiaomi_touch` 节点（overlay 合并证据）、本机面板供身份已记录（本机已定版 `o10u_42_02_0a`，不写死全机型）、default-panel 指向已记录；DP M0–M3 完成 | simpledrm/fbcon 日志屏或黑屏+SSH；GBM 失败不强行上桌面（G2 降级） |
| D2 GNOME 档 | GNOME Shell + 内置 OSK、触摸守护 enable、UPower 只读展示、亮度滑杆、熄屏锁屏 | G1、G2、G3 逐门 PASS（判据见 DESKTOP_PREREQUISITES §4 + UPDATE §5 增量） | 无触摸时退回 D1 展示形态并明示；音频缺失以无声桌面标注（G4 不阻塞） |
| D3 日常档 | G4 音频、G5 电源整合、传感器旋转、Wi-Fi/BT 体验项、分数缩放/中文输入按用户决策 | G4、G5 PASS；缩放值与中文输入需求经用户定版 | 固定亮度+SSH 读电量；固定竖屏；gadget 网络为准 |
| — 挂起 | 不进任何档 | G6 单独评审（默认禁用、target 掩码，AR §2） | DPMS off idle 即默认形态，明示「不支持挂起」 |

档位实现形态：以模块选项（如 `onyx.desktop.stage = "probe" | "gnome" | "daily";`，示意名）或分文件 import 列表实现均可，物化批选一并登记；关键是**档位切换 = 一次 generation 变更**，可回滚、可审计，不做运行时开关偷偷改服务集。NixOS `specialisation` 不作首选：它会让同一 generation 内含多套闭包，放大磁盘与审计面；若日后需要「开机选桌面/minimal」，优先以两个 host 的 generation 并存实现（同一 rootfs、不同 generation），其引导选择机制待 ESP/UKI 落地批定版，本文不预设。

## 5. host 配置骨架设计

示意（**草案，未求值；选项名记忆核对，首次求值逐项复核**）：

```nix
# hosts/onyx-desktop/configuration.nix — DRAFT ONLY, not evaluated
{ lib, pkgs, ... }:
let
  authorizedKeys = import ../onyx-minimal/authorized-keys.nix; # 唯一钥源，路径物化批定版
in
{
  imports = [
    ../../modules/onyx-hardware.nix
    ../../modules/usb-gadget.nix
    ../../modules/power-policy.nix      # AR 落点，未物化
    ../../modules/desktop-gnome.nix     # D1 起，stage 选项控制 enable
    # ../../modules/touch-daemon.nix    # D2 起
  ];

  # 与 minimal 相同的 fail-closed：空钥拒绝构建（登录死锁防线不因桌面放宽）
  assertions = [
    {
      assertion = authorizedKeys != [ ];
      message = "onyx-desktop: authorized keys empty; refusing (fail-closed).";
    }
  ];

  networking.hostName = "onyx-desktop";
  # 网络/SSH/用户/journal/时区：与 minimal 同口径（gadget 静态地址、key-only、
  # mutableUsers=false、persistent journal），物化批以共享模块或逐项对照登记，
  # 不得在桌面 host 静默放宽（密码登录、防火墙、sudo 模型变更须单独评审；
  # Wi-Fi 接入 D3 时防火墙必须复审，minimal 的 firewall=false 不得无条件继承到联网形态）。

  # 图形指向（DP §5）：D1 起，M0 选 A 时为 mesa-onyx，选 B/骨架档为 pkgs.mesa
  # hardware.graphics.package = pkgs.mesa-onyx;

  warnings = [
    "onyx-desktop UNVERIFIED: desktop gates G1-G6 not passed; not a usable desktop claim."
  ];

  # stateVersion 与 minimal 同为首次安装口径，物化批核对，不得因新增 host 另起数值
  system.stateVersion = "25.11";
}
```

骨架纪律：

- rootfs/ESP/bootloader 占位与 minimal 同状态（分区未定版、双 loader 关）；桌面 host 不得先行启用任一 loader 冒充可启动。
- `environment.systemPackages` 只放诊断工具；桌面应用选型在 D3 后按用户需求逐项加，不预装应用全家桶。闭包体积输入：桌面增量 GiB 量级（DESKTOP_PREREQUISITES §3 估算），存储布局定版时以实测闭包为准，不以估算划区。
- 会话变量（`MESA_LOADER_DRIVER_OVERRIDE`/`GALLIUM_DRIVER`/`VK_ICD_FILENAMES` 等）只注入合成器及其子进程，不写全局环境、不进 SSH/stage1（DP §5、CD §3）；具体变量集在 D1 批按 CD 路线定版并登记，llvmpipe 降级必须可观测（日志/环境明示），禁止静默软件渲染 PASS。

## 6. 显示与输入的配置面（参数已冻结、行为待测）

- **Mode/缩放**：单 mode 1280×2772@120、整数缩放 2（逻辑 640×1386）首试冻结（UPDATE §3.1/§3.2）；DFPS 不预设为 KMS 多 mode，VRR/HDR 不进首试。`msm_drm` 上报 mm 尺寸与 72.7×157.5 对照，偏差时以显式 monitors 配置覆盖并记录，不靠自动选择。
- **背光**：DCS 14 bit（max 16383/min 15/init 1228/fac max 10926）；滑杆映射用对数曲线、下限 DBV 15、上限先封 fac max（UPDATE §3.3）。配置面只登记映射意图，gsd/logind 实际写入路径与单调性属 G1/G5 实测；HBM/doze DBV 不进首试。
- **GBM 位深**：首试以 8 bpc scanout 为可接受 PASS，10 bpc 为加分项（UPDATE §3.4）；配置不预设 10 bpc 输出，AddFB 格式清单落盘为 G2 判据。
- **触摸**：解码守护产出 uinput MT（ABS 域即面板像素域 X 0..1279/Y 0..2771、10 slot、几何在守护内完成、libinput 矩阵默认恒等、残差偏离 >2% 回解码层查因）；守护服务须在 DM/合成器之前就绪、崩溃不拖垮 SSH，且与 `st_fts@49` 旁置节点在 libinput 清单中可区分（UPDATE §4、触摸校准/守护设计文档）。帧接口形态未定版前，守护模块只定服务契约（启动顺序、重启策略、录制回放开关默认关、日志落盘），不写死接口路径。
- **OSK/输入法**：GNOME 内置 OSK 为 D2 必备（无物理键盘）；中文输入需求未定版，D3 前只验证 OSK 基础可用，不深度整合输入法框架。KDE 对照时 plasma-keyboard/Maliit 打包状态另行核（DESKTOP_PREREQUISITES §2）。

## 7. 音频、电源、传感器、无线（后置档）

- **音频（G4）**：PipeWire+WirePlumber 为桌面消费层，ALSA 拓扑（AudioReach/ACDB/mixer）是设备层缺口；host 配置只预留 PipeWire 启用位，声卡未枚举前不宣称有声，静音放大器 L0 形态不变。ACDB/ACF 不得跨供/跨机型借用。
- **电源（G5）**：UPower 只读展示、临界动作只许 PowerOff 且为后备；桌面 idle 只熄屏+锁屏，自动挂起 AC/电池两档关；TLP/power-profiles-daemon/thermald 不装（AR §4）。battery-guard 独立于桌面，守护失效即停桌面长时运行。
- **传感器**：ADSP SSC 无 IIO 节点，自动旋转经 libssc→iio-sensor-proxy 桥接为并行体验项；D2 固定竖屏先行，mount matrix 标定后才开自动旋转，不阻塞桌面首试。
- **无线**：Wi-Fi/BT 为 D3 体验项；接入前防火墙与 SSH 监听面必须复审（minimal 的 gadget-only 假设失效点），NetworkManager 引入与否在该批定版，不预先塞进骨架档。

## 8. 构建与闭包纪律

- 首建不在 onyx 本机（DP §6 M3 同口径）：aarch64 构建机原生优先，交叉路径须实测登记。构建记录登记构建机、nix 版本、nixpkgs rev、overlay/补丁哈希（选 A 时）、闭包大小与 cache 命中率。
- 只构建一个桌面闭包首试（GNOME）；KDE 对照在 G3 通过后另批，不双桌面并行构建。
- 裁剪面：GNOME core-apps 裁剪、Tracker 等索引服务不预装；裁剪清单逐项登记，裁剪导致的功能缺失明示，不以「桌面版」名义含糊。
- 内核面不变：桌面 host 与 minimal 共用同一 vendor GKI + fragment 路线；桌面所需内核项（如 VT/seat 相关、evdev/uinput、DRM 节点权限）若 fragment 未覆盖，须走 fragment 变更评审并复核 KMI，不得在桌面 host 内以 kernelPatches 私自加项绕过 KMI 门。VT 缺失时 logind seat 行为未知（DESKTOP_PREREQUISITES §1），列为 D1 前核查项。

## 9. 验收契约（主机侧，逐档）

1. **求值**：pin 下 `onyx-desktop` 与 `onyx-minimal` 双双求值通过，弃用警告清零或逐项登记；选项名复核结果落盘。
2. **闭包隔离**：`onyx-minimal` 闭包不含 mesa/桌面路径；`onyx-desktop` 闭包内 Mesa 实例唯一（EGL/Vulkan ICD 同源，DP §7.5）。
3. **档位审计**：每一档的服务集与 §4 表逐项对照（骨架档无合成器/DM、D1 无 DM、挂起 target 掩码在所有档生效）。
4. **fail-closed**：空钥构建拒绝在桌面 host 复现；桌面服务崩溃注入（合成器 kill）后 SSH/gadget 仍可登录、generation 可回滚 minimal。
5. **降级明示**：llvmpipe/无触摸/无声/固定亮度等降级形态在构建记录与交付说明中逐项标注，不折入 PASS。
6. 上机验收不在本文：G1–G6 判据与降级见 DESKTOP_PREREQUISITES §4 + UPDATE §5，逐门实测、单独授权。

回滚：档位回退与 host 回退均为 generation 切换；移除 overlay 引用回 cache 版 Mesa（DP §7）；NixOS generation 回滚不恢复 Android 分区/bootloader，不得混淆宣称。

## 10. 落地批次

| 批次 | 内容 | 前置 |
|---|---|---|
| DU0 决策 | Mesa 路径 A/B（DP M0）、档位实现形态、钥源路径定版入 DECISION_LOG | — |
| DU1 骨架物化 | `hosts/onyx-desktop/` + flake outputs 一项 + power-policy 模块；双 host 求值与闭包隔离审计（§9.1–9.4） | nix 可用（DP M1）；L0 验收状态明确 |
| DU2 显示探针档 | desktop-gnome 模块（手动 Mutter 形态）、图形指向、会话变量定版 | DP M2–M4、G1 前置核查清单就绪 |
| DU3 GNOME 档 | DM/autologin 定版、触摸守护服务化、UPower/亮度接线 | G1–G3 PASS |
| DU4 日常档 | 音频/传感器/无线/缩放与输入法按用户决策 | G4、G5 PASS；用户定版项齐 |
| DU5 KDE 对照 | 同判据复测 KWin，定长期桌面 | G3 PASS 后；不与 GNOME 档并行调优 |

任一批次失败停在该批归因；桌面现象不得反推构建问题，构建 PASS 不得升级为桌面可用证据。

## 11. 边界与未关闭

- 未关闭：Mesa A/B 决策、flake.lock 与求值、桌面模块选项名、VT/seat 行为、触摸帧接口、音频拓扑、传感器桥接、Wi-Fi 形态、目标缩放与中文输入（用户决策）、ESP/引导选择机制——均待对应批次实测或定版，本文名字与数值不作已核引用（已标注来源者除外）。
- 本机面板供已定版 `o10u_42_02_0a` 只作本机记录，host 配置不得写死供别；双供共用 mode 表、on-command 按供选择的选择机制仍未知（UPDATE §1/§2）。
- L0 冻结、G 门序、挂起默认禁用、battery-guard 底线、探针 NO-GO、UNVERIFIED 禁刷不变；本文不产生构建/上机/刷写授权。

## 12. 来源

1. 本项目既有报告：[DESKTOP_PREREQUISITES.md](DESKTOP_PREREQUISITES.md)（选型、G1–G6 判据与降级、禁止提前投入）、[DESKTOP_UPDATE_2026-12-24.md](DESKTOP_UPDATE_2026-12-24.md)（DSC/背光/缩放/触摸参数冻结、overlay 合并硬前置）、[MESA_OVERLAY_LANDING_2026-12-24.md](MESA_OVERLAY_LANDING_2026-12-24.md)（DP：overlay 隔离、M0–M5、验收与回滚）、[MESA_PIN_2026-12-24.md](MESA_PIN_2026-12-24.md)（CM：pin Mesa 26.3.3 差集为空、无 825 条目）、[power-policy-draft.md](../../nixos/power-policy-draft.md)（AR：logind/UPower/守护契约）、[KEY_INJECTION_2026-12-24.md](KEY_INJECTION_2026-12-24.md)（唯一钥源）、既有构建输入 `nixos/flake.nix`、`hosts/onyx-minimal/configuration.nix`、`modules/onyx-hardware.nix`（只读复检哈希见文首）。
2. 方法：设计综合，未取新源码、未求值、未构建、未碰设备/共享看板/构建输入。
