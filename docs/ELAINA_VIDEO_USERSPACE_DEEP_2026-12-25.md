# 伊蕾娜补线结论落盘：视频用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。视频未立项、不进 L0/L1/L2 分级不变，不改 UKI v4 绑定、不阻塞真机三步。本文与既有视频 Iris 深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）视频用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 797 条目版为基准核对；只核查、未提交任何东西。VPU pipe/固件/HFI/PAS【查不到】不套，适用推断前提是节点固件通。

## 1. 结论先行

- 【已验证（转达）】venus/iris 为 stateful 接口，GStreamer `v4l2h264*` 等元素可用、非 v4l2sl。
- 【已验证（转达）】VA-API 是独立 qcom-va/venus-va 桥，Mesa 无 VA 驱动，兼容风险。
- 【源码依据（转达）】Gen2 解 H.264/HEVC/VP9/AV1、编 H.264/HEVC(8bit)，AV1 编码限制、VP8/10bit 补丁状态另计。
- 【查不到（转达）】compatible、FFmpeg AV1、Turnip、HDR 录制。
- 【推断（转达）】GStreamer/mpv 先验，VA 浏览器次之；AV1 只解、编码 H.264/HEVC，10bit 单独验，浏览器非门槛。
- 本地对照：本地 iris compatible 至 sm8750/milos、无 SM8735 资源，EVA/VPU 19 件只登记不判可加载，R-070 未满足；**iris 未立项**、视频不进分级不变。转达 Gen2 能力表不套写 SM8735 代际。

## 2. GStreamer

- 【已验证（转达）】stateful 传完整码流，HFI Gen1/Gen2 以 SM8550 Gen2、fourcc 判别。
- 【源码依据（转达）】SM8550 VPU30、8650 VPU33、8750 VPU35，8735【查不到】；VP8 补回不默认、隔行禁。
- 【已验证（转达）】fluster 非满分，密集修复 DRC/seek 崩溃，受内核影响。
- 【已验证（转达）】元素 parse、DMABuf、UBWC，AV1 版本固定 caps；【推断（转达）】Clapper 先通。
- 【推断（转达）】零拷贝三档，videoconvert 非零拷贝，DPB 卡顿风险。
- 本地对照：本地 VPU 代际/pipe 数/固件名/HFI 代际公开查不到，不预选 VPU33/35；GStreamer 先验只登记。

## 3. FFmpeg / VA-API

- 【源码依据（转达）】FFmpeg wrapper 非 hwaccel、选项窄、NV12，AV1 合入【查不到】，优先 GStreamer/VA。
- 【已验证（转达）】DRC/seek 补丁适配，mpv 协商可靠。
- 【已验证（转达）】qcom-va 解/编/VPP 有 Chrome 实测，部分未上游补丁耦合【推断】，venus-va 有限。
- 【已验证（转达）】mpv copy 路径，VLC【查不到】，Firefox 有缺陷，Chromium VA flags/沙箱。
- 【已验证（转达）】编码三路 GBM 摩擦，VP9/AV1 编码【查不到】，【推断（转达）】瓶颈在相机，Firefox 编码【查不到】。
- 本地对照：本地 pin 内 GStreamer/FFmpeg 版本求值级未逐项核，qcom-va 未引入；用户态桥只登记，不构成 iris 立项或固件引入授权。

## 4. onyx 迁移与验收

- 【已验证（转达）】二级规格 4K60、慢动作、EIS、前摄；HDR 录制冲突、codec【查不到】。
- 【已验证（转达）】简报 4K HDR60 HEVC、8K 播放与 4K 解冲突，H.264/AV1 编码并发【查不到】。
- 【源码依据（转达）】迁移须电源、复位、固件、pipe 命名，位置【查不到】，vpu3x 假设【推断】不预填。
- 【源码依据（转达）】签名 PAS9、HFI 三层，TZ 接受【查不到】，【推断（转达）】probe/session 分查。
- 【已验证（转达）】OnePlus 11、Thor HDK 先例，Xiaomi 编码复位；【推断（转达）】先解 8bit copy。
- 【推断（转达）】验收 L0 盘点 → L1 PAS → L2 HFI → L3 1080 哈希 → L4 4K60 → L5 10bit HDR 全栈 → L6 编码复位停 → L7 fluster → L8 零拷贝 → L9 长稳。非目标：Dolby、Widevine、AV1 编码、8K、ISP HDR、分发。
- 明确查不到（转达）：VPU pipe、固件、PAS、HFI、compatible、分辨率、FFmpeg、Turnip、VLC、Firefox、NixOS、HDR。成败在盘点、固件、浏览器桥。
- 本地对照：本地签名固件齐才启用、通用文件≠TZ PAS 接受，节点默认禁用+用户 staging 设备固件后启用口径不变；验收阶梯只登记不定版，iris 未立项不变。
- 来源（转达，未本地复核原文）：lwn.net、lists.debian.org、qualcomm.com Snapdragon 8s Gen 4 简报、docs.kernel.org stateless decoder、lists.openwall.net、gstreamer.freedesktop.org v4l2codecs、bugzilla.mozilla.org、docs.radxa.com mpv、issues.chromium.org、gsmarena Redmi Turbo 4 Pro、github.com/Ynkcc/salami-mainline、lore.kernel.org linux-media。
