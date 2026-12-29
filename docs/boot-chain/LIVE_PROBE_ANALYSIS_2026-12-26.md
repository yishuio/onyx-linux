# 真机只读采集分析（2026-12-26）

证据等级：真机实测（用户上传只读采集包，主机侧独立复算）。零写入：采集方记录未刷写/擦除/格式化/解锁/改 GPT/`set_active`，仅用户确认后 `adb reboot bootloader` 读 `fastboot getvar all` 再 `fastboot reboot` 回 Android。本文脱敏：序列号、cpuid 等敏感字段不录、不进研究包；原始包只存本地私有目录 `backups/live-probe-20261226-private/`（权限收紧，不分享原文、不进研究包）。

## 来源与完整性

- 上传包 `onyx-live-partition-probe-20261226.zip`，SHA256 `0ad510572ab6df0a9e4cc68dd882be376f45939f40f4f5f01e8f9f5491642957`，59 文件。
- 包内 `MANIFEST.csv` 58 行逐件复算：58/58 大小与 SHA256 一致。
- `gpt-live.bin` 167,936 B，SHA256 `06ce6604…2621`，为 6 个 UFS LUN 只读 GPT 区拼接容器（非标准单 GPT 镜像），分段清单在包内 manifest。
- 主机侧独立解析 6 个 LUN 主 GPT 原始条目（不依赖采集方报告数字）：签名 `EFI PART`、逻辑块 4096、header CRC 与 entries CRC **6/6 通过**。

## GPT 原始条目（此前缺项，今补齐）

| LUN | 条目数组 | 已用 | first/last usable LBA | alternate LBA |
|---|---|---|---|---|
| sda | 64 | 34 | 6 / 128,619,514 | 128,619,519 |
| sdb | 32 | 5 | 6 / 3,066 | 3,071 |
| sdc | 32 | 5 | 6 / 3,066 | 3,071 |
| sdd | 32 | 3 | 6 / 2,042 | 2,047 |
| sde | 96 | 77 | 6 / 504,824 | 504,831 |
| sdf | 32 | 7 | 6 / 16,378 | 16,383 |

- 物理 GPT 分区合计 **131**；A/B 成对 **39 对**，与本地静态口径一致。
- 各 LUN 内分区 LBA 连续、无间隙（逐 LUN 复算 gaps 为空）；空闲表项：sda 30、sdb/sdc/sdf 各 27、sdd 29、sde 19。布局设计若新增条目，表项容量充足，但这不构成改 GPT 授权。
- sda 备份 GPT 头已采集（`my_lba=128619519`）；其余 LUN 备份头未逐字节采集，仍 UNKNOWN。
- `dpm`（sde index 76）为零长度 GPT 占位（first 500,682 / last 500,681），无 by-name、无 fastboot 条目；fastboot 可读分区 130 个，名称/大小与 GPT 130/130 一致，差集仅 `dpm`。
- by-name 口径差异登记：本次 live 为 130 条（=131−`dpm`）；2026-12-24 采集记 136 项。物理分区数以 GPT 原始条目 131 为准；136 的构成（是否含动态/别名项）未复核，不据此改判，待下次只读采集对账。

## 与本地静态口径交叉核对

| 项 | 本地口径 | 真机实测 | 判定 |
|---|---|---|---|
| 槽位 | `_a` | `current-slot:a`，slot-count 2，`slot-successful:a=yes`，a/b 均非 unbootable | 一致 |
| 系统 | `OS3.0.303.0.WOLCNXM`，Android 16 SDK36 | 同 | 一致 |
| Bootloader | 用户确认已解锁；KSU/SUSFS 伪装属性（R-001） | fastboot `unlocked:yes`、`secure:yes`；Android 侧 `ro.bootloader=locked`、`verifiedbootstate=green` | 一致：fastboot 侧证实解锁，Android 属性为伪装口径，不据属性判锁 |
| `anti` | 官方包 `anti_version=1` | fastboot `anti:1` | 一致，设备侧 ARB 值补齐 |
| super 物理 | 11,811,160,064 B | GPT sda index 32，LBA 241,152..3,124,735，11,811,160,064 B | 一致 |
| LP metadata | 8,053,063,680 B（7.5 GiB），尾部约 3.5 GiB 禁用 | lpdump group 最大 8,053,063,680 B；尾部差 3,758,096,384 B | 一致，尾部禁用不变 |
| userdata | 514,026,614,784 B | GPT sda index 33，LBA 3,124,736..128,619,514，514,026,614,784 B；dm default-key AES-XTS 映射同大小 | 一致 |
| 关键分区 | boot_a 96 MiB、init_boot_a 8 MiB、vendor_boot_a 96 MiB、dtbo_a 24 MiB、vbmeta_a 128 KiB、recovery_a 100 MiB、metadata 64 MiB、persist 32 MiB | GPT 逐项同值 | 一致 |
| 动态分区 | A 槽 8 个活跃、B 槽未激活，COW none | lpdump A 8 有 extent、B 8 空，`snapshot-update-status:none`，dm 表与 extent 逐项对应 | 一致 |
| 内核串 | stock `6.6.77-android15-8-g4a507830d890…`，SUSFS 伪装 | 两次快照一为 stock 串一为自定义串 | 与 R-001 伪装纪律一致，不作基线判定 |

## fastboot getvar 关键值（脱敏）

- `product:onyx`，`variant:SM8 UFS`，`is-userspace:no`（ABL fastboot，非 fastbootd）。
- **`max-download-size:805306368` = 768 MiB**：ABL 下载天花板实测值。HKUB 容器预算（估 10–18 MiB）远在其内；但该值是 download 上限，不等同 RAM 落点可用量，落点/reserved 验算仍按既有纪律。
- `erase-block-size:0x1000`、`logical-block-size:0x1000` 与 GPT 4096 块一致。
- `security-patch-level:2026-02-01` 与本地 vendor patch 口径一致。

## PL 门禁与布局设计依据更新

- **PL-02（GPT 只读快照）子项大部补齐**：userdata 位置、空闲表项、LUN 归属、主 GPT 原始条目与 CRC 均已实测；残余：sda 外备份 GPT 头未采、by-name 136 vs 130 构成未对账。PL-02 不整体宣称满足，待残余补齐后评审。
- **R-004**：GPT 原始条目缺项关闭，super 物理/LP 声明双值真机复证；尾部 3.5 GiB 成因与 OTA/COW 是否占用仍未知，R-004/R-066 不整体关闭，尾部禁用不变。
- 布局设计依据：userdata 末端即 sda last usable（128,619,514），其后无空闲 LBA；ESP 1 GiB + linux 64 GiB 设计若实施，只能从 userdata 尾部切分（缩容+新条目），sda 空闲表项 30 个足够。尺寸仍为设计取值，实施仍须 PL-01..09 全部满足 + GPT 单独授权（PL-09 未授权不变）。
- 其余门不变：PL-01 残余口令抄存确认、PL-03 COW 峰值、PL-04 OTA 样本、PL-05 FBE 演练、PL-06 闭包实测、PL-07 恢复骨干、PL-08 第三方顺序，均未因本次采集关闭。三门/NO-GO/UNVERIFIED 禁刷不变。

## 未知与残余

- sdb–sdf 备份 GPT 头未采集；B 槽动态分区 dm 映射未激活 UNKNOWN；`dm-swapfile` 表未查。
- cmdline `swinfo.fingerprint` 标 `:15` 与系统 Android 16 的差异仅登记，不推断。
- 原始包含敏感字段，永不进研究包、不分享原文；分享只用本文脱敏摘要。
