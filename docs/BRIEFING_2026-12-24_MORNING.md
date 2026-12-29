# ONYX-LINUX 晨间汇报稿（2026-12-24 上午，更新版）

> 一句话：主机侧能做的已经做完并闭环——UEFI 固件从“能编”推进到“自备 DT 发布驱动 + SEC 交接守卫已接入并构建通过”；剩下全部是真机门禁，不再是代码问题。
> 红线全程未破：未连接真实手机，未 ADB/Fastboot，未刷写/写分区/GPT/切槽/重锁，未上传敏感数据。所有产物 UNVERIFIED、禁止刷写，静态通过不等于真机可执行。

## 已真正完成（有构建/测试证据）

| 成果 | 证据 |
|---|---|
| onyx FD 云端构建 + 补丁镜像 | FD 3,145,728 B；镜像静态验收 14/14，上游缺陷镜像如预期 REJECT |
| 自备 OnyxDtPublishDxe 接入 onyxPkg（DSC/FDF） | RELEASE 构建 Success，51 images verified；FVMAIN 未溢出，FD 仍恰 3 MiB |
| SEC 生产端 Arg0 管线 + 原创守卫 + 48B HOB | 与 DXE 消费者 GUID/结构一致；拒绝也发布 REJECTED 状态；新 FD `c3c51e90…` / img `64ae5dd9…` 验收 14/14，M1–M5 标记齐全 |
| SEC 守卫合成负例测试 | 53/53 PASS（所有权先于解引用、坏 FDT、initrd 缺失 fail-closed、重叠/溢出拒绝等）；合成模型，非真机证据 |
| A1–A6 寄存器审计 | 文本级全关闭：38 个 PlatformSecLib 实现均不写 x19，92 机型共用同一 SEC；树外 ABL 本体仍未知，列探针观察 |
| 构建树真实核对 | git/pip 实跑关闭完整性疑问；补丁 0003 行号已修正；apt 工具版本与首次构建一致 |
| 静态回归 + 打包备份 | 52 pass / 0 fail / 2 skip，链接 151 条 0 断裂；研究包 8.6M / 144 条目，90 文件备份校验 OK（同卷，非异地） |
| 驱动/内核/NixOS/主线/恢复研究 | 驱动矩阵、ACK GKI+vendor 模块路线、主线迁移 M0–M7、NixOS 最小草案（P1 已修）、双系统/恢复设计定版建议 |

## 仅设计、未验证（不要对外说成已实现）

- UEFI→Linux 运行时交接：生产/消费静态链闭合，但 x0 实际值、保留区与 ABL 放置一致性、串口可见性、GOP/菜单全部零真机验证。
- NixOS 最小系统：草案静态级，无 nix 求值/构建。
- 双系统存储布局：设计比较中，未动分区；generation 回滚不等于系统恢复。

## 卡点（按顺序，全部是决策/真机门禁）

1. **固件样本包**：真实 KMI CRC 需要同版本 vendor `.ko` 样本（Recovery 包只够 KMI；Fastboot 包兼做恢复骨干）。
2. **备份采集 + 异地快照**：探针前 ★ 门禁，目前备份与原件同卷。
3. **RAM-only 探针单独授权**：主机清单 P-01..P-05 已备齐，P-06..P-22 待真机当日确认；结论仍 NO-GO，直到门禁齐备。
4. 存储/GPT 布局：最后，单独授权。

## 如果今天要对外汇报，建议这样说

“Phase 1 的主机侧目标已达成：onyx 的 Mu-Silicium/EDK2 固件可重复构建，自备 DT 发布与 SEC 交接守卫已接入并通过静态验收与合成负例测试。下一步不是继续写代码，而是落实同版本固件样本做 KMI 真实比对、完成备份异地，然后才申请 RAM-only 真机探针。探针通过前，不声称 UEFI 已在真机执行、Linux 已启动或 NixOS 可用。”

索引：`../PROJECT_STATUS.md`、`../TASK_BOARD.md`、`../RESEARCH_INDEX.md`；旧汇报稿 `TOMORROW_BRIEFING.md` 与 `../STAGE_REPORT_2026-12-24.md` 为凌晨版本，已被本稿 supersede（原文保留未覆盖）。
