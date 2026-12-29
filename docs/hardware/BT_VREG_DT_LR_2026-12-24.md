# 蓝牙电压轨 / GPIO / UART DT 审计（并行线 LR，2026-12-24）

承接 [btqca-wcn7750-orn.md](../../patches-draft/btqca-wcn7750-orn.md)
（LL）§4 TODO：`qca_soc_data_wcn7750` 电压轨表为空占位，定版来源
为 onyx DT 蓝牙节点 supply 列表 + btpower 轨名/负载。主机侧只读，
未碰设备、未改 LL 草案/共享看板；专有二进制只记文件名/大小/哈希
与反汇编结论，不分发。

## 证据与方法

- 样本：同版本官方包 `OS3.0.303.0.WOLCNXM`（U1 本机逐字节等同
  未证）。`vendor_boot.img` 100,663,296 B，SHA256 `4a050d92…3136`，
  DTB 区首份 FDT 483,475 B（`8da4e3f8…d5c`）；`dtbo.img`
  18,874,368 B，SHA256 `d46764e4…52b`（与 DTBO_PANEL_TOUCH 登记
  一致，选择性解出到临时目录解析后已清理），单 entry overlay
  440,076 B、1,682 节点。
- `btpower.ko` vendor_dlkm，138,264 B，SHA256 `a5f97a86…ec3`
  （ko-manifest 登记一致）：符号表 + `.data` 重定位 + 反汇编
  `dt_parse_vreg_info`。
- 可复现：`scripts/parse-bt-vreg-dt.py <vendor_boot.img> <dtbo.img>`
  （SHA256 `32c2a0c9…84b`，标准库自写 FDT 解析，本机无 dtc），
  实跑输出与下文一致。证据等级：**实证**＝样本 DT/反汇编直接读出；
  **推断**＝命名/数值对应；**未知**＝未采集。

## 1. 蓝牙节点在 dtbo，不在基座 DT（实证）

基座两份 FDT 均无 `-bt` compatible 节点。dtbo `fragment@64`
（target=`/soc`）overlay 子节点 `bt_tuna`：
`compatible = "qcom,wcn7750-bt"`（另有布尔属性
`qcom,wcn7750-bt`），phandle 332。LL 草案拟新增的 compatible
与下游实际取值一致。

## 2. 电压轨：DT 八轨 + btpower 九轨表（实证）

btpower 平台描述符 `bt_vreg_info_wcn7750`（`.data+0x2760`，
name=`qcom,wcn7750-bt`）指向轨表 `bt_vregs_info_qca6xx0`
（与 `vreg_info_wcn6750` 共用同一表），`num_vregs=9`。表内九轨
（name / 默认 min–max µV / retention 字节）：

| # | 轨名 | 表默认 µV | DT supply | DT `-config` [min,max,load,retention,fmd] µV |
|---|---|---|---|---|
| 0 | `qcom,bt-vdd-io` | 1800000–1800000 | L3G `pm_v6g_l3`（固定 1800000） | [1620000, 1800000, 0, 1, 1] |
| 1 | `qcom,bt-vdd-aon` | 966000–966000 | S3B `pmxr2230_s3`（864000–1040000） | [900000, 1040000, 0, 1, 0] |
| 2 | `qcom,bt-vdd-rfacmn` | 950000–950000 | S3B（同上） | [900000, 1040000, 0, 1, 0] |
| 3 | `qcom,bt-vdd-dig` | 966000–966000 | S3B（同上） | [900000, 1040000, 0, 1, 0] |
| 4 | `qcom,bt-vdd-rfa-0p8` | 950000–952000 | L6K `pmr_nalojr_l6`（1100000–2000000） | [900000, 2000000, 0, 1, 0] |
| 5 | `qcom,bt-vdd-rfa1` | 1900000–1900000 | S1B `pmxr2230_s1`（1840000–2104000） | [1900000, 2104000, 0, 1, 0] |
| 6 | `qcom,bt-vdd-rfa2` | 1900000–1900000 | S2B `pmxr2230_s2`（1240000–1408000） | [1330000, 1408000, 0, 1, 0] |
| 7 | `qcom,bt-vdd-asd` | 2800000–2800000 | **无** | **无** |
| 8 | `qcom,bt-vdd-ipa-2p2` | 2200000–2210000 | S1G `pm_v6g_s1`（2156000–2400000） | [2156000, 2400000, 0, 1, 1] |

- supply 经 dtbo `__fixups__` 解析到基座 regulator 符号
  （S1G/S1B/S2B/S3B/L3G/L6K，均为 `rsc@17a00000/drv@2` RPMh
  regulator）；aon/rfacmn/dig 三轨共用同一物理轨 S3B。
- `-config` 五元组语义由 `dt_parse_vreg_info` 反汇编实证：
  `[min_vol, max_vol, load_curr, is_retention_supp, fmd_mode]`
  （四元组变体无 fmd）；存在时覆盖表默认 min/max/load/retention。
  八轨 load 全为 **0**，表默认 load 亦为 0。
- `qcom,bt-vdd-asd` 在 DT 无 supply/config：`dt_parse_vreg_info`
  对缺失 supply 只打印 `is not provided in device tree` 并返回 0
  （容忍），故下游实际启用八轨，asd 为表内残留项。
- 两处数值不一致如实登记、不修正：io config min 1620000 低于
  L3G 固定 1800000；rfa-0p8 config min 900000 低于 L6K 下限
  1100000。`regulator_set_voltage` 实际落点**未知**（钳制/失败
  均未运行时验证）。

## 3. GPIO / 时钟（实证）

| 功能 | DT 属性 | 控制器 | 编号 |
|---|---|---|---|
| BT_EN（reset） | `qcom,bt-reset-gpio` | `pm8550vs_g_gpios`（`qcom,pm8550vs-gpio`） | 4 |
| FMD clk | `qcom,bt-fmd-clk-gpio` | `pm8550vs_g_gpios` | 3 |
| SW_CTRL | `qcom,bt-sw-ctrl-gpio` | `tlmm`（`qcom,tuna-tlmm`） | 80 |
| WL reset | `qcom,wl-reset-gpio` | `tlmm` | 35 |

pinctrl-names `bt_en/sw_ctrl/bt_fmd_clk_en`：bt_en=pm8550vs
gpio4（output-enable）、bt_fmd_clk_en=pm8550vs gpio3
（input-enable）、sw_ctrl=tlmm gpio80（mux `wcn_sw_ctrl`，
与 WLAN 节点共用同一 pin 状态）。`mpm_wake_set_gpios=<80>`。
时钟 `clocks=<&rpmhcc 6>`、`clock-names="bt_rf_clk1"`
（rpmhcc=`qcom,tuna-rpmh-clk`），非 32 kHz susclk 形态；
nvmem-cells 三件为 FMD 计数（`fmd_set/fmd_chg_pon/fmd_cnt2_stop`）。

## 4. UART（实证 + 未知）

- BT UART 为基座 `qcom,qup_uart@898000`
  （`qcom,msm-geni-serial-hs`，reg `0x898000+0x4000`，SPI 461
  + tlmm 43 唤醒中断，se-clk=`<gcc 101>`），基座 status=disabled，
  dtbo `fragment@66`（target 符号 `qupv3_se14_4uart`）仅
  `status="ok"` 使能。四线引脚 tlmm gpio40 CTS / 41 RTS /
  42 TX / 43 RX（mux `qup2_se6_l0..l3`）。
- 该 UART 节点**无 bluetooth 子节点**，基座+dtbo 全树无
  `max-speed`/`local-bd-address`/`firmware-name`/
  `enable-gpios`/`swctrl-gpios` 属性。下游 HCI 挂载方式
  （serdev 子节点缺席下如何绑定 btqca/HAL）与 oper speed、
  BD 地址来源仍**未知**，与 KU 未知项一致；不得凭 DT 推定速率。

## 5. 对 LL TODO 的填表依据与残留

可填（样本实证）：

- 轨名八件（去 `qcom,bt-` 前缀的 hci_qca 形态为提议命名，
  非上游既有）：`vddio/vddaon/vddrfacmn/vdddig/vddrfa0p8/
  vddrfa1/vddrfa2/vddipa2p2`。其中 `vddio/vddaon/vdddig/
  vddrfacmn/vddrfa0p8` 已在 binding properties 内；
  `vddrfa1/vddrfa2/vddipa2p2` 不在，须同步加属性
  （additionalProperties: false）。与 WCN6750 上游九轨
  （含 `vddbtcxmx/vddrfa1p7/vddrfa1p2/vddrfa2p2/vddasd`）
  集合不同，**禁止整表照抄 6750/7850**——LL 原纪律成立，
  但理由由「未知」升级为「实测不同」。
- binding allOf required 可由 LL 的仅 GPIOs 扩展为
  enable/swctrl + 八轨 supply（DT 实有）；enable=pm8550vs
  gpio4、swctrl=tlmm gpio80 均存在，LL 两项推断
  （bt_en 不强制、sw_ctrl 强制）在样本上均有接线，
  不构成证伪。
- 电压范围以 §2 DT config 为准（binding/DT regulator 约束
  依据）；hci_qca 轨表本身只吃 name+load_uA。

仍未知（填表前须决策/实测）：

- **load_uA**：下游表默认与 DT config 均为 0。上游轨表 load
  为 RPMh 模式投票量，填 0 与填 6750 类似值行为差异未证；
  本线不发明数值，LL 检查器 TODO 断言应保留到 load 定版。
- 关断序列：下游 retention 标记 io/ipa-2p2 的 fmd=1、
  其余 retention=1/fmd=0，与 hci_qca `qca_power_shutdown`
  default 路径的对应关系未证，LL §3 复核项保留。
- `clocks`：下游 bt_rf_clk1（rpmhcc 6）与 hci_qca 可选
  susclk（NULL 名、32 kHz 假设）不是同一时钟，DT 写法
  （是否给 clocks）待 L2 定版，勿把 bt_rf_clk1 填进
  susclk 位置。
- UART 子节点形态、oper speed、BD 地址来源、asd 轨是否
  需在主线 DT 保留：未知（见 §4）。

判定：LL §4「电压轨未知」**部分关闭**——轨名/供给/电压/GPIO/
UART 位置样本实证，load_uA 与关断/clock 语义仍阻塞构建启用；
L2 蓝牙、hmt20 禁用、探针 NO-GO 不变。索引/研究包登记待集成线。
