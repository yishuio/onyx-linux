# 全变体累积合并内核评估组装（2026-12-26）

> UNVERIFIED 禁刷，未上机，零写入。研究包攒批未重打包。
> 目的：把今日各变体 fragment + systemd 必需集合并成一个
> 日常候选内核 config，冲突单列并给出合并口径；只证
> 主机侧可合并、可编译，不证任何驱动在 onyx 上绑定。

## 合并输入（18 份 fragment，按序）

min（onyx-min）→ usb-gadget → ufs-readonly → touch →
audio → wifi → bt → nfcvib → sensor → camera → gpu →
dpu → modem → powerthermal → fingerprint → video →
usb-net → nixos-rootfs+systemd（含 systemd 必需集回填：
CGROUPS/MEMCG/CPUSETS/CGROUP_*/BPF_SYSCALL/SECCOMP/
AUTOFS/INOTIFY/SIGNALFD/TIMERFD/EVENTFD/FHANDLE/KEYS/
TMPFS ACL+XATTR/NET/PACKET/UNIX/INET）。

合并脚本解析全部符号，后者覆盖前者；共 211 个符号
（193 =y、17 =n、1 字符串），冲突 11 个（见下）。
产物 `artifacts/all-merge-20261226-UNVERIFIED/`：
`all-merge.fragment`（SHA256 `ab48ad08…002`）、
`conflicts.txt`（`d08aa7d2…bb`）、`all-merge.config`
（`3f6eb988…44`）、`Image-all-merge-UNVERIFIED`。

## 冲突单列与合并口径

| 符号 | 冲突链 | 合并口径 |
|---|---|---|
| NET | min=n → wifi/usb-net/systemd=y | y（日常内核需要网络） |
| USB_SUPPORT | min=n → usb-gadget=y | y |
| BLOCK | min=n → ufs=y | y |
| SOUND | min=n → audio=y | y |
| USB_GADGET | gadget=y → rootfs=n | **y**（见 USB 角色） |
| USB_DWC3_GADGET | gadget=y → rootfs=n | n，改双角色 |
| USB_DWC3_HOST | rootfs=y | n，改双角色 |
| USB_G_SERIAL | gadget=y → usb-net/rootfs=n | n，改 configfs |
| USB_ETH | usb-net=y | n，改 configfs |
| EXT4_FS | ufs=n → rootfs=y | **y**（rootfs 镜像 ext4；UFS 只读枚举不变，仍不自动 mount 内部存储） |
| MEDIA_CAMERA_SUPPORT | camera=y → video=n | **y**（相机与编解码共存，video 关它只是当时单变量裁剪） |

### USB 角色合并（关键决策）

三条变体互相排斥：gadget 串口（peripheral-only +
legacy g_serial）、USB 网络（legacy g_ether，与
g_serial 互斥）、rootfs 外部存储（host-only，gadget
全关）。合并口径：`USB_DWC3_DUAL_ROLE=y` +
`USB_GADGET=y` + configfs gadget
（`USB_CONFIGFS` + ACM/SERIAL/ECM/RNDIS），legacy
g_serial/g_ether 均关。这样 host 存储与 gadget
串口+网卡在同一内核共存，运行时由 configfs 组装
复合 gadget、由 dr_mode/角色切换决定方向。
**代价/未知**：configfs 组装脚本未写、ttyGS0 与
usb0 的 init 逻辑需按 configfs 重做；双角色在
onyx DWC3 上的角色切换未实测，遗留状态假设不变。
首启仍用单变量变体，本合并内核不替代首启镜像。

### systemd 合并补项

在 nixos-rootfs-systemd.fragment 必需集之外补：
NAMESPACES/UTS_NS/IPC_NS/PID_NS/NET_NS（服务沙箱）、
POSIX_MQUEUE、FANOTIFY、DEVPTS_MULTIPLE_INSTANCES，
及前置 MULTIUSER（tinyconfig 种子默认关，不开则
namespace 符号被 Kconfig 静默丢弃——合并时实测抓到）。
USER_NS 未开（攻击面，待单独评估）。MODULES/EFI/PCI/
CPU_IDLE 保持关（与 min 口径一致，systemd 不需要）。

### Kconfig 静默丢弃核对

fragment 193 个 =y 中，olddefconfig 后未生效：
USB_PHY、SND_SOC_QCOM_SDW、VIDEO_V4L2、V4L2_CCI_I2C
（四者在原变体 config 中同样不存在，属无提示/
select-only 符号，非合并引入）；USB_ETH_RNDIS
（USB_ETH 关的预期结果，RNDIS 改走 configfs）。
其余全部生效。

## 构建与静态验收

- 方法：VM 重启后 flex/bc 缺失，fresh tinyconfig
  无法生成；改以最累积的 video 变体 build 目录为
  种子，merge_config 合并 all-merge.fragment +
  olddefconfig 后增量构建。bc/flex 用 Ubuntu noble
  deb 本地解包（bc 1.07.1 `cb85d592…`、flex 2.6.4
  `c5604f55…`，未装系统）。ACK 6.6.77，gcc 13.3，
  `-j2`，构建 rc=0，warning 0。
- config：**1079 个 =y、0 模块**（今日各变体
  514–929 个 =y，合并后为全集）。
- Image **10,659,848 B**，SHA256 `99f1f3bb…960`；
  arm64 头 magic `ARMd`、text_offset=0、
  image_size=11,075,584 B（10.56 MiB）；占 768 MiB
  上限 1.32%，布局预算内（未做整镜像组装，
  DTB/initrd 沿用各变体，未合并 DTB 节点）。
- 关键符号实测在 config：DWC3_DUAL_ROLE、
  USB_CONFIGFS_ACM/ECM/RNDIS、EXT4_FS、
  MEDIA_CAMERA_SUPPORT、CGROUPS、SECCOMP、
  NAMESPACES 全 =y；G_SERIAL/USB_ETH 关。

## 未关闭

- DTB 未合并：各变体样本节点仍分散在各自 dtsfrag，
  合并 DTB 需另一步（节点多为 disabled 样本级）。
- configfs gadget 组装 init 未写；双角色切换、
  全部驱动绑定、systemd 在此内核上启动均未实测
  （systemd 必需集源自 QEMU virt PASS，非 onyx）。
- 本内核是日常候选全集，不是首启镜像；首启单变量
  顺序与门禁不变，执行仍等用户确认那一步。
