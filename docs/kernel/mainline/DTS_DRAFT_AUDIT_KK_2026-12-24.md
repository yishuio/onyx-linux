# ONYX 主线 DT 草案语法/引用审计（并行 KK，2026-12-24）

主机侧静态审计，未碰设备，未改共享看板，未改三份草案本身。
本审计**不证明可编译、可启动或驱动兼容**：本机无 `dtc`
（`command -v dtc` 无结果），未对主线树构建，未做 binding 校验
（dt-schema）、未验证任何寄存器/时钟/中断数值。

## 审计对象与工具

| 文件 | 行数 | 节点* | amendment | 显式 `status="disabled"` | TODO 出现/行 | label | 引用出现 | SHA256 |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `sm8735.dtsi` | 204 | 22 | 0 | 15 | 27 / 27 | 11 | 0 | `bb919a8a…1ce7` |
| `xiaomi-onyx.dts` | 52 | 2 | 3 | 3 | 3 / 3 | 0 | 3 | `6a13754e…ad30b9` |
| `onyx-panel-touch-draft.dtsi` | 274 | 10 | 2 | 5 | 36 / 35 | 6 | 7 | `aeeeba10…630d7e4b` |

\* 节点计数含根节点与结构节点（aliases/chosen/cpus/memory/
reserved-memory/soc/display-timings/timing），不含 `&label {}` amendment。
TODO 合计 66 处 / 65 行（panel 草案第 94 行一行为 2 处）。

工具：[`scripts/check-mainline-dts-draft.py`](../../../scripts/check-mainline-dts-draft.py)
（SHA256 `794d74bf…755f7`），注释/字符串感知的小型 DTS 子集解析器，
检查括号结构、label 定义/引用、include 目标、status/TODO 计数、
同文件同父节点名与 unit-address 碰撞、unit-address 与首个 `reg`
地址、零 size `reg`、stdout-path alias、面板 timing 算术与配套文档
时钟一致性。它不是 dtc 替代品。

实跑结果（2026-12-24，主机侧）：

- `--self-test`：PASS（合成好树 0 ERROR；合成坏树命中
  undefined-reference / duplicate-unit-address / unit-vs-reg 等预期码）。
- 三文件合并审计：**0 ERROR / 11 WARN / 24 INFO**，退出码 0；
  `--strict` 退出码 1（WARN 存在，符合预期）。
- 单独审计 panel 草案：5 WARN，其中 `&tlmm`、`&qupv3`、`&dsi0`
  三个引用均未定义——它当前未被 `xiaomi-onyx.dts` include，
  只有在与 `sm8735.dtsi` 同一翻译单元的假设下前两者才解析，
  `&dsi0` 仍为故意占位。板级翻译单元（sm8735 + xiaomi-onyx）
  的 `&ufs`/`&usb`/`&gpu` 三引用全部解析。

## WARN 明细（11）

1. **未定义引用 `&dsi0`**（panel 草案 114 行）：故意占位，
   P10 DPU/DSI 主机节点不存在；接线前必须先落地主机节点，
   不得为“能编译”伪造。
2. **`/dts-v1/;` 出现在被 include 的 `sm8735.dtsi`（21 行）**：
   `xiaomi-onyx.dts` 自身已有 `/dts-v1/;`（13 行）再 `#include`
   该文件，翻译单元内出现两次版本标记；dtc 语法通常只允许
   顶部一次。本机无 dtc，未实测报错形式——M1 首次编译前应
   删去 `.dtsi` 内的版本标记（常规 `.dtsi` 写法）。
3. **unit-address `@0` 碰撞 ×5**（sm8735 soc 子节点）：
   `clock-controller@0`、`pinctrl@0`、`iommu@0`、`spmi@0`、
   `geniqup@0`、`thermal-sensor@0` 六节点同为 `@0` 且 `reg`
   地址同为 0。占位碰撞而非真实地址图；填 M0 FDT 地址时
   逐个消解。
4. **unit-address 与 `reg` 不一致 ×2**：
   `clock-controller@1`（tcsrcc，100 行）unit=1 但 reg 地址=0；
   `panel@1`（36 供，164 行）unit=1 但 reg=<0>（与 42 供同
   DSI 通道、双节点并列的草案便利写法）。均为 dtc
   `unit_address_vs_reg` 类警告；panel 双供最终形态
   （单节点+运行时选择 vs 双节点）定版时一并处理。
5. **`stdout-path` alias 未定义**：板级 `chosen/stdout-path =
   "serial0:115200n8"`（20 行），但 sm8735 的 `aliases` 节点
   为空（仅 TODO 注释）。UART SE 定版前该引用悬空。
6. **配套文档时钟数值错误**：`ONYX_PANEL_TOUCH_DRAFT.md`
   写 `clock-frequency = <468249600>`，草案两 timing 均为
   `<468211200>`；复算 1370×2848×120 = 468,211,200，
   **草案值正确、文档值笔误**（数字易位）。两 timing 的
   H total 1370 / V total 2848 与 120 Hz 精确整除，
   脚本 INFO 已确认。

## INFO 明细（24）

- **未引用 label ×10**：`gcc`、`tcsrcc`、`rpmhpd`、`apps_smmu`、
  `spmi_bus`、`tsens`（sm8735）与 `panel_vddldo`、
  `panel_o10u_42`、`panel_o10u_36`、`touch_spi`（panel 草案）。
  多为未来消费者（clocks/power-domains/iommus/supplies/endpoint）
  未落地所致；其中 `panel_vddldo` 已定义却无任何 panel supply
  引用，是接线清单的明确一项。
- **零 size `reg` ×12**：`memory@80000000`、sm8735 内
  gcc/tcsrcc/tlmm/smmu/spmi/qupv3/tsens/ufs/usb/gpu 共 10 个，
  及 panel 草案 `spi@a90000`。全部为占位，启用前须以
  M0 运行时 FDT 逐项填充；`memory` size=0 与
  `reserved-memory` 空节点意味着 DRAM/carveout 尚未建模。
- **timing 算术 ×2**：见 WARN 6。

## 计数口径纠正（文档与实测不符）

- 本目录 `README.md` 称 sm8735「16 个节点全 disabled」：
  实测显式 disabled **15** 处（第 16 处是文件头注释里的
  `status = "disabled"` 字面量，grep 计数误纳），且节点
  总数 22，其中根/aliases/chosen/cpus/memory/reserved-memory/
  soc 7 个结构节点无 status（本身正常）。准确口径：
  15 个设备节点显式 disabled，结构节点无 status。
- panel 草案同理：显式 disabled **5** 处（vddldo 稳压器、
  双 panel、touch SPI、touchscreen），文件头注释另有 1 处
  字面量；根/display-timings×2/timing×2 无 status（正常），
  `&dsi0`/`&qupv3` amendment 本身不带 status。
- 板级 3 处 disabled 是对已 disabled 的 `&ufs`/`&usb`/`&gpu`
  重申，合并翻译单元内唯一显式 disabled 设备节点为
  15（sm8735）+ 5（panel，假设接入）= 20。
- README 的「27 处 TODO」与实测一致。

## 人工语义审计（脚本未覆盖）

- **CPU**：仅 `cpu@0` 一个节点且 `status="disabled"`，
  其余 7 核、MPIDR、enable-method=psci、idle/OPP 全 TODO。
  启动核 disabled 的语义在真正合并启动前必须纠正，
  不能把骨架原样当可启动 DT。
- **中断**：`interrupt-controller`（GIC）无 label、reg 双零占位；
  timer/tlmm/ufs/usb/gpu 的 `interrupts` 无 `interrupt-parent`
  指向，ufs/usb/gpu/tlmm 为 `<0 0 0>` 占位。消费者接线与
  GIC label 是同一批 M1 工作。
- **地址翻译**：`soc@0` 无 `reg`、`ranges;` 空（恒等映射约定）；
  `qupv3` `reg` 为 0/0 且 `ranges;` 空，但其子节点
  `spi@a90000` 地址 0xa90000 落在父 reg 范围之外——
  GENI QUP 拓扑（SE 子节点寻址方式）定版时须一并解决，
  现写法只是占位共存。
- **无 reg 的平台节点**：`rpmhpd`、`interconnect` 无 reg/
  共享内存/mailbox 描述，binding 形态未定；`tcsrcc` 无
  `#reset-cells`（与 gcc 不对称，是否为故意未注明）。
- **SPMI**：`#address-cells=<1>`、`#size-cells=<0>`、无 ranges，
  PMIC 子节点寻址与型号均未定（与草案注释一致）。
- **GPIO 引用元数正确**：`tlmm` `#gpio-cells=<2>`，
  panel 草案三处 `<&tlmm N 0>`（184/14/14）元数匹配；
  极性 flag 全为 0 且已标 TODO，未冒充已定版。
- **panel 双供**：两节点同 `reg=<0>`、同 timing、双 disabled，
  DT 内无运行时选择机制（lcd_id strap 读取路径未建模）；
  选供逻辑归属（驱动 vs 板级代码）仍是 P11/P12 决策。
  另：草案头与配套文档称「本机是哪一供未知」已过时——
  2026-12-24 设备采集已闭合本机为 42 供
  （`mdss_dsi_o10u_42_02_0a_dsc_vid`，见
  [PANEL_IDENTITY](../../hardware/PANEL_IDENTITY_2026-12-24.md)）；
  但全型号仍须运行时选供，不得把 42 写死，touch 的
  tm/csot 映射仍未知。
- **compatible 全为提案**：sm8735 根/gcc/tcsrcc/tlmm/rpmhpd/
  icc/tsens/gpu、板级 `xiaomi,onyx`、panel 双供、
  `qcom,sm8735-geni-spi`、`novatek,nt38771` 均待命名共识/
  DDIC 定版；带 fallback 的 smmu/ufs/usb 亦未验证 fallback
  驱动真能绑定。`regulator-fixed` 为标准 binding，但其
  `gpio` flag 与 `enable-active-high` 的一致性、boot-on
  取舍已在草案标 TODO。
- **supply/endpoint 缺席**：panel 无 vddio/vddldo/vci supply
  phandle、无 port/endpoint、无 data-lanes；touch 无 IRQ/
  reset/supply/size。这些与草案 TODO 一致，未发明属性，
  纪律正确，但意味着离可绑定形态尚远。

## 结论与建议顺序

三份草案在静态结构层自洽：括号/分号结构无 ERROR，
引用除故意占位 `&dsi0` 外在合并假设下全解析，TODO 与
disabled 纪律（设备节点全 disabled、数值只进注释或标
TODO）保持完好。WARN 全部属于占位期预期问题或文档笔误，
无一构成“已可编译”的证据——本机无 dtc，编译从未发生。

M1 接线前建议顺序（本线未执行，留待集成/后续线）：
1. 删 `sm8735.dtsi` 内 `/dts-v1/;`，装 dtc 后首次实编
   板级翻译单元并记录全部 dtc 警告原文。
2. 修配套文档时钟笔误与 README disabled 计数口径；
   更新 panel 草案“本机供别未知”的过时表述（保留
   全型号运行时选供要求）。
3. M0 FDT 资产到位后逐项消解 `@0` 碰撞、零 size reg、
   GIC label/interrupt-parent、serial0 alias、qupv3
   子节点寻址，再谈逐节点启用与 binding 校验。
