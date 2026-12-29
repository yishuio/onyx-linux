# ONYX cpufreq 草案 LH 缺口修复（并行 LO，2026-12-24）

主机侧草案修复，未碰设备，未改共享看板，未编译（本机无 dtc）。
承接 LH《CPUFREQ_EPSS_MAINLINE_LH_2026-12-24》草案缺口清单
①②④⑤（③ clocks 本体待 id 解析、⑥ status 由集成线决定，
本线保留 disabled）。**不证明可编译、可启动或驱动兼容**；
探针 NO-GO、UNVERIFIED 禁刷不变。

## 改动

[`onyx-cpufreq-draft.dtsi`](onyx-cpufreq-draft.dtsi) 62→135 行，
SHA256 `af01cef5…63d`（修复前 `46f4d86e…11f6`）：

1. **compatible 成对**（LH 缺口①）：
   `"qcom,sm8735-cpufreq-epss", "qcom,cpufreq-epss"`，
   注释明示专属串为提议名、非已存在 binding 条目，
   binding+驱动 match 条目仍须上游新增；通用串单独
   是否命中驱动未核，不得依赖。样本单通用串口径保留
   在注释。
2. **`#clock-cells = <1>`**（LH 缺口②）：驱动为 CPU
   时钟 provider 的主线必需项，与既有
   `#freq-domain-cells = <1>` 并列。
3. **CPU 双引用**（LH 缺口④）：8 核各加 amendment
   `clocks = <&cpufreq_hw N>;` +
   `qcom,freq-domain = <&cpufreq_hw N>;`，N 按样本
   域映射（CPU0/1→0、CPU2/3/4→3、CPU5/6→1、CPU7→2；
   域序≠簇序）。为此给 KS 草案
   `onyx-cpu-psci-gic-draft.dtsi` 的 8 个 cpu 节点加
   label `CPU0..CPU7`（仅加 label，149 行不变，
   SHA256 `302f60f6…7ecb`→`8c78b064…7f6`）；路径引用
   `&{/cpus/cpu@…}` 形式审计解析器不支持且非主线
   惯例，已弃用。
4. **interrupt-names 主线命名**（LH 缺口⑤）：
   `dcvsh-irq-0..3`，样本名 `dcvsh0_int..3_int` 保留
   在注释；驱动是否依赖名字未核。SPI 值原样
   （30/31/19/738，738 注释更新为 LH 同构降级口径）。
5. **clocks 本体仍 TODO**（LH 缺口③未关闭）：注释扩写
   xo 速率=LUT 换算基准、alternate id 未决，并明示
   **不得抄 SM8650 的 `bi_tcxo_div2`/`GCC_GPLL0` id**
   （仅类比）；占位形态以注释给出，无伪造 phandle。

## 静态审计（非 dtc/binding 证明）

`scripts/check-mainline-dts-draft.py`：

- 修复前单文件：0 ERROR / 0 WARN / 1 INFO
  （cpufreq_hw label 未被引用）。
- 修复后单文件：0 ERROR / 8 WARN / 0 INFO
  （8 个 CPU label 在单文件集内未定义，预期内；
  amendments=8、refs=24、TODO 3 行）。
- 与 KS 片段合并审计：**0 ERROR / 0 WARN / 2 INFO**
  （INFO 为 KS 既有 gic/its 未引用 label，与本线无关），
  rc=0。cpufreq_hw 未引用 INFO 已消除。
- 域映射脚本断言 PASS：8 核 clocks 与
  qcom,freq-domain 两引用域号一致且与样本映射逐核
  相等；无 `clocks = <&gcc …>` 抄写。

## 残留未知（承 LH，未推进）

binding 条目与驱动 match 不存在（提议名）、clocks id/
xo 速率、LUT 内容与寄存器偏移兼容性（档 A/B/C 未决）、
interrupt-names 依赖性、dtbs_check 未跑、status 合并期
去留。索引/研究包登记待集成线；R-070、探针 NO-GO 不变。
