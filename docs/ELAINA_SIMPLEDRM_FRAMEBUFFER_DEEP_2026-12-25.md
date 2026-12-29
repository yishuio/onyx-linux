# 伊蕾娜补线结论落盘：simpledrm/framebuffer 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。simpledrm 是早期显示面，本结论不改分级、不改 UKI v4 绑定、不授权真机写帧缓冲。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）simpledrm/framebuffer 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 714 条目版为基准核对。只核查、未提交任何东西。

## 1. 结论先行：早期可见墙在时钟/电源/命名，真 splash 在 FC 区

- 【已验证（转达）】8550 ishtar 走 ABL DT simple-fb fbcon，8750 Pad 8 Pro splash simpledrm 为下游形态；8650/8735 simpledrm 实测查不到。
- 【已验证（转达）】mainline 无 cont-splash 无闪交接：msm 原生驱动 reset 重 init，simpledrm 顶 scanout、原生 modeset 时黑闪。
- 【源码依据（转达）】ABL DT chosen 无 screen 描述；Mu GOP 经 stub sysfb（SYSFB）传递，DT 写 simple-framebuffer 节点会禁 sysfb，写错盖掉 GOP。
- 【已验证·onyx 修正（转达）】splash 在 `0xFC800000`+43 MiB，cont_splash 由 onyx 继承、kernel 层无此节点；ishtar 的 `0xb8000000` 是 xbl 区，禁抄。
- 【推断（转达）】Mu 路径 sysfb 不写址、保留 FC 区、不碰 reg/clock，fbcon 过门；Mu 显示 ✅ ≠ Linux 显示可用，GOP 几何查不到。
- 本地对照：本地 dtbo fragment@111 `cont_splash_region` `0xfc800000`+43 MiB、fragment@110 `disp_rdump_region` 同基址 8 MiB 重叠已登记（DTBO_PANEL_TOUCH/RESERVED_MEM），与转达 FC 区同向；UEFI 静态表 Display_Reserved 同址同大小，但直写此区已被本地证伪为非 scanout（HANDOFF_DESIGN §5），不得把 FC 区当帧缓冲直写。L0 framebuffer IN、显示不作探针判据、强标记 gadget+SSH 不变。

## 2. simpledrm/sysfb 机制

- 【源码依据（转达）】SIMPLEDRM（5.14 起）假设 firmware 已 init，DT/UEFI 拷贝 SHMEM，clocks/reg aperture 卸载时释放，不编程 DPU/DSI，vsync/背光继承固件状态。sysfb 在 drivers/firmware，aarch64 screen 兼容 simple 否则 efi；未选则不注册。stub 从 GOP 取 base/分辨率/stride/格式并 reserve；ABL 空描述时靠 DT。
- 【源码依据（转达）】chosen framebuffer 节点含 reg/宽高/stride/格式/clocks/power/supply/memory-region，binding 格式 a8b8g8r8/r5g6b5、驱动另支持 a8r8g8b8 等。DT 节点与 sysfb 互斥，2026 Mu 写 DT 丢 GOP 为推断。
- 本地对照：本地 UKI v4 cmdline `console=tty0`、无 simple-framebuffer 节点写入、无 sysfb 定版；DT 唯一来源为固件 EFI_DTB_TABLE_GUID、禁 .dtb 段（PROBE_IMAGE_PACKAGING），转达「DT 节点盖 GOP」与本地禁写 DT 口径同向。GOP 协议存在性/mode/可见性本地仍未知（HANDOFF_DESIGN），不预设 sysfb 可用。

## 3. 实测坑：时钟 park、PLL sweep、SMMU

- 【已验证（转达）】ishtar `0xb8000000` 1440x3200 a8r8g8b8、GCC HF reserved、2b no-map、dispcc disabled 防 unused 回收，fbcon tear，投稿未合入；q5q 同址为 8550 约定，onyx 禁抄。Pad 8 dispcc park 575→19.2 MHz underrun 6/6，no-park 修复在下游。X1E PLL sweep relock 黑条、ignore 7/7，8550/8650 隐患为推断；ignore 防 sweep 不是 park 正解，正解是持有+no-park。
- 【已验证（转达）】SMMU 8350 MDSS identity fault SID c20 补恢复、8450 修、8550 在表，8735 另核。接管时 clk_disable 破坏时序，rcg counts_only 修。8650 实测、sheng 量化、aperture 源码查不到。
- 本地对照：本地 dispcc_tuna 供应商样本级已知、PLL 类型未判别（时钟深查线），park/sweep 数值不套写 SM8735；`clk_ignore_unused` 本地未定版、不改 UKI v4 绑定。SMMU 本地为 MMU-500 v2、SID/slice 未采集，identity fault 修复不平移。suspend 默认禁用不变。

## 4. splash 交接与 Mu GOP

- 【已验证（转达）】下游 cont-splash 仍 fraction blank，旧 cont-enabled/mem、mdss_fb 近代不用。命名上 U-Boot cont_splash、ishtar splash_region 后删，不必作目标实测。msm reset 2026-01，8750 reset v2 首帧 timeout、全 block 20 ms、PLL 不动，未真机。
- 【已验证（转达）】bootsplash 未合入；DRM splash/state-readout 补丁 TIDSS 有、msm 未接，首 modeset reset；Plymouth initramfs console 覆盖、deferred 保。ABL 官方传递查不到。
- 【已验证（转达）】GOP ExitBootServices 后不可调，fb persist、BLT_ONLY 跳过，map 须 reserved 否则复用花屏。marble SimpleFb ABL splash 1080x2400 `0xb8000000` 不重 init 包装，onyx 同构为推断、几何查不到，禁填禁假设 FC。完整链/Linux 日志/BltOnly 查不到。
- 本地对照：本地 kebab 旁证 Mu 自带 DTB 缺 cont_splash_region 时 ABL 不交 framebuffer，onyx splash 交接条件未知（UEFI_FEASIBILITY/HANDOFF_DESIGN）；转达 FC 区继承不构成 ABL 交接证明。探针第一段 FD 强标记为屏幕文案/BDS 菜单、弱信号 INCONCLUSIVE 不变，GOP 可见不证明 Linux 启动。

## 5. onyx 原文与门序

- 【已验证（转达）】kernel chosen 无 console/stdout、serial reserved、无 splash/`0xb8000000`/xbl，overlay 无 chosen/oem，ramoops 勿混。display splash `0xFC800000` 2b label、无 no-map/reusable，rdump 同址 8 MiB 重叠勿加，oem 止 fb8、llcc 后继承。注释 sync-state 扰 votes，dummy MDP 不碰 clock。无 simple/mdss/cont 节点，靠 GOP/自建。
- 【已验证（转达）】双面板 42/36、video 1280x2772@120、DSC 640x12、10/8、reset 14、DCS L8B/L19B、GPIO184。DDIC 查不到，NT38771 是触控、37801 参考禁写；供应商未标、天马降双源，PWM DT 查不到。video 持续不关 reg/dispcc/panel/GPIO、时长查不到待测为推断。
- 【推断（转达）】sysfb 不写址，DT 后备须 GOP 实测、禁 FC 猜址；保留 FC+GOP no-map 评估，console 自加。门序 G0 静态、G1 GOP 只读、G2 fbcon 10 分钟压力、G3 aperture/sync、G4 panel DSC120。非目标 DSC/LTPO/FOD/HBM/AOD/无黑。双 OS 残留不读，warm 分开四区核。
- 本地对照：面板已闭合 `mdss_dsi_o10u_42_02_0a_dsc_vid`/`panel_id=1`、42 变体不硬编码、选供 ABL cmdline 找不到不回退，DDIC/strap 未知，与转达双面板/DSC 同向但供应商本地未定版不采「天马」说。splash/rdump 重叠口径本地待核不变；onyx-v-oss 本地未核未采用。G0–G4 未立项未实施，L0 framebuffer IN/触控 OUT、L1 预备不变。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 先例 | ishtar ABL simple-fb、Pad 8 下游 simpledrm | 转达已验证；8650/8735 查不到 |
| 交接 | mainline 无 cont-splash，msm reset 黑闪 | 转达已验证；本地交接条件未知 |
| Mu/sysfb | GOP stub sysfb，DT 节点盖 GOP | 转达源码依据+推断；本地未定版 |
| onyx FC 区 | splash FC800000+43M，b800 禁抄 | 转达已验证；本地同址登记、直写非 scanout |
| 门序 | G0–G4、sysfb 不写址 | 转达推断；本地未立项 |

明确查不到（转达）：8650/8735 实测、GOP 几何/BltOnly、Mu 与 FC 关系、ABL 格式、DDIC/供应商/PWM、video 保活时长、完整链。

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜 ACPI/DT 双轨、IOMMU fault、EFI runtime 三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
