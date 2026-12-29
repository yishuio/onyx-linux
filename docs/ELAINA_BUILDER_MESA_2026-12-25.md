# 伊蕾娜第二批结论落盘：aarch64 builder 额度 + Mesa A825 backport（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未注册/启用任何外部服务、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）第二批线 1、线 2 的回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已逐项标注。线 3（Mu-Silicium Issue/PR 先例与贡献规范）与补线（Adreno 8xx firmware 收录、postmarketOS 支持现状）截至落盘时未回，不在本文件范围。

## 1. aarch64 builder 免费额度（线 1，截至 2026-12-25）

### GitHub Actions

- 公开仓库：标准 arm64 runner 免费不限量；单 job 4 CPU / 16 GB RAM / 14 GB SSD，6 小时上限。
- 私有仓库：Free 档每月 12 美元额度；标准 Linux arm64 单价 0.005 美元/分钟，全额用于 arm64 约 2,400 分钟/月（伊蕾娜推断，由额度÷单价得出，非官方承诺口径）。

### nixbuild.net

- 新账户含 25 CPU 小时免费额度，支持 `aarch64-linux`，注册不需信用卡。
- **初始额度用完后须激活 billing（绑卡）才能继续**；激活后每月至多再给 25 CPU 小时。不绑卡应按**一次性 25 CPU 小时**理解，不得按「每月免费 25 小时」规划长期构建。

### 与本地登记的对账

- 本地 `docs/nixos/BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md` 已按官方页复核「注册含 25 免费 CPU 小时、无需信用卡、未启用 billing 不收费」，与上条一致；但该清单边界节「免费额度 25 CPU 小时/月」措辞与伊蕾娜结论冲突——按本文件修正口径：**不绑卡为一次性额度**，清单原文不回改，后续引用以本节为准，待下批记账 append-only 回填清单。
- 本地既有推荐（nixbuild.net 首验、长期 GitHub Actions 公开仓 `ubuntu-24.04-arm`、Oracle Always Free A1 备选）方向不变；伊蕾娜判断（推断）与之同向：公开仓库用 GitHub Actions 做免费 CI 主力，但 14 GB 磁盘对 NixOS system closure 吃紧；重构建卸载到 nixbuild.net 并设月度 CPU 小时上限控成本。
- 未决不变：builder 选型待用户拍板（推荐 nixbuild.net 首验，注册须用户本人完成）；CI 公开边界待拍板（推荐暂不公开）——公开仓免费不限量不构成提前公开的理由，公开前须先定版公开范围。未注册、未上传、未绑卡。

## 2. Mesa A825 条目与 backport 到 26.3（线 2）

- Adreno 825 设备表条目 commit `955dffdd67` 已于 2026-11-27 落地 Mesa main（MR 46827，作者 Artem Peshkov），但**未进 26.3**：26.3.3 发布说明无 825，落地时亦无 backport 提名标记。与本地登记一致（pin Mesa 26.3.3 设备表 86 条无 825、825 只在主线无 27.x tag）。
- 直接 cherry-pick 到 26.3 大概率不干净（伊蕾娜推断）：该 commit 依赖 26.3 分支点之后引入的 A8xx VPC cache 三分组（`d6007622` / `901c006e`）。
- 可行路径：
  - (a) 连同 VPC cache 分组一起 backport：范围大，波及其他 A8xx 设备；
  - (b) 只把 A825 条目适配回 26.3 的 per-GPU 数值写法：改动最小，符合 Mesa hardware-enabling 例外。**伊蕾娜推荐 (b)。**
- 若向上游提 backport 请求：建议 Cc 原作者与 release manager Dylan Baker，并附真机测试说明（本项目目前无真机 Mesa 测试，须如实说明，不得冒充已测）；赶 26.3.4（2026-12-30）较紧，26.3.5（2027-01-13）更现实。伊蕾娜未提交任何东西，本项目亦未提交；上游发送仍须用户逐项批准。
- 与本地草案对账：本地 `docs/hardware/MESA825_OVERLAY_DRAFT_2026-12-25.md` 的 overlay 草案（单文件 +28 行补丁、求值差集恰一件、未接线）正是路径 (b) 的本地形态，伊蕾娜结论支持该形态而非整段 cherry-pick。M0 仍未定版：2027-02 前推进推荐选 A（本地 backport 草案接线），选 B 则删草案等含 825 的 release；上游 26.3.x 若经 (b) 收录 825，pin 升级后本地补丁可删。

## 3. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| GitHub Actions 公开仓 arm64 | 免费不限量，4 CPU/16 GB/14 GB SSD，单 job 6 小时 | 待公开边界拍板 |
| GitHub Actions 私有仓 Free | 12 美元/月额度，arm64 约 2,400 分钟/月（推断） | 未启用 |
| nixbuild.net | 一次性 25 CPU 小时免费免绑卡；续用须绑卡激活 billing | 待用户拍板+本人注册 |
| Mesa A825 | main 已收（`955dffdd67`），26.3 未收；backport 推荐 (b) 最小适配 | M0 待拍板，未提交上游 |

后续：builder/Mesa 两项均等用户拍板，不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜其余在跑线结论回传后另行落盘核对。
