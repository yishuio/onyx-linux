# 伊蕾娜补线结论落盘：摄影与相册用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）摄影与相册用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。

## 1. 结论先行

- 【推断（转达）】相册+云中枢先行：相册浏览/整理与云同步中枢是用户态可先行的一半，不依赖本机相机链通；拍照一半等 CAMSS/传感器驱动链，顺序不可倒置。
- 【推断（转达）】拍照路径为 libcamera Soft ISP：近代 Snapdragon mainline 相机现实路径是 raw Bayer + libcamera simple pipeline + Soft ISP（CPU/GPU debayer），camss 专用 ISP 未合入前不押注硬件 ISP。
- 【推断（转达）】同步中枢候选 Immich/Ente/Syncthing：自托管相册/同步三候选分工不同（Immich 相册中枢、Ente 端到端加密相册、Syncthing 点对点文件同步），选型未定版。
- 本地对照：相机闭包 67 件、样本登记主摄 IMX882/超广 OV08F/前摄 OV20B40 双供，三颗无主线驱动；RAW 后置、可用相机排除分级不变。userdata 核心集（DCIM 约 4.64 GiB）未采集，相册先行不等于数据已迁。

## 2. 相册与云中枢

- 【推断（转达）】相册侧先做本地浏览/整理 + 同步中枢，HyperOS 侧照片经同步进入 NixOS 侧查看，不要求双 OS 直挂同一 userdata（FBE 不可直挂，本地已定版）。
- 【推断（转达）】Immich/Ente/Syncthing 均需服务器或对端在线，离线与 suspend 下同步不可达，不得按 Android 相册云备份口径承诺。
- 本地对照：独立交换区未立项、分区仅设计（PL-01..09 无一满足）；同步中枢选型与账号未定版，不构成部署承诺。

## 3. 拍照链

- 【推断（转达）】libcamera Soft ISP 首期上限单摄预览/通话级，拍照画质（AE/AWB/AF、tuning）弱，不承诺全幅夜景/HDR/多摄。
- 本地对照：与相机用户态深查（simple+Soft ISP、Soft AE/AWB 有 AF 缺、无 tuning 偏绿不稳）同向；ICP 固件供给≠可加载，R-070 未满足。拍照不进 L0/L1 承诺。

## 4. onyx 迁移顺序

- 【推断（转达）】顺序：相册浏览/整理 → 云同步中枢（Immich/Ente/Syncthing 三选一评审）→ libcamera Soft ISP 单摄（等 CAMSS/传感器驱动）→ 多摄/画质后置。
- 本地对照：前置为探针三步、userdata 核心集采集与网络通路；摄影与相册未立项。
