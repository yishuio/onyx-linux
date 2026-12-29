# OpenSSH 五项回填真机变体 config（2026-12-26）

主机侧，零写入、未上机、产物 UNVERIFIED 禁刷，首启仍 no-go。
研究包攒批未重打包。承接 ROOTFS_SSH2_QEMU_2026-12-26.md：
冒烟内核缺 `FILE_LOCKING`/`POSIX_TIMERS`/`HIGH_RES_TIMERS`/
`POSIX_MQUEUE`/`FANOTIFY` 时 sshd 认证通过后 session 阶段断开。

## 回填方式（不覆盖原件）

- 共享 fragment：`artifacts/ssh-backfill-20261226-UNVERIFIED/
  ssh-systemd.fragment`（五项全 =y，SHA256 `1938dfb2…aafd`）。
  后续新变体必须叠加本 fragment 再 olddefconfig 并核五项存活。
- 20 份真机变体 config（variants 17 + all-merge +
  configfs-gadget + usb-net）逐份叠加 fragment 后
  olddefconfig（ACK 6.6.77 conf，rc=0），结果存
  `artifacts/ssh-backfill-20261226-UNVERIFIED/configs/`，
  逐份记录 `backfill-report.json`。原变体 config 未改。
- 回填前：18 份五项全缺；all-merge/configfs-gadget 已有
  `POSIX_MQUEUE`+`FANOTIFY`，缺其余三项。

## 结果：15/20 五项全存活，5 份 POSIX_MQUEUE 受 NET 依赖

| 变体 | =y 前→后 | 五项存活 |
|---|---|---|
| bt/camera/dpu/fingerprint/gpu/modem/nfcvib/powerthermal/sensor/video/wifi | 各 +11 | 5/5 |
| nixos-rootfs-systemd | 765→774 | 5/5 |
| usb-net | 744→759 | 5/5 |
| all-merge / configfs-gadget | 1079→1089 | 5/5 |
| audio 719→728、nixos-rootfs 687→696、touch 684→693、ufs-readonly 677→686、usb-gadget 643→652 | 各 +9 | 4/5 |

- +11/+9 含五项的依赖链自动拉入（olddefconfig 实测，
  非手写猜测）。
- 5 份 4/5 缺的都是 `POSIX_MQUEUE`：Kconfig
  `depends on NET`（init/Kconfig:415），这 5 份无 NET。
  不为凑五项给无网变体强加 NET 栈；SSH 变体本身必有
  NET（usb-net/configfs/nixos-rootfs-systemd 均 5/5），
  不受影响。若将来这些变体要跑 systemd+SSH，先开 NET
  再叠 fragment，五项即全存活。

## 代表重编 + 组装验收 19/19

- all-merge 回填 config（1089 个 =y）增量重编 rc=0：
  Image 10,729,480 B（原 10,659,848 B，+69,632 B），
  SHA256 `341f10a4…c872`，
  `Image-all-merge-ssh-UNVERIFIED`。
- 以 configfs-gadget 同参数组装（同 initrd/DTB fragment/
  bootargs/U-Boot，只换 Image）：整镜像 12,564,480 B
  （768 MiB 上限 1.56%），SHA256 `e7cadf80…57f`，
  静态验收 **19/19**，布局候选 SAFE。
  产物 `artifacts/ssh-backfill-20261226-UNVERIFIED/
  configfs-gadget-ssh/`。
- 构建坑：系统无 bc/flex，bc 用 `~/workspace/tools/
  bc-local/usr/bin`；/tmp tmpfs 512M 会爆，构建须设
  TMPDIR 到 workspace；olddefconfig 须给 CC+LD 否则
  conf 假 rc=1 且依赖链不拉。

## 边界

只证明 config 回填后可编译、组装静态验收过。不证明真机
SSH（dwc3 遗留状态、落点、watchdog 仍未知），UNVERIFIED
禁刷。UsePAM yes / host key 预置 / dropbear 端口三项
配置判据见 ROOTFS_SSH2_QEMU，未在本线重复。
