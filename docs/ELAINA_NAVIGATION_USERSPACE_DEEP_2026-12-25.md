# 伊蕾娜补线结论落盘：导航用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）导航用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。

## 1. 结论先行

- 【推断（转达）】GeoClue 假 NMEA 先行：先以假 NMEA/静态位置源把 GeoClue→应用的定位通路验通，与 modem/GNSS 真通路解耦，应用层验收不被基带六门阻塞。
- 【推断（转达）】离线栈：Pure Maps + OSM Scout Server 为离线导航候选组合（离线地图、路由与搜索在本机完成），不依赖在线地图服务。
- 【推断（转达）】短板在中国数据：OSM 中国路网/POI 覆盖与路况数据弱于国内商业地图，中文 TTS 播报质量与可用性亦为短板，不得按国内导航 App 体验规划。
- 【已验证（转达）】网络定位：BeaconDB 仍实验阶段，Mozilla Location Service（MLS）已停服，不得把 MLS 写进方案，WiFi/基站定位无成熟免费后端。
- 本地对照：GNSS 本地口径为 modem 固件侧、AP 无内核驱动，链路 MPSS→QRTR→QMI LOC→libqmi→ModemManager→GeoClue；只读枚举六门未满足、移动数据后置、语音/IMS 排除，LOC 不绕过 PAS/守护进程/NV 门禁，GNSS 不提前立项。假 NMEA 只验应用通路，不构成 GNSS 可用证据。

## 2. 定位通路分层

- 【推断（转达）】分层验收：GeoClue D-Bus 接口与权限 → 假 NMEA/静态源注入 → 应用消费（地图居中、轨迹记录）→ 真 GNSS 源替换；每层独立判读，失败不回滚已验层。
- 本地对照：传感器用户态深查已登记 GeoClue 2.8、BeaconDB/GeoIP/MM GNSS/static/compass 来源与 NixOS 开关缺口；pin 内 modemmanager 1.24.2/libqmi 1.38.0 为求值级，config 未设、通路未裁决。

## 3. 离线地图与中国数据

- 【推断（转达）】Pure Maps/OSM Scout 离线包体积与更新方式须按 512 GB 存储与离线优先规划；中国区域数据完整性、门牌/POI 搜索与实时路况缺失须在验收口径中明说。
- 【推断（转达）】中文 TTS：离线中文语音合成质量/体积/许可证单独评估，不默认 espeak 类机械音可接受。
- 本地对照：中文输入/字体基线已登记（Noto CJK SC、Fcitx5），但导航中文搜索与 TTS 未立项；不得抓取或再分发商业地图数据。

## 4. onyx 迁移顺序

- 【推断（转达）】顺序：GeoClue 假 NMEA 通路 → Pure Maps/OSM Scout 离线栈 → 中文搜索/TTS 评估 → 六门满足后真 GNSS 源接入 → BeaconDB 实验评估（MLS 不纳入）。
- 本地对照：前置为探针三步与基带六门；导航未立项、不进 L0/L1 分级承诺。来源（转达，未本地复核原文）：GeoClue/Pure Maps/OSM Scout/BeaconDB 公开文档。
