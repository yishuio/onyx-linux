# 伊蕾娜补线结论落盘：SDC/microSD 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。SDC2 非目标，本结论不改分级、不改 UKI v4 绑定、不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）SDC/microSD 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 704 条目版为基准核对；只核查、未提交任何东西。

## 1. onyx 无 microSD；SDC2 保持 disabled、非目标

- 【已验证（转达）】onyx 中国版 Turbo 4 Pro 与国际版 POCO F7 均无 microSD（双 Nano、无卡槽），SDC2 是未启用能力而非待点亮功能，保持 disabled、列非目标；规格/DT/引脚三重互证，无改 DT 启用路径。
- 【源码依据（转达）】tuna 定义 `sdhc_2` 为 disabled，mtp 启用段被注释，onyx 未引用该段。
- 本地对照：本地此前登记「`sdhci-msm`（fstab 有 `8804000.sdhci` voldmanaged 条目）与 UFS 无关；onyx 无 microSD 槽的机型判断未在本线核实，L0 不依赖它」（`docs/hardware/UFS_OFFLINE_2026-12-24.md`）。转达补上规格侧核查，但本地仍未独立复核原文，fstab 残留条目不得当有槽证据；SDC2 非目标与 L0 UFS IN 分级一致，不立项、不改闭包。

## 2. 三代 SDCC v5 驱动成熟；差异在 DT/板级

- 【已验证（转达）】8550/8650/8750 SDCC v5 SoC + v5 fallback binding 齐，`sdhci-msm` 驱动成熟，差异在 DT/板级/时钟电压 level。8550/8650 HDK 有 SDR104 先例；caps 禁 SDR 根源是 RCG 取整超频，移除补丁合入须逐版核、不能默认已修。
- 【源码依据（转达）】CQ/HS400 eMMC 驱动齐但零售无落点，`supports-cqe` 不应写给 microSD。
- 【推断（转达）】SoC 完整性上新增 sm8735 binding 复用 v5 即可，但 DLL/电源/引脚须先解。
- 本地对照：本地样本 `/soc/sdhc2-opp-table` 100/202 MHz 两档已登记（`docs/kernel/mainline/OPP_CPUFREQ_AUDIT_LA_2026-12-24.md`），与转达 OPP 数值同向；但本地未采集 sdhc2 节点全貌、caps/DLL 状态，binding 复用推断只登记不实施，不为非目标写 DTS。

## 3. UHS/DLL、电源/CD、suspend 的通用坑（仅登记）

- 【已验证（转达）】caps 禁 SDR104/50 与 RCG busy/-110 有先例，floor 修复后 HDK SDR50/SDR104 实测值在册，移除 commit 查不到、2026 workaround 存在；tuning level、PAD 3V 切 1.8V、vqmmc 电源语义逐项须核，V1/V2 勿混。
- 【已验证（转达）】CD 检测有 PMIC GPIO 与 TLMM 两路，slot 双边/debounce/polling/CD_WAKE 语义决定唤醒，binding 三选写错（micro 误 non）最危险；双态 pinctrl 中 CD 保留、clk/cmd/data pull 抄错即坏。
- 【源码依据（转达）】runtime suspend 有寄存器 abort 先例，CD 外 GPIO 唤醒与 polling 互斥，resume rescan 依赖 wake；三代 suspend 实测查不到。
- 本地对照：以上均为有槽机型的前置知识，onyx 无槽不适用；本地 suspend 默认禁用不变，CD/电源/level 数值本地未采集、不套写。零售启用滞后（多机节点未启用）不得表述为驱动不支持。

## 4. onyx 原文：sdhc2 disabled 全貌与引脚被占

- 【源码依据（转达）】tuna base + onyx overlay（kera 数值不可抄）；`sdhc1` 查不到、别名指向 ufshc1，UFS 未描述 ≠ 无硅。`sdhc2` disabled，仅 v5、reg `0x8804000`、IRQ 207/223、bus-width 4、无 restore、clocks 为 GCC AHB/APPS BCR、无 xo、DLL 私有段无 mainline 对应，iommus/geometry/dma/interconnect、OPP 100/202，无电源/CD/pinctrl；mtp 注释段的 L13B/L23B 电源、cd39 LOW、level 等不生效，onyx 无继承，参考值非 onyx 轨、用途查不到。
- 【源码依据（转达）】pinctrl CLK62/CMD51/DATA63/120/48/49、cd39 定义无人引用；onyx gpio51 被 mi_t1 占用（CMD 引脚已占、未预留），其余引脚去向查不到。
- 本地对照：reg `0x8804000` 与本地 fstab `8804000.sdhci` 条目、OPP 100/202 与本地样本表逐项同向，样本≠本机；IRQ/时钟/DLL/引脚清单本地未逐项转录复核，gpio51 占用本地未登记、只作转达记录。onyx-v-oss 未核未采用；UEFI 侧 SdccDxe 实际绑定对象本地仍未知（闭源 DXE 写面登记），不因 SDC2 非目标而排除其存在。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| onyx microSD | 中国/国际版均无槽，SDC2 disabled 非目标，无改 DT 路径 | 转达已验证；本地 fstab 残留条目不作有槽证据 |
| 三代驱动 | SDCC v5 binding/驱动成熟，差异 DT/板级/level；caps 禁 SDR 逐版核 | 转达已验证；本地 OPP 样本同向，未采集 caps/DLL |
| CQ/HS400 | 驱动齐、零售无落点，supports-cqe 不写 microSD | 转达源码依据；本地不适用 |
| UHS/电源/CD/suspend | RCG 超频、level、vqmmc、CD 语义、runtime abort 坑在册 | 转达已验证/源码依据；onyx 无槽仅登记 |
| onyx 原文 | sdhc2 disabled 全貌、mtp 注释不生效、CMD gpio51 被占 | 转达源码依据；本地 reg/OPP 同向，引脚未转录 |
| 迁移 | sm8735 binding 复用 v5 为推断，门 0 槽在 onyx 即终止 | 转达推断；本地不立项、不写 DTS |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 ramoops/pstore 一线，与 I3C、QRTR/QMI 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
