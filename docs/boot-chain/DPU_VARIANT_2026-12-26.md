# DPU 显示基线变体评估与组装（2026-12-26）

主机侧组装，零写入：未上机、未刷写、未重启、未执行首启。
产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。

## 评估结论（样本口径）

- 本机面板身份已定版 `o10u_42_02_0a`（本机只读采集 +
  dtbo 对照三重佐证，PANEL_IDENTITY_2026-12-24）：
  compatible `qcom,mdss_dsi_o10u_42_02_0a_dsc_vid`
  （dtbo fragment@113），1280×2772 DSC video，
  DFPS 120/90/60/30，42 供 on-command 4316 B
  （只记长度/哈希，未转录字节）。供应商公司名
  （tm/csot）、DDIC 型号、strap 电平映射仍未知；
  36 供节点保留给其它个体，不得写死 42 为全机型事实。
- **ACK 6.6.77 无 o10u panel 驱动、无 SM8735 DPU
  catalog**：`drivers/gpu/drm/` grep
  `mdss_dsi_o10u|o10u_42` 零命中，
  `drivers/gpu/drm/msm/disp/dpu1/` grep `sm8735|tuna`
  零命中（2026-12-26 主机侧实测）。DRM_MSM/DPU/DSI
  已由 GPU 变体内建，只证可编译，预期不绑定样本
  节点、无 KMS connector。厂商 MDSS 为闭源面，
  不在本变体。
- simpledrm 已在最小内核内建（`CONFIG_DRM_SIMPLEDRM=y`），
  framebuffer 参数仍为借用值（0xFC800000/1280×2772/
  stride 5120/a8r8g8b8，BORROWED-UNVERIFIED，
  live tree 无 framebuffer 节点）。**simpledrm 不是
  首启判据**，首启以串口/init 横幅为准；黑屏不等于
  死机，纯色不作 PASS（伊蕾娜 DPU 设计转达口径一致）。
- 接入顺序（设计，未执行）：dispcc/GDSC → writeback
  CRC → DSI 四 lane 60Hz → panel ID → 纯色 → DSC →
  DCS 亮度 → 120Hz 后置。瓶颈在 panel DDIC init 与
  DSC 参数，触控不冒充 catalog。失败单变量回滚。

## 变体（累积于 GPU 变体之上）

- config: dpu.fragment（over gpu）：BACKLIGHT_CLASS_DEVICE
  与 DRM_PANEL_SIMPLE 内建骨架（simpledrm/DRM_MSM_DPU/
  DRM_MSM_DSI 此前已 =y）。定版 848 个 =y
  （GPU 变体 845，+3）。dpu.config SHA256 126ab3c8…079。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2，
  增量续建于 build-gpu 副本；bc 以本地解包版补齐）：
  Image 7,524,360 B SHA256 8d3b1c02…a25ba。
- DTB: dpu.dtsfrag = gpu.dtsfrag + 样本节点
  `qcom,mdss_dsi_o10u_42_02_0a_dsc_vid` 与
  `qcom,mdss`，**status=disabled**，无 reg/clock/
  power 引用（live tree 未采 mdss/dsi，不 invent）：
  不 probe、不点亮、不发 DSI。DTB 5,624 B。
- initrd: initramfs-dpu.cpio.gz 852,585 B SHA256
  23d5f255…f23。diag init 加 DPU 只读诊断段
  （/sys/class/drm、backlight、graphics、/proc/fb、
  platform devices mdss|dsi|panel|dpu 过滤），
  **不 modeset、不点亮面板**；保留分页循环。
  预期判读：drm 类只有 simpledrm、无 backlight 设备
  即与无 panel 驱动一致，不算回归。
- bootargs 与 GPU 变体同串（定版默认串），未新增变量。
- 整镜像 9,287,680 B（768 MiB 上限 1.15%）SHA256
  d0fc0740…d371，静态验收 **19/19**，布局候选
  0xa8000000/0xb62e0000 SAFE（零余量已知）。
  产物 artifacts/variants-20261226-UNVERIFIED/dpu/。

## 未关闭 / 后续

- o10u panel 驱动、SM8735 DPU/DSI catalog、dispcc/
  GDSC、DSC 参数、DDIC init 序列、背光路径均未关闭，
  显示功能验证为零；framebuffer 借用参数未校准。
- live tree mdss/dsi/panel 节点 reg/clock/power-domain
  未采（只读补采可做，须用户确认那一步）。
- 供应商 tm/csot 与 strap 电平仍未知，选供机制
  （ABL cmdline `msm_drm.dsi_display0=`）未实证。
