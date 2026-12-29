# ELISH_REFERENCE_2026-12-28

评估对象：小米平板 5 Pro（elish，SM8250）Arch Linux ARM + Denial 双系统。
来源（2026-12-28 只读公开页面，未下载镜像、零真机）：

- NekoMake/arch4elish（commit 52a979fc）：README 与 docs/build-and-flash.md
- lgs3137/xiaomi-elish-linux（commit 041a975a）：README
- lgs3137/kShimC4elish（commit 9511ff55）：README；arch4elish 实际用其 fork NekoMake/kShimC4elish

证据等级：作者自述实机验证（CSOT+FPC 一台，2026-12-26），无第三方复核。
BOE/Goodix/单系统路径作者明示未实机验证。

## 方案形态

启动链：活动槽 boot（原厂 Android 内核 + kShim 选择器 + UEFI BootShim/FD 合体，
由 Android 侧 Magisk/KernelSU 模块在设备上现场重打包写入）→ FAT32 `esp` 分区
（GRUB + Linux Image + 变体 DTB + initramfs）→ `linux` 分区 ext4 rootfs。
默认进 Android，5 秒菜单（触摸/音量键）或请求页切换。不切 A/B 槽。

旧方案（lgs3137 原版）是 B 槽放 EDK2、`set_active b`；arch4elish 已弃用，
改为活动槽合体。这一演进本身对 onyx 有参考：B 槽损坏的 onyx 天然只能走活动槽路线。

## 分区布局（elish 实测布局）

| 分区 | 内容 | 要求 |
|---|---|---|
| userdata | Android 数据，缩小后保留 | 首次分区阶段缩小并清空（Format Data 重建） |
| esp | FAT32（4096B 逻辑扇区），label ESP，挂 /boot | ≥260 MiB，建议 320–476 MiB，默认镜像 320 MiB |
| linux | ext4，label kupfer_root | ≥8 GiB，剩余全给，首启自动扩容 |
| 活动槽 boot | 合体镜像，模块写入 | 模块先备份原厂 boot+sha256，卸载逐字节还原 |

首次安装必须在 recovery 缩 userdata、尾部建 esp+linux，**会清空 Android 数据**。
分区完成后只写 esp/linux 与活动槽 boot；明示不碰 userdata（完成后）、super、
modem、persist、dtbo_a/b；不刷 vbmeta、不重锁（改 boot 后 AVB hash 失配属预期，
靠解锁放行）；不切槽。Android OTA 覆盖活动槽 boot 后合体失效，需重 root 重装模块，
esp/linux 不受影响。

## kShim 请求页 / next-boot

- 请求页在合体 boot 的 kShim manifest 内预留 2×4 KiB（magic ELISHREQ + version +
  target + generation + flags + CRC32），双页取最高有效 generation，一页损坏回退另一页；
  Android/Linux 侧都只写一页 4 KiB，不重写整个 boot。
- 优先级：有效请求页 > 菜单临时选择 > SDAM 上次选择 > manifest 默认（Android）。
  有效请求（android/uefi）跳过菜单；auto 回菜单。
- 充电启动、recovery 启动优先于请求页且不消费请求页；recovery 判据用 bootargs
  （elish ABL 无 recovery bootmode 标记，靠 force_normal_boot 缺失推断）。
- Android 侧入口：Magisk 模块按钮 / KernelSU WebUI；Linux 侧 `elish-next-boot`
  CLI（status/request/reboot，需 root 写活动槽 boot 分区）。
- kShim 本体：4 MiB runtime，保留原厂 boot v1–v4 内核+ramdisk 直接跳转 Android，
  或跳内嵌 Linux Image/DTB，或 FreeExec 启动 UEFI BootShim；UEFI-only 模式可不内嵌
  Linux 内核。菜单图形/按键/上次选择记忆已实机验证；触摸默认关（NT36523 研究中）。

## Android 模块

- Magisk/KSU 双形态 zip；安装时备份当前槽原厂 boot 到 /data/adb 下附 sha256，
  现场重打包合体镜像写回当前槽并回读校验；重装保留原备份；卸载逐字节还原。
- 携带双面板触摸固件运行时按 bootargs 选择；OTA 后需重装。

## 内核更新 hook

pacman hook（android-bootimg-updater 包）：`pacman -U` 内核包后自动 mkinitcpio，
更新 ESP /boot 中 Image、变体 DTB、grub.cfg，并等长修补 BOOTAA64.EFI 内嵌 GRUB 配置；
不重打 boot 分区。2026-12-26 实机验证幂等。内核与 boot 载体解耦是关键：
日常更新只动 ESP 文件，合体 boot 只在 OTA/模块更新时动。

## 与 onyx 的差异（不可照搬处）

1. **SoC/内核成熟度**：elish SM8250 有 postmarketOS 主线 7.3 内核与现成 EDK2 UEFI；
   onyx SM8735 无主线支持，Mu UEFI Linux Boot 不支持，我们的 U-Boot 链是自有实证。
   kShim 的显示/按键/SDAM/触摸实现全是 SM8250 寄存器级，不可移植，只能借形态。
2. **分区代价**：elish 方案前提是缩 userdata 建 esp+linux 并清空数据。onyx userdata
   514 GB 且为日常主力机，GPT 改动+清空是最高风险一步，现阶段（USB 未通）不成立；
   且 onyx super 尾部禁用、LP 布局特殊，分区规划须单独审计，不能套 elish 尺寸。
3. **AVB/boot 结构**：elish 改活动槽 boot 靠解锁放行 AVB hash 失配。onyx 官改系统
   vbmeta flags=1（只关 hashtree），flags=3 已实测失败为禁区；RAM-only fastboot boot
   被接受不等于常驻改写 boot_a 被 ABL 接受，Android 16 GKI 的 boot/init_boot/
   vendor_boot/dtbo 拆分与 elish（Android 11 世代）不同，合体打包位置须重新核。
4. **B 槽**：elish 旧方案用 B 槽、新方案不用；onyx B 槽损坏，只剩活动槽合体这一条，
   与新方案形态一致，但也意味着没有回退槽，模块备份/还原与请求页双页冗余更重要。
5. **root 形态**：onyx 已有 KSU，模块形态可借；但 FrozenX 事件说明模块生态需克制，
   合体 boot 模块应极小化、只做备份/重打包/请求页，不挂常驻注入。

## 可借（远期常驻形态）

- **产品形态全套**：活动槽合体选择器 + ESP 放内核/DTB/initramfs + linux 分区 rootfs
  + 默认 Android + 请求页切换 + 不切槽不碰 dtbo/vbmeta/userdata（分区后）。
  这正是 ONYX 远期双系统的目标形态，elish 给了完整先例与优先级规则。
- **请求页设计**：2×4 KiB 双页 generation+CRC、只写一页、充电/recovery 优先且不消费、
  auto 回菜单。onyx 可在 U-Boot 容器 manifest 里同构实现，Android 侧 KSU 模块按钮 +
  NixOS 侧 CLI 双入口。
- **内核更新解耦**：NixOS 等价物是 bootloader installer 只更新 ESP 中 UKI/内核文件
  （建议双份 A/B 文件+原子切换），合体 boot 载体极少动；generation 回滚天然适配。
- **模块纪律**：备份原厂 boot+哈希、回读校验、卸载逐字节还原、OTA 后重装流程。

## 不可借 / 现在不做

- 不下载/不刷其镜像；不套 SM8250 寄存器、DTB、UEFI FD、触摸固件。
- 现在不分区、不改 boot_a：USB 枚举未通、rootfs 未真机验证前，分区与常驻合体
  都是不可逆步，须等链路通后单独设计+用户逐步授权。
- Denial 桌面与 Arch 打包与 NixOS 无关，不借。

## 结论

现在可借≈形态与规则（请求页优先级、分区纪律、更新解耦），不改变直发 V42；
远期常驻双系统时，elish 是目前最接近 onyx 目标形态的公开先例，
但分区清空代价与 AVB/boot 结构差异决定 onyx 须自有设计，不能移植。

## 更正（2026-12-28 用户亲口）
B 槽不一定真损坏，可能是当前官改 ROM 的原因。此后表述为「B 槽当前不可用/未定性」，不预设硬件损坏；验证须只读元数据先行，切槽仍须用户针对那一步单独授权。
