# 伊蕾娜补线结论落盘：Snapdragon mainline UFS/USB 支持现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交任何东西。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。L0 冻结不变：UFS IN、USB gadget+SSH IN。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）补线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断/判断项已标注。伊蕾娜只核查、未提交任何东西。研究包 585 条目版已分享待她核对（本线转达时点）。

## 1. SM8750 主线状态：参考板层面，非零售验证

- 「SM8750 UFS 6.17、USB 6.19」成立，但只是 SoC/MTP 参考板层面，不是零售手机验证；状态页 DP 条目已过时（MTP DP over USB 已进 7.1）（转达）。相邻代主线节奏仅作先例，不得推断 SM8735 已有对应支持。
- Pad 3 是最强零售先例：初始 DTS（2026-12 v3，硬件实测，未确认合入）覆盖 UFS+USB-C 全链，显示/触控/相机/无线留待后续；OnePlus 13/13s 不能算 mainline 零售 USB 验证（转达）。Pad 3 DTS 未确认合入，不得当已合入引用。

## 2. 最高风险未知项：PHY 初始化表

- PHY 初始化表是最高风险未知项：SM8650 需自有 swing 表、SM8750 需 v8 sequences 且 serdes 偏移变化，共享表改动曾打挂 PLL；假设 SM8750 表套 SM8735 不成立（转达）。SM8735 的 UFS/USB 全部 mainline 要素公开查不到（转达）——公开查不到 ≠ 不存在，但无公开依据可套用相邻代表格，与本地「不机械移植他机驱动/DT」纪律一致。
- DP alt mode/PD/suspend 交互仍在修：UCSI mux 竞态、s2idle 拔 USB 复位修复未确认合入；ICE 需显式 DT/配置，不随 UFS 节点自动获得（转达）。
- 相对顺序（伊蕾娜推断）：基础平台与 PHY 表就绪后，UFS 与 USB gadget/host 早于 DP/PD 完整性。

## 3. 本地对照：vendor 闭包路线不变

- 本地 L0 走 vendor 模块闭包而非 mainline：根含 dwc3-msm、ufs_qcom+phy，89 件闭包复算一致（CRC/protected 双向 0，全 vendor_boot 未签名），UFS 与 USB gadget+SSH 为 L0 IN、强标记即 gadget 枚举+SSH；`phy-msm-snps-hs` 缺失已解释（原厂出货即无，实机 HS PHY `hsphy@88e3000` 已在闭包，接受缺失）。主线 UFS/USB 现状不改变 L0 vendor 路线，也不解 DT 供应商闭包与运行时加载/绑定残余（符号闭包 ≠ DT 供应商闭包，运行时 FDT 须含 dtbo 合并）。
- PHY 表风险对本地的含义：mainline 化时 SM8735 的 UFS/USB PHY 初始化表须自有依据，不得套 SM8750 v8 sequences；当前 vendor 闭包内 PHY 件的运行时行为仍未上机验证，不得由 Pad 3/SM8750 先例推断 onyx 可用。
- DP/PD 不在 L0 范围：L0 只要求 gadget 枚举+SSH，DP alt mode/PD 完整性与 suspend 交互为后置项，与伊蕾娜相对顺序推断方向一致，本地分级不变。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| SM8750 UFS/USB | UFS 6.17、USB 6.19，SoC/MTP 参考板层面 | 转达；非零售验证 |
| DP 状态页 | 条目过时，MTP DP over USB 已进 7.1 | 转达 |
| Pad 3 先例 | 初始 DTS v3 覆盖 UFS+USB-C 全链，硬件实测 | 转达；未确认合入 |
| OnePlus 13/13s | 不能算 mainline 零售 USB 验证 | 转达 |
| PHY 初始化表 | 最高风险未知项，SM8750 表不得套 SM8735 | 转达 |
| SM8735 mainline 要素 | UFS/USB 全部公开查不到 | 转达；查不到 ≠ 不存在 |
| DP/PD/suspend | UCSI mux 竞态、s2idle 拔 USB 复位修复未确认合入 | 转达 |
| ICE | 需显式 DT/配置，不随 UFS 节点自动获得 | 转达 |
| 相对顺序 | UFS 与 USB gadget/host 早于 DP/PD 完整性 | 伊蕾娜推断；本地分级一致 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜其余补线（相机/传感器、modem/GNSS、指纹/NFC/震动主线现状）回传后另行落盘核对；本文档待下批批量记账入包。
