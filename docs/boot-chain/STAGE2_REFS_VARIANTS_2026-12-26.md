# Stage2 引用补采与变体组装（2026-12-26）

用户说继续。主机侧推进，零写入：经 Termux 通道 su 只读补采
USB/UFS 引用，双采 diff 逐字一致；未刷写/fastboot/写分区/重启，
未执行首启。原始件存 backups/live-tree-stage2-20261226-private/
（700/600，不入研究包；敏感字段未采）。

## 补采（双采一致升已验证本机该固件）
- 主采各 2028 行 SHA256 c479ddda…f1f；目标节点采各 28 行
  SHA256 eb6773df…ee。phandle 图 1897 节点本地解析引用目标。
- USB: ssusb@a600000 qcom,dwc-usb3-msm reg 0xa600000+0x100000 /
  0x1fc6000+0x4 (core_base/tcsr_dyn_en_dis)；clocks 指向
  clock-controller@100000 (qcom,tuna-gcc, reg 0x100000+0x1f4200)
  IDs core 0x82/iface 0x10/bus_aggr 0x8/utmi 0x84/sleep 0x87；
  resets 同控制器 core_reset 0x14；USB3_GDSC-supply ->
  qcom,gdsc@139004；extcon -> qcom,msm-eud@88e0000；
  interconnects -> interconnect@16e0000/1600000/24100000；
  interrupts-extended: GIC SPI130 + PDC b220000 三线。
  dwc3@a600000 snps,dwc3 reg 0xa600000+0xd93c SPI133 dr_mode otg
  maximum-speed high-speed；iommus -> apps-smmu@15000000
  (qcom,qsmmu-v500 reg 0x15000000+0x100000) SID 0x40；
  usb-phy -> hsphy@88e3000 (qcom,usb-snps-eusb2-phy, reg
  0x88e3000+0x154/0x88e2000+0x4/0xc278000+0x4, clocks
  ref_clk_src/ref_clk, phy_reset 0x10) + usb_nop_phy
  (usb-nop-xceiv)；ssusb 无 phys 属性（引用在 dwc3 usb-phy）。
  port endpoint -> pmic_glink ucsi connector。
- UFS: ufshc@1d84000 clocks 同 tuna-gcc IDs core 0x73/bus_aggr
  0x7/iface 0x72/core_unipro 0x7f/core_ice 0x75/tx_lane0_sync
  0x7d/rx_lane0_sync 0x79/rx_lane1_sync 0x7b，ref_clk ->
  rsc clock-controller；resets rst 0x13；iommus -> apps-smmu
  SID 0x60；msi-parent -> ITS 0x17140000；phys -> ufsphy_mem
  @1d80000。regulator: vcc -> rpmh ldob12 (pmxr2230-l12)、
  vccq -> ldof3 (pm_v8f-l3)、vdd-hba -> gdsc@177004、
  vccq-parent -> smpb2、vddp-ref-clk -> ldob5。
  ufsphy compatible 实测 qcom,ufs-phy-qmp-v4-niobe（更正此前
  文档 6nmio 口径，以 live tree 为准）；clocks ref_clk_src/
  ref_aux/qref/rx/tx symbol mux+phy；vdda-phy ldof1、
  vdda-pll ldob4、vdda-qref ldob2、vdd-phy-gdsc gdsc@19e000。
- 结论：USB phy/iommu/clocks、UFS clocks/regulator 引用缺字段
  关闭（实测）；时钟链驱动数据（tuna-gcc）主线/ACK 无 SM8735
  表，组装仍靠遗留状态，UFS 步组装前须时钟链评估签字不变。

## 变体一 maxcpus=8（单变量 bootargs）
同 kernel/initrd/DTB/u-boot，仅 bootargs maxcpus=1->8。
firstboot-dryrun 新增 --bootargs/--dts-append。
整镜像 5,089,280 B SHA256 4c49c362…a72，静态验收 19/19，
布局候选 0xa8000000/0xb62e0000 SAFE（零余量已知）。
产物 artifacts/variants-20261226-UNVERIFIED/maxcpus8/。

## 变体二 USB gadget 串口（config+DTB+bootargs+init）
- fragment usb-gadget.fragment：PINCTRL/GPIOLIB/ARCH_QCOM +
  USB/USB_GADGET/DWC3/DWC3_GADGET/DWC3_QCOM/G_SERIAL/
  SNPS_EUSB2 PHY，peripheral-only 无 host/storage/net。
  merge 后须 scripts/config 二次 enable ARCH_QCOM/
  DWC3_QCOM/SNPS_EUSB2 再 olddefconfig（merge 内解析顺序
  会丢弃，已记录）；定版 643 个 =y（基线 514）。
- DTB: usb-gadget.dtsfrag 实测地址，dr_mode peripheral，
  usb-phy hsphy+nop，clocks/iommu 引用不转写（无驱动数据，
  靠遗留状态，主未知）。
- bootargs: console=tty0 console=ttyGS0,115200 其余不变
  （ttyGS0 最后为主控制台）。
- initrd: diag init 加 ttyGS0 shell 循环（无 getty applet，
  sh 重定向，非阻塞）+ dmesg 关键词 usb/dwc3/ttyGS；
  initramfs-usb-serial.cpio.gz 852,129 B SHA256 31444195…d99。
- 内核构建 rc=0（aarch64 gcc 13.3，-j2；flex/bison/bc/m4
  Ubuntu noble deb 本地解包未装系统）：Image 4,177,928 B
  SHA256 b810983e…dc5，image_size 0x450000。
- 整镜像 5,945,344 B（768 MiB 上限 0.74%）SHA256
  8cb043b2…971，DTB 4,398 B fb9e94d6…bd0，静态验收 19/19，
  布局候选 0xa8000000/0xb62e0000 SAFE（零余量已知）。
  产物 artifacts/variants-20261226-UNVERIFIED/usb-gadget/。
- host-acceptance FORMAL pass=7 fail=0 skip=1（qemu 缺失 SKIP）。
产物 UNVERIFIED 禁刷，未上机。
