
用户决定：不付 123 云盘 ¥10 流量费，尽量 GREEN 模式。纯公开资料调研，未下载大文件、未登录账号。

## 结论先行



- 维护者 XiaoiaoX 指南（GitHub messy 仓）要求五件同构建：zip + boot/dtbo/init_boot/vendor_boot/recovery，禁混搭；推荐基线 OS3.0.305。指南未给下载直链。
- 即使拿到分享四件，仍缺 dtbo/vendor_boot，不满足指南五件要求。

## 2. 123 云盘合规免费方式

- 2026-12-01 起免费账号取消每月默认下载流量；保留转存与上传能力，下载必须有流量权益。
- 免费获取：App 内看广告任务，5 条广告领 500MB 自用流量。4.5GB 需约 9 轮，额度小、仅 App 端，不现实且转存后下载仍扣自用流量。
- 绕付费墙技术手段不做。合规免费路径实际不可行。

## 3. GREEN 原厂基线材料

### OS4.0.4.0.XOLCNXM（PABL-FB 现成档案基线）

- 官方线刷包 onyx_images_OS4.0.4.0.XOLCNXM_20261114.0000.00_17.0_cn_a7720b1b6c.tgz，11.0 GB，MD5 a7720b1b6cdcf28559a8b4f357483423。
- 卡刷包 onyx-ota_full-OS4.0.4.0.XOLCNXM-user-17.0-0343091c69.zip，8.1–8.7 GB，MD5 0343091c6993f187980ce0a96d0402e3。
- 来源：小米官方 CDN（cdnorg.d.miui.com / bn.d.miui.com / 阿里云新加坡镜像），多个固件索引站（mirom、hyperosupdate、xiaomifirmware、rom.123wen）均指向官方服务器，免费直链。下载后核 MD5。
- 线刷包含 uefi/abl/xbl 等全量分区，正是 PABL-FB 提取输入。

### OS3.0.303.0 本地材料

- 本地已有官方线刷包 tgz（11G）与 extracted 目录。但 extracted/images 下未见 uefi/abl/xbl 提取件（此前评估：A 槽 7 件备份无 uefi/abl/xbl）。
- 补齐路径：从本地 tgz 全量解包提取 uefi 分区镜像，无需重新下载；或走 OS4 包现成档案，免 OS3 适配逆向。

## 4. 排序

1. **GREEN OS4 官方包免费下载**（11.0 GB 官方 CDN）：输入齐全、现成档案、零适配逆向。最可行。
2. OS3 本地 tgz 提取 uefi + 自研适配：材料在手但中等量级逆向，作备选。
4. 123 云盘广告流量：合规但不现实，放弃。

下一步（待用户确认）：下载 OS4 线刷包到云电脑核 MD5，提取 DXE 输入做 PABL-FB 主机侧构建验证；不动真机。

## OS4 官方包下载校验（2026-12-29，用户确认）

- 来源：小米官方 CDN bn.d.miui.com 直链，16 路 Range 分段下载拼接（单连接被限速约 2.4MB/s）。
- 文件：firmware/os4.0.4.0/onyx_images_OS4.0.4.0.XOLCNXM_20261114.0000.00_17.0_cn_a7720b1b6c.tgz（不入 Git）
- 大小：11,037,776,519 B
- MD5：a7720b1b6cdcf28559a8b4f357483423，与记录值一致，校验通过。
- SHA256：f10e80c2875c303c3efe660deae61b873e16847382a8b69dd85e8208977ab987
- 包内清单 109 项，关键分区齐全：uefi.elf、uefi_sec.mbn、abl.elf、xbl_s.melf、xbl_config.elf、boot.img、init_boot.img、vendor_boot.img、dtbo.img、vbmeta.img、vbmeta_system.img。
- 未解包大分区本体、未刷写、未动真机。下一步可提取 DXE 做 PABL-FB 主机侧构建验证。
