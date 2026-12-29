# 伊蕾娜补线结论落盘：相机用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。相机 RAW 后置、可用相机排除不变，不改 UKI v4 绑定、不阻塞真机三步。本文与既有相机 CAMSS、传感器深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）相机用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 794 条目版为基准核对；只核查、未提交任何东西。已补视频用户态深查，与传感器、电源用户态维持三线并行。

## 1. 结论先行

- 【已验证（转达）】libcamera simple pipeline + Soft ISP 可用，camss 专用 handler 未合入；raw Bayer 经 CPU/GPU debayer。
- 【已验证（转达）】camss v4 系列（13 patch）评审中，OPE 仅 Agatti 先例，onyx OPE【查不到】。
- 【已验证（转达）】libcamera → PipeWire → WirePlumber → portal/直连应用链路成型；【推断（转达）】成败在内核侧。
- 【已验证（转达）】Soft ISP 有 AE/AWB、AF 缺失；无 tuning 时偏绿、不稳。
- 【查不到（转达）】三摄驱动、tuning、datasheet、SM8735 CAMSS。
- 【推断（转达）】首期单摄 720/1080 预览与通话，拍照弱；不做全幅、夜景、HDR、多摄、AF。
- 本地对照：本地样本登记主摄 **IMX882**、超广 **OV08F**、前摄 **OV20B40** 双供（样本级），LYT-600 未证实不得立项，三颗均无主线驱动、`ov08x40`≠OV08F；相机闭包 67 件已备、ICP 固件供给≠可加载，RAW 后置、可用相机排除不变。转达型号口径与本地样本同向处只登记，不升级为本机装配实证。

## 2. libcamera

- 【已验证（转达）】simple pipeline 白名单含 qcom-camss graph；SoC 支持 = CAMSS + 传感器驱动两者齐。
- 【源码依据（转达）】camss 1 RAW + 1 processed、dummy 统计、IPA、OPE PoC。
- 【已验证（转达）】AGC/AWB/CCM tuning 机制在，AF 缺失（Fairphone 固定焦点先例），helper 缺失时 AE 失效。
- 【查不到（转达）】flash 集成。
- 【已验证（转达）】CSIPHY/CSID/VFE RDI raw 路径，PIX 未启用，SM8750 未合入，连续 buffer 需 CMA。
- 【已验证（转达）】传感器须提供 V4L2 link-freq、pixel-rate、controls、rotation、CFA。
- 【已验证（转达）】先例：Fairphone 6 单摄 30 fps 无 AF、OnePlus 6 720p、SM8750 自述未验；多摄【查不到】。
- 本地对照：本地 SM8735 CAMSS compatible/资源表未采集，相邻 8550/8650/8750 数值不套写；67 件 vendor 闭包与 mainline CAMSS 是两条路线，不得混同。相机未立项、L0/L1 OUT 不变。

## 3. PipeWire

- 【已验证（转达）】双 monitor 仲裁、UVC 优先；只走 libcamera 时关 v4l2 monitor，logind 释放设备。
- 【源码依据（转达）】SPA 只传 RGB/YUV 非 raw；【推断（转达）】协商失败无图、降分辨率，须限尺寸。
- 【已验证（转达）】Firefox portal、Chromium flag、OBS/GStreamer 两路；pmOS 通话有冻结记录。
- 【已验证（转达）】portal 授权 fd、不做 debayer；【推断（转达）】Flatpak 可绕。
- 【已验证/查不到（转达）】Phosh 三后端，Camera 完整度与 Plasma 侧【查不到】；【推断（转达）】先验直连。
- 【已验证（转达）】Soft ISP GPU 路径用 LSC、DMA heap、uaccess。
- 【已验证（转达）】未校准时 AGC/AWB 无 CCM、偏绿，AF 在计划中；【推断（转达）】固定焦点。
- 【已验证（转达）】720p30 CPU/GPU 功耗不及硬件 ISP，降噪【查不到】。
- 【已验证（转达）】tuning 含 BLC/AWB/LSC/CCM/Gamma、helper YAML；【推断（转达）】模组 tuning 不可套用。
- 【已验证（转达）】NixOS 通用拼装、IPA 签名机制在，专用模块【查不到】。
- 本地对照：本地 pin 内 libcamera/PipeWire 求值级在册与否未逐项核，tuning 文件零供给（R-070 未满足）；用户态链只登记，不构成相机立项或固件引入授权。

## 4. onyx 迁移与验收

- 【已验证（转达）】POCO 规格 IMX882/OV08F/OV20B；非 REDMI 机型不无条件等同。
- 【推断（转达）】REDMI LYT-600 同档同 die 未升级；【已验证（转达）】Sony 无公开寄存器资料。
- 【查不到（转达）】OV08F 与 IMX355 冲突权重前者；若为 IMX355 有驱动也不能反证。
- 【推断（转达）】OIS/PDAF 为二手信息，马达、闪光【查不到】。
- 【源码依据（转达）】MiCode camera 分支入口未确认型号。
- 【查不到（转达）】驱动、tuning、寄存器；【推断（转达）】骨架可复用、数值不可，NDA 墙。
- 【已验证（转达）】Spectra 指标、CSIPHY/VFE compatible 未公开。
- 【查不到（转达）】SM8735 catalog 代际，相邻代不套。
- 【推断（转达）】先做下游代号对照与资源表；Fairphone 证明同族可接，onyx 同族【查不到】。
- 【推断（转达）】验收 L0 读 ID → L1 raw → L2 预览 → L3 JPEG 1080p → L4 3A → L5 AF/OIS/闪光 → L6 多摄，留样拓扑/帧率/功耗。
- 【推断（转达）】风险序：寄存器 ＞ CAMSS ＞ 调谐 ＞ 型号 ＞ 热 ＞ 同步，OTP【查不到】；顺序 ID → mode 表 → 资源表 → RDI Soft。
- 明确查不到（转达）：handler、OPE、CAMSS、三摄等价、超广、马达、OTP、flash、AF、降噪、portal、NixOS 多摄。用户态现成，成败在 catalog、驱动、helper。
- 本地对照：本地 IMX882/OV08F/OV20B40 双供以样本登记为准，LYT-600 未证实不得立项、超广冲突不裁决；验收阶梯只登记不定版，RAW 后置、可用相机排除、相机不进 L0/L1 分级不变。
- 来源（转达，未本地复核原文）：libcamera.org FAQ、lists.libcamera.org 2026-12、patchwork.libcamera.org、docs.kernel.org qcom_camss、lore.kernel.org SM8750 camss v8、pipewire.pages.freedesktop.org WirePlumber video、nura.eco pmOS 2026-07、tuning.libcamera.org、wiki.nixos.org PipeWire、mi.com POCO F7 规格、github.com/MiCode/vendor_qcom_opensource_camera-kernel、qualcomm.com Snapdragon 8s Gen 4 简报、lwn.net。
