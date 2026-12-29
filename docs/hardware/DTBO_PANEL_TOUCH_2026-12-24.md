# ONYX dtbo 离线解析：面板 / 触摸参数（2026-12-24）

- 范围：主机侧只读。未碰设备、未刷写、未运行包内脚本、未碰 `research/ack-kmi` 与固件构建线；`dtbo.img` 仅从已核验 Fastboot 包选择性解出到临时目录解析，不打包、不分发专有二进制，DCS 命令流只记长度与 SHA256、不转录字节。
- 来源包：`onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz`（溯源见 `firmware/PROVENANCE.md`，六步核验已完成）。
- 证据等级：`已验证（本项目，离线样本）`——参数为同版本官方样本 dtbo 的实测解析；与本机逐字节等同未证（U1 残余），Linux 功能验证仍为零，不得据此声称面板/触摸在 onyx Linux 上可用。
- 可复现：`scripts/parse-dtbo-panel-touch.py <dtbo.img>`（标准库自写 FDT 解析，本机无 dtc），SHA256 `b2e798670e3c5853bc6b8fa54404b9063d8f3871dce34ac5a7a7de5c5e43a4e6`，实跑输出 2 个 o10u 面板 + 触摸摘要与下文一致。

## 1. dtbo 结构

| 项 | 值 |
|---|---|
| `dtbo.img` | 18,874,368 B（18 MiB 分区尺寸），SHA256 `d46764e47e28fc0ab3b63879abaae93979a741fa4ef2e0164d868968dc3a952b` |
| DTBO 表 | magic `0xd7b7ab1e`，total 440,140，header 32，entry 32，**entry_count 1**，page 4096，version 0 |
| 唯一 overlay | offset 64，size 440,076，id/rev/custom 全 0，SHA256 `fd7c8a4c61a07dd101d5a1d8ddd00290f0c03867bf51c0b9304d49344cf1d70b`，1682 节点，142 个 fragment |
| 根节点 | model `Qualcomm Technologies, Inc. Onyx based on SM8735`，compatible `qcom,tuna-mtp/tuna/tunap-mtp/tunap/mtp`，msm-id `<681 0x10000 655 0x10000>`，board-id `<8 0>`，`xiaomi,miboard-id <7 0>`，pmic-id 含 87/76 |
| 尾部 | overlay 后为填充 + AVB 结构（442,368 处 `AVB0`，文件末 `AVBf` footer）；逐分区 AVB verify 未做（与 PROVENANCE 上限一致） |

基底 DTB 对照（`vendor_boot.img` 内 dtb 区，966,790 B）：实为**两份拼接** FDT（483,475 + 483,315 B），model 分别 `Tuna SoC`（msm-id 655）与 `Tuna 7 SoC`（msm-id 681），与 dtbo 的双 msm-id 对应；基底内**无 panel/novatek/touch 节点**，面板与触摸全部由 dtbo overlay 注入（fragment target 经 `__fixups__` 解析：面板→`mdss_mdp`，触摸→`qupv3_se4_spi`，GPIO→`tlmm`）。

dtbo 内另含大量 Qualcomm 参考面板节点（nt37801/sharp/sim/vtdr6130 等 fragment@69–107），**不是 onyx 面板**，不得引用其参数。真面板只有 fragment@113/114 两节点；`qcom,dsi-display-primary` 的 `qcom,dsi-default-panel` phandle 指向 nt37801 参考面板（phandle 350），说明默认面板选择不在 dtbo 内定版——实际选择应由 ABL/驱动按 panel-id 与 lcd_id strap 决定（机制仍 `未知`，见 §4）。

## 2. 面板：双供 o10u，参数实测

两节点：`qcom,mdss_dsi_o10u_42_02_0a_dsc_vid`（fragment@113）与 `qcom,mdss_dsi_o10u_36_02_0b_dsc_vid`（fragment@114），name 均为 `xiaomi o10u … video mode dsc dsi panel`，`mi,panel-id` 首 cell `0x4f313055`（ASCII `O10U`），次 cell 分别 `0x42020a` / `0x36020b`。`<panel-cell-id>` 字符串在 dtbo 中**不存在**，DDIC 型号仍 `未知`；两节点均有 `mi,is-tddi-flag`（TDDI 形态，与 NT38771 触摸同模组一致）。

### 2.1 两供共同参数（逐项相同）

| 参数 | 值 |
|---|---|
| 模式 | `dsi_video_mode`（dtbo 内**无 o10u cmd 模式变体**；此前「dtbo 声明 cmd_mode」口径不成立，至少本样本如此），burst_mode，lane_map_0123，四 lane 全使能，rgb_swap_rgb，bpp 30（10 bpc） |
| 分辨率 / 刷新 | 1280×2772，timing 仅 1 组 @120 Hz；DFPS 列表 `<120 90 60 30>`，`dfps_immediate_porch_mode_vfp`（动态帧率靠改 VFP） |
| 时序 | HFP 42 / HBP 32 / HSW 16（H total 1370）；VFP 56 / VBP 18 / VSW 2（V total 2848）；`qcom,mdss-dsi-panel-clockrate` 1,110,990,000（DSI 时钟口径，原样记录，不反推 pclk；按 total 计算的像素率 1370×2848×120 = 468.2 Mpx/s） |
| DSC | compression-mode `dsc`，version cell 18，slice 640×12，slice-per-pkt 2（即横向 2 slice 拼 1280），bit-per-pixel 8，bit-per-component 10，block-prediction 使能，scr-version 0 |
| 物理尺寸 | 727×1575（0.1 mm）= 72.7×157.5 mm，对角约 173.5 mm ≈ 6.83″，物理约 447 ppi（交接包 520 为 Android densityDpi 口径，非物理 ppi） |
| 背光 | `bl_ctrl_dcs`（DCS 亮度，非 PWM/WLED），max 16383（14 bit），min 15，init 1228，fac max 10926，`bl-update-flag=delay_until_first_frame`，inverted-dbv 使能，bl-dsc-cmd-state `dsi_hs_mode` |
| HDR / 亮度 | hdr-enabled，primaries `<14500 15500 32000 17000 15500 30000 8000 3000>`（原样），peak-brightness cell 32,000,000（单位口径未核，不换算 nit），blackness 3230，local-HBM 使能，doze LBM DBV 56 / HBM DBV 808 |
| GPIO | reset = tlmm GPIO14（pinctrl active drive 8 / suspend pull-down output-low）；ESD err irq = GPIO47 flag `0x2004`；TE = GPIO77（`mdp_vsync_p`，primary `qcom,platform-te-gpio`）；reset-sequence `<0 11 1 6 0 5 1 11>`（电平/ms 交替口径） |
| 电源 | `dsi_panel_pwr_supply_O10U` 三轨：vddio 1.8 V（post-on 2 ms）、vddldo 1.2 V（post-on 3 / pre-off 1 / post-off 2 ms）、vci 3.0 V（post-on 1 / post-off 1 ms），enable-load 各 300 mA；`display_panel_vddldo` 为 GPIO184 固定稳压器 1.2 V、boot-on、active-high。primary display 另有 vdd/vci/vddio supply fixup 到 PMIC 轨 L3D/L19B/L8B |
| 其他 | ULPS 使能，lp11-init，tx-eot-append，clk-strength 255，dma-trigger `trigger_sw`，mdp-trigger `none`，underflow-color 255，cell-id/build-id/wp/flatmode 读命令均为 LP 模式 DCS 读（寄存器地址在命令字节内，不转录） |

### 2.2 两供差异（仅以下项不同）

| 项 | 42_02_0a | 36_02_0b |
|---|---|---|
| on-command（LP） | **4316 B**，SHA256 `bdc2d4fa…ece4` | **1250 B**，SHA256 `0f273c25…db00` |
| off-command（HS） | 49 B，SHA256 `2fa8de92…63` | 同左（逐字节相同） |
| cell-id 读长 | 13 | 14 |
| wp 读长 / 读命令尾字节 | 8 / `0x1a3`，有 pre-tx 命令 | 3 / `0x1a1`，无 pre-tx |
| timing 属性数 | 92（含温度补偿 CSC 9 组命令、60 Hz gamma 长命令 32 B） | 74（无温度补偿组，60 Hz gamma 为 9 B 短命令） |
| HBM/doze 命令 | 数值不同（同长度同结构） | 数值不同 |

结论：时序/DSC/电源/GPIO/背光两供完全一致，差异只在 DDIC 初始化与校准命令——**选错供的后果是初始化序列错误，而非时序错误**；主线 panel 驱动可共用 mode 表，on-command 必须按供选择。

## 3. 触摸：NT38771（fragment@42 + @117）

| 参数 | 值 |
|---|---|
| 节点 | `novatek@0`，compatible `novatek,NVT-ts-spi`，reg 0，status ok，target `qupv3_se4_spi`（与交接包 `spi@a90000` 一致） |
| SPI | max 19,200,000 Hz（与 hakios 第三方记录一致，现为样本实证），cs setup/hold 各 300 ns |
| 引脚 | MISO gpio16 / MOSI gpio17 / CLK gpio18 / CS gpio19，function `qup1_se4_l0..l3`，drive-strength 6；sleep 态 gpio16/17 output-low、gpio18/19 pull-down |
| 中断 | irq-gpio = tlmm **GPIO78** flag `0x2008`（注意 secondary TE 亦为 gpio78，但 secondary display disabled） |
| 双供识别 | `novatek,lcd_id-gpio1` = GPIO27，`lcd_id-gpio2` = GPIO46——面板/触摸双供的硬件 strap 识别引脚在此，本机组合仍须只读采集电平确认 |
| panel 引用 | fragment@117 给 `novatek@0` 注入 `panel = <360 361 350>`（两 o10u 面板 + nt37801 参考），触摸驱动与面板节点的耦合在 DT 层实证 |
| xiaomi_touch | fragment@39 在 soc 下注入 `xiaomi_touch`（compatible `xiaomi-touch`，status ok） |
| MP criteria | `novatek-mp-criteria-5998@0` 与 `-5999@0` 两套（PID 5998/5999 双变体）：互容矩阵 **702 = 18×39**，SelfTX 18，SelfRX 39——**18×39 几何由 dtbo 本身证实**，不再只是 hakios 线索。量产测试限值示例：FW rawdata 上限约 2867（0xb33）、下限约 1229（0x4cd），diff ±75；此为 MP 判据，**不是 THP 解码阈值**，解码标定仍须帧录制 |
| 旁置节点 | fragment@14 另有 `st_fts@49`（ST 触摸，I2C 0x49，irq GPIO176，reset GPIO189，`qcom,touch-active=st,fts`，trusted-touch VM 配置，io-base 0xa90000 与 Novatek SPI 同址）——疑安全触摸/备选形态，实际是否启用 `未知`，不得与 NT38771 混同 |

## 4. 保留区与未关闭项

- splash：fragment@111 `cont_splash_region` reg `0xfc800000` size `0x2b00000`（43 MiB）；fragment@110 `disp_rdump_region` 同基址 `0xfc800000` size 8 MiB（重叠，口径待核）。ramoops 保留区不在本 dtbo 面板/触摸 fragment 内，未在本批确认。
- 本机是哪一供（42 vs 36、tm vs csot 对应关系）：dtbo 只给 strap 引脚（GPIO27/46）与 panel-id 读命令，本机身份仍 `未知`，须只读采集。
- DDIC 型号：仍 `未知`（无 AU655 字符串、无 DDIC 名）；on-command 只能原样搬运、按供选择。
- 默认面板选择机制：default-panel 指向参考面板，ABL 如何选 o10u 节点 `未知`，探针观测项。
- 命令流语义、HBM/doze/gamma 校准值：只记哈希，语义未逆向；厂商路线下由原厂 DT + `msm_drm` 封装，不需逐项重建。
- 本批关闭 `PANEL_TOUCH_DEEPDIVE.md` §1.3 的时序/DSC/电源/GPIO/背光/双供节点缺口与 §5 第 1 项（离线解包）；§5 第 2–6 项（本机双供、DDIC、THP 接口/ini、hakios 复核、GOP 交接）仍开放，其中 18×39 与 19.2 MHz 已由样本证实、其余 hakios 参数仍待复核。
