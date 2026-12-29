# 视频编解码基线变体评估与组装（2026-12-26）

主机侧组装，零写入：未上机、未刷写、未重启、未执行首启。
产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。避开主线
QEMU 文件。承 ELAINA_VIDEO_CODEC_2026-12-25 口径：视频
编解码未立项、不进 L0/L1/L2，本变体只验 MEDIA/V4L2
m2m 骨架可编译。

## 评估结论（Iris 样本口径）

- **驱动缺口为硬阻塞（本线实测）**：ACK 6.6.77 树
  `drivers/media/platform/qcom/` 只有 camss 与 venus，
  **无 iris 目录**；venus compatible 只到
  `qcom,sm8250-venus`，grep `sm8750-iris|sm8735|tuna-iris`
  零命中。主线 iris 覆盖至 `qcom,sm8750-iris`/
  `qcom,milos-iris`、无 SM8735 资源（本地源码依据
  DRIVER_FEASIBILITY_PHASE2；伊蕾娜转达 H.264/HEVC/VP9/
  AV1 解码与 H.264/HEVC 编码 stateful V4L2 路径基本
  成形、GStreamer 可用，未本地复核原文）。不得称驱动
  已支持 onyx，不得借 SM8750 参数。
- SM8735 未知项：VPU 代际/pipe 数/固件名/HFI 代际公开
  查不到（转达；查不到 ≠ 不存在）；iris 节点需
  pixel/non-pixel stream IOVA 描述，SM8750 的 600MB
  边界不得照抄进 onyx DT。
- 固件门槛：通用 vpu 固件 linux-firmware 可再分发，
  但零售机 TZ 大概率只认 OEM 签名版（转达推断，onyx
  接受度未验）；Pad 3 先例上游 DTS 把 iris 节点留
  disabled（设备专属固件名不得套 onyx）。本地登记
  EVA/VPU 19 件未被需求/子集命中，只登记不判可加载；
  onyx VPU 固件名/签名链未定版。规划口径：节点默认
  禁用 + 用户 staging 设备固件后启用，未立项。专有
  固件不打包、不入研究包（R-070 供给未满足不变）。
- 用户态：FFmpeg v4l2m2m seek/DRC 有坑、VA-API 靠
  qcom-va-driver 桥接（转达，成熟度未复核）；软编
  先行、硬编实验口径不变。

## 组装（累积 DPU 变体）

- config：`video.fragment`（增量）= MEDIA_SUPPORT/
  MEDIA_PLATFORM_SUPPORT/VIDEO_DEV/MEDIA_CONTROLLER/
  V4L_MEM2MEM_DRIVERS 内建 + VIDEO_QCOM_VENUS 内建
  （前置 HWSPINLOCK/QCOM_SMEM；ARCH_QCOM/IOMMU_DMA/
  QCOM_MDT_LOADER/QCOM_SCM 基线已有），电视/收音机/
  SDR/测试/相机子栈显式关闭。863 个 =y（dpu 848 →
  +15）、0 模块。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2，
  复用 build-dpu 增量目录；bc 缺失用本地解包补）：
  Image 7,854,088 B SHA256 `f58c199e…a8c`。System.map
  venus 符号 124 行、iris 符号零命中，与驱动缺口一致。
- DTB：video.dtsfrag = dpu.dtsfrag + 占位节点
  `qcom,sm8735-iris-placeholder-unverified`，
  **status=disabled**，无 reg/interrupt/iommu（live
  tree 未采 VPU 节点，不 invent 地址；compatible 为
  占位、非实测、无驱动绑定）：不 probe、不启 PAS、
  不加载固件。DTB 5,728 B。
- initrd：initramfs-video.cpio.gz 852,705 B SHA256
  `6c5bd305…155`。diag init 加视频只读诊断段
  （/dev video/media/v4l 过滤、/sys/class/video4linux、
  platform iris/venus/vidc/vpu 过滤、/sys/class/media），
  **不编解码、不开流、不加载固件**；保留分页循环。
  预期判读：video4linux 为空、无 /dev/video* 即与
  驱动缺口一致，不算回归。
- bootargs 与 DPU 变体同串（定版全串），未新增变量。
- 整镜像 boot.img 9,615,360 B（768 MiB 上限 1.19%）
  SHA256 `eb90b832…9b8`，静态验收 **19/19 PASS**，
  布局两候选 SAFE。产物
  `artifacts/variants-20261226-UNVERIFIED/video/`，
  Image/initrd/fragment/dtsfrag/config 同目录留档。

## 边界

样本级占位节点非本机实测；VPU 代际、固件名/签名、
IOVA 描述均未证。真机后续（补采 live tree VPU 节点、
iris SM8735 资源定义、固件 staging 启用）须单独授权
与立项。UNVERIFIED 禁刷不变。
