# SiPolicy A/B 与 pstore 双 guard 决策一页纸（2026-12-25）

> 主机侧整理，不定版、不碰设备。依据：
> [SIPOLICY_CALLBACK_2026-12-24.md](SIPOLICY_CALLBACK_2026-12-24.md)、
> [PSTORE_EFI_VARS_DECISION_2026-12-24.md](PSTORE_EFI_VARS_DECISION_2026-12-24.md)、
> [PROBE_TWO_STAGE_P04_2026-12-25.md](PROBE_TWO_STAGE_P04_2026-12-25.md)。
> 探针第一段 FD 已授权待主机执行；本文两项均不阻塞第一段，
> 须在第二段 UKI 授权前定版。

## 1. SiPolicy A/B

问题：`ENABLE_SECUREBOOT=0` 时 FD 的文件系统回调仍注册，
任一可写 FAT 卷同时含 `\EFI\Microsoft\Boot\bootmgfw.efi`
与 `SiPolicy.p7b` 时静默删除后者（源码依据，触发条件 T1–T5
全集见原文 §2）。onyx 现有分区面与计划 ESP 均无此组合，
实际概率低，但「RAM-only = 什么都没写」在源码层是条件性的。

| | A 介质纪律 | B 禁用回调补丁 |
|---|---|---|
| 改动 | 零构建改动；探针介质与期间插入的任何介质不得含 Microsoft 组合，介质清单前后 diff | 单文件补丁：`=0` 时 `SetupSecureBoot` 直接返回；须重建 FD、重做静态验收、哈希全换 |
| 效果 | T3/T4 人为不成立 | `=0` 构建彻底无文件系统副作用，`=1` 行为不变 |
| 风险 | 依赖执行纪律；内部卷内容变化（第三方 ROM/REC）不在覆盖内 | 与上游分叉一处（可上游化）；已授权的第一段绑定哈希作废须重授权 |
| 现状 | P-04 已按 A 冻结：第一段零介质、第二段介质无 Microsoft 目录、scanner 已备 | 未实施，P-04 明确列为纵深防御后续项 |

**推荐：探针两段用 A，B 留到 FD 下次因其它原因重建时顺带落。**
理由：A 已使触发面不成立且不作废已授权哈希；B 的收益是把
条件性陈述变机制保证，值得做但不值得单独重建+重授权。
长期形态仍是 B，A 降为纵深防御。

## 2. pstore 双 guard

问题：候选内核 `EFI_VARS_PSTORE=y` 且默认不禁用，ramoops
注册失败时 EFI 后端可能接管，panic 时以 NV 变量写
`dump-type*`，破 RAM-only 前提（源码依据，原文 §1.3）。

| | 双 guard（推荐） | 不加 guard 靠注册顺序 | 接受 EFI 写 |
|---|---|---|---|
| 实现 | cmdline `efi_pstore.pstore_disable=1 pstore.backend=ramoops` | 无 token，押 ramoops 先注册 | 不禁用，EFI 作 fallback/主后端 |
| ramoops 成功 | console 2 MiB + pmsg 2 MiB 取证 | 同左 | 同左（fallback）/ 只剩 dmesg（主后端） |
| ramoops 失败 | 无 pstore 后端，取证降级，**不写变量** | EFI 接管写 NV 变量 | 写 NV 变量 |
| 定性 | fail-closed | fail-open | 显式破 RAM-only |

**推荐：双 guard 定版。** UKI v3 cmdline 已含双 token
（静态验收 ACCEPT_STATIC_ONLY），定版只是把既有实现登记为
决策，不改镜像、不换哈希。代价须明示接受：ramoops 失败时
无事后日志、布局无 dmesg record 区与 ECC、共享区可能覆盖
Android 旧崩溃日志、收割须先再进 stage1 而非先启 HyperOS。

## 3. 待用户定版（第二段授权前）

1. SiPolicy：A（推荐，探针期）/ B（立即重建，授权重走）
2. pstore：双 guard（推荐）/ 改选并明示接受变量写风险
3. 附带：`panic=` 秒数、ramoops 共享区覆盖接受与否

未定版前第二段不授权；第一段 FD 不受影响（零介质、无内核）。
