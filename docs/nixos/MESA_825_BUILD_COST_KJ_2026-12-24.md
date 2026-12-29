# ONYX Mesa Adreno 825：backport vs 整 pin 升级成本与最小可验证构建（2026-12-24，并行 KJ）

- 范围：主机侧。未碰设备、未改共享看板、未改构建输入
  （`nixos/flake.nix` SHA256 `7d20cbab…c003`、
  `hosts/onyx-minimal/configuration.nix` `f4623e9a…d3ed`、
  `modules/onyx-hardware.nix` `fc9ebba5…2871`，与既有登记一致）；
  未求值 Nix（本机 x86_64、4 CPU、7.8 GiB RAM，无 `nix`/`meson`/`ninja`，
  实测），未构建完整 Mesa。本文新增实质校验：对 Mesa 26.3.3
  稀疏源码实际执行 freedreno 设备表 codegen，并编译、运行
  `freedreno_dev_info.c` 匹配逻辑（§3）。
- 输入：[MESA_PIN_2026-12-24.md](MESA_PIN_2026-12-24.md)（CM：pin
  nixpkgs `b0447f79…` 内 Mesa 26.3.3 默认已含 KGSL/Zink/GBM，
  但设备表无 825，checker FAIL 6/3）、
  [mesa-825-backport.md](../../patches-draft/mesa-825-backport.md)
  （DH：单文件 +28 行回移草案，checker PASS_STATIC_ONLY 9/0）、
  [MESA_OVERLAY_LANDING_2026-12-24.md](MESA_OVERLAY_LANDING_2026-12-24.md)
  （DP：落地批次 M0–M5）、
  [TURNIP_ID_2026-12-24.md](../hardware/TURNIP_ID_2026-12-24.md)
  （AY：fuse-id 通配匹配）、`scripts/check-turnip-id.py`（BH）。
- 证据等级：上游 tag/HEAD 为 2026-12-24 `git ls-remote` 实测；
  codegen/C 运行为本机实测（合成输入、stub 头，见 §3 边界）；
  成本比较为基于差集面的`设计`评估。onyx 上 Vulkan 枚举/渲染
  仍为零实测，L0 GPU OUT 冻结、G1→G2→G3 门序、探针 NO-GO、
  产物 UNVERIFIED 禁刷均不变。本文不替 M0 决策，只把二选一
  的成本与时间面量化到可拍板程度。

## 1. 结论与推荐

**若桌面 G2 准备需要在 2027 年 2 月前推进，选路径 A（825 条目
backport）；路径 B（等含条目 release 后整 pin 升级）在当前
上游状态下没有可执行的时间点。** 理由三条：

1. **B 现在升无可升**：2026-12-24 实测 Mesa tag 枚举最高为
   `mesa-26.3.3`（`42aaf06f…`），无 `mesa-27*` tag；Mesa 主线
   HEAD 仍为 `afe4417302913cefee143a390ae54b4f5198ac8c`，
   与 AY/CM/DH 取件同一基线。825 条目只在主线（27.0 开发线），
   任何现存 release 整 pin 升级都不会带入条目——升 pin 只付
   闭包 churn，不关闭 CM §4① FAIL。
2. **B 的等待期以月计且不可控**：公开排期（二手来源，见 §6）
   显示 26.3.4 计划 2026-12-30（26.3.x 为 bugfix 线，新设备
   条目属 feature，预期不含 825，须以 tag 实测为准）、
   27.0.0-rc1 计划 2027-01-27、正式版在其后数周；再加
   nixpkgs 打包与 binary cache 传播。B 的实际可用点不早于
   2027 年 2 月，且日期不由本项目控制。
3. **A 的差集已被实测压到最小**：一个补丁、零选项改动、
   零依赖抬升（CM §3/DP §1）；KJ §3 进一步实证该补丁在
   真实 codegen 与 C 匹配逻辑下成立，不只是 checker 模拟。
   A 的主要成本是「自建一份 Mesa」的构建时长与 cache miss，
   而非维护面；pin 升到含条目版本后补丁自然删除（DH §5）。

路径 C（overlay 内只抬 Mesa src 到主线快照）**不推荐**：
它同样自建一份 Mesa，却把差集从 +28 行扩散到整个
26.3.3→27.0-devel 的依赖下限（LLVM/libdrm/wayland-protocols
等）、nixpkgs 既有补丁适用性、meson 选项漂移，且 src 为
未发布快照、哈希与归因面都劣于 A。仅当 A 在 G2 像素校验
因属性组等价性残余（DH §4）失败、且失败可归因于条目面
而非 KGSL/GMU 时，才重估 C。

## 2. checker 复核（BH 工具本身）

- 本机实跑 `python3 scripts/check-turnip-id.py --self-test`：
  **10/10 PASS**（含缺 marker fail-closed、缺 825、影子条目、
  patch 通配 WARN、gpu_id-only 路径等负例），checker 确实能失败。
- checker 的覆盖面边界（源码复核）：只解析 `GPUId(...)` 条目、
  检查 `dev_info.c` 三个文本 marker、复刻 `dev_id_compare`
  做全表模拟。它**不**验证：`GPUProps` 覆盖顺序与最终属性值、
  `freedreno_dev_info.py` 模板 codegen 能否执行、生成 C 能否
  编译、字段名与 `fd_dev_info` 结构体是否对齐。DH §6 的
  PASS_STATIC_ONLY 因此只关闭「识别逻辑模拟」面；§3 补上
  codegen + C 编译/运行面后，A 路径的静态验证才完整。
- checker 仍是换 pin 三复跑①的指定工具（DP §8），KJ 不替代它；
  两者判据互补：checker 管「表+匹配逻辑模拟」，KJ 管
  「补丁→生成代码→C 语义」。

## 3. KJ 实测：codegen + C 匹配逻辑执行

方法（全部在 `/tmp`，未入仓）：

1. 稀疏浅取 Mesa `mesa-26.3.3`（HEAD 实测
   `fdf425f62482414d8de33b623f2519819b5cb6a0`，与 CM 登记一致；
   `--depth 1 --filter=blob:none --sparse`，只取
   `src/freedreno/common` + `src/freedreno/registers`，共 5.9 MiB）。
2. 隔离 venv 安装公开依赖 `Mako==1.3.10`、`PyYAML==6.0.2`
   （`MarkupSafe==3.0.4` 传递依赖），版本已登记。
3. 按 `registers/adreno/meson.build` 的 `py-defines` 规则，
   对 13 个 `xml_reg_files` 运行 `gen_header.py` 生成
   `a6xx.py` 等（约 7.4 s；`a6xx.py` 84 KiB，SHA256
   `47218bc1…d3ce`）。
4. 未打补丁生成 `freedreno_devices.h`（107,642 B，SHA256
   `3c1cef13…c278f`，39 个 `__info`）；从 DH 草案抽取 diff
   （1,339 B，SHA256 `4231f677…55f0`，与 DH 登记逐字一致），
   `git apply --check` 通过、应用后 `freedreno_devices.py`
   哈希 `082ea2fe…260e` 与 DH §6 逐字一致；checker 本地模式
   复跑 **PASS_STATIC_ONLY 9/0**；再生成补丁后头文件
   （111,161 B，SHA256 `dbbcf287…e250`，40 个 `__info`）。
5. 生成物断言：825 记录为
   `{ {0, 0xffff44030000}, "Adreno (TM) 825", &__info33 }`；
   `__info33` 字段实测 `chip=8`、`num_ccu=4`、`num_slices=2`、
   `tile_align 64×32`、`num_vsc_pipes=32`、`fibers_per_sp=4096`，
   VPC 六值 `131072/49152/24576`（sysmem）、
   `49152/24576/24576`（gmem）。与 26.3.3 `a8xx_gen1` 内嵌值
   对照，内联 `GPUProps` 覆盖确实生效：
   `sysmem_vpc_pos 65536→49152`、`sysmem_vpc_bv_pos 32768→24576`、
   `gmem_vpc_bv_pos 32768→24576`（其余三值本就相同）。
   未打补丁生成物中无 825（负对照成立）。
6. C 编译与运行：以最小 stub 头（`util/u_debug.h`、
   `util/log.h`、`util/macros.h`，仅声明生成物引用的
   `debug_get_option`/`debug_parse_*`/`mesa_loge`/`ARRAY_SIZE`）
   编译上游原样 `freedreno_dev_info.c` + 补丁后生成头：
   - x86_64 主机链接运行：裸 id `0x44030000` 与 msm 形式
     `0xffff44030000` 命中同一 `__info33`，patch 字节探针
     `0x44030001` 返回 NULL，`fd_dev_name` 为
     `Adreno (TM) 825`，字段断言全过，exit 0。
   - aarch64 交叉编译（`aarch64-linux-gnu-gcc` 13.3.0，
     `-D_GNU_SOURCE -include string.h` 与 Mesa 构建环境等价）：
     目标文件 ELF aarch64、44,032 B，编译约 0.7 s。

边界：stub 头替代了 Mesa `util/` 真实头，`debug_parse_*`
为恒等实现——本实测证明的是设备表数据、codegen 模板、
`dev_id_compare` 语义与结构体字段对齐，**不**证明完整
Mesa 构建、Turnip ICD 加载、KGSL 枚举或渲染。DH §4
等价性残余（主线属性组 quirk 未回移）不变，仍以 G2
像素校验判定。生成物与 venv 均在 `/tmp`，未入研究包。

## 4. 成本对照（A backport / B 整 pin / C 抬 src）

| 面 | A：825 backport | B：等 release 整 pin | C：只抬 Mesa src 快照 |
|---|---|---|---|
| 差集 | 1 补丁 +28 行，零选项、零依赖（CM/DP 实测） | 全闭包：nixpkgs rev、stateVersion、选项名、cache 命中全复核 | Mesa 全版本差：依赖下限、既有补丁、meson 选项 |
| 现在可执行 | 是（M0 决策后 M1–M3） | 否：无含 825 的 release（§1 实测） | 是，但 src 未发布 |
| 时间 | 构建机就绪后以天计（主要等 aarch64 构建） | 不早于 2027-02（排期二手，见 §6） | 以天计，但归因/返工面大 |
| 重建面 | 隔离形态下仅 `mesa-onyx` 一包 + 桌面 host 消费者；`onyx-minimal` 零影响（DP §5/§7 闭包审计） | 全部包；参照 nixpkgs Mesa 版本 bump 的 rebuild 标签量级为 101–500 包（§6，量级参照非闭包实测），整 pin 只会更大 | `mesa-onyx` 一包，但构建失败概率与依赖抬升面最高 |
| 构建时长 | 一份默认驱动面 Mesa（Gallium 23 项、Vulkan 12+ 项，CM §3）cache miss 全量构建；时长待 M3 实测，本机 4 核/7.8 GiB 不作首建机（CI §6） | cache 命中预期高，但须先等 release+打包 | 同 A 量级，外加依赖不满足时的连锁抬升 |
| 维护 | 补丁独立登记、删除条件明确（DH §5）；每次换 pin 重跑 checker | 零本地补丁；换 pin 三复跑 | 快照哈希追踪、补丁重放、选项漂移，维护最重 |
| 证据 | checker 9/0 + KJ codegen/C 实测；等价性残余以 G2 判定 | 主线条目原样，等价性残余最小 | 主线条目原样，但整包未发布状态引入新未知 |
| 回滚 | 移除桌面 host 引用即回 cache 版（DP §7） | pin 回退牵动全闭包 | 移除 overlay 同 A |

要点：A 与 C 的构建时长同量级（都是一份 Mesa），差别在
差集与归因；B 的成本不在构建而在等待与全闭包复核。
因此「省构建」不是选 B 的理由——B 省的是本地补丁，
付的是时间与全闭包 churn，且当前根本无可升目标。

## 5. 最小可验证构建计划（选 A 时，更新 DP §6 的执行细节）

分四级，每级有独立判据，前级不过不进后级：

- **L-codegen（KJ 已完成，可复跑）**：§3 方法固化为构建前
  门禁脚本形态——稀疏取 pin Mesa 源码 → 抽取/物化补丁 →
  checker 本地模式 PASS → codegen 生成头并断言 825 记录与
  VPC 六值 → `freedreno_dev_info.c` 主机运行三探针
  （裸/msm/patch）。成本约 1 分钟量级（取件+venv+codegen
  实测合计 <2 min），无 nix 依赖，可在任何主机复跑。
  物化批次须对实际落盘补丁字节重跑并登记哈希（DH §5）。
- **L-eval（待 nix 主机，DP M1）**：生成 `flake.lock`；
  求值 `mesa-onyx` 与 pin 默认 Mesa 的 derivation 差集，
  判据为「恰一个补丁、mesonFlags 逐字一致」；
  `onyx-minimal` 闭包不含 mesa 路径。命令形态以 M1 实测
  为准（`nix derivation show` 对照、闭包查询），本文不预填
  未验证的 attr 路径。
- **L-build-proof（可选，省时证明构建）**：在 L-eval 通过后、
  全量首建前，可用 override 参数裁剪驱动面做一次证明构建
  （Gallium 只留 `zink,llvmpipe,freedreno`、Vulkan 只留
  `freedreno,swrast`；参数名为 CM §3 已核的
  `galliumDrivers`/`vulkanDrivers`，`freedreno-kmds` 非参数、
  保持默认超集）。目的只是以更短时长证明补丁在真实
  meson/ninja 构建中通过 codegen 与链接；**证明构建产物
  不得冒充最终包**，最终包仍须默认驱动面全量构建并过
  DP §7 验收 1–6。若构建机资源充足，可跳过本级直接全量。
- **L-build-full（DP M3）**：aarch64 原生优先（交叉须实测
  登记）；登记构建机/nix 版本/补丁哈希/mesonFlags 全量/
  时长/闭包增量/cache 命中；产物验收按 DP §7。
  本机（x86_64、4 核、7.8 GiB、无 nix）不作首建机；
  Mesa 默认驱动面全量构建的时长与内存峰值不在本文预估，
  以 M3 实测登记为准，不引二手数字。

上机阶梯（DP M5/CD §5 六级）不变：第 1 级 Vulkan 枚举
失败先排除补丁未生效（以 L-codegen 记录与产物内
`__info` 对照），再归因 KGSL/GMU。

## 6. 来源

1. 本项目既有报告与工具：[MESA_PIN_2026-12-24.md](MESA_PIN_2026-12-24.md)
   （CM pin 身份、差集为空、FAIL 记录、路径 A/B 适配面）、
   [mesa-825-backport.md](../../patches-draft/mesa-825-backport.md)
   （DH 补丁草案与等价性残余）、
   [MESA_OVERLAY_LANDING_2026-12-24.md](MESA_OVERLAY_LANDING_2026-12-24.md)
   （DP 落地批次与验收契约）、
   [TURNIP_ID_2026-12-24.md](../hardware/TURNIP_ID_2026-12-24.md)
   （AY 通配匹配）、`scripts/check-turnip-id.py`（BH，KJ 自测 10/10）。
2. Mesa 上游公开源码（2026-12-24 实测）：`git ls-remote`
   tag 枚举（最高 `mesa-26.3.3`）与 HEAD
   `afe4417302913cefee143a390ae54b4f5198ac8c`；
   `mesa-26.3.3` 稀疏浅取（`fdf425f6…`）的
   `src/freedreno/common`、`src/freedreno/registers`，
   KJ §3 codegen/C 实测基于此。
3. 二手排期与量级参照（不作事实承诺，决策时以 tag/pin
   实测复核）：Mesa 26.3.4 计划 2026-12-30、27.0.0-rc1
   计划 2027-01-27，见
   https://www.gamingonlinux.com/2026/12/mesa-26-3-3-linux-graphics-drivers-out-now-as-possibly-the-largest-mesa-stable-release-ever/
   的排期表；nixpkgs Mesa bump rebuild 量级标签
   `10.rebuild-linux: 101-500` 见
   https://github.com/NixOS/nixpkgs/pull/605889 。
4. 方法：源码文本核对 + checker 自测 + 真实 codegen 执行 +
   C 编译/运行（stub 头边界见 §3）；未求值 Nix、未构建
   完整 Mesa、未碰设备/共享看板/构建输入。
