# Mesa Adreno 825 条目回移补丁草案（2026-12-24，并行 DH）

> 状态：**草案，未应用、未构建、未求值 Nix**。本线主机侧只读
> 公开 Mesa 源码，在 `/tmp` 副本上试打并复跑 checker；未改任何
> 构建输入（`nixos/flake.nix` SHA256 前缀 `7d20cbab…` 复检不变）、
> 未碰设备、未改共享看板/历史文档。落实
> [MESA_PIN_2026-12-24.md](../docs/nixos/MESA_PIN_2026-12-24.md)
> （并行 CM）§5 路径 A 的预登记：把 Mesa 主线 Adreno 825 设备
> 条目回移到 flake 所 pin nixpkgs 内的 Mesa 26.3.3。路径 A/B
> 二选一仍为决策项，本文不替决策；选 A 立项须先在
> DECISION_LOG 明示（见 §5）。L0 GPU OUT 冻结、桌面
> G1→G2→G3 门序、探针 NO-GO、产物 UNVERIFIED 口径不变。

## 1. 目标与非目标

- 目标：pin Mesa 26.3.3 的 `freedreno_devices.py` 增加一条
  `0xffff44030000`「Adreno (TM) 825」`add_gpus` 块，使 KGSL
  裸 id `0x44030000` 经既有 fuse-id 通配逻辑命中 825 条目
  （通配机制见 [TURNIP_ID_2026-12-24.md](../docs/hardware/TURNIP_ID_2026-12-24.md)
  §1–§2，26.3.3 的 `dev_id_compare` 同构，CM §4① 实测）。
  这是 CM §4① FAIL（6 PASS / 3 FAIL，设备表 86 条无 825）
  的最小关闭面。
- 非目标：不改构建选项（pin 默认已含
  `freedreno-kmds=msm,kgsl,virtio,wsl`、Gallium zink/llvmpipe、
  Vulkan freedreno、GBM，CM §3，差集为空）；不回移主线
  属性组的新字段/quirk（见 §4 残余）；不加裸 id 行（通配已
  覆盖，加裸行是冗余形态，AY §2.4）；不处理 patch 字节
  非零情形（AY §3.1，L1 枚举实测后再议）；不引入
  Gallium-KGSL 后端（上游不存在，BP/CD 结论不变）。

## 2. 基线（本机实测，2026-12-24）

取件：Mesa 上游公开源码 raw 只读取得，与 CM 登记哈希逐字
一致，证明取件字节与 CM 侦察同一基线：

| 文件 | 大小 | SHA256 |
|---|---|---|
| `mesa-26.3.3` `src/freedreno/common/freedreno_devices.py` | 62,934 B | `ded6258a8360e00b377ede095c5f914604184d1a6f2623f8be9646e50fb4d66a` |
| `mesa-26.3.3` `src/freedreno/common/freedreno_dev_info.c` | 2,865 B | `c26ac1937306ac15d5537ca8e3cfed1517cd644783ce88f7afbc75352175e6f7` |
| `mesa-26.3.3` `src/freedreno/common/freedreno_dev_info.py` | 10,762 B | `1807bb8ca87b4be56e19cfd795b032fc8179fb873c7247aa8bfc302fab352fc0` |
| 主线 `afe4417302913cefee143a390ae54b4f5198ac8c` `freedreno_devices.py` | 65,320 B | `eaac976ca1aa33b891d837592ccc98247cf1cf1bbd1ef44f6cf6ad625038373a` |

- pin 身份：nixpkgs `b0447f79471269529c92a48bdf402ffc87ed515c`
  内 Mesa 26.3.3（tag commit `fdf425f6…`），CM §2。
- 主线 825 块位置：`freedreno_devices.py:1571-1589`，属性组
  `[a7xx_base, a7xx_gen3, a8xx_base, a8xx_gen1, a8xx_vpc_cache_med]`、
  `gmem_size=2432*1024`、`num_ccu=4`、`num_slices=2`、
  `tile_align 64×32`、`fibers_per_sp=64*2*32`（AY §2.1）。
- 26.3.3 字段面（文本实测）：无 `a8xx_vpc_cache_*` 属性组、
  `A6xxGPUInfo.__init__`（`freedreno_dev_info.py:162-168`）
  无 `gmem_size` 参数——主线块不能整段复制，须按 §3 适配。
  26.3.3 的 `a8xx_gen1`（`:1482-1500`）内嵌 VPC 尺寸
  （sysmem 131072/65536/32768、gmem 49152/24576/32768）；
  `GPUProps.apply_props` 按模板列表顺序逐项 `setattr`
  （`freedreno_dev_info.py:215-225`），后项覆盖前项，故
  内联 `GPUProps` 放在 `a8xx_gen1` 之后即可覆盖为 med 值。
- 插入点：810 块之后、830 块之前（与主线表序一致）；
  26.3.3 原文 `:1546` 为 810 块收尾 `))`，`:1548` 起
  830 块。

## 3. 补丁草案（unified diff，未应用）

单文件、纯插入（+28 行，零删除、零改行）。适配三处，
逐项登记：

1. `a8xx_vpc_cache_med` 内联为六个 VPC 尺寸值
   （sysmem 128K/48K/24K、gmem 48K/24K/24K，主线
   `a8xx_vpc_cache_med` 文本实测），注释明示来源与覆盖
   关系；其中 sysmem/gmem attr 两值与 26.3.3 `a8xx_gen1`
   内嵌值相同，仍显式写出以便审计对照主线 med 全集。
2. `gmem_size=2432*1024` 省略：26.3.3 无此字段，GMEM
   尺寸由内核报告路径承担，`fd_dev_check_gmem_size`
   不符仅 warning（AY §2.3、CM §5）。不得为塞此字段
   改 `freedreno_dev_info.py`——那会扩散到全部条目的
   代码生成面，超出最小差集。
3. `fibers_per_sp` 写 26.3.3 本地惯用式 `128 * 2 * 16`
   （810/830/829 块同式），与主线 `64 * 2 * 32` 同为
   4096，值等价、表达式随本地风格。

其余字段（`num_ccu/num_slices/tile_align/tile_max/
num_vsc_pipes/cs_shared_mem_size/wave_granularity/
raw_magic_regs`）两版本同名同值，逐字沿用主线块。

```diff
--- a/src/freedreno/common/freedreno_devices.py
+++ b/src/freedreno/common/freedreno_devices.py
@@ -1544,6 +1544,34 @@
         fibers_per_sp = 128 * 2 * 16,
         raw_magic_regs = a8xx_base_raw_magic_regs,
     ))
+
+add_gpus([
+        GPUId(chip_id=0xffff44030000, name="Adreno (TM) 825"),
+    ], A6xxGPUInfo(
+        CHIP.A8XX,
+        [a7xx_base, a7xx_gen3, a8xx_base, a8xx_gen1, GPUProps(
+            # a8xx_vpc_cache_med from Mesa mainline, inlined:
+            # 26.3.3 has no a8xx_vpc_cache_* groups.  These
+            # override the larger VPC sizes in a8xx_gen1.
+            sysmem_vpc_attr_buf_size = 128 * 1024,
+            sysmem_vpc_pos_buf_size = 48 * 1024,
+            sysmem_vpc_bv_pos_buf_size = 24 * 1024,
+            gmem_vpc_attr_buf_size = 48 * 1024,
+            gmem_vpc_pos_buf_size = 24 * 1024,
+            gmem_vpc_bv_pos_buf_size = 24 * 1024,
+        )],
+        num_ccu = 4,
+        num_slices = 2,
+        tile_align_w = 64,
+        tile_align_h = 32,
+        tile_max_w = 16384,
+        tile_max_h = 16384,
+        num_vsc_pipes = 32,
+        cs_shared_mem_size = 32 * 1024,
+        wave_granularity = 2,
+        fibers_per_sp = 128 * 2 * 16,
+        raw_magic_regs = a8xx_base_raw_magic_regs,
+    ))
 
 add_gpus([
         GPUId(chip_id=0xffff44050000, name="Adreno (TM) 830"),
```

物化形态（落地批次执行，本文不执行）：补丁独立存放
（如 `nixos/overlays/patches/mesa-825-backport.patch`），
overlay 以 `overrideAttrs` 追加到 pin Mesa 的 `patches`
（示意，未求值，参数面以 M1 求值实测为准，CI 草案 §3）：

```nix
# DRAFT ONLY, not evaluated
mesa-onyx = prev.mesa.overrideAttrs (old: {
  patches = (old.patches or [ ]) ++ [ ./patches/mesa-825-backport.patch ];
});
```

驱动列表差集为空，不动 mesonFlags；overlay 隔离原则
（不进 `onyx-minimal`、只改 Mesa 一个包）按
[mesa-onyx-draft.md](../nixos/overlays/mesa-onyx-draft.md)
§1 不变。

## 4. 等价性残余（`未知`，不得宣称与主线等价）

本补丁只复刻「条目存在 + VPC med 尺寸 + 几何参数」面。
主线相对 26.3.3 的属性组演进**未**回移（文本 diff 实测）：

- `a8xx_gen1`：主线新增 `QCTDD10982019 = True`
  （double_pvtmem_size）；26.3.3 无此 quirk 名，强行
  写入会进代码生成面，未经构建验证不得加。
- `a8xx_base`：主线新增 `has_fs_wave_pair_mode`、
  `QCTDD10497382 = False`，移除 `has_rt_workaround`；
  26.3.3 保留旧形态。
- `a7xx_base`/`a7xx_gen3`：主线新增 `has_bv`、
  `has_resbase`、`has_fsr_attachment_tile_mode`、
  `has_subpass_fence`、`has_mad32_bf16`、
  `max_desc_prefetches_*` 等，`has_generic_clear`/
  `has_rt_workaround` 位置与形态亦变；全部未回移。

即回移条目在 26.3.3 代码基上运行，其渲染正确性与
主线条目**不等价证明**，仍以桌面 G2 像素校验判定
（AY §3.3、CM §5）。补丁建成/checker PASS 均不升级
证据等级。运行时 chip_id patch 字节、GMU 固件
`gen80600_gmu.bin` 本体、zap 保留区、dmabuf/modifier
与 explicit sync 等缺口不变（CM §7）。

## 5. 立项与删除条件

- **立项门**：路径 A 触发理由是「pin 版本缺条目」，与
  CI 草案 §5「默认零补丁、仅 patch 字节非零时立项」
  的既有条款不同。选 A 须 DECISION_LOG 明示理由变更
  后才物化补丁文件并进构建批次，不得借用 patch 字节
  条款（CM §5）。选 B（等含条目 release 整 pin 升级）
  则本文仅作归因基线存档，不物化。
- **构建批次验收**（选 A 时）：① 以补丁后源码复跑
  `scripts/check-turnip-id.py --devices-py/--dev-info-c`
  本地模式 PASS（§6 为草案期预演，构建期须对实际
  物化字节重跑并登记哈希）；② CI 草案 §6 产物验收
  1–6；③ 阶梯第 1 级（Vulkan 枚举）失败时先排除
  本补丁未生效，再归因 KGSL/GMU（CM §4①）。
- **删除条件**：pin 升级到含 825 条目的 Mesa 版本后
  补丁自然删除，删除同批重跑三复跑（CM §5 路径 B
  方法）；补丁与新 pin 冲突（context 不匹配）即为
  删除信号，不得强行 rebase 私藏。

## 6. 草案期实跑（/tmp 副本，2026-12-24）

- 未打补丁 26.3.3 原文复跑 checker：**FAIL
  （6 PASS / 3 FAIL，EXIT=1）**，与 CM §4① 逐项一致
  （86 条、无 825、裸 id/msm 形式零命中）。
- §3 diff 对 26.3.3 原文 `git apply --check` 通过，
  应用后与手工构造的补丁后副本 `cmp` 逐字节一致；
  补丁后文件 63,949 B，SHA256
  `082ea2fe1eacacacdfe55e97b2e8f5c1461e13e7dc776da07d232792ac97260e`；
  diff 本体 1,339 B，SHA256
  `4231f677b5536137d92ce817158cbabe2bfc21404edeed2fb3d4912809a455f0`
  （物化时以实际落盘字节重新登记，本文哈希只绑定
  草案文本）。
- 补丁后副本 `py_compile` 通过；checker 本地模式
  （`--devices-py` 补丁后副本 + `--dev-info-c`
  26.3.3 原文）**PASS_STATIC_ONLY（9 PASS / 0 FAIL，
  EXIT=0）**：87 条、825 在第 1549 行、裸 id 与 msm
  形式首个且唯一命中 825、patch 字节探针不命中
  （残余口径不变）、829 sanity 不受影响。
- 边界：以上为源码文本 + 逻辑模拟，未构建 Mesa、
  未运行代码生成（`freedreno_dev_info.py` 的 mako
  生成面未实跑）、未求值 Nix、未上机。PASS_STATIC_ONLY
  只证明设备识别逻辑面关闭，不证明枚举/渲染可用。

## 7. 来源

1. Mesa 上游公开源码（2026-12-24 raw 只读取件，哈希
   见 §2）：`mesa-26.3.3` 的 `freedreno_devices.py` /
   `freedreno_dev_info.c` / `freedreno_dev_info.py`；
   主线 `afe44173…` 的 `freedreno_devices.py`（825 块、
   `a8xx_vpc_cache_med`、属性组 diff 对照）。
2. 本项目既有报告与工具：
   [MESA_PIN_2026-12-24.md](../docs/nixos/MESA_PIN_2026-12-24.md)
   （CM pin 身份、FAIL 记录、路径 A 适配面）、
   [TURNIP_ID_2026-12-24.md](../docs/hardware/TURNIP_ID_2026-12-24.md)
   （AY 通配匹配与残余）、
   [mesa-onyx-draft.md](../nixos/overlays/mesa-onyx-draft.md)
   （CI overlay 隔离/补丁政策/验收契约）、
   `scripts/check-turnip-id.py`（BH，本文实跑见 §6）。
3. 方法：源码文本核对 + /tmp 副本试打 + checker 逻辑
   模拟；未改构建输入、未碰设备/共享看板。
