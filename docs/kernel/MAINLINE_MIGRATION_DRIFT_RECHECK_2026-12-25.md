# 主线迁移路线漂移复核（2026-12-25 下午，只报不改）

主机侧只读复核，未碰设备、未改 `MAINLINE_MIGRATION_ROADMAP.md` 正文、未提交上游。伊蕾娜结论均为转达、本地未独立复核原文，引用须标明。

## 本体

- `MAINLINE_MIGRATION_ROADMAP.md` 507 行 / 74,584 B，SHA256 `a782425a…e8275`；研究包（630 条目，`e3b87dec…7669a`）内副本逐字节一致。
- 尾节停在「2026-12-25 今晨口径回填（V23 修复）」（第 505 行起），其后无追加；正文主体为 2026-12-24 的 §0–§8 与 V4–V14/NM 追加节，引用须带时点，冲突以尾节及本复核所列现行口径为准。

## 尾节口径已滞后（不得再引）

- 「残余 B 集内容」已过时：B 集五分区已加密上云（2026-12-25 10:01），★残余仅 userdata 核心集（等 WiFi/USB）。
- 「KMI CRC 闭合残余签名定版」已过时：签名 (a) 保留 protected 表已于 09:49 定版，残余为运行时拒载/CFI 验证，R-064 不得称整体关闭。
- 「探针绑哈希授权未给」已过时：探针第一段 FD 已于 11:41 单独授权、待有主机执行；第二段 UKI 未授权，须绑 v4 哈希 `c4c84aed…83f1b` 并附 `panic=` 秒数，双钥 v5 草案不得沿用 v4 授权。未执行前仍 NO-GO、全部产物 UNVERIFIED 禁刷。
- 「探针 UKI v3」已被 v4 取代为第二段绑定对象（`lsm=bpf`、公钥真源注入、accept 17/17，静态级）；LSM/SiPolicy/pstore 已定版，stage2 `lsm=bpf` 已落地求值。
- 「btqca .ko 静态通过」须补：`load_uA` 阻塞已由「构建启用」降为「L2 功能定版」，推荐维持 0+TODO，未进主候选、未上游提交（[BTQCA_LOAD_UA_RECHECK_2026-12-25.md](../hardware/BTQCA_LOAD_UA_RECHECK_2026-12-25.md)）。

## 正文滞后行（样本/静态级，不得称本机等同或可用）

- §1.2 SPMI/PMIC「型号仅有 `pm7550ba` 线索」已被本地样本取代：`spmi@c42d000/pmk8550@0/pon_hlos@1300/pwrkey` 形态已登记，SID/APID/EL1 可见性未采集未验。
- §1.3 相机「传感器型号未知」已被本地样本取代：主摄 IMX882、超广 OV08F、前摄 OV20B40 双供已登记，RAW 后置、可用相机排除不变。
- §1.3/§6 显示「双供疑似、DDIC 未知」部分滞后：面板 `mdss_dsi_o10u_42_02_0a_dsc_vid` 已闭合，选供机制静态解码为 ABL cmdline `msm_drm.dsi_display0=`（找不到不回退），本机真实 cmdline 未采集（[PANEL_SELECTION_RECHECK_2026-12-25.md](../hardware/PANEL_SELECTION_RECHECK_2026-12-25.md)）；面板名含 `dsc_vid`，DSC 路径须按此核实。
- §6 触摸「tm/csot 本机组合未知」已收窄：选名只看 GPIO27 电平（0→tm、非 0→csot），阻塞降为电平一采，未采前不得反推（[TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md](../hardware/TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md)）。
- §1.3 WiFi 须补本地口径：无线芯片样本已定 WCN7750、走 icnss2 集成路径（基座 PCIe disabled），ath12k 无条目、固件五件未决不变，不得称芯片未知或有现成主线驱动。
- §1.2 SMMU「arm-smmu-v3 + qcom 适配」须按伊蕾娜转达修正方向：SM8550/8650/8750 主线为 ARM MMU-500（SMMUv2）+ arm-smmu-qcom，SM8735 数据表公开查不到、不得照抄 SM8750；本地草案同向未定版。

## 尾节后增量未入路线图

- 伊蕾娜 39 份结论已并入汇总（[ELAINA_SUMMARY_2026-12-25.md](../ELAINA_SUMMARY_2026-12-25.md)，260 行）：公开侧与本地路线一致，onyx/SM8735 无现成 mainline/postmarketOS/mobile-nixos 支持，瓶颈在每代专属数据与 firmware 再分发；vendor 闭包+UEFI 探针路线不变。
- 上游化流程（转达）：按子系统拆分并行 series、bindings 先行、不得复用 `qcom,sm8750-*` compatible 冒充 SM8735；「能启动」非充分证据（[ELAINA_UPSTREAMING_2026-12-25.md](../ELAINA_UPSTREAMING_2026-12-25.md)）。§5 的 P1–P22 清单顺序与真机门禁与此无冲突，未提交任何一项。
- postmarketOS 无 onyx 记录、mobile-nixos 无 SM8735 条目且无 uefi-aarch64 generic target（转达）：P21 不得提前，通用 NixOS aarch64 UEFI+自备内核/DT 路线不变（[ELAINA_POSTMARKETOS_2026-12-25.md](../ELAINA_POSTMARKETOS_2026-12-25.md)、[ELAINA_MOBILE_NIXOS_2026-12-25.md](../ELAINA_MOBILE_NIXOS_2026-12-25.md)）。
- A825/SM8735 firmware 无公开可再分发来源、A830 firmware 不得替代（转达）：P22/R-070 残余不变，R-070 仍 6/7 未满足（[ELAINA_FIRMWARE_2026-12-25.md](../ELAINA_FIRMWARE_2026-12-25.md)）。
- Mesa A825 条目已于 2025-11-27 落地 Mesa main、未进 26.3，pin 26.3.3 仍无 825；本地 overlay 草案（单文件 +28 行）已物化未接线，M0 待拍板、2027-02 前推进选 A（[ELAINA_BUILDER_MESA_2026-12-25.md](../ELAINA_BUILDER_MESA_2026-12-25.md)）。§5 P20 须带此版本范围。
- 所有权类风险面未入路线图：SMEM 单写者、hwspinlock 双 OS 互释、SPMI APID 写错整机崩、SDAM 跨 OS 共享状态、watchdog `reserved` 姿势（均为伊蕾娜转达未本地复核）；M1 平台骨架验收建议单列此类项，未实施、未定版。
- aarch64 builder 未开通、NixOS 全构建仍不可达；待拍板 A–E 共 13 项不变（[PENDING_DECISIONS_2026-12-25.md](../PENDING_DECISIONS_2026-12-25.md)）。

## 无漂移项

- 双轨策略、单内核不混搭、M0–M7 阶段与门禁、L0 冻结与 L1/L2 分级均不变；M0 未整体关闭、M1–M7 门禁均未达成，运行时验证仍为零。
- 计数现行：研究包 630 条目、回归 109 pass / 0 fail / 17 skip、相对链接 2847/0（上批实跑）；路线图内旧计数为时点量，R-072 结构未关闭。建议下批记账 append 时点行（未实施）。

三门不变：①KMI CRC 闭合+签名 (a) 定版，残余运行时；②★残余 userdata 核心集；③探针第一段已授权待主机执行、第二段未授权（绑 v4 哈希）。NO-GO，UNVERIFIED 禁刷。本复核待下批批量记账入包（现 630 条目）。
