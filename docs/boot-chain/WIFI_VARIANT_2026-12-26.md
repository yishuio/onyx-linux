# WiFi 基线变体评估与组装（2026-12-26）

主机侧组装，零写入：未上机、未刷写、未重启、未执行首启。
产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。

## 评估结论（样本口径）

- 芯片 WCN7750 + icnss2/cnss2 + 厂商 `qca_cld3_wcn7750.ko`
  （样本实证，WIFI_BT_FIRMWARE_2026-12-24；本机等同未证）。
- **驱动缺口为硬阻塞**：ACK/mainline ath12k 无 WCN7750
  （仅 WCN7850/QCN9274/QCC2072 等，源码依据
  DRIVER_FEASIBILITY_PHASE2 §2.5）；厂商 qca_cld3/icnss2
  是闭源 .ko 闭包，未内建、未移植。cfg80211/mac80211
  内建只证明无线栈骨架可编译，不产生 wlan 接口。
- 固件供给缺口：WPSS `wpss.mdt/b*`、板文件 `bdwlan*`/
  `bd_o10u.elf`（o10u 区域选择机制未核）、`regdb*.bin`
  在 modem 分区 `image/wcn7750/`（106 文件/21,015,226 B）；
  `WCNSS_qcom_cfg.ini` 在 vendor；MAC 在 persist
  `wlan/wlan_mac.bin`（只读，禁止写 persist，DMS 依赖未知）。
  本变体不打包任何专有固件，Linux 侧供给路径未定
  （只读挂 modem 分区或离线拷贝，均待后续决策）。
- 同 SoC yupei 已实证 icnss2 先启 WPSS 再加载 qca_cld3
  （第三方已验证），onyx 手机侧 MAC/DMS 可能不同，
  不得照抄参数；失败 probe 后 rmmod 有崩内核警告（同上）。

## 变体（累积于 UFS 只读变体之上）

- config: wifi.fragment（over onyx-min + usb-gadget +
  ufs-readonly）：NET/WIRELESS/CFG80211/MAC80211/RFKILL
  全内建 =y；ATH12K 关（无 WCN7750 条目，开了也无用）。
  定版 755 个 =y（UFS 变体 677，NET 栈回拉为主）。
  wifi.config SHA256 59ebbb59…5397。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2；
  bc/flex/bison 本地解包工具链）：Image 6,057,992 B
  SHA256 23bd3038…7aa。
- DTB: wifi.dtsfrag = ufs-readonly.dtsfrag + 样本节点
  `qcom,wcn7750`、`qcom,icnss-direct-link`，均
  **status=disabled**，无 reg/interrupt（live tree 未采
  该节点，不 invent 地址）：不 probe、不启 WPSS。
  DTB 4,940 B。
- initrd: initramfs-wifi.cpio.gz 852,125 B SHA256
  4d1596f3…b2。diag init 加 WiFi 只读诊断段
  （/sys/class/net、/sys/class/ieee80211、platform
  devices wcn/icnss/wpss 过滤、/proc/net/wireless），
  **不关联、不扫描、不写 persist**；保留 ttyGS0
  shell 与分页循环。预期判读：ieee80211 为空、
  无 wlan 接口即与驱动缺口一致，不算回归。
- bootargs 与 UFS 变体同串，未新增变量。
- 整镜像 7,845,888 B（768 MiB 上限 0.97%）SHA256
  5b16402d…ac1，静态验收 19/19，布局候选
  0xa8000000/0xb62e0000 SAFE（零余量已知）。
  产物 artifacts/variants-20261226-UNVERIFIED/wifi/。

## 未关闭 / 后续

- WCN7750 WLAN 驱动路线未定（厂商闭包移植 vs 等上游），
  本变体不解锁 WiFi 功能，只把栈骨架与诊断面备好。
- live tree wcn7750/icnss 节点 reg/interrupt/clock 引用
  未采（只读补采可做，须用户确认那一步）。
- 固件供给、bd 板文件选择、MAC/DMS、WPSS 加载顺序
  均未关闭；功能验证为零，L1 WiFi 判定不变。
