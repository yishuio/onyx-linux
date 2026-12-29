# 伊蕾娜补线结论落盘：网络用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。WiFi L1 预备、基带只读枚举六门、语音/IMS/紧急呼叫排除分级不变，不改 UKI v4 绑定、不阻塞真机三步。本文与既有 WiFi/蓝牙/基带/GNSS/VoLTE/eSIM 深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）网络用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 793 条目版为基准核对；只核查、未提交任何东西。已补传感器、电源用户态深查两线，与相机用户态维持三线并行。注（转达）：WiFi/BT 芯片未确认、疑 WCN786x 不升级，kera 不套——本地口径优先，见本地对照。

## 1. 结论先行

- 【推断（转达）】网络用户态非瓶颈，墙在芯片、ath12k board data 固件、QRTR、IPA、EFS、IMS、音频。
- 【已验证（转达）】NetworkManager 默认 wpa_supplicant，iwd 为 experimental；生态以 NM+wpa 为准。
- 【已验证（转达）】ModemManager 为 MSSS 单活跃、切主槽，非 DSDS/DSDA。
- 【查不到（转达）】拆解丝印、PCI ID、固件名、VoLTE 成功记录、WCN7861 BT 合并状态。
- 【推断（转达）】验收分开：USB → WiFi 扫描连接 → 蜂窝 → 短信 → 语音；首里程碑不设网络门。
- 本地对照：无线芯片本地样本已定 **WCN7750**（BTFM 版本串、`qcom,wcn7750-bt` 实测），走 icnss2 集成路径、PCIe disabled，ath12k 无 7750 条目；转达「疑 WCN786x/FC7800」推断不采信，不得称芯片未知。WiFi 闭包基线 75 件、固件五件未决、R-070 供给未满足不变；蓝牙 orn*10 供给已闭、hmt*20 禁用、btqca 草案 load_uA=0 TODO 不变。

## 2. WiFi 管理

- 【已验证（转达）】NM 1.58 中 iwd 为 experimental 委托、autoconnect 行为不同，两守护进程不得同管一接口。
- 【已验证（转达）】iwd 漫游阈值与 NM+wpa bgscan 行为不同；弱信号省电、锁 BSSID 排障路径不同。
- 【已验证（转达）】powersave 旧语义只在 wpa 侧；WoWLAN 上游支持 ≠ 启用 ≠ 实测，有 s2idle 冷启死案例。
- 【已验证（转达）】随机 MAC 在 NM+iwd 下可静默失效、须在 iwd 侧配置；热点 wpa AP 与 iwd 等价性【查不到】。
- 【已验证（转达）】6 GHz 支持、MLO 在 wpa 侧更全，iwd EHT【查不到】；WCN7850 MLO 回归时锁 5 GHz。
- 【已验证（转达）】WCN7850 缺 amss/m3/regdb/board-2 任一即无接口，错配表现为 5 GHz 消失、易误导排障。
- 【已验证（转达）】pmOS/NixOS 以 NM+wpa 为准，SteamOS 回退 wpa，iwd 维护停滞。
- 【推断（转达）】基线 NM+wpa：扫描、随机 MAC stable、powersave、shared 热点。
- 本地对照：本地 WiFi 固件五件仍 MISSING、`config.ini` 降为日志文案残留，WPSS/PAS 链结构已证、PAS/TZ 接受度未验；用户态基线只登记，WiFi L1 预备、suspend 默认禁用、WoWLAN 未立项不变。转达 board-2 错配经验只作排障参考，不套 WCN7750 固件选份。

## 3. 蜂窝

- 【源码依据（转达）】MM qcom-soc 走 QRTR + IPA + libqrtr + udev tag，内置 modem 走 QRTR 非 MHI。
- 【已验证（转达）】NixOS 启用 MM 不证明 qcom 探测成立，须核构建与 udev 规则。
- 【已验证（转达）】s2idle indication 不唤醒、睡过电话，补丁仍 RFC。
- 【源码依据（转达）】IPA rmnet QMAP；8550/8650 binding 后 compatible【查不到】，多 PDN 讨论中。
- 【已验证（转达）】SM8150 旧链不可外推；APN bearer 齐全。
- 【推断（转达）】验收顺序 QRTR → MM → IPA → bearer。
- 本地对照：本地基带闭包 77 件、MODEM-FW 530 文件在册但供给≠可打包，`CONFIG_QRTR` 未设，pin 内 modemmanager 1.24.2/libqmi 1.38.0 求值级、pd-mapper 不在、`rmtfs` 命中 0 不构成引入授权；NV 写面未定版、只读枚举六门未满足，移动数据后置不变。转达验收顺序只登记，不绕过 PAS/守护进程/NV 门禁。

## 4. 短信、语音、GNSS、eSIM

- 【源码依据（转达）】Calls/Chatty UI 成熟，瓶颈在 IMS 与音频路由。
- 【已验证（转达）】81voltd 内置 IMS 为必需且有缺陷，OpenIMSd 在研。
- 【已验证（转达）】imsd 用户态 Fairphone 6 验证、与内置路线互斥，8550 后【查不到】。
- 【推断（转达）】短信先于语音；IMS PDN + 音频路由，q6voice 重构中。
- 【源码依据（转达）】MM LOC GNSS → GeoClue，启用 ≠ 可用。
- 【已验证（转达）】lpac 走 QMI eSIM；onyx eUICC【查不到】，双 Nano 前提。
- 本地对照：**语音/IMS/紧急呼叫排除分级不变**，imsd/81voltd 只登记远期候选不立项；H-PD-2 BLOCKED、音频 L2 OUT 前置链全未证。eSIM 本地口径为转达已核查中国版 25053RT47C 与国际版均双 Nano、无 eSIM（本地未独立复核），不发 UIM 身份类请求、profile 写面未定版不接入。GNSS 不提前立项，LOC 不绕过六门。

## 5. EFS / SSR 与身份

- 【源码依据（转达）】modemst/fsc/fsg 经 rmtfs，拒 fsg 为 fatal、无 rmtfs 死亡；只读 shadow。
- 【已验证（转达）】SSR 默认关、商用开。
- 【查不到（转达）】crash 全链自动恢复；WWAN 睡眠不可靠。
- 【推断（转达）】恢复路径单独测试。
- 【已验证（转达）】persist 唯一 MAC，modemst 丢失不可恢复，IMEI unknown 拒注册。
- 【推断（转达）】身份写入不能假设自愈；只读影子 NV 不持久化，双写一致，MAC/BT/USB 分别验收。
- 本地对照：**B 集五分区（persist/modemst1/modemst2/fsg/fsc）已加密上云、Drive 回读与恢复演练哈希一致**，不得称未备份；残余为手机 B 集明文待删、口令 VM 单副本、userdata 核心集未采。转达「modemst 丢失不可恢复」与本地备份门同向，不构成 NV 写面授权，rmtfs 引入仍须单独定版。

## 6. 芯片与双卡（转达口径，本地修正）

- 【查不到（转达）】丝印、PCI、固件名，7861 直接证据只有低质论坛帖。
- 【已验证（转达）】规格 WiFi 7、BT 5.4、双 Nano；简报不给型号，BT 版本不可反推芯片。
- 【推断（转达）】更可能 FC7800/786x 非 7880——**本地不采信**：本地样本已定 WCN7750 + icnss2，786x/7880 与「单 RC WiFi」推断一律不套写。
- 【源码依据（转达）】7850 有 ath12k 支持，786x/7880 无；7861 BT v5 firmware 必填、合并【查不到】。
- 【查不到（转达）】linux-firmware 中 7860/61/7880 条目；缺 board 绑定也失败。
- 【推断（转达）】需 hw_params 三件套与 board 条目，staging 分开、哈希登记、不借 RF 参数。
- 【已验证（转达）】DSDA ≠ Linux MM 切槽 reprobe；OnePlus 6 只插一张先例，NLnet MultiSIM 项目中。
- 【推断（转达）】单活跃切主槽，第二卡为增强项。
- 【已验证（转达）】NixOS 声明式 profile，secrets 避开 store，firmware 自定义。
- 【推断（转达）】最小 derivation 进 rootfs 不进 initramfs，零分发分层。
- 本地对照：双卡口径与本地 eSIM 线一致（双实体卡为验收目标、先单卡单 APN）；NixOS secrets/firmware 分层只登记，固件零分发、R-070 未满足不变。验收六级（USB 固定 MAC → WiFi 扫描 → 连接 DHCP → 蜂窝 bearer → 短信休眠 → 语音路由）只登记不定版，基带 L0/L1 OUT 不变。
- 明确查不到（转达）：芯片 PCI、固件 board、WoWLAN 并发、6 GHz 监管、BT 合并、IPA、VoLTE、SSR、NixOS 模块细节。NM+wpa、MSSS、六级分开验收。
- 来源（转达，未本地复核原文）：man.archlinux.org NetworkManager.conf、gsmarena.com Redmi Turbo 4 Pro、wiki.archlinux.org NetworkManager、wiki.nixos.org Iwd/ModemManager、lkml.indiana.edu、gitlab.freedesktop.org ModemManager、lore.kernel.org qrtr-wakeup、manpages.debian.org 81voltd、catcrafts.net Fairphone 6、openimsd.de、0xd.to（rmtfs/IMEI）、docs.qualcomm.com remoteproc、qualcomm.com Snapdragon 8s Gen 4 简报、lore.kernel.org linux-arm-msm、nlnet.nl Linux-MultiSIM、docs.kernel.org USB gadget、forum.fairphone.com。
