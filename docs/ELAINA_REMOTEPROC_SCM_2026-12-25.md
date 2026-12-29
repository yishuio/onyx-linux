# 伊蕾娜补线结论落盘：Snapdragon mainline remoteproc 与 SCM 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。remoteproc/SCM 主线化不进 L0 分级（L0 走 vendor 闭包），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）remoteproc、SCM 两线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. remoteproc：框架不是第一道墙，阻塞是平台数据与 Gunyah 状态

- 框架在三代 mainline 成熟：`qcom_q6v5_pas` + generic PAS（SCM 后端）+ DTB co-firmware + SMP2P/GLINK/QRTR；SM8750 参考板 ADSP/CDSP/MPSS 均已合入启用（转达）。
- 阻塞是 SM8735 平台数据（PAS ID、carveout 内存图、SMP2P/GLINK 边表、PD 列表全查不到）与 UEFI 路径下 Gunyah VM 配置/子系统预启动状态——决定 PAS 冷启动还是 early-attach，是最大不确定点（转达）。
- 零售落后参考板：Pad 3 投稿中只启用 ADSP，顺序 ADSP→CDSP→MPSS，MPSS 最后。固件只能本机提取本地 squash、不进公开镜像；tqftpserv/rmtfs 视为必需服务。坑：SSR×suspend、QRTR HELLO 丢失 40 秒后 modem crash、early-attach 漏边沿事件（转达）。
- 本地对照：vendor 侧加载链样本级已登记——`qcom_q6v5_pas`+`qcom_q6v5`+`mdt_loader`+`qcom-scm`(PAS)+`rproc_qcom_common`（`docs/hardware/ADSP_CHAIN_2026-12-24.md`），固件名 adsp/cdsp/modem/wcnss/wpss/slpi 及各自 dtb 段集在册（`docs/hardware/MDT_SEGMENTS_2026-12-24.md`），形态已知不得称完全未知；但 PAS ID/carveout/边表/PD 列表本地同样未采集，与转达一致。UEFI 交接时 ADSP 未启动/已被固件启动/可复位本地登记为未知（ADSP_CHAIN §交接时状态），正是转达「最大不确定点」的本地对应项，探针前不得假设冷启动或 early-attach 任一。H-PD-2 仍 BLOCKED、音频 L2 OUT、基带只读枚举六门不变；`rmtfs` 本地命中 0（NV 写面未定版），转达「必需服务」不构成引入授权。

## 2. SCM：接口长期 mainline，驱动存在 ≠ secure-world 权限

- `qcom_scm`/PAS/assign_mem/secure IO/QSEECOM 接口长期 mainline，SCM 本身不是首要阻塞；缺的是 SM8735 compatible、PAS ID、carveout、VMID 等平台数据（转达）。
- 驱动存在 ≠ 任意 secure-world 权限：PAS 仍 TZ 验签，secure IO 只 allowlist 寄存器，QSEECOM 有机器 allowlist，XPU 由 TZ/Gunyah 强制。保留原厂 QTEE/Gunyah、EL1 走既有 SCM 最有利；OP-TEE 替换/未签名固件不列入默认方案（转达）。
- EL1+Gunyah 简化 PAS（Gunyah 截获 SMC 建 SHM bridge）；Mu-Silicium onyx 是否完整保留 HLOS VM 配置/PAS 转发公开未确认（转达；EL1 仍为推断、非实测）。
- XPU 违例先查内存描述：no-map、carveout 一致性、assign 后 HLOS 映射、metadata 对齐/cache 属性（转达）。
- 本地对照：vendor `qcom-scm.ko` 已在 L0 89 件闭包内且 DT alias 命中（`qcom,scm`、`qcom,tee-shared-memory-bridge`，`docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md`），L0 路线不受主线 SCM 状态影响；「保留原厂 QTEE、只做 EL1 客户端」与 `ELAINA_TEE_NPU_VIRT_2026-12-25.md` 同口径，OP-TEE 排除一致。Mu-Silicium 是否保留 PAS 转发未确认，探针判读不依赖 PAS/remoteproc，不得把 FD/UKI 静态验收当 SCM 通路已通。

## 3. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| remoteproc 框架 | q6v5_pas+generic PAS+DTB co-fw+SMP2P/GLINK/QRTR 三代成熟，SM8750 参考板三子系统启用 | 转达 |
| remoteproc 阻塞 | SM8735 PAS ID/carveout/边表/PD 查不到；UEFI 下 Gunyah 预启动状态决定冷启动/early-attach，最大不确定点 | 转达；本地交接状态同为未知 |
| 零售顺序 | ADSP→CDSP→MPSS，固件本机 squash 不进公开镜像，tqftpserv/rmtfs 必需 | 转达；本地 rmtfs 命中 0、引入须定版 |
| SCM 接口 | qcom_scm/PAS/assign_mem/secure IO/QSEECOM 长期 mainline，缺 SM8735 平台数据 | 转达；本地 vendor qcom-scm 在 L0 闭包 |
| 权限边界 | PAS TZ 验签、secure IO/QSEECOM allowlist、XPU TZ/Gunyah 强制；保留 QTEE/Gunyah、OP-TEE 不默认 | 转达；与 TEE 文档同口径 |
| Mu PAS 转发 | 是否完整保留 HLOS VM 配置/PAS 转发公开未确认 | 转达；探针不依赖 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 SMEM/IPCC/SMP2P、AOSS/QMP 两线，RPMh RSC/cmd-db 线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 604 条目）。
