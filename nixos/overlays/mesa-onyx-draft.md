# ONYX Mesa overlay 草案（2026-12-24，并行 CI）

- 范围：主机侧设计 only。未碰设备、未构建 Mesa、未求值 Nix、**未改任何构建输入**（`flake.nix` / `configuration.nix` / `onyx-hardware.nix` 哈希复检见 §8）；本文不落地 overlay 本体，文中 Nix 代码均为示意草案，**不得直接粘贴启用**。
- 定位：把 [ZINK_ROUTE_2026-12-24.md](../../docs/hardware/ZINK_ROUTE_2026-12-24.md) §2 的 overlay 设计约束细化为可落地的批次与验收契约。路线前提不在本文重复证明：
  - vendor KGSL 内核下无上游原生 GL，GL 唯一路径 Zink→Turnip（[GALLIUM_ID_2026-12-24.md](../../docs/hardware/GALLIUM_ID_2026-12-24.md) §1.3，`源码依据`，绑定 Mesa HEAD `afe44173…`）；
  - 裸 chip-id `0x44030000` 经 fuse-id 通配匹配 825 条目，chip-id 补丁非必需（[TURNIP_ID_2026-12-24.md](../../docs/hardware/TURNIP_ID_2026-12-24.md) §1）；
  - nixpkgs 现成 Mesa 不含 Turnip KGSL 后端，须自建 overlay，且它是桌面闭包唯一必须自建的图形组件（[DESKTOP_PREREQUISITES.md](../../docs/nixos/DESKTOP_PREREQUISITES.md) §1；`理论兼容`推导，未在所 pin nixpkgs 上实测其 Mesa 构建选项）。
- 证据等级：`设计`。onyx 上 Vulkan 枚举、Zink GL、GBM 合成均为零实测；L0 GPU OUT 冻结、G1→G2→G3 门序、探针 NO-GO 均不变。本文不构成构建或上机授权。

## 1. 隔离原则（先于一切构建细节）

1. **不进 `onyx-minimal`**：现 flake 只有 `nixosConfigurations.onyx-minimal`（控制台+SSH+gadget，无桌面）。overlay 不得挂到该配置——L0/L1 非图形面不得因 Mesa 构建失败、cache miss 或选项漂移被阻塞（CD §2 隔离要求）。落地形态二选一，落地批次定版：
   - (a) 新增桌面 host 配置（如 `onyx-desktop`）单独引用 overlay，`onyx-minimal` 保持零图形闭包；
   - (b) overlay 文件存在但仅由桌面模块 opt-in 引用，minimal 不 import。
   倾向 (a)：配置级隔离可由闭包对比直接验收（minimal 闭包不含 mesa 路径），不依赖模块条件求值正确性。
2. **overlay 只改 Mesa 一个包**：不顺带改 libdrm/wayland/llvm 等依赖版本；若所 pin Mesa 版本的依赖在 pin nixpkgs 内不满足，停下登记为 pin 升级决策，不在 overlay 里私自抬依赖——依赖抬升会扩散到整个桌面闭包并使 cache 失效面不可控。
3. **不打包专有物**：overlay 产物只含开源 Mesa。`gen80600_gmu.bin` 等固件按本机取件、只入本机镜像、不分发，与 Mesa 产物分开登记哈希（CD §2、GPU_OFFLINE §6.1 纪律）。
4. **运行时选择不进 derivation**：`MESA_LOADER_DRIVER_OVERRIDE`/`GALLIUM_DRIVER`/`VK_ICD_FILENAMES` 等选择变量归图形会话模块（CD §3），不以 wrapper 形式烘进 Mesa 包——烘进包会使同一产物在诊断面（vulkaninfo/eglinfo 对照、llvmpipe 降级观测）失去可比性，且变量定版依赖 G2 阶梯实测、晚于构建批次。

## 2. 版本 pin 策略

- **首选：用所 pin nixpkgs 自带 Mesa 版本，只改构建选项。** flake 现 pin nixpkgs `b0447f79471269529c92a48bdf402ffc87ed515c`（[flake.nix](../flake.nix) 注释，ls-remote 记录、未求值）。该 pin 内 Mesa 版本未知，落地第一步即查明并登记：版本号、src 哈希、是否含 825 条目（上游引入 commit `955dffdd67`，AY §3.5 记录）、`meson.options` 中 `freedreno-kmds` 是否含 `kgsl` 值。
- **次选：只抬 Mesa src 版本**（overlay 内覆盖 version/src），仅当 pin 版本缺 825 条目或缺 kgsl 选项时立项；抬升幅度取满足条件的最小上游 release，不追主线 HEAD。抬 src 须同批复核：依赖版本下限（llvm/libdrm/wayland-protocols 等以该 Mesa 版本 meson 要求为准）、nixpkgs 既有补丁是否仍适用（补丁失效或重复应用均为构建失败形态，逐个登记去留）。
- **禁止**：为 Mesa 单独引入第二个 nixpkgs input 混用（闭包双份基础库、选项名双轨）；fork Mesa 源码仓作 src（第三方 Gallium-KGSL fork 同理，BP §3.1 须单独审查+DECISION_LOG，不得默认引入）。
- **换 pin 三复跑**（CD §2，缺一不可）：① `scripts/check-turnip-id.py` 以 pin Mesa 源码复跑设备表匹配（`--pin-label` 逐字登记 pin 身份）；② Gallium-KGSL 后端存在性复核（查 pin 版本 `src/freedreno/drm/meson.build` 与目录清单，脚本不覆盖此项）；③ 构建选项名/值集合复核（§3 表）。任一变化使 AY/BP/CD 结论失效的，更新对应文档后再构建，不得跨版本套用。

## 3. 构建选项差集（最小差集原则）

原则：**与 nixpkgs 默认值的差集最小化**。首建只改下表「必须」项，其余保持 pin 默认；裁剪（删其他 Gallium/Vulkan 驱动、关视频编解码等）是独立优化批次，须以闭包大小/构建时长实测对比为据，不与首建同批——首建失败时差集越小、归因越快。

| 项 | 设计意图 | 状态 |
|---|---|---|
| `freedreno-kmds=msm,kgsl` | Turnip 双后端 + Zink/DRI 启用条件；不产生 Gallium KGSL 后端，不得宣称原生 GL（BP §1.3） | 必须；选项名/值集合以 pin 版本 `meson.options` 复核 |
| Gallium 驱动含 `zink` | GL 面唯一入口（CD §1） | 必须；驱动列表形态（逗号串/列表）以 pin 复核 |
| Gallium 保留 `llvmpipe`/swrast | 可观测降级与诊断桌面（CD §1），日志明示回退、禁止静默冒充硬件 PASS | 必须保留；确切驱动名以 pin 复核 |
| Vulkan 驱动含 `freedreno` | Turnip ICD | 必须；ICD JSON 产出路径构建后实测登记 |
| EGL/GBM 平台 | Mutter/KWin GBM 后端前提 | 保持 pin 默认，差集为空则不动；默认不含 GBM 时才立项 |
| 其他 Gallium/Vulkan 驱动 | 首建保持默认 | 裁剪另批，见上 |
| chip-id 补丁 | **不预备**（AY 通配匹配成立） | 仅 L1 枚举证 patch 字节非零时按 §5 立项 |
| 构建类型/优化 | 保持 pin 默认 | 不为「性能」预调；G2 帧率实测后再议 |

- nixpkgs 侧覆盖入口形态（`pkgs.mesa.override { … }` 的参数名集合、抑或只能 `overrideAttrs` 改 mesonFlags）**记忆未验证**，本机无 nix 不得预填。落地批次第一步以求值实测为准：能用 override 参数表达的差集优先用参数（差集显式、可被 `nix derivation show` 审计），参数表达不了的才落 `overrideAttrs` 追加 mesonFlags，并逐项注释为何参数面无此项。
- 示意形态（**草案，不得粘贴**；参数名全部待求值复核）：

```nix
# overlays/mesa-onyx.nix — DRAFT ONLY, option/arg names UNVERIFIED
final: prev: {
  mesa-onyx = prev.mesa.override {
    # galliumDrivers / vulkanDrivers / eglPlatforms: arg names TBD at eval
    # freedreno-kmds=msm,kgsl: expression TBD (arg or mesonFlags)
  };
}
```

- 命名：倾向新属性名 `mesa-onyx` 而非覆盖 `mesa` 本身——覆盖 `mesa` 会使桌面闭包内所有间接依赖（合成器、Qt、浏览器等）静默换包，差集影响面不可见；新名 + 图形栈显式指向（§4）使「谁在用自建 Mesa」可审计。代价是须确认图形栈各组件确实取同一 Mesa 实例，混用两份 Mesa（EGL 一份、Vulkan ICD 一份）是 §6 验收的显式检查项。若求值实测证明显式指向不可行（组件硬编码 `pkgs.mesa`），再退回覆盖 `mesa` 并登记影响面清单。

## 4. 图形栈接线（桌面 host 批次，本文不落地）

- 指向机制候选：NixOS 图形模块的 package 选项（现行名疑为 `hardware.graphics.package`，旧名 `hardware.opengl.package`；**记忆未验证**，以 pin 求值为准）。32 位伴随包（`package32` 类）在 aarch64 上预期不适用，不设置、不预填。
- ICD 发现：优先靠图形模块既有的 Vulkan ICD 搜索路径机制；`VK_ICD_FILENAMES` 显式指向只作会话级选择（CD §3），不写全局环境。构建后实测 ICD JSON 文件名与内容（library_path 指向 overlay 产物），登记进构建记录。
- GBM 后端发现同理：实测 overlay 产物内 GBM backend 链接/路径形态，确认 Mutter GBM 后端加载的是自建 Mesa 而非 cache 版；验收以日志/映射文件实证，不以「配置写了」为据。
- 会话变量作用域最小化（CD §3）：只注入合成器及其子进程；SSH/诊断面与 stage1/L0 完全不设。

## 5. 补丁政策

- **默认零补丁**：首建不带任何本地补丁。AY 结论使 chip-id 补丁非必需；预备补丁分支只会增加 pin 升级时的冲突面。
- **条件立项**：仅当 L1 枚举日志实测 chip_id patch 字节非零（AY §3.1 判定点）时，才立项最小补丁（加裸 id 行或改条目为 patch 通配形态，二选一以当时上游表形态定）。补丁文件独立存放（如 `overlays/patches/`）、逐个登记来源/哈希/上游提交状态；能向上游提交的补丁不长期私藏。
- **禁止**：从 yupei/第三方仓整包搬运 Mesa 补丁集（来源与适用版本不可控）；以补丁形式引入 Gallium-KGSL 后端（等同 fork，BP §3.1 审查门槛）；在 overlay 内改设备表属性组（gen1 参数）冒充渲染修复——属性组正确性由 G2 像素校验判定，改表须先有像素证据并登记 DECISION_LOG。

## 6. 构建与验收契约

构建环境：

- **不在 onyx 本机首建**：Mesa 构建的 CPU/内存/时长在 onyx 上未知，且 L0/L1 阶段设备时间应留给探针与枚举。首建在 aarch64 构建机（原生）或经实测可行的交叉构建路径；交叉构建的 meson cross-file 与代码生成器（host 工具）问题若出现，登记为构建路径决策，不硬凑。构建机身份、nix 版本、nixpkgs rev、overlay 文件哈希、Mesa version/src 哈希、mesonFlags 差集全量登记入构建记录（SBOM 口径）。
- cache miss 是预期：自建 Mesa 不在 binary cache，构建时长与闭包增量实测登记；其余桌面组件应命中 aarch64 cache，命中率异常低时先查 pin/overlay 影响面，不归咎于 cache。

产物验收（构建批次内完成，不依赖上机）：

1. ELF machine 为 aarch64；产物内无专有固件文件、无 `/dev/kgsl` 类设备路径硬编码之外的异常引用（字符串扫描只作登记，不作功能证明）。
2. ICD JSON 存在且 library_path 指向本产物；Turnip 驱动文件（`libvulkan_freedreno.so` 类名以实测为准）在产物内。
3. Zink Gallium 驱动文件在产物内；llvmpipe 保留项同查。
4. 差集审计：`nix derivation show`（或等价）对比 overlay 与 pin 默认 Mesa 的 mesonFlags/依赖差集，逐项与 §3 表对账，多出项须解释或消除。
5. 闭包审计：`onyx-minimal` 闭包不含 mesa 路径（§1 隔离验收）；桌面配置闭包内 Mesa 实例唯一（§3 混用检查）。
6. §2 三复跑记录齐全且绑定本次 pin。

上机验收不在本文重复：按 CD §5 六级阶梯串行执行（枚举→Vulkan 像素→Zink 枚举→Zink 像素→GBM/KMS→持续运行），G2 判据以 DESKTOP_PREREQUISITES 为准。构建 PASS 不升级为渲染证据。

回滚：overlay 为 opt-in，移除引用即回到 cache 版 Mesa（图形栈降级为无 KGSL 后端、桌面回 llvmpipe 诊断形态）；NixOS generation 回滚只回滚系统配置，不涉及 Android 分区/bootloader（既有口径不变）。

## 7. 落地批次（前置条件齐备后执行，本文不执行）

| 批次 | 内容 | 前置 |
|---|---|---|
| M1 求值侦察 | 有 nix 的主机上：生成 flake.lock、查明 pin 内 Mesa 版本/src/选项、override 参数面、图形模块选项名；三复跑①②③ | nix 可用；不改 flake 输入 |
| M2 overlay 本体 | 写 `overlays/mesa-onyx.nix`（§3 差集）+ 桌面 host 配置骨架引用；闭包审计项 5 的静态部分 | M1 记录齐全 |
| M3 首建 | aarch64 构建机出产物，§6 产物验收 1–4、6 全过并登记 | M2；构建机就绪 |
| M4 会话接线 | 图形模块指向 + 会话变量（CD §3 定版机制） | M3；G1 KMS 前置状态明确 |
| M5 上机阶梯 | CD §5 六级，G2 判定 | L1 枚举条件（KGSL/GMU/zap 面就绪）、单独上机授权口径 |

任一批次失败停在该批归因，不跳批用桌面现象反推构建问题（与 CD §5 纪律一致）。

## 8. 边界与未关闭

- 未关闭：pin 内 Mesa 版本与选项面、override 参数名、图形模块选项名、ICD/GBM 产出形态、交叉构建可行性、构建时长/闭包增量——全部待 M1–M3 实测，本文数值与名字均不作已核引用。
- 构建输入未改实证（开工前复检）：`flake.nix` SHA256 前缀 `7d20cbab…`、`hosts/onyx-minimal/configuration.nix` `f4623e9a…`、`modules/onyx-hardware.nix` `fc9ebba5…`；本文仅新增本文件。
- 运行时 chip_id patch 字节、GMU 固件本体、zap 保留区、dmabuf/modifier 与 explicit sync 协商（CD §4/§6）不变，overlay 建成不关闭其中任何一项。
- L0 GPU OUT 冻结、桌面 G1→G2→G3 门序、探针 NO-GO、产物 UNVERIFIED 口径均不变。

## 9. 来源

1. 本项目既有报告：[ZINK_ROUTE_2026-12-24.md](../../docs/hardware/ZINK_ROUTE_2026-12-24.md)（路线定版、overlay 约束、验证阶梯）、[GALLIUM_ID_2026-12-24.md](../../docs/hardware/GALLIUM_ID_2026-12-24.md)（无 Gallium-KGSL 后端）、[TURNIP_ID_2026-12-24.md](../../docs/hardware/TURNIP_ID_2026-12-24.md)（通配匹配、补丁非必需、版本漂移）、[DESKTOP_PREREQUISITES.md](../../docs/nixos/DESKTOP_PREREQUISITES.md)（自建 Mesa 成本定位、G2 判据）、[flake.nix](../flake.nix)（nixpkgs pin、minimal 配置现状）。
2. 方法：设计综合，未取新源码、未求值、未构建、未碰设备/共享看板；文中 Nix 代码与选项名为示意/候选，定版以 M1 求值实测为准。
