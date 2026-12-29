# ONYX-LINUX 桌面 GNOME 前置更新（2026-12-24）：面板 DSC / 触摸 18×39 离线数据落点

- 范围：主机侧设计 only。未碰设备、未刷写、未改共享看板（`TASK_BOARD.md`/`PROJECT_STATUS.md` 等）、未改历史文档；本文为新增文件。
- 定位：[DESKTOP_PREREQUISITES.md](DESKTOP_PREREQUISITES.md) 的增量更新，不取代其结论。GNOME/Mutter 首试、KDE 后对照、门禁 G1 KMS → G2 GPU → G3 触摸 → G4 音频 → G5 电源 → G6 挂起（默认禁用）、L0 不含桌面，均不变。
- 新证据来源：[../hardware/DTBO_PANEL_TOUCH_2026-12-24.md](../hardware/DTBO_PANEL_TOUCH_2026-12-24.md)（同版本官方样本 `OS3.0.303.0.WOLCNXM` dtbo 离线解析，`已验证（本项目，离线样本）`）；[../hardware/PANEL_TOUCH_DEEPDIVE.md](../hardware/PANEL_TOUCH_DEEPDIVE.md)；[../../DRIVER_MATRIX.md](../../DRIVER_MATRIX.md) §7 L0 冻结。
- 证据边界：离线样本参数 ≠ 本机逐字节等同（U1 未证），≠ Linux 功能验证（仍为零）。本文所有「可定版」仅指设计参数可冻结，G1–G3 PASS 仍须实机逐项实测；不得据本文声称 GNOME 已在 onyx 可用。

## 0. 一句话结论

dtbo 数据把 G1/G3 从「参数未知」推进到「参数已知、行为未测」：面板是双供同参数的 video-mode DSC（无 cmd 变体）、触摸几何 18×39 已由样本证实。GNOME 首试的配置面（mode、缩放、背光曲线、libinput 映射）现在可以预先写死草案；但 overlay 合并、本机双供身份、modeset/GBM/THP 帧流三项行为仍是硬门，桌面投入顺序不变——L0 全过后才进 G1，G3 未过不宣称可用桌面。

## 1. 本次关闭 / 修正的旧未知

| 旧未知（DESKTOP_PREREQUISITES §2/§8） | 新状态 | 对 GNOME 的影响 |
|---|---|---|
| cmd/video 模式口径冲突 | 关闭（样本口径）：两供均为 `dsi_video_mode` + DSC，dtbo 内无 o10u cmd 变体 | Mutter 走标准 KMS atomic modeset + DPMS 路径即可设计；无需为 cmd-mode 的 TE 驱动刷新/自刷新做合成器侧适配预案。DPMS off→on 仍须实测（G1 判据④不变） |
| 双供节点/时序未知 | 部分关闭：`o10u_42_02_0a` / `o10u_36_02_0b` 时序、DSC、电源、GPIO、背光逐项相同，差异仅 DDIC 初始化/校准命令（on-command 4316 B vs 1250 B，off-command 逐字节相同） | mode 表与 Mutter 配置单份即可，不按供分叉；选错供是初始化序列错误（可能黑屏/花屏），不是时序错误——G1 排查时先查供身份、不要先调时序 |
| 背光接口类型/级数未知 | 关闭（样本口径）：DCS 背光（非 PWM/WLED），max 16383（14 bit）、min 15、init 1228、fac max 10926，`delay_until_first_frame`，inverted-dbv 使能 | gsd 亮度滑杆映射可预设计（见 §3.3）；「背光可调」判据细化为 DCS 写入实测 + 最低亮度可用性 |
| 物理尺寸口径冲突（520 dpi vs 约 447 ppi） | 关闭：72.7×157.5 mm，约 447 ppi；520 为 Android densityDpi | 缩放定版的算术输入确定（§3.2）；合成器实际拿到的 mm 尺寸仍取决于 `msm_drm` 上报，G1 时核对 |
| 触摸几何仅 hakios 线索（18×39） | 关闭（样本口径）：MP criteria 两套（PID 5998/5999）均 702 = 18×39，SelfTX 18 / SelfRX 39 | THP 解码器几何可冻结为 18×39 设计值（§4）；MP 限值不是解码阈值，基线/阈值/轴向仍须帧录制标定 |
| SPI 上限仅第三方记录 | 关闭（样本口径）：19.2 MHz，CS setup/hold 300 ns，irq GPIO78，引脚 gpio16–19 | 解码守护进程的帧率预算有上限输入；实际帧率/序号连续性仍为 G3 实测项 |
| 双供识别引脚未知 | 部分关闭：`lcd_id` strap = GPIO27/46，panel-id 读命令在 DT 内 | 本机是哪一供仍未知，须只读采集 strap 电平（设备侧事项，本文不执行）；G1 前置清单新增此项 |
| DDIC 型号 | 仍未知：dtbo 无 `<panel-cell-id>` 字符串，两供均 TDDI | 主线 panel 驱动仍无从选型；厂商路线下 on-command 原样搬运、按供选择，不需 DDIC 语义 |

## 2. 新增硬前置：dtbo overlay 合并完整性（G1 之前）

dtbo 解析的结构发现直接改变 G1 前提：基底 DTB（vendor_boot 内 Tuna/Tuna7 两份拼接）**无 panel/novatek/touch 节点**，面板、触摸、`xiaomi_touch`、音频/充电板级节点全部由 dtbo overlay 注入；且 `qcom,dsi-default-panel` 指向 nt37801 参考面板而非 o10u，默认面板选择机制（ABL/驱动按 panel-id 与 strap 决定）仍未知。

对桌面链的含义：

1. **UEFI DT 透传必须证明 overlay 已合并**，否则 `msm_drm` 无面板节点、触摸无节点，G1/G3 在 probe 阶段即失败，且失败形态（无 connector / 无 input 设备）容易误诊为驱动问题。探针观测项应包含：运行时 FDT 中 o10u 面板节点、`novatek@0`、`xiaomi_touch` 是否存在，default-panel 指向何处。
2. 参考面板节点（nt37801/sharp/sim 等）不得进入 GNOME/mode 设计引用；mode 清单只认 o10u 两节点。
3. `st_fts@49` 安全触摸旁置节点启用状态未知，libinput 设备清单验收时须区分它与 NT38771 uinput 设备，不得混同计数。

此项不新增门禁编号，归入 G1 前置核查（与 DESKTOP_PREREQUISITES §4 前置段并列）；未证合并完整前，G1 失败不得归因于 Mutter/GBM。

## 3. G1/G2 设计冻结项（面板 DSC 数据落点）

### 3.1 Mode 与刷新率

- 唯一 timing：1280×2772 @120 Hz，H 42/32/16（total 1370），V 56/18/2（total 2848），像素率约 468.2 Mpx/s（算术），DSI clockrate 1,110,990,000（原样记录，不反推 pclk）。
- DFPS 列表 `<120 90 60 30>` 经 VFP 动态调整（`dfps_immediate_porch_mode_vfp`）：这是驱动层动态帧率，**不等于** KMS 暴露 4 个 mode。Mutter 侧预期只看到单 mode @120；GNOME 设置中的刷新率选项、VRR 行为不得预设。G1 判据⑥（mode 清单落盘）须记录：connector 暴露的 mode 数、实际刷新率、DFPS 是否在 Linux 厂商栈下生效（未知）。
- 首试策略不变：单 mode 跑通即可 PASS；120 Hz 全屏合成带宽与发热在 G2 判据④记录，若 llvmpipe 降级则 120 Hz 软件合成不可持续，应降为诊断模式并明示，不以帧率数字与 yupei 对照。
- DSC：slice 640×12、2 slice/pkt 横向拼 1280、8 bpp、10 bpc、block-prediction 使能。DSC 在 DSI 链路层压缩，**不改变** KMS framebuffer 格式；Mutter/GBM 侧仍按未压缩 buffer 分配（1280×2772×4 B ≈ 13.5 MiB/帧）。DSC 配置错误的表现是花屏/错位而非 modeset 失败，G1 像素校验（判据②）须含全屏纯色 + 细线/文字图样，以暴露 slice 拼接错误。

### 3.2 缩放（物理尺寸已定版）

72.7×157.5 mm、约 447 ppi 下（算术，`估算`）：

| Mutter 缩放 | 逻辑分辨率 | 说明 |
|---|---|---|
| 2（整数） | 640×1386 | 首试推荐：整数缩放、无分数缩放变量，竖屏窄幅下 shell 元素偏大但可验收 |
| 2.5（分数） | 512×1109 | G3 通过后调优候选；Mutter 分数缩放成熟度随版本变化，不作首试变量 |
| 3（整数） | 427×924 | 逻辑宽度过窄，桌面应用可用性差，仅作对照 |

- 首试冻结整数缩放 2；目标缩放值仍为 G3 后用户决策项（DESKTOP_PREREQUISITES §8.9 不变）。
- G1 时核对 `msm_drm` 上报的 mm 尺寸是否与 72.7×157.5 一致；若上报为 0 或错误值，Mutter 自动缩放选择会偏离，须以显式 monitors.xml 配置覆盖并记录，不得靠自动选择碰运气。

### 3.3 背光与亮度

- DCS 背光 14 bit（0–16383，min 15，init 1228 ≈ 7.5%，fac max 10926 ≈ 66.7%）：gsd 滑杆（0–100%）到 DBV 的映射须用对数/感知曲线而非线性，否则低亮度段不可调。设计草案：滑杆下限对应 DBV 15（不得写 0 熄屏冒充最低亮度），上限先封 fac max 10926，16383 全程开放须在 HBM/发热行为实测后另行决定。
- `delay_until_first_frame` + inverted-dbv：首帧前写亮度可能不生效或反相，G1/G5 判据须含「冷启动默认亮度、滑杆全程单调、最低亮度可读」三项实测记录。
- doze LBM DBV 56 / HBM DBV 808、local-HBM、HDR primaries/peak 均为样本参数：HDR/HBM 不进首试（禁止提前投入项不变），仅登记为 G5 后调优输入；peak-brightness 单位口径未核，不得换算 nit 宣称。
- TE GPIO77、ESD irq GPIO47、reset GPIO14：video mode 下 TE 非刷新驱动，ESD 恢复行为（静电打屏后驱动是否自动重初始化）列为 G1 观察项，不设 PASS 硬判据。

### 3.4 GBM 10 bpc 风险更新

面板 bpp 30（10 bpc）+ DSC 10 bpc 与 yupei 踩过的「GBM 10 bpc plane AddFB 失败、须强制 8 bpc」同型风险仍在，且 onyx 面板原生 10 bpc 使该坑重现概率不降反升（`理论兼容`推断，非实测）。G2 判据②不变且须明示：AddFB 成功格式清单、最终 scanout 是 8 bpc 还是 10 bpc、强制 8 bpc 时 DSC 链路是否仍按 10 bpc 配置（驱动内部转换或降配，未知）。Mutter 侧不预设 10 bpc 输出；首试以 8 bpc scanout 为可接受 PASS，10 bpc 为加分项而非门槛。

## 4. G3 设计冻结项（触摸 18×39 数据落点）

- 几何：18 列 × 39 行互容矩阵，格距 1280/18 ≈ 71.1 px、2772/39 ≈ 71.1 px，物理约 4.04×4.04 mm 方格（算术）。亚格质心精度直接决定坐标质量：单格 71 px 意味着无插值时坐标量化误差达 ±35 px 量级，解码器必须做质心/Gaussian 亚格定位（yupei 框架已有），验收以轨迹平滑度与边缘误差实测为准，不以「有事件」为准。
- 坐标映射草案：uinput MT 设备 ABS 域直接用面板像素域（X 0..1279、Y 0..2771），解码器内完成矩阵→像素映射与轴向校正；libinput 侧只做 `LIBINPUT_CALIBRATION_MATRIX` 微调与旋转一致性，不在 libinput 层做几何重建。Android 侧 100× 定点坐标（X 0..127999）是 HAL 形态，Linux 侧不复刻。
- 10 MT slot 为交接枚举值；18×39 矩阵下多指分辨能力（两指间距下限约 2 格 ≈ 142 px ≈ 8 mm，`估算`）须 G3 双指独立性判据实测记录，桌面手势（三指概览等）可用性以实测为准，不预设。
- 帧接口仍未知：`/dev/xiaomi-touch` vs `/proc/nvt_thp_*`、ini 语义、坐标模式（0x31400）可用性均未关闭（PANEL_TOUCH_DEEPDIVE §5）。18×39 只冻结解码几何，不冻结接口层；解码守护进程服务化形态（display-manager 之前启动、uinput 发布、录制回放）沿用 sheng/yupei 先例设计。
- DPMS 联动：panel notifier 挂起触摸的同型记录存在；G3 判据⑤（DPMS off→on 帧流恢复）不变，且须与 G1 判据④同轮次记录，避免显示恢复而触摸静默死亡。
- 双供固件（tm/csot）与面板双供对应关系仍为 `理论兼容`推断；strap（GPIO27/46）电平与固件选择逻辑须在 G3 前只读确认，禁止以试错加载固件代替识别。

## 5. 门禁判据增量（并入 DESKTOP_PREREQUISITES §4，不改原判据）

| 门 | 新增/细化判据 |
|---|---|
| G1 前置 | 运行时 FDT 含 o10u 面板 + `novatek@0` + `xiaomi_touch` 节点（overlay 合并证据）；本机双供身份（strap 电平或 panel-id）已记录；default-panel 实际指向已记录 |
| G1 | mode 清单含 DFPS 生效与否；像素校验含 slice 拼接图样；`msm_drm` 上报 mm 尺寸与 72.7×157.5 对照记录；背光 DCS 单调性 + 最低亮度（DBV 15）可读 |
| G2 | scanout 位深（8/10 bpc）明示；120 Hz 硬件合成帧率与温度记录；llvmpipe 降级时明示刷新率不可持续 |
| G3 | 解码几何 18×39 与帧尺寸一致性记录；双指最小间距实测；坐标量化/轨迹平滑度记录；libinput 设备清单区分 NT38771 uinput 与 `st_fts` 旁置节点 |
| G5 | 亮度滑杆映射曲线（对数）与 fac max 封顶记录；HBM/doze DBV 不进首试的明示 |

## 6. 不变项与禁止项重申

- L0 冻结不变：桌面、触摸、GPU 硬件渲染均在 L0 OUT 清单内，本文不构成把 GNOME 或触摸提前塞入首发镜像的理由。
- 挂起默认禁用、熄屏 idle、battery-guard 安全底线、SSH/USB 通道独立存活，全部不变。
- HDR/VRR/DFPS 精细调校、分数缩放完美主义、Phosh/Plasma Mobile、双桌面并行，仍在 G3 通过前禁止投入清单内。
- 主线路线（无 DDIC 驱动、无 tuna DPU/DSI catalog、无 NT38771 驱动）与厂商路线严格分开；dtbo 参数可作主线 panel mode 表的未来输入（两供共用 mode 表、on-command 按供选择），但不在桌面阶段并行投入。

## 7. 未关闭项（更新后）

1. 本机双供身份（42/36、tm/csot 对应）与 strap 电平——设备只读采集，待单独授权。
2. overlay 合并与 default-panel 选择机制——探针观测。
3. `msm_drm` modeset/DPMS/ESD 恢复、GBM 8/10 bpc 协商、DFPS 生效——G1/G2 实测。
4. THP 接口形态、ini 语义、基线/阈值/轴向标定、坐标模式可用性——G3 实测。
5. DDIC 型号、on-command 语义、HBM/gamma 校准语义——厂商路线下不阻塞，主线立项时再议。
6. 目标缩放值、中文输入需求——G3 后用户决策。

> 本文为云端设计更新，未接触设备、未构建、未运行代码。onyx 本机 Linux 桌面功能验证仍为零；G1–G3 逐门实测前不得声称 GNOME 已在 onyx 上可用。
