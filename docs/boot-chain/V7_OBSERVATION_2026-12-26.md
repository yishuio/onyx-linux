# V7 header-v1 上机观察（2026-12-26 19:27）

镜像 boot-v7-header-v1-UNVERIFIED.img 6,916,096 B，SHA256
f0786f09a1d0df29b9f22482c187def911e6773dd6807e37243fd6a7f3dde12a，
电脑端复核一致。前置核对槽 a、unlocked yes、
slot-unbootable:a no 全符。

- 19:27:53 CST fastboot boot 发送 OKAY 0.347s。
- 用户报告一直黑屏，无 logo。
- 19:28:34 CST 电脑侧 fastboot 已重新枚举，
  发送后 41 秒内已回 fastboot。
- 判读：header v1 新现象，U-Boot 未执行，
  与 V0-V3 黑屏回 FB 一致，v4 为必要条件。
- 不重试同镜像。三禁遵守，未写分区。
