# ONYX 本机面板身份核对：o10u_42_02_0a（2026-12-24）

- 范围：主机侧只读核对。未碰设备、未刷写、未改共享看板/历史文档；输入为用户上传的只读采集包与既有 dtbo 离线解析。
- 采集包：`workspace/user/files/onyx-muse-collection-20261224.zip`，SHA256 `33b999da3f7cddfeb0ed10bc5579e0f1739db50062074085d2e013e839dd8015`；包内 `evidence/SHA256SUMS` 在 `evidence/` 目录下复算 **13/13 OK**。采集时间 2026-12-24 11:39（Asia/Shanghai），当前槽 `_a`，构建 `OS3.0.303.0.WOLCNXM`，与 dtbo 样本包同版本（样本溯源见 [DTBO_PANEL_TOUCH_2026-12-24.md](DTBO_PANEL_TOUCH_2026-12-24.md)）。
- 证据等级：面板节点身份为`已验证（本项目，本机只读采集 + 离线样本对照）`；供应商公司名（tm/csot）、strap 电平映射、DDIC 型号仍为`未知`。Linux 面板/触摸功能验证仍为零，L0 冻结（触摸 OUT）与探针 NO-GO 不变。

## 1. 结论先行

**本机面板是双供中的 `o10u_42_02_0a` 一供，不是 `o10u_36_02_0b`。** 三条独立字段互相佐证（§2），不是单字段推断。

由此关闭/收窄的旧未知：

- 既有文档中「本机是哪一供（42 vs 36）未知、须只读采集」就**面板节点身份**而言已关闭；主线草案中本机对应节点为 `panel_o10u_42`（见 [ONYX_PANEL_TOUCH_DRAFT.md](../kernel/mainline/ONYX_PANEL_TOUCH_DRAFT.md)），36 节点保留给其它个体/换屏情形，不得删除双供支持、也不得把 42 写死为全机型事实。
- 本机相关的 on-command 是 42 供的 **4316 B** 变体（SHA256 前缀 `bdc2d4fa…ece4`，只记长度/哈希、不转录字节）；36 供的 1250 B 变体与本机无关。时序/DSC/电源/GPIO/背光两供逐项相同，G1 排查口径不变：选错供是初始化序列错误、不是时序错误（见 [DESKTOP_UPDATE_2026-12-24.md](../nixos/DESKTOP_UPDATE_2026-12-24.md)）。
- 校准/回放的身份绑定可填实面板侧：`panel_supplier=o10u_42_02_0a`、`panel_id=1`、`panel_build_id=PC0`、`cell_id=<panel-cell-id>`（见 [TOUCH_CALIBRATION_2026-12-24.md](../nixos/TOUCH_CALIBRATION_2026-12-24.md)、[FRAME_REPLAY_2026-12-24.md](../nixos/FRAME_REPLAY_2026-12-24.md)）；触摸固件（tm/csot）与 strap 电平仍填 `null`，不得用面板身份反推（§3、§4）。

仍未关闭：42 供对应天马（tm）还是华星（csot）、触摸固件选哪份、strap 电平组合、DDIC 型号、ABL/驱动选供机制。采集包自身亦明示「双供 A/B 的供应商名称未在只读 sysfs/FDT 中直接标注……不把 `PC0` 推断为具体供应商」，本文沿用该纪律。

## 2. 三重佐证：采集字段 × dtbo 双供差异

dtbo 两节点为 `qcom,mdss_dsi_o10u_42_02_0a_dsc_vid`（fragment@113）与 `qcom,mdss_dsi_o10u_36_02_0b_dsc_vid`（fragment@114），差异仅 DDIC 初始化/校准命令及 cell-id/wp 读长等（详见 [DTBO_PANEL_TOUCH_2026-12-24.md](DTBO_PANEL_TOUCH_2026-12-24.md) §2.2）。采集字段逐项对照：

| # | 采集字段（`evidence/battery_panel.txt`） | 42_02_0a（dtbo） | 36_02_0b（dtbo） | 判定 |
|---|---|---|---|---|
| 1 | `panel_info=panel_name=mdss_dsi_o10u_42_02_0a_dsc_vid` | compatible `qcom,mdss_dsi_o10u_42_02_0a_dsc_vid`，仅差 `qcom,` 前缀 | `…_36_02_0b_…` | **直指 42** |
| 2 | `cell_id=<panel-cell-id>`，长 **13** 字符 | cell-id 读长 **13** | cell-id 读长 **14** | 与 42 一致 |
| 3 | `wp_info=025f030003030105`，16 位十六进制 = **8 B** | wp 读长 **8**（有 pre-tx 命令） | wp 读长 **3**（无 pre-tx） | 与 42 一致 |

说明与上限：

- 第 1 项是驱动已选定并上报的面板名，本身即本机身份的直接证据；第 2、3 项是长度层面的独立旁证——采集值的长度恰与 42 节点的 DCS 读长相等、与 36 节点不等。长度相等不单独证明读命令语义（编码/截断方式未逆向），但三项同向且无一冲突，误判空间已可忽略。
- `<panel-cell-id>` 字符串在 dtbo 中不存在（既有实测），它来自 DDIC cell-id 读回而非 DT 静态字符串；不得凭 `AU` 前缀认定供应商（见 [PANEL_TOUCH_DEEPDIVE.md](PANEL_TOUCH_DEEPDIVE.md) §1 关于 AU655 前缀的纪律），DDIC 型号仍`未知`。
- 其余采集字段原样登记、不解码语义：`panel_id=1`、`panel_build_id=PC0`、`panel_type=0`、`vendor.panel.vendor=23`、`vendor.panel.display=12`。dtbo 内无这组数值到 42/36 或 tm/csot 的映射表；尤其 `panel_id=1` 不得解读为 strap 位掩码或「1 号供」的序号证据，`23`/`12`/`PC0` 不得猜测为供应商编码。它们只作本机身份指纹的组成部分，换屏/换机后须重采比对。

## 3. touch strap 映射：引脚已证，电平与固件选择未证

| 项 | 采集包 | dtbo | 判定 |
|---|---|---|---|
| `lcd_id-gpio1` | phandle `0x37` → `/soc/pinctrl@f000000`，pin **27**，flags `0` | `novatek,lcd_id-gpio1` = tlmm **GPIO27** | 一致 |
| `lcd_id-gpio2` | phandle `0x37` → `/soc/pinctrl@f000000`，pin **46**，flags `0` | `novatek,lcd_id-gpio2` = tlmm **GPIO46** | 一致 |

- 采集包给出的是**运行时 FDT 中的属性值**（引脚号），与 dtbo overlay 注入的触摸节点属性逐字对应，证明本机运行时 DT 确实带 NT38771 节点的双供识别引脚定义；触摸节点 `panel = <360 361 350>` 的面板耦合见 dtbo 文档 §3。
- **flags `0` 是 DT GPIO specifier 标志，不是引脚电平。** 采集包内无 GPIO27/46 的电平读数（无 gpio sysfs/debugfs/pinctrl 状态快照），因此 strap 电平组合（00/01/10/11 哪组对应 42 供）仍`未知`，映射表不得凭 `panel_id=1` 或面板身份反填。
- 同理，触摸固件/配置选择（`novatek_nt38771_o10u_fw_tm.bin` vs `_csot.bin`、`o10u_nova_tm_thp_config.ini` vs `_csot_`，清单见 [FIRMWARE_CLOSURE_2026-12-24.md](FIRMWARE_CLOSURE_2026-12-24.md)）在采集包中无任何字段（无固件名/版本节点），42 供 ↔ tm/csot 的对应关系仍为`理论兼容`推断、未证。G3 前禁止以试错加载固件代替识别（既有纪律不变）。
- 后续只读采集若获授权，销账项为：GPIO27/46 电平（只读）、触摸固件名/版本只读节点、驱动选供日志行（脱敏后）。本文不执行、不预设命令。

## 4. 附带核对：刷新计数与 dtbo 哈希口径

- `evidence/panel_disp_count.txt`：`panel_id=1` 与 §2 一致；帧计数 120 Hz 约 274.0 万（约 74%）、60 Hz 约 92.7 万（约 25%）、90 Hz 约 1.49 万、30 Hz 为 0，与 dtbo DFPS 列表 `<120 90 60 30>` 的档位集合基本对应，Android 侧实际以 120/60 为主。`fps144_times=2159`（约 0.06%）在 dtbo 无 144 档对应，口径`未知`（计数桶/插帧统计均有可能），**不得据此宣称面板支持 144 Hz 模式**，mode 表仍按 dtbo 单 timing 1280×2772@120 + DFPS 定版。
- 同文件 `esd_times/te_lost_times/underrun_times/overflow_times` 均为 0：仅为采集时点 Android 侧计数快照，不构成 Linux KMS/DSI 可用证据。
- `evidence/boot_chain_hashes.txt` 中 `dtbo_a` 整分区 SHA256 为 `f95ac015…77668`；本机 dtbo 分区 24 MiB（`partition_table.tsv`：25165824 B），而样本 `dtbo.img` 文件为 18 MiB（18,874,368 B，SHA256 `d46764e4…952b`）。**整分区哈希与样本文件哈希不可直接比对**，数值不同不构成「本机 dtbo 与样本不同」的证据；U1（样本与本机逐字节等同）就 dtbo 而言仍未证，但同构建版本 + 面板名/strap 引脚运行时对照已使面板相关参数的适用性显著强于纯样本推断。逐分区 AVB verify 仍未做。

## 5. 对既有口径的修正建议（集成线回填，本文不改历史文档）

1. 「本机双供身份未知」应拆分：**面板节点身份已定版为 `o10u_42_02_0a`**；未定的只是供应商公司名（tm/csot）、触摸固件选择与 strap 电平映射。涉及 PROJECT_STATUS/DRIVER_MATRIX/桌面与触摸文档的回填由集成线统一处理，避免并行冲突。
2. 身份绑定字段填值建议：`identity.panel_supplier="o10u_42_02_0a"`、`identity.panel_id=1`、`identity.cell_id="<panel-cell-id>"`；`identity.touch_firmware=null`、`identity.strap=null`（电平未采），与 FRAME_REPLAY 的 null 明示未绑定纪律一致。
3. 换屏、换机或面板相关维修后，本结论自动失效，须重采 `panel_name/cell_id/wp_info` 三字段复核；校准参数按 BA §7 失效条件处理。

## 6. 未关闭清单

- 42 供 ↔ tm/csot 公司名对应、触摸 fw/ini 选择逻辑与本机实际加载份；
- GPIO27/46 strap 电平组合及其到 42/36 的映射表；
- DDIC 型号（无 AU655 字符串、无 DDIC 名）、on-command 语义；
- ABL/驱动选供机制（dtbo `default-panel` 指向 nt37801 参考面板的既有疑点不变）；
- `panel_id/build_id/vendor/display/wp_info` 各字段的编码语义；
- dtbo 本机与样本逐字节等同（U1）、逐分区 AVB verify；
- Linux 侧 modeset/背光/触摸帧流全部零验证，G1/G3 门禁与探针 NO-GO 不变。
