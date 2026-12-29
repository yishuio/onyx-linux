# NixOS 最小 rootfs 外部存储中间验证变体（2026-12-26）

基于 1059 条目研究包。主机侧组装，零写入：未上机、未刷写、
未重启、未写内部存储。产物 UNVERIFIED 禁刷。

## 设计
- 外部存储中间验证：rootfs 为外部 USB 存储 ext4 上的镜像文件
  `/onyx-rootfs.ext4`，不写内部存储、不复用 userdata/super 尾部。
- systemd-initrd switch_root 设计：目标形态为 NixOS
  systemd-initrd（initrd.systemd）按 UUID 挂外部盘、loop 挂
  rootfs 镜像、switch_root 到 toplevel systemd。本变体 initrd
  为 busybox stand-in 实现同一流程（cmdline
  `onyx.rootfs_uuid=`/`onyx.rootfs_img=`，findfs 等待 30s，
  ext4 ro 挂载，loop ro 挂镜像，校验 /sbin/init 后
  switch_root；任一步失败进救援分页诊断，永不 exit、
  不碰内部存储），待 NixOS closure 导入后替换。
- USB host 单角色步：dr_mode=host（gadget 本步关，串口
  ttyGS0 不可用，console=tty0），VBUS/PD 靠遗留状态为主未知。

## 变体（累积于 maxcpus=8 + UFS 只读枚举之上）
- config nixos-rootfs.fragment：USB_DWC3_HOST/USB_STORAGE/
  BLK_DEV_LOOP/EXT4_FS 内建，USB_GADGET/G_SERIAL 关；
  定版 687 个 =y（UFS 变体 677），config SHA256
  1d43cd39…3418。构建 rc=0（ACK 6.6.77，gcc 13.3，-j2；
  flex/bison 本地解包；olddefconfig 交互项已默认化）。
  Image 5,179,400 B SHA256 fe91f216…62f8，image_size 0x540000。
- DTB nixos-rootfs.dtsfrag：usb-gadget 实测地址改
  dr_mode=host，其余逐字不变；clocks/iommu 引用不转写
  （无 SM8735 驱动数据，靠遗留状态）。DTB 4,394 B
  SHA256 30601526…35。
- initrd initramfs-nixos-rootfs.cpio.gz 852,394 B SHA256
  43b904ce…27e6（sh -n 过，switch_root/findfs/losetup
  applet 在 busybox pin 内）。
- rootfs 镜像文件 onyx-rootfs-skeleton.ext4 64 MiB
  （67,108,864 B）SHA256 ffc467d7…fd5，label ONYXROOTFS，
  UUID 6f6e7978-2026-1226-0000-000000000001。**骨架镜像**：
  /sbin/init 为占位脚本只证明 switch_root 机制，
  /nix/store 空，NixOS toplevel closure（nixbuild
  onyx-minimal）导入待办，导入后 /sbin/init 指向
  toplevel/init、每 generation 一镜像文件、回滚换上一
  generation 镜像。不声称 NixOS 用户空间已验证。
- bootargs: console=tty0 loglevel=8 maxcpus=8 panic=0
  earlyprintk ignore_loglevel printk.devkmsg=on
  onyx.rootfs_uuid=REPLACE-EXTERNAL-UUID
  onyx.rootfs_img=/onyx-rootfs.ext4（执行前以外部盘
  ext4 实际 UUID 替换占位并重组装新哈希）。
- 整镜像 6,928,384 B（768 MiB 上限 0.86%）SHA256
  92cd4575…a9f，静态验收 19/19，布局候选
  0xa8000000/0xb62e0000 SAFE（零余量已知）。
  产物 artifacts/variants-20261226-UNVERIFIED/nixos-rootfs/。

## 哈希清单
- Image fe91f2165ae78168b59a3acf3d297fcb3afefa07a1fc39a96896cc637fa562f8
- config 1d43cd390f9b16f111879ee1c432c09b85c094ede704b8562950ba716ec63418
- initrd 43b904ce7be993e93961fcba689b653af8291168a87899b3d35e1f5dda1527e6
- DTB 3060152630547627f903f50946ac94c1a64e95e92265fd784664980479ecee35
- payload.hkub f4c7bca1b2597a0e548a7998d7e6b3ea31dc48391a9f92f0514af758da8fe287
- boot.img 92cd4575fdd1bd9060fa41ef7e8c42e1cfce169e8950672e200290e84d407a9f
- rootfs 骨架 ffc467d7a1863d2a1c2ea1089863136fc688a03edcc8ea52a9c9dc4598393fd5

## 验收与边界
- firstboot-dryrun 静态验收 19/19，布局两候选 SAFE。
- host-acceptance FORMAL pass=7 fail=0 skip=1（qemu 缺失 SKIP）。
- 只证明主机侧可组装；USB host 枚举/VBUS、外部盘识别、
  switch_root、NixOS systemd 均未真机验证。执行前签字项：
  ①外部盘 UUID 替换与镜像文件就位；②host 步与 gadget
  串口互斥接受；③回 Android 路径。未签字不执行。
