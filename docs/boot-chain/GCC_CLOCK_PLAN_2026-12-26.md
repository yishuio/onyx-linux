# GCC 时钟表新建骨架设计（2026-12-26）

主机侧设计，零写入未上机，UNVERIFIED 禁刷。避开 SSH 线，
研究包攒批。依据 STAGE2_REFS_VARIANTS_2026-12-26 与
UFS_VARIANT_2026-12-26（真机只读双采实测），伊蕾娜转达
「GCC 时钟表查不到须新建」为未本地复核口径。

## 现状
- clock-controller@100000，compatible `qcom,tuna-gcc`，
  reg 0x100000+0x1f4200（live tree 实测）。
- ACK 6.6 / 主线无 SM8735（tuna）gcc 驱动表：无 clock/
  reset 驱动数据，现有变体 DTB 不转写 clocks 引用，靠
  ABL/U-Boot 遗留使能状态（UFS 签字项未签）。
- 已知只有消费者侧时钟 ID 与名字（下表）；每个 ID 对应
  的 CBCR 寄存器偏移、父时钟、PLL、GDSC 关系全未知。

## 已实测时钟 ID 清单（消费者引用，双采一致）
| 消费者 | 名字 | ID |
|---|---|---|
| ssusb@a600000 | core | 0x82 |
| ssusb | iface | 0x10 |
| ssusb | bus_aggr | 0x8 |
| ssusb | utmi | 0x84 |
| ssusb | sleep | 0x87 |
| ufshc@1d84000 | core | 0x73 |
| ufshc | bus_aggr | 0x7 |
| ufshc | iface | 0x72 |
| ufshc | core_unipro | 0x7f |
| ufshc | core_ice | 0x75 |
| ufshc | tx_lane0_sync | 0x7d |
| ufshc | rx_lane0_sync | 0x79 |
| ufshc | rx_lane1_sync | 0x7b |
| resets | ssusb core_reset | 0x14 |
| resets | ufshc rst | 0x13 |
| resets | hsphy phy_reset | 0x10 |

未采：dispcc/camcc/gpucc/videocc 等子控制器 compatible
仅样本级（tuna-gpucc、camcc-tuna 闭源闭包），其时钟 ID
清单未实测，不在本骨架内编造。

## 骨架设计（新建驱动，非移植他机表）
文件形态仿主线 qcom gcc 家族结构，但数据全部待填：
- `drivers/clk/qcom/gcc-sm8735.c`：of_match `qcom,tuna-gcc`，
  regmap 仅映射实测窗口；`qcom_cc_desc` 的 clks 数组按
  上表 ID 占位，`num_clks` 取实测最大 ID+1（0x88）起步，
  未实测 ID 一律 NULL 槽。
- `include/dt-bindings/clock/qcom,sm8735-gcc.h`：只定义
  上表 13 个时钟 + 3 个 reset 宏，命名
  `GCC_USB3_*`/`GCC_UFS_*`，值=实测 ID。
- 每个时钟条目字段（cbcr 偏移、halt 位、父源、rate 表）
  全部标 TODO-UNKNOWN，骨架期不填猜测值。

## fail-closed 判据（硬门禁）
1. 偏移未知不写寄存器：骨架驱动 probe 只注册 provider
   占位，enable/disable/set_rate 一律返回 -ENOSYS，
   绝不按他机（SM8550/SM8650 等）偏移试写。
2. 未实测 ID 被引用即失败：消费者 DTB 转写 clocks 前，
   该 ID 必须在上表或后续双采补采清单内；NULL 槽被
   clk_get 命中返回 -EINVAL 并打印 ID，不静默放行。
3. reset 同理：3 个实测 reset ID 外不 assert/deassert。
4. 遗留状态不破坏：骨架期不关任何时钟（clk_disable
   未用时钟清理须 `clk_ignore_unused` 或等价保护），
   防 probe 后把 ABL 已使能的 USB/UFS 链关掉。
5. 填表门禁：任一时钟的偏移/父源填入前，须有公开
   源码（MiCode/vendor OSS）或真机只读寄存器回读双采
   证据，标来源与证据等级；样本/他机推断不填。
6. UFS 步签字不变：骨架不解除 UFS 时钟链签字项，
   真机枚举仍等签字与首启决策。

## 推进顺序（设计，未执行）
1. 骨架编译进合并内核，QEMU 冒烟只验 probe 不崩、
   未知 ID 引用被拒。
2. 只读补采扩 ID 清单（dispcc/camcc/gpucc 消费者引用），
   攒批后更新上表。
3. 公开源码找 tuna gcc 表；找到逐项核对 ID 与偏移，
   找不到维持 fail-closed 占位。
4. 单时钟单变量真机验证留首启后，逐级放行。

## 验收
- 本文档为设计交付，无代码合入、无构建产物。
- 判据：ID 清单与 STAGE2 实测逐项一致（13+3），
  未知项零编造，fail-closed 六条齐。
