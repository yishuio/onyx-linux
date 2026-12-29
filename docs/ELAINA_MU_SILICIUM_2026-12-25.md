# 伊蕾娜第二批线 3 结论落盘：Mu-Silicium onyx 先例与贡献规范（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交 Issue/PR。第二批三条（builder 额度、Mesa A825、Mu-Silicium）至此全部交付；补线（Adreno 8xx firmware 收录、postmarketOS 支持现状、mobile-nixos 现状）截至落盘时未回，不在本文件范围。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）第二批线 3 的回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已逐项标注。伊蕾娜只核查、未提交任何东西。

## 1. onyx 状态与先例

- Mu-Silicium 官方 Status 仍列 Poco F7（`onyx`）为 **Inactive**，Linux Boot / USB Host / USB PD 均 ❌。与本地登记一致（本地树 HEAD `96d84de`、onyx Inactive、无可用 onyx UEFI release；伊蕾娜首轮复核同口径：Display/Internal Storage/Side Buttons/USB Device/Mass Storage ✅，USB Host/PD/Windows/Linux Boot ❌，国行覆盖未确认）。
- 公开搜索**未找到**仓库内明确提 `onyx` 的 Issue/PR，也未找到 Linux boot 失败的官方原因。此为「查不到」，**不能证明不存在**（可能在未公开渠道、标题未含 onyx、或已被删除/关闭后未索引）；不得据此宣称上游无人尝试或失败原因已知。
- Actions 片段里有一个 2026-11-21 的「Add USB Host support for onyx」，但作者、是否合并均未验证，Status 仍标 ❌。**不能宣称 USB Host 已支持**；引用时只能称未验证片段，待本地或伊蕾娜复核原文后再定性。

## 2. 贡献规范（伊蕾娜核查）

- 仓库无 `CONTRIBUTING.md`；许可证 BSD-2-Clause。本地 `docs/UPSTREAM_PREP_2026-12-25.md` 原登记「许可证/文件头/DCO 以仓库当日 CONTRIBUTING 为准」——按本节修正：**当日无 CONTRIBUTING 文件**，提交前仍须复核当日上游（本地记录会过期）。
- 已合并 PR 正文普遍采用 Changes / Reason / Checklist 结构，Checklist 含「是否已测」「代码是否清理」两项。
- 未找到强制 DCO（Signed-off-by）证据；不得反推为「明确不需要」，提交前以当日仓库设置为准。
- Review 主要由 Robotix22 把关，常先 request changes 再合并（先例观察，非官方承诺的流程或时限）。
- 新设备初始支持可未测 EFI OS 启动，但已测/未测必须在 PR 中明说；**宣称 Linux Boot 变化需实测证据**——本项目探针未执行、全部静态级证据，任何上游表述不得把 FD 静态验收 14/14 写成启动已验证。

## 3. 对本地上游计划的影响

- 本地 U2 草稿（`docs/UPSTREAM_U2_ONYX_TOML_ISSUE_DRAFT_2026-12-25.md`，onyx.toml `kernel_compression = "gzip"` 一事一帖四问）与上述规范无冲突：Issue 提问不宣称 Linux Boot 变化，推断已在草稿中标注。发送仍须用户逐项批准 + 发送前复核当日上游 HEAD 与 onyx.toml 现值，建议顺序不变（U2 先行）。
- 将来提 onyx PR 的期望（伊蕾娜推断）：标题 `onyx:` 前缀；交代确切型号（国行 `25053RT47C` 与 Poco F7 全球版变体差异主动说明，不得默认等同）、版本/commit、构建命令；已测/未测如实勾选 Checklist。探针执行前若提 PR，只能勾未测并明说静态级证据范围。
- 上游预备顺序不变（U2 → U1 btqca → U3 BootShim → U5 Mesa 不投 → U4 OnyxDtPublishDxe），全部须用户逐项批准才发送；本文件不构成发送授权。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| onyx Status | Inactive，Linux Boot/USB Host/USB PD ❌ | 与本地一致 |
| onyx Issue/PR 先例 | 公开未找到（查不到 ≠ 不存在）；Linux boot 失败原因无官方说法 | 未验证片段 1 条（USB Host） |
| 贡献规范 | 无 CONTRIBUTING，BSD-2-Clause；PR 用 Changes/Reason/Checklist；DCO 未找到强制证据 | 提交前复核当日上游 |
| Review | 主要 Robotix22，常先 request changes | 先例观察 |
| Linux Boot 宣称 | 需实测证据；未测须明说 | 本项目仅静态级，不得冒充 |

后续：上游发送等用户逐项拍板，不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜补线结论回传后另行落盘核对。
