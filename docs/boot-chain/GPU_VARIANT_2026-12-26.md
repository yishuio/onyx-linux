# GPU 基线变体评估与组装（2026-12-26）

主机侧组装，零写入：未上机、未刷写、未重启、未执行首启。
产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。

## 评估结论（样本口径）

- Adreno 825，样本基底 DTB `qcom,kgsl-3d0@3d00000`、
  `qcom,chipid=0x44030000`、`qcom,gpu-model="Adreno825"`，
  compatible `qcom,adreno-gpu-gen8-6-0`；GPU 时钟
  `qcom,tuna-gpucc`（GPU_OFFLINE_2026-12-24 样本实测；
  本机 live tree GPU 节点未采）。
- **ACK 6.6.77 MSM DRM 无 gen8/Adreno 825 支持**：
  `drivers/gpu/drm/msm/` grep `adreno-gpu-gen8|gen80600`
  零命中。本变体内建 DRM_MSM 只证可编译，预期不绑定
  样本节点、无 render node。厂商 KGSL 为闭源预编译
  `msm_kgsl.ko`（闭包 55 件），无内核源码，不在本变体。
- **zap 缺口未关闭**：zap-shader 只有 DT 保留区引用
  `gpu_microcode_region@94e9a000` 8 KiB no-map，
  无 `firmware-name`；TZ/ABL 预载 + SCM 恢复为推断，
  未实证（GPU_OFFLINE §4.1、GPU_PREP_2026-12-25 §3）。
  本变体不加载 zap/GMU 固件；live 采集 reserved 中
  未见该区命名条目，保全证明仍欠。
- 固件供给：文件系统引用面只有一个名字
  `gen80600_gmu.bin`，本体在 vendor 镜像
  `vendor/firmware/` 88,964 B 已供给（FIRMWARE_INTERSECTION），
  有版本校验、禁止跨机型借用；本变体不打包任何专有固件。
  SQE/AQE 微码形态未知。
- Mesa 侧：pin 26.3.3 无 825 设备表条目，M0 选 A
  最小适配已构建成功（只证 aarch64 可编译）；
  Turnip KGSL 不证明 DRM 路径，GPU 停在 GMU 握手前
  的门禁判定不变。GPU 硬件渲染 L0 OUT、L1 IN。

## 变体（累积于 sensor 变体之上）

- config: gpu.fragment（over sensor）：PM/IOMMU_SUPPORT
  为 DRM_MSM 的 Kconfig 前置（此前均关，补开），
  DRM_MSM 内建 =y。定版 845 个 =y（sensor 变体 804，
  PM 拉入 suspend/电源域面）。gpu.config SHA256 e3e9c7ac…731。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2；
  bc 缺失以 Ubuntu noble deb 本地解包补齐，未装系统）：
  Image 7,458,824 B SHA256 907394d8…e65a。
- DTB: gpu.dtsfrag = sensor.dtsfrag + 样本节点
  `qcom,kgsl-3d0` 与 `qcom,tuna-gpucc`，
  **status=disabled**，无 reg/clock/iommu 引用
  （live tree 未采该节点，不 invent）：不 probe、
  不加载 GMU/zap 固件。DTB 5,460 B。
- initrd: initramfs-gpu.cpio.gz 852,506 B SHA256
  291882d6…906。diag init 加 GPU 只读诊断段
  （/sys/class/drm、/dev kgsl|dri 过滤、platform
  devices gpu 过滤），**不加载 zap/GMU 固件**；
  保留分页循环。预期判读：drm 类只有 simpledrm、
  无 kgsl 设备即与 gen8 无驱动一致，不算回归。
- bootargs 与 sensor 变体同串（定版默认串），未新增变量。
- 整镜像 9,222,144 B（768 MiB 上限 1.15%）SHA256
  b9eb5e81…f32，静态验收 **19/19**，布局候选
  0xa8000000/0xb62e0000 SAFE（零余量已知）。
  产物 artifacts/variants-20261226-UNVERIFIED/gpu/。

## 未关闭 / 后续

- gen8 DRM/KGSL 驱动缺口、zap 保留区保全与 SCM
  恢复、GMU 固件加载、speed-bin 识别（禁止 override
  掩盖）均未关闭，GPU 功能验证为零。
- live tree kgsl/gpucc 节点 reg/clock/iommu/power-domain
  未采（只读补采可做，须用户确认那一步）。
- PM 新开面（suspend 等）未做运行时评估，首启若用
  本变体须注意与最小内核的单变量纪律。
