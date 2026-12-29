# NixOS rootfs 变体 systemd 必需集回填 + 三 bug 修复（2026-12-26）

主机侧，零写入、未上机、产物 UNVERIFIED 禁刷，执行仍 no-go。
研究包攒批未重打包（避开重打包线）。原变体文件未改，新产物
均为 `-systemd` 后缀并行存在。

## 回填内容

- config：nixos-rootfs.config（687 =y）+ systemd 必需集
  fragment（nixos-rootfs-systemd.fragment）：CGROUPS 及子系统
  （MEMCG/CPUSETS/CGROUP_PIDS/CGROUP_BPF/BLK_CGROUP 等）、
  BPF_SYSCALL、SECCOMP、AUTOFS_FS、INOTIFY_USER、SIGNALFD、
  TIMERFD、EVENTFD、FHANDLE、KEYS、TMPFS_POSIX_ACL/XATTR、
  NET/PACKET/UNIX/INET。olddefconfig 后 765 =y。
  与 QEMU 验证版 smoke-systemd.config（781 =y）逐项 diff：
  缺失项仅工具链（clang/LLD/BTI/randstruct）、QEMU 专属
  （PL011/earlycon/VIRTIO/VIRTIO_BLK）、IKCONFIG；多出项仅
  gcc 工具链项。systemd 相关项全对齐。
- 构建：ACK 6.6.77，aarch64 gcc 13.3，-j2，rc=0。
  Image-nixos-rootfs-systemd-UNVERIFIED 7,311,368 B
  SHA256 79d45421…04e4，image_size 0x750000。
- 三 bug 修复（源自 ROOTFS_QEMU_2026-12-26）：
  ①init 链接校验：`/sbin/init` 绝对符号链接在 initrd
  命名空间恒假，改 readlink 后拼 `/mnt/root$target` 校验，
  echo ONYX-ROOTFS-INIT-CHECK；
  ②initrd bin 补 readlink busybox 链接；
  ③骨架 /bin/sh 缺失：rootfs-skel-systemd 补
  bin/busybox+sh/sleep/echo，新骨架镜像
  onyx-rootfs-skeleton-systemd.ext4 64 MiB
  SHA256 69acc549…262（UUID …0002，原骨架未改）。
- 附带策略定版（QEMU 实证）：外部盘与 loop rootfs 均 rw
  （原 ro 时 systemd machine-id 冻结；外部盘为专用盘）。
  direct 直挂模式保留（默认关，QEMU closure 测试用）。
  initrd initramfs-nixos-rootfs-systemd.cpio.gz 852,617 B
  SHA256 c747799c…6b6，sh -n 过。
- DTB 与原变体逐字相同 4,394 B（dr_mode=host）。
- 整镜像 nixos-rootfs-systemd/boot.img 9,091,072 B
  （768 MiB 上限 1.13%）SHA256 4f41a307…60f，
  静态验收 19/19，布局候选 SAFE（零余量已知）。

## QEMU 复测（virt cortex-a57，overlay 内核仅加 PL011/VIRTIO）

- overlay Image SHA256 059f6e26…e91（770+virtio =y，
  只主机冒烟，不替代变体 Image）。
- 运行一 closure 直挂（snapshot=on，写入不落原镜像，
  serial-qemu-multiuser.log 157 行）：INIT-CHECK
  target=/nix/store/vnavaik0m…/init → SWITCH-ROOT →
  systemd Reached Multi-User System，
  Startup finished 2.869s+8.975s，无 panic/冻结。
- 运行二 loop 骨架层（serial-qemu-loop-skeleton.log）：
  INIT-CHECK → SWITCH-ROOT → ONYX-ROOTFS-SKELETON-INIT
  + alive，证明 /bin/sh 修复与 loop rw 路径。

## 边界

只证明主机 QEMU：systemd 必需集、init 三修、switch_root、
multi-user。USB host 枚举/VBUS、真机落点/GIC/PSCI/
framebuffer/watchdog 未验证。执行前签字项不变：外部盘
UUID 替换与 closure 镜像文件就位、host/gadget 互斥接受、
外部盘 rw 接受、回 Android 路径。UNVERIFIED 禁刷。

## 哈希清单

- Image 79d454216b1af3b8ecd712d83fa7badcbdf4a0c518e40489448b4f48ab0804e4
- config 88085864b158b8bcdbfe3e762e76223dbd7fee7bf88ec1f3591d8d4982ddcdbe
- fragment a2f89e774ac777cab0d157dffab64c08e8a5a91b8c4a50b9244fcd1f04acc872
- initrd c747799c710151378da2b509c560653597fab21e88e90ba448516a110fb675b6
- skeleton 69acc5496566091e24ddf9ba2fd870acabf835a89c250730cda7a3fbaecc9262
- payload.hkub 006b5eaa6692739c0382b1f5a85a737b023ba1eca2dcf1c88d430488588efed2
- boot.img 4f41a30731c18f01e2e18a1f507edf1523255535af8d6fc3aa28e262c2cdb60f
