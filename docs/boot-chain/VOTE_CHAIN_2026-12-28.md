# 投票链/仲裁归属只读设计（2026-12-28）

> 主机侧设计，零真机，只设计不构建。UNVERIFIED 禁刷。
> 问题：GDSC / repeater rail / 时钟投票在主机复位
> （host reset / 枚举）瞬间是否被撤回；现有 V42/V43
> 读数能否判别；缺什么只读点。结论先行：
> **现有读数判别不了复位瞬间**——全部是一次性
> probe 时刻快照，init 大字页只是回放 dmesg，
> 复位后重拍 P7–P10 数值不会变（V42 文档上机清单
> 里「复位后停留再拍 P9 看回弹」一条据此作废，
> 回弹看不到不是没回弹，是没采样）。

## 一、仲裁归属表（谁在投票、谁能撤）

| 对象 | 当前投票者 | 撤回路径 | 证据等级 |
|---|---|---|---|
| USB30 GDSC 0x139004 | ABL/前级遗留开启（V36 P3 already-on 实测）；我们的 genpd 是 no-op placeholder（gcc-sm8735.c tuna_gdsc_power_on/off 空实现），无 consumer 投票 | 无软件路径会关它（placeholder 不写寄存器）；但 HW collapse / RPMh 侧是否自治未知 | already-on：真机实测（V36）；placeholder：本地源码；自治 collapse：未知 |
| repeater vdd18/vdd3 rail | DTB supplies 指既有 fixed regulator（phandle 0x12/0x13，fdt-edit.py）；ACK repeater 驱动 phy init 时 regulator_bulk_enable、phy exit 时 bulk_disable | fixed regulator enable 是记账式投票，不保证 PMIC 真 rail 状态；phy exit（断开/角色切换）会走 bulk_disable，记账归零后真 rail 是否被关取决于 fixed 背后有无真驱动——未知 | 驱动行为：ACK 原文；supply 指向：本地构建脚本；真 rail 状态：未知（无读回） |
| CBCR 五路 BIT0 | 我们 gcc probe 直接 writel 置位（V40 起）；时钟 ops no-op，consumer 关不掉 | 软件无撤回路径；但 BIT0=1 ≠ 时钟在跑（父源/GDSC/投票可使其 halt） | 本地源码 + MiCode 原文（双实证偏移） |
| iface/bus_aggr FSM（BRANCH_HALT_VOTED） | NOC 投票：正常路径由 interconnect/RPMh 投票驱动 FSM 到 ON；我们无 ICC/RPMh 投票者，FSM 状态纯看硬件遗留/自治 | 若 FSM 靠遗留投票维持，复位/超时后投票过期 FSM 可回落——这是「probe 时 stuck=0、枚举时已撤」的候选机制 | halt 语义：ACK clk-branch.c 原文；tuna 投票者身份：查不到（E1 以下，不借相邻平台） |
| 父 RCG ROOT_EN（master/mock） | V42 force-enable 置位（仅 ROOT_OFF=1 且 EN=0 时） | ROOT_EN 是 force 位，软件不撤；但父 PLL/src 若被自治关停，ROOT_OFF 可回弹为 1 | 位定义 ACK clk-rcg2.c 原文；父源自治行为未知 |
| phy_aux/com/pipe（V43 只读对象） | 无人投票（只读观测），遗留状态 | 同 CBCR：遗留开启可被自治撤回 | 偏移 MiCode 原文坐实（V43 文档） |

## 二、现有 V42/V43 读数判别力

全部读数采样时刻 = gcc probe（驱动绑定期，早于
gadget bind、更早于主机复位）：

- GDSC before/already-on、RCGR BEFORE/AFTER、
  CBCR BEFORE/AFTER+stuck、V43 PHYRO 九寄存器：
  均为 probe 一次性读，init P3/P7/P8/P9/P10
  从 dmesg 提取回放，循环刷新不重读硬件。
- 因此它们能判别：「probe 时刻链路是否已通」
  （stuck/FSM/ROOT_OFF 的静态归因，V42/V43 判读表
  有效）；**不能判别**：「probe 时通、复位瞬间
  被撤」这一类时变故障——而 V36 现象（驱动全绑、
  VBUS=1、主机复位到达、EP0 不应答）恰与时变
  撤回相容，也与静态未通相容，两者现有读数分不开。
- NOREP2/VBUS（QSCRATCH）同理为 probe/绑定期
  标志，非复位时刻值。

## 三、缺的只读点（设计，不构建）

原则：零新写、未知偏移不读、采样带时刻与序号。

1. **周期重读快照**（核心缺口）：gcc probe 注册
   debugfs 只读文件（如 `onyx_vote_snapshot`），
   每次被读时现读：GDSC 0x139004、CBCR 五路、
   RCG cmd 两路、V43 九寄存器、QSCRATCH。
   init 大字循环每圈读一次，与 probe 基线比对，
   新增 P11 VOTE 页：序号 + 与基线差异位掩码
   （哪一路变了）+ 当前 FSM/stuck/ROOT_OFF。
   这样复位后任一圈照片即可判「撤没撤、撤哪路」。
2. **事件锚点**：快照同时读 UDC state/current_speed
   （sysfs 现成）与 dwc3 DSTS 连接速率位
   （偏移须先核 ACK dwc3 原文，未核不读），
   把采样与「复位已发生」对齐，避免拿复位前的
   快照当复位后结论。
3. **repeater rail 读回**：SPMI 读 repeater
   状态寄存器——但 param-override-seq 的寄存器
   语义原文未齐（只知 live 逐字值），读回点
   待原文补齐后定，现阶段只登记缺口不设计偏移。
   替代弱判据：regulator sysfs 的 enable 记账
   状态（只能证明记账，不能证明真 rail，标注
   证据等级低）。
4. **GDSC 复读**包含在第 1 点内：SW_COLLAPSE/
   PWR_ON/POWER_UP_COMPLETE 三位随快照走，
   判 GDSC 是否在复位后 collapse。

## 四、判读树（快照版上线后）

| 现象 | 判读 | 下一步 |
|---|---|---|
| probe stuck=0，复位后快照 FSM 回落/stuck≠0 | 投票时变撤回坐实（NOC 遗留投票过期） | 投票者身份单查（ICC/RPMh 原文先行） |
| probe stuck=0，复位后快照全不变仍未知 | 投票链排除，转 EP0/PHY tuning/repeater 模拟侧 | V43 分支或 tuning |
| GDSC 复位后 collapse 位翻转 | 电源域自治撤回 | GDSC 真 genpd 投票单变量 |
| ROOT_OFF 复位后回弹 1 | 父源自治关停，force 不够 | 父 PLL/src 只读先行 |
| probe 即 stuck≠0 | 静态未通，与时变无关 | 按 V42 判读表原分支 |

## 五、证据等级汇总

- E3（真机+原文双实证）：CBCR/RCG/phy_aux 偏移、
  GDSC already-on（V36）、repeater live 节点。
- E2（原文单证）：FSM voted 语义、repeater
  bulk enable/disable、ROOT_EN force 语义。
- 未知（不借相邻）：iface/bus 投票者身份、
  repeater 真 rail 状态与读回寄存器、GDSC/父源
  自治撤回行为、DSTS 偏移（待核 ACK 原文）。

构建门槛：本设计不构建；若 V42 未知且 stuck=0，
快照版（单变量：只加只读快照+P11，零新写）优先于
phy_aux 写使能——先分清静态/时变，再决定写哪一环。
上机仍须整镜像哈希单独确认，RAM-only。
