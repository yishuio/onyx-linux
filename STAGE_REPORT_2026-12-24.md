# ONYX-LINUX 阶段性总报告（2026-12-24，全面云端研发）

边界：云端/主机侧非破坏性。未连接/操作真实手机，未 ADB/Fastboot，未 fastboot boot，未改 GPT/分区/槽位，未写分区/刷写，未重锁，未改 AVB/verity，未上传敏感数据，未绕过拦截。

## 一、真正完成
- FD 云端构建：SILICIUM_UEFI.fd 3,145,728B `e71ae14f…a7944`；补丁镜像 3,645,440B `7bed0fa4…61e` 静态验收 14/14；上游镜像 REJECT（预期）。哈希多轮复算一致。
- 构建审计：HEAD/6子模块 commit 三方一致、依赖版本、构建命令还原、SBOM+许可证/供应链/脚本安全、BUILD_MATRIX、3个补丁独立保存（手工重构 diff，已标注，待 git diff 比对放行）。
- 工具与合成测试实际运行：accept 合成、kmi 10/10、fragment 15/15、handoff 合成 36/36、vendor-deps 12/12、静态回归套件 51 pass/0 fail/2 skip（nix/QEMU 不可得）、文档链接 132 条 0 断裂。
- NixOS 草案 P1 修复：登录死锁 fail-closed、USB gadget configfs 草案、pin/死 input 清理（未求值）。
- 研究定版：驱动矩阵、主线零命中核查（torvalds HEAD 82b2a2ee…）、双轨迁移 M0–M7、补丁清单 P1–P22、双系统/恢复定版建议、风险 63 条整合、一致性审计与修正。

## 二、仅完成设计（未实现/未验证）
- UEFI→Linux 交接（FDT 单发布、initrd LoadFile2、GOP 机会性、EBS 时序）：设计定版，C 实现未做。
- NixOS 最小系统/initramfs/USB/SSH：草案静态级，无 nix 求值/构建。
- 双系统独立 linux+ESP：条件实施建议，未动分区。
- 桌面 GNOME→KDE 门禁、主线平台骨架、探针日手册：设计/草案。

## 三、等待真机验证（需用户单独批准）
- RAM-only 探针（UEFI 执行、GOP、内存图、FDT 位置、槽位重试、ramdisk 通道、UDC/ADSP）。
- KMI 真实 CRC（需真实 vendor .ko 样本：固件包选择或授权导出）。
- 备份采集（★门禁、异地快照）、官方包 T1→T0、ARB、fastboot 通道。
- 一切写分区/GPT/切槽/刷写/存储布局实施。

## 最大卡点
1. 真实 KMI 样本 + 探针授权（双门）。
2. 环境漂移：构建时 apt 工具当前缺失，复现构建需批准重装；克隆树 git/pip 核对需 plain-words 放行。
3. 供应链：Binaries 闭源 blob 无 LICENSE、pip/nuget 无哈希锁定。
4. nix/QEMU 环境缺失。

## 下一步建议（主机侧可先行）
批次4a DtPlatformDxe 源码审计、GKI stub config 核查、0008 对齐语义核对、跟踪上游 SM8735/WCN7750/825；用户侧决策：构建树核对放行、固件样本包、备份采集、探针授权。

---

# 更新版 V2（2026-12-24 11:08 CST 汇总，原文保留不改）

边界不变：云端/主机侧。未连接/操作真实手机，未 ADB/Fastboot，未刷写/写分区/改 GPT·槽位，未重锁，未改 AVB，未上传敏感数据，未绕过拦截。所有 FD/img/内核产物 UNVERIFIED、禁止刷写。

## 一、KMI 突破（样本侧全关闭）
- 官方国行包 OS3.0.303.0.WOLCNXM Fastboot 包六步核验 PASS：双索引一致、最终小米官方域名 cdnorg.d.miui.com（新加坡 OSS 镜像同 ETag/大小）、WOLCNXM/_cn_ 无 MIXM、MD5 ee24015b18… 前缀与文件名后缀实证、SHA256 b3a4f529c5e14b4c8ef6dc4f7ca2a55ff4fbee57969a2bbe3f134542a95c7618、实测 10,781,814,919 B（索引 11.6GB 为单位误标）、misc.txt 自证 device=onyx/onyx.cn、anti_version=1、vbmeta SHA256_RSA4096 flags=0（逐分区 verify 未做）。存 firmware/，不打包不分发，未运行包内脚本。
- .ko 全集只读提取：vendor_dlkm 394 + system_dlkm 96（与本机计数吻合）+ vendor_boot ramdisk 435，并集 630 名；firmware/ko-manifest.tsv 925 条含 SHA256/vermagic，溯源 firmware/PROVENANCE.md。
- 真实解析 925/925（哈希与 manifest 逐条一致）：导入唯一符号 6344、跨模块期望 CRC 冲突 0；导出 4529、冲突 0；模块互引 4959 边 CRC mismatch 0；向内核索要必需集 3905。
- module_layout CRC 三来源全同 0x4e276f37：6.6.57 vendor 与 6.6.77 GKI ABI 指纹一致，vermagic 伪矛盾实证。
- 原厂内核导出表提取 8692 条（普通 3328+GPL 5364）；vendor 必需 3905/3905 CRC 全等、missing 0；kmi-check 正式比对 PASS 6344/6344、mismatch/missing 0。
- 依赖图：depends 边 1200、环 0、缺失 0；闭包 ufs_qcom 37/dwc3-msm 35/msm_drm 79/msm_kgsl 55/nt38771_touch 93/qca_cld3_wcn7750 52。报告 docs/kernel/KMI_REAL_ANALYSIS_2026-12-24.md。
- 基线修正：样本内核 = ACK android15-6.6-2025-03_r15（4a507830d8909940399dbc711cc4d0bf54f4069b），非此前 8d05d8f2…（设备 KSU 内核对应 deprecated 分支）。
- 未关闭：候选自建内核 symvers（用户已于 11:07 CST 明确确认 checkout/构建 ACK，构建进行中，结果未出不得预称）、protected 符号面、CFI/DT/运行时、U1 本机逐字节等同、ARB 设备侧。

## 二、UEFI 链（V1 后新增）
- OnyxDtPublishDxe 骨架接入 onyxPkg 构建成功（51 images，FVMAIN 未溢出），FD 54b14818…/img b919ad95… 验收 14/14。
- SEC 生产端 HOB 落位构建成功：Arg0 x19 管线+原创守卫（所有权先于解引用、initrd 必需、fail-closed），48B HOB/GUID 与 DXE 消费者一致，FD c3c51e90…/img 64ae5dd9… 验收 14/14，五标记 M1–M5 在 FD。生产/消费静态链闭合，运行时零验证。
- SEC 守卫合成负例 53/53；A1–A6 文本级全关闭（38 PlatformSecLib 全不写 x19）；探针清单 P-01..05 主机备齐、P-06..22 待真机/备份/授权，NO-GO 不变。

## 三、并行成果（A–D + 第三方/备份）
- A NixOS stage1：init+gadget 脚本草案（空钥 fail-closed、dropbear :2222、NCM 172.16.42.1/24、RAM-only），合成 20/20；UNVERIFIED 未构建未上机。
- B 主线：sm8735.dtsi/xiaomi-onyx.dts 骨架（全 disabled、27 TODO、不抄他机参数）+ 上游补丁八系列细化；未编译零验证。
- C CI：check-patches-hob-docs.py 27/27，全套回归 53 pass/0 fail/2 skip（nix/QEMU 缺失），链接 157 条 0 断裂。
- D 驱动：DRIVER_MATRIX §7 依赖链/故障隔离，L0 首发子集冻结（UFS/gadget+SSH/充电遥测/帧缓冲进，触摸/WiFi/音频/GPU 硬渲染出），优先级 充电安全>gadget/SSH>host/音频。
- 第三方 ROM/REC 影响 + 备份采集手册：官方包唯一恢复骨干、第三方仅辅助、LineageOS 无官方 onyx（wiki onyx=OnePlus X 误刷危险）、划区须在刷第三方前定版、KMI 重采条件。

## 四、真正完成 / 仅设计 / 等真机（V2 口径）
- 真正完成（主机侧实证）：FD 三代构建+验收、SEC/DXE 静态链、守卫合成、固件核验与 .ko 全集、KMI 样本侧 CRC 全等、依赖图、CI 回归 53/0/2。
- 仅设计/草案：NixOS stage1、主线 DTS 骨架、桌面门禁、双系统独立分区、探针手册执行。
- 等真机/单独授权：RAM-only 探针、★备份采集+异地、第三方刷写、一切分区/GPT/槽位/刷写。
- 最大卡点更新：双门已解其一（KMI 样本门关闭，候选 symvers 构建中）；剩余主门 = 备份★+探针授权；次要 = protected 面/CFI 运行时、nix/QEMU 缺失、供应链哈希锁定。
