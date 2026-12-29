# 伊蕾娜补线结论落盘：文件管理用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）文件管理用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。

## 1. 结论先行

- 【推断（转达）】文件管理器二选一：GNOME 路线 Nautilus（桌面）+ Portfolio（移动形态）或 KDE 路线 Dolphin + Index（移动形态），随 phoc/Phosh 与 Plasma shell 选型绑定，未定版；竖屏触屏手势、中文文件名排序/搜索为实际坎。
- 【推断（转达）】userdata 不直挂：HyperOS userdata（FBE 加密）不在 NixOS 侧直挂读写，双 OS 文件交换走独立交换区或同步中枢，不做双写同一文件系统。
- 【推断（转达）】传输顺序：USB NCM（gadget 网卡）+ SSH/SFTP 先行，LocalSend、Syncthing 次之，MTP 后置（协议语义弱、断点与元数据保真差，不作主通道）。
- 本地对照：FBE 不可直挂已定版、独立交换区未立项、分区仅设计（PL-01..09 无一满足）；userdata 核心集未采集，文件管理选型不等于数据已迁。L0 闭包含 USB gadget+SSH，SSH 只走 tailnet 只认密钥口径不变；剪贴板共享线已登记局域网首选 SFTP/SSHFS，与 NCM+SSH 先行同向。

## 2. 文件管理器选型

- 【推断（转达）】Nautilus/Portfolio 与 Dolphin/Index 两套分别对应 GNOME/KDE 生态，插件、预览、归档集成随生态走，不混搭；移动形态（Portfolio/Index）解决竖屏触屏，桌面形态解决 docked/横屏批量操作。
- 本地对照：shell 选型未定版（phoc/Phosh 基线、Plasma 中文候选已登记），文件管理器未立项，不进 L0/L1 承诺；中文输入高风险、触控 L0 OUT/L1 预备不变。

## 3. 交换与传输

- 【推断（转达）】NCM+SSH 复用 gadget 枚举通路，SFTP/rsync 断点续传与哈希校验齐备；LocalSend 适合局域网临时互传，Syncthing 适合长期文件夹同步中枢，MTP 只作对 Windows 主机的兼容后置项。
- 本地对照：gadget 枚举+SSH 为探针强标记、运行时零验证，NCM 形态未实测；同步中枢选型与账号未定版（与笔记/相册中枢是否合并评审未定），密钥/凭据不进镜像口径不变。

## 4. onyx 迁移顺序

- 【推断（转达）】顺序：NCM+SSH/SFTP 通路 → 文件管理器随 shell 定版 → LocalSend/Syncthing 同步中枢评审 → MTP 兼容后置。
- 本地对照：前置为 userdata 核心集采集、独立交换区评审与网络通路；文件管理未立项，三门/NO-GO 不变。
