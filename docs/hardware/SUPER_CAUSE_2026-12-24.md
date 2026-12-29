# super metadata 7.5 GiB 成因：公开资料核对（2026-12-24，并行 CO）

> 主机侧只读核对，未碰设备、未改共享看板、未运行分区工具。
> 输入：本机只读采集包整合
> [DEVICE_COLLECTION_2026-12-24.md](../evidence/DEVICE_COLLECTION_2026-12-24.md)、
> 并行 CF 的差异分析
> [SUPER_METADATA_2026-12-24.md](SUPER_METADATA_2026-12-24.md)、
> 官方同版本包离线 LP 元数据 `firmware/lp-metadata.json` 与
> [PROVENANCE.md](../../firmware/PROVENANCE.md)，以及下文公开资料。
> 本文只判读成因假设的相对可信度，不授权任何 GPT/LP metadata
> 写入；探针与破坏性操作 NO-GO、super 尾部禁用口径不变。

## 1. 结论速览

- **公开资料没有找到 onyx 专属解释**：精确数值
  `8053063680`、`11800674304` 与 onyx BoardConfig 的公开检索
  均无命中（唯一同值命中是另一小米机型 obsidian 的 super
  尺寸，与 onyx 无关，不得借用）。第三方 onyx 资料只记
  「Super 分区 (11 GB)」，与物理尺寸一致，不涉及 metadata
  口径。成因只能靠 AOSP 机制 + 本机指纹推断，**未证**。
- **CF 的 H1（标准 OTA 收缩）应降级**：AOSP 标准
  Virtual A/B OTA 路径解释不了本机 metadata 的三个指纹
  （§3）——block device size 被写小、attributes 全为
  `none`、无 `UPDATED` 标记。OTA payload 只携带 group
  上限、不携带 block device size；`MetadataBuilder::NewForUpdate`
  自动给分区加 `UPDATED` 属性。本机形态与「快照 OTA 的
  最终 metadata」不符，除非小米用了非 AOSP 的自有重写路径
  （无公开证据）。
- **相对最可信：metadata 曾被某个非官方线刷包路径整体
  重建**（CF 的 H3 升为首位）：重建者（第三方 ROM/REC、
  super 重打包/RW 工具、移植包等）以
  `device-size = group maximum = 7.5 GiB`、
  分区 attributes=`none`、按文件系统实际大小收缩逻辑分区
  的参数生成了新 metadata/super 镜像并写入。这与公开的
  lpmake 参数形态、super RW/重打包工具的公开行为逐项
  相容（§4），但**具体是谁、何时、是否经用户操作，全部
  未知**，不得据此指认。
- **H2（出厂预留）进一步弱化**：AOSP 构建口径下
  `BOARD_SUPER_PARTITION_SIZE`（物理）与 group 上限是两个
  独立量，官方包正是「物理 11.0 GiB、组上限约
  10.99 GiB（差 10 MiB 开销）」的形态；本机
  「block device size 与组上限同为恰 7.5 GiB」不是
  AOSP 构建系统的自然产物，更像重建时把两个参数填了
  同一个值。
- **处置不变**：3.5 GiB 尾部仍不得计入 Linux 空间；
  不得为「回收」而改 metadata 扩域，也不得缩 GPT super。
  恢复官方包会把 metadata 改回约 11 GiB 口径（CF §3
  硬推论不变）。下一次 OTA 能否在 7.5 GiB 声明域内
  成功、或会否扩域，公开资料不能保证，属未知风险，
  须在 OTA 前单独评估（§6）。

## 2. 待解释的事实（复述 CF/CE，本机实测）

| 量 | 官方包（离线样本） | 本机当前（采集包） |
|---|---:|---:|
| GPT `super` 物理尺寸 | 11,811,160,064 B（11.0 GiB） | 11,811,160,064 B（11.0 GiB） |
| metadata block device size | （raw 尺寸同物理） | **8,053,063,680 B（恰 7.5 GiB）** |
| 组 `qti_dynamic_partitions_a/b` maximum_size（每组） | 11,800,674,304 B（约 10.99 GiB） | **8,053,063,680 B（恰 7.5 GiB）** |
| A 槽 8 逻辑分区合计 | 10,229,096,448 B（约 9.53 GiB） | 7,982,714,880 B（约 7.43 GiB） |
| 逻辑分区 attributes | 1（readonly） | **none（全部 16 项）** |
| metadata version / slot count / flags | 10.2 / 3 / — | 10.2 / 3 / `virtual_ab_device` |
| snapshot update state | — | `none` |

逐分区差集中在 `product_a`（小 2,128,887,808 B，约
1.98 GiB），`system_ext_a`/`vendor_a`/`system_a` 小
17–67 MB 量级，`mi_ext_a`/`odm_a`/`system_dlkm_a`/
`vendor_dlkm_a` 逐字节相等。声明域内仅剩约 62 MiB。

三个「指纹」是成因判读的关键：

1. **F1**：block device size 与两个 group maximum 三处
   同为恰 7.5 GiB（整半 GiB 的配置值形态）。
2. **F2**：全部逻辑分区 attributes=`none`，官方包为
   readonly。
3. **F3**：无 `UPDATED` 属性，且多个分区按接近文件系统
   实际占用的尺寸收缩（product 收缩近 2 GiB，与官方包
   中 product 预留的大量空闲被去掉的形态相容；此点为
   形态推论，未逐文件核对）。

## 3. AOSP 机制核对（公开资料，源码依据级）

### 3.1 构建口径：物理尺寸与组上限是两个量

AOSP 动态分区实现文档：`BOARD_SUPER_PARTITION_SIZE`
必填；每个 update group 有独立的
`BOARD_<group>_SIZE`；Virtual A/B 设备要求
「组上限之和 ≤ BOARD_SUPER_PARTITION_SIZE − overhead」，
overhead 合理值约 4 MiB（计 metadata/对齐）。
官方包组上限与物理差 10 MiB，与此口径同量级。
即：**正常构建产物里 block device size 应等于物理
super 尺寸，组上限略小于它**；两者同为 7.5 GiB 且
远小于物理 11.0 GiB，不是该口径的自然结果。
来源：https://source.android.com/docs/core/ota/dynamic_partitions/implement

Virtual A/B 文档同义：`BOARD_SUPER_PARTITION_SIZE` 须
≥ 组上限之和 + overhead ≥ 分区之和 + overhead；
B 槽不在 super 内，故 super 只需单槽量级——这解释了
官方包 A 槽合计 9.53 GiB、组上限 10.99 GiB 的单槽
形态，也说明 7.5 GiB 声明域装不下官方 A 槽合计。
来源：https://source.android.com/docs/core/ota/virtual_ab/implement

super 尺寸规划文档：Virtual A/B 鼓励缩小 super、
把快照空间放到 `/data`，尺寸按 factory size +
growth + COW 估算——这是**出厂 GPT 尺寸**的规划，
不是「物理 11 GiB 内只声明 7.5 GiB」的机制；
公开资料未见 OEM 用 metadata 声明域做扩容预留的
做法记录。
来源：https://source.android.com/docs/core/ota/dynamic_partitions/how_to_size_super

### 3.2 OTA 路径：payload 不带 block device size，且必带 UPDATED

- OTA manifest 的 `DynamicPartitionMetadata` 只有
  groups（name/size/partition_names）与 snapshot/VABC
  字段；group `size` 是组上限。**payload 不携带
  block device size**——update_engine 在现有 metadata
  基础上构造目标 metadata，block device 表沿用既有
  声明。标准 OTA 因此可以改组上限与分区尺寸，
  但没有把 block device size 从 11.0 改写为 7.5 GiB
  的输入通道。
  来源：https://android.googlesource.com/platform/system/update_engine/+/da607a35/update_metadata.proto
- liblp 属性定义：`LP_PARTITION_ATTR_UPDATED` 由
  `MetadataBuilder::NewForUpdate` 自动施加，表示分区
  为快照式更新所创建/修改；注释明言「无此标记则
  大概率是 fastboot 刷入」。本机全部 `none`——既无
  UPDATED，也无 readonly——与快照 OTA 的最终
  metadata 形态不符，也与官方 super.img 的 readonly
  形态不符。
  来源：https://android.googlesource.com/platform/system/core/+/master/fs_mgr/liblp/include/liblp/metadata_format.h
- 同文件：block device 表项的 `size` 注释为
  「metadata 创建时指定的块设备大小」，即它记录的是
  **创建者填入的值**，不保证等于物理尺寸——这正是
  F1 可被「重建时填错/填小」解释的机制依据。

### 3.3 lpmake 重建路径：三个指纹都有对应参数

AOSP `lpmake` 的公开参数面恰好覆盖 F1–F3：
`--device-size`（block device size，可为数值或
`auto` 按分区合计+metadata 自动算最小值）、
`--group=GROUP:SIZE`（组上限）、
`--partition=name:attributes:size[:group]`，attributes
只能填 `none` 或 `readonly`。即一个重打包者完全可以
产出「device-size=group=7.5 GiB、attributes=none、
分区按镜像实际大小」的 metadata；`auto` 模式甚至
会按收缩后的分区合计自动算出偏小的 device size。
来源：https://android.googlesource.com/platform/system/extras/+/refs/heads/android13-qpr2-s10-release/partition_tools/lpmake.cc

公开的 super 重打包/RW 工具行为与 F2/F3 同向：
宣称把 super 改为 RW、调整/扩展分区、按最大可用
空间收缩分区、只编译 A 槽组等（第三方工具说明，
证据等级低，仅作形态旁证，不指认具体工具）。
来源：https://xdaforums.com/t/closed-super-image-tool.4685448/page-2#post-89905544

小米移植/重打包工具公开说明亦显示此类工具要求用户
填 `device_size`（super 总大小）并可生成 super.img、
禁用 vbmeta 校验等——填值与物理不一致时即产生
F1 类形态（同为形态旁证）。
来源：https://github.com/NorthStarK-Lvy/XMAPort

### 3.4 onyx 专属公开资料：无解释

- 精确数值检索无 onyx 命中；第三方 onyx recovery
  仓库只记 super 11 GB，与物理一致，不涉及
  metadata。来源：https://github.com/YJDDGT/orangefox-onyx-build
- 第三方 onyx device tree 存在（PixelOS 等），但
  本次检索未取得其 BoardConfig 的 super 数值，
  不得臆测其与 7.5 GiB 的关系。

## 4. 假设重排（取代 CF §4 的相对次序，CF 原文不回改）

| # | 假设 | 与 F1/F2/F3 的相容性 | 等级 |
|---|---|---|---|
| H3′ | 非官方路径整体重建 metadata/super（第三方 ROM/REC 安装、super 重打包/RW、移植包、fastbootd 手工 resize+重写等任一） | F1：device-size 与 group 同填 7.5 GiB 可解释；F2：attributes=none 是重建参数的显式选择（RW 目的）；F3：无 UPDATED 与非快照路径一致，分区按实际大小收缩是重打包常态 | 理论兼容（相对最可信，未证） |
| H1′ | 小米自有 OTA/恢复路径（非 AOSP update_engine 形态）重写 | 须同时解释 block device size 改写与 attributes 清空；无公开证据支持小米有此路径 | 未知（弱） |
| H1 | 标准 AOSP Virtual A/B OTA 收缩（CF 原 H1） | 与 F1（payload 无 block device size 通道）、F2/F3（应带 UPDATED 且保留 readonly）均冲突 | 理论兼容→**降级为不采信为首要解释** |
| H2 | 出厂声明 7.5 GiB 预留扩容（CF 原 H2） | 与 §3.1 构建口径及官方包形态冲突；且无法解释 F2 | 理论兼容（弱，维持 CF 判断并再降） |
| H4 | 只读了 metadata slot 0，其余 slot 口径不同 | 公开资料无从排除；但当前生效布局自洽运行，slot 0 即使不是唯一口径也是实际承载口径，处置不变 | 未知（维持） |
| H5 | SUSFS/KSU 伪造 lpdump | 伪造需拦截块设备读且 extents 与运行状态自洽，无证据 | 未知（不采信，维持 CF） |

注意 H3′ 的边界：它只说「形态像重建」，**不证明**
用户刷过第三方系统、不证明任何具体工具、不证明
重建时点。设备当前系统版本与官方包同为
OS3.0.303.0.WOLCNXM，多个逻辑分区尺寸与官方包
逐字节相等，与「在官方内容基础上重打包」相容，
也与「小米某条未公开路径」相容——两者公开资料
无法区分。

## 5. 对既有结论的影响

1. **R-004**：物理尺寸子项已关闭（11.0 GiB 实测）；
   成因子项仍开放，但解释空间已收窄到
   H3′/H1′/H4。集成线回填时建议引用本节次序，
   CF §4 原表保留为历史。
2. **R-066 / 尾部禁用**：不变且理由加强——若 H3′
   成立，尾部内容可能是重建前的旧官方布局残留；
   无论成因，官方恢复/OTA 扩域都会覆盖尾部。
3. **恢复预期**：官方 Fastboot 包恢复 = metadata
   回到约 11 GiB 口径 + readonly，当前 7.5 GiB/
   none 形态不保留；恢复后对账应预期此变化，
   不要误判为恢复异常。
4. **OTA 风险新增一条**：下一次官方 OTA 的目标
   A/B 槽合计若接近官方包量级（9.53 GiB），在
   7.5 GiB 组上限内必然放不下；update_engine 会否
   按 payload 的 group size 扩组、以及 block device
   size 7.5 GiB 是否成为分配硬顶，公开 AOSP 资料
   不能保证小米实现的行为。**OTA 前应单独评估**，
   不得假设 OTA 能自动「修好」口径，也不得为 OTA
   预先手工改 metadata（破坏性写入，须单独授权
   且先有备份门禁）。
5. **第三方 ROM/REC 顺序决策**：不变。另注意若将来
   刷第三方，其安装器大概率再次重写 super metadata，
   口径以届时实测为准，本文数字即失效。
6. **Linux 布局**：不变，独立 `linux-boot` ESP +
   `linux` 从 userdata 尾部划出，不动 super。

## 6. 可区分假设的只读证据（须单独授权，本文不执行）

按区分力排序，均为只读：

1. `lpdump` 全部 3 个 metadata slot 并逐份哈希
   （区分 H4；若某 slot 为约 11 GiB/readonly 形态，
   则重建只覆盖了部分 slot，H3′ 大幅增强）。
2. super 头部 1 MiB metadata 区哈希与官方包同区域
   对照（只哈希不外传内容）。
3. 设备上 OTA 历史/版本轨迹的只读记录（是否经历过
   跨大版本 OTA、卡刷、第三方安装——由用户自述
   亦可，属用户事实而非采集）。
4. 官方 OTA 包（若将来取得）payload 的
   `dynamic_partition_metadata.groups[].size` 离线
   核对（区分 H1′：若 payload 组上限即 7.5 GiB，
   则小米 OTA 口径与线刷包口径本就不同）。

以上任一都不改变当前 NO-GO 与尾部禁用；只是把
成因从「形态推断」推进到「证据区分」。

## 7. 边界与来源等级

- 本机数字：用户设备只读实测（采集包哈希已复算，
  见 CE/CF）；官方包数字：离线样本实测。
- AOSP 文档/源码：源码依据级，描述的是标准机制，
  小米实现可能偏离，偏离部分属未知。
- 第三方工具/仓库说明：T1 线索级，仅作形态旁证，
  不作 onyx 事实。
- 本文不证明用户做过任何刷机操作，不证明 OTA
  成败，不证明 GPT 尾部布局；Linux 功能验证仍为
  零，L0 冻结与探针 NO-GO 不变。

## 8. 用户补充（2026-12-24 11:59 Asia/Shanghai，并行 EF 回填）

> 本节为 append-only 追加，不回改 §1–§7。主机侧记录，
> 未碰设备、未改共享看板。

用户原话：「super可能是因为我是官改系统的原因，不过，
不必在意，只修改了很少的东西，底层仍然与官方系统通用」。

### 8.1 证据等级与判读

- **等级：用户自述（用户事实）**，不是设备实测，也不是
  对具体工具、打包者或刷入时点的确认。句中「可能」
  表明用户对成因本身亦为推测；「官改系统、改动很少、
  底层与官方通用」则是用户对其当前系统的直接说明。
- **与 H3′ 相容并增强其可信度**：官改包的制作/刷入
  过程重建 super/LP metadata（device-size 与 group
  同填 7.5 GiB、attributes=`none`、逻辑分区按实际
  大小收缩，F1–F3），是目前与全部指纹最相容的解释，
  排序维持 H3′ 首位，且由「形态推断」推进为
  「形态 + 用户自述」双支撑。仍**未证**：具体是
  官改包自带 super、刷入工具重建，还是其它环节，
  公开资料与现有采集均不能区分；H1′/H4 形式上
  仍不能排除，但不再是优先解释。
- §4「不证明用户刷过第三方系统」的边界据此更新为：
  用户已自述当前为官改系统（官方基础上的少量修改），
  这与「第三方 ROM 占双槽」不是同一回事，不得把
  官改等同于 AOSP/移植类第三方系统来套用其风险口径；
  但官改的具体改动清单未知，见 §8.2。

### 8.2 「改动很少、底层通用」能与不能推出什么

能推出（口径维持）：

1. 官方同版本样本（OS3.0.303.0.WOLCNXM）继续作为
   内核/模块/固件/DT 分析的基线是合理的，用户说明
   与采集实测（同版本、多个逻辑分区尺寸与官方包
   逐字节相等、vendor 指纹同版）同向；既有样本侧
   结论不因官改而整体失效。
2. super 7.5 GiB 声明域按「官改重打包产物」理解
   即可，不必再为成因单独投入排查；§6 的只读区分
   证据降为可选，不再是推进前置。

不能推出（红线不变）：

1. **不证明逐字节等同（U1）**：「改动很少」未指明
   改了哪些分区/文件；product 等分区尺寸已实测
   小于官方包，super 内部 U1 等同已被实测否定
   （CF 口径不变）。启动链整分区哈希与官方包不等
   的既有记录亦不因此被解释或消除。
2. **尾部仍禁用**：3.5 GiB 物理尾部与声明域内约
   62 MiB 余量仍不得计入 ESP/linux/swap（R-066
   不变）；官改解释只说明 metadata 为何是 7.5 GiB，
   不使尾部变为可用空间，官方恢复/OTA 扩域仍会
   覆盖它。
3. **OTA 风险不消除**：下一次官方 OTA 的目标布局
   若为官方量级，在 7.5 GiB 组上限内仍可能放不下，
   且官改系统接受官方 OTA 的行为（能否直升、是否
   覆盖官改改动、槽位翻转）未知；§5.4「OTA 前单独
   评估、不得预先手工改 metadata」不变。用户
   「不必在意」指成因不必深究，不构成对 OTA 风险
   的处置授权。
4. **恢复预期不变**：官方 Fastboot 包恢复仍会把
   metadata 改回约 11 GiB/readonly 并覆盖官改改动；
   恢复前 ★ 备份门禁（整镜像/userdata 文件级/异地
   快照）不因「改动很少」而豁免——官改改动本身
   正是官方包无法还原的部分。
5. **R-004 不因此整体关闭**：物理尺寸子项已关闭；
   成因子项由「未知」收窄为「官改重打包为最可信
   解释（用户自述 + 形态，未证具体环节）」；
   GPT 原始表项/PL-02 仍未采集。

### 8.3 相关口径同步

- [SUPER_METADATA_2026-12-24.md](SUPER_METADATA_2026-12-24.md)
  §8 已同步本节要点（append-only）。
- 共享看板（PROJECT_STATUS/TASK_BOARD/RISK_REGISTER
  等）不在本线改动范围，留集成线按本节口径回填：
  R-004 成因表述更新、其余门禁与 NO-GO 不变。
- 探针 NO-GO、UNVERIFIED 禁刷、L0 冻结不变。
