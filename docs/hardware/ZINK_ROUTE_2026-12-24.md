# ONYX Zink→Turnip GL 路线设计（2026-12-24，并行 CD）

- 范围：主机侧设计 only。未碰设备、未构建 Mesa、未改 NixOS 草案与共享看板；本文只把已核对的源码结论落成可执行的构建/验证设计，不落地任何配置。
- 前提结论（本文不重复证明，只引用）：
  - 上游 Gallium 在所核 Mesa HEAD `afe44173…` **没有 KGSL 后端**，vendor KGSL 内核下无上游原生 GL 路径，GL 只能走 Zink→Turnip（[GALLIUM_ID_2026-12-24.md](GALLIUM_ID_2026-12-24.md) §1.3，`源码依据`）。
  - Turnip 裸 chip-id `0x44030000` 经 fuse-id 通配匹配主线 825 条目，yupei 一行补丁非必需（[TURNIP_ID_2026-12-24.md](TURNIP_ID_2026-12-24.md) §1，`源码依据`+逻辑模拟）；残余为运行时 patch 字节与所 pin Mesa 版本复核。
  - KGSL/DRM 模块闭包样本侧完整（图形全集 88 件），`gen80600_gmu.bin` 本体未定位、zap 保留区须保全（[GPU_OFFLINE_2026-12-24.md](GPU_OFFLINE_2026-12-24.md) §1/§6）。
  - 桌面门序 G1 KMS → G2 GPU → G3 触摸，GNOME/Mutter 首试、KDE 后对照，L0 GPU OUT 冻结（[../nixos/DESKTOP_PREREQUISITES.md](../nixos/DESKTOP_PREREQUISITES.md)、[../nixos/DESKTOP_UPDATE_2026-12-24.md](../nixos/DESKTOP_UPDATE_2026-12-24.md)）。
- 证据等级：本文为`设计`。onyx 上 Vulkan 枚举、Zink GL、GBM 合成均为零实测；同 SoC yupei 的 Turnip+Zink+Mutter 实证只作`已验证（第三方）`引用，不作 onyx 结论。

## 1. 路线定版

```
Mutter / KWin / GL 应用
  └─ EGL/GBM（Mesa 前端，dmabuf 分配经 msm_drm GEM）
       └─ Zink（Gallium 驱动，OpenGL → Vulkan 翻译）
            └─ Turnip（Vulkan ICD，freedreno KGSL 后端）
                 └─ /dev/kgsl-3d0（vendor msm_kgsl.ko + GMU 固件 + zap 保留区）
显示扫描输出：msm_drm KMS（与 KGSL 共享平台基础设施，闭包并集 85 件）
```

- **唯一 GL 路径**：Zink 是 Gallium 驱动而非独立库，GL 调用在进程内翻译为 Vulkan 命令经 Turnip 提交。不得设计「原生 Freedreno GL 备选」——上游不存在该后端（BP §1.3）；第三方 Gallium-KGSL fork 若评估须单独做来源/维护/安全审查并登记 DECISION_LOG，不得默认引入。
- **Vulkan 直通并存**：原生 Vulkan 应用与合成器未来的 Vulkan 路径直接用 Turnip，不经 Zink；Zink 只补 GL/GLES 面。两条路径共用同一 ICD 与同一设备识别结论，枚举日志一处判定（§5 阶梯第 1 级）。
- **软件渲染是降级不是路线**：llvmpipe 只作 G2 失败时的诊断桌面（限轻量使用、监控温度/电量，DESKTOP_PREREQUISITES G2 行）；镜像中保留 llvmpipe 的理由是可观测降级，日志必须明示回退，禁止静默软件渲染冒充硬件 PASS。

## 2. Mesa 自建 overlay 设计（未落地）

nixpkgs 现成 Mesa 不含 Turnip KGSL 后端（既有结论），须自维护 overlay；设计约束如下，确切选项名以所 pin nixpkgs/Mesa 版本的 `meson.options` 为准、求值时复核，本文不预填猜测值冒充已核：

| 项 | 设计意图 | 复核点 |
|---|---|---|
| `freedreno-kmds=msm,kgsl` | Turnip 双后端 + Zink/DRI 启用条件（BP §1.3：该选项不产生 Gallium KGSL 后端，不得据此宣称原生 GL） | pin 版本选项值集合 |
| Gallium 驱动含 `zink`（及降级用 `llvmpipe`/swrast） | GL 面唯一入口 + 可观测降级 | 驱动名在 pin 版本的拼写（`zink` vs 列表形态） |
| Vulkan 驱动含 `freedreno` | Turnip ICD | ICD JSON 路径与 `VK_ICD_FILENAMES` 指向 |
| EGL/GBM 平台开启 | Mutter/KWin GBM 后端前提 | 与 nixpkgs 默认值的差集最小化，只改必要项 |
| chip-id 补丁 | **不预备**（AY：通配匹配成立）；仅当 L1 枚举日志证 patch 字节非零时才立项 | 枚举日志 chip_id 实测值 |

- **版本 pin 纪律**：overlay 绑定单一 Mesa 版本并登记来源/哈希；换 pin 时三件复跑缺一不可——① `scripts/check-turnip-id.py` 以 pin 源码复跑设备表匹配（BH 已备 `--pin-label`）；② Gallium-KGSL 后端存在性复核（BP §3.2，脚本不覆盖）；③ Zink/Turnip 构建选项名复核（本表）。三者任一变化都可能使本文结论失效，不得跨版本套用。
- **构建成本定位**：Mesa overlay 是桌面闭包里唯一必须自建的图形组件；其余桌面组件走 aarch64 binary cache（DESKTOP_PREREQUISITES §1）。overlay 构建失败只阻塞 G2，不阻塞 L0/L1 非图形面——镜像分层须保持此隔离，L0 镜像不含 Mesa overlay 产物。
- **不打包专有物**：overlay 只含开源 Mesa；`gen80600_gmu.bin` 等固件按本机取件、只入本机镜像、不分发（GPU_OFFLINE §6.1 纪律不变），与 Mesa 构建产物分开登记哈希。

## 3. 运行时选择设计

- **默认选择须显式**：Zink 不是 Mesa 默认 GL 驱动（默认按 PCI/DRM 设备匹配原生驱动，KGSL 设备无原生 Gallium 驱动可匹配）。设计上以环境/配置显式指定，候选机制（pin 版本实测后定版，不预设）：`MESA_LOADER_DRIVER_OVERRIDE=zink`（EGL/GLX loader 层）或 `GALLIUM_DRIVER=zink`（Gallium 层）。两者语义层级不同、与 GBM 平台的配合不同，定版须以 §5 阶梯第 3 级日志实证哪条在 Mutter GBM 后端下生效，禁止两条同时堆叠掩盖失效。
- **ICD 选择显式**：`VK_ICD_FILENAMES` 指向 overlay 的 Turnip ICD，避免系统内其他 ICD（如 llvmpipe Vulkan/lavapipe 若存在）被 Zink 误选为底层设备；Zink 选错底层设备的症状是「GL 能跑但软件渲染」，与 llvmpipe 回退同属须日志明示的降级。
- **作用域最小化**：上述变量只注入图形会话（合成器及其子进程），不写全局环境——SSH/串口诊断面与非图形服务不应被图形栈变量污染；stage1/L0 完全不设。
- **禁止项**：不设任何绕过设备匹配的强制变量（如伪造 chip-id 类 debug 覆盖）作正式配置；此类变量仅许 L1 诊断时临时使用并登记，诊断结论不得据此宣称匹配成立。

## 4. 已知风险面（设计须预留观测点）

1. **dmabuf/modifier 协商**：GBM 分配（msm_drm GEM）与 Turnip 导入之间的格式/modifier（尤其 UBWC 压缩，DT `qcom,ubwc-mode=5`）协商结果未知。Zink 渲染到 GBM buffer 依赖 Vulkan 外部内存导入；协商失败的典型形态是回退线性 modifier（可用但带宽/功耗差）或 AddFB 失败。观测点：dmabuf feedback 格式清单 + AddFB 成功清单落盘（G2 判据②）。
2. **8/10 bpc**：面板原生 10 bpc + DSC，yupei 踩过 GBM 10 bpc plane AddFB 失败须强制 8 bpc（`已验证（第三方）`）；onyx 首试以 8 bpc scanout 为可接受 PASS、10 bpc 为加分项（DESKTOP_UPDATE §3），Zink 侧渲染格式随 scanout 定版，不单独追求 10 bpc GL framebuffer。
3. **explicit sync**：下游 6.6 内核与 vendor 栈的 linux-drm-syncobj 支持程度未知；Zink/Turnip 的同步路径若回退 implicit fence，症状为撕裂或帧延迟而非启动失败，须在 G2 判据④帧率记录时一并观察，不以「画面出来」结案。
4. **翻译层开销**：Zink 的 GL→Vulkan 翻译有 CPU 开销，120 Hz 全屏合成（1280×2772、整数缩放 2）下与 llvmpipe 对照记录帧率与温度（G2 判据④）；数值只作 onyx 本机记录，不与 yupei 对照。功耗/热与 battery-guard 阈值联动归 G5，本文不预设数值。
5. **gen1 属性组正确性**：825 归 `a8xx_gen1`，匹配成功不证明渲染正确（AY §3.3）；像素校验（已知图案渲染后读回比对）是 G2 硬判据，Zink 与原生 Vulkan 两条路径各验一次以区分翻译层与驱动层故障。
6. **故障隔离**：KGSL 加载/GMU 固件/Turnip 枚举任一失败只降级软件渲染或退回 G1 帧缓冲 + SSH，不阻塞 L0 通道（GPU_OFFLINE §6.5）；合成器崩溃不得拖垮 gadget/SSH 诊断面。

## 5. 验证阶梯（L1/G2 执行，本文不执行）

严格串行，每级日志落盘后才进下一级；任一级失败停在该级归因，不跳级用桌面现象反推：

| 级 | 内容 | 通过判据（要点） |
|---|---|---|
| 1 | Turnip 枚举（vulkaninfo 类工具） | 设备名为 Adreno 825、chip_id 实测值登记（patch 字节判定点）、无 llvmpipe/lavapipe 误选 |
| 2 | 原生 Vulkan 离屏渲染 + 像素读回 | 已知图案逐像素比对通过；GMU 固件版本校验无报错 |
| 3 | Zink GL 枚举（eglinfo/glxinfo 类） | renderer 字符串明示 Zink+Turnip（非 llvmpipe）、GL 版本登记、§3 选择机制定版 |
| 4 | Zink 离屏 GL 渲染 + 像素读回 | 与第 2 级同图案比对，区分翻译层故障 |
| 5 | GBM/KMS 合成（Mutter GBM 后端） | AddFB 格式清单、8/10 bpc 明示、无 llvmpipe 回退日志 |
| 6 | 桌面持续运行 | ≥1 h 无 GPU hang/复位、帧率与温度记录（G2 判据④⑤） |

- 第 1–2 级不依赖显示（KGSL 可独立于 msm_drm 加载做离屏验证，GPU_OFFLINE §2.1），可在 G1 未过时先行——这是 Zink 路线相对桌面整体的解耦点：GPU 栈问题与面板/modeset 问题分开归因。
- 每级证据入探针证据包口径登记哈希；合成/离线结论不得升级为上机证据。

## 6. 未关闭项

- 所 pin Mesa/nixpkgs 版本、overlay 选项确切形态、§3 选择机制定版（求值/构建批次）。
- `gen80600_gmu.bin` 实物清单、SQE/AQE 形态、zap 保留区保全证明（GPU_OFFLINE §6，vendor 解包与 DT 发布批次）。
- 运行时 chip_id patch 字节、speed-bin 实测值（L1 枚举）。
- dmabuf/modifier、explicit sync、8/10 bpc 协商结果（G2 实测）。
- Zink 翻译开销与 120 Hz 合成可持续性（G2 判据④实测，不预判）。

L0 GPU OUT 冻结、G1→G2→G3 门序、探针 NO-GO 均不变；本文不构成构建或上机授权。

## 7. 来源

1. 本项目既有报告：[GALLIUM_ID_2026-12-24.md](GALLIUM_ID_2026-12-24.md)（Gallium 无 KGSL 后端、dev_id 无变换）、[TURNIP_ID_2026-12-24.md](TURNIP_ID_2026-12-24.md)（通配匹配、补丁非必需）、[GPU_OFFLINE_2026-12-24.md](GPU_OFFLINE_2026-12-24.md)（闭包/固件/保留区）、[../nixos/DESKTOP_PREREQUISITES.md](../nixos/DESKTOP_PREREQUISITES.md) 与 [../nixos/DESKTOP_UPDATE_2026-12-24.md](../nixos/DESKTOP_UPDATE_2026-12-24.md)（G2 判据、8 bpc 策略、yupei 第三方实证引用）。
2. 方法：设计综合，未取新源码、未构建、未运行 GPU 代码、未碰设备/共享看板；文中环境变量与构建选项为候选设计，定版以 pin 版本实测为准。
