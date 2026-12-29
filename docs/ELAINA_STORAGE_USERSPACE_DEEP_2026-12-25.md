# 伊蕾娜补线结论落盘：存储用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本文与既有根文件系统深查、UFS PHY/host 深查互补，不覆盖原件，不构成分区/GPT 授权。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）存储用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。UFS 料号/discard 粒度【查不到】为转达侧口径，本地口径优先（见本地对照）。

## 1. 结论先行

- 【已验证（转达）】回收走周 fstrim 定时批处理，不同于挂载同步 discard：批处理避免同步 discard 的延迟尖峰与写放大抖动。
- 【已验证（转达）】文件系统分级：ext4 为基线，btrfs 实验，f2fs 作对照（移动闪存优化但需数据对照再定）。
- 【已验证（转达）】udisks 只做盘点/挂载服务，不做决策；内部 UFS 必须设 automount 防线，防止桌面自动挂载内部盘分区（尤其 HyperOS/userdata 分区）。
- 【查不到（转达）】UFS 料号、discard 粒度（最小回收单元/对齐）。
- 本地对照：与本地根文件系统定版同向——**首阶段 ext4**，f2fs 第二阶段数据对照，btrfs impermanence 实验；不复用 HyperOS FBE 加密，独立 LUKS2 或不加密。**分区仅设计 ESP 1 GiB + linux 64 GiB，实施门 PL-01..09 无一整体满足**，本文不改变该状态。**super 尾部约 3.5 GiB 禁用**（物理 11,811,160,064 B、LP 声明 8,053,063,680 B），转达任何「切尾部」说法不得解作可用 super 尾部。userdata 核心集仍未采集（★残余），udisks automount 防线在分区实施前只登记不实施。

## 2. fstrim 与 discard

- 【已验证（转达）】周 fstrim（systemd timer 批处理）为常规姿势；同步 discard（挂载选项）逐删除同步回收，延迟与耐久性均不占优。
- 【查不到（转达）】本机 UFS discard 粒度与对齐，未采集前 fstrim 参数不写死数值。
- 本地对照：本地 UFS 闭包（`ufs_qcom`+`phy-qcom-ufs`+`phy-qcom-ufs-qmp-v4-niobe`）运行时零验证，discard 行为未实测；fstrim 定时只登记为用户态姿势，不进 UKI v4 绑定、不在探针期启用写面回收。

## 3. 文件系统分级

- 【已验证（转达）】ext4 基线（成熟、工具链齐、崩溃一致性可预期）；btrfs 实验（子卷/快照契合 impermanence，但移动 UFS 长稳数据薄）；f2fs 对照（闪存友好，GC/checkpoint 行为需本机数据）。
- 本地对照：与本地定版一致（ext4 首阶段、f2fs 第二阶段对照、btrfs 实验）；dm-verity 只读 store 完整性非可信启动、root hash 钉签名 UKI 的本地口径不变。文件系统选择不解锁分区门，PL-01..09 仍无一满足。

## 4. udisks 与 automount 防线

- 【已验证（转达）】udisks 提供盘点与挂载 D-Bus 服务，本身不决策挂载策略；桌面 automount 默认可能挂载内部 UFS 上的可见分区。
- 【推断（转达）】内部 UFS 需显式防线（udev 规则/udisks 忽略标记/挂载策略），双 OS 共存时防误挂、误写 HyperOS 分区。
- 本地对照：双 OS 无硬件隔离、root 可整 UFS 裸写的本地风险登记不变；automount 防线只登记，实施随分区设计一并评审，未授权任何真机挂载试探。PARTUUID 选根、super 逻辑分区不借用的本地口径不变。

## 5. onyx 迁移与验收

- 【推断（转达）】顺序：只读盘点（料号/粒度采集）→ ext4 基线只读挂载验证 → fstrim 批处理标定 → automount 防线验收 → f2fs/btrfs 对照实验。
- 本地对照：存储用户态不进 L0 分级变更，L0 UFS IN 仅指 vendor 闭包只读枚举前置；分区/GPT 实施仍须 PL-01..09 满足+单独 GPT 授权。验收不得以「能挂载」代替 discard/掉电一致性验证，不得称存储可用。
- 来源（转达，未本地复核原文）：fstrim/udisks/ext4/btrfs/f2fs 项目文档与公开资料。引用时标转达，不得当本地实测。
