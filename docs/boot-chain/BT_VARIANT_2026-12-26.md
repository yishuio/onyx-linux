# 蓝牙基线变体评估与组装（2026-12-26）

主机侧组装，零写入：未上机、未刷写、未重启、未执行首启。
产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。

## 评估结论（样本口径）

- 芯片 WCN7750 orne 蓝牙，OF compatible `qcom,wcn7750-bt`
  与 dtbo 实测一致（L2_BLUETOOTH_PREP_2026-12-25；
  本机 live tree 节点未采）。
- **btqca 草案未应用**：`patches-draft/btqca-wcn7750-orn.md`
  新增 `QCA_WCN7750=11` + orn 模板
  （`qca/ornbtfw%02x.tlv` / `qca/ornnv%02x.bin`），
  2026-12-25 独立副本编译/modpost/.ko 验证通过
  （BTQCA_WCN7750_BUILD），但**八轨 load_uA=0 TODO
  阻塞启用**（BTQCA_LOAD_UA_RECHECK：填 0 与上游
  现行方向一致，运行时未证）。本变体内建的是
  未打草案的 stock BT_QCA/HCIUART_QCA，不含
  WCN7750 条目，预期不 probe、不加载固件。
- 固件供给缺口：BTFM 分区 `image/` 67 文件，
  orne 1.0 套 `ornbtfw10.tlv` 121,827 B /
  `ornnv10.bin` 9,928 B（btqca TLV 路径用 `.tlv`，
  勿混 `.mbn` 133,803 B）；`hmt*20` 禁用不变
  （WIFI_BT_FIRMWARE_2026-12-24）。本变体不打包
  任何专有固件，`/lib/firmware/qca/` 供给路径未定。
- 原厂 bluetooth/btqca .ko 在签名假设 (a) 下被拒载，
  L2 路线为候选自建件（L2_BLUETOOTH_PREP §3）；
  本变体全内建不依赖模块签名面。

## 变体（累积于 WiFi 变体之上）

- config: bt.fragment（over wifi）：BT/BREDR/LE/
  HCIUART/HCIUART_QCA/BT_QCA/RFKILL 全内建 =y；
  SERIAL_DEV_BUS=y 为 HCIUART_QCA 的 serdev 前置
  （首轮缺失被 olddefconfig 静默丢弃，已补）。
  定版 780 个 =y（WiFi 变体 755）。
  bt.config SHA256 2613ef61…53。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2；
  构建中途 VM 重启丢失交叉 gcc，系统恢复后增量续建
  完成）：Image 6,461,448 B SHA256 f12aa187…8f8。
- DTB: bt.dtsfrag = wifi.dtsfrag + 样本节点
  `qcom,wcn7750-bt`，**status=disabled**，无
  UART/GPIO/supply 引用（live tree 未采该节点，
  不 invent）：不 probe、不启 HCI。DTB 5,012 B。
- initrd: initramfs-bt.cpio.gz 852,200 B SHA256
  a17ae9e6…9f1。diag init 加蓝牙只读诊断段
  （/sys/class/bluetooth、platform devices bt 过滤、
  /sys/bus/serial/devices），**不加载固件、不开 HCI**；
  保留 ttyGS0 shell 与分页循环。预期判读：
  bluetooth 类为空即与草案未应用一致，不算回归。
- bootargs 与 WiFi 变体同串，未新增变量。
- 整镜像 8,239,104 B（768 MiB 上限 1.02%）SHA256
  9cc1181c…207，静态验收 19/19，布局候选
  0xa8000000/0xb62e0000 SAFE（零余量已知）。
  产物 artifacts/variants-20261226-UNVERIFIED/bt/。

## 未关闭 / 后续

- btqca 草案应用与 load_uA 定版未做，蓝牙功能
  验证为零，L2 判定不变。
- live tree wcn7750-bt 节点 UART/GPIO/八轨 supply/
  max-speed/BD 地址来源未采（只读补采可做，
  须用户确认那一步）。
- 固件供给布局、setup 分支推断（disable-soc-logging
  等）均未关闭。
