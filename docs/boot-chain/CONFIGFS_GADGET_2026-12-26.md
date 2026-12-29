# 合并内核 configfs composite gadget（ACM+ECM）组装与 QEMU 冒烟（2026-12-26）

分线，避开 SSH 与补采线文件。主机侧组装，零写入：未上机、
未刷写、未重启。产物 UNVERIFIED 禁刷，研究包攒批。
产物目录 `artifacts/configfs-gadget-20261226-UNVERIFIED/`。

## 为什么 configfs（解 legacy 互斥）
- legacy `g_serial`（ttyGS0）与 `g_ether`（usb0）互斥，
  此前串口/网络只能二选一（USB_NET_VARIANT 已标注）。
- configfs composite 一个 gadget 挂两个 function：
  `acm.usb0` + `ecm.usb0`，串口与网络共存，单 UDC 绑定。
- 合并内核（all-merge，1079 个 =y）已内含全部符号：
  `USB_GADGET/DWC3_DUAL_ROLE/CONFIGFS/CONFIGFS_ACM/
  CONFIGFS_ECM/F_ACM/F_ECM/LIBCOMPOSITE/ROLE_SWITCH/
  CONFIGFS_FS/NET/PACKET/INET` 全 =y，legacy
  `G_SERIAL/USB_ETH` 关（否则抢 UDC）。
  `configfs-gadget.fragment` 是显式契约，
  `configfs-gadget.config` 与 all-merge.config 同源。
- ECM 面向 Linux/macOS 主机；Windows 主机需 RNDIS
  （合并内核 `CONFIGFS_RNDIS` 已 =y，后续单变量加
  `rndis.usb0` function 即可，本变体不预加）。

## init 设计（rootfs/init，sh -n OK）
- 默认 `onyx.usb_role=gadget`：挂 configfs，建
  `usb_gadget/g1`（VID 0x1d6b/PID 0x0104 composite，
  serialnumber 占位 `ONYX-UNVERIFIED` 不用真序列号），
  ECM dev/host MAC 为本地管理地址
  `02:42:00:00:00:02/01`，两 function 链入 `c.1`
  （MaxPower 250），绑 `/sys/class/udc` 第一个 UDC。
- 等 ttyGS0+usb0（10s），usb0 静态 10.42.0.2/24 up
  （无凭据、无 DHCP、无监听，与 usb-net 变体同口径），
  向 ttyGS0 与 console 双打
  `ONYX-GADGET-READY acm=/dev/ttyGS0 ecm=usb0`，
  诊断段后 ALIVE 循环绝不 exit。
- 失败分段标 fail=（configfs-mount/gadget-mkdir/
  udc-bind/no-udc/usb0-up/ttyGS0-missing），不静默。

## 双角色切换判据（单 DWC3，一次一角色）
| 场景 | 判据 | 动作 |
|---|---|---|
| 调试/首启诊断 | 默认（无 cmdline） | gadget：ACM+ECM 绑定 |
| 外部 rootfs 盘 | cmdline `onyx.usb_role=host` | 不绑 gadget，写 usb_role=host，走 storage 路径 |
| 运行时切换 | 明确请求（后续） | 先 `echo "" > UDC` 解绑，再写 `/sys/class/usb_role/*/role`，等重新枚举；超时回滚 gadget |
| 禁止 | — | host 与 gadget 同时绑定；legacy gadget 与 configfs 并存 |
- DTB：`configfs-gadget.dtsfrag` 与 usb-gadget 片段同
  实测地址（ssusb@a600000 SPI 133、hsphy@88e3000），
  仅 `dr_mode` 由 peripheral 改 **otg**（live tree 原值，
  双角色前提）；clocks/iommu 不转写靠遗留状态，
  主未知不变。TYPEC 未开、extcon 无 QCOM 驱动，
  ID/VBUS 自动判角色未证，故角色只由 cmdline 定，
  不自动切换——这是刻意的保守判据。

## 组装（静态验收 19/19）
- kernel：all-merge Image 10,659,848 B `99f1f3bb…7960`；
  initrd 852,525 B `08539c39…d6a6`（busybox 静态 +
  ln/rm applet，cpio newc+gzip -n -9 可复现）。
- bootargs：`console=tty0 console=ttyGS0 loglevel=8
  maxcpus=8 panic=0 earlyprintk ignore_loglevel
  printk.devkmsg=on`（ttyGS0 最后，串口日志优先）。
- DTB 4,390 B `d4b06ce4…a400`；整镜像 12,498,944 B
  （768 MiB 上限 1.55%）`81d52a31…92af`，静态验收
  **19/19**，布局候选 SAFE。产物 `configfs-gadget/`。

## QEMU 冒烟（dummy_hcd 自枚举，PASS）
- 冒烟内核 = 合并 config + PL011/console +
  `USB_DUMMY_HCD/USB_ACM/USB_USBNET/USB_NET_CDCETHER`
  （1110 个 =y，只主机用）：Image 11,005,960 B
  `28a818a2…5bd6`，构建 rc=0（增量，-j2）。
- virt/cortex-a57/2 核/1 GiB，dummy_hcd 同时当
  UDC 与 host：init 绑 `dummy_udc.0` 后主机侧枚举
  `usb 1-1 new high-speed device`，`cdc_acm` 出
  **ttyACM0**、`cdc_ether` 出 **eth0**
  （MAC 02:42:00:00:00:01），gadget 侧 ttyGS0 +
  usb0 10.42.0.2 同时在，`INIT-DONE fail=` 空，
  无 panic。日志 `serial-qemu.log`。
- host 分支复测：`onyx.usb_role=host` 时不绑 gadget，
  `ONYX-USB-ROLE host` 后 INIT-DONE fail= 空。
  日志 `serial-qemu-host.log`。
- 证明范围：configfs 组装逻辑、双 function 共存、
  角色分支。**不证明** onyx DWC3/PHY/clock 遗留状态、
  真机枚举、otg 角色切换硬件路径（dummy 无角色概念）。

## 判读与回滚
- 真机执行时判据：主机见 ACM 串口 + ECM 网卡双设备、
  ttyGS0 有 READY 横幅、usb0 可 ping 10.42.0.2，
  三者齐才算 PASS；只见其一按 fail= 分段定位。
- 回滚：上一成功形态（usb-net 或 usb-serial 变体哈希），
  本变体失败不影响已组装变体记录。
