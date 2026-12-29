# Live tree 只读采集与真实组装（2026-12-26）

用户 2026-12-26 11:13 确认采集。经 Termux 通道（onyx-ssh.sh）只读：
untrusted_app 无权读 /sys/firmware/devicetree/base，su（已授权）只读
逐节点 od 转 hex；零写入，未重启/刷写/fastboot。chosen/bootargs 与
kaslr-seed 跳过不采（只记字段名）；序列号/MAC/IMEI/vbmeta/校准未采。
原始双采件存 backups/live-tree-20261226-private/（700/600），不入研究包。

## 双采一致性
两次独立采集各 595 行，diff 逐字一致，
SHA256 e1c2a33e79cbe4674b453e188667bc042e12cd54a0635571387b95a92c03b424。
字段升「已验证本机（该固件）」。

## 实测值（live tree）
- model: Qualcomm Technologies, Inc. Onyx based on SM8735；
  compatible qcom,tuna-mtp/tuna/tunap-mtp/tunap/mtp
- qcom,msm-id [681,65536,655,65536]；qcom,board-id [8,0]
- GICv3: interrupt-controller@17100000，GICD 0x17100000+0x10000，
  GICR 0x17180000+0x200000，redistributor-stride 0x40000（8 核整除）；
  ITS msi-controller@0x17140000 reg 0x17140000+0x20000（首启省略）
- PDC: interrupt-controller@b220000 qcom,tuna-pdc（首启不带）
- PSCI: soc/psci arm,psci-1.0 method=smc
- MPIDR: 0x0,0x100,0x200,0x300,0x400,0x500,0x600,0x700（8 核，enable psci）
- timer: arm,armv8-timer interrupts PPI 13/14/11/12 flags 0xff08
  （dtb-gen 硬编码已由 10/0xf08 改为实测 12/0xff08）
- memory: 22 段 ABL 切好的可用碎片（合计 15.23 GiB），含一段零大小
  0xd8600000+0（回填剔除并记录）；回填 21 段 verbatim
- reserved-memory: 57 节点 = 46 带 reg + 11 动态 size-only
  （shared-dma-pool 等，无固定地址，首启省略）。
  46 段中 41 段落在可用 memory 之外（已被 ABL 切除，内核分配器
  本就碰不到）；5 段在可用区内回填：qdss_apps 0x82800000+0x2000000、
  ramoops 0xa3500000+0x400000、trust_ui_vm 0xf3800000+0x4400000、
  oem_vm 0xf7c00000+0x3800000、splash 0xfc800000+0x2b00000
  （label=cont_splash_region，回填名 cont-splash）。
  偏差记录：qdss/trust_ui/oem 实测 reusable，dtb-gen 统一 no-map
  （更强，首启安全）；adspslpi 名 @99e00000 但 reg 0x9a300000+0x4080000。
- framebuffer: live tree 无 simple-framebuffer 节点；地址 0xfc800000
  与 splash 实测一致，1280x2772/stride 5120/a8r8g8b8 仍借用控制 DT
  （source=borrowed，--allow-borrowed，DTS 标 BORROWED-UNVERIFIED）
- chosen: stdout-path serial0:115200n8；
  linux,initrd-start 0xb62e0000 / end 0xb7ffe92c（Android 落点参照）
- stage2: ufshc@1d84000 qcom,ufshc reg-names ufs_mem/ice/mcq_sqd/mcq_vs
  (0x1d84000+0x3000, 0x1d88000+0x18000, 0x1da50000+0x2000,
  0x1da40000+0x10) interrupts SPI 265；ufsphy 0x1d80000+0x2000
  qcom,ufs-phy-qmp-v4-6nmio lanes 2；ssusb@a600000 qcom,dwc-usb3-msm，
  dwc3@a600000 snps,dwc3 reg 0xa600000+0xd93c dr_mode otg
  maximum-speed high-speed interrupts SPI 133；
  watchdog hypervisor/qcom,gh-watchdog interrupts <0 0 4>（首启省略）

## 组装与验收（真实采集表）
- collection: artifacts/firstboot-live-UNVERIFIED/collection-live.json
  SHA256 08c7e5d75eea3884b3de9be5249c0673e5495e162817030b76bfa0b7a94d4e51
- dtb-gen gen/verify OK；dtc 1.7.0 编译 DTB 3718 B
  SHA256 c04179fec1d93e576e35fa661bf2008c28df77890e3bd20adb8af522b451f5eb
- firstboot-dryrun（真实模式）：HKUB payload 4,538,368 B
  f523cde381bec220bf63caccbb59fc60d90a65f1917045f7deb536ec398e18f9；
  boot header v1 整镜像 5,089,280 B（768 MiB 上限 0.63%）
  SHA256 196154530769726631499c7f1657635fb1e526920511da16ac48427fc02cf6fd；
  静态验收 19/19 PASS
- 布局验算：候选 0xa8000000 SAFE、0xb62e0000（Android initrd 落点）SAFE；
  0x90000000 UNSAFE（落在 mpss reserved 区、可用 memory 之外，实测数据
  否决旧候选）；kernel image_size 展开贴边 initrd 零余量（已知）
- host-acceptance FORMAL: pass=7 fail=0 skip=1（qemu 本地缺失 SKIP，
  非 PASS）；含静态回归 PASS

## go/no-go
硬缺口 live tree 节点值：关闭（双采一致）。
剩余：ABL ramdisk 实际落点（prevbl 回读，首启观察内）、framebuffer
参数借用、fbcon/watchdog/字体照片校准。
结论：组装就绪，执行仍 no-go，等用户针对首启执行那一步确认。
产物 UNVERIFIED 禁刷，未上机执行。
