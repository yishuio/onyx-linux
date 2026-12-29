# Rootfs switch_root QEMU virt 冒烟（2026-12-26）

主机侧，零写入、未上机、产物 UNVERIFIED 禁刷。避开 WiFi 分线。
研究包 1074 条目版已分享伊蕾娜（queued 送达中，只分享包，
注明工作转「ONYX-LINUX 工作」旁聊）。

## 冒烟内核与 initrd

- 冒烟 Image：nixos-rootfs.config（687 =y）+ PL011/earlycon +
  VIRTIO/VIRTIO_MMIO/VIRTIO_BLK（olddefconfig 后 diff 11 项），
  ACK 6.6.77，clang 23.1.8 LLVM=1（VM 重启后 /tmp 工具丢失，
  aarch64 binutils/QEMU 8.2.2 deb 本地解包重下；llvm-* 以
  aarch64-linux-gnu-* shim），rc=0，5.6 MiB，SHA256
  `b044ddb10aa20fe33498ddcba0fd1d78c1b5ff348221e295a7d20dc42fa1be5c`。
  只主机冒烟，不替代变体 Image。
- initrd：rootfs-initrd 副本修两 bug 后重打包 SHA256
  `4de38471b191b005bdf69522affec09525bba3ccd47226baa698fff751cd477b`：
  ①`/sbin/init` 绝对符号链接（-> /nix/store/…/init）在 initrd
  命名空间 `[ -x /mnt/root/sbin/init ]` 恒假，改 readlink 后
  拼 `/mnt/root$target` 校验并 echo ONYX-ROOTFS-INIT-CHECK；
  ②initrd bin 缺 readlink applet 链接，补 busybox 链接。
  另加 `onyx.rootfs_direct=1` 直挂模式（closure 镜像整盘
  attach 时 mount --move）。**变体 init 原件未改，上述两修
  须回填变体 initrd 后重组装新哈希。**
- 骨架 rootfs bug：onyx-rootfs-skeleton.ext4 的 /sbin/init
  脚本解释器 /bin/sh 不存在（骨架无 /bin），switch_root 后
  exec 必失败。冒烟用修复副本（补 busybox+sh/sleep/echo
  链接）`onyx-rootfs-skeleton-fixed.ext4` SHA256
  `96680d0ae5c26105a356e72ebb9e14436d0e04d4685d9d8ee23b96a4f6e8da82`，
  外部盘镜像（256 MiB ext4，UUID
  11111111-2222-3333-4444-555555555555，内含
  /onyx-rootfs.ext4）SHA256
  `47efde8f18243f666ba6a6b51b2bbdb7095fcc463ac05fe67ae465defc2ba734`。

## 运行一：loop 文件层（PASS）

QEMU virt cortex-a57，virtio-blk-device（if=virtio 在 virt
上不建 mmio 设备，须 -device virtio-blk-device），外部盘
readonly attach。串口 `serial-loop.log`：

- `ONYX-ROOTFS-INIT-START` → findfs UUID 命中 /dev/vda →
  ext4 ro 挂载 → loop ro 挂 /onyx-rootfs.ext4 →
  `ONYX-ROOTFS-INIT-CHECK` → `ONYX-ROOTFS-SWITCH-ROOT
  dev=/dev/vda` → `ONYX-ROOTFS-SKELETON-INIT` + alive 循环。
- 证明：UUID 找盘/ext4/loop/switch_root 逻辑在 QEMU 成立。
  不证明 USB host 枚举/VBUS、真机落点、systemd。

## 运行二：真实 closure 直挂（switch_root 成立，systemd 卡 cgroup）

closure2 镜像（4 GiB，UUID 5834263f-…，readonly+snapshot）
直挂，`onyx.rootfs_direct=1`。串口 `serial-closure.log`：

- INIT-CHECK target=/nix/store/vnavaik0m…/init →
  SWITCH-ROOT → `systemd[1]: System time advanced…` →
  `Failed to mount cgroup2 … No such file or directory` →
  `Failed to mount API filesystems. Freezing execution.`
- 根因：变体 config 无 CGROUPS/NAMESPACES/SECCOMP/
  BPF_SYSCALL/AUTOFS 等 systemd 必需项。**真机变体 config
  须补 systemd 必需集，否则 switch_root 后 systemd 冻结。**
- 补集构建中：加 CGROUPS+子系统（ACK cgroup-defs
  android_backport_reserved 静态断言要求子系统数足够，
  须 MEMCG/CPUSETS/CGROUP_PIDS/BPF 等齐开）、NAMESPACES、
  SECCOMP、BPF_SYSCALL、AUTOFS、INOTIFY/SIGNALFD/TIMERFD、
  FHANDLE、KEYS 等（724 =y 起），重跑待结果（见文末追加）。

## 边界

只证明主机 QEMU switch_root 逻辑与 systemd 启动到 API
文件系统挂载点；USB host、UFS、framebuffer、真机
GIC/PSCI/落点/watchdog 均未验证。执行仍 no-go，
UNVERIFIED 禁刷。

## 追加：systemd 必需集补齐后 multi-user（PASS）

- 补集内核：上节必需集 + NET/PACKET/UNIX/INET（netlink
  ENOSYS 修复），781 =y，clang LLVM rc=0，
  `Image-rootfs-qemu-systemd-UNVERIFIED` SHA256
  `c90d55d4e79ac3c3e50266879a944656ff296941b9092f1f558d8ad7c54d01d2`，
  config `smoke-systemd.config`。中间版（无 NET、ro 挂载）
  systemd 262.2 已运行但卡 machine-id 只读 /etc +
  netlink ENOSYS 冻结（serial-closure-systemd.log）。
- initrd 终版 SHA256
  `f2f2f2950fa010a4df35e5b1f023bbd10ec5c401c72e943936c175d114155a48`
  （直挂改 rw，QEMU snapshot=on 写入不落原镜像；
  loop 层 ro 保持。变体回填时外部盘层保持 ro、
  rootfs 层须 rw 或预置空 machine-id，二选一签字）。
- 运行三（serial-closure-systemd2.log，156 行）：SWITCH-ROOT
  → systemd 262.2 → machine ID 初始化 → Reached System
  Initialization / Basic System / **Multi-User System** /
  Graphical Interface，`Startup finished in 1.670s (kernel)
  + 4.903s (userspace)`。无 panic。default.target 缺失
  回退 graphical（toplevel 配置待修，不阻塞冒烟）。
- 结论：closure 完整、switch_root 逻辑、systemd 必需
  config 集三者在 QEMU virt 成立。真机仍须：变体 config
  补 systemd 必需集、init 两修回填、rootfs rw/machine-id
  策略、USB host 枚举。UNVERIFIED 禁刷，执行 no-go。
