# ONYX Mesa Gallium GL dev_id 核对（2026-12-24，并行 BP）

- 范围：主机侧只读。未碰设备、未刷写、未改共享看板；只读本项目既有报告与 Mesa 上游公开源码（GitLab raw，2026-12-24 取件，绑定与并行 AY 相同的 Mesa 主线 HEAD `afe4417302913cefee143a390ae54b4f5198ac8c`，便于与 Turnip 结论同版本对照）。
- 问题：并行 AY（`TURNIP_ID_2026-12-24.md` §3.4）遗留低优先残余——Gallium/Freedreno GL 路径的 `fd_pipe_dev_id` 构造未核对：dev_id 若有变换，裸 chip-id `0x44030000` 在 GL 路径的匹配结论不能直接沿用 Turnip 的通配结论。本文补齐该构造链。
- 证据等级：`源码依据`（Mesa 主线源码文本 + 本地逻辑模拟）；**不是** onyx 上机验证，Gallium 能否在 onyx 枚举/渲染仍为零实测。L0 GPU OUT 冻结不变。

## 1. 结论

1. **dev_id 构造无变换**（`源码依据`）：Gallium 路径的 `struct fd_dev_id { uint32_t gpu_id; uint64_t chip_id; }` 由 `freedreno_pipe.c` 的 `fd_pipe_new2` 原样填入后端 `FD_GPU_ID` / `FD_CHIP_ID` 两个 param 值，无 `0xffff` 前缀拼接、无截断、无派生改写。随后 `fd_dev_is_supported(&pipe->dev_id)` 立即以同一 `dev_id_compare`（含 `WILDCARD_FUSE_ID` 通配）判定支持与否；`freedreno_screen.c` 只通过 `fd_pipe_dev_id(screen->pipe)` 取指针复用，不重构。
2. **因此 AY 的通配匹配结论对 Gallium 同样成立**：无论后端报告 msm 形式 `0xffff44030000` 还是 KGSL 裸 id `0x44030000`，且无论 `gpu_id` 为 0、825 还是派生值 6830，均命中 825 条目（条目 `gpu_id=0` 使比较恒走 chip_id 路径，见 §2.4 模拟）。patch 字节非零（如 `0x44030001`）仍不命中，与 AY §3.1 残余一致。
3. **但上游 Gallium 在该 HEAD 没有 KGSL 后端**（`源码依据`，本文新发现）：`src/freedreno/drm/meson.build` 只编 msm（无条件）与 virtio（`freedreno_kmds.contains('virtio')` 时）两套后端文件；`src/freedreno/drm/kgsl/` 目录在该 HEAD 不存在（raw 取件 404）。`freedreno_device.c` 中残留的 `#if HAVE_FREEDRENO_KGSL` / `kgsl_device_new(fd)` 分支在所取构建文件中无定义点、无实现文件，属死代码形态。`freedreno-kmds` 选项含 `kgsl` 选项值（`meson.options` 第 209–215 行，描述为 “gallium and vulkan driver”），但其实际作用在该 HEAD 是 Turnip KGSL 后端与 DRI/Zink 启用条件（顶层 `meson.build` 第 386、452 行），不产生 Gallium KGSL 后端。
   - 推论：onyx 在 vendor KGSL 内核上**没有上游原生 GL 路径**；GL 只能走 Zink→Turnip（与既有桌面路线一致），或依赖第三方 fork 的 Gallium-KGSL 后端（如 lfdevs/mesa-for-android-container 一类，`已验证（第三方）` 仅指其存在与自述，非本项目采用决定）。原生 Gallium GL 仅在主线 msm DRM 内核成立——而主线缺 SM8735 平台层（既有结论），故不构成近期路线。
4. AY §3.4 残余据此关闭：不是「构造待核」，而是「构造已核、无变换；上游 Gallium-KGSL 后端不存在，GL 路线维持 Zink」。

## 2. 核对过程（2026-12-24 实测）

取件：Mesa 主线 HEAD `afe4417302913cefee143a390ae54b4f5198ac8c`（与 AY 同一 HEAD）；SHA256 为取件时字节哈希（前 16 位）：

| 文件 | 大小 | SHA256（前 16） |
|---|---|---|
| `src/gallium/drivers/freedreno/freedreno_screen.c` | 41,669 B | `fbea025e6a2a8982…` |
| `src/freedreno/drm/freedreno_pipe.c` | 7,138 B | `48f824c73009882b…` |
| `src/freedreno/drm/freedreno_drmif.h` | 10,760 B | `bd1a8aa8cb174ab6…` |
| `src/freedreno/drm/freedreno_device.c` | 9,382 B | `91ccdc45a5b5ebd9…` |
| `src/freedreno/drm/msm/msm_pipe.c` | 7,101 B | `6c5f49a42d681777…` |
| `src/freedreno/drm/virtio/virtio_pipe.c` | 7,767 B | `535806b0fd149fc7…` |
| `src/freedreno/drm/meson.build` | 1,961 B | `b40bf7896479895a…` |
| `src/freedreno/common/freedreno_dev_info.h` | 28,650 B | `04d370ac844495fc…` |
| `src/freedreno/common/freedreno_dev_info.c` | 3,474 B | `af29b167ff0cc48e…`（与 AY 记录一致） |
| `meson.options` | 23,047 B | `362e3a2023f2a4d7…` |
| `meson.build`（顶层） | 101,608 B | `ba42a40bfee2fe6f…` |
| `src/freedreno/drm/kgsl/kgsl_pipe.c` 等 | — | 404，不存在 |

### 2.1 dev_id 构造（freedreno_pipe.c `fd_pipe_new2`，第 42–56 行）

```c
fd_pipe_get_param(pipe, FD_GPU_ID, &val);
pipe->dev_id.gpu_id = val;
fd_pipe_get_param(pipe, FD_CHIP_ID, &val);
pipe->dev_id.chip_id = val;
if (!fd_dev_is_supported(&pipe->dev_id)) { ... goto fail; }
pipe->gen = fd_dev_gen(&pipe->dev_id);
```

- 两 param 原样赋值，无任何位变换；`fd_pipe_dev_id()`（第 172–175 行）仅返回 `&pipe->dev_id`。
- `fd_dev_is_supported`（`freedreno_dev_info.h` 第 738–742 行）= `fd_dev_info_raw(id) != NULL`，即 AY §2.2 的同一 `dev_id_compare` 全表扫描；不支持则 pipe 创建直接失败并打印 gpu/chip id——这也是 L1 枚举时可观测的判定点。
- 注意：两处 `fd_pipe_get_param` 返回值未检查，`val` 若后端失败可能为未初始化/残留值；属上游健壮性问题，不改变「无变换」结论，但意味着后端必须正确实现两 param（msm/virtio 均实现，见 §2.3）。

### 2.2 Gallium screen 侧（freedreno_screen.c 第 1052–1072 行）

- `screen->dev_id = fd_pipe_dev_id(screen->pipe);` 直接复用 pipe 的 dev_id；`fd_dev_check_gmem_size` 仅 warning（同 AY §2.3）。
- `screen->gpu_id` / `screen->chip_id` 另行经 `FD_GPU_ID` / `FD_CHIP_ID` 取值，仅供日志与 caps；`FD_CHIP_ID` 失败时按 gpu_id 三段合成 chip_id 的 fallback（第 1064–1070 行）只写 `screen->chip_id`，**不回写 dev_id**，不影响设备匹配。
- gen 分发含 `case 8:`（第 1158–1159 行与 case 7 同分支），即 Gallium 驱动层有 a8xx 入口；这只证明代码路径存在，不证明 825 在 Gallium 下渲染正确（同 AY §3.3 的 gen 属性组残余）。

### 2.3 后端 param 来源

- **msm**（`msm_pipe.c` 第 244–246 行）：`gpu_id = MSM_PARAM_GPU_ID`、`chip_id = MSM_PARAM_CHIP_ID` 内核 param 原样缓存，`FD_GPU_ID`/`FD_CHIP_ID` 原样返回（第 48–58 行）。主线 msm 内核对 a8xx 报告的 chip_id 形态（预期 `0xffff…` fuse 通配形式）属内核侧，本文未取内核源码核对，登记为未知；但 §2.4 证明两种形态都命中，形态不构成阻挡。
- **virtio**（`virtio_pipe.c` 第 261–264 行）：`gpu_id`/`chip_id` 取自 vdrm caps `caps.u.msm.*`，原样返回。与 onyx 无关，仅为构造链完整性记录。
- **kgsl**：无后端（§1.3）。历史 libdrm_freedreno 的 `kgsl_pipe.c`（`FD_CHIP_ID = devinfo.chip_id` 原样返回）是旧架构，不在当前 Mesa 树内，不得引用为现行 Gallium 路径依据。

### 2.4 输入组合模拟（本地脚本实跑）

复刻 `dev_id_compare`，对 825 条目（`gpu_id=0, chip_id=0xffff44030000`）：

| 输入（gpu_id, chip_id） | 场景 | 命中 |
|---|---|---|
| (0, `0xffff44030000`) | msm 形式 | ✅ |
| (825, `0xffff44030000`) | msm 且 gpu_id 非零 | ✅（条目 gpu_id=0，恒走 chip 路径） |
| (6830, `0x44030000`) | KGSL 裸 id + 派生 gpu_id（fork 后端假设） | ✅（通配分支） |
| (0, `0x44030000`) | 裸 id 无 gpu_id | ✅（通配分支） |
| (0, `0x44030001`) | patch 字节非零 | ❌（AY §3.1 残余不变） |

全表首命中/唯一性已由 AY §2.4 与 `scripts/check-turnip-id.py`（并行 BH）覆盖，本文不重复；Gallium 与 Turnip 共用同一设备表与比较函数，无第二套表。

## 3. 边界与残余风险

1. **原生 GL 路线不存在（KGSL 内核下）**：这是本文对桌面路线的主要增量信息。Zink+Turnip 是上游唯一 GL 路径；若未来评估第三方 Gallium-KGSL fork，须单独做来源/维护/安全审查，不得默认引入（与「优先公开免费资源、记录来源哈希」约束一致）。fork 的 dev_id 构造不在本文核对范围，其裸 id 命中仅在「原样传 chip_id」假设下成立（§2.4 第三行）。
2. **版本漂移**：结论绑定 HEAD `afe44173…`。Gallium-KGSL 后端若在后续 Mesa 版本合入上游，§1.3 失效，须以所 pin 版本的 `src/freedreno/drm/meson.build` 与目录清单复核；`check-turnip-id.py` 的 pin 复跑只覆盖设备表/比较函数，不覆盖后端存在性。
3. **运行时 chip_id 低字节**：与 AY §3.1 相同，onyx 本机未测；Gallium 路径下该风险实际由 Zink/Turnip 枚举日志承担，判定点不变。
4. **匹配 ≠ 渲染**：a8xx Gallium 入口存在不证明 825 属性组（a8xx_gen1）在 GL 下正确；GMU 固件、zap、GBM/10 bpc 等缺口不变（GPU_OFFLINE §6）。桌面 G2 门判据仍以 Turnip+Zink 像素校验为准。
5. `HAVE_FREEDRENO_KGSL` 死分支：本文仅核对所取文件内无定义点；若构建系统在未取文件中定义该宏且引用不存在的 `kgsl_device_new`，将是链接错误而非可用后端，不影响结论方向，但「死代码」定性以所取文件为限。

## 4. 对既有结论的修正建议（本文不改历史文档）

- `TURNIP_ID_2026-12-24.md` §3.4：可关闭，改为「Gallium dev_id 构造已核（BP）：原样传 param、共用通配匹配；上游 Gallium 无 KGSL 后端，GL 维持 Zink 路线」。
- 桌面/驱动文档中若有「Gallium 原生 GL 作为 KGSL 下备选」的表述，应降级为「上游不存在，仅第三方 fork 或主线 msm 内核下成立」。
- 自建 Mesa overlay 的构建选项理由不变（`-Dfreedreno-kmds=msm,kgsl` 服务于 Turnip 与 Zink/DRI 启用），但不得据此宣称 Gallium 获得 KGSL 后端。

## 5. 来源

1. Mesa 上游源码（2026-12-24 GitLab raw 取件，HEAD `afe4417302913cefee143a390ae54b4f5198ac8c`）：§2 表列文件；`src/freedreno/drm/kgsl/` 路径 404 为不存在证据（取件记录）。
2. 本项目既有报告：`docs/hardware/TURNIP_ID_2026-12-24.md`（通配匹配、825 条目、§3.4 残余来源）、`docs/hardware/GPU_OFFLINE_2026-12-24.md`（chipid 样本实证、GMU/zap 缺口）。
3. 方法：源码文本核对 + `dev_id_compare` 输入组合模拟（§2.4）；未构建 Mesa、未运行任何 GPU 代码、未碰设备、未改共享看板。
