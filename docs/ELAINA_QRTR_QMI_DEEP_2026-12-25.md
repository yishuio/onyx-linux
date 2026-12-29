# 伊蕾娜补线结论落盘：QRTR/QMI 服务深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。QRTR/QMI 是 ADSP/基带共享 IPC 面，本结论不改分级、不改 UKI v4 绑定、不构成启用 modem/rmtfs 授权。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）QRTR/QMI 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 710 条目版为基准核对；只核查、未提交任何东西。

## 1. 核心成熟、retail 全链缺

- 【已验证（转达）】QRTR/QMI 核心成熟：AF socket、ns、SMD/GLINK/MHI 传输、qmi 编解码、libqmi/ModemManager；集成 modem 走 GLINK/SMD IPCRTR，非 MHI（MHI 为外置 SDX 路线）。
- 【查不到（转达）】8650/8750 retail 全链；8550 OnePlus 11 modem 13.6 s crash 先例。差距在 DTS/固件/pd/rmtfs/TFTP/IPA/电源，非核心协议。
- 【源码依据（转达）】SMD IPCRTR AUTO；2026 GLINK 丢 HELLO、ns 不告、40 s（sdm636 机理）；MHI external 多 endpoint 非主。【推断（转达）】三代 SMEM+GLINK/SMP2P 前提齐，qrtr-mhi 不推。
- 【源码依据（转达）】encdec/interface lookup，ns HELLO/BYE/NEW/DEL/LOOKUP，2026 修队列/EAGAIN，地址变 stale。【推断（转达）】lookup 只 HELLO 逐服务。
- 本地对照：本地样本传输层件齐（`qcom_glink`/`qcom_glink_smem`/`qcom_glink_spss`/`glink_pkt`/`smem`/`smp2p`/`qrtr`/`qrtr-smd`/`qmi_helpers`/`qti_qmi_cdev`，多为双来源，样本级）；候选 config `CONFIG_QRTR` 未设，传输层全走 vendor 模块，入镜像前须补 config 并走 fragment/KMI 复核。WPSS 侧 `glink-edge` 含 `qcom,wpss_qrtr` 通道已登记；`qcom,qrtr-mhi-cnss`（dev-id 4359）本地推断为 MHI/PCI 形态，与转达「集成非 MHI、qrtr-mhi 不推」同向、不得以 MHI 替代通路裁决。retail 全链缺与本地 modem 只读枚举六门未满足一致。

## 2. pd-mapper / tqftpserv / rmtfs：EFS 是最高风险面

- 【已验证（转达）】pd-mapper 内核 CONFIG：8550/8650 域、8750 复用 8550；8735 查不到，固件清单不可假设。
- 【已验证（转达）】pd servreg ADSP/CDSP/MPSS/WLAN 静态表，X1E 去 MPSS 需改；tqftp modem/wlan、rmtfs EFS，`-s` 缺失迟 crash、平板 mask 先例。Debian/pmOS/Fedora/ALT/nix 的 rmtfs/tqftp 有包，pd-mapper 查不到；mobile/FP5 排序先例。
- 【已验证（转达）】tqftp/rmtfs 用户态须在 MPSS/WLAN 前，只 ADSP/CDSP 可不启；rmtfs EFS 最高风险，`-r`/`-P`/`-s` 影子、无备份不直写。
- 【源码依据（转达）】tqftp readonly 固件树、readwrite/tmp 校验；rmtfs modemst/fsg/fsc header，fsg 缺 23 ms fatal，guard by-name。`-r` 影子不持久、副本不直写，tqftp 沙箱、pd 消面。【推断（转达）】内核 pd+沙箱+`-r`，持久前备份。
- 【已验证（转达）】FP5 cellular/WiFi/audio、Sony LOC、Tab 影子、QRD pd 先例；8650/8750/onyx 查不到。排序 auto crash、`-s`、pd 自动、SSR 部分复位 respawn，suspend EFS 唤醒、FP6 打断，tqftp/pd 查不到。
- 本地对照：pin 求值 qrtr 1.2、rmtfs 1.3、tqftpserv 在 pin、仅 pd-mapper 不在 pin（求值级，未构建未运行），与转达「nix pd 查不到」同向；`rmtfs` 本地三清单命中仍为 0，stock NV 文件服务形态未知。转达「守护进程缺一不全」不构成引入 rmtfs/tqftpserv 授权，引入即新设 NV 写面须先定版；B 集五分区已加密上云回读一致，但影子/`-r`/只读策略未定版、不得直写 modemst/fsg/fsc。H-PD-2 BLOCKED 不变（pd-mapper 注册表、adsprpcd 三 PD 用户态件未填实）。

## 3. suspend/SSR 与验收序：modem 最后

- 【已验证（转达）】8550 PAS 6.3、8650 extra、8750 参考，retail 查不到。suspend RFC NO_SUSPEND、无人 wake、睡过来电非合入；fatal stop/start QCS 先拆 19/42 改 104、early 2026 修。【推断（转达）】重 lookup、CID 不假设。
- 【已验证（转达）】suspend HELLO 丢 40 s crash、s2idle RFC、SSR 坑；验收序 MPSS→HELLO→DMS/NAS/UIM→数据→LOC→suspend，modem 最后。
- 【已验证（转达）】MM/libqmi 1.26 qrtr LOC；8550–8750 LOC 查不到，pm-service 非 mainline、缺一不起。
- 本地对照：suspend L2/G6 默认禁用不变，HELLO 丢失/SSR 只登记不实施；本地 pin modemmanager 1.24.2、libqmi 1.38.0（求值级），与转达 1.26 口径不冲突但 LOC 通路未裁决、六门未满足，GNSS/数据不提前立项。验收序与本地「只读枚举→单卡单 APN→数据、语音/IMS 排除」同向，modem 最后不改 L0/L1 分级。

## 4. onyx/tuna 原文拓扑：overlay 零覆写，数值逐项

- 【已验证·onyx（转达）】拓扑 tuna overlay 零覆写、数值逐项，kera 不可、downstream 重表达。
- 【源码依据（转达）】overlay pm+onyx、tuna-mtp/tuna/tunap、msm681/655、board8；tuna655/tuna7 681 固件 adsp2/llcc/wcd，QRTR 同源选错 adsp 不起；链无 QRTR include，reserved/gdsc base 选查不到。
- 【源码依据（转达）】四 PAS glink smem ipcc QMP IPCRTR：ADSP `3000000` pid2 net2 intents PMIC/LOGS、CDSP 323 pid5、modem 408 pid1 DS、wpss 970 pid13 wcn7750；中断位 0/2/1/3/7、memory，qrtr-mhi 同名 1103/1107 有意查不到，gunyah label8 peer4 默认禁，glinkpkt 无 binding。
- 【源码依据（转达）】smp2p 五边 adsp 443/429、cdsp 94/432、modem 435/428、wpss/soccp 617/616 重复有意查不到签核；ipcc 406 SPI229、数值头查不到。smem `81d` 2M hw3，mpss `881`、cd dsm `84a`、wpss `970`、cdsp `989`、adspslpi `9a3`、名 `99e`、wlan `a64`、kernel `a80`；rmtfs UIO reg0 4M client1 动态≠静态、guard 裁决。
- 【源码依据（转达）】PD pmic ADSP charger、battery/mca disabled、ucsi，servreg 不通全影响，qmi0 modem PD 查不到，CPU/aoss/RPMH 区分。onyx 104K 零覆写、双 OS qsee `c8`、oem `f7c38`、shm `fb4`、label3 mitee。
- 本地对照：WCN7750、smem `0x81d00000` 2 MiB、PIL mpss `0x88100000`/cdsp `0x98900000`/adspslpi `0x9a300000`、charger_pd/PDR、battery/mca 形态与本地样本登记同向（样本级）；pid/intents/中断位/smp2p 五边/ipcc 数值本地未逐项转录复核、不得套写定版，onyx-v-oss 未核未采用。rmtfs UIO 动态形态与本地「rmtfs 命中 0、NV 写面未定版」并存不裁决；gunyah 默认禁与 EL1 推断同向、非实测。tuna/kera/sun 命名本地并存关系未判别，不改登记。

## 5. 迁移姿势与门序

- 【推断（转达）】迁移拓扑 pid/smp2p/glink 字符串/中断/smem/PD/intents 复核，不可抄数值/base/固件/kera，downstream 死节点、rmtfs 混写、bootargs 慎。门序：静态异常 validate→reserved→smem/hw/ipcc/aoss→smp2p 重复→glink 序→servreg charger→rmtfs EFS→SSR→双 OS，modem/rmtfs 默认关。双 OS 风险：EFS 损坏、warm 假 ready、内存漂移、固件错、charger、gunyah 禁。
- 本地对照：门序只登记转达推断、不定版不实施；与本地只读枚举六门（通路裁决、NV 只读策略、射频不发射证明、脱敏口径、崩溃/回滚、config/DT 前置）互补不替代，缺一不开。modem/rmtfs 默认关与本地基带 L0/L1 OUT、移动数据后置、语音/IMS 排除一致；双 OS EFS 风险强化 B 集备份与只读先行纪律。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 核心/传输 | QRTR/QMI 成熟，集成走 GLINK/SMD IPCRTR 非 MHI；retail 全链缺 | 转达已验证；本地 vendor 件齐、config 未设、六门未满足 |
| pd/tqftp/rmtfs | pd 内核表 8735 查不到；tqftp/rmtfs 先于 MPSS/WLAN，EFS 最高风险不直写 | 转达已验证；本地 pd 不在 pin、rmtfs 命中 0、写面未定版 |
| suspend/SSR | HELLO 丢 40 s crash，验收 modem 最后 | 转达已验证；本地 suspend 默认禁用、LOC 未裁决 |
| onyx 原文 | tuna 拓扑 overlay 零覆写、四 PAS pid/intents、smp2p 五边、rmtfs UIO 动态 | 转达源码依据；本地样本同向、数值未转录、onyx-v-oss 未采用 |
| 迁移 | 拓扑复核不抄数值，门序至双 OS，modem/rmtfs 默认关 | 转达推断；本地未实施未定版 |

明确查不到（转达）：retail 全链/LOC、8735 pd、nix pd、suspend、base 选、IPCC、QMI 清单/modem PD/rmtfs 映射、重复同名、mainline 8735。

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 GLINK/RPMsg 一线，与 kdump/crash、earlycon/debug UART 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
