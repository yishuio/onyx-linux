# 伊蕾娜补线结论落盘：固件加载深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。固件加载不进探针/L0 分级变更，不改 UKI v4 绑定、不阻塞真机三步。本文与既有 firmware 供给、WiFi/蓝牙/GPU/视频等深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）固件加载深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 787 条目版为基准核对；只核查、未提交任何东西。本线 onyx DTS firmware-name/芯片未读原文，kera 不套，TUNA/A825 前提不升级。

## 1. 结论先行

- 【已验证（转达）】内核 firmware loader 只搬运、不验签，验签在 TZ/PAS；签名错是 PAS 拒绝，不等于 `-ENOENT`（文件缺失）。
- 【已验证（转达）】sysfs fallback 机制在、但 udev 消费者已移除；`FALLBACK` 开时 60 秒 `-ETIMEDOUT` 会掩盖问题、破坏 defer，须关。
- 【已验证（转达）】GPU SQE/GMU+zap 三件套须成套，半套不唤醒；zap 经 DT direct 加载。
- 【已验证（转达）】SM8550 起 ADSP/CDSP/MPSS 用 dtb co-firmware，MDT `.bNN` 段缺失即失败。
- 【推断（转达）】零分发、自备固件：路径 `qcom/sm8735/Xiaomi/onyx/`，initramfs 只放 Tier1 三件套，Tier0 为零（simplefb），余下留 rootfs。
- 【查不到（转达）】linux-firmware 的 sm8735 条目、A825 固件名/gen、WiFi/BT/Iris/触控/面板 dtb 名、retail 黑屏先例。
- 本地对照：与本地口径同向——R-070 固件供给 6/7 未满足（现行 MISSING 288、onyx 子集 11），A825 firmware 无公开可再分发来源，固件零分发、自有设备提取仅个人使用；本地 L0 89 件闭包不依赖 firmware 本体分发。转达 Tier0/Tier1 分层只登记不定版，不据转达改 initrd 清单或 UKI v4。

## 2. request_firmware 机制

- 【已验证（转达）】搜索顺序：built-in、path、updates、UTS、lib；`EXTRA_FIRMWARE` 名须一致、优先于文件系统，非 GPL 警告，不支持压缩。
- 【已验证（转达）】同步请求有 cache 与 suspend 语义；nowarn 仍走 fallback，direct 稳定返回 `-ENOENT` 无日志，nowait 走 uevent；platform 与 UEFI 无关。
- 【已验证（转达）】`USER_HELPER`/`FALLBACK` 发行版先开后关，force 等待 timeout 60 秒。
- 【源码依据（转达）】timeout=0 为永远等待，cache 10 秒；统一默认【查不到】。
- 【已验证（转达）】cache 预请求、devres 同步、nowait pending 可 kill；压缩固件原名加后缀，XZ crc、ZSTD 5.19 起，不匹配返回 `-ENOENT`。
- 【已验证（转达）】IMA 可选、默认关，真验签在 TZ/PAS。
- 本地对照：本地未采集 onyx 运行时 firmware 请求日志，fallback/timeout 配置未定版；转达「须关 fallback」只登记，待 L1/L2 定版时与 fragment 一并评审，不改现行镜像。

## 3. Qualcomm 用法

- 【源码依据（转达）】zap 经 DT direct，gpulist MDT 在 PAS 不可用时静默。
- 【已验证（转达）】adreno 只给 SQE/GMU 半套则 hw_init 失败；baked/initrd 失败后 rootfs 补载可恢复。
- 【已验证（转达）】linux-firmware（2025-12）有 sm8150/8450/8550/8650/8750 与 GPU A750/A830 名，A825 名【查不到】；Pad 3 GMU 5.1.25 为先例。
- 【已验证（转达）】ath12k WCN7850 为 amss/board-2/m3 BDF 包结构，nowarn fallback 改 direct，IE/m3 必备、缺失中止。
- 【源码依据（转达）】SM8550 mdt `dtb_pas_id` 失败中止；Android 固件清单 ≠ 内核请求名。
- 【源码依据（转达）】iris PAS 9、版本分代、`fw_name`、EL2 自加载，【推断（转达）】EL1 不受影响；IPA PAS 15 二路，三代名【查不到】。
- 【已验证（转达）】request 不 defer 映射驱动，initramfs 硬失败、GPU 可重试；【推断（转达）】缺固件是无加速、非起不来，逐驱动【查不到】。
- 本地对照：本地口径优先——无线芯片已定 WCN7750（样本级）+icnss2 集成、PCIe disabled，ath12k 无 7750 条目，WCN7850 BDF 结构不平移；WiFi 固件在 NON-HLOS `image/wcn7750/`、五件未决，蓝牙 BTFM orn*10 供给已闭、hmt*20 禁用。GPU 本地仅 `gen80600_gmu.bin` 一名在表，SQE/zap 供给未闭，Mesa 草案未接线、M0 待拍板，GPU 硬件渲染 L0 OUT 不变。iris 本地 compatible 至 sm8750/milos、无 SM8735 资源，视频未立项。

## 4. initramfs 中的固件

- 【推断（转达）】早期三件套+模块，simpledrm 先行、rootfs 后补，无加速闪屏；统一清单【查不到】，面板走 DT 非 blob。
- 【查不到（转达）】UFS/USB/触控统一 blob；UFS 看驱动链、USB 看资源管理、触控看芯片。
- 【已验证（转达）】Fedora WoA 复制 initramfs、Ubuntu extract updates 重建；【推断（转达）】一致性非挂 root 必需。
- 【已验证（转达）】dracut 显式、hostonly，mkinitcpio `MODULES`/`FILES`，NixOS `extraFirmwarePaths` 全塞可达约 700 MiB 且模块 WiFi 异常；官方清单【查不到】。
- 【已验证（转达）】UKI initrd 47 MB、固件 1:1，旧 UEFI 大于 50 MB 失败；【推断（转达）】postmarketOS extra 分拆可借。
- 【已验证（转达）】qcom 固件约 111 MiB，Ubuntu 分层 59/47/7，VPU 37、单件 2–7；【推断（转达）】白名单进 initramfs、rootfs 较全。
- 【已验证（转达）】updates 优先，WHENCE Link 复制、坏链只链、绝对路径、压缩不匹配须构建期查解析，有 OE 先例。
- 【已验证（转达）】postmarketOS 白名单分包、Fedora hostonly、Ubuntu 路径重建缺一不可；故障形态：`-ENOENT`、60 秒假死、硬失败、KMS 冻结黑屏、`-2`/`-110`、llvmpipe 回退。
- 本地对照：本地探针 initrd 4,580,758 B（UKI v4）在转达体积警戒内；L0 89 件闭包为符号闭包，DT 供应商闭包与运行时 FDT 仍是最大阻塞（符号闭包 ≠ DT 供应商闭包）。白名单分层只登记，待 L1 WiFi 75 件基线与固件五件定版后再议。

## 5. onyx 验收与查不到清单

- 【已验证（转达）】MiCode onyx-v-oss 目录截断，proprietary 内容【查不到】。
- 【推断（转达）】清单面：GPU 三件套、ADSP/CDSP 主 dtb、jsn、modem mba、wlan、ipa、WiFi/BT 芯片、Iris、触控可能为空，面板无启动链、非 request；确切名【查不到】，禁猜。
- 【已验证（转达）】linux-firmware 免版税、WHENCE 三代有，sm8735【查不到】；【推断（转达）】零 blob 自备、哈希登记、不外发。
- 【源码依据（转达）】命名 soc/OEM/device 冻结、与 Xiaomi/onyx DT 一致，mdt 旁车或 squasher 二选一、禁混。
- 【推断（转达）】Tier0/Tier1 进 initramfs、余 rootfs；msm 未声明 `MODULE_FIRMWARE` 易漏，NixOS 须显式清单【已验证坑（转达）】。
- 【推断（转达）】门序 G0 来源哈希→G1 DT 清单旁车→G2 许可零分发→G3 枚举→G4 OTA 同批→G5 缺失禁用不借；非目标：通话/ISP/Iris/传感器/指纹、重签分发。双 OS A/B 只读、OTA 漂移、NV 只读、zap 专属、rollback 不跨槽。
- 明确查不到（转达）：DTS 条目名、芯片、Iris/触控/面板 dtb、超时清单、retail 先例。结论：loader 搬运、PAS 验签，三件套+dtb，零分发白名单。
- 本地对照：G0–G5 只登记不定版；本地固件供给以 R-070 现行口径为准（MISSING 288、子集 11），`firmware/` 专有本体不入研究包、不分发；B 集五分区已加密上云回读一致，NV 写面未定版、只读枚举六门不变。
- 来源（转达，未本地复核原文）：lore.kernel.org（firmware fallback、regressions）、lwn.net linux-kernel（sm8550 remoteproc）、docs.kernel.org request_firmware/firmware_cache、git.yoctoproject.org adreno_gpu.c、fedoraproject.org Snapdragon WoA、discourse.nixos.org initrd 全模块、github.com/MiCode/kernel_devicetree、kernel.googlesource.com linux-firmware。
