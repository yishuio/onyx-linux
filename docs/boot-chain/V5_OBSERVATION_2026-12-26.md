# V5 booti 上机观察（2026-12-26 19:10）

镜像 boot-v5-booti-UNVERIFIED.img 6,922,240 B，SHA256
a4de197984ac9698be11432db30c120d6ea5c10ae91e246ffbb71573123c1281，
电脑端复核一致。前置核对槽 a、unlocked yes、
slot-unbootable:a no 全符。

- 19:10:14 CST fastboot boot 发送 OKAY 0.433s。
- 用户报告与 V4 一样：logo 后无内核日志/横幅，
  随后重启进系统。总时序约 60s 量级。
- 判读：FAIL 兜底路径（sleep 60 reset）可能性高，
  booti 链未成立，卡点在 scsi/hakios 加载段。
- 不重试同镜像。三禁遵守，未写分区。

## 时序更正

用户澄清：19:10:14 发送到 19:11:28 报告时已进系统，
总计约 74 秒含 Android 开机。与 sleep 60 兜底加完整
开机不太吻合，FAIL 兜底判读降级为待定；也可能是
检查快速失败 reset，或 scsi/hakios 阶段耗时后回落。

再更正：19:11:28 时仍在 Android 开机动画、未进桌面。
74 秒时序与 sleep 60 兜底加 reset 加开机动画重新吻合，
FAIL 兜底判读回升。

用户确认正式进系统，V5 观察闭环。
