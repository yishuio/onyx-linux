# 移植 Linux 参考扫荡（2026-12-28）

只读搜索：linux.do / 酷安 / XDA / postmarketOS(Nura) / Renegade / GitHub / LKML。
已评估不重复：AnyLaySys、elish、ishtar、K40 刷机包、MeowArch、android-mainline-port。
证据等级：A=上游/官方原文，B=公开仓代码可核，C=作者自述/帖子，D=二手转述。

## onyx / SM8735 直接相关

| 链接 | 一句话价值 | 证据 |
|---|---|---|
| https://xdaforums.com/t/request-discussion-native-linux-porting-for-poco-f7-onyx-sm8735-postmarketos-ubuntu-touch-uefi.4814691/#post-90875936 | XDA 征集帖，社区尚无人做成 onyx 原生 Linux，我们是开荒者；潜在测试者/同行 | C |
| https://github.com/defixoff/hakios-onyx-16.5 | HakiOS 更新自述 v58-59 真机，U-Boot 入口已借用，XNU 不复现 | C |

## SM8750 / SM8650 主线与双系统

| 链接 | 一句话价值 | 证据 |
|---|---|---|
| https://github.com/slwyts/Project-SunUEFI | 小米平板8Pro SM8750 合体BOOT+UEFI+主线Linux双系统，保留Android/Recovery/OTA，UEFI内常驻USB Fastboot调试——常驻形态最接近目标的公开先例 | B |
| https://github.com/FFT-infra/piano-fedora | 同机 Fedora 后端，校验门禁安装、qbootctl 槽成功上报、next-boot 互切 | B |
| https://blog.cloudflare88.eu.org/posts/en/armbian-port-next/ | SM8750 MTP 主线 Armbian，USB网络/UFS/ADSP/CDSP 状态与 Xlie 内核分支 | C |
| https://github.com/idrode/9SproARCH | 红魔9S Pro SM8650 主线 Arch，RAM 启动 USB 串口控制台，boot_b+init_boot_b 分工 | B |
| https://github.com/asterix4848/nubia-z60-ultra-arch-linux | 努比亚Z60 Ultra SM8650 三系统 runbook，EDL/GPT 分阶段脚本与真机验证声明 | B/C |
| https://moritz.ddns.berlin/kiwix/content/wiki.nura.eco_en_all_maxi_2026-10/OnePlus_13s_(oneplus-pagani) | 一加13s SM8750 postmarketOS WIP，Mu UEFI+主线7.1 | C |
| https://xdaforums.com/tags/linux/ | XDA linux 标签聚合，含 S25+ SM8750 postmarketOS（GKI+vendor模块路线，与我们ACK路线同族） | C |
| https://archive.fosdem.org/2026/events/attachments/SXNNMZ-snapdragon_8_gen_3_mainline_from_day-1_patches_to_product_reality/slides/267187/fosdem_20_bqxykvk.pdf | FOSDEM SM8650 主线全景，U-Boot EL2/UEFI 暴露，USB-C PD/DP 状态 | A/B |

## USB gadget / 枚举（当前卡点）

| 链接 | 一句话价值 | 证据 |
|---|---|---|
| https://lore.kernel.org/all/axwLkrceSW5FOavj@ashevche-desk.local/T/ | eUSB2 repeater init 须先 toggle EN_CTL1 清 bootloader 遗留状态、CM.Lx 须 init 期编程、RPTR_OK 轮询超时 5us 太短——与我们 repeater 遗留状态假设同向，V42 后判读对照 | A |
| https://lore.kernel.org/linux-usb/?t=20250528121437 | SM8750 USB 主线补丁系列：M31 eUSB2 PHY、QMP 序列、dwc3 compatible 更正 | A |
| https://lore.kernel.org/linux-rockchip/20261217-dwc3-rockchip-fix-gadget-after-reset-v3-1-c1384d38420e@collabora.com/T/ | DWC3 gadget PHY reset 后卡 SS.Disabled，VBUS 边沿或直接改 link state 恢复——枚举面状态机对照 | A |

## 中文社区

| 链接 | 一句话价值 | 证据 |
|---|---|---|
| https://linux.do/t/topic/2192768 | AI 给红米K30Pro 适配主线跑通桌面，pstore 日志回读+sleep 计时判卡点 | C |
| https://linux.do/t/topic/2837101 | 旧手机刷主线合集，pmos 设备树复用与固件不匹配坑 | C |
| https://blog.csdn.net/weixin_32050773/article/details/170550133 | K40 主线移植流程文，DT 逆向提取与黑屏排查（与已评估刷机包不同件） | C |
| https://zhuanlan.zhihu.com/p/716471422 | 老机手工 Arch，vendor 内核改 config 启用 gadget 的风险记录 | C |

## Renegade / WoA 形态

| 链接 | 一句话价值 | 证据 |
|---|---|---|
| https://renegade-project.tech/en/install | Renegade EDK2 安装纪律，mass storage 模式与设备专属指南优先 | B |
| https://xdaforums.com/t/dev-woa-native-windows-11-arm64-dual-boot-redmagic-10-pro-10s-pro-nx789j-experimental.4812534/#post-90856817 | 红魔10Pro SM8750 WoA 双启动，UEFI 由 ABL 从 boot 链式加载，驱动自写，项目已暂停 | C |

## 结论

- 现在可借：repeater 遗留状态清理的判读对照（LKML A 级）、SunUEFI 合体 BOOT 形态（常驻阶段）。
- 不改变主线：直发 V42，备选 V43/V44。
- onyx 社区空白确认：除 HakiOS 自述与 XDA 征集外，无公开原生 Linux 成果。
