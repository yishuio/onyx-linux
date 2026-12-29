# 伊蕾娜补线结论落盘：固件更新用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。固件更新不进 L0/L1/L2 分级，不改 UKI v4 绑定、不阻塞真机三步。本文与既有 EFI runtime/Secure Boot 深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）固件更新用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。只核查、未提交任何东西。capsule/ESRT【查不到】为转达侧口径，本地口径优先（见本地对照）。

## 1. 结论先行

- 【推断（转达）】双 OS 单权威：HyperOS 唯一管 vendor 固件更新，NixOS 侧 fwupd 只做盘点、不写固件。
- 【已验证（转达）】fwupd 不创造可更新性：无 ESRT/capsule/LVFS 元数据与固件供给，fwupd 无可更新对象。
- 【已验证（转达）】Mu v4.2 无 Secure Boot，onyx Linux 未通（UEFI 本体可运行、Linux Boot 未验证）。
- 【查不到（转达）】capsule、ESRT、相关 EFI 变量、ABL capsule 通路。
- 本地对照：本地定版 **ESP 文件权威**（不依赖 BootOrder/MOK/db，UKI/文件哈希管理），**capsule 非目标、F-4 FFU/Mass Storage 永不选**，**SiPolicy 探针期 A 定版**（介质纪律，B 补丁留 FD 下次重建）；Mu 变量 RAM 仿真不落 uefivarstore、闭源 DXE/logfs 写面未排除、整机零写未证。转达「fwupd 只盘点」与本地口径同向，不构成立项或实施授权。

## 2. fwupd / LVFS / ESRT / capsule

- 【已验证（转达）】fwupd 是更新编排层：可更新性来自固件侧 ESRT 表 + capsule 更新通路 + LVFS（或本地）元数据/供给，三者缺一则无更新可做。
- 【查不到（转达）】onyx/Mu 侧 capsule、ESRT、相关变量与 ABL capsule 通路均无公开证据，不得假设存在。
- 本地对照：本地无 ESRT/capsule 登记，capsule 不能更新 abl/xbl/tz（既有 EFI runtime 深查口径）；vendor 固件供给 R-070 6/7 未满足、零分发，LVFS 供给无从谈起。fwupd 即使打包进 NixOS 也只是盘点工具，不得称「支持固件更新」。

## 3. 双 OS 所有权

- 【推断（转达）】双 OS 单权威：vendor 固件（ABL/XBL/TZ/modem 等）唯一由 HyperOS OTA 管辖，NixOS 不写、不回滚、不并行维护第二套。
- 本地对照：与本地共存口径一致——官方 Fastboot 包为恢复骨干，第三方 recovery 仅辅助；双系统共享状态（SDAM/RTC offset/dload 等）先只读诊断、权威写入者未定版前不写。固件版本漂移（HyperOS OTA 后 DT/模块/KMI 口径变化）须在 OTA 后复核登记，不得默认兼容。

## 4. Mu / Secure Boot 现状

- 【已验证（转达）】Mu v4.2 无 Secure Boot 构建，onyx Linux 未通。
- 本地对照：本地 Mu-Silicium onyx Inactive、无可用 onyx UEFI release，FD 静态 14/14、运行时零验证；SiPolicy 探针期 A 定版，不假设 SB；模块签名 (a) 与 SB PK/db 两套不混同；R-001 Bootloader 已解锁（用户确认），绝不为 green 重锁。

## 5. onyx 迁移与验收

- 【推断（转达）】固件更新用户态非瓶颈、亦非目标：NixOS 侧至多 fwupd 只读盘点，更新权威留 HyperOS。
- 本地对照：**capsule 非目标、F-4 永不选**不变；ESP 文件权威、SiPolicy 探针期 A 不变；不排验收阶梯、不进分级。若未来重议，前置是 ESRT/capsule 实证与供给合规评审，均为独立事项，不阻塞真机三步。
- 来源（转达，未本地复核原文）：fwupd/LVFS 项目文档、Mu-Silicium 发布说明。引用时标转达，不得当本地实测。
