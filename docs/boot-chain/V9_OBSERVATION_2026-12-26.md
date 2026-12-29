# V9 RD 重叠修复上机观察（2026-12-26 19:44）

镜像 boot-v9-rd-overlap-UNVERIFIED.img 9,191,424 B，SHA256
bffc91d1f746ec358bc4a77edcea258b87acb2c8aa3bc8cfbad5d40ebfb4b6e3，
电脑端复核一致。前置核对槽 a、unlocked yes、
slot-unbootable:a no 全符。相对 V8 仅 HKUB 布局
kernel/initrd 间 +0x300000 padding。

- 19:44:49 CST fastboot boot 发送 OKAY 0.514s。
- 用户照片（19:45:06，只读屏幕文字）：绿色 booti 加载行
  含 Loading Ramdisk / Loading Device Tree，最后一行
  Starting kernel ...，无 overlaps 错误。
- 判读：padding 生效，booti 已跳内核。
- 待观察后续落点。不重试同镜像。三禁遵守，未写分区。
