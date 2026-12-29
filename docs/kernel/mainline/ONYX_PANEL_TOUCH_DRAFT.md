# ONYX 主线 DTS 面板/触摸节点草案说明（并行 AG，2026-12-24）

- 产物：`onyx-panel-touch-draft.dtsi`（同目录）。主机侧草案，未碰设备、未改共享看板、未改 `sm8735.dtsi` / `xiaomi-onyx.dts` / 本目录 README。
- 状态：**未编译、未启动、零功能验证**。本机无 dtc，且草案故意引用尚不存在的 `&dsi0` 占位 label（P10 DPU/DSI 主机节点未落地），`xiaomi-onyx.dts` 也**未** include 本文件——现在接进去只会制造假完整。
- 5 处显式 `status = "disabled"`（vddldo 稳压器、双 panel、touch SPI、touchscreen；根/display-timings/timing 结构节点与 `&dsi0`/`&qupv3` amendment 无 status）；compatible 均为 PROPOSAL（`xiaomi,o10u-42-02-0a`、`xiaomi,o10u-36-02-0b`、`novatek,nt38771`、`qcom,sm8735-geni-spi`），须 DDIC 定版 + linux-arm-msm/dri-devel 命名共识后才能提交，禁止回退 `panel-simple`（DSC + 厂商初始化序列无法表达）。

## 参数来源与翻译纪律

唯一数值来源：同版本官方样本 dtbo 离线解析 `../../hardware/DTBO_PANEL_TOUCH_2026-12-24.md`（离线样本实测，与本机逐字节等同未证 U1，Linux 功能验证为零）。未使用 yupei/sheng/sm8750 数值，未引用同 dtbo 内的 nt37801/sharp/sim 参考面板参数，未机械移植厂商 `qcom,mdss-*`/`novatek,*` 属性：

- **已翻译为 mainline 风格属性**：1280×2772 单 timing @120（H 42/32/16、V 56/18/2）、物理尺寸（72.7×157.5 mm 取整 73×158，精度 TODO）、reset GPIO14、vddldo GPIO184 固定稳压器 1.2 V、触摸 SPI SE 0xa90000 + `spi-max-frequency = <19200000>`。
- **只进注释、未发明属性**：DSC（slice 640×12、2 slice/pkt、8 bpp、10 bpc 等，待驱动 `drm_dsc_config`）、DFPS 120/90/60/30 VFP 变帧、DCS 背光（max 16383/min 15/init 1228，禁止加 pwm-backlight）、三轨电源时序（vddio 1.8/vddldo 1.2/vci 3.0 V 及延时，PMIC 轨节点不存在故无 supply phandle）、TE GPIO77/ESD GPIO47/触摸 IRQ GPIO78（厂商 flag 编码未翻译）、lcd_id strap GPIO27/46、CS setup/hold 300 ns、引脚复用与 sleep 态。
- **推导值已标注**：`clock-frequency = <468211200>` 由 total 1370×2848×120 推导，非实测 pclk；厂商 DSI clockrate 1,110,990,000 是 DSI 时钟口径，明确禁止当像素时钟。
- **故意不写**：触摸 `touchscreen-size-x/y`（18×39 是互容矩阵、MP 限值非 THP 阈值，坐标范围未测，1280×2772 是面板尺寸不能冒充）；DCS 命令流字节（只记长度+哈希，见源文档）；splash/rdump reserved-memory（0xfc800000 重叠口径未核）；`st_fts@49` 与 `xiaomi_touch` 节点（启用状态/主线绑定均未知，不得与 NT38771 混同）。

## 双供处理

两供时序/DSC/电源/GPIO/背光完全一致，差异仅初始化/校准命令（on-command 4316 B vs 1250 B，off-command 49 B 逐字节相同）。草案两节点并列且全 disabled，运行时按 lcd_id strap 和/或 panel-id 选择、永不同时启用。本机已由 2026-12-24 设备采集闭合为 42 供（`mdss_dsi_o10u_42_02_0a_dsc_vid`），但全型号仍须运行时选供、不得把 42 写死；touch 的 tm/csot 映射仍未知。选错供的后果是初始化序列错误而非时序错误，未来驱动可共用 mode 表、on-command 按供选择。

## 启用前门禁（TODO 汇总）

1. P10：DPU/DSI 主机节点、时钟、endpoint、data-lanes、TE/ESD 接线与信号极性（样本未给 hsync/vsync/de 极性，草案未猜）。
2. P11：DDIC 型号定版、compatible 共识、DSC/DFPS/背光/电源时序的驱动设计、ABL 默认面板选择机制（样本 default-panel 指向参考面板）探针观测。
3. P12：NT38771 驱动/binding 证据（禁止无寄存器证据声称 nt36xxx 兼容）、THP 帧格式与坐标标定、tm/csot 固件选择、IRQ 触发类型、strap 读取路径。
4. 通用：tlmm/GENI QUP/PMIC regulator 绑定落地后回填 pinctrl、GPIO 极性、supply phandle、SPI reg size/中断/时钟/DMA；M0 运行时 FDT 资产冻结后逐项复核本草案每个数值。

## 静态核对

见汇报：括号平衡、disabled 节点计数、TODO 计数、厂商命令字节零转录、无 include 接入。静态核对不证明可编译，更不证明可启动。
