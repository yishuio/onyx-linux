# V6 诊断上机观察（2026-12-26 19:22）

镜像 boot-v6-diag-UNVERIFIED.img 6,922,240 B，SHA256
f700a4ba82aaa578afc7da62b8dfd4df0627cc76b2350767cf85b25e55a29807，
电脑端复核一致。前置核对槽 a、unlocked yes、
slot-unbootable:a no 全符。

- 19:22:03 CST fastboot boot 发送 OKAY 0.416s。
- 用户报告：显示约 10 秒后重启，有 LOGO 还有一些小字。
- 判读：10-20s 档 = hakios load 失败；小字出现说明
  vidconsole echo 可能已上屏，文字内容待用户拍照确认。
- 不重试同镜像。三禁遵守，未写分区。
