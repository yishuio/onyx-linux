# V1 header-v4 上机观察（2026-12-26 18:01）

镜像 boot-v1-header-v4-UNVERIFIED.img 5,095,424 B，SHA256
6931a96ea808694cc06ba8fe65f0950061ba8f6da190db0f2c08ea9f72a0cf98，
电脑侧复核一致，槽位 a。相对 V0 仅 header v4。

- 18:01:43 CST fastboot boot 发送 OKAY 0.367s。
- 用户报告：闪屏重启两遍后进系统，无三段标记报告。
- 18:03 后 ADB 确认 boot_completed=1、槽位 _a，系统正常。
- 判读：行为与 V0 不同（V0 黑屏回 fastboot 需手动恢复；
  V1 自行重启两次后进 Android），header 版本影响 ABL
  处理路径；但无标记，U-Boot 执行仍未证实。
- 不重试同镜像。三禁遵守，未写分区。
