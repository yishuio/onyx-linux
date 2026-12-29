# ONYX 样本 DTB OPP/cpufreq 频率域审计（并行 LA，2026-12-24）

主机侧审计，未碰设备，未改共享看板，未改 KK/KR/KS 草案本体。
承接 KS 残留未知第 2 条（OPP/电压表、cpufreq-hw 域表未解析），
解析同版本官方样本 `vendor_boot.img` DTB 区（方法、哈希同 KS：
FDT A 483,475 B `8da4e3f8…d5c`，3,355 节点；DTB 本体未入仓）。
**不证明可编译、可启动或驱动兼容**；本机无 dtc，Linux 功能
验证仍为零。频率数值均为离线样本实测，非本机等同证明（U1 未证）。

## 核心结论：DT 内没有 CPU OPP/电压表

全树检索 `operating-points-v2` 仅一处：`/soc/sdhc2-opp-table`
（SDHCI，非 CPU，100/202 MHz 两档）。CPU 节点无
`operating-points-v2`、无 `clocks`、无 `*-supply`（逐项核对
8 核属性全集）；`qcom,cpufreq-hw` 节点无频率/电压表属性。
即下游路线是 **EPSS 硬件 cpufreq**：OPP/电压由硬件/固件侧
（DCVS/EPSS）管理，DT 只给域寄存器窗与域-核映射。
主线路线图「OPP/电压表须从下游 DT 提取」的前提不成立——
下游 DT 无表可提；主线若走 `qcom-cpufreq-hw` 类驱动，
频率表须来自硬件 LUT 读取（该框架惯例），EPSS 变体
（compatible `qcom,cpufreq-epss`）主线支持状态未核，列未知。
M1 固定频率口径不变，且固定点选择无 DT 依据，须探针实测。

## cpufreq-hw 域表（样本实测）

`/soc/qcom,cpufreq-hw`：`compatible="qcom,cpufreq-epss"`，
`#freq-domain-cells=<1>`，phandle 7（cpu 节点
`qcom,freq-domain=<&cpufreq_hw N>` 引用）。

| 域 | reg | interrupt-names | interrupts (SPI) | 域内核（KS 拓扑） |
|---|---|---|---|---|
| freq-domain0 | `0x17d91000+0x1000` | dcvsh0_int | 30 | cpu0/1（cluster0） |
| freq-domain1 | `0x17d92000+0x1000` | dcvsh1_int | 31 | cpu5/6（cluster2） |
| freq-domain2 | `0x17d93000+0x1000` | dcvsh2_int | 19 | cpu7（cluster3，prime 推断） |
| freq-domain3 | `0x17d94000+0x1000` | dcvsh3_int | 738 | cpu2/3/4（cluster1） |

- interrupts 形态 `<0 SPI 4>`（type 0=SPI，flags 4=电平高）；
  域 3 的 SPI 738 远离其余三域（19/30/31），原值记录，
  语义未核，禁止「修正」。
- `clocks` 两路：`xo`→`/soc/rsc@17a00000/drv@2/clock-controller`、
  `alternate`→`/soc/clock-controller@100000`（phandle 解析实测；
  两控制器 compatible/clock id 未解析，草案留 TODO）。
- 域编号与簇序不一致（域 3=cluster1、域 1=cluster2），
  与 KS 记录一致；引用时禁止按簇序猜域号。
- `/soc/qcom,cpufreq-hw-debug`（`qcom,cpufreq-hw-epss-debug`）
  以 `qcom,freq-hw-domain=<&hw 0..3>` 引用四域，无新信息。
- `/soc/qcom,cpufreq-cdev` 四子节点 `cpu-cluster0..3` 的
  `qcom,cpus` phandle 表解析为 cluster0=cpu0/1、
  cluster1=cpu2/3/4、cluster2=cpu5/6、cluster3=cpu7，
  与 KS cpu-map 2+3+2+1 独立互洽（cdev 簇序≠域序，见上）。
- `/soc/qcom,cpufreq_stats`（`qcom,cpufreq-stats-v2`）、
  `/soc/qcom,c1dcvs`（`qcom,c1dcvs-v2`）仅 compatible+phandle，
  无表。cpu 节点 `#cooling-cells=<2>`（thermal cooling
  接口存在；cooling-map 引用 cpu cdev 的热区细节属 thermal
  线范围，本线未展开）。

## 频率点线索：memlat 表（非 OPP 表，慎用）

DT 内唯一 CPU 频率数值来源是 `/soc/qcom,memlat/*/*` 的
`qcom,cpufreq-memfreq-tbl`（CPU 频率 kHz ↔ 内存频率配对，
供 memlat 投票，非 cpufreq OPP 定义）。`qcom,cpulist`
phandle 解析给出三档命名与核集：

| memlat 档 | cpulist | 表中 CPU 频率点并集 (kHz) |
|---|---|---|
| silver | cpu0/1 | 364800, 614400, 748800, 883200, 979200, 1075200, 1286400, 1401600, 1632000, 1785600, 2016000 |
| gold | cpu2–6 | 480000, 633600, 940800, 1190400, 1401600, 1632000, 1824000, 2073600, 2438400, 2803200, 2918400, 3014400 |
| prime | cpu7 | 480000, 633600, 940800, 960000, 1228800, 1478400, 1920000, 2169600, 2515200, 2956800, 3187200, 3206400 |

判读边界（防误用）：
- gold 档横跨两个频率域（域 3=cpu2/3/4、域 1=cpu5/6），
  并集**不是**任一域的 OPP 表；两域各自频率集 DT 未给。
- 表中点是 memlat 投票锚点，未必等于硬件 OPP 全集
  （可能抽样）；`*-compute`/`prime-latfloor` 变体 cpulist
  含 cpu7，其 3187200 等点已剔除出上表 gold 并集口径
  （gold-compute 原始并集含 3187200，属 prime 点污染，
  记录备查）。
- 上限锚点：silver 2.016 GHz、gold 3.0144 GHz、
  prime 3.2064 GHz，与 capacity（cpu7=1157、余 1024）、
  dynamic-power-coefficient（100/121/295，KS）方向自洽，
  仅作量级互洽，不证明 OPP 上限即此值。
- 电压：DT 内无 CPU 域电压数值。RPMh regulator 侧仅
  `cxlvl`/`mmcxlvl` 等 level 型 init 值（如 384/56 level），
  level→电压映射未核，且与 CPU 域对应关系未证；
  不得据此编造 opp-microvolt。

## A/B 两份 DTB 对照

cpu/cpufreq 相关路径（`/cpus/**`、含 `cpufreq` 路径）
A/B 逐属性比对**零差异**（本线实测）。KS 残留未知第 5 条
在本线范围内收窄：A/B 差异不在 CPU/cpufreq 段；
全树差异与 U1 等同仍未证，dtbo 是否改动 cpufreq 节点未查
（dtbo 未解出，属推断性未知，保留）。

## 产出草案片段

[`onyx-cpufreq-draft.dtsi`](onyx-cpufreq-draft.dtsi)：
独立片段，未被板级 include。含 cpufreq-hw 四域
reg/interrupts（样本原值）、`#freq-domain-cells`、
域-核映射注释表；compatible 暂记样本串并标 PROPOSAL
（主线 binding 未核）；clocks 以 TODO 占位（控制器
compatible/id 未解析，不发明）；`status="disabled"`
为未合并期惰性。不含 OPP 表——样本无表，草案不编造。

## 残留未知（不得发明）

1. EPSS 硬件 LUT 内容（每域频率/电压全集）、
   `qcom,cpufreq-epss` 主线驱动/binding 支持状态、
   与 `qcom-cpufreq-hw` 框架的寄存器兼容性。
2. 域 3 SPI 738 语义；两路 clocks 的控制器 compatible
   与 clock id；`alternate` 时钟用途。
3. gold 两域（域 3/域 1）各自频率集与上限是否相同；
   memlat 锚点与硬件 OPP 的对应关系。
4. CPU 域电压轨（regulator 对应、level 映射）；
   energy model 缺席（全树无 energy 相关 cpu 属性，
   EAS 需另行标定，M6 范围）。
5. dtbo overlay 对 cpufreq/cpu 节点的改动；样本与本机
   运行时 FDT 的 cpufreq 段等同性（U1）；固定频率
   M1 档位选择（须探针实测当前频率/电压行为）。

索引/研究包登记待集成线；R-070、探针 NO-GO、
UNVERIFIED 禁刷口径不变。
