# 伊蕾娜补线结论落盘：initramfs/UKI 构建深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。initramfs/UKI 构建路线不进探针/L0 分级变更，不改 UKI v4 绑定、不阻塞真机三步。本文与既有 ACPI/DT、Secure Boot、EFI runtime、TPM 等深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）initramfs/UKI 构建深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 787 条目版为基准核对；只核查、未提交任何东西。本线首批子线中断已重跑；第三线未读 tuna 原文，节点数值不升级，TUNA 仅作前提、kera 不引。

## 1. 结论先行

- 【已验证（转达）】NixOS 26.11 移除 scripted initrd，只剩 systemd-initrd（26.05 起默认）；早期逻辑须改 `systemd.services` 显式依赖。
- 【推断（转达）】路线：systemd-initrd + 裁剪 + zstd 压缩 + 真 UKI（linuxaa64、ukify sections），generation 重打包/重签自研；Lanzaboote 的 NoKI 只借思路、不直接采用。
- 【已验证（转达）】UKI 为 PE Type 2，cmdline 固化仅在 Secure Boot 下强制；Mu 未发布默认值，addon 追加有双 OS 串扰风险。
- 【查不到（转达）】onyx 上 NixOS/Mu UKI/`boot.uki` 闭环先例。
- 【推断（转达）】SoC 基础驱动 built-in，UFS/USB/根文件系统进 initrd，GPU/WiFi/ADSP/相机留 stage2；首里程碑为控制台+gadget shell+只读 UFS。
- 【已验证（转达）】UFS 在 defconfig 为 module，2026 年 m→y 提议未被接受，须自有 fragment。
- 本地对照：本地探针 UKI v4 无 `.dtb` 段、DT 唯一来源固件 `EFI_DTB_TABLE_GUID` 已定版；转达「单 dtb 内嵌、`acpi=off` 可绕」与本地定版冲突，**不采信不实施**（与 ACPI/DT、Secure Boot、TPM 深查口径一致），UKI v4 绑定不变。本地 L0 闭包 89 件（vendor_boot 未签名、CRC/protected 交集零）为探针 initrd 现行口径，转达裁剪清单只登记、待 L1/L2 与 NixOS stage1 定版时再议，不据转达改 fragment/闭包。

## 2. NixOS initrd

- 【已验证（转达）】scripted→systemd 迁移：Commands 改 service、`extraBin`、by-uuid、LUKS 对齐、askpass/systemctl；【推断（转达）】26.11 断言与 QEMU 验证，rebuild 成功不证 stage1 可用。
- 【源码依据（转达）】available 模块经 udev 在 initrd 总加载，stage2 的 includeDefault 为 PC 口径，allowMissing 可放行；【已验证（转达）】全模块数百 MiB、固件可达约 700 MiB 量级；【推断（转达）】`includeDefault=false` 最小集（UFS/pinctrl/clock/regulator/gadget/显示/dm），`allowMissing=false` 且关键驱动 `=y`。
- 【已验证（转达）】LUKS/LVM 开关、文件系统工具、`neededForBoot` 齐；【推断（转达）】不复用 HyperOS userdata、独立分区，LVM 非目标，btrfs 注意排序。
- 【源码依据（转达）】`extraFirmwarePaths` 固件不跟随模块、WiFi 易失效；压缩支持 zstd/xz/gzip，【推断（转达）】选 zstd（`RD_ZSTD`），UKI 断言固件仅 stage1 所需；默认 Args【查不到】。
- 【已验证（转达）】initrd 与 UKI 正交，ukify 支持 devicetree 单 dtb；NixOS 原生无 SB，Lanzaboote NoKI 约 196 KB 避开约 41 MB 整份；【推断（转达）】每代整份 UKI 使 ESP 线性增长、保留 3–5 代，须自研重签，Mu 未发布完整性口径，aarch64 有据、Mu 兼容【查不到】。
- 【已验证（转达）】aarch64 为一等支持，mobile-nixos 有 SDM845/8150/QCS6490、Ruby fb gadget、sheng 先例；【推断（转达）】借经验不借代码。
- 【已验证（转达）】`debug_shell`（tty9）、rescue、break、log 在 scripted 下失效；【推断（转达）】串口/gadget/fb 至少留一通道，debug/release 分离。
- 【源码依据（转达）】dm-verity generator、pcrlock 齐；【推断（转达）】hash/签名/cmdline 在 Mu 上防损坏，TPM【查不到】，measured boot 远期。
- 本地对照：本地 NixOS minimal 求值通（断言 1534/0）、stage1 三入口与公钥真源已定版，全构建等 aarch64 builder；转达 26.11 scripted 移除只登记为版本迁移风险，不据转达改 pin/配置。LUKS/dm-verity 未立项。

## 3. UKI

- 【已验证（转达）】linuxaa64 stub 为 PE 签名，sections 含 linux（必需）/initrd/cmdline/dtb/osrel/uname/sbat；dtbauto/hwids 不用，pcrsig/ucode/splash 不加，PCR11 度量 UKI、addon 进 PCR12；ukify inspect 可查。
- 【已验证（转达）】dtb 替换/fixup、dtbauto 覆盖存在；【推断（转达）】单 dtb、SB 关时 `acpi=off` 可绕但不宣称锁定。**本地不采**（见 §1 本地对照）。
- 【已验证（转达）】addon 有专属/全局之分、追加有序，SB 关时无验签门；【推断（转达）】不用全局 addon，专属禁用并告警。
- 【已验证（转达）】configurationLimit、`boot.uki`、tries 机制在，installer 闭环【查不到】，Lanzaboote aarch64/dtb【推断】完整 UKI 须评估 ESP 紧张度。
- 【已验证（转达）】Type 1 分离、Type 2 自动发现，loader 在 ESP VFAT；【推断（转达）】单 FAT32、`\EFI\BOOT\BOOTAA64.EFI` + `EFI/Linux` 按 generation+tries，不用 XBOOTLDR，counting/bless 有 FAT 风险、不替代良好代保留。
- 【已验证（转达）】ukify 整 PE 签名、Qualcomm sbsign、dtb 嵌随签、Lanzaboote 自动签；原生闭环【查不到】；【推断（转达）】私钥不进 store/ESP、同批 sbverify 验旧代。
- 【已验证（转达）】Qualcomm 套件 Type 2 `efi.bin`、aa64 Image 多 DTB FIT（linuxx64 为笔误）；【推断（转达）】Mu NoSB、S20 分离未 UKI【查不到】，Mu 菜单 LoadImage/fixup 须理论 PE 实测。
- 本地对照：本地第二段设计正是唯一登记 USB FAT32 仅 `\EFI\BOOT\BOOTAA64.EFI`、故意利用 F-3 自动执行、F-4 永不选，与转达 Type 2 路径同向；但本地 UKI v4 无 `.dtb` 段、cmdline 内嵌定版、stub unsigned，签名/重签路线未定版，不据转达实施。

## 4. 迁移裁剪

- 【已验证（转达）】三代 DTS 驱动增量可复用框架、板级重写，compatible 须自证；UFS PHY/regulator/USB2/simpledrm/RPMh/PMIC 本轮未核，SM8735 DTS【查不到】。
- 【推断（转达）】`=y`：GCC/pinctrl/RPMh/icc/SMMU/SPMI/regulator/GDSC/simpledrm/earlycon；`=m` 进 initrd：UFS/PHY/scsi/dwc3/gadget（ACM/ECM/RNDIS）/根 FS/dm；`=m` 不进 initrd：MSM/Adreno/DSI/touch/audio/camera/ath/BT/remoteproc/IPA/PCIe；`=n`：他 SoC/NFS/RAID/debug。sheng 先例不抄数值。
- 【推断（转达）】最小清单不进 Adreno/WCN/ADSP/相机完整 firmware；`includeDefault=false`、`allowMissing=false` 有约 700 MiB 反证。
- 【推断（转达）】firmware 留 stage2；转达称 WCN786x 未确认不预置——**本地口径优先**：无线芯片已定 WCN7750（样本级）、icnss2 集成、ath12k 无条目，786x 推断不采信。
- 【已验证（转达）】linux-firmware 有 LICENSE.qcom；HyperOS blob 授权【查不到】，本地哈希登记非法律意见。
- 【已验证（转达）】merge_config/fragment/localmod/lsmod 工具链在；【推断（转达）】localmod 首启后再用，HyperOS lsmod 不推导 fragment，未满足项零留、四件套核对。
- 【已验证（转达）】ukify `boot.uki` arm64 单代约 90 MB、256 MB ESP 不下三代（约 92 MB/代）；【推断（转达）】kernel ≤25 MB、initrd ≤40 MB、UKI ≤70 MB、ESP ≥512 MB 推荐 1 GiB 保留 2–3 代，Mu 分区【查不到】、公式联动。
- 本地对照：本地分区仅设计 ESP 1 GiB + linux 64 GiB（PL-01..09 无一整体满足、实施须单独 GPT 授权），与转达 ESP 1 GiB 推荐同向但不定版变更；本地 UKI v4 40,804,352 B 在转达体积预算内。裁剪清单只登记，不改 fragment（layout-neutral 已证）与 L0 89 件闭包。

## 5. 验收与查不到清单

- 【推断（转达）】门序 G0 哈希（tuna 待核）→G1 config 闭包→G2 体积/回滚→G3 cpio firmware 许可→G4 inspect（cmdline/dtb 哈希/PE/addon/ESP 签名）→G5 真机 Mu（dtb/counting/控制台/gadget/UFS/HyperOS）→G6 OTA；26.11 by-uuid/LUKS/debug 分离通道。
- 【推断（转达）】非目标：scripted、mobile-nixos 移植、LVM、measured boot、verity 关键路径、复用 userdata、全模块、桌面/相机/通话/指纹/待机/OTA/SB/dtbauto/Lanzaboote 直接采用。双 OS 隔离：禁挂 Android、不写槽、AVB≠SB、ESP 明文 addon、OTA 覆盖、counting FAT、ESP 满、init 回滚、UFS 只读、FBE、blob 哈希、RTC/充电/USB/热控。
- 明确查不到（转达）：onyx 闭环先例、Lanzaboote aarch64/dtb 闭环、SM8735 DTS、tuna 节点原文、Mu 分区、TPM、默认 Args。结论：骨架成立，墙在 generation/ESP/Mu 加载/SB/cmdline。
- 本地对照：G0–G6 只登记不定版；探针判读（强标记 gadget+SSH、弱信号 INCONCLUSIVE）与第二段授权绑 v4 哈希+`panic=` 秒数不变。
- 来源（转达，未本地复核原文）：docharvest.github.io NixOS 26.05 release notes、uapi-group.org UKI 规范、lore.kernel.org（UFS defconfig）、discourse.nixos.org（systemd-initrd 迁移、initrd 全模块）、freedesktop.org ukify/systemd-stub 手册、mobile.nixos.org options、uapi-group.org Boot Loader Specification、wiki.nixos.org Lanzaboote、github.com/Project-Silicium/Mu-Silicium releases、github.com/MiCode/kernel_devicetree onyx-v-oss、docs.kernel.org quickly-build-trimmed-linux。
