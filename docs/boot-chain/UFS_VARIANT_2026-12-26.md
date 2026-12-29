# UFS 只读变体组装与时钟链评估（2026-12-26）

基于 1052 条目研究包与 STAGE2_REFS_VARIANTS_2026-12-26。
主机侧组装，零写入：未上机、未刷写、未重启、未执行首启。
产物 UNVERIFIED 禁刷。

## 变体（累积于 maxcpus=8 + USB gadget 串口之上）
- config: ufs-readonly.fragment（over onyx-min + usb-gadget）：
  BLOCK/SCSI/BLK_DEV_SD/SCSI_UFSHCD/SCSI_UFSHCD_PLATFORM/
  SCSI_UFS_QCOM/PHY_QCOM_QMP_UFS/EFI_PARTITION 全内建 =y；
  SCSI_UFS_CRYPTO（ICE）关；EXT4/F2FS/VFAT 关，防自动挂载。
  依赖补开 GENERIC_MSI_IRQ/RESET_CONTROLLER/PHY_QCOM_QMP
  （scripts/config 二次 enable 后 olddefconfig，merge 解析顺序
  会丢弃，同 USB 变体记录）。定版 677 个 =y（USB 变体 643）。
  ufs-readonly.config SHA256 cc766c28…d770。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2；
  flex/bison/bc/m4 本地解包工具链，BISON_PKGDATADIR 指向
  解包目录）：Image 4,722,696 B SHA256 43063464…3b1，
  image_size 0x4d0000。
- DTB: ufs-readonly.dtsfrag = usb-gadget.dtsfrag + UFS 节点。
  ufshc@1d84000 qcom,ufshc，reg 四段实测（ufs_mem
  0x1d84000+0x3000 / ice 0x1d88000+0x18000 / mcq_sqd
  0x1da50000+0x2000 / mcq_vs 0x1da40000+0x10），SPI 265；
  ufsphy@1d80000 qcom,ufs-phy-qmp-v4-niobe（stage2 实测更正
  6nmio 口径）reg 0x1d80000+0x2000，phys 引用。
  clocks/regulator/iommu/msi 引用实测齐（STAGE2 文档）但
  **不转写**：tuna-gcc 无 SM8735 驱动表，靠 ABL/U-Boot
  遗留状态，DTS 内已标注。
- initrd: initramfs-ufs-readonly.cpio.gz 852,169 B SHA256
  e33dd09b…d4。diag init 加 UFS 只读枚举段（scsi_host/
  /sys/block sd* size+ro、/proc/partitions 头 20 行，
  dmesg 关键词加 ufs/scsi），**不 mount、不读 userdata
  内容**；保留 ttyGS0 shell 与分页循环。
- bootargs: console=tty0 console=ttyGS0,115200 loglevel=8
  maxcpus=8 panic=0 earlyprintk ignore_loglevel
  printk.devkmsg=on（与 USB 变体同串，未新增变量）。
- 整镜像 6,469,632 B（768 MiB 上限 0.80%）SHA256
  f7db9b1e…ba，DTB 4,777 B d621e262…a5fa，静态验收
  19/19，布局候选 0xa8000000/0xb62e0000 SAFE（零余量已知）。
  产物 artifacts/variants-20261226-UNVERIFIED/ufs-readonly/。

## 时钟链评估（签字项）
- 实测引用：ufshc clocks 指向 clock-controller@100000
  （qcom,tuna-gcc）IDs core 0x73/bus_aggr 0x7/iface 0x72/
  core_unipro 0x7f/core_ice 0x75/tx_lane0_sync 0x7d/
  rx_lane0_sync 0x79/rx_lane1_sync 0x7b，ref_clk 指向 rsc
  clock-controller；resets rst 0x13；regulator vcc/vccq/
  vdd-hba/vccq-parent/vddp-ref-clk 与 ufsphy clocks/
  regulator 均实测（STAGE2 文档，双采一致）。
- 风险：ACK/mainline 无 tuna-gcc（SM8735）时钟表，无对应
  clock/reset/regulator 驱动数据；DTB 不转写引用即驱动
  probe 时拿不到时钟句柄，只能依赖 ABL/U-Boot 已使能的
  遗留状态。ufs-qcom 驱动若在 probe 中复位控制器或
  重新初始化 PHY/clock 链，可能破坏遗留链路：枚举失败
  为轻，重初始化失败影响回 Android 为重（未实测）。
  adopt-running-link 无主线开关，属补丁级改动，不预先实施。
- 判读：本变体只证明主机侧可组装（config 可编译、DTB
  可编译、静态验收过），不证明真机枚举。执行前签字项：
  ①时钟链遗留状态假设接受与否；②回 Android 路径确认；
  ③只读边界（不 mount/fsck/写分区，init 已内建）确认。
  未签字不执行；纯借用组装拦截口径不变（本变体为实测
  地址 + 不转写引用，非借用时钟表）。

## 验收
- firstboot-dryrun 静态验收 19/19，布局两候选 SAFE。
- host-acceptance FORMAL 见下（qemu 缺失 SKIP 不计 pass）。

- host-acceptance FORMAL pass=7 fail=0 skip=1（qemu 缺失 SKIP）。
