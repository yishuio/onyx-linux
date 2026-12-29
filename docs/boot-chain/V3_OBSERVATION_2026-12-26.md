# V3 原厂 DTB 上机观察（2026-12-26 18:25）

镜像 boot-v3-stock-dtb-UNVERIFIED.img 6,922,240 B，SHA256
a15bfb5aff5e8b127b9841a42ce8b62af5c9a4ffaf0c9f52f2979bec841fb33e，
电脑侧复核一致，槽位 a。

- 18:25:36 CST fastboot boot 发送 OKAY 0.601s。
- 用户报告与 V2 一样：黑屏闪一下回系统，无三段标记。
- 判读：原厂 DTB 未带来标记，U-Boot 执行未证实。
- 不重试同镜像。三禁遵守，未写分区。

## vbmeta flags3 试验（18:31-18:38）

用户确认刷 vbmeta_a flags1->3（5e50acd2…c944，仅 1 字节差）。
刷后 slot-unbootable:a=yes，reboot 回 FB。
校验关着跑 V3：18:36:53 fastboot boot FAILED
Failed to load/authenticate boot image: Invalid Parameter，
与此前 OKAY 黑屏不同。
随后刷回原厂 vbmeta_a（1ba85e86…9f2d），set_active a，
slot-unbootable:a=no，正常重启恢复。
