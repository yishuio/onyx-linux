# ONYX 主线 CPU/PSCI/GIC 缺口审计（并行 KS，2026-12-24）

主机侧审计，未碰设备，未改共享看板，未改 KK/KR 草案本体。
承接 KK 人工语义审计两条缺口（CPU 仅 `cpu@0` 且 disabled；
GIC 无 label、reg 双零占位、消费者无 interrupt-parent），
用同版本官方样本 DTB 元数据逐项消解到「可写最小草案」层级。
**不证明可编译、可启动或驱动兼容**：本机无 dtc，片段未被
板级文件 include，未对主线树构建，Linux 功能验证仍为零。

## 证据来源与等级

| 来源 | 内容 | 等级 |
|---|---|---|
| 样本 `vendor_boot.img`（OS3.0.303.0.WOLCNXM 官方包选择性解出，100,663,296 B，SHA256 前缀 `4a050d92…`）header v4，DTB 区偏移 27,541,504、长 966,790 B | 两份拼接 FDT：A 483,475 B（SHA256 `8da4e3f8…d5c`）、B 483,315 B（`33891a02…f9635b1a`），非逐字节相同；本线解析 A（3,355 节点，root compatible `qcom,tuna`、msm-id `<0x28f 0x10000>`、board-id `<0 0>`） | 离线样本实测；非本机等同证明，A/B 差异（疑 board 变体）未逐项比对 |
| 既有枚举记录（KERNEL_REUSE / DRIVER_MATRIX） | MIDR 7×`0xd81` + 1×`0xd82` | 已验证（本项目枚举）；与 cpu 索引的对应未证 |
| BonitoPkg DSC 记录（BUILD_READINESS） | 8 核/4 簇、GICD `0x17100000` | 源码依据（UEFI 平台层）；与样本 DTB 互洽 |
| 公开 binding | psci.yaml（`arm,psci-1.0` + `method` smc/hvc；层次化 domain idle 须 psci 伪控制器形态）、arm,gic-v3.yaml（reg 序 GICD→GICR→可选 GICC/GICH/GICV；`redistributor-stride` uint64 且 64 KiB 倍数；`#redistributor-regions` 多区时必填；`interrupts` 为 VGIC maintenance） | 源码依据，kernel.org 文档 |

解析方法：纯标准库 Python 按 vendor_boot v4 头定位 DTB 区，
手写 FDT 结构块解析器读 `/cpus`、`/soc/psci`、`/idle-states`、
`/soc/interrupt-controller*`、`/soc/timer*` 节点属性原值；
DTB 本体未入仓（专有样本，仅记哈希与元数据）。

## 8 核拓扑（样本实测）

- `/cpus` `#address-cells=<2>`、`#size-cells=<0>`；8 节点
  `cpu@0/100/200/300/400/500/600/700`，`reg=<0 0xN00>`
  （MPIDR affinity 0x0–0x700 步进 0x100），
  `device_type="cpu"`，`compatible="qcom,kryo"`（8 核同串，
  无 per-core 型号区分），`enable-method="psci"`，
  `cpu-release-addr=<0 0xe3940000>`（8 核同值；PSCI 路径下
  主线不用，疑 spin-table 遗留，草案不抄），
  `#cooling-cells=<2>`。
- cpu-map 4 簇 **2+3+2+1**：cluster0=cpu0/1，cluster1=cpu2/3/4，
  cluster2=cpu5/6，cluster3=cpu7。与 Bonito「8 核/4 簇」互洽。
- `qcom,freq-domain`：cpu0/1→域 0，cpu2/3/4→域 3，
  cpu5/6→域 1，cpu7→域 2（4 个频率域，与簇一一对应但
  编号非簇序）。
- `capacity-dmips-mhz`：cpu0–6 = 1024（`0x400`），
  cpu7 = 1157（`0x485`）；`dynamic-power-coefficient`
  cpu0/1=100、cpu2–6=121、cpu7=295。cpu7 另有独占
  idle 名 `gold-plus-*`、独占频率域、单核簇——
  **推断** cpu7 即 `0xd82` prime 核、其余 7 核 `0xd81`
  （A725 级），但 MIDR↔索引对应无直接证据，标推断非实测。
- 缓存：每核 L2 子节点，`next-level-cache` 全指向 cpu@0 下
  共享 L3（phandle `0x9`）；cache size/sets/line-size 样本
  未给，主线草案不发明。
- 无 `operating-points-v2` 于 cpu 节点（OPP 在下游
  cpufreq-hw 域表内，本线未解析）；M1 固定频率口径不变。

## PSCI（样本实测 + binding 对照）

- `/soc/psci`：`compatible="arm,psci-1.0"`、`method="smc"`，
  与 psci.yaml 必填项逐字吻合；无 cpu_on/off 等 function ID
  （1.0 不需要）。
- 层次化形态：`cluster-pd`（`domain-idle-states` 三态
  l3-off/llcc-off/cx-ret，suspend-param `0x41000044` /
  `0x4100b344` / `0x41001344`）+ `cpu-pd0..7` 各挂
  `power-domains=<&cluster-pd>`，每核 `power-domain-names=
  "psci"`。即样本是 OS-initiated 层次 idle 形态（binding
  Example 2），非扁平形态。
- `/idle-states` `entry-method="psci"`；per-cluster 两态
  （pc `0x40000003`、rail-pc `0x40000004`，gold-plus 例外
  c3/c4 同 param 不同 latency），含 entry/exit latency 与
  min-residency 原值（解析记录在本线工作输出，未逐项转录
  入草案——L0/M1 深 idle 关闭，启用前须整表复核转录）。
- 未知：PSCI 固件实际版本/功能位（样本只声明 1.0）、
  `SYSTEM_RESET` 有效性（UEFI 侧 ResetSystem no-op 已有
  第三方实测，Linux 侧仍未知，A9 不变）、次核在 ABL/PSCI
  侧停泊状态（SEC 审计遗留）。

## GIC / timer（样本实测 + binding 对照）

- `interrupt-controller@17100000`：`compatible="arm,gic-v3"`
  （无 qcom 前缀串）、`#interrupt-cells=<3>`、
  `reg`（样本 /soc 为 1/1 cells）GICD `0x17100000+0x10000`、
  GICR `0x17180000+0x200000` 单区，
  `#redistributor-regions=<1>`、`redistributor-stride=
  <0 0x40000>`（uint64 形态与 binding 一致；8 核 × 256 KiB
  = 2 MiB 与 GICR 区大小整除互洽）、
  `interrupts=<1 9 4>`（VGIC maintenance PPI 9）。
  GICD 基址与 Bonito DSC 记录 `0x17100000` 互洽。
  无 GICC/GICH/GICV 区（binding 可选，Armv8.2+ 系统寄存器
  接口形态自洽）。
- ITS 子节点 `msi-controller@0x17140000`：
  `compatible="arm,gic-v3-its"`、`#msi-cells=<1>`、
  `reg=0x17140000+0x20000`；GIC 节点自带
  `#address-cells=<1>`/`#size-cells=<1>`/`ranges`。
  注意 ITS 区落在 GICD 与 GICR 之间（0x17140000），
  与 GICR 区不重叠。
- PDC：`interrupt-controller@b220000`
  `compatible="qcom,tuna-pdc","qcom,pdc"`，
  `reg=0x0b220000+0x10000`、`0x174000f0+0x64`（疑
  GICR 唤醒寄存器窗，未证），`#interrupt-cells=<2>`，
  `interrupt-parent` 指向 GIC，`qcom,pdc-ranges` 长表
  未转录。主线 `qcom,pdc` 驱动存在但 tuna 兼容串/范围表
  语义未核——草案故意不含 PDC，唤醒中断路径列未知。
- timer：`compatible="arm,armv8-timer"`，
  `interrupts=<1 13 0xf08>,<1 14 0xf08>,<1 11 0xf08>,
  <1 12 0xf08>`，`clock-frequency=<0x124f800>`=19.2 MHz。
  **与现草案差异**：sm8735.dtsi 第 4 个 PPI 写 `<1 10 0xf08>`
  （通用 hyp timer 例），样本为 **12**。12 的语义（hyp
  virtual timer PPI 惯例为 10/12 分工）未证，草案片段按
  样本写 12 并标注，禁止无证据「修正」回 10。
  另有 `arm,armv7-timer-mem` 帧节点（frame0 启用、1–5
  disabled），主线 M1 不需要，未入草案。

## 产出草案片段

[`onyx-cpu-psci-gic-draft.dtsi`](onyx-cpu-psci-gic-draft.dtsi)
（149 行，SHA256 `302f60f6…7ecb`）：独立片段，未被
`xiaomi-onyx.dts` include，未改 sm8735.dtsi 占位。
内容：根级 `psci`（arm,psci-1.0/smc）、8 核节点
（reg/enable-method/capacity，compatible 暂
`arm,cortex-a725` PROPOSAL 并注样本 `qcom,kryo`）、
`gic:` label + GICD/GICR/stride/maintenance/ITS、
timer（样本 PPI 含 12 + 19.2 MHz）。全部节点
`status="disabled"` 仅为未合并期惰性，文件头明示
启动核合并时不得保持 disabled。reg 按 sm8735.dtsi
soc 2/2 cells 写 2-cell 形态（样本 1/1，物理地址同值）。

校验：`check-mainline-dts-draft.py` 单文件审计
**0 ERROR / 0 WARN / 2 INFO**（gic/its label 未被引用，
消费者 interrupt-parent 接线属 M1 合并批），退出码 0。
脚本非 dtc，不证明可编译。

## 缺口清单（消解 / 残留）

已消解（KK 缺口 → 样本证据）：
1. 7 核缺席 → 8 核 reg/簇/频率域/capacity 全表。
2. enable-method TODO → `psci` + psci 节点 compatible/method。
3. GIC 无 label/reg 双零 → `gic:` label、GICD/GICR/ITS
   地址与大小、stride、maintenance PPI。
4. timer 中断占位核对 → 样本 PPI 表，且发现草案
   PPI 10 与样本 12 不符。

残留未知（不得发明，M0/M1 门禁）：
1. MIDR `0xd82` 对应索引（推断 cpu7）、CPU compatible
   命名共识（`qcom,kryo` vs `arm,cortex-a725` vs 新串）、
   SVE 状态。
2. idle-states 整表转录与 OS-initiated 层次形态是否
   原样进主线（L0 深 idle 关闭，启用另立门禁）；
   OPP/电压表、cpufreq-hw 域表未解析。
3. PDC `qcom,tuna-pdc` 兼容与 `qcom,pdc-ranges` 语义、
   第二 reg 窗用途；唤醒中断无 PDC 时的降级行为。
4. timer PPI 12 语义；GIC rev（样本仅 gic-v3 串，
   v3.1/v4 特性位未知）、ITS 实际可用性（MSI 消费者
   未接线）。
5. 样本 A/B 两份 DTB 差异、样本与本机运行时 FDT 的
   CPU/GIC 段等同性（U1 未证）；dtbo 是否改动 cpu/gic
   节点未查（overlay 以板级外设为主，属推断）。
6. PSCI `SYSTEM_RESET`/次核停泊真机行为（探针项）。

索引/研究包登记待集成线；R-070、探针 NO-GO、
UNVERIFIED 禁刷口径不变。
