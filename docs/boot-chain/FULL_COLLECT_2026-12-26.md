# 全量只读采集汇总（2026-12-26 下午）

证据等级：本机实测。只读、零写入、不重启；身份字段未录入本文。
原始件私有存放于 `backups/full-collect-20261226-private/` 与
`backups/gap-collect-20261226-private/`（700/600，不入研究包）。

## 系统与启动

- onyx / 25053RT47C / Android 16，内核 6.6.77，槽位 _a
- ro.board.platform=sun，vendor sku=tuna，hwlevel=MP，hwversion=7.9.0
- AVB 1.3 / vbmeta 1.2，verifiedbootstate=green，verity enforcing
- boot device：soc/1d84000.ufshc；USB controller：a600000.dwc3
- chosen stdout-path：serial0:115200n8
- cmdline 关键项：msm_drm.dsi_display0 为 o10u 42_02_0a DSC video
  panel，firmware_class.path=/odm/firmware/o10u，kvm-arm.mode=protected
- 内核配置可读（IKCONFIG）：EFI/EFI_STUB、KVM、DM_VERITY、
  USB_DWC3 双角色、WATCHDOG、4K pages

## CPU / 内存

- 8 核 1+3+2+2：2×2.016GHz + 3×3.014GHz + 2×2.803GHz + 1×3.206GHz
- MemTotal 15,588,112 kB，SwapTotal 16,777,212 kB
- DT memory 多 bank，reserved-memory 共 55 项已全表采集
  （含 splash_region@fc800000 大小 0x2b00000、
  non_secure_display_region 大小 0xc800000、ramoops@a3500000
  大小 4MiB、gunyah_hyp@80000000、tz_merged@d8000000）

## 显示 / 触控 / 指纹

- DSI-1 connected，1280×2772，30/60/90/120/144Hz video mode
- 背光 panel0-backlight，max 16383，type raw
- 无 fb 设备节点（framebuffer 交接参数仍缺，见清单 A2）
- 触控 NT38771 SPI（NVT-ts），红外 ir-spi
- 屏下指纹 FOD 位置 low，TDDI true

## 相机 / 音频 / 传感器

- 主摄 Ofilm IMX882，前摄 AAC OV20B40，超广角 AAC OV08F
- 音频 codec WCD9378 已绑定（WCD939x 节点 disabled）；
  功放 aw882xx×2 已绑定，sia91xx×2 未绑定，
  fs19xx/tfa98xx 模块在列；声卡 tuna-mtp-snd-card
- 传感器：LSM6DSV 加速度/陀螺、MMC56x3X 磁力计、
  TSL2522 环境光，另有计步/显著运动等融合传感器，共 72 个

## 连接 / 电源 / 存储

- 无线 WCN7750（qca_cld3_wcn7750 模块），NFC sn-nci 已绑定
- UDC a600000.dwc3，state not attached，maximum_speed high-speed；
  Type-C port0 PD 3.0
- 充电：bq27z561 电量计、sc8581 充电泵、hl7603 bypass 均已绑定；
  电池 O10U_7550mah_90w，cycle_count 5
- UFS SK hynix HN8T271EJKX152，6 个 LUN 大小已采集
- GPU 固件 gen80000 系列在 /vendor/firmware
- RTC：rtc-pm8xxx（pmk8550）；watchdog 无 /sys/class 节点暴露
- platform 驱动 420、设备 657，中断 326 条，模块表已采集

## 还缺什么（确认清单）

Android 侧能只读拿的已基本拿全。剩下必须深度模式或真机测试：

1. A1 ABL 落点 prevbl 回读（首启观察内）
2. A2 framebuffer 交接参数（splash 区地址已有，交接格式未证）
3. A3 UEFI 环境变量原文
4. A5 AVB 回滚索引 exact 值
5. A8 ramdisk 实际加载上限
6. A9 USB DWC3/PHY 遗留状态与 otg 切换真机行为
7. A10 watchdog 真机行为（Android 侧无节点暴露）
8. A11 UFS 时钟链字段（签字未签）
9. 面板 DDIC 初始化序列（主机侧深查，不上机）
10. 真机测试表 8 阶段全部（QEMU 不能替代）

不阻塞首启的尾巴：各 LUN 备份 GPT 头、B 槽 dynamic dm 映射、
overlayfs 运行时细节。

## 深度模式复查（2026-12-26 17:02，用户插线后）

- fastboot 设备可见，getvar all 与上午压缩包逐项一致
  （仅电池电压与一次性 token 不同，token 不记录）
- `oem device-info`：Device unlocked=true，
  Device critical unlocked=true，Verity mode=true，
  Charger screen enabled=true。A6 解锁状态就此定版，
  Android 侧 locked/green 为属性伪装口径。
- 回滚索引：fastboot 变量不暴露（6 种变量名均 not found），
  fetch 命令设备不支持。改走回 Android 后 root 只读
  vbmeta 分区头部解析 rollback_index。
- battery-voltage 4085mV，battery-soc-ok=yes，anti=1，
  max-download-size 805,306,368 B，current-slot a。

## 回滚索引与恢复记录（2026-12-26 17:15）

- 回 Android 后 root 只读 vbmeta 头解析：vbmeta_a/b
  rollback_index=0、flags=1；vbmeta_system_a/b
  rollback_index=1769904000（与安全补丁级别 2026-02-01 对应）、
  flags=0；algorithm=2，avbtool 1.3.0。A5 就此关闭。
- overlayfs：mountinfo 中 22 条 overlay 挂载，尾巴关闭。
- 事件记录：fastboot reboot fastboot 后出现闪屏循环，
  normal reboot 与 reboot recovery 均未恢复，
  fastboot continue 成功进桌面。当前槽位始终为 a，
  slot-retry-count:a 未变。用户确认 B 槽本身损坏无法进系统，
  后续任何切槽动作禁止，首启与测试只走 A 槽。
- 恢复后 magpie/Termux 通道需手动拉起（tailscaled+sshd），
  已验证恢复，boot_completed=1，电量 68%，27.0°C。
