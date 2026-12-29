# super metadata 7.5 GiB vs 块设备 11.0 GiB 差异分析（2026-12-24，并行 CF）

> 主机侧只读分析：输入为用户上传的只读采集包
> `workspace/user/files/onyx-muse-collection-20261224.zip`
> （SHA256 `33b999da3f7cddfeb0ed10bc5579e0f1739db50062074085d2e013e839dd8015`；
> 包内 `evidence/SHA256SUMS` 13/13 复算 OK，采集时间
> 2026-12-24 11:39 Asia/Shanghai）+ 既有离线样本记录
> （[PROVENANCE.md](../../firmware/PROVENANCE.md)、
> [DUAL_BOOT_PARTITION_LAYOUT.md](../recovery/DUAL_BOOT_PARTITION_LAYOUT.md)）。
> 未碰设备、未改共享看板、未运行任何分区工具。本文不含
> 分区/格式化/刷写命令；任何 GPT/LP metadata 写入仍须单独
> 明确授权，探针与破坏性操作 NO-GO 不变。

## 1. 结论速览

- **物理 super = 11.0 GiB 已由本机采集实测关闭**（R-004 的
  「实际块设备大小」子项）：`sda33` sysfs 扇区数、
  `blockdev --getsize64`、by-name 枚举三处一致
  11,811,160,064 B。旧交接中 7.5 GiB 一值不是物理尺寸。
- **LP metadata 声明的可用域只有 7.5 GiB**，与物理尺寸差
  恰 3.5 GiB。这不是读数误差：metadata 的 block device
  size、两个 dynamic group 的 maximum_size 三处同为
  8,053,063,680 B，且当前 A 槽 extents 几乎填满该声明域
  （末端 7.44 GiB，声明域内仅剩约 62 MiB）。
- **3.5 GiB 尾部不得计入 Linux 可用空间**（R-066 口径
  加强）：它仍在 GPT `super` 分区内部，官方包 LP 元数据
  的组上限约 10.99 GiB、A 槽逻辑分区合计 9.53 GiB，
  均大于 7.5 GiB——恢复官方 super 或 OTA 扩容时该尾部
  会被重新纳入 dynamic 分配域。把 Linux 放进尾部等于
  把 rootfs 放在 OTA/线刷的覆盖范围内。
- **分区设计不变**：独立 `linux-boot` ESP 1 GiB +
  `linux` 64 GiB 仍从 `userdata` 尾部划出（见
  [DUAL_BOOT_PARTITION_LAYOUT.md](../recovery/DUAL_BOOT_PARTITION_LAYOUT.md) §0/§2），
  不动 `super`、不占 A/B 整槽。本次采集同时给出
  `userdata` 总量 478.72 GiB、可用约 246.51 GiB，
  推荐档 65 GiB 的量级假设成立（设计取值，非实施许可）。
- **新未知（不关闭）**：本机 metadata 为何是 7.5 GiB 口径，
  与官方包 metadata（组上限约 10.99 GiB）不一致，原因
  未证（§4 假设分级）。在解释清楚之前，任何涉及 super
  的恢复/OTA/第三方刷机预期都须按「metadata 可能被
  重写为约 11 GiB 口径」做最坏打算。

## 2. 证据与算术

### 2.1 物理尺寸（本机实测）

| 来源 | 值 |
|---|---:|
| `/sys/class/block/sda33/size` | 23,068,672 扇区（512 B） |
| `blockdev --getsize64 /dev/block/sda33` | 11,811,160,064 B（恰 11.0 GiB） |
| by-name 枚举 `super → sda33` | 23,068,672 扇区 / 11,264 MiB |
| 官方包 super sparse 还原 raw（离线样本） | 11,811,160,064 B（恰 11.0 GiB） |

四处一致。`userdata`（`sda34`）514,026,614,784 B
（478.72 GiB），`metadata`（`sda17`）64 MiB，均与既有
设计输入量级一致。

### 2.2 LP metadata 声明域（本机 lpdump，slot 0）

- metadata version 10.2，size 1488 B，max 65536 B，
  slot count 3，header flags `virtual_ab_device`；
  当前槽 `_a`，snapshot update state `none`。
- Block device table：`super`，first sector 2048
  （头部 1 MiB 为 LP metadata 几何/元数据区），
  **size 8,053,063,680 B（恰 7.5 GiB）**。
- Group table：`qti_dynamic_partitions_a` 与 `_b`
  maximum_size **各 8,053,063,680 B**（每组上限，
  不是两组之和；Virtual A/B 下 B 槽逻辑分区 extents
  全空，与样本一致）。
- 差值：11,811,160,064 − 8,053,063,680
  = **3,758,096,384 B（恰 3.5 GiB）**。两个数都是
  整 GiB/半 GiB，属配置口径差异，不是扇区对齐或
  metadata 开销能解释的量级（官方包口径下组上限与
  物理尺寸只差 10 MiB，见 §3）。

### 2.3 A 槽 extents 占用（本机 lpdump 复算）

| 逻辑分区 | 起始扇区 | 扇区数 | 字节 |
|---|---:|---:|---:|
| `mi_ext_a` | 2,048 | 99,080 | 50,728,960 |
| `odm_a` | 102,400 | 3,165,496 | 1,620,733,952 |
| `product_a` | 3,268,608 | 5,837,112 | 2,988,601,344 |
| `system_a` | 9,107,456 | 1,747,336 | 894,636,032 |
| `system_dlkm_a` | 10,856,448 | 29,712 | 15,212,544 |
| `system_ext_a` | 10,887,168 | 1,245,944 | 637,923,328 |
| `vendor_a` | 12,134,400 | 3,374,224 | 1,727,602,688 |
| `vendor_dlkm_a` | 15,509,504 | 92,336 | 47,276,032 |

- extents 合计 15,591,240 扇区 = 7,982,714,880 B
  （约 7.43 GiB）；末端扇区 15,601,840，距声明域
  上限 15,728,640 扇区仅 126,800 扇区
  （64,921,600 B，约 62 MiB），其余为 extent 间
  对齐间隙（合计约 5.4 MiB）。
- 即：**在当前 metadata 口径下 dynamic 域已基本填满**，
  不是「7.5 GiB 里还有大块空闲」。物理尾部
  （声明域末端之后）约 3.56 GiB 完全在 LP 分配域
  之外，`lpdump` 的 layout 表不覆盖它。

## 3. 与官方包 metadata 的对照（离线样本）

官方同版本包 `OS3.0.303.0.WOLCNXM` 的 LP 元数据
（`firmware/lp-metadata.json`，见
[PROVENANCE.md](../../firmware/PROVENANCE.md)）：

| 项目 | 官方包 | 本机当前 |
|---|---:|---:|
| super 物理/raw | 11,811,160,064 B | 11,811,160,064 B |
| 组 maximum_size（每组） | 11,800,674,304 B（约 10.99 GiB） | 8,053,063,680 B（7.5 GiB） |
| A 槽 8 逻辑分区合计 | 10,229,096,448 B（约 9.53 GiB） | 7,982,714,880 B（约 7.43 GiB） |
| 逻辑分区 attributes | 1 | none |

逐分区差（官方包 − 本机）：`product_a` 大
2,128,887,808 B（约 1.98 GiB），`system_ext_a` 大
67,305,472 B，`vendor_a` 大 33,058,816 B，
`system_a` 大 17,129,472 B；`mi_ext_a`、`odm_a`、
`system_dlkm_a`、`vendor_dlkm_a` 逐字节相等。

两条硬推论：

1. **官方包的 A 槽合计（9.53 GiB）装不进本机当前
   声明域（7.5 GiB）**。因此无论 7.5 GiB 口径从何
   而来，恢复官方 super 镜像必然把 metadata 改回
   约 11 GiB 口径并使用尾部空间。尾部是恢复骨干的
   一部分，不是闲置空间。
2. 本机多个逻辑分区比官方包小、且 attributes 不同，
   说明本机 metadata 不是官方包 metadata 的原样
   拷贝，至少经历过一次重写/收缩（机制未证，§4）。
   「同版本」不等于「super 内部布局与官方包逐字节
   等同」，U1 等同性在 super 内部不成立，恢复预期
   须按整镜像重写理解。

## 4. 差异成因假设（分级，未证）

| # | 假设 | 支持/反证 | 等级 |
|---|---|---|---|
| H1 | OTA/update_engine 在某次更新中按实际文件系统大小收缩逻辑分区并重写 metadata，block device size 被写成当时的目标值 | 分区收缩形态与此相容（product 收缩最大）；但 block device size 写成恰 7.5 GiB 而非物理值，无直接证据 | 理论兼容 |
| H2 | 出厂/渠道配置即声明 7.5 GiB、预留 3.5 GiB 作未来扩容，官方包 metadata 是另一构建口径 | 恰整半 GiB 像配置值；但官方包组上限 10.99 GiB 与之冲突，若出厂即 7.5，官方线刷包会把口径改掉，设计上自相矛盾 | 理论兼容（弱） |
| H3 | 第三方工具/ROM/recovery 重写过 LP metadata（如 resize、DSU/GSI、动态分区工具） | attributes 与官方包不同与此相容；无操作记录可证 | 未知 |
| H4 | 只读了 metadata slot 0，其余 2 个 slot 可能是不同口径，当前生效口径未必是 slot 0 | slot count=3、采集只含一份 lpdump 输出，无法排除；但系统正常运行且 extents 与 `_a` 槽自洽，slot 0 至少是自洽的一份 | 未知 |
| H5 | SUSFS/KSU 隐藏层伪造 lpdump 结果 | lpdump 直接读 super 头部 metadata，伪造需拦截块设备读，无证据；且 extents 与系统运行状态自洽。不采信为解释，但按 R-001 纪律不把属性类读数当唯一证据 | 未知（不采信） |

在 H1–H4 区分清楚之前，**不得**通过改 metadata 把
声明域扩到 11 GiB 来「回收」空间，也不得反向把
GPT super 缩到 7.5 GiB 挪给 Linux——两种操作都会
改变 OTA/恢复的预期基线，且都属破坏性写入。

## 5. 对分区设计的影响

1. **拓扑不变**：`linux-boot` ESP 1 GiB + `linux`
   64 GiB 从 `userdata` 尾部划出，`super` 整体不动
   （[DUAL_BOOT_PARTITION_LAYOUT.md](../recovery/DUAL_BOOT_PARTITION_LAYOUT.md) §2）。
   本次实测 `userdata` 478.72 GiB、可用约
   246.51 GiB，推荐档划走 65 GiB 后量级余量充足；
   COW 预留公式参数仍未知（PL-03 未关闭），可用量
   是采集时点值，不是划区许可。
2. **super 尾部 3.5 GiB 明确排除**：不作 ESP、不作
   linux、不作 swap/缓存。理由除 OTA 覆盖外还有：
   它没有独立 GPT 条目，UEFI/内核只能靠写死偏移
   访问，违反「禁止写死分区号/偏移」的既定规则；
   且一旦 metadata 扩域，dynamic 分配器会把该区域
   当空闲 extent 分给逻辑分区，与 Linux 数据直接
   重叠。
3. **R-004 状态更新建议**（供集成线回填，本文不改
   共享看板）：「super 物理尺寸」子项关闭
   （11.0 GiB 本机实测）；「metadata 7.5 GiB 口径
   成因」作为新子项保持开放。R-066（super 余量
   误用）维持，且余量数字更新为：声明域内约
   62 MiB、物理尾部 3.5 GiB，两者均不可用。
4. **PL-02 仍未关闭**：采集给了 by-name 尺寸表，
   但没有 GPT 起始偏移、空闲表项数、备份 GPT
   位置。`userdata` 是否为 `sda` 末区仍未知，
   拓扑的尾部顺序假设（`userdata | linux | ESP`）
   仍待 GPT 只读快照验证。
5. **第三方 ROM/REC 顺序决策再添一条**：刷第三方
   系统大概率重写 super 与 LP metadata（口径可能
   变为约 11 GiB 或其自身配置），Linux 独立分区
   布局须在刷第三方之前定版的既定结论不变；
   反之先划 Linux 再刷第三方，须预期 super 重写
   不触碰 GPT 独立分区——此预期未实证，仍是
   决策风险项。
6. **恢复预期**：官方 Fastboot 包恢复 = super 整
   镜像 + metadata 回到官方口径，当前 7.5 GiB
   布局不保留。备份门禁中「super metadata 备份」
   应记录当前 metadata 头部哈希/口径，以便恢复后
   对账；整 super 镜像备份仍按 ☆ 全量门禁执行，
   本次采集未做（仅哈希了启动链与敏感分区）。

## 6. 后续只读采集清单（须单独授权，本文不执行）

- `lpdump` 全部 metadata slot（区分 H4），并记录
  每份 metadata 的哈希与口径。
- GPT 只读快照：各分区起始/结束 LBA、空闲表项、
  备份 GPT 位置（关闭 PL-02 的布局子项）。
- super 头部 1 MiB metadata 区的哈希（只哈希、
  不外传内容），与官方包同区域哈希对照。
- OTA 包（若有）payload 中 dynamic 分区组配置，
  离线核对 update_engine 的目标口径（区分 H1/H2）。

以上均为只读；任何「修正」metadata 口径的写入
不在授权范围内。

## 7. 边界

- 证据等级：物理尺寸与 extents 为本机只读实测
  （采集包哈希已复算）；官方包数字为离线样本实测；
  成因假设为理论兼容/未知，逐项标注。
- 本文不证明 OTA 能成功扩域、不证明第三方刷机
  行为、不证明 GPT 尾部布局；Linux 功能验证仍为
  零，L0 冻结与探针 NO-GO 不变。

## 8. 用户补充：官改系统（2026-12-24 11:59 Asia/Shanghai，并行 EF）

> append-only 追加，不回改前文；判读全文见
> [SUPER_CAUSE_2026-12-24.md](SUPER_CAUSE_2026-12-24.md) §8。

用户自述当前为官改系统、只修改了很少的东西、底层
仍与官方系统通用，并推测 super 7.5 GiB 声明域源于
此。据此更新口径：

- 成因最可信解释为官改制作/刷入时重建 super/LP
  metadata（用户自述 + F1–F3 形态双支撑，具体环节
  未证）；成因不必再单独深究，§6 只读区分证据降为
  可选。
- 官方同版本样本继续作分析基线合理；但「改动很少」
  不证明逐字节等同（U1），super 内部等同已被实测
  否定的口径不变。
- 3.5 GiB 尾部与声明域余量仍禁用（R-066）；OTA 前
  单独评估、官方恢复覆盖官改改动、★ 备份门禁、
  探针 NO-GO 均不变。
