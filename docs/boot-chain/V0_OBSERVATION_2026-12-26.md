# V0 诊断上机观察（2026-12-26 17:55）

用户主会话批准上机并进入 fastboot。镜像
boot-v0-diag-UNVERIFIED.img 5,089,280 B，SHA256
8e09c6c270c38a268bdbd3049fb6c808dc68f12b2c815bfc5ada0d238ba97796，
电脑侧 certutil 复核一致，槽位 a，电压 4058mV。

- 17:55:17 CST fastboot boot 发送，OKAY 0.317s。
- 用户报告黑屏，无 ONYX-V0-ALIVE/STILL/RESET 标记。
- 17:56:37 CST 电脑侧 fastboot 已重新枚举，current-slot a，
  slot-retry-count:a 7。判定与原镜像一致：发送成功、
  执行未成立，U-Boot 未在屏幕留下标记。
- 不重试同镜像。continue 恢复 Android。
- 三禁遵守：未切 B 槽、未进 fastbootd、未写分区。
