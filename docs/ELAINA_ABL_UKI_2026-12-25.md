# 伊蕾娜补线结论落盘：ABL/fastboot 公开约束与 UKI/EDK2 已知坑（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交、不含绕过安全机制的步骤。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）补线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断/判断项已标注。伊蕾娜只核查、未提交任何东西。
- 研究包对账：伊蕾娜确认已收到核对 579 条目版研究包；581 条目版已分享、待她核对。

## 1. ABL/fastboot：卡点在 OS 引导层，非 ABL 签名拒绝

- Mu-Silicium Status 显示 Poco F7（onyx）UEFI 本体可运行（显示/存储/按键/USB Device ✅，Linux Boot ❌），即 ABL 至少在 Poco F7 上接受并启动了 Mu UEFI 镜像，卡点在 UEFI 之后的 OS 引导层，不是 ABL 签名拒绝。注意：Poco F7（全球版）与国行 Turbo 4 Pro 同代号 onyx，但覆盖未确认，不得当本机实证。
- 同代 SM8750 的 OnePlus 13 在 Mu 下 Linux Boot ✅（需 mainline 内核），印证（推断）onyx 的 ❌ 更可能源于内核/DT 缺失，而非 ABL 层拒绝。
- 相邻先例：peridot（SM8635）Mu 镜像只有 boot header v0+pagesize 4096 能被 ABL 接受，v4/v1 与带签名头变体均被拒；onyx 本身的 header 要求公开查不到，**不能直接套用** peridot 结论（与本地 FD img header v4 静态形态并存，运行时接受度仍待探针第一段实测）。
- 小米 anti-rollback 解锁后仍生效，onyx ARB 索引查不到；恢复/降级口径不变（永不绕 ARB、永不经第三方 recovery 降级）。
- 解锁政策公开说法冲突（全球版 Poco F7 有条件可解锁，中国版 Turbo 4 Pro 通道未核实）——对用户已确认解锁的状态不构成新信息，仅作记录；R-001 口径不变（属性可被 KSU/SUSFS 伪装，不以属性判锁）。
- 失败模式先例（均非 onyx 本机）：DTB 缺 splash reserved-memory 致 ABL 关屏、未处理 IPCC 中断死循环、DSI PLL 锁定失败等；仅作探针判读参考，不得当 onyx 预期行为。

## 2. UKI/EDK2 已知坑

- UKI `.dtb` 是成熟机制（systemd-stub 替换 configuration table DT＋EFI_DT_FIXUP_PROTOCOL）；但 `.dtbauto`/hwids 自动匹配依赖 SMBIOS/固件 DT compatible，手机 EDK2 上基本不成立。伊蕾娜建议 onyx 用无条件 `.dtb` 或 Type 1 entry 的 devicetree 字段＋`acpi=off`（建议，未实施；本地 UKI v4 现形态不因此变更，第二段授权仍绑 v4 哈希）。
- 调试期保留 Type 1 entry（可改 cmdline、换 DTB 不重打）；UKI 内嵌 cmdline 后灵活性下降，适合后期固化。NixOS 已有 installDeviceTree 支持 Type 1 DTB 注入，UKI 在 NixOS 尚无一等公民支持。
- 显示不能作早期成功判据：GOP 可能 Blt-only（内核无法驱动）、几何写错花屏、ABL 因 DTB 缺 cont_splash_region 不交 framebuffer；串口/USB gadget 日志才可靠。onyx GOP 类型公开无记录。与本地探针判读口径一致（强标记=gadget 枚举+SSH，中=console 日志，弱信号 INCONCLUSIVE）。
- 黑屏/重启排查顺序：ExitBootServices 失败与内存图 → DT 是否真被内核采用（/proc/device-tree）→ reserved-memory 冲突 → `efi=novamap`、`clk_ignore_unused` 类 workaround。Snapdragon 固件 EBS 间歇失败有公开先例（ThinkPad T14s Gen 6，非 onyx 本机）。
- 未查到 systemd-boot/UKI 在 Mu-Silicium 手机上启动 Linux 的公开成功记录（未查到≠不存在）；现有先例多为固件菜单直选 kernel EFI stub 或 GRUB。即本地 UKI 路径无公开同类成功先例背书，证据等级仍为静态/设计级。

## 3. 对本地路线的影响

- 路线不变：探针两段设计（第一段 FD 零外接介质、第二段 UKI 唯一登记 USB FAT32 仅 `\EFI\BOOT\BOOTAA64.EFI`）与上述结论无冲突；ABL 接受度、GOP 类型、EBS 行为均属探针实测才能关闭的未知，不得以转达结论预判 GO。
- Type 1 entry 保留建议与 `.dtb` 无条件注入建议，留待探针第一段结果后、第二段授权前评审；不在未授权下改 UKI v4 绑定哈希。
- 显示判据降级与本地既有判读一致，无需改执行包。

## 4. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| ABL 接受 Mu UEFI | Poco F7 上 UEFI 本体可运行、Linux Boot ❌ | 转达；国行覆盖未确认，非本机实证 |
| onyx 卡点定位 | 更可能内核/DT 缺失，非 ABL 签名拒绝 | 推断 |
| header 要求 | peridot 仅 v0+4096 被接受；onyx 查不到 | 不得套用；待探针实测 |
| ARB | 解锁后仍生效，onyx 索引查不到 | 口径不变 |
| UKI .dtb | 机制成熟，自动匹配手机上不成立，建议无条件 .dtb/Type 1 | 建议未实施，不改 v4 绑定 |
| 显示判据 | GOP 不可靠，串口/USB gadget 日志才可靠 | 与本地判读一致 |
| Mu 手机 UKI 先例 | 未查到公开成功记录 | 未查到≠不存在 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜其余补线（Snapdragon 上游化流程、显示/触控主线现状、UFS/USB 主线现状）回传后另行落盘核对；本文档待下批批量记账入包。
