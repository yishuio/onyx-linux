# ONYX 主线 DTS 草案最小修正（并行 KR，2026-12-24）

按 KK 审计（[DTS_DRAFT_AUDIT_KK_2026-12-24.md](DTS_DRAFT_AUDIT_KK_2026-12-24.md)）
建议顺序第 1、2 项做最小修正。主机侧，未碰设备，未改共享看板，
未发明任何硬件属性，未改 `xiaomi-onyx.dts`（其 `/dts-v1/;` 为翻译
单元顶部唯一版本标记，保留）。本修正不证明可编译：本机仍无 dtc。

## 改动清单

1. `sm8735.dtsi`：删被 include 文件内的 `/dts-v1/;`（KK WARN 2），
   204→202 行。
2. `ONYX_PANEL_TOUCH_DRAFT.md`：时钟笔误 `<468249600>`→
   `<468211200>`（1370×2848×120 复算，KK WARN 6；草案值原本正确，
   未改草案 timing）。
3. 节点计数口径（KK「计数口径纠正」）：README「16 个节点全
   disabled」→22 节点（含 7 结构节点）、15 设备节点显式 disabled；
   README 补 panel 草案一行（10 节点+2 amendment、5 显式
   disabled、36 TODO）；panel 说明与草案头「全部节点 disabled」→
   5 处显式 disabled + 结构节点/amendment 无 status。
4. 供别过时表述：panel 草案头、touch 注释与配套文档「本机供别
   未知」→本机已闭合 42 供（`mdss_dsi_o10u_42_02_0a_dsc_vid`，
   2026-12-24 设备采集）；保留全型号运行时选供、不得写死 42，
   touch tm/csot 映射仍未知。DDIC 未知、ABL 选供机制未知等其余
   unknown 表述未动（仍成立）。

## 校验（2026-12-24 主机侧实跑）

- 修正前复现 KK 基线：`check-mainline-dts-draft.py` 三文件合并
  **0 ERROR / 11 WARN / 24 INFO**，退出码 0。
- 修正后：**0 ERROR / 9 WARN / 24 INFO**，退出码 0；消失的恰为
  目标两项 `dts-v1-in-include` 与 `doc-clock-mismatch`，INFO 不变、
  无新增 finding。`--self-test` PASS；`--strict` 退出码 1（余下
  9 WARN 为占位期预期：`&dsi0` 未定义、@0 碰撞 ×5、
  unit-vs-reg ×2、serial0 alias 未定义，待 M0 FDT 消解，本线未动）。
- 计数实测：sm8735 202 行/22 节点/15 disabled/27 TODO；
  xiaomi-onyx 52 行/2 节点+3 amendment/3 disabled/3 TODO（未改）；
  panel 279 行/10 节点+2 amendment/5 disabled/36 TODO。

## 哈希（SHA256，修正前→修正后）

| 文件 | 修正前 | 修正后 |
|---|---|---|
| `sm8735.dtsi` | `bb919a8a…1ce7` | `68dfb025…17b0` |
| `onyx-panel-touch-draft.dtsi` | `aeeeba10…d7e4b` | `d58290a9…370d` |
| `README.md` | `ebd32ae1…0d90f6` | `65cbe984…f302` |
| `ONYX_PANEL_TOUCH_DRAFT.md` | `87443524…2bf` | `438f9622…216` |
| `xiaomi-onyx.dts`（未改） | `6a13754e…d30b9` | 同左 |

全文哈希：sm8735 `68dfb0259512f73f88144857e2c0465b4bdafb3618f240749092ebb8f2cf17b0`；
panel `d58290a91dc5f812c7169ff69fcf7005b915fa46253044b1d05dcc567dab370d`；
README `65cbe984cb2e68b96c7d79cf5656812d539e6c536c6257efc88b65a74980f302`；
panel 说明 `438f9622276aa9c57fad29c4f274ef151d4eea6477b70017c6b8e07543f00216`。

## Unified diff

```diff
--- a/docs/kernel/mainline/sm8735.dtsi
+++ b/docs/kernel/mainline/sm8735.dtsi
@@ -18,8 +18,6 @@
  * Everything else: unknown until M0.
  */
 
-/dts-v1/;
-
 / {
 	compatible = "qcom,sm8735";	/* TODO: naming consensus */
 	#address-cells = <2>;
--- a/docs/kernel/mainline/onyx-panel-touch-draft.dtsi
+++ b/docs/kernel/mainline/onyx-panel-touch-draft.dtsi
@@ -12,8 +12,10 @@
  * equivalence unproven) and NOT Linux functional validation (zero).
  *
  * Hard rules for this draft:
- *  - Every node is status = "disabled". Nothing here may be enabled
- *    until its driver, binding and parameters pass the M-stage
+ *  - Every device node is status = "disabled" (5 explicit;
+ *    structural nodes and amendments carry no status). Nothing
+ *    here may be enabled until its driver, binding and
+ *    parameters pass the M-stage
  *    gates (see ../MAINLINE_PATCH_SERIES_DETAIL.md P11/P12).
  *  - This file is NOT included by xiaomi-onyx.dts yet, on purpose:
  *    the DSI host / DPU nodes (P10) and the panel/touch bindings do
@@ -29,7 +31,9 @@
  *    the sample dtbo); both suppliers are TDDI.
  *  - Dual suppliers must be runtime-selected (lcd_id strap
  *    GPIO27/46 and/or panel-id read), never hard-coded, and never
- *    both enabled. Which supplier the user's unit has is unknown.
+ *    both enabled. The user's unit is confirmed 42-supplier
+ *    (mdss_dsi_o10u_42_02_0a_dsc_vid, 2026-12-24 device
+ *    collection), but that must not be hard-coded for all units.
  *  - No values from yupei/sheng/sm8750 or from the nt37801/sharp/
  *    sim reference panels present in the same dtbo were used.
  */
@@ -204,7 +208,8 @@
 /* pull-down. IRQ GPIO78 (vendor flag 0x2008, not translated; note     */
 /* secondary TE also GPIO78 but secondary display is disabled).        */
 /* lcd_id strap: GPIO27 + GPIO46 identify panel/touch supplier;        */
-/* user's unit combination unknown, needs read-only collection.        */
+/* user's unit panel is 42-supplier (see header), but the touch        */
+/* tm/csot mapping is still unknown.                                   */
 /* MP criteria (PID 5998/5999 variants) confirm mutual-capacitance     */
 /* matrix 18x39 = 702, SelfTX 18, SelfRX 39. MP limits are factory     */
 /* test criteria, NOT THP decoding thresholds; coordinate range,       */
--- a/docs/kernel/mainline/README.md
+++ b/docs/kernel/mainline/README.md
@@ -1,7 +1,8 @@
 # SM8735 主线骨架 DTS 草案（理论/未验证）
 
-- `sm8735.dtsi`：SoC 骨架，16 个节点全 `status = "disabled"`，27 处 TODO 占位。
+- `sm8735.dtsi`：SoC 骨架，22 个节点（含 7 个结构节点），15 个设备节点显式 `status = "disabled"`（结构节点无 status），27 处 TODO 占位。
 - `xiaomi-onyx.dts`：板级骨架，面板/触摸/音频/电池节点故意缺席，等 M0 资产。
+- `onyx-panel-touch-draft.dtsi`：面板/触摸草案（说明见 `ONYX_PANEL_TOUCH_DRAFT.md`），10 个节点 + 2 处 amendment，5 处显式 `status = "disabled"`，36 处 TODO，未被板级文件 include。
 - 状态：未编译（本机无 dtc，未对主线树构建）、未启动、零功能验证。括号平衡与 disabled/TODO 计数已做静态文本核对（2026-12-24）。
 - 使用方式：M1 时逐项以 M0 资产替换占位、逐节点启用并过门禁；compatible 命名先经 linux-arm-msm 共识（见 `../MAINLINE_PATCH_SERIES_DETAIL.md` S-A）。
 - 禁止：照抄 yupei/sheng/sm8750 数值、把草案当可启动 DTB、未经真机验证声称主线支持。
--- a/docs/kernel/mainline/ONYX_PANEL_TOUCH_DRAFT.md
+++ b/docs/kernel/mainline/ONYX_PANEL_TOUCH_DRAFT.md
@@ -2,7 +2,7 @@
 
 - 产物：`onyx-panel-touch-draft.dtsi`（同目录）。主机侧草案，未碰设备、未改共享看板、未改 `sm8735.dtsi` / `xiaomi-onyx.dts` / 本目录 README。
 - 状态：**未编译、未启动、零功能验证**。本机无 dtc，且草案故意引用尚不存在的 `&dsi0` 占位 label（P10 DPU/DSI 主机节点未落地），`xiaomi-onyx.dts` 也**未** include 本文件——现在接进去只会制造假完整。
-- 全部节点 `status = "disabled"`；compatible 均为 PROPOSAL（`xiaomi,o10u-42-02-0a`、`xiaomi,o10u-36-02-0b`、`novatek,nt38771`、`qcom,sm8735-geni-spi`），须 DDIC 定版 + linux-arm-msm/dri-devel 命名共识后才能提交，禁止回退 `panel-simple`（DSC + 厂商初始化序列无法表达）。
+- 5 处显式 `status = "disabled"`（vddldo 稳压器、双 panel、touch SPI、touchscreen；根/display-timings/timing 结构节点与 `&dsi0`/`&qupv3` amendment 无 status）；compatible 均为 PROPOSAL（`xiaomi,o10u-42-02-0a`、`xiaomi,o10u-36-02-0b`、`novatek,nt38771`、`qcom,sm8735-geni-spi`），须 DDIC 定版 + linux-arm-msm/dri-devel 命名共识后才能提交，禁止回退 `panel-simple`（DSC + 厂商初始化序列无法表达）。
 
 ## 参数来源与翻译纪律
 
@@ -10,12 +10,12 @@
 
 - **已翻译为 mainline 风格属性**：1280×2772 单 timing @120（H 42/32/16、V 56/18/2）、物理尺寸（72.7×157.5 mm 取整 73×158，精度 TODO）、reset GPIO14、vddldo GPIO184 固定稳压器 1.2 V、触摸 SPI SE 0xa90000 + `spi-max-frequency = <19200000>`。
 - **只进注释、未发明属性**：DSC（slice 640×12、2 slice/pkt、8 bpp、10 bpc 等，待驱动 `drm_dsc_config`）、DFPS 120/90/60/30 VFP 变帧、DCS 背光（max 16383/min 15/init 1228，禁止加 pwm-backlight）、三轨电源时序（vddio 1.8/vddldo 1.2/vci 3.0 V 及延时，PMIC 轨节点不存在故无 supply phandle）、TE GPIO77/ESD GPIO47/触摸 IRQ GPIO78（厂商 flag 编码未翻译）、lcd_id strap GPIO27/46、CS setup/hold 300 ns、引脚复用与 sleep 态。
-- **推导值已标注**：`clock-frequency = <468249600>` 由 total 1370×2848×120 推导，非实测 pclk；厂商 DSI clockrate 1,110,990,000 是 DSI 时钟口径，明确禁止当像素时钟。
+- **推导值已标注**：`clock-frequency = <468211200>` 由 total 1370×2848×120 推导，非实测 pclk；厂商 DSI clockrate 1,110,990,000 是 DSI 时钟口径，明确禁止当像素时钟。
 - **故意不写**：触摸 `touchscreen-size-x/y`（18×39 是互容矩阵、MP 限值非 THP 阈值，坐标范围未测，1280×2772 是面板尺寸不能冒充）；DCS 命令流字节（只记长度+哈希，见源文档）；splash/rdump reserved-memory（0xfc800000 重叠口径未核）；`st_fts@49` 与 `xiaomi_touch` 节点（启用状态/主线绑定均未知，不得与 NT38771 混同）。
 
 ## 双供处理
 
-两供时序/DSC/电源/GPIO/背光完全一致，差异仅初始化/校准命令（on-command 4316 B vs 1250 B，off-command 49 B 逐字节相同）。草案两节点并列且全 disabled，运行时按 lcd_id strap 和/或 panel-id 选择、永不同时启用；本机是哪一供仍未知，须只读采集。选错供的后果是初始化序列错误而非时序错误，未来驱动可共用 mode 表、on-command 按供选择。
+两供时序/DSC/电源/GPIO/背光完全一致，差异仅初始化/校准命令（on-command 4316 B vs 1250 B，off-command 49 B 逐字节相同）。草案两节点并列且全 disabled，运行时按 lcd_id strap 和/或 panel-id 选择、永不同时启用。本机已由 2026-12-24 设备采集闭合为 42 供（`mdss_dsi_o10u_42_02_0a_dsc_vid`），但全型号仍须运行时选供、不得把 42 写死；touch 的 tm/csot 映射仍未知。选错供的后果是初始化序列错误而非时序错误，未来驱动可共用 mode 表、on-command 按供选择。
 
 ## 启用前门禁（TODO 汇总）
 
```
