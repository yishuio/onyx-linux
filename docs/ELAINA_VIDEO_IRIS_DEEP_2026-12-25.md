# 伊蕾娜补线结论落盘：视频 Iris 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本地分级不变：**视频编解码未立项，不进 L0/L1/L2 分级**，不阻塞真机三步。她已核对研究包 667 条目版为基准。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）视频 Iris 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。本文件是此前视频编解码落盘（ELAINA_VIDEO_CODEC）之后的深查细化，不覆盖旧文件。

## 1. 主线现状：三代 Iris、VPU3x HFI Gen2

- 【已验证（转达）】SM8550/8650/8750 Iris 主线，VPU3x HFI Gen2，解 H264/HEVC/VP9/AV1、编 H264/HEVC。代际 8550 VPU30、8650 VPU33、8750 VPU35 评审中；驱动 6.15，8750 platform data 6.18 stable。
- 本地对照：本地源码依据登记 iris compatible 至 `qcom,sm8750-iris`/`qcom,milos-iris`、无 SM8735 资源（`docs/hardware/DRIVER_FEASIBILITY_PHASE2.md`），与转达覆盖范围方向一致；代际/platform data 版本号本地未逐项复核，SM8735 无现成 compatible/资源定义，不得称驱动已支持 onyx，也不得预选 VPU33/35 ops。

## 2. 零售滞后 SoC：签名固件是门槛

- 【已验证（转达）】零售滞后 SoC：dtsi 默认 disabled，板级签名固件启动齐才启用；linux-firmware 通用文件 ≠ 零售 TZ PAS 接受。GStreamer 1.28 解编、FFmpeg v4l2m2m 无 AV1、qcom-va 实验未主线。
- 本地对照：与 R-070 供给未满足（6/7）、镜像不得内置专有固件口径一致；本地固件反向表登记 EVA/VPU 19 件未被需求/子集命中，只登记不判可加载，onyx VPU 固件名/签名链本地未定版。节点默认禁用 + 用户 staging 设备固件后启用的规划（旧落盘转达建议）不变，未立项。用户态成熟度（GStreamer/FFmpeg/qcom-va）本地未复核，不得预设可用。

## 3. EL1/EL2 与 PAS

- 【已验证（转达）】Gunyah EL2 + Linux EL1 常规 PAS 可用；Linux EL2/KVM 旧 PAS 不可用。
- 本地对照：与本地 EL1+Gunyah 简化条件同口径（Mu 启动 Linux 为 EL1 仍是推断、非实测）；探针设计未假设 EL2，虚拟化不列近期目标。PAS 可用性不得当 onyx 实证。

## 4. SM8735 未知项

- 【查不到（转达）】SM8735 VPU 代际/pipe/固件签名/PAS/HFI/IOMMU，不预选 VPU33/35。
- 本地对照：本地同样未采集；iris 节点 pixel/non-pixel stream IOVA 描述与 SM8750 600MB 边界不得照抄（旧落盘口径不变）。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 主线 | 8550/8650/8750 Iris、VPU3x HFI Gen2、解四编二 | 转达已验证；本地无 SM8735 资源登记一致 |
| 代际 | VPU30/33/35，驱动 6.15、8750 data 6.18 stable | 转达已验证；本地未逐项复核 |
| 零售 | dtsi 默认 disabled，签名固件齐才启用，通用文件 ≠ TZ 接受 | 转达已验证；R-070 未满足不变 |
| 用户态 | GStreamer 1.28 解编、FFmpeg 无 AV1、qcom-va 实验 | 转达已验证；成熟度未复核 |
| PAS | EL1+Gunyah 常规 PAS 可用，EL2/KVM 旧 PAS 不可用 | 转达已验证；EL1 仍推断 |
| SM8735 | 代际/pipe/固件/PAS/HFI/IOMMU 查不到 | 转达查不到；不预选 VPU33/35 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 VoLTE/IMS、eSIM/UIM 两线，与 PCIe 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
