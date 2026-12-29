# 伊蕾娜补线结论落盘：SCM/secure monitor 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。SCM 主线化不进 L0 分级（L0 走 vendor 闭包），不改 UKI v4 绑定、不阻塞真机三步。本文为既有概览 `docs/ELAINA_REMOTEPROC_SCM_2026-12-25.md` §2 的 SCM 深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）SCM/secure monitor 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。她以研究包 683 条目版为基准核对；只核查、未提交任何东西。

## 1. SCM binding 三代齐，SM8735 compatible 查不到

- 【已验证（转达）】SCM binding 三代齐：8550 2023-02-08、8650 2023-12-07、8750 2024-11-05，compatible `qcom,scm-sm8550` 等 + `qcom,scm` fallback。
- 本地对照：本地 vendor `qcom-scm.ko` 已在 L0 89 件闭包内且 DT alias 命中（`qcom,scm`、`qcom,tee-shared-memory-bridge`，`docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md`），形态样本级已知、不得称 SCM 完全未知；但 SM8735 专属 compatible 本地同样未登记，三代 compatible/fallback 写法不套写 onyx 草案为定版，L0 vendor 路线不受主线 binding 状态影响。

## 2. 2026 generic PAS 与 SCM/PAS 分层

- 【已验证（转达）】2026 generic PAS（`qcom_scm_pas`/`qcom_pas`，SCM backend 与 OP-TEE TEE bus 并存），assign_mem、`qcom_pas_is_available` probe；SCM transport 与 PAS/assign_mem 分层。
- 本地对照：与概览线「generic PAS（SCM 后端）框架成熟、阻塞在平台数据」一致，深查补 backend 并存与分层。本地 vendor 加载链为 `qcom_q6v5_pas`+`qcom_scm`(PAS)+`mdt_loader`（ADSP_CHAIN 登记），与主线 generic PAS 不是同一实现、不得混同。`qcom_pas_is_available` 逐个探 PAS 是转达推断的后续手段，本地未定版、未授权任何真机 PAS 探测，探针判读不依赖 PAS；OP-TEE backend 并存不改变本地「保留原厂 QTEE、OP-TEE 替代排除」口径。

## 3. assign_mem VMID 转移与 secure IO allowlist

- 【已验证（转达）】assign_mem 做 HLOS↔子系统 VMID 转移，8750 FastRPC remote heap/LPASS ADSP_HEAP reusable CMA 先例，VMID32 扩展 2026-12。secure IO 走 MMIO allowlist，secure-boot/debug 受限（QCM2290 EUD 先例）。
- 本地对照：本地 PAS ID/VMID/carveout/secure IO allowlist 均未采集，8750 heap/CMA 先例与 VMID32 扩展不套 SM8735。assign 后 HLOS 不得再映射、reserved-memory 与 UEFI 内存图须对齐（概览/SMEM 线同口径），本地内存图未对账。secure IO 只 allowlist 寄存器、驱动存在 ≠ secure-world 权限（概览 §2），不得设计试探 secure IO/debug 的路径；H-PD-2 仍 BLOCKED、音频 L2 OUT、基带只读枚举六门不变。

## 4. onyx 平台代号线索（sun/tuna）——本地口径优先

- 【查不到（转达）】SM8735/tuna SCM compatible、PAS ID/VMID/secure IO allowlist；onyx auto-platform 为 sun（`sun_gki_defconfig`，BSP），tuna 与 8735 对应查不到。
- 本地对照（本地口径优先，不采信为定版）：本地 vendor 供应商命名为 tuna 系（`gcc_tuna`/`dispcc_tuna`/`gpucc-tuna`/`tcsrcc-tuna`、`qnoc-tuna`、`pinctrl-msm/tuna`），且 `gpucc-tuna` 另有 kera/sun 同族变体——tuna/kera/sun 本地并存、关系未判别（QUP 深查已登记）。转达「auto-platform 为 sun」未本地复核，不改本地 tuna 登记、不把 sun/kera 任一认定为 SM8735 代号定版；`sun_gki_defconfig` 线索不构成 fetch/提取或实施授权，onyx-v-oss 本地未核未采用。

## 5. 推断的 DT 顺序与 QSEECOM 单独验

- 【推断（转达）】onyx DT 先 compatible/clocks/dload/reserved-memory/vmid，`is_available` 逐个探 PAS（modem/VIDEO/IPA/ADSP/CDSP/GPU zap/WCSS/MPSS），QSEECOM 单独验。
- 本地对照：推断只登记、非实施授权。本地 dload 位双系统共享、偏移确认前禁用 download mode 功能（TCSR 线登记）；QSEECOM 有机器 allowlist、指纹排除不立项、KeyMint/Gatekeeper/StrongBox 列不支持（TEE 线口径）不变，不因「单独验」提前立项。EL1 为推断非实测、探针未假设 EL2，Mu-Silicium 是否保留 HLOS VM 配置/PAS 转发仍公开未确认（概览登记），SCM 主线化不立项、不阻塞真机三步。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| SCM binding | 三代 compatible 齐（8550/8650/8750）+ `qcom,scm` fallback | 转达已验证；本地 vendor qcom-scm 在 L0 闭包、SM8735 compatible 未登记 |
| generic PAS | 2026 `qcom_scm_pas`/`qcom_pas`，SCM/OP-TEE backend 并存，transport 与 PAS 分层 | 转达已验证；本地 vendor q6v5_pas 不同实现、PAS 探测未授权 |
| assign_mem/secure IO | VMID 转移、8750 heap/CMA 先例、VMID32 扩展；secure IO MMIO allowlist | 转达已验证；本地 PAS ID/VMID/allowlist 未采集不套数值 |
| 平台代号 | 转达称 auto-platform 为 sun，tuna 与 8735 对应查不到 | 转达查不到；本地 tuna 命名登记优先、tuna/kera/sun 关系未判别 |
| DT 顺序 | 先 compatible/clocks/dload/reserved-memory/vmid，逐个探 PAS，QSEECOM 单独验 | 转达推断只登记；dload 禁用、指纹排除、非实施授权 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 cpuidle/AOSS 深查一线，与 remoteproc 深查、RPMh 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
