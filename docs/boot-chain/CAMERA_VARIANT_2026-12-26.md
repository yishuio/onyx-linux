# 相机基线变体评估与组装（2026-12-26）

主机侧组装，零写入：未上机、未刷写、未重启、未执行首启。
产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。避开主线
QEMU 文件。承 CAMERA_PREP_2026-12-25 冻结口径：相机排除
L0/L1、L2 不预承诺，本变体只验 MEDIA/V4L2 栈骨架可编译。

## 评估结论（样本口径）

- 三摄（odm sensormodule 文件名实证，CAMERA_PREP）：主摄
  Sony IMX882（aac/ofilm 双供）、超广 OmniVision OV08F
  （aac/sunny）、前摄 OmniVision OV20B40（aac/sunny）；
  本机装配哪一供未知，文件名不得当装配定版。
- **驱动缺口为硬阻塞**：ACK 6.6.77 树 `drivers/media/`
  grep `imx882|ov08f|ov20b40` 零命中（2026-12-26 本线
  实测）；camss 无 SM8735/tuna 资源。厂商 camera/
  cameramsger/camcc-tuna 为闭源 .ko 闭包（67 件，
  CAMERA_PREP 实算），未内建、未移植。MEDIA/V4L2 内建
  只证明栈骨架可编译，不产生 /dev/video*、不出帧。
- 供给缺口：ICP 固件 `CAMERA_ICP*.elf` 多变体选份规则
  未知；tuned 校准件每供一份（主摄约 29.4 MB 等）为
  专有件，不打包、不入研究包；CSI 通道映射、供电/时钟/
  reset、OIS 拓扑未知。ISP/3A/libcamera pipeline 全缺，
  可用相机排除口径不变。

## 组装（累积蓝牙变体）

- config：`camera.fragment` = bt.fragment + MEDIA_SUPPORT/
  MEDIA_CAMERA_SUPPORT/VIDEO_DEV/MEDIA_CONTROLLER 内建，
  电视/收音机/SDR/测试子栈显式关闭（MEDIA_SUPPORT 默认
  拉入，olddefconfig 后裁剪）。VIDEO_V4L2、V4L2_CCI_I2C
  为无 prompt 派生项（后者仅传感器驱动 select），
  fragment 保留意图行、实际由 VIDEO_DEV/SUBDEV_API/
  V4L2_ASYNC 派生。791 个 =y（bt 780 → +11）。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2，
  复用 build-bt 增量目录避 flex/m4 缺失）：Image
  6,658,056 B SHA256 `345334ca…948`。
- DTB：camera.dtsfrag = bt.dtsfrag + 样本节点
  `sony,imx882`、`ovti,ov08f`、`ovti,ov20b40`，均
  **status=disabled**，无 reg/interrupt（live tree 未采
  CSI/CCI 节点，不 invent 地址）：不 probe、不启 ICP。
  DTB 5,228 B。
- initrd：initramfs-camera.cpio.gz 852,330 B SHA256
  `df0e3f54…69d`。diag init 加相机只读诊断段
  （/dev video/media 过滤、/sys/class/video4linux、
  i2c devices、platform cam/cci/csi 过滤），
  **不拍照、不开流、不加载固件**；保留分页循环。
  预期判读：video4linux 为空、无 /dev/video* 即与驱动
  缺口一致，不算回归。
- bootargs 与蓝牙变体同串，未新增变量。
- 整镜像 boot.img 8,435,712 B（768 MiB 上限 1.05%）
  SHA256 `4fc062e7…97c`，静态验收 **19/19 PASS**，
  布局两候选 SAFE。产物
  `artifacts/variants-20261226-UNVERIFIED/camera/`，
  Image/initrd/fragment/dtsfrag/config 同目录留档。

## 边界

样本级节点非本机实测；装配双供、CSI 拓扑、ICP 选份
均未证。真机后续（补采 live tree 相机节点、传感器驱动
移植、RAW 抓取）须单独授权与立项。UNVERIFIED 禁刷不变。
