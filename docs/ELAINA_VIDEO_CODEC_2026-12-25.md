# 伊蕾娜补线结论落盘：视频编解码 Iris/Venus 现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。视频编解码本地未立项，不进 L0/L1/L2 分级，不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）视频编解码线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。伊蕾娜只核查、未提交任何东西。

## 1. 驱动与用户态：iris 路径基本成形

- iris 驱动已覆盖 SM8550/8650/8750，H.264/HEVC/VP9/AV1 解码与 H.264/HEVC 编码 stateful V4L2 路径基本成形，GStreamer 可直接用（转达）。
- FFmpeg v4l2m2m seek/DRC 有坑，VA-API 靠新近 qcom-va-driver 桥接（转达；「新近」成熟度未本地复核，不得预设可用）。
- 本地对照：本地源码依据登记 iris compatible 至 `qcom,sm8750-iris`/`qcom,milos-iris`、无 SM8735 资源（`docs/hardware/DRIVER_FEASIBILITY_PHASE2.md`），与转达覆盖范围方向一致；SM8735 无现成 compatible/资源定义，不得称驱动已支持 onyx。

## 2. 门槛在固件签名：节点默认禁用 + staging 启用

- 通用 vpu 固件在 linux-firmware 可再分发，但零售机 TZ 大概率只认 OEM 签名版（转达推断；「大概率」非实测，onyx TZ 接受度未验）。
- Pad 3 上游 DTS 因此把 iris 节点留 disabled（设备专属 vpu35_4v.mbn 与通用版不同）（转达；vpu35_4v 为 Pad 3 设备专属名，不得当 onyx 固件名）。
- 建议按节点默认禁用 + 用户 staging 设备固件后启用规划（转达建议）。
- 本地对照：与 R-070 供给未满足（6/7）、镜像不得内置专有固件口径一致；本地固件反向表登记 EVA/VPU 19 件未被需求/子集命中（`docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md` §5），只登记不判可加载，onyx VPU 固件名/签名链本地未定版。staging 规划与 modem 固件自有提取口径同形态，未立项。

## 3. SM8735 未知项：不得套用 SM8750 参数

- SM8735 VPU 代际/pipe 数/固件名/HFI 代际公开查不到，不能预设复用哪代 ops（转达；查不到 ≠ 不存在）。
- iris 节点还需 pixel/non-pixel stream IOVA 描述，SM8750 的 600MB 边界不能照抄（转达；600MB 为 SM8750 数值，不得写入 onyx DT 设计）。
- EL1+Gunyah 在位是 PAS 前提，与共存路线一致（转达判断；与 `ELAINA_TEE_NPU_VIRT_2026-12-25.md` §3 同口径，Mu 启动 EL1 仍为推断非实测）。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| iris 驱动 | 覆盖 SM8550/8650/8750，stateful V4L2 编解码路径基本成形，GStreamer 可用 | 转达；本地无 SM8735 资源登记一致 |
| 用户态 | FFmpeg v4l2m2m seek/DRC 有坑，VA-API 靠 qcom-va-driver 桥接 | 转达；成熟度未复核 |
| 固件门槛 | 通用 vpu 固件可再分发，零售 TZ 大概率只认 OEM 签名版 | 转达推断；onyx 接受度未验 |
| Pad 3 先例 | 上游 DTS iris 节点 disabled，设备专属 vpu35_4v.mbn | 转达；固件名不得套 onyx |
| 规划建议 | 节点默认禁用 + 用户 staging 设备固件后启用 | 转达建议；本地未立项 |
| SM8735 参数 | VPU 代际/pipe/固件名/HFI 查不到，IOVA 600MB 边界不得照抄 | 转达；不得套用 SM8750 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补时钟子系统线（GCC/RPMh/TCSR 等），PCIe、SMMU/LLCC 两线在跑，回传后另行落盘核对；本文档待下批批量记账入包（现 594 条目）。
