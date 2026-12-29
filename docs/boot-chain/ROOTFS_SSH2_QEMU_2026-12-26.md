# NixOS rootfs toplevel OpenSSH QEMU 登录修复（2026-12-26）

主机侧，零写入、未上机、产物 UNVERIFIED 禁刷，执行仍 no-go。
研究包攒批未重打包。承接 ROOTFS_SSH_QEMU_2026-12-26.md 的
toplevel OpenSSH 未通阻塞。

## 结论：PASS

- **toplevel OpenSSH 公钥登录通**：QEMU virt + virtio-net
  hostfwd 127.0.0.1:2222→22，systemd 阶段 sshd，
  `onyx@127.0.0.1` 公钥单源（指纹 `SHA256:5/MrK…`）登录
  两次成功：`SSH2_OK / uid=1000(onyx) wheel /
  Linux onyx-minimal 6.6.77+ aarch64`，`sudo -n id` 得
  root。串口日志含 `Accepted publickey for onyx` 与
  `pam_unix(sshd:session): session opened`。
  `systemctl is-system-running` 为 degraded（仅
  systemd-sysctl 失败，sysrq/mmap_rnd_bits 等 sysctl
  在精简内核不存在），不影响 SSH。

## 根因与修复（均须回填变体 config/配置）

1. **内核 config 缺 systemd 必需项（主因）**：冒烟内核
   870 =y 缺 `FILE_LOCKING`（flock ENOSYS）、
   `POSIX_TIMERS`/`HIGH_RES_TIMERS`（dbus-broker
   metrics 断言、logind 异常）、`POSIX_MQUEUE`、
   `FANOTIFY`。症状：sshd 认证通过
   （`pam_acct_mgmt = 0`、`Accepted publickey`）后
   session 阶段连接被关（`login grace time clear
   failed`）。补五项后 881 =y 重编 Image，登录通。
   **真机变体 config 必须补这五项**，与上一轮
   MULTIUSER/SECURITY/NAMESPACES/AUDIT 一并为
   systemd 必需集。
2. **UsePAM 判据**：`onyx`/`root` shadow 均为 `!`
   锁定。`UsePAM=no` 时锁定账号公钥也拒；
   必须 `UsePAM yes`（NixOS 默认即是，冒烟显式写死
   验证）。initrd chroot 手动 sshd 时
   `pam_acct_mgmt = 9`（AUTHINFO_UNAVAIL，userdb
   未就绪）是 initrd 阶段假象，systemd 阶段为 0，
   不要据此改 shadow 为 `*`（实测改 `*` 在
   initrd 阶段同样失败）。
3. **activate /etc**：沿用上一轮 chroot 跑 toplevel
   `activate`（rc=1 仅 modprobe snippet）。注意
   `/etc/ssh/sshd_config`、`/etc/systemd/system`
   为指向 `/etc/static/...` 的绝对 symlink，
   initrd 侧直接 cp/mkdir 会解析到 initrd 自身而
   失败，须 chroot 内操作。
4. **/var/empty + host key 预置**：沿用预建
   `/var/empty`、initrd 预生成 ed25519 一把、
   mask sshd-keygen；本轮另把 sshd_config 过滤为
   只留 ed25519 HostKey + `UsePAM yes` +
   `LogLevel VERBOSE`，消除缺失 rsa/mldsa/ecdsa
   host key 的告警。真机须预置 host key 或只留
   ed25519。
5. **dropbear 占端口**：stage1 dropbear 与 toplevel
   sshd 同占 22 会冲突，本轮去掉 dropbear 与
   sleep，switch_root 直达。真机设计须二选一或
   分端口/分阶段停 dropbear。

## 产物

- 冒烟 Image `artifacts/rootfs-ssh2-qemu-UNVERIFIED/
  Image-rootfs-ssh2-qemu-UNVERIFIED`
  SHA256 `c08d3023…bdf6`（881 =y，只主机冒烟），
  config `smoke-ssh2.config`。
- initrd `initramfs-rootfs-ssh2.cpio.gz`
  SHA256 `f59c5961…e72`（activate + ed25519 host
  key + /var/empty + sshd_config 过滤 + sshd
  debug drop-in 写串口，QEMU 冒烟专用，无私钥）。
- `run-qemu.sh`（virtio-blk snapshot=on 原 closure
  镜像零写入；hostfwd 2222；mask
  sshd-keygen/networkd/usb-gadget），串口日志
  `serial-ssh2.log`。

## 边界

只证明主机 QEMU：activate 填充 /etc、systemd
multi-user、toplevel OpenSSH 公钥登录 + sudo。
不证明 USB gadget NCM、dwc3、真机落点/GIC/PSCI/
framebuffer/watchdog。UNVERIFIED 禁刷，执行 no-go。
