# ONYX-LINUX：原厂固件样本来源与 vendor .ko 离线提取路径

- 设备：Redmi Turbo 4 Pro 国行（`onyx`，型号 `25053RT47C`，Qualcomm SM8735，HyperOS 3 / Android 16，原厂内核 6.6.77）
- 日期 / 上游访问日期：2026-12-24（Asia/Shanghai）
- 范围：公开免费、只读文本研究。**未下载任何固件、未运行克隆/包内代码、未装依赖、未构建、未碰设备、未登录账号、未分享私人信息。** 本文只新增本文件；文中所有提取/校验步骤均为未来计划，执行前须用户确认（见 §7）。
- 前置：[KMI_OFFLINE_CHECK_PLAN.md](KMI_OFFLINE_CHECK_PLAN.md)（D2 原厂 `.ko` 样本是最大卡点；版本对应、完整性、只读不扩散、不运行来历不明代码四道数据门禁）、[KERNEL_REUSE_FEASIBILITY.md](KERNEL_REUSE_FEASIBILITY.md)（605 已加载模块、vendor_dlkm 394 + system_dlkm 96、140 个未匹配、vermagic 6.6.57）、[../risk/RISK_REGISTER_UPDATE.md](../risk/RISK_REGISTER_UPDATE.md)（R-005/R-013/R-017/R-018/R-023/R-035；恢复骨干 = 官方国行 Fastboot ROM + 备份，G6 未解除）。
- 证据等级沿用既有约定：`已验证（本项目）`（交接资料只读采集 / 主机实测）/ `已验证（第三方）`（公开记录，本项目未复现）/ `源码依据`（官方文档/源码文本）/ `理论兼容` / `未知`。第三方索引站的说法单独标信任等级（§2.3），不升级为官方事实。

## 0. 结论先行

1. **目标版本已可锁定到候选包，但「与本机样本等同」尚未证明。** 本机 vendor/bootimage/vendor_dlkm/system_dlkm 指纹为 `OS3.0.303.0.WOLCNXM`（`已验证（本项目）`，交接资料），故 KMI 样本的首选候选是同版本国行包：Fastboot `onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz`（第三方索引记 11.6 GB）或 Recovery 全量 `onyx-ota_full-OS3.0.303.0.WOLCNXM-user-16.0-c2d008638e.zip`（同索引记 9.0 GB）。文件名/大小目前只有第三方索引证据（信任等级 T1，§2.3），**本次未在小米官方页面上直接核到 onyx 国行条目**，下载前必须先过 §6 校验链与 §7 确认清单。
2. **两个包用途不同，不要混为一谈**：只为 KMI `.ko` 样本，Recovery 全量包更小、且 `payload.bin` 清单自带逐分区 SHA-256；同时要补 R-018 恢复骨干，则需要 Fastboot 包（线刷脚本 + `images/` 全量镜像 + `anti_version.txt`）。是否两个都下，由用户决定（§7 Q1）。
3. **CN 与 Global 绝不混用**（R-023）：版本串区域段 `CN`（`WOLCNXM`）对 `MI`（`WOLMIXM`，POCO F7 Global `25053PC47G`）是第一道筛子；代号同为 `onyx` 不构成互换依据。第三方索引页把 `25053RT47C/25053PC47G/25053PC47I` 并列在同一 China 页下，恰说明索引页的机型栏不可信、只能认版本串与文件名。
4. **最小提取集远小于全包**：`vendor_dlkm` + `system_dlkm`（+ 若存在 `odm_dlkm`）的 `lib/modules/*.ko` 与 `modules.load/dep/alias/blocklist`，加 `vendor_boot` ramdisk 中的第一阶段模块（140 个未匹配模块的主要嫌疑来源，R-005），加溯源小件（`vbmeta*.img`、`anti_version.txt`、各分区指纹）。其余分区只记哈希、不解包、不运行包内任何脚本/二进制。
5. **下载本身是下一步的门禁动作**：约 9.0–11.6 GB 下载 + 选择性提取约需预留 15 GB（Recovery 路线）至 35 GB（Fastboot 全解包路线，估算见 §7.2）。本机主机 2026-12-24 实测可用约 149 GB（`已验证（本项目-主机）`），空间不是瓶颈；瓶颈是来源可信度与版本对应的人工确认。

## 1. 本机版本基线与未知点

| 项 | 值 | 证据 |
|---|---|---|
| 型号 / 代号 | `25053RT47C` / `onyx`（国行） | `已验证（本项目）` |
| vendor 等分区指纹 | `Redmi/onyx/onyx:15/...OS3.0.303.0.WOLCNXM`（bootimage/vendor/vendor_dlkm/system_dlkm 同） | `已验证（本项目）` |
| system 指纹 | `Xiaomi/missi/missi:16/...16OS3.1...`，与 vendor 异构（R-003） | `已验证（本项目）` |
| 内核 | `6.6.77-android15-8-g8d05d8f2439f6-ab10018436-4k`（`/proc/version`；含 KSU/SUSFS，uname/cmdline 可伪装，R-002） | `已验证（本项目）` |
| 安全补丁 | 2026-03-01 | `已验证（本项目）` |
| 模块清单 | 已加载 605；`/vendor_dlkm/lib/modules` 394 个 `.ko`、`/system_dlkm/lib/modules` 96 个；140 个已加载未匹配可见清单；`bluetooth` 未在可见目录找到 | `已验证（本项目）` |
| vendor 模块 vermagic | 多为 `6.6.57-android15-8-4k` / `6.6.57-android15-8-gec8b9cedb7ab-4k` + `SMP preempt mod_unload modversions aarch64` | `已验证（本项目）` |

未知点（决定样本结论上限，逐项保留 `未知`）：

- **U1 包内 vendor_dlkm 与本机是否逐字节相同**：同版本官方包的 vendor_dlkm 理论上应与出厂/OTA 后分区一致（`理论兼容`），但本机经历异构指纹（system 已是 OS3.1 世代、vendor 停在 OS3.0.303），OTA 是否只更新了部分分区、vendor_dlkm 是否被单独改动过，均`未知`。因此离线包样本只能先标「同版本官方样本」，与本机模块哈希逐一对上（若日后获准只读导出本机清单比对）后才能升级为「本机等同样本」。
- **U2 305/306 是否改动模块集**：索引显示国行已有 `OS3.0.305.0.WOLCNXM`、`OS3.0.306.0.WOLCNXM`（及 Android 17 世代 `OS4.0.4.0.XOLCNXM`）。新版包的模块 CRC 世代可能已漂移；为 KMI 比对**必须用 303**，不能用「最新版」代替。305/306 仅在恢复骨干语境下另议，且受 ARB 约束（U3）。
- **U3 ARB 索引**：设备侧与各包 `images/anti_version.txt` 均未核（R-018）。只提取 `.ko` 不刷机时 ARB 不构成障碍；但若该包同时承担恢复骨干，ARB 未核清前不得据此承诺可恢复。
- **U4 包内结构细节**：`images/` 下是单个 `super.img`（含全部逻辑分区）还是另有独立 `vendor_dlkm.img` 等、文件系统是 erofs 还是 ext4、`vendor_boot` ramdisk 的压缩格式与模块位置，全部要等下载后只读列目录才能确认；本文 §4 按通用结构写分支，不预设。
- **U5 140 个模块的真实来源**：`vendor_boot` 第一阶段 ramdisk 是主要嫌疑（AOSP 结构上 vendor_boot 存第一阶段模块，`源码依据`，§4.3），但也可能含 `odm_dlkm`/`vendor`/`odm` 等处；样本提取必须全覆盖排查，不能只取两个 dlkm 就宣布完整（KMI 计划 §2 门禁 2）。

## 2. 国行官方包的公开来源

### 2.1 官方渠道（信任等级 T0 的入口，本次核对结果）

- 小米官方 ROM 下载入口在小米社区（Xiaomi Community）ROM Downloads 区，官方说明称 Recovery ROM 与 Fastboot ROM 均在此按机型/版本提供，Fastboot 需桌面端（`源码依据`：小米社区官方帖，https://new.c.mi.com/global/post/101089 ，访问 2026-12-24；该帖最后更新 2024-02-01，入口形态可能已变）。
- 本次以公开文本检索核对「miui.com/download 下 onyx/Redmi Turbo 4 Pro 国行条目」，**未检索到可直接引用的官方页面文本**（`未知`：是国行入口不在公开索引、需站内导航，还是已迁移，均未证实）。这不等于官方包不存在——交接资料已记录「官方 CN Fastboot/Recovery 完整包可用（OS4.0.4.0.XOLCNXM 11.0/8.7 GB；OS3.0.305.0.WOLCNXM 10.8/8.4 GB；OS3.0.306.0.WOLCNXM 10.8/8.4 GB）」（交接包 §4.2，`已验证（本项目）`的转述；其原始来源未在交接包内逐条给出 URL，故在本文件降为线索、需复核）。注：交接包的 GB 数与 §2.2 索引的 GB 数相差约 1.074 倍，正是 GiB↔GB 换算（11.6 GB ≈ 10.8 GiB，9.0 GB ≈ 8.4 GiB），两处量级互相印证（本文件推算）。
- 官方文件服务器域名（第三方转述，待下载时实证）：`*.d.miui.com`（如 `cdnorg.d.miui.com`、`bn.d.miui.com`、`ultimateota.d.miui.com`）及小米在阿里云的对象存储。判据用法见 §6：**最终下载主机名是来源可信度的第一证据**，索引页写什么不算数。

### 2.2 第三方索引线索（T1：只作线索，不作下载依据）

xiaomirom.com 的 onyx China 页（https://xiaomirom.com/en/rom/redmi-turbo-4-pro-onyx-china-fastboot-recovery-rom/ ，访问 2026-12-24，页面自称收录官方 ROM）列出国行包如下（节选与本机相关版本；大小为该站标注的 GB）：

| 版本 | 类型 | 文件名（索引转述） | 大小 | 索引日期 |
|---|---|---|---|---|
| OS3.0.303.0.WOLCNXM | Fastboot | `onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz` | 11.6 GB | 2026-04-14 |
| OS3.0.303.0.WOLCNXM | Recovery 全量 | `onyx-ota_full-OS3.0.303.0.WOLCNXM-user-16.0-c2d008638e.zip` | 9.0 GB | 2026-04-29 |
| OS3.0.305.0.WOLCNXM | Fastboot / Recovery | `onyx_images_OS3.0.305.0.WOLCNXM_20260713.0000.00_16.0_cn_060128b2c7.tgz` / `onyx-ota_full-OS3.0.305.0.WOLCNXM-user-16.0-3870687768.zip` | 11.6 / 9.0 GB | 2026-07-13 / 2026-08-05 |
| OS3.0.306.0.WOLCNXM | Fastboot / Recovery | `onyx_images_OS3.0.306.0.WOLCNXM_20260924.0000.00_16.0_cn_5475416774.tgz` / `onyx-ota_full-OS3.0.306.0.WOLCNXM-user-16.0-17ed95af98.zip` | 11.6 / 9.0 GB | 2026-09-24 / 2026-10-11 |
| OS4.0.4.0.XOLCNXM | Fastboot / Recovery | `onyx_images_OS4.0.4.0.XOLCNXM_20261114.0000.00_17.0_cn_a7720b1b6c.tgz` / `onyx-ota_full-OS4.0.4.0.XOLCNXM-user-17.0-0343091c69.zip` | 11.8 / 9.3 GB | 2026-11-14 / 2026-11-16 |

文件名结构本身含多重自洽信息，可作下载前筛查：代号 `onyx`、版本串含区域 `CN`、Fastboot 名含 `_cn_` 与构建日期、Recovery 名含 `ota_full`（全量而非增量）与 `user-16.0`；末尾 10 位十六进制据第三方说法是文件 MD5 的前 10 位（§6.1，`已验证（第三方）`级说法，本项目未实证）。注意该索引页同时把 Global/India 型号并列在 China 页下、且把 `onyx` 与 POCO F7 混称——**索引页的机型归属不可信**，只有版本串区域段与文件名可作筛查，且仍须 §6 校验链兜底。

同类 T1 索引还有 Xiaomi Firmware Updater（xmfirmwareupdater.com，自称社区志愿项目、非小米官方，下载按钮指向小米服务器）与 MiFirm（mifirm.net，商业固件数据库）；本次未逐页核对其 onyx CN 条目，列为下载前交叉核对的第二索引候选（§6 步骤 1 要求两个独立索引对文件名/大小/MD5 一致）。

### 2.3 信任等级定义（本文件约定）

| 等级 | 定义 | 用法 |
|---|---|---|
| T0 | 小米官方页面（c.mi.com / miui.com 官方入口）直接给出的链接，且最终主机为小米域名（`*.d.miui.com` 等） | 可作下载依据（仍须 §6 完整性校验） |
| T1 | 第三方索引（xiaomirom.com / XM Firmware Updater / MiFirm 等）转述官方文件名/大小/MD5，下载最终落到小米域名 | 只作线索；两个独立 T1 一致 + 最终主机为小米域名 + §6 校验全过，才可升级使用 |
| T2 | 第三方自有服务器托管、网盘转存、改名/重打包、来历不明 zip/tgz | **不推荐、不使用**；无法建立与官方包的等同性，KMI 样本与恢复骨干均不接受 |

### 2.4 CN vs Global 不可混用（R-023）

- 国行：`25053RT47C`，版本串 `...WOLCNXM`（区域 `CN`），文件名 `onyx_images_..._cn_...` / `onyx-ota_full-...`。
- Global（POCO F7）：`25053PC47G`，版本串 `...WOLMIXM`（区域 `MI`），文件名通常含 `onyx_global`。交接资料与内核报告均记录社区树/Device-Binaries 默认 Global 基线（如 `OS3.0.7.0.WOLMIXM`），与本机 CN 基线不同。
- 后果面（`已验证（本项目）`风险登记）：射频/基带/OTA/启动失败乃至变砖；对本任务而言还有更直接的一层——Global 包的 vendor 模块集与 CN 可能不同（外围/区域配置差异），拿 Global `.ko` 做 CRC 比对，结论对本机无效。**下载前筛查第一条：版本串必须含 `WOLCNXM`，文件名不得含 `global`/`_mi_`/`MIXM`。**

## 3. 两种包的取舍

| 维度 | Recovery 全量包（.zip，9.0 GB） | Fastboot 包（.tgz，11.6 GB） |
|---|---|---|
| 内部结构（通用，onyx 待证 U4） | `payload.bin`（A/B OTA 格式，`CrAU` 头 + manifest + 逐分区操作与 SHA-256）+ `payload_properties.txt` 等；逻辑分区在 payload 中逐个给出 | `images/*.img`（boot/init_boot/vendor_boot/dtbo/vbmeta*/recovery/固件…）+ `images/super.img`（动态分区容器）+ `flash_all.sh/.bat`、`flash_all_lock.*`、`images/anti_version.txt`（交接包 MULTIBOOT § 记录的通用结构） |
| 取 `.ko` 路径 | payload 提取指定分区（`vendor_dlkm`/`system_dlkm`/`vendor_boot`/`vbmeta*`）→ 文件系统镜像 → 取 `lib/modules` | 选择性解 tgz 取 `images/super.img` + `vendor_boot.img` + `vbmeta*.img` → `lpunpack` 出逻辑分区 → 同左 |
| 完整性自证 | 强：payload manifest 逐分区 SHA-256 + 元数据签名（§6.3） | 中：靠 vbmeta 描述符哈希链（§6.4）；`super.img` 本身无包级清单 |
| 恢复骨干价值 | 弱：不能替代线刷恢复（R-018） | 强：官方恢复主干本体（含 ARB 文件与全量固件镜像） |
| 风险面 | 低：纯离线解析，不涉及刷写脚本 | 中：包内含可执行刷写脚本——**只读列目录、绝不运行**（含 `flash_all_lock` 更不得触碰） |
| 适用结论 | **只做 KMI 样本 → 选它**（更小、自证更强） | **KMI + 恢复骨干一并落实 → 选它**；或两包都下、互为交叉校验（同版本两包的 vendor_dlkm 哈希应一致，可证 U1 的一半） |

增量 OTA 包（`ota` 非 `ota_full`、或文件名含源版本）不适用：其分区内容是差分，离线重构需要源分区镜像。只认 `ota_full`。

## 4. vendor .ko 离线提取路径（原理，只研究不运行下载物）

### 4.1 总原则

- 全程主机侧只读解析：先列目录/清单、记哈希，再选择性提取；**不运行包内任何脚本/二进制**（`flash_all.*`、包内工具一律只当文本/数据看）；提取工具只用公开可审计的格式解析器（§4.5），固定版本并记录来源。
- 防路径穿越：解 tar/zip 前先看成员清单，拒绝绝对路径与 `../` 成员；提取目录与原始包分离，原始包只读保留、哈希入档。
- 最小提取：只取 §4.4 清单；其余分区不解包（只在清单层记名与哈希），减少专有二进制落盘面（§5）。

### 4.2 Fastboot 包路径

1. `tgz` 列目录确认结构（U4）：预期 `images/super.img`、`images/vendor_boot.img`、`images/vbmeta.img`、`images/vbmeta_system.img`、`images/boot.img`、`images/anti_version.txt` 等；若出现独立 `images/vendor_dlkm.img`/`system_dlkm.img`（部分小米包型），则跳过 super 步骤直取。
2. `super.img` 是动态分区容器：`liblp` 元数据描述逻辑分区（system/vendor/product/odm/system_ext/`vendor_dlkm`/`system_dlkm`/`odm_dlkm` 等，带槽位后缀如 `vendor_dlkm_a`），本身不是文件系统（`源码依据`：AOSP 动态分区文档 https://source.android.com/docs/core/ota/dynamic_partitions ，访问 2026-12-24）。若为 Android sparse 格式，先 `simg2img` 转 raw（或用支持 sparse 的 `lpunpack` 模式）；`lpdump` 先读元数据（分区名/大小/组/槽位）存档，再 `lpunpack` 只提取需要的逻辑分区。
3. 注意 hashtree/footer：带 AVB hashtree 的逻辑分区镜像尾部附 hashtree 与 vbmeta footer，文件系统本体小于分区镜像；提取工具/文件系统解析需按 footer 里的原始镜像大小截断或容忍尾部数据（§6.4），否则 erofs/ext4 解析可能报错或误读——这是格式原理，onyx 实际布局`未知`。

### 4.3 Recovery 包路径与 vendor_boot

1. zip 列目录确认 `payload.bin` 与 `payload_properties.txt`；payload 提取工具按 manifest 只提取指定分区（`vendor_dlkm`、`system_dlkm`、若有 `odm_dlkm`、`vendor_boot`、`vbmeta`、`vbmeta_system`、`boot`），提取时逐分区核 manifest SHA-256（§6.3）。A/B OTA payload 中逻辑分区逐个给出、一般不含 `super` 容器（通用结构，onyx 待证）。
2. `vendor_boot.img`（boot header v3/v4）：含 vendor ramdisk（v4 为多 fragment 表：platform/recovery/dlkm 等）+ DTB + bootconfig。AOSP 结构上 vendor_boot 存第一阶段 init 加载的内核模块（`源码依据`：https://source.android.com/docs/core/architecture/partitions/vendor-odm-dlkm-partition ，访问 2026-12-24）。提取 ramdisk 后按其压缩格式（gzip/lz4 等，onyx 待证）解 cpio，取 `lib/modules/*.ko` 与 `modules.load` 等。**140 个未匹配模块的排查重点在此**；同时注意 ramdisk 模块可能与 vendor_dlkm 重名重复，须以哈希去重并记录来源分区。
3. `vendor_dlkm`/`odm_dlkm` 在 super 内为逻辑分区，内容为 `lib/modules/` 下的 `.ko` + `modules.load` + depmod 产物（`modules.dep/alias` 等）（`源码依据`同上 AOSP 页）；`system_dlkm` 同理为 GKI 模块分区。本机路径 `/vendor_dlkm/lib/modules` 394 个、`/system_dlkm/lib/modules` 96 个与此结构对应（`已验证（本项目）`）。

### 4.4 文件系统层与最小提取集

逻辑分区镜像的文件系统二选一（onyx 待证 U4）：

- **erofs**：只读压缩文件系统，Android 系统分区常用。`erofs-utils` 的 `dump.erofs` 看元数据、`fsck.erofs --extract=<dir> [--path=<子树>]` 校验并提取（可只提 `lib/modules` 子树）（`源码依据`：fsck.erofs 手册 https://man.archlinux.org/man/fsck.erofs.1.en.txt ，访问 2026-12-24；上游 git.kernel.org erofs-utils）。
- **ext4**：`e2fsprogs` 的 `debugfs` 默认只读打开镜像，`dump`/`rdump` 导出文件/目录，无需挂载（`源码依据`：debugfs 手册 https://manpages.debian.org/wheezy/e2fsprogs/debugfs.8.en.html ，访问 2026-12-24）。避免 loop 挂载（需 root 且有写风险）；如必须挂载，只用 `ro` 且对副本操作。

最小提取集（KMI 比对 + 溯源，缺一不可的标 ★）：

| # | 内容 | 用途 |
|---|---|---|
| ★1 | `vendor_dlkm/lib/modules/*.ko` 全集 + `modules.load`/`modules.dep`/`modules.alias`/`modules.blocklist`（若有） | 必需集主体（预期约 394 个，以包内实际为准） |
| ★2 | `system_dlkm/lib/modules/*.ko` 全集 + 同上清单 | GKI 模块导出表/身份降级核对（预期约 96 个） |
| ★3 | `vendor_boot` ramdisk `lib/modules/*.ko` + `modules.load` 等 | 140 个未匹配模块排查（R-005） |
| 4 | `odm_dlkm`（若存在）同上；`vendor/lib/modules`、`odm/lib/modules`（若存在）只列清单确认有无 `.ko` | 完整性排查，防漏源 |
| ★5 | `vbmeta.img`、`vbmeta_system.img`（及链式 vbmeta 若有） | §6.4 哈希链校验 + rollback index 记录 |
| 6 | `boot.img`（只记哈希；必要时离线看内核版本串/config 存在性） | 世代交叉核对（6.6.77 与否） |
| 7 | `images/anti_version.txt`（Fastboot 包）、各分区 `build.prop` 指纹行（vendor/system） | ARB 记录（R-018）、版本对应自证（U1） |
| 8 | 包级清单：文件名、字节大小、MD5、SHA-256、下载主机名、索引来源、访问日期 | 溯源入档（KMI 计划 §2 门禁 1） |

提取后立即生成 `.ko` 哈希清单（SHA-256 + 来源分区 + vermagic 后缀统计），与本机已知计数（394/96/605/140）对照；计数对不上先查来源完整性，不进入 CRC 比对。`.ko` 本体只存本机工作区、不上传、不进公开仓库（§5）。

### 4.5 工具链清单（公开工具名与原理；本阶段不安装、不运行）

| 环节 | 工具（公开来源） | 原理 | 备注 |
|---|---|---|---|
| 列目录/选择性解包 | 系统 `tar`/`unzip`（或等价只读列举） | 归档成员清单 + 按名提取 | 先清单后提取；防路径穿越 |
| sparse→raw | `simg2img`（AOSP `system/core/libsparse`） | Android sparse chunk 还原 | 仅当镜像为 sparse |
| super 元数据/提取 | `lpdump`/`lpunpack`（AOSP `liblp`，`platform/system/extras/partition_tools`） | 读 LP 元数据、按 extent 切逻辑分区 | 先 `lpdump` 存档再提取指定分区 |
| payload 提取 | AOSP `ota_extractor`（update_engine）或社区 `payload-dumper-go` | 解析 `CrAU`+manifest、按操作重构分区并核 SHA-256 | 优先 AOSP 工具；社区工具须审源码/固定版本（`已验证（第三方）`级） |
| erofs 提取 | `fsck.erofs`/`dump.erofs`（erofs-utils） | 校验 + 按路径提取子树 | `--path=lib/modules` 最小提取 |
| ext4 提取 | `debugfs`（e2fsprogs，只读模式） | 直接读 ext 结构导出文件 | 不加 `-w`；不用 loop 挂载 |
| boot/vendor_boot 解析 | AOSP `unpack_bootimg.py`（mkbootimg） | 按 header v3/v4 切 kernel/ramdisk/DTB/fragment | ramdisk 再按压缩格式解 cpio |
| vbmeta 解析/校验 | AOSP `avbtool`（`platform/external/avb`） | `info_image` 列描述符；`verify_image` 核哈希链 | §6.4 |
| CRC 比对 | 本项目 `scripts/kmi-check.py`（草案，合成自测通过） | 解析 `.ko` `__versions` 与 `Module.symvers` | 见 KMI 计划；D4 vendor 导出表待样本到位后补 |

工具获取原则（未来执行时）：优先发行版签名仓库或 AOSP/上游源码，固定版本与哈希；不下载来历不明的预编译「解包神器」；解析在隔离目录进行，输入视为不可信数据。

## 5. 合法性边界（非法律意见）

- **自有设备 + 官方包 + 本地研究**：从小米官方渠道取得对应自有设备的完整包、在本机离线提取模块做兼容性分析（读 `__versions`/vermagic/哈希），属设备所有者恢复/升级用途的延伸，本项目按「常规可接受」处理（承 KMI 计划 §2 D2）。本文不提供绕过下载限制、付费墙、账号校验或地区限制的方法；若官方入口要求登录/校验，停下来由用户决定，不代登录。
- **不分发原厂二进制**：提取出的 `.ko`、固件、分区镜像含小米/高通等专有代码，**不得上传、再分发或提交公开仓库**；对外报告只含哈希、计数、符号名与 CRC（比对对象本身）、文件名与版本串。工作区内的样本目录应与可公开文档分离存放。
- **GPL 内核与专有模块是两条线**：Linux 内核为 GPL-2.0（带 syscall 例外）（`源码依据`：https://docs.kernel.org/6.8/process/license-rules.html ，访问 2026-12-24）；ACK/MiCode 公开源码可按 GPL 使用，但这不授予分发专有 vendor 模块的权利。单个 `.ko` 的 `MODULE_LICENSE` 各异（GPL/专有并存，onyx 逐模块`未知`），不逐个查清前一律按专有处理。MiCode 源码不完整/与出厂二进制对应关系未决（内核报告 §3.2）是厂商 GPL 合规议题，不改变本项目「不分发二进制」的自律边界。
- **不刷写、不降级**：本任务只取样本。包到手不等于授权刷机；恢复骨干的实际使用（`flash_all.sh`/MiFlash Clean all、ARB 核对、备份）是另一道需用户单独授权的门禁（R-018），且永不使用 `flash_all_lock`、不重锁、不绕 ARB。

## 6. 完整性核对流程（下载后、提取前，任一步失败即停）

1. **来源交叉**：两个独立 T1 索引（或 T0 官方页）对文件名、版本、大小一致；最终下载主机为小米域名（`*.d.miui.com` 等），记录完整 URL 主机名与访问日期。主机名对不上 → 按 T2 处理，停。
2. **文件名筛查**：代号 `onyx`、版本 `OS3.0.303.0.WOLCNXM`、区域 CN、无 `global/MIXM`；Recovery 包须 `ota_full`。任一不符 → 停（R-023）。
3. **包级哈希**：记录字节大小；计算 MD5 并核对（a）文件名末尾 10 位应为 MD5 前 10 位（第三方说法，实证或证伪都记录），（b）索引公布的完整 MD5（若有）；另算 SHA-256 入档。MD5 只证「与索引所指文件一致」，不证官方真实性——真实性靠步骤 1 的主机名 + 步骤 5 的 vbmeta 签名链。大小与索引标注（11.6/9.0 GB）应在 GB/GiB 换算内一致，偏差异常 → 停。
4. **包内自证（Recovery 路线）**：payload manifest 逐分区 SHA-256 在提取时全核；`payload_properties.txt` 的 `FILE_HASH`/`FILE_SIZE` 与实测对照；zip 结构完整性（成员清单无异常路径）。任一分区哈希不符 → 整包作废重下，不局部采用。
5. **vbmeta 哈希链（两路线共通）**：`avbtool info_image` 解析 `vbmeta.img`/`vbmeta_system.img`：记录算法、rollback index、flags、链式分区与公钥指纹；描述符应覆盖 `boot`/`vendor_boot`/`dtbo`（hash 描述符）与 `system`/`vendor`/`vendor_dlkm`/`system_dlkm` 等（hashtree 描述符，root hash+salt）（`源码依据`：AOSP AVB 文档 https://android.googlesource.com/platform/external/avb/+show/1d9f4ab/README.md ，访问 2026-12-24）。用 `avbtool verify_image` 或等价只读校验核对已提取分区与描述符一致。注意：离线无法独立确立小米公钥的信任根（预期指纹`未知`），故此步证的是「包内自洽 + 与官方主机来源一致」，不是绝对真实性证明；flags 若含禁用 verity/verification 位，记录并上报，不自行解释为正常。
6. **世代自证**：提取后核对 vendor 指纹行 = `OS3.0.303.0.WOLCNXM`、模块 vermagic 后缀统计与本机记录一致（6.6.57 世代）、`.ko` 计数与 394/96 对照（§4.4）。对不上 → 样本世代存疑，停并复盘 U1/U2，不进入 CRC 比对。
7. **入档**：§4.4 #8 清单 + 本节每步结果写入样本溯源记录；原始包与提取物哈希清单一并保留，后续 KMI 报告引用哈希而非二进制。

## 7. 下载前需用户确认清单

### 7.1 确认问题（逐项）

- **Q1 下哪个包**：(a) 只下 Recovery 全量 303（9.0 GB，KMI 样本足够）；(b) 只下 Fastboot 303（11.6 GB，KMI + 恢复骨干）；(c) 两包都下（约 20.6 GB，可交叉校验 U1）。推荐：若 R-018 恢复骨干要一并落实选 (b) 或 (c)，否则 (a)。
- **Q2 来源路径**：接受「T1 索引指路 + 最终落小米域名 + §6 全校验」的路径，还是要求先由用户在官方入口（小米社区 ROM Downloads / 设备系统更新）确认官方链接再下？若官方入口需登录账号，由用户本人操作，本项目不代登录。
- **Q3 存放位置与保留期**：样本目录放工作区何处、原始包保留多久（建议至少保留到 KMI 比对与恢复骨干验证完成）；确认不上传/不进公开仓库的存放方式（§5）。
- **Q4 工具获取**：§4.5 工具届时从发行版仓库/AOSP 源码获取并固定版本，是否同意届时安装（本阶段不装）；`payload-dumper-go` 等社区工具是否接受，还是只用 AOSP `ota_extractor`。
- **Q5 与本机比对的后续授权**：是否日后授权只读导出本机模块哈希清单（§8）以关闭 U1；不授权则样本结论上限为「同版本官方样本」。
- **Q6 明确不做的事**：确认本次下载不附带任何刷写/降级/切槽授权；恢复骨干的实际演练另行授权（R-018）。

### 7.2 大小与存储估算（注明来源/估算性质）

| 项 | 数值 | 性质 |
|---|---|---|
| Recovery 全量 303 下载 | 9.0 GB（≈8.4 GiB） | T1 索引标注；与交接包 305/306 的 8.4 GiB 量级一致 |
| Fastboot 303 下载 | 11.6 GB（≈10.8 GiB） | T1 索引标注；与交接包 10.8 GiB 量级一致 |
| Recovery 路线工作空间 | 预留 ≥15 GB（包 9.0 + 选择性提取分区与 `.ko` 集，提取量`未知`、按 ≤5 GB 估） | 估算 |
| Fastboot 选择性提取 | 预留 ≥20 GB（包 11.6 + `super.img` 选择性解出 + `lpunpack` 指定分区；sparse 转 raw 可能再占至 super 物理量级，super 大小本身有 7.5/11.0 GiB 矛盾未解，R-004） | 估算 |
| Fastboot 全解包（不推荐） | 预留 ≥35 GB（包 + 全镜像 + super raw + 逻辑分区全集） | 估算 |
| 主机可用空间 | 约 149 GB（2026-12-24 `df` 实测） | `已验证（本项目-主机）`，时效以执行日为准 |

## 8. 备选：用户只读导出自有设备模块（最小清单）

若不下载官方包、或为关闭 U1 做本机对照，可由用户在自有设备上只读导出（需单独授权；本项目不碰设备、不读块设备、不改设备状态）。最小清单：

1. `/vendor_dlkm/lib/modules/` 下全部 `.ko`（预期 394）+ `modules.load`/`modules.dep`/`modules.alias`/`modules.blocklist`；
2. `/system_dlkm/lib/modules/` 下全部 `.ko`（预期 96）+ 同上清单；
3. 若存在：`/odm_dlkm/lib/modules/`、`/vendor/lib/modules/`、`/odm/lib/modules/` 的清单与 `.ko`；
4. 已加载模块名单（`/proc/modules` 文本）——用于定位 140 个未匹配模块的名字；
5. 溯源文本：`/proc/version`、各分区 build 指纹属性（只取版本串，不取序列号/IMEI/MAC 等标识）、模块目录计数；
6. 每文件 SHA-256 清单（设备侧或导出后主机侧生成均可，记录生成方式）。

局限：`vendor_boot` ramdisk 在 Android 正常运行时通常不可见，140 个模块若源于此，设备导出补不齐（R-005 残余）；导出体积`未知`（490 个 `.ko`，量级应远小于整包，估算）。此路径与官方包路径互补：官方包给全集（含 vendor_boot），设备导出给「本机等同」证明。

## 9. 来源清单（URL + 访问日期 2026-12-24）

- 本项目：[KMI_OFFLINE_CHECK_PLAN.md](KMI_OFFLINE_CHECK_PLAN.md)、[KERNEL_REUSE_FEASIBILITY.md](KERNEL_REUSE_FEASIBILITY.md)、[../risk/RISK_REGISTER_UPDATE.md](../risk/RISK_REGISTER_UPDATE.md)；交接资料 `~/workspace/user/files/ONYX_LINUX_PACKAGE.md`（设备基线、异构指纹、恢复骨干、官方 CN 包量级、Fastboot 包通用结构）。
- 小米官方（T0 入口说明）：https://new.c.mi.com/global/post/101089 （Xiaomi Community ROM Download 区说明，最后更新 2024-02-01）。onyx 国行官方条目本次未直接核到（`未知`，§2.1）。
- 第三方索引（T1，线索）：https://xiaomirom.com/en/rom/redmi-turbo-4-pro-onyx-china-fastboot-recovery-rom/ （onyx China 包文件名/大小/日期，§2.2 表）；XM Firmware Updater / MiFirm 性质转述见 https://droid-developers.com/xiaomi-firmware-updater/ （社区索引、指向小米服务器、文件名 MD5 前缀说法、官方主机域名说法）。
- AOSP：动态分区 https://source.android.com/docs/core/ota/dynamic_partitions ；vendor/odm DLKM 与 vendor_boot https://source.android.com/docs/core/architecture/partitions/vendor-odm-dlkm-partition ；AVB https://android.googlesource.com/platform/external/avb/+show/1d9f4ab/README.md 。
- 工具手册：fsck.erofs https://man.archlinux.org/man/fsck.erofs.1.en.txt ；debugfs https://manpages.debian.org/wheezy/e2fsprogs/debugfs.8.en.html 。
- 内核许可：https://docs.kernel.org/6.8/process/license-rules.html 。

> 本文件为离线文本研究，不含固件、不授权下载或刷写。下一步仅在用户逐项确认 §7 后，才执行下载与 §6 校验；校验全过后按 §4 最小提取集取样本，再进入 KMI CRC 比对（R-035）。
