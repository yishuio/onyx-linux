# 伊蕾娜补线结论落盘：Secure Boot 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。Secure Boot 不进探针/L0 分级，不改 UKI v4 绑定、不阻塞真机三步。本文与既有 `docs/ELAINA_EFI_RUNTIME_DEEP_2026-12-25.md`（Mu release 无 SB、capsule PKCS7 与 SB PK/db 两套信任）互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）Secure Boot 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 721 条目版为基准核对（722 条目版已分享待她核对）；只核查、未提交任何东西。已补 initramfs/UKI 构建深查一线，与 TPM、RAS/SError 深查维持三线并行。

## 1. Mu No SB Builds、onyx 未验收

- 【已验证（转达）】Mu v4.2 为 No SB Builds（无 Secure Boot 构建）；onyx 未验收。
- 本地对照：与 EFI runtime 线「onyx Mu v3.6 Inactive、release 无 Secure Boot」转达口径同向（版本口径 v3.6/v4.2 并存、本地未复核，不裁决）。本地 Mu-Silicium FD 仅静态验收 14/14、运行时零验证，探针设计本就不假设 SB 存在；SiPolicy 探针期 A（介质纪律）已定版，B 补丁留 FD 下次重建。不得据转达称 onyx SB 已可用或已验收。

## 2. 零售完整 SB PK/shim/MOK 查不到

- 【查不到（转达）】零售机完整 Secure Boot PK/shim/MOK 链查不到。
- 本地对照：本地无 shim/MOK 方案，systemd stub 为 Debian trixie 257.13 unsigned、InRelease PGP 未验；EFI runtime 线已登记不依赖 BootOrder/Token/MOK/db、ESP 文件权威，与「查不到」同向。查不到 ≠ 不存在；模块签名 (a) 保留 protected 表是内核模块层、与 UEFI SB PK/db 是两套信任，不得混同。本地未采集 PK/db 变量（uefivarstore 只读永不写、探针前后 diff 纪律不变）。

## 3. UKI 单 PE 覆盖 dtb、SB 下外部 cmdline 被忽略

- 【已验证（转达）】UKI 单 PE 签名覆盖内嵌 dtb；Secure Boot 开启时外部传入 cmdline 被忽略（以 UKI 内嵌为准）。
- 本地对照（分歧已标注）：本地探针定版**禁 `.dtb`/`.dtbauto` 段**，DT 唯一来源为固件 `EFI_DTB_TABLE_GUID` 运行时 FDT，静态 DTB 禁作运行时 DT——转达「UKI 内嵌 dtb 由单 PE 覆盖」是 SB 语境下的签名覆盖面说明，不构成改用内嵌 dtb 的依据，**不采信不实施**，采用须另行评审+重打包+重绑授权。cmdline 侧本地同向：UKI v4 cmdline（`lsm=bpf`、pstore 双 guard 等）为内嵌定版、不依赖外部传入，绑定不变；SB 未启用时外部 cmdline 行为本地未验，不据转达推断。

## 4. 纠偏：SB⇒lockdown 非主线行为，NixOS 须显式

- 【已验证纠偏（转达）】Secure Boot 自动推导 lockdown 不是主线默认行为；NixOS 侧须显式配置才有 lockdown。
- 本地对照：本地候选 config `SECURITY_LOCKDOWN_LSM` 未设、无 lockdown/IMA 叠加门（`docs/kernel/PROTECTED_SIGNING_2026-12-24.md` 登记），LSM A 显式 bpf-only 已定版（探针/stage2 同选）；即本地现状本就没有 lockdown，与纠偏同向。将来若要 lockdown 须显式决策+改 config/cmdline 并重绑授权，不得假设开 SB 自动获得；kdump 线「lockdown 禁 legacy kexec」转达口径在本地未启用 lockdown 前不适用。

## 5. 三层推断：AVB / Mu SB / UKI，orange 不恢复 green

- 【推断（转达）】信任分三层——AVB（Android 侧）、Mu Secure Boot（UEFI 侧）、UKI 签名（OS 载荷侧）；Bootloader 解锁的 orange 状态不会因上层签名恢复为 green。
- 本地对照：推断只登记、不定版。本地 R-001 为用户确认 Bootloader 实际已解锁，KSU/SUSFS 伪装 `ro.boot.*`/AVB 属性、不得仅凭属性判锁，更不得为恢复 green 去重锁或关保护（安全禁令不变）。三层本地现状：AVB 侧 vbmeta 已备份（★A 集）、未改；Mu SB 不存在（见 §1）；UKI v4 未签名、第二段授权绑哈希而非签名。三层互不替代，任一层启用须单独评审授权。

## 6. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| Mu SB 构建 | v4.2 No SB Builds，onyx 未验收 | 转达已验证；本地 Inactive/静态级同向 |
| PK/shim/MOK | 零售完整链查不到 | 转达查不到；本地无 shim/MOK、ESP 文件权威 |
| UKI 覆盖面 | 单 PE 覆盖 dtb，SB 忽略外部 cmdline | 转达已验证；本地禁 .dtb 段不采信，cmdline 内嵌同向 |
| lockdown 推导 | SB⇒lockdown 非主线，NixOS 显式 | 转达纠偏；本地 lockdown 未设、LSM bpf-only |
| 三层模型 | AVB/Mu SB/UKI 分层，orange 不恢复 green | 转达推断；本地只登记、绝不重锁 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜 initramfs/UKI 构建、TPM、RAS/SError 三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
