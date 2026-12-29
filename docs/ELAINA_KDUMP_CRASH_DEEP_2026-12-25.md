# 伊蕾娜补线结论落盘：kdump/crash 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。kdump 是崩溃取证面，本结论不改分级、不改 UKI v4 绑定、不授权真机试崩。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）kdump/crash 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她交付前已确认研究包 711 条目版为准；只核查、未提交任何东西。

## 1. 结论先行：机制成熟，墙在平台状态继承

- 【已验证（转达）】arm64 kexec/kdump 工具机制成熟，真正的墙是平台状态继承（中断、SMMU、子系统 DMA、Gunyah 所有权），不是工具本身。
- 【查不到（转达）】8550/8650/8750 retail/HDK 完整 kdump 实测；8750 普通 kexec 有 ITS/LPI 损坏问题。
- 【已验证（转达）】EnableLPIs 的 RES1 redistributor 位导致 -EBUSY、99 次 timeout、init 1.3→126 s；正道是 EFI persistent 记录 / bootloader 侧处理 LPI。
- 【源码依据·onyx（转达）】onyx 无 crashkernel 新增描述，ramoops/dload/gh-watchdog 现成件在。
- 【推断（转达）】顺序 pstore → dload 只读 → kdump 极简；容量无压，低 4G 与 HyperOS 共用区避开。
- 本地对照：本地无 kdump/kexec/crashkernel 任何登记或实施（docs/nixos 全文零命中），与「无新增」同向；ramoops 同址 2+2 与 pstore 双 guard 已定版（见 `ELAINA_RAMOOPS_PSTORE_DEEP_2026-12-25.md`），pstore 先行与本地既有取证纪律一致。dload 本地偏移未登记、download mode 禁用不变（TCSR 线），「dload 只读」只登记转达推断、不构成试写/试读授权。

## 2. 机制：FILE 优先，capture 落盘是缺口

- 【源码依据（转达）】KEXEC/KEXEC_FILE/CRASH；arm64 KEXEC 依赖 PM_SLEEP、FILE 无此依赖，6.6 未解耦；关 suspend 后 legacy kexec 消失，优先 FILE。2MiB 对齐、capture nr_cpus=1、reset 后 EL1、无 KVM；lockdown 禁 legacy、SIG 拒未签名，SecureBoot 不推。
- 【查不到（转达）】crashkernel cma 合入状态；DMA 腐蚀不规划。
- 【已验证（转达）】makedumpfile 1.8 对 52-bit VA 旧版失败；【推断】capture 落盘驱动是缺口。Qualcomm minidump 绕 128M、两次启动，零售稀少。
- 本地对照：本地候选 config 的 KEXEC/CRASH/lockdown 状态未逐项登记（本地只登记 LSM A bpf-only 与 SiPolicy 探针期 A），不得据转达称本地已具备；suspend 本地 L2/G6 默认禁用，与「关 suspend legacy 消失」叠加更支持 FILE 路线，但均未实施未定版。capture 落盘依赖 UFS/FS 驱动链，本地 L0 vendor 闭包运行时零验证，不得预设可落盘。

## 3. 状态继承：CPU/ITS/SMMU/子系统四面

- 【源码依据（转达）】crash IPI + cpu_die + PSCI CPU_OFF，>1 CPU 警告、best-effort；panic 实测查不到，推断 nr_cpus=1。ITS LPI 预留靠 EFI 记录、DT 无人管，ABL 正道不成立；MSI 超时，落盘避 MSI；Mu SVAM 保证、核 runtime 签名。
- 【已验证（转达）】smmu-v3 adopt v12 合入；全复位 ABORT、二次 BYPASS 腐蚀查不到；onyx 是 MMU-500 v2 不默认 adopt，Qualcomm 实测查不到。remoteproc 静默查不到，DSP DMA 喂狗复位，capture 禁子系统为推断，minidump 固件收集。
- 本地对照：本地 SMMU 口径同向——主线 MMU-500（SMMUv2）+ arm-smmu-qcom、非 v3（SMMU 深查线），adopt 不适用不预设；ITS/LPI/PDC 本地数值未采集（中断深查线），8750 LPI 坏不得平移成 onyx 结论、也不得称 onyx 无此问题。子系统静默本地无登记，H-PD-2 BLOCKED、remoteproc 默认关不变；EL1 为推断非实测。

## 4. crashkernel 与 UEFI/Gunyah

- 【已验证（转达）】crashkernel size@offset、high/low、cma 形态；自动分配 low 失败转 high 再补 128M low，low 默认；显式占用失败，memblock/kexec-p/elfcorehdr 链。
- 【源码依据（转达）】reserved 竞争：自动取空闲、显式重叠失败，no-map -EBUSY 有顺序先例；推断 capture carveout 一致、无关驱动、防 XPU。
- 【已验证（转达）】UEFI RAM 分类：Conventional 与 Loader/Boot 回收、Runtime 等不进；推断三表对齐、误标 fault；内存图查不到。Gunyah EL1 软重启风险、所有权 lend/donate、设备延续、CPU_OFF 策略查不到，不写不拦截。
- 本地对照：本地 UEFI 内存图标记未验（R-055）、运行时 FDT 未采集，crashkernel 选址无本地依据，256M,high 等数值只作转达登记、不得写进 cmdline 定版；UKI v4 cmdline 不含 crashkernel、绑定不变。reserved-memory 本地样本表与转达同向（见 reserved-memory 深查线），但样本≠本机。

## 5. dload/minidump 与 watchdog 取舍

- 【源码依据·onyx（转达）】scm dload、tcsr 19000 明确；nodump/full/mini、clean 清 crash、固件抓、download_mode；probe 无条件、默认 off、清 SDI 须显式；推断双 OS nodump、debug 开似变砖、共享写面。
- 【已验证（转达）】minidump SMEM G-ToC、warm 固件精选，2026 dump 未合入；carveout xbl/tme/pmic/smem 节点、G-ToC、download 封锁查不到，属探索。gh-watchdog 空 overlay 无 APSS，8750 MMIO abort 须 reserved，SMC 2026 合入、v6 迭代；三 watchdog、lockup panic 正道，bite dload 与 capture 接管须取舍。
- 本地对照：本地 dload 偏移未登记、download mode 禁用、探针永不选 FFU/Mass Storage 不变；「nodump」只登记转达推断，未定版未实施。本地样本 `CONFIG_QCOM_WDT` 未设、watchdog 状态未知、reserved 未实施（watchdog 深查线），探针回退靠 `panic=`+人工在场，不依赖 watchdog bite 或 dload；`panic=` 秒数仍待第二段授权附带。

## 6. onyx 预算与分期门序

- 【已验证（转达）】TUNA base、kera 数值不可套；bootargs/reserved 无 crash memory，填充与 defconfig 查不到；ramoops a35 4M console2 pmsg2 无 no-map/record，重划推断三别名单消费者。
- 【已验证（转达）】12/16G 下 256M 占 2.08/1.56%；低区 carveout 密集、连续 256M 无望，`256M,high`+low 须实测；makedumpfile -d 31 后 ≤1–2G、NixOS 侧处理；memory/hyp 动态查不到、运行时未知。
- 【推断（转达）】P0 pstore、P1 dload nodump、P2 256M high 精简 UFS/FS/makedump/gh-watchdog 落盘重启、P3 minidump；门 G0 静态、G1 warm 两次、G2 watchdog、G3 iomem、G4 vmcore 不 download、G5 双 OS、G6 压力。非目标：真机试崩/full dump/mtdoops/改址/HyperOS 写/闭源件。风险：ramoops/dload/watchdog/vmcore 密钥过滤、0600、加密、过期。
- 本地对照：本地 16 GB RAM 在册，但连续空闲段与运行时内存图未采集，256M 预算只作转达登记；P0 与本地 pstore 双 guard 定版一致，P1–P3 均未立项未定版。vmcore 含内存明文，若未来立项须先定加密/权限/过期纪律，敏感明文不进 VM/不上传的既有纪律不变。

## 7. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 机制 | arm64 kexec/kdump 成熟，FILE 优先，capture 落盘缺口 | 转达已验证/源码依据；本地零登记零实施 |
| 继承墙 | ITS/LPI、SMMU adopt、子系统 DMA、Gunyah 所有权 | 转达已验证+查不到；本地 MMU-500 v2 同向、数值未采集 |
| crashkernel | high/low/cma 形态，256M,high 预算推断 | 转达已验证+推断；本地内存图未验、不写 cmdline |
| dload/minidump | nodump 推断、minidump 未合入、watchdog 取舍 | 转达源码依据/已验证；本地 download 禁用、回退不依赖 |
| 分期 | P0 pstore→P1 dload→P2 kdump 极简→P3 minidump，G0–G6 | 转达推断；本地仅 P0 定版，其余未立项 |

明确查不到（转达）：retail 实测、EnableLPIs onyx 形态、CPU_OFF、SMMU 全复位、adopt/cma、defconfig、UEFI 图、Gunyah 策略、G-ToC、HyperOS 清区、gh-watchdog timeout、lockdown、onyx kexec。

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 simpledrm/framebuffer 一线，与 earlycon/debug UART、GLINK/RPMsg 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
