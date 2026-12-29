# 伊蕾娜补线结论落盘：震动马达现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本地分级不变：**震动不进 L0，维持 L2/后置**，本线不改分级、不阻塞真机三步。她已核对研究包 664 条目版为基准。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）震动马达线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。本文件是此前指纹/NFC/震动合并落盘（ELAINA_FINGERPRINT_NFC_HAPTICS）之后震动单线的细化，不覆盖旧文件。

## 1. 主线现状：binding 有、驱动未合、零售实测查不到

- 【已验证（转达）】SM8550/8650/8750 中只有 8750 PMIH0108 HAP530_HV 有 qcom-spmi-haptics binding；binding 已主线、驱动 2026-11-04 v7 RESEND、DTS v2 撤下，非开箱可用。8550/8650 PM8550 家族 haptics 节点查不到。
- 【查不到（转达）】8550 后零售 mainline/pmOS 震动实测，ishtar/Pad3/Y700 均未含（Y700 明确不支持）。
- 本地对照：本地样本形态与 PMIH 路线不同层（见 §2 双供 I2C），PMIH0108 binding/驱动状态不构成本机通路证据；binding 已合入不得称驱动可用。

## 2. onyx 形态：公开查不到，本地双供已登记

- 【已验证（转达）】onyx 0809 X 轴线性马达，供应商/厚度/谐振/阻抗/电压/驱动 IC 公开全查不到，0809 约 8x9 的通用参数不套。小米两条路线并存：PMIH HAP530 与艾为 AW8697/AW86927 I2C（POCO F3 主线实测、Fairphone 5 AW86927）。
- **本地口径修正**：本地样本已登记双供二选一，不得称驱动 IC 完全未知——`aw8697_haptic@5A`（`awinic,awinic_haptic`，status=ok）与 `sih6887_haptic@6B`（`silicon,sih_haptic_688X`，默认启用）同总线、同 reset/IRQ，`aw8697-haptic.ko`/`si_haptic.ko` 双驱动并存，另有 `qcom-hv-haptics`/`swr_haptics_dlkm` PMIC/SWR 四件与 PMIC LDO vibrator 节点（驱动归属未明），实际通路与本机装配判别未知。odm 波形固件 `aw8697_haptic.bin` 等在册，`aw8697_haptic_nv.bin` NV 来源未知（R-070 子集）；升压参数双套并存（编码未知）。AW86927 与本地 AW8697 是不同型号，不得因同族/他机主线实测假设驱动可直接套用，须核对寄存器/compatible 差异；SIH6887 主线驱动本地未登记。

## 3. 驱动模式与参数风险

- 【源码依据（转达）】PMIH0108 DIRECT_PLAY/FIFO 两模式，FF_CONSTANT/PERIODIC/CUSTOM，无 brake API，auto 模式 10 cycle 25% zero-cross；参考量级 MTP 6667us/3.6V 不套 onyx，period/vmax 须实测、过压是风险。
- 本地对照：该模式/量级属 PMIH 路线，与本地双供 I2C 形态不直接对应，不得移植 period/vmax；本地升压编码（14/95/92）语义未知，过压风险同理适用，参数定版前不试驱动。制动（brake）能力本地未登记。

## 4. 定位与顺序

- 【推断（转达）】第一步确认 PMIH0108 还是外置 I2C/GPIO/PWM，不凭品牌尺寸；用户态 input FF + feedbackd 弱于 Android PWLE primitives，先 memless RUMBLE/GAIN 再 FIFO/RTP/制动。
- 本地对照：第一步本地已收窄为装配判别（AW8697 vs SIH6887 本机是哪颗）+ 实际通路判别（双供 I2C vs PMIC/SWR/LDO），不需从 PMIH/GPIO/PWM 全集重问；判别前不选驱动。PWLE 等效与 feedbackd 衔接本地未立项，顺序推断只作参考。震动维持 L2/后置。
- 【查不到（转达）】SM8735 PMIC/PMIH、onyx 驱动 IC 参数、驱动合入零售验证。本地同样未采集（双供修正见 §2）。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 主线 | 仅 8750 PMIH0108 binding 已合、驱动 v7 未合、DTS 撤下 | 转达已验证；非开箱可用 |
| 零售实测 | 8550 后 mainline/pmOS 震动实测查不到 | 转达查不到 |
| onyx 形态 | 0809 X 轴线性，公开参数/IC 查不到 | 转达已验证；**本地修正**：AW8697/SIH6887 双供已登记、装配未知 |
| 参数 | PMIH period/vmax 须实测、过压风险，MTP 量级不套 | 转达源码依据；本地升压编码未知 |
| 定位 | 先确认驱动形态，FF 先 memless 再 FIFO/RTP | 转达推断；本地收窄为装配+通路判别，L2/后置 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。开工前置：本机装配判别、实际通路判别、NV 来源、升压编码语义、AW86927 驱动与 AW8697 差异核对。伊蕾娜已补 PCIe 一线，与视频 Iris、传感器 SSC 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
