# NixOS rootfs SSH 登录 QEMU 验证（2026-12-26）

主机侧，零写入、未上机、产物 UNVERIFIED 禁刷，执行仍 no-go。
研究包攒批未重打包。避开全变体合并线。

## 结论

- **dropbear 密钥登录 PASS**：QEMU virt + virtio-net 用户网
  （hostfwd 127.0.0.1:2222→guest:22），initrd 阶段 chroot
  进真实 closure rootfs 跑 dropbear 2026.95，主机以公钥单源
  （`nixos/hosts/onyx-minimal/authorized-keys.txt`，指纹
  `SHA256:<redacted>`）对应
  私钥登录 root 成功：`SSH_OK / uid=0(root) /
  Linux 6.6.77+ aarch64`。串口日志
  `artifacts/rootfs-ssh-qemu-UNVERIFIED/serial-ssh6.log` 含
  `Pubkey auth succeeded for 'root' with ssh-ed25519 key
  SHA256:5/MrK… from 10.0.2.2`。
- **toplevel OpenSSH 登录未通（新阻塞，已定位到层）**：
  systemd 阶段 sshd.service 能 Started，但连接在 banner 前
  被关；手动 `sshd -ddd` 显示 privsep 子进程在
  `PAM: initializing for "onyx"` 后退出，`UsePAM=no` 与
  `Sandbox=none` 均不恢复。guest 内自连同样 reset，
  排除 slirp/hostfwd。真机变体 config 与 NixOS 配置须继续
  排查 PAM/privsep 与内核 config 的组合，未通前 SSH 通道
  以 stage1 dropbear 为准。

## 过程抓修（均须回填变体/配置）

1. **/etc 未激活**：busybox initrd 绕过 NixOS systemd-initrd，
   switch_root 后 /etc 只有 machine-id，sshd_config、用户、
   authorized_keys.d 全缺，sshd 静默失败。initrd 副本在
   switch_root 前 chroot 跑 toplevel `activate`
   （rc=1，仅 modprobe snippet 因 MODULES 关失败，
   users/etc snippet 已完成），/etc 填充后 hostname 变
   onyx-minimal、出现登录提示。**变体 initrd 必须补
   activate 或改用 NixOS systemd-initrd，否则 multi-user
   是空壳。**
2. **systemd 必需集再补**：冒烟内核（781 =y）基础上加
   NETDEVICES/VIRTIO_NET/IP_PNP_DHCP（QEMU 专属）、
   MULTIUSER/SECURITY（缺时 journald 等
   `Failed to drop capabilities: Function not implemented`）、
   NAMESPACES 全家 + AUDIT，终版 870 =y。真机变体
   config 至少须补 MULTIUSER/SECURITY/NAMESPACES/AUDIT，
   否则激活后大量 unit 失败。
3. **/var/empty 缺失**：sshd -t 报
   `Missing privilege separation directory: /var/empty`，
   initrd 副本预建后 sshd -t rc=0。
4. **host key 生成慢**：sshd-keygen 生成 RSA4096 等四把
   钥匙，TCG cortex-a57 下数分钟未完成，sshd 被
   After=sshd-keygen 挡住。冒烟用 initrd 预生成 ed25519
   一把 + mask sshd-keygen。真机须预置 host key 或只留
   ed25519 并评估首启时长。
5. **networkd 刷地址风险**：networkd 只匹配 usb*，
   virtio eth0 靠内核 ip=dhcp 得 10.0.2.15；冒烟 mask
   systemd-networkd/onyx-usb-gadget 隔离变量。真机
   gadget 地址 172.16.42.1/24 路径未受此验证。

## 产物

- 冒烟 Image `Image-rootfs-ssh-qemu-UNVERIFIED`
  SHA256 `f4359b0c…808d`（870 =y，只主机冒烟，
  不替代变体 Image），config `smoke-ssh.config`。
- initrd `initramfs-rootfs-ssh.cpio.gz`
  SHA256 `034b89d4…318c3`（activate + ed25519 host key +
  /var/empty + dropbear 通道，QEMU 冒烟专用，
  内含公钥单源副本，无私钥）。
- 运行脚本 `run-qemu.sh`（virtio-blk snapshot=on，
  原 closure 镜像零写入；virtio-net user hostfwd；
  mask sshd-keygen/networkd/usb-gadget）。
- QEMU 8.2.2 deb 本地解包于
  `artifacts/rootfs-ssh-qemu-UNVERIFIED/tools/`。

## 边界

只证明主机 QEMU：virtio-net DHCP、dropbear 公钥登录、
activate 填充 /etc、systemd multi-user + 登录提示。
不证明 USB gadget NCM、dwc3、真机落点/GIC/PSCI/
framebuffer/watchdog、OpenSSH 登录。UNVERIFIED 禁刷，
执行 no-go。
