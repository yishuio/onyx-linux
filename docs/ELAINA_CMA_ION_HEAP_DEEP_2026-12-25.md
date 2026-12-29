# 伊蕾娜补线结论落盘：CMA/ION/dmabuf heap 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。heap 形态属内存供给面，与 reserved-memory 深查互补；本结论不改分级、不改 UKI v4 绑定、不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）CMA/ION/dmabuf heap 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 702 条目版为基准核对；只核查、未提交任何东西。

## 1. mainline heap 极简；ION 已移除

- 【源码依据（转达）】mainline heap 极简：system + default_cma_region + 每 reusable shared-dma-pool 同名 heap；无 system-uncached 合并、无 `qcom,secure-heap`、无 gunyah heap；ION 已移除。
- 本地对照：本地 vendor 样本的 heap 面是另一层——动态 reusable 池一串（见 §4），与 mainline 极简形态不同层，不得把 vendor 池清单逐项照搬成 mainline DTS heap 清单。本地未定版 mainline heap 清单；L0 vendor 闭包路线不变，heap 供给不构成 L0 阻塞。

## 2. camera/GPU/video/display 全在 SMMU 后，不需 CMA/secure heap

- 【源码依据（转达）】camera/GPU/video/display 全 SMMU 后，不需 CMA/secure heap；iris secure stream 不存在，Widevine L1 无整链。
- 本地对照：与本地分级同向——相机 RAW 后置/可用相机排除、视频未立项、GPU 硬件渲染 L0 OUT、TEE 路线保留 QTEE 不动且 Widevine L1 列不支持（TEE 深查）。secure heap 缺席不构成新增阻塞，也不得据此为 secure stream/L1 立项。

## 3. mainline 无 gunyah driver；RM parcel 与 SCM assign 两路勿混

- 【已验证（转达）】mainline 无 gunyah driver，零售 ACK `/dev/gunyah` 只 protected VM；RM parcel 与 SCM assign 两路勿混。
- 本地对照：与 SCM 深查「assign_mem VMID 转移」及 reserved-memory 深查「reusable+assign_mem 冲突」同口径。本地 EL1/Gunyah 为推断非实测、探针未假设 EL2；assign 路径与所有权未定版，未实施任何 assign/claim。

## 4. onyx tuna 动态池清单（转达 onyx 原文）

- 【已验证·onyx（转达）】tuna `system_cma` 36 MiB default，`cdsp_eva` 4 / `va_md` 16 / `vm_comm` 8 / `adsp` 12 / `cdsp_secure` 72 / `display` 200 / `qseecom` 20 / `ta` 20（MiB）全 reusable；两 include 原文查不到。
- 本地对照：与本地样本表逐项一致——`docs/hardware/RESERVED_MEM_2026-12-24.md` 动态池：`linux,cma` 36 MiB（shared-dma-pool、reusable、align 4 MiB）、`cdsp_eva_region` 4、`va_md_mem_region` 16、`vm_comm_mem_region` 8、`adsp_heap_region` 12、`secure_cdsp_region` 72、`non_secure_display_region` 200、`qseecom_region` 20、`qseecom_ta_region` 20，全部 shared-dma-pool reusable。样本≠本机：运行时落位与 dtbo overlay 增量仍开（该文档已登记），两 include 原文本地亦未核、onyx-v-oss 未核未采用。`linux,cma` 36 MiB 是否即 mainline default_cma_region 对应物本地未定版，不套写。

## 5. reusable remote 整区 assign 冲突：改 no-map 或先 claim

- 【已验证（转达）】reusable remote 整区 assign 页仍 allocator 硬锁，改 no-map 或先 claim；onyx 照抄正中。
- 本地对照：与 reserved-memory 深查「ADSP FastRPC heap 整区 assign 未先摘 CMA 页触碰 abort/stall」同口径，且本地动态池全 reusable（§4）确实正中此形态。本地 assign 顺序未采集、claim/no-map 改法未定版未实施；H-PD-2 BLOCKED 不变，不得据此提前接管任何 remote heap。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| mainline heap | system + default_cma_region + 每 reusable shared-dma-pool 同名 heap；无 system-uncached 合并、无 qcom,secure-heap、无 gunyah heap；ION 已移除 | 转达源码依据；本地 heap 清单未定版，vendor 池不照搬 |
| SMMU 后供给 | camera/GPU/video/display 全 SMMU 后不需 CMA/secure heap；iris secure stream 不存在，Widevine L1 无整链 | 转达源码依据；与本地分级同向，不立项 |
| gunyah/assign | mainline 无 gunyah driver，零售 ACK /dev/gunyah 只 protected VM；RM parcel 与 SCM assign 两路勿混 | 转达已验证；本地 EL1 推断非实测，assign 未定版 |
| tuna 动态池 | system_cma 36 MiB default；cdsp_eva4/va_md16/vm_comm8/adsp12/cdsp_secure72/display200/qseecom20/ta20 全 reusable；两 include 原文查不到 | 转达 onyx 原文；本地样本表逐项一致，样本≠本机 |
| assign 冲突 | reusable remote 整区 assign 页仍 allocator 硬锁，改 no-map 或先 claim；onyx 照抄正中 | 转达已验证；本地全 reusable 正中，改法未定版未实施 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 SDC/microSD 深查一线，与 timer/clocksource、USB gadget 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
