# V4 text_offset 上机观察（2026-12-26 19:04）

镜像 boot-v4-text-offset-UNVERIFIED.img 6,922,240 B，SHA256
2febf3e4790929086fd9c3a47448152a5f0e11b77076db84eb757ae02b8d73b2，
电脑端复核一致。相对 V3 只改 text_offset->0。
前置核对：槽 a、unlocked yes、slot-unbootable:a no，
原厂 vbmeta 在位。

- 19:04:20 CST fastboot boot 发送，OKAY 0.520s。
- 用户报告：屏幕右上角出现 U-Boot logo。
  判定 text_offset 修复生效，U-Boot 已在真机运行并
  初始化显示，五阶段第一阶段首次成立。
- 待记录：三段标记、logo 持续时间、最终落点。
- 不重试同镜像。三禁遵守，未写分区。

## 闭环

logo 出现后按时序重启进系统，用户确认。标记文字
未单独报告，以 logo 出现为执行成立证据。

用户补充：没有 ONYX-V0-ALIVE 标记文字，仅右上角
U-Boot logo，随后重启进系统。显示初始化成立，
控制台文字输出未成立，V5 针对此改版。
