# 伊蕾娜补线结论落盘：EFI runtime 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本结论不改分级、不改 UKI v4 绑定、不授权写变量/capsule/分区。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）EFI runtime 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。结论未明示研究包基准版。她自述本线未独立打开 tuna 原文逐项复核，ramoops/splash 沿用此前结论、不升级等级；Makefile 的 TUNA/KERA 本轮复核。只核查、未提交任何东西。
- 与既有 `ELAINA_ABL_UKI_2026-12-25.md`（UKI/EDK2 供给）、`ELAINA_ACPI_DT_DEEP_2026-12-25.md`（DT 供给与本地定版分歧）互补；本地变量写面登记见 `docs/boot-chain/EFI_VARS_SURFACE_2026-12-24.md`。

## 1. 结论先行：两套 UEFI 分开，Mu 易失隔离、ESP 权威

- 【已验证（转达）】原厂与 Mu 是两套 UEFI：原厂 variable 走 RPMB/QTEE，ExitBootServices 后返回 UNSUPPORTED、经 uefisecapp；Mu 由 ABL 当 kernel 载入、在 Gunyah EL1 自建 DXE runtime，其 variable 自有、≠原厂 RPMB。
- 【推断（转达）】Mu variable 易失/持久未证，NixOS 不应依赖 BootOrder/Token/MOK/db/efi_pstore；以 ESP fallback/loader/UKI/boot-count 文件为权威。
- 【查不到（转达）】8550/8650/8750 零售机 efivarfs 持久性、Mu DSC 的 variable/FVB/EmuNv 配置。
- 【已验证（转达）】onyx 在 Mu v3.6 仍 Inactive，显示/存储/按键/USB device 可用，USB host/PD/Windows/Linux 不可用，release 无 Secure Boot；onyz 不得与 onyx 混同。
- 【推断（转达）】capsule 非目标：Qualcomm capsule 只见 QLI/Dragonwing，零售机与 Mu 均查不到；不能用 capsule 更新 abl/xbl/tz，至多更新自有载荷。
- 【已验证（转达）】`novamap` 绕 SVAM、`noruntime` 诊断关闭后 efivarfs/bootctl 失效。
- 本地对照：本地登记与「两套分开、Mu 不碰原厂变量存储」同向且更严——原厂 `uefivarstore`（512 KiB）只读观察、永不写入，探针前后做元数据 diff（K-5），有变化即 RAM-only 口径降级；Mu 侧 KH 标准后端为 RAM 仿真、不落 uefivarstore，但闭源 DXE 54 件与 logfs 写面未排除，整机零写仍未证，不得称已隔离实证。本地 pstore 双 guard 已定版（`efi_pstore.pstore_disable=1 pstore.backend=ramoops`），样本 `EFIVAR_FS=n`、`EFI_BOOTLOADER_CONTROL=n`，generation/条目管理走 ESP 文件，与转达 ESP 权威同向。ESP 1 GiB+linux 64 GiB 仅设计、PL-01..09 无一整体满足，未实施。

## 2. variable / runtime 服务面

- 【已验证（转达）】variable/time/SVAM/Reset/Monotonic/UpdateCapsule 均有重入限制；GetMemoryMap 是 Boot 服务而非 Runtime，runtime 属性须单独标记。
- 【源码依据（转达）】efivarfs 中 GUID immutable 变量删除后 POST ops 可顶替；efi_pstore NV 默认禁用、小容量填满有风险，onyx 应永禁。
- 【已验证（转达）】RPMB key 在 QTEE，Exit 后 SCM 移交返回 UNSUPPORTED；uefisecapp 2023 年 SM8x50 SMCInvoke 无 listener、写不回，须 QCOMTEE+minkipc+QTEE，2026 年 RB3 有进展；SM8735 SMC 侧是否开放查不到（推断）。
- 【已验证（转达）】X13s 有 RT 清 variable 致 efivarfs 失败的补救先例（笔记本对照）；EDK2 FVB/FTW 或 emulated 易失、auth 形态看 DSC，Mu 模式查不到，Windows BCD 不能证明持久。
- 【已验证（转达）】Gunyah stage2 对 runtime EL1 有限制，授予与双保留、SMC/QTEE Reset 转发均查不到。systemd 以 ESP 为中心，bootctl/默认项/Token/enroll、variable shim/MOK/NV/UKI 最低要求多为可选（推断），Time/Reset 不依赖 RTC/PSCI 为主。
- 本地对照：本地变量写面已逐项登记（DtPlatformDxe 偏好变量 NV 写硬伤已否决 stock、改自备无变量写驱动；BDS BootOrder/BootNext 理论写面；stub Loader*/Stub* 只进 RAM 后端），与转达「不依赖 BootOrder」同向。本地 UKI v4 cmdline 已含 pstore 双 guard、无 efivarfs 用户态写路径，第二段授权绑 v4 哈希 `c4c84aed…83f1b` 不变。Reset/dload、RTC offset、watchdog 停喂数值本地均未采集未定版，探针回退不依赖 EFI Reset/runtime；logfs diff 与 uefivarstore diff 并列归因、不混淆。

## 3. capsule

- 【已验证（转达）】Query/UpdateCapsule 与 ESRT 条目、LastAttempt 落 RPMB；投递两路为内存与 ESP OsIndications。
- 【已验证（转达）】Qualcomm capsule+OSTree 以 slot base 触发，advanced OsIndications NV/RPMB test 不可逆、根在 xbl_config，第三方禁用；Dragonwing 走 U-Boot IoT。
- 【源码依据（转达）】U-Boot mach 2025 板无关选分区、总刷 active 无回退；Mu 自实现 FMP 为推断。fwupd 读 ESRT，LVFS 无 Qualcomm test 分发，推断为空转。
- 【已验证（转达）】EDK2 capsule 件齐，但 ProjectMu Exit 后 UNSUPPORTED、须 on-disk；Kconfig OEM 无 working 实现、推荐 N。零售 A/B OTA 写 inactive、不走 capsule，PBL/XBL/ABL 解锁为末环（推断）；无 FAT ESP、efisp 非 ESP，stock 是否处理查不到。
- 【已验证（转达）】capsule PKCS7/Monotonic 与 Secure Boot PK/db 是两套信任，FMP 另有签名；ESRT 防回滚≠ARB eFuse，触 abl 双墙，限自有载荷。
- 本地对照：本地探针介质纪律已把 capsule 文件列入禁止在场载荷（M-X4），F-4 FFU/Mass Storage 永不选，SiPolicy 探针期 A 介质纪律定版；capsule 本地未立项、不构成更新 abl/xbl/tz 或任何分区的授权。转达「capsule 非目标」与本地恢复骨干（官方 Fastboot 包、★备份门、A/B 冲突复核）同向；ESRT/OsIndications 本地未采集，不得假设 Mu 供给。

## 4. onyx 迁移与门序

- 【已验证（转达）】Makefile 中 tuna/tuna7 为 base、onyx overlay，`CONFIG_ARCH_TUNA`，KERA 独立、无 onyx 对照、禁抄。
- 【查不到（转达）】tuna efi 节点、Mu 包/DSC/MemoryMap/variable/runtime/ACPI/DT 原文。reserved 排除校验非转录源、xbl `qcom,uefimem` 逐 region 对账、runtime 不叠 ramoops/splash、容量动态均为推断/查不到。
- 【推断（转达）】Mu variable 隔离易失、不碰 RPMB 则 HyperOS 不受持久失影响；打通 uefisecapp 共用改坏须审批，ABL 是否读 BootOrder 查不到、只 Mu 侧。
- 【查不到（转达）】Reset dload 污染 HyperOS 的验收、RTC offset 时间主人、watchdog SMC/IRQ 与 Mu 停喂复位数值、Secure Boot 独立 AVB key、ACPI/DT 主路径。
- 【推断（转达）】门序 uefimem→隔离→最小 runtime 声明返回→日志→DT Exit 存活为分水岭；G0 溯源、G1 内存、G2 boot、G3 Exit/SVAM、G4 变量、G5 时间复位、G6 Secure Boot、G7 OS，RPMB 单独。capsule 远期白名单 ESRT、错签、inactive，SB 私钥不落 RPMB/fuse。非目标：OEM/LVFS/stock/provision/共享/AVB/KERA/真机。
- 本地对照：tuna base+onyx overlay 与本地 tuna 命名登记同向（onyx-v-oss 本地未核未采用、不认定代号定版）；转达 G0–G7 门序本地未立项，本地关键路径仍是真机三步（第一段 FD 已授权待主机、userdata 核心集、第二段 UKI v4 绑哈希），runtime/变量持久性须探针枚举 configuration table 与变量后端实测，不能由转达推断替代。本地 FD 静态验收 14/14、运行时零验证，ExitBootServices 成功与 uefivarstore 是否被写均未知。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 两套 UEFI | 原厂 RPMB/QTEE 与 Mu 自建 runtime 分开 | 转达已验证；本地只读/永不写口径同向 |
| Mu variable | 易失/持久未证，不依赖 BootOrder 等 | 转达推断/查不到；本地 RAM 仿真、整机零写未证 |
| 权威来源 | ESP fallback/loader/UKI/boot-count 文件 | 转达推断；本地 ESP 文件管理同向、分区未实施 |
| efi_pstore | onyx 永禁 | 转达源码依据；本地双 guard 已定版入 v4 |
| capsule | 非目标，不能更新 abl/xbl/tz | 转达推断；本地介质禁止、未立项 |
| 门序 | G0–G7、RPMB 单独 | 转达推断；本地未立项，真机三步优先 |

明确查不到（转达）：零售 efivarfs/capsule、Mu DSC、onyx 原文、QTEE 开放、ABL BootOrder/capsule、Reset 转发、RTC、SB key。Mu 易失隔离、capsule 非目标、ESP 权威。

转达来源（本地未复核原文）：https://lore.kernel.org/linux-arm-msm/20230730161906.606163-4-luzmaximilian@gmail.com/ ；https://github.com/Project-Silicium/Mu-Silicium/releases ；https://docs.qualcomm.com/bundle/publicresource/topics/80-70033-4/capsule-update-and-recovery.html ；https://uefi.org/specs/UEFI/2.10/08_Services_Runtime_Services.html ；https://docs.kernel.org/6.0/filesystems/efivarfs.html ；https://www.freedesktop.org/software/systemd/man/devel/sd-boot.html ；https://docs.qualcomm.com/doc/80-70033-27/topic/update_fw_and_os_qualcomm_linux_using_capsule_and_ostree_mechanisms.html ；https://microsoft.github.io/mu/dyn/mu_plus/MsCorePkg/CapsuleRuntimeDxe/ReadMe/ ；https://android.googlesource.com/platform/docs/source.android.com/+/126616c1a409b70b4eeef1db490b62b67286b97c/en/devices/tech/ota/ab_updates.html ；https://github.com/MiCode/kernel_devicetree/blob/onyx-v-oss/qcom/Makefile ；https://squadri.me/posts/asteroids-woa-2-uefi-project/ ；https://lore.kernel.org/lkml/ea295ff6-5395-4470-afc2-76e5e2dc9fb5@kernel.org/T/

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜 IOMMU fault、Secure Boot、TPM/measured boot 三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
