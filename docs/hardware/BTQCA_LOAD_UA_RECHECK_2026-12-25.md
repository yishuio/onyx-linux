# btqca 八轨 load_uA 公开依据复核（2026-12-25）

主机侧只读，未碰设备，未改主候选/btqca 草案/共享看板。
承接 LR §5 与 L2_BLUETOOTH_PREP §4 的 load 未决项，复核公开
依据后给出处置分级；数值本身仍不发明。

## 1. 上游同类值（本地 ACK 树实读，源码依据）

`research/ack-kmi/kernel-common/drivers/bluetooth/hci_qca.c`
（候选基线树）三表 load_uA（µA）：

| 轨 | WCN6750 | WCN6855 | WCN7850 |
|---|---|---|---|
| vddio | 5000 | 5000 | 5000 |
| vddaon | 26000 | — | 26000 |
| vddbtcxmx/vdddig | 126000 | 126000 | 126000 |
| vddrfacmn | 12500 | 12500 | — |
| vddrfa0p8 | 102000 | 102000 | 102000 |
| vddrfa1p7/1p9 | 302000 | 302000 | 302000 |
| vddrfa1p2 | 257000 | 257000 | 257000 |
| vddrfa2p2 | 1700000 | — | — |
| vddasd | 200 | — | — |

三代数值逐项复制、零差异，形态上是模板沿袭而非逐芯片标定
（推断）。onyx 八轨中 vddio/vddaon/vdddig/vddrfacmn/
vddrfa0p8 有同名先例，vddrfa1/vddrfa2/vddipa2p2 无同名
先例（LR §5 轨集不同已实证），照抄也填不满八轨。

## 2. 语义链（源码依据）

- hci_qca `qca_get_vregs()` 对每轨无条件
  `regulator_set_load(consumer, load_uA)`，失败即 probe 失败
  （hci_qca.c:2243 邻域）。
- regulator core `regulator_set_load()`（core.c:4744）只在
  consumer 已 enable 且值变化时调 `drms_uA_update()`；
  probe 期 enable_count=0，投票在 bulk-enable 时经
  drms 路径汇总（core.c:1008 起）。
- `drms_uA_update()` 首检 `REGULATOR_CHANGE_DRMS`
  （DT `regulator-allow-set-load`）：未允许直接 return 0，
  load 值完全不生效；允许时汇总全部已 enable consumer 的
  uA_load + `system_load`，经 `get_optimum_mode` 选模式。
- RPMh regulator（qcom-rpmh-regulator.c）只有
  `get_optimum_mode`、无 `set_load`：load 只决定模式档位
  （NORMAL/IDLE 类），不设电压、不设电流上限；最终硬件态
  由 RPMh 对各处理器投票 max 聚合（公开 lore 依据）。
- 填 0 的最坏形态：该轨在 DRMS 汇总中贡献 0，若该物理轨
  无其他 consumer/system_load 投票，可能被选到低功耗模式；
  是否影响 BT 功能取决于模式语义与共轨情况，运行时未证。
  aon/rfacmn/dig 共用 S3B（LR §2），三轨同填 0 时该物理轨
  汇总仍为 0，风险集中于此。

## 3. 上游态度（公开依据）

- WCN6855 评审（2023-03，lkml）：维护者称此类值为
  "random regulator load values"、"made up numbers"，
  倾向移除但当时放行。
- power-sequencer 系列（2024，spinics 转载 lore）：
  changelog 明示 "don't set load_uA from new regulator
  consumers"——新 consumer 不再设 load 是上游现行方向。
- 即：填 0+TODO 与上游方向一致；填照抄值反而逆方向，
  且 onyx 三轨无先例可抄。

## 4. 处置分级（推荐，不改主候选）

1. **维持现状**：八轨 load=0 + TODO(onyx/NL) 保留，
   检查器断言不变。依据由「下游出货为 0」升级为
   「下游为 0 + 上游新 consumer 不设 load + 三轨无先例」。
2. **阻塞降级**：load_uA 由「阻塞构建启用」降为
   「阻塞 L2 功能定版」——构建/加载不依赖其值
   （probe 期不触发 DRMS，set_load(0) 不失败）；
   真正待证的是运行时模式档位。BTQCA_BUILD 文档
   「load_uA TODO 阻塞不变」口径建议下批记账时同步。
3. **L2 实测对照**（立项后）：先查八轨 DT 是否带
   `regulator-allow-set-load`/`regulator-allowed-modes`
   （LR 未采集，当前未知）——若未带，load 值在 onyx 上
   恒不生效，TODO 可直接关闭；若带，再做 0 vs 同名先例值
   （仅五轨有先例）对照 setup/功耗。

残余未知：八轨 allow-set-load 实况、S3B 共轨其他
consumer 投票、模式档位对 BT 的功能影响。探针 NO-GO、
UNVERIFIED 禁刷不变；索引/研究包登记待集成线。

来源：本地 ACK 树 hci_qca.c/core.c/qcom-rpmh-regulator.c
实读；lkml.iu.edu/2303.1/03398.html；spinics.net
lists/devicetree/msg707553.html；lore RPMh regulator
系列（collinsd 2018）。证据等级：源码依据+公开评审，
非运行时验证。
