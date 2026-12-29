# V8 gzip 上机观察（2026-12-26 19:32）

镜像 boot-v8-gzip-UNVERIFIED.img 6,045,696 B，SHA256
de3109c134c820134f1c6c9821d89b528b4533861cc9134b49eb3e089b3754ae，
电脑端复核一致。前置核对槽 a、unlocked yes、
slot-unbootable:a no 全符。

- 19:32:14 CST fastboot boot 发送 OKAY 0.380s。
- 用户照片（19:33:12）：U-Boot logo，scsi scan 列出
  SKhynix HN8T271EJKX152 六个 LUN；hakios kernel/initrd/dtb
  skipped，environment 253 bytes；V8-LOAD-OK；
  绿色 ===ONYX-V8-BOOTI=== 三行；
  Moving Image 至 0xb7c00000 一带（地址末位以照片为准）；
  ERROR: RD image overlaps OS image；下方红色标记模糊。
- 判读：load 成功、四重检查全过，booti 因 ramdisk 与
  OS 镜像地址重叠返回。卡点从加载段推进到布局段。
- 不重试同镜像。三禁遵守，未写分区。
