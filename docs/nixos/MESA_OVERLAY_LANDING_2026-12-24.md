# ONYX Mesa overlay 落地设计（2026-12-24，并行 DP）

- 范围：主机侧设计 only。未碰设备、未改共享看板、**未改任何构建输入**（`nixos/flake.nix` SHA256 前缀 `7d20cbab…`、`hosts/onyx-minimal/configuration.nix` `f4623e9a…`、`modules/onyx-hardware.nix` `fc9ebba5…`，开工前复检与 CI/CM/DH 登记一致）；未求值 Nix（本机无 `nix`）、未构建 Mesa、未物化 overlay/补丁文件。本文 Nix 代码均为示意草案，**不得直接粘贴启用**。
- 定位：把 [mesa-onyx-draft.md](../../nixos/overlays/mesa-onyx-draft.md)（CI）的 M1–M5 批次，按 [MESA_PIN_2026-12-24.md](MESA_PIN_2026-12-24.md)（CM）实测与 [mesa-825-backport.md](../../patches-draft/mesa-825-backport.md)（DH）草案更新为可执行落地契约。CI 中已被 CM 推翻的前提（「nixpkgs 现成 Mesa 不含 KGSL 后端、须改构建选项」）在本文按新口径重述，历史文档不回改。
- 证据等级：`设计`，输入为 `源码依据`（CM pin 源码实测、DH /tmp 试打 + checker PASS_STATIC_ONLY 9/0）。onyx 上 Vulkan 枚举、Zink GL、GBM 合成仍为零实测；L0 GPU OUT 冻结、G1→G2→G3 门序、探针 NO-GO、产物 UNVERIFIED 口径均不变。本文不构成构建或上机授权。

## 1. 落地前提（CM/DH 后定版口径）

| 项 | 定版 | 依据 |
|---|---|---|
| pin 身份 | nixpkgs `b0447f79…` 内 Mesa **26.3.3**（tag `fdf425f6…`） | CM §2 |
| 构建选项差集 | **为空**：pin 默认已含 `freedreno-kmds=msm,kgsl,virtio,wsl`、Gallium `freedreno/zink/llvmpipe`、Vulkan `freedreno`、GBM | CM §3 |
| overlay 唯一理由 | 回移 Adreno 825 设备条目（26.3.3 设备表 86 条无 825，checker FAIL 6/3） | CM §4① |
| 补丁形态 | 单文件纯插入 +28 行 `freedreno_devices.py`，三处适配已登记，草案期 checker PASS_STATIC_ONLY 9/0（87 条） | DH §3/§6 |
| GL 路线 | vendor KGSL 下无 Gallium-KGSL 后端，GL 唯一 Zink→Turnip；`freedreno-kmds` 含 `kgsl` 不得宣称原生 GL | BP/CD，CM §4② 复核 pin 成立 |
| override 参数面 | `galliumDrivers/vulkanDrivers/eglPlatforms` 等为函数参数；`hardware.graphics.package` 选项名已核（源码文本级，未求值） | CM §3 |

推论：落地差集 = **一个补丁、零选项改动、零依赖抬升**。任何超出此差集的改动（裁剪驱动、抬 src、改属性组、加裸 id 行）均不在本设计内，须另行立项。

## 2. 决策门（落地前置，不得默认）

路径 A（回移补丁，DH 草案）与路径 B（等含条目 release 整 pin 升级）二选一仍为决策项（CM §5）。本文按路径 A 写落地契约，但**物化任何文件前**须满足：

1. DECISION_LOG 明示选 A 及理由变更——触发理由是「pin 版本缺条目」，与 CI §5「默认零补丁、仅 patch 字节非零时立项」条款不同，不得借用该条款（DH §5）。
2. 若选 B：本文仅作归因基线存档，不物化 overlay/补丁；等待期 CD §5 阶梯第 1 级不得在条目缺失状态下执行并误判 KGSL 故障（CM §4①）。
3. 选 A 不预判渲染等价：DH §4 属性组演进未回移（`QCTDD10982019`、`has_fs_wave_pair_mode` 等），等价性 `未知`，以 G2 像素校验判定。

## 3. 文件布局（选 A 时物化，本文不物化）

```
nixos/
  overlays/
    mesa-onyx.nix                 # overlay 本体（§4）
    patches/
      mesa-825-backport.patch     # DH §3 diff 物化，落盘字节重新登记 SHA256
  hosts/
    onyx-desktop/                 # 新增桌面 host（§5），onyx-minimal 不动
      configuration.nix
```

- 补丁文件内容以 DH §3 diff 为准，物化时逐字抽取、重新登记 SHA256（DH 草案哈希 `4231f677…` 只绑定草案文本，不绑定落盘文件）；补丁头须含来源（主线 `afe44173…` 825 块）、适配三处说明、删除条件（§8），使补丁脱离本文可审计。
- 不新增第二个 nixpkgs input、不 fork Mesa src、不顺带改 libdrm/wayland/llvm（CI §1.2/§2 禁止项不变）；依赖不满足即停下登记 pin 决策。
- 专有固件（`gen80600_gmu.bin` 等）不进 overlay 产物，本机取件、单独登记（CI §1.3）。

## 4. overlay 本体设计

命名沿用 CI §3 倾向：新属性名 `mesa-onyx`，不覆盖 `mesa` 本身，使「谁在用自建 Mesa」可审计、混用可检查（§7 闭包审计）。形态示意（**草案，未求值**）：

```nix
# nixos/overlays/mesa-onyx.nix — DRAFT ONLY, not evaluated
final: prev: {
  mesa-onyx = prev.mesa.overrideAttrs (old: {
    patches = (old.patches or [ ]) ++ [ ./patches/mesa-825-backport.patch ];
  });
}
```

- 只追加补丁，不动 mesonFlags、不动驱动列表（差集为空，§1）；若求值实测发现 `overrideAttrs` 追加 `patches` 与 nixpkgs 既有补丁（`opencl.patch`、panfrost fetchpatch，CM §2）顺序/冲突问题，逐个登记去留，不私自删既有补丁。
- 运行时选择变量（`MESA_LOADER_DRIVER_OVERRIDE`/`GALLIUM_DRIVER`/`VK_ICD_FILENAMES`）不烘进 derivation，归会话模块（CI §1.4、CD §3）。
- 若求值证明显式指向不可行（图形栈组件硬编码 `pkgs.mesa` 致混用不可避免），退回覆盖 `mesa` 并登记影响面清单（CI §3 既有退路），不得静默混用两份 Mesa。

## 5. 桌面 host 接线设计

- 新增 `nixosConfigurations.onyx-desktop`（flake outputs 增一项），单独引用 overlay；`onyx-minimal` 保持零图形闭包、不 import overlay（CI §1 隔离，倾向配置级隔离 (a)）。
- 图形指向：`hardware.graphics.package = pkgs.mesa-onyx;`（选项名 CM §3 源码核实；`package32`/`enable32Bit` 在 aarch64 不设置，断言仅 x86_64）。示意，未求值。
- ICD/GBM 发现优先靠图形模块既有搜索路径；`VK_ICD_FILENAMES` 只作会话级选择、不写全局环境（CI §4）。构建后实测 ICD JSON 文件名与 `library_path`、GBM backend 加载对象，登记入构建记录；验收以日志/映射实证，不以「配置写了」为据。
- 会话变量作用域最小化：只注入合成器及其子进程；SSH/诊断面与 stage1/L0 不设（CI §4）。
- 桌面 host 其余内容（合成器、输入、电源）不在本文范围，按 DESKTOP_PREREQUISITES / DESKTOP_UPDATE 门序另批；本文只定 Mesa 一包的接线面。

## 6. 落地批次（更新 CI §7）

| 批次 | 内容 | 前置 | 关闭的未关闭项 |
|---|---|---|---|
| M0 决策 | 路径 A/B 定版入 DECISION_LOG（§2） | — | 立项门 |
| M1 求值侦察（剩余） | 有 nix 主机：生成 `flake.lock`、aarch64 求值、cache 命中实测、override/图形选项求值复核 | nix 可用；不改 flake 输入。版本/选项/三复跑已由 CM 关闭，不重做 | 求值面 |
| M2 物化 | 写 §3 文件布局：补丁落盘登记哈希、overlay 本体、桌面 host 骨架；补丁后源码复跑 checker 本地模式 PASS 并登记（DH §5 验收①，对实际物化字节重跑） | M0 选 A + M1 | 物化面 |
| M3 首建 | aarch64 构建机（原生优先；交叉路径须实测登记，不硬凑）出产物，§7 验收全过 | M2；构建机就绪。不在 onyx 本机首建（CI §6） | 构建面 |
| M4 会话接线 | 图形模块指向 + 会话变量定版机制 | M3；G1 KMS 前置状态明确 | 接线面 |
| M5 上机阶梯 | CD §5 六级串行，G2 判定 | L1 枚举条件（KGSL/GMU/zap 就绪）、单独上机授权 | 渲染面 |

任一批次失败停在该批归因，不跳批用桌面现象反推构建问题。M2 前 checker 复跑 FAIL 即停：先排除补丁未生效/物化字节漂移，再谈构建。

## 7. 构建与验收契约

构建记录登记（SBOM 口径）：构建机身份、nix 版本、nixpkgs rev、overlay/补丁文件 SHA256、Mesa version/src 哈希、mesonFlags 全量（预期与 pin 默认逐字一致，差集为空本身须实证而非假设）、构建时长与闭包增量、cache 命中率。

产物验收（M3 批次内，不依赖上机）：

1. ELF machine 为 aarch64；产物内无专有固件文件。
2. ICD JSON 存在且 `library_path` 指向本产物；Turnip 驱动文件在产物内（确切文件名以实测登记）。
3. Zink 与 llvmpipe Gallium 驱动文件在产物内（llvmpipe 为可观测降级，禁止静默冒充硬件 PASS）。
4. 差集审计：`nix derivation show`（或等价）对比 `mesa-onyx` 与 pin 默认 Mesa，差集应恰为一个补丁；多出项须解释或消除。
5. 闭包审计：`onyx-minimal` 闭包不含 mesa 路径；桌面配置闭包内 Mesa 实例唯一（EGL/Vulkan ICD 同源）。
6. 补丁后 checker 复跑记录（M2）与三复跑记录绑定本次 pin 齐全。

上机验收按 CD §5 六级阶梯；第 1 级（Vulkan 枚举）失败时先排除补丁未生效，再归因 KGSL/GMU（DH §5）。构建 PASS / checker PASS 均不升级为枚举或渲染证据。

回滚：overlay 为 opt-in，移除桌面 host 引用即回 cache 版 Mesa（无 825 条目、桌面回 llvmpipe 诊断形态）；NixOS generation 回滚只回系统配置，不涉及 Android 分区/bootloader。

## 8. 删除与升级条件

- pin 升级到含 825 条目的 Mesa 版本后补丁自然删除，overlay 本体随之评估去留（差集归零则整 overlay 删除、桌面 host 回 `pkgs.mesa`）；删除同批重跑三复跑（CM §5 路径 B 方法：新 pin `common.nix` 定版本 → checker `--fetch-mesa-ref` → `drm/meson.build` 对照 → `default.nix` 默认值 diff）。
- 补丁与新 pin 冲突（context 不匹配）即删除信号，不得强行 rebase 私藏（DH §5）。
- 换 pin 的整闭包影响（stateVersion/选项名/cache）按 flake 既有要求复核，不只为 Mesa 仓促升 pin（CM §5 路径 B 风险）。

## 9. 边界与未关闭

- 未关闭：路径 A/B 决策、flake.lock 与 aarch64 求值、cache 命中、ICD/GBM 产出形态、交叉构建可行性、构建时长/闭包增量——待 M0–M3 实测，本文名字与数值不作已核引用（CM 已核项除外并已标注）。
- 运行时 chip_id patch 字节（AY §3.1）、GMU 固件本体、zap 保留区、dmabuf/modifier 与 explicit sync（CD §4）不变；overlay 建成不关闭其中任何一项。
- DH §4 等价性残余不变：回移条目与主线条目不等价证明，G2 像素校验为唯一判定。
- L0 GPU OUT 冻结、G1→G2→G3 门序、探针 NO-GO、UNVERIFIED 禁刷不变；本文不产生构建/上机授权。

## 10. 来源

1. 本项目既有报告：[mesa-onyx-draft.md](../../nixos/overlays/mesa-onyx-draft.md)（CI 隔离/批次/验收契约）、[MESA_PIN_2026-12-24.md](MESA_PIN_2026-12-24.md)（CM pin 身份、差集为空、FAIL 记录、路径 A/B）、[mesa-825-backport.md](../../patches-draft/mesa-825-backport.md)（DH 补丁草案、试打与 checker 实跑、删除条件）、[ZINK_ROUTE_2026-12-24.md](../hardware/ZINK_ROUTE_2026-12-24.md)（CD 路线与六级阶梯）、[GALLIUM_ID_2026-12-24.md](../hardware/GALLIUM_ID_2026-12-24.md)（BP 无 Gallium-KGSL 后端）。
2. 方法：设计综合，未取新源码、未求值、未构建、未碰设备/共享看板/构建输入；构建输入哈希开工前复检见文首。
