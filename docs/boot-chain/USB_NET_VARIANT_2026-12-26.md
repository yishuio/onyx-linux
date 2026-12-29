# USB 网络 gadget 变体组装（2026-12-26）

分线 2，与 rootfs 线并行；产物独立目录
`artifacts/usb-net-20261226-UNVERIFIED/`，未动 rootfs 线文件。
主机侧组装，零写入：未上机、未刷写、未重启、未执行首启。
产物 UNVERIFIED 禁刷。研究包攒批等主线完成再打包。

## 变体（累积于 maxcpus=8 之上，单变量 g_serial -> g_ether）
- legacy g_ether 与 g_serial 互斥：本变体以太网替代串口，
  ttyGS0 不再存在，诊断靠 framebuffer 分页 + usb0 网络。
  如需串口+网络共存须改 configfs composite，另开变体。
- config: usb-net.fragment（over usb-gadget.config）：
  NET/PACKET/INET/NETDEVICES/USB_ETH/USB_ETH_RNDIS 内建 =y，
  USB_G_SERIAL 关。olddefconfig 后 USB_F_ECM/USB_F_RNDIS =y
  （RNDIS 面向 Windows 主机，ECM 为 Linux/macOS 回退），
  DWC3_GADGET peripheral-only 不变。定版 744 个 =y
  （USB 串口变体 643，增量为网络栈）。
  usb-net.config 与 fragment 同目录。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2；
  flex/bison 本地解包工具链）：Image 5,539,848 B
  SHA256 e31b98bb…d82。
- DTB: usb-net.dtsfrag 与 usb-gadget.dtsfrag 逐字相同
  （实测 ssusb@a600000/dwc3 SPI 133、hsphy@88e3000、
  dr_mode=peripheral、high-speed；clocks/iommu/power-domain
  实测齐但不转写，靠 ABL/U-Boot 遗留状态，主未知不变）。
  DTB 4,398 B fb9e94d6…bd0，与 USB 串口变体同哈希。
- initrd: initramfs-usb-net.cpio.gz 852,212 B
  SHA256 86fc9fc5…f4ff。diag init 加 usb-net 段：
  lo up、usb0 静态 10.42.0.2/24 up（无凭据、无 DHCP、
  无默认口令、无服务监听）、ifconfig -a、/proc/net/dev、
  route -n、ping 主机侧 10.42.0.1 三次（主机未配
  10.42.0.1 时无回复属预期，init 内已标注）；
  dmesg 关键词加 dwc3/g_ether/rndis/usb0。
  busybox ifconfig/ping/route applet 实测在静态二进制内。
  sh -n OK，cpio newc + gzip -n -9，owner 0:0。
- bootargs: console=tty0 loglevel=8 maxcpus=8 panic=0
  earlyprintk ignore_loglevel printk.devkmsg=on
  （去 ttyGS0，其余与全核变体同串）。
- 整镜像 7,321,600 B（768 MiB 上限 0.91%）
  SHA256 2c965199…f1df，payload.hkub 6,770,688 B
  dfa1979c…e77b。静态验收 19/19，布局候选
  0xa8000000/0xb62e0000 SAFE（零余量已知）。
  产物 artifacts/usb-net-20261226-UNVERIFIED/usb-net/。

## 判读与边界
- 只证明主机侧可组装（config/DTB 可编译、静态验收过），
  不证明真机枚举。主未知与 USB 串口变体相同：
  PHY/clock 遗留状态、Linux probe 复位控制器风险。
- 网络面：静态私有地址、无凭据、无监听服务；
  执行时主机侧配 10.42.0.1/24 即可 ping 通判读，
  不需要也不应给本变体加 SSH/口令（那是后续单变量步）。
- 回滚：上一成功形态（USB 串口或全核变体镜像哈希），
  本变体失败不影响已组装变体记录。
