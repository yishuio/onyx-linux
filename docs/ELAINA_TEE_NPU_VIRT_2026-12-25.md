# 伊蕾娜补线结论落盘：TEE/TrustZone、NPU/Hexagon CDSP、虚拟化/EL2/KVM 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本地分级不变：指纹排除不立项、NFC 后置、音频 L2 OUT（H-PD-2 BLOCKED）、传感器 L2 可预备等 H-PD-2、基带只读枚举六门；虚拟化/NPU/TEE 客户端均未立项，不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）三条补线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。伊蕾娜只核查、未提交任何东西。研究包 590 条目版她已核对，591 条目版已分享待核对（转达时点口径）。

## 1. TEE/TrustZone：保留原厂 QTEE，NixOS 只做 EL1 客户端

- 现实路线是保留原厂 QTEE 不动、NixOS 只做 EL1 客户端，固件加载走 SCM+PAS，加密走 LUKS 口令（转达判断）。
- mainline qcom_qseecom 只有内核内 uefisecapp、无用户态 TA ABI；qcomtee/SMCInvoke 已合入但 SM8735 不在 SM8650+ 保证范围内（转达；保证范围外 ≠ 一定不可用，须实测，不得预设可用）。
- KeyMint/Gatekeeper/StrongBox/RPMB 直用/Widevine L1 建议列不支持；OP-TEE 替代 QTEE 只在开发板出现且与 HyperOS 共存互斥，应排除（转达建议）。
- 本地对照：与本地分级一致——指纹排除不立项（卡 TEE/QSEE+闭源 HAL，上限 fprintd 本地解锁，见 `ELAINA_FINGERPRINT_NFC_HAPTICS_2026-12-25.md`）；本地 PAS 路径已在 L1 WiFi 闭包中按 SCM+PAS 形态登记（PAS/TZ 接受度未验）；LUKS 口令加密与本地分区设计（ESP 1 GiB + linux 64 GiB，仅设计取值、PL 门无一满足）不冲突，加密方案细节未定版、不得称已定。OP-TEE 排除与共存目标一致，不立项。

## 2. NPU/Hexagon CDSP：链路成形，卡固件再分发与零售 DTS

- 内核链路基本成形（CDSP remoteproc+FastRPC+compute-cb），缺口在闭源固件/shell/skeleton 再分发与零售机 DTS 滞后（转达）。
- SM8735 Hexagon/HTP 代际与 TOPS 查不到，不能按 SM8750 v79 假设（转达；查不到 ≠ 不存在，不得套用 SM8750 代际参数）。
- llama.cpp Hexagon backend 比 QNN 更现实，NPU 定位平台稳定后的可选增强（转达判断）。
- 本地对照：与本地 H-PD-2 口径同源——pd-mapper/adsprpcd 已有开源实现但 onyx 数据缺、音频 L2 OUT、传感器 L2 等 H-PD-2（见音频/传感器复核文档）；CDSP 固件再分发缺口与 R-070 供给未满足（6/7）一致，镜像不得内置专有固件。NPU 本地未立项，可选增强定位与本地一致，不进 L0/L1/L2 分级。

## 3. 虚拟化/EL2/KVM：Gunyah 占 EL2，无原生 /dev/kvm

- 零售机 Gunyah 占 EL2、Linux 在 EL1，无原生 /dev/kvm；Gunyah VM 管理驱动上游系列 2024 年停滞未合入，KVM-Gunyah 后端还是 RFC（转达）。
- Mu-Silicium 启动的 Linux 推断仍是 EL1（转达推断，非实测；探针执行前不得称已证）。
- EL1+Gunyah 在位反而是 modem/ADSP/Iris 等 PAS 路径成立的前提，虚拟化不列近期目标（转达判断）。
- 本地对照：本地探针/UKI 设计未假设 EL2/KVM 可用，不受影响；PAS 前提与本地 WiFi/基带闭包登记的 PAS 形态方向一致（接受度未验）。虚拟化本地未立项、不列近期目标与本地一致。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| TEE 路线 | 保留原厂 QTEE，NixOS 只做 EL1 客户端，SCM+PAS 加载，LUKS 口令 | 转达判断；与本地分级一致，LUKS 细节未定版 |
| qseecom/qcomtee | qseecom 无用户态 TA ABI；qcomtee 已合入但 SM8735 不在保证范围 | 转达；不得预设可用 |
| 不支持清单 | KeyMint/Gatekeeper/StrongBox/RPMB 直用/Widevine L1 列不支持，OP-TEE 排除 | 转达建议；指纹排除已定版 |
| NPU 链路 | CDSP remoteproc+FastRPC+compute-cb 成形，卡固件再分发与零售 DTS | 转达；与 R-070/H-PD-2 一致 |
| SM8735 Hexagon | 代际/TOPS 查不到，不能按 SM8750 v79 假设 | 转达；不得套用 |
| NPU 定位 | llama.cpp Hexagon backend 更现实，平台稳定后可选增强 | 转达判断；本地未立项 |
| EL2/KVM | Gunyah 占 EL2、Linux EL1、无原生 /dev/kvm，上游驱动停滞/RFC | 转达；Mu 启动 EL1 为推断 |
| 虚拟化定位 | 不列近期目标；Gunyah 在位是 PAS 路径前提 | 转达判断；本地未立项 |

后续：三项均不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补三条新线（视频编解码 Iris/Venus、PCIe、SMMU/IOMMU 与 LLCC/内存），回传后另行落盘核对；本文档待下批批量记账入包。
