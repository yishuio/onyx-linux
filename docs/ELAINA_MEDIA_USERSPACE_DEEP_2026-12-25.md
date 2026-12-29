# 伊蕾娜补线结论落盘：媒体用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）媒体用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。

## 1. 结论先行

- 【推断（转达）】媒体软件栈本体齐备：浏览器、播放器与编解码框架在 aarch64 上均有成熟构建，墙不在用户态软件，而在 A825 的 MSM 内核支持与视频 IP（iris/VPU）通路——两者未通前硬件加速无从谈起，软件解码只是兜底。
- 【推断（转达）】Firefox 成本最低：作为首个媒体验收载体，Firefox 的 Wayland/VA-API/V4L2 通路与 aarch64 打包成熟度综合最优，先以它验通播放链，再谈 Chromium 系与专用播放器。
- 【已验证（转达）】视频加速接口形态：V4L2 stateful 为主线形态，VA-API 靠桥（qcom-va 类）转接、非 Mesa 原生；FFmpeg 无 AV1 硬解通路，AV1 只能软件解或等上游补齐。
- 【已验证（转达）】Widevine L3 封顶：无 TEE 侧 OEMCrypto/StrongBox 链时只能 L3 软件 DRM，L1 高清流媒体不可达，不得按 L1 规划媒体体验。
- 本地对照：Mesa pin 26.3.3 无 A825 设备表、overlay 草案已物化未接线、M0（A 最小适配/B 等 27.0）未定版；iris compatible 至 sm8750/milos、无 SM8735 资源，EVA/VPU 19 件只登记不判可加载，视频未立项、不进分级；Widevine L1 本地已列不支持（TEE 保留原厂 QTEE、KeyMint/StrongBox 直用排除）。GPU 硬件渲染 L0 OUT 不变。

## 2. 浏览器与播放通路

- 【推断（转达）】顺序：Firefox 先行验通（页面渲染、软解播放、音频输出），Chromium 系后置（VA-API 桥与 sandbox 在 aarch64 的成本更高）；专用播放器（mpv/GStreamer）作编解码通路的独立验收面，不与浏览器问题混杂。
- 本地对照：图形用户态深查已登记 phoc/Phosh 首选、瓶颈在 DPU/DSI/panel；音频 H-PD-2 BLOCKED、L2 OUT，媒体验收不得提前于显示与音频通路。

## 3. 编解码与 DRM

- 【已验证（转达）】V4L2 stateful 与 VA-API 桥是两条不同通路：GStreamer 走 v4l2 stateful，FFmpeg/浏览器 VA-API 需桥接层，桥的兼容风险单独登记；AV1 硬解在 FFmpeg 侧缺席，不得假设。
- 【已验证（转达）】Widevine L3 为上限：L3 可播标清/部分高清，L1 专属内容不可达；不得尝试绕过 DRM 或伪造安全等级。
- 本地对照：R-070 固件供给 6/7 未满足，iris 签名固件供给≠可加载；视频用户态深查已登记 GStreamer stateful 先验、VA 桥兼容风险、浏览器非门槛，与本线同向。

## 4. onyx 迁移顺序

- 【推断（转达）】顺序：MSM/A825 与视频 IP 通路（内核侧）→ Firefox 软解播放基线 → V4L2 stateful 硬解验收 → VA-API 桥评估 → Widevine L3 明确封顶后验收。
- 本地对照：前置为探针三步、Mesa M0 拍板与 R-070 供给；媒体未立项、不进 L0/L1 分级承诺。来源（转达，未本地复核原文）：Firefox/FFmpeg/GStreamer/Widevine 公开文档。
