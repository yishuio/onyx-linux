# ONYX 主线 qcom cpufreq-EPSS/hw 支持核查（并行 LH，2026-12-24）

主机侧公开源核查，未碰设备，未改共享看板，未改 LA 草案本体。
承接 LA《OPP_CPUFREQ_AUDIT_LA_2026-12-24》残留未知第 1 条：
`qcom,cpufreq-epss` 的主线驱动/binding 支持、硬件 LUT 读取方式、
与 LA 四域样本参数的匹配度、缺口补丁规模。
**不证明 SM8735 可编译、可启动或驱动兼容**；Linux 功能验证为零，
探针 NO-GO、UNVERIFIED 禁刷口径不变。

证据分级：【样本实测】=LA 离线样本 DTB；【主线源码/绑定】=公开
主线或其镜像/补丁原文；【类比】=邻近 SoC（SM8650/Halliday/
Shikra/SM6125），仅作框架与规模参照，**不是 onyx 验证**；
【未知】=公开源未决，不得发明。

## 结论先行

1. **框架已存在**【主线源码/绑定】：主线有
   `drivers/cpufreq/qcom-cpufreq-hw.c` 与
   `Documentation/devicetree/bindings/cpufreq/cpufreq-qcom-hw.yaml`，
   EPSS 是其正式变体之一；驱动自 2023-08 起支持最多 4 个频率域
   （`MAX_FREQ_DOMAINS 4`，由 3 改 4 的一行业务提交）。
   LA 的四域形态在框架容量内，不需要框架级新功能。
2. **SM8735 专属 compatible 未见**【未知/检索缺席】：本次公开检索
   未找到 `qcom,sm8735-cpufreq-epss` 或等价 SM8735 条目。
   这是「本次检索未见」，不是「主线/linux-next 必无」的证明；
   合并前须以目标内核树全文检索复核。
3. **与 SM8650 主线节点逐项同构**【类比+样本实测】：四域
   reg 基址/大小、中断 SPI 序列、clock-names、域-核映射与
   SM8650 主线 `sm8650.dtsi` 的 cpufreq 节点完全一致（见下表）。
   这显著提高「复用既有 EPSS soc_data」的可行性先验，但
   **不证明** SM8735 寄存器偏移、LUT 行布局、时钟语义、
   中断语义与 SM8650 相同——同址同构≠寄存器兼容。
4. **LUT 读取是既有机制**【主线源码】：驱动
   `qcom_cpufreq_hw_read_lut()` 从硬件读频率/电压 LUT 生成
   cpufreq 表与 OPP，DT 无 OPP 表正是该框架的正常形态，
   与 LA「下游 DT 无表可提」结论衔接：主线路线不需要、
   也不应从 memlat 锚点编造 OPP 表。
5. **缺口规模（最优情形小）**：若寄存器/LUT 布局与既有 EPSS
   soc_data 一致，缺口约四处小改：binding 加 SM8735 compatible
   条目、驱动 match 表加一行复用 EPSS soc_data、DTS cpufreq
   节点+CPU 引用、可能一行 `cpufreq-dt-platdev` blocklist。
   若 LUT 条目上限/行布局/偏移不同，规模升至 Shikra 级
   （驱动约 +23 行）或新 soc_data 级；若还要 interconnect
   带宽缩放/thermal cooling/energy model，则是另一量级
   （见「补丁规模分档」）。

## compatible 形态

- 历史形态【主线源码】：SM8250 引入 EPSS 时用通用
  `qcom,cpufreq-epss` + `epss_soc_data` 作为 match data。
- 现行惯例【主线绑定】：SoC 专属 compatible 在前、通用
  fallback 在后，如 SM8650 的
  `"qcom,sm8650-cpufreq-epss", "qcom,cpufreq-epss"`；
  binding 以 enum（专属串）+ const（通用串）的成对形式约束，
  并在 `allOf` 中按 compatible 分档约束 reg/interrupts 等
  条目数。SM4450、SM6375、SC8280XP 等均循此式；新近提案
  （Halliday、Shikra）亦被要求放弃纯通用串、引入专属串。
- 对 onyx 的含义：
  - LA 草案现写的单串 `"qcom,cpufreq-epss"`（标 PROPOSAL）
    不符合现行 binding 成对形态，`dtbs_check` 预期不过；
    上游形态应为
    `"qcom,sm8735-cpufreq-epss", "qcom,cpufreq-epss"`
    （专属串为本线**提议名**，非已存在条目）。
  - 通用串单独存在时驱动 match 表是否仍命中，本次未从
    当前主线源码原文确认【未知】；即使能 probe，也不等于
    binding 合规。不得以「能 probe」替代 binding 条目。
  - 下游样本只写通用串【样本实测】是下游惯例，不构成
    主线形态依据。

## LUT 读取机制（主线源码）

`qcom_cpufreq_hw_read_lut()` 要点【主线源码，镜像片段核对】：

- 上限 `LUT_MAX_ENTRIES 40`；逐行读
  `base + reg_freq_lut + i * lut_row_size` 与
  `base + reg_volt_lut + i * lut_row_size`，偏移与行宽来自
  compatible 对应的 `qcom_cpufreq_soc_data`
  （含 `reg_enable/reg_domain_state/reg_dcvs_ctrl/
  reg_freq_lut/reg_volt_lut/reg_intr_clr/reg_current_vote/
  reg_perf_state/lut_row_size` 等字段）。
- 频率行字段：`LUT_SRC`（bit31:30）、`LUT_L_VAL`（bit7:0）、
  `LUT_CORE_COUNT`（bit18:16）；电压行 `LUT_VOLT`
  （bit11:0，×1000 转 µV 量级）。
- 频率换算：`src` 非零时 `freq = xo_rate * lval / 1000`
  （kHz）；为零时用 `cpu_hw_rate / 1000`（alternate 时钟
  派生，`CLK_HW_DIV 2`）。故 `xo`/`alternate` 两路时钟的
  **实际速率**直接决定表值正确性，时钟身份未决则 LUT
  读数不可信（见未知清单）。
- 过滤：重复频率与 turbo 指示（`core_count ==
  LUT_TURBO_IND(1)`）条目不入常规表；同频同 core_count
  视为表尾。结果填充 cpufreq frequency table 并
  `dev_pm_opp_add`/更新 OPP。
- DT OPP 的角色是可选的交叉校验+带宽缩放：若 CPU 节点有
  `operating-points-v2`（含 interconnect 峰值带宽等），
  驱动先 disable 全部 OPP、再按 LUT 逐项 enable 对应项，
  并启用 interconnect scaling（`icc_scaling_enabled`）；
  无 DT OPP 时走纯 LUT 表、`fast_switch_possible=true`、
  不做带宽缩放【主线源码片段】。即：**无 OPP 表不阻塞
  基本 cpufreq**，阻塞的是 LLCC/DDR/L3 带宽联动。
- 驱动同时是 CPU 时钟 provider【主线绑定/源码】：节点带
  `#clock-cells=<1>`，CPU 节点以
  `clocks=<&cpufreq_hw N>` + `qcom,freq-domain=<&cpufreq_hw N>`
  双引用（N=域号）；provider 以 `.recalc_rate()` 报告
  DCVS 后的实际频率，`get()` 返回 LMh 节流后频率
  （EPSS 变体节流值取 `reg_domain_state`，与 OSM 的
  `reg_current_vote` 路径不同，主线已有专门修正）。

对 LA 未知第 1 条的回答：LUT 内容本身（每域频率/电压全集）
仍【未知】——它在硬件里，离线样本 DT 不含、公开源无
SM8735 表；但读取机制与表生成路径是既有主线功能，
探针期读回 LUT 即可与 memlat 锚点（silver 上限 2.016 GHz、
gold 3.0144 GHz、prime 3.2064 GHz【样本实测】）交叉核对，
锚点不得预先写成 OPP 表。

## 与 LA 四域参数的匹配度

| 项 | LA 样本【样本实测】 | SM8650 主线【类比】 | 判读 |
|---|---|---|---|
| 域数 | 4 | 4 | 框架上限内（MAX 4） |
| reg | `0x17d91000/2000/3000/4000 +0x1000` | 逐字相同 | 同构强信号，非兼容证明 |
| interrupts | SPI 30/31/19/738，电平高 | 逐字相同（含 738） | SPI 738 在 SM8650 亦为域3 中断，LA「语义未核」可降级为「与主线同构、语义仍待探针确认」，禁止改值不变 |
| interrupt-names | `dcvsh0_int`…`dcvsh3_int` | `dcvsh-irq-0`…`dcvsh-irq-3` | 命名差异；主线形态用后者，驱动按序取中断的假设待源码复核 |
| reg-names | `freq-domain0..3` | 相同 | 一致 |
| clock-names | `xo`, `alternate` | 相同 | 一致 |
| clocks 本体 | xo→rsc drv clock-controller；alternate→`clock-controller@100000`，compatible/id 未解析 | xo=`<&bi_tcxo_div2>`；alternate=`<&gcc GCC_GPLL0>` | alternate 为 GCC GPLL0 类时钟的先验强，但 SM8735 的 clock id 未决【未知】；xo 速率（LUT 换算基准）未决【未知】 |
| `#freq-domain-cells` | `<1>` | `<1>` | 一致 |
| `#clock-cells` | 样本无；LA 草案无 | `<1>` | **草案缺口**，主线形态必需 |
| CPU 引用 | 样本仅 `qcom,freq-domain`，无 `clocks` | 双引用 `clocks`+`qcom,freq-domain` | **草案缺口**：8 核各加两行引用 |
| 域-核映射 | 0:cpu0/1，1:cpu5/6，2:cpu7，3:cpu2/3/4 | 逐核相同 | 同构；域序≠簇序在主线亦然 |
| compatible | 单通用串 | 专属+通用成对 | **草案缺口**（见上节） |
| OPP 表 | 无 | SM8650 CPU 节点亦不靠 DT OPP 定义频率（带宽 OPP 在 bwmon 节点） | 形态一致，纯 LUT 路线成立 |

Halliday（SXR2250P）提案【类比，提案未必合并】：同基址
`0x17d91000`、两域 `0x1000`、SPI 30/31、
`"qcom,halliday-cpufreq-epss", "qcom,cpufreq-epss"`，
支持「该地址族=EPSS」的形态先验，不证明四域 SM8735 细节。

LA 草案相对主线形态的具体缺口清单（供后续 DTS 线，
本线不改草案）：①compatible 改成对形态（待 binding 条目）；
②补 `#clock-cells=<1>`；③补 `clocks` 本体（待时钟 id 解析，
不得抄 SM8650 的 `GCC_GPLL0` id 数值）；④CPU 节点双引用；
⑤interrupt-names 改主线命名或确认驱动不依赖名字；
⑥`status="disabled"` 合并期惰性保留与否由集成线决定。

## 补丁规模分档（估算，非承诺）

- **档 A（最优，寄存器/LUT 与既有 EPSS soc_data 一致）**：
  binding enum+约束约 2–10 行；驱动 match 一行级
  （复用 `epss_soc_data`）；DTS 节点约 25 行 + CPU 引用
  16 行；`cpufreq-dt-platdev` blocklist 可能 1 行
  （SM8650 先例：已支持但漏加 blocklist 致 cpufreq-dt
  probe 噪声 `-17`，后补一行【主线先例】）。
  合计约 40–60 行、4 个文件量级。先例：SM6125 binding
  增补仅 2 行（复用既有形态）【类比】。
- **档 B（LUT 上限/行布局不同）**：Shikra 先例——功能同
  EPSS 但 LUT 仅 12 条，驱动约 +23 行（新 soc_data 复用
  EPSS 配置+条目上限，循环改 `soc_data->lut_max_entries`），
  binding 另增（其 v3/v4 甚至拆独立 yaml 约 96 行）
  【类比，提案】。SM8735 若 LUT 条目 <40 且尾部读数会
  暴露假频率，即落此档。
- **档 C（寄存器偏移不同）**：新 `qcom_cpufreq_soc_data`
  一份（约 15–30 行）+ binding 约束分档；若 per-core DCVS
  行为不同（如 L3 per-core voting 的偏移重排先例
  SM8350/SC7280【主线先例】），再加逻辑分支，规模中。
- **档 D（功能完整化，非基本 cpufreq 前提）**：interconnect
  带宽缩放需 CPU OPP 表（含 `opp-peak-kBps` 等）+ bwmon/
  LLCC/DDR 节点与表（SM8650 的 llcc/cpu bwmon 表各数十行
  【类比】）；thermal cooling-map、energy model 标定
  （LA 未知第 4 条）各自独立成线。档 D 不阻塞档 A 的
  基本调频，但阻塞「功耗/热行为等同下游」的任何宣称。
- **反例警示**：SM8750 的 cpufreq 走 SCMI perf/CPUCP
  mailbox 而非 EPSS【公开源】——「更新的 Qualcomm SoC」
  不自动同机制；但 SM8735 样本 DT 明示
  `qcom,cpufreq-epss`【样本实测】，本 SoC 的 EPSS 形态
  有直接样本依据，不靠代际推断。

## 残留未知（不得发明）

1. SM8735 EPSS 寄存器偏移、LUT 行宽/条目上限、per-core
   DCVS 行为与既有 `epss_soc_data` 是否一致——决定档 A/B/C，
   公开源无 SM8735 数据，只能探针读回或等上游投稿。
2. LUT 实际内容（四域各自频率/电压全集）；gold 两域
   （域3/域1）频率集是否相同（承 LA 未知第 3 条）。
3. `xo` 实际速率与 `alternate` 的 clock id/用途；样本两
   控制器 compatible 未解析（承 LA 未知第 2 条，SPI 738
   已由 SM8650 同构降级但语义仍待确认）。
4. 当前主线 match 表是否保留纯通用串条目、binding
   `allOf` 对四域形态的精确约束文本——本次以镜像/补丁
   片段核对，合并前须对目标内核树原文复核并跑
   `dtbs_check`（本机无 dtc，未编译验证）。
5. 固件侧前置：EPSS/DCVS 在 UEFI 交接后的初始化状态、
   LMh 节流中断在主线下的行为、与 c1dcvs/cpufreq-cdev
   等下游节点的对应关系——公开源不能决，属探针范围。
6. dtbo 对 cpufreq/cpu 节点的改动、U1 等同（承 LA 未知
   第 5 条），本线未推进。

索引/研究包登记待集成线；R-070、探针 NO-GO、
UNVERIFIED 禁刷口径不变。

## 来源（公开免费源，2026-12-24 检索）

- LA 审计与草案（仓内）：`OPP_CPUFREQ_AUDIT_LA_2026-12-24.md`、
  `onyx-cpufreq-draft.dtsi`（同目录）。
- SM8650 主线 DTS 镜像（cpufreq 节点与 CPU 映射）：
  https://nxr.netbsd.org/xref/src/sys/external/gpl2/dts/dist/arch/arm64/boot/dts/qcom/sm8650.dtsi
- 驱动源码镜像片段（LUT 读取/soc_data 字段）：
  https://git.ti.com/cgit/ti-linux-kernel/ti-linux-kernel/tree/drivers/cpufreq/qcom-cpufreq-hw.c?id=99d6af6e8a22b792e1845b186f943cd10bb4b7b0
  及 v6.8-rc3 镜像
  https://git.gitlab.arm.com/linux-arm/linux-dm/-/blob/v6.8-rc3/drivers/cpufreq/qcom-cpufreq-hw.c?ref_type=tags
- 四域支持提交（2023-08-23，`MAX_FREQ_DOMAINS` 3→4）：
  https://git.zx2c4.com/laptop-kernel/commit/drivers/cpufreq/qcom-cpufreq-hw.c?id=ccc5e9817719f59b3dea7b7a168861b4bf0b4ff4
- EPSS 引入（SM8250，通用串+`epss_soc_data`）：
  https://www.spinics.net/lists/devicetree/msg378050.html
- CPU 时钟 provider 系列（binding `#clock-cells`、CPU 双引用）：
  https://lore.kernel.org/all/20221117132319.cx7cwt3dwywlt6wx@bogus/t/
- Shikra EPSS-lite 提案（LUT 12 条、驱动 +23 行、binding 形态）：
  https://lore.kernel.org/lkml/20260504-fuzzy-wapiti-of-ampleness-d8bc13@quoll/T/
- SM8650 cpufreq-dt blocklist 先例（一行补丁）：
  https://lore.kernel.org/all/20250527162513.424719846@linuxfoundation.org/
- SM6125 cpufreq-hw DTS 提案（alternate=GPLL0 类、CPU 双引用）：
  https://lore.kernel.org/lkml/20261212080713.27366-1-majidhhdri@gmail.com/t/
