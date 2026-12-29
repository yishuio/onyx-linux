# 伊蕾娜补线结论落盘：reserved-memory/carveout 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。reserved-memory 是 UEFI 交接与探针内存图门禁的直接输入，但本结论不改探针设计、不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）reserved-memory/carveout 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 698 条目版为基准核对；只核查、未提交任何东西。本地对照以离线样本解析为准：`docs/hardware/RESERVED_MEM_2026-12-24.md`（vendor_boot 基底双 FDT，固定 reg 44 项+动态池 11 项）与 `docs/hardware/RESERVED_DTBO_2026-12-24.md`（dtbo 142 fragment 全扫描），U1 本机等同未证、运行时 FDT 未采集。

## 1. UEFI 与 DT 两层叠加；/memory 丢弃、memreserve 删除

- 【源码依据（转达）】UEFI 与 DT 两层叠加：UEFI 决定 System RAM 全集，DT `/reserved-memory` 在其上再 carve；`/memory` 丢弃、memreserve 删除。
- 本地对照：与本地交接设计同向。本地样本基底 `/memory` reg 全零（SoC 级树，真实 DRAM 由 ABL 运行时填入），FDT memory reserve map 两份均为空——即本地样本侧同样不靠 `/memory`/memreserve 表达真实内存图，carveout 声明全在 `/reserved-memory`。本地纪律不变：静态 DTB（483,524 B）不得当运行时 DT，运行时 FDT（ABL 合并 dtbo 后）须探针 stage-1 回报 `/proc/device-tree/reserved-memory` 全清单与本地表 diff；UEFI 内存图标记正确性仍是探针门禁（R-055），动态池落位不得在内存图预标死。

## 2. 最危险形态：UEFI 报 Conventional + DT 漏节点

- 【已验证（转达）】最危险 UEFI 报 Conventional+DT 漏节点：TZ/hypervisor/XPU 段当普通 RAM，压力下 external abort/挂死无 oops。
- 本地对照：本地固定区中 gunyah_hyp（`0x80000000`+14 MiB）、tz_stat、tz_merged、cpusys_vm、pvm_fw 等均为 `no-map`，正是此类段；本地静态对照已证固定 44 项内部零重叠、与 UEFI 静态表（FD/Kernel/Heap 等）无 carveout 命中，但那只证样本 DT 声明自洽，不证 Mu-Silicium UEFI 内存图把这些段标成 Reserved——onyx UEFI map 数值本地同样未采集（见 §5）。本地判读不变：探针判读不以「能启动/有画面」代替内存图核对，压力下无 oops 挂死与弱信号 INCONCLUSIVE 口径一致，不进第二段。未实施任何内存图改写、不构成试写授权。

## 3. reusable + assign_mem 冲突：ADSP FastRPC remote heap

- 【已验证（转达）】reusable+assign_mem 冲突：ADSP FastRPC remote heap reusable，probe 整区 assign 未先摘 CMA 页，触碰 abort/stall；SM8750 同模式。
- 本地对照：本地样本动态池中 `adsp_heap_region` 12 MiB、`secure_cdsp_region` 72 MiB、`qseecom_region`/`qseecom_ta_region`（dtbo 改写后 200 MiB）等均为 `shared-dma-pool`+`reusable`，形态与转达冲突面同类；但本地 assign_mem 调用方、摘页顺序、FastRPC heap 实际落点均未采集未验，SM8750 模式不套写 onyx 已发生。音频 H-PD-2 BLOCKED、音频 L2 OUT 不变；本地未实施任何 assign_mem/heap 接入，reusable 池在 L0 只登记不消费。

## 4. tuna 清单近 SM8750 细粒度；三静态 reusable + PIL 平移地址

- 【源码依据（转达）】tuna 清单完整近 SM8750 细粒度，但三静态 reusable（qdss/trust_ui/oem_vm）+大批动态 heap；PIL 平移 mpss `0x88100000`、cdsp `0x98900000`、adspslpi `0x9a300000`，与三代均不同。
- 本地对照：与本地样本表逐项一致（样本级）：三静态 reusable 恰为 `qdss_apps_region@82800000` 32 MiB、`trust_ui_vm_region@f3800000` 68 MiB、`oem_vm_region@f7c00000`（基底 76 MiB，dtbo 缩容为 56 MiB 并新增 `shm@fb400000` 4 MiB no-map）；动态池 11 项（合并后约 596 MiB）；PIL 三地址与本地 reg 逐字相同——`mpss_region@88100000` 205 MiB、`cdsp_region@98900000` 20 MiB、`adspslpi_region` reg `0x9a300000` 64.5 MiB（节点名后缀 `@99e00000` 与 reg 不一致，以 reg 为准）。「与三代均不同」与本地纪律一致：三代数值不套 SM8735，本地表只作样本登记、运行时落位与 overlay 合并保留属性未实证。onyx-v-oss 未核未采用。

## 5. tuna 无 splash/rmtfs_mem/spss/spu/hwfence；onyx UEFI map 查不到

- 【查不到（转达）】tuna 无 splash/rmtfs_mem/spss/spu/hwfence；onyx UEFI map 数值未找到，不得用 8550/8650 填空。
- 本地对照：一处口径修正——splash 在本地样本中存在，只是不在基底 tuna 树：dtbo fragment@111 注入 `splash_region`（label `cont_splash_region`，`0xfc800000`+43 MiB，无 `no-map`/`reusable`/compatible），与静态表 `Display_Reserved` 同址同大小；引用时须分基底/dtbo 两层，不得称 onyx 无 splash 区。rmtfs_mem/spss/spu/hwfence 本地样本表（基底+dtbo 全扫描）同样无命中，与转达同向；`rmtfs` 本地命中 0 的既有口径不变，不构成引入授权。onyx UEFI map 数值本地未采集，不得用三代填空——与转达一致，探针内存图 dump 仍是唯一关闭路径。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 两层叠加 | UEFI 定 System RAM 全集，DT `/reserved-memory` 再 carve；`/memory` 丢弃、memreserve 删除 | 转达；本地样本 `/memory` 全零、reserve map 为空同向，运行时 FDT 未采集 |
| 最危险形态 | UEFI 报 Conventional+DT 漏节点，TZ/hypervisor/XPU 段当 RAM，压力下 abort/挂死无 oops | 转达；本地 no-map 段已登记，UEFI 内存图标记未验（R-055） |
| reusable 冲突 | ADSP FastRPC heap reusable，整区 assign 未先摘 CMA 页触碰 abort/stall，SM8750 同模式 | 转达；本地 reusable 池形态同类，assign 顺序未采集，H-PD-2 BLOCKED 不变 |
| tuna 清单 | 近 SM8750 细粒度，三静态 reusable（qdss/trust_ui/oem_vm）+动态 heap；PIL mpss/cdsp/adspslpi 地址与三代均不同 | 转达；本地样本表逐项一致（含 dtbo oem_vm 缩容修正），样本≠本机 |
| 缺项/未知 | tuna 无 splash/rmtfs_mem/spss/spu/hwfence；onyx UEFI map 查不到不得填空 | 转达；本地修正 splash 在 dtbo 注入、基底无；其余缺项同向，UEFI map 未采集 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 timer/clocksource 深查一线，与 CMA/ION heap、pinctrl sleep/wakeup 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
