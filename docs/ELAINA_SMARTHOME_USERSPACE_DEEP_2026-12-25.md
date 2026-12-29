# 伊蕾娜补线结论落盘：智能家居与物联网用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针已停、第二段未授权）。智能家居/物联网未立项、不进 L0/L1 分级不变。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）智能家居与物联网用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。

## 1. 结论先行

- 【推断（转达）】Home Assistant 客户端 + Matter controller 服务器外置：onyx 上只跑 HA 客户端/前端与本地控制入口，Matter controller 与自动化中枢放在常开服务器/网关上，不把手机当家居中枢。
- 【推断（转达）】Thread 按 dongle 规划：Thread 边界路由不依赖 onyx 内置无线，按外置 USB Thread dongle（接服务器/网关侧）规划，手机侧不承诺 Thread。
- 【推断（转达）】蓝牙等 bring-up：蓝牙配网/近场控制依赖蓝牙栈 bring-up，L2 预备完成前不承诺 BLE 配网与近场发现可用。
- 本地对照：本地蓝牙 L2 预备（btqca 草案、load_uA TODO 阻塞启用）、WiFi L1 预备、suspend 默认禁用不变；手机非常开设备，家居中枢外置与本地分级一致。

## 2. HA 客户端 / Matter controller 外置

- 【推断（转达）】HA 前端、仪表盘与通知在手机用户态现成可拼；Matter 设备配网、Thread 网络与自动化引擎放服务器侧，手机只做客户端与本地回退入口。
- 本地对照：onyx 无 Matter/Thread 立项；WiFi 固件五件仍 MISSING、PAS/TZ 接受度未验前，本地网络控制面不承诺。

## 3. Thread dongle 与蓝牙门槛

- 【推断（转达）】Thread 规划以服务器侧 dongle 为边界路由，避开手机无线芯片 Thread 支持未知与息屏断网问题；蓝牙配网等蓝牙 bring-up 后再议。
- 本地对照：无线芯片本地样本 WCN7750（样本级），Thread 能力未本地核实，不得预设；蓝牙 btqca load_uA=0 TODO 仍阻塞启用。

## 4. onyx 迁移顺序

- 【推断（转达）】顺序：HA 客户端（网络通后）→ 服务器侧 Matter controller + Thread dongle → 蓝牙配网（bring-up 后）→ 本地自动化回退最后评估，不提前承诺。
- 本地对照：智能家居不阻塞真机三步；HyperOS 保留家居闭环，NixOS 做客户端/查询面不变。
