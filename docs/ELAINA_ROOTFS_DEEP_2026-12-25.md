# 伊蕾娜补线结论落盘：根文件系统深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。根文件系统不进探针/L0 分级变更，不改 UKI v4 绑定、不阻塞真机三步，不构成任何分区/GPT 变更授权。本文与既有分区设计、UFS、initramfs/UKI、TPM 等深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）根文件系统深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 787 条目版为基准核对；只核查、未提交任何东西。本线 MiCode 原文未读到，TUNA 仅前提不升级，kera 不引，布局/PHY 查不到。

## 1. 结论先行

- 【推断（转达）】落点三选：整块 userdata、切尾部新 GPT、外置；不借 `system_a`/super 逻辑分区。
- 【推断（转达）】首阶段 ext4，f2fs 第二阶段做数据对照，btrfs impermanence 仅实验。
- 【已验证（转达）】不复用 HyperOS 加密：FBE 密钥（KeyMint/metadata/HWKM）不兼容，独立 LUKS2 或不加密。
- 【推断（转达）】dm-verity 只做只读 store 完整性、非可信启动，root hash 钉签名 UKI；无 TPM/SB 时防损坏、fail-closed。
- 【推断（转达）】双 OS 无硬件隔离，root 可整 UFS 裸写，须备 OTA/恢复还原预案。
- 【查不到（转达）】SM8735 UFS compatible/PHY/MCQ/ICE、onyx LUN 布局、HyperOS 改 GPT 容忍度、page size。
- 本地对照：本地分区仅设计 ESP 1 GiB + linux 64 GiB，实施门 PL-01..09 无一整体满足，切分位置未定版；super 物理 11,811,160,064 B、LP 声明 8,053,063,680 B，尾部约 3.5 GiB **禁用**，转达「切尾部」不得解作可用 super 尾部。userdata 514,026,614,784 B，核心集（约 4.89 GiB）未采集，任何切分/格式化讨论都排在 userdata 备份门与单独 GPT 授权之后。ext4 首阶段、LUKS2、verity 均只登记不定版，LUKS 未立项。

## 2. UFS 与分区

- 【已验证（转达）】多 LU 独立 GPT，OEM 编号不可套；动态 super 为逻辑分区 + A/B metadata，boot/dtbo/vbmeta 为物理分区。
- 【推断（转达）】切尾是唯一共存路线：主备 GPT、CRC、对齐、唯一名，userdata 须格式化；super 挤逻辑分区不建议，先例【查不到】。
- 【已验证（转达）】SM8550 legacy 无 MCQ、PHY G4/G5，SM8650 PHY 更新、MCQ 合入【查不到】，SM8750 共享 G5 PCS、自有 base、改表坏 PLL，PHY 表不可借。
- 【已验证（转达）】HWKM mainline 与 Android 不兼容，metadata 不可动；RPMB bsg root 误伤，【推断（转达）】默认限权。
- 【推断（转达）】以 PARTUUID 选根、分区名唯一，sdX 不稳，by-partlabel 重名碰撞。
- 【已验证（转达）】零售先例：Pad 3/Y700 UFS 已验证，相邻机型双系统切 userdata ext4；SM8550/8650 零售双系统【查不到】。
- 本地对照：本地 L0 vendor 闭包含 `ufs_qcom`+`phy-qcom-ufs`+`phy-qcom-ufs-qmp-v4-niobe`，ufshc 靠 dtbo 启用，运行时零验证，UFS L0 IN 不变；GPT 原始条目仍缺，by-name 136 条、39 对 A/B 在册。官改系统 super 7.5 GiB LP 元数据可能重打包，不得假定逐字节等价；第三方 recovery 仅辅助、官方 Fastboot 包为恢复骨干，Linux 划区须在刷第三方系统前定版。

## 3. f2fs / ext4

- 【已验证（转达）】f2fs 为 log-structured，GC/checkpoint 机制；onyx 为 EROFS+F2FS+EXT4、UFS 4.1，Android 负载 ≠ Nix 负载。
- 【推断（转达）】ext4 镜像扩容、fsck、LUKS 成熟，满盘退化平缓；f2fs 离线扩容、不能缩，满盘 GC 尖峰，压缩与 Nix store 重叠。
- 【已验证（转达）】FBE 可跑在 ext4/f2fs 上，但密钥不在文件系统、无 vold 解不开；【推断（转达）】LUKS2 优先，ICE【查不到】。
- 【推断（转达）】若用 f2fs：保守 `background_gc`、`gc_merge`、`atgc`、`nodiscard`+周期 fstrim、留 10–15% 空间，禁 checkpoint disable 持久化。
- 【已验证（转达）】先例 sheng/Fairphone 5/beryllium 用 ext4；【推断（转达）】btrfs 桌面子卷 CoW 张力、不首选。
- 【推断（转达）】store bind 只读、db 可写；整 `/nix` 只读则 rebuild/GC 不行；Mobile 镜像 stage1 generation 契合。
- 【已验证（转达）】断电只保证结构一致、未 fsync 可丢，F2FS checkpoint 延迟；【推断（转达）】ext4 ordered 可预测。
- 本地对照：本地 NixOS minimal 求值通、未构建（等 aarch64 builder），stage2 `root=fstab`，根文件系统类型未定版；转达 ext4 首阶段与本地最小化路线同向，只登记。userdata 核心集未采前不讨论格式化，Download 可选集与 Android 排除口径不变。

## 4. dm-verity 与验收

- 【已验证（转达）】verity 只读哈希树，V/C 校验，FEC 可选（约 0.8%）、仍过哈希；【推断（转达）】首版无 FEC。
- 【已验证（转达）】AVB vbmeta 签名 hashtree+rollback，verity 是执行机制；【推断（转达）】不复用 HyperOS 链。
- 【已验证（转达）】NixOS 镜像 opt-in A/B store verity、repart UUID、root hash；【推断（转达）】收窄到 store。
- 【已验证（转达）】fs-verity 文件级不替代 dm-verity；root hash 进 UKI cmdline，SB 忽略外部、PCR11 度量。
- 【推断（转达）】可信度排序：签名 UKI ≈ AVB > 签名 > 未签名自洽；无 TPM/SB 不防离线改盘。
- 【推断（转达）】验收门：布局传递、fail-closed、更新只读、FEC、双系统门；顺序 ext4 冻结→f2fs 对照→btrfs 后置→加密决策。非目标：AVB 锁机、保密、可写根、借 super、复用 userdata、RPMB 依赖。
- 明确查不到（转达）：UFS 节点、布局、改 GPT 容忍度、page size、MCQ/RPMB 合入、零售双系统先例、MiCode 原文。结论：设计可定、数值缺 tuna 依据、不可借。
- 本地对照：本地 G-D5 已记关闭（hashtree 8/8、crclist 42/42、sparsecrclist 5/5、FEC 抽样），但恢复骨干仍未成立（真机恢复零演练、口令 VM 单副本、userdata 核心集缺失）；verity/AVB 口径与签名 (a) 保留 protected 表定版不混同，绝不为 green 重锁（R-001 已解锁用户确认）。验收门只登记不定版。
- 来源（转达，未本地复核原文）：source.android.com（dynamic partitions、metadata/FBE encryption）、github.com/DotRedstone/nixos-sheng、docs.kernel.org（dm-verity、f2fs）、docs.qualcomm.com storage overview、usenix.org OSDI25、mankier.com veritysetup、android.googlesource.com avb、freedesktop.org systemd-veritysetup-generator。
