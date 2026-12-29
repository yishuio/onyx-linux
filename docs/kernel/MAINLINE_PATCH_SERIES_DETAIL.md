# ONYX-LINUX 主线补丁系列细化（MAINLINE_PATCH_SERIES_DETAIL）

- 日期：2026-12-24（Asia/Shanghai）；并行线 B 产出，未碰 `firmware/`、未接触设备。
- 上位文件：`MAINLINE_MIGRATION_ROADMAP.md` §5 的 P1–P22 清单；本文把其细化为可执行的系列（series）划分、依赖顺序、每系列文件面/验收/评审路径。P 编号与上位文件一致，不新造编号。
- 骨架 DTS 草案：`docs/kernel/mainline/sm8735.dtsi` + `xiaomi-onyx.dts`（理论/未验证，全节点 disabled，数值占位，禁止直接提交/启动）。
- 纪律重申：无真机验证只可 RFC/WIP 并明示未测；数值禁止照抄他机；同 SoC（yupei）≠ onyx 实机。

## 1. 系列划分与依赖顺序

```
S-A 命名/binding (P1) ──► S-B 平台驱动 (P2 P3 P4 P5) ──► S-C DTS 骨架 (P6)
                                                              │
              ┌───────────────────────────────────────────────┤
              ▼                                               ▼
        S-D 存储/USB PHY (P7 P8)                        S-E 显示/GPU (P9 P10 P11)
              │                                               │
              ▼                                               ▼
        S-F 输入/无线/电源小件 (P12 P13 P14)          S-G 音频 (P15 P16)
              │
              ▼
        S-H 远期/独立项 (P17 P18 P19 P20 P21 P22)
```

| 系列 | 含 P | 前置门禁 | 可并行性 | 首个可投递形态 |
|---|---|---|---|---|
| S-A 命名/binding | P1 | M0 资产清单 | 与轨 A 全部并行 | RFC 邮件（命名 sun/tuna/sm8735 三选一问询） |
| S-B 平台驱动 | P2–P5 | S-A 共识；下游 tuna 源码提取 | 四驱动可分四人并行，DTS 依赖其 binding | 每驱动独立系列，cover letter 标注提取来源 commit |
| S-C DTS 骨架 | P6 | S-B binding 定版；M1 RAM-only 启动 | 与 S-D/S-E 参数采集并行 | 骨架先行（CPU/UFS/USB/按键），外围节点逐个追加 |
| S-D 存储/USB PHY | P7、P8 | M1；PHY 表提取 | P7/P8 互不依赖 | 各自独立系列，HS 速率/枚举实测为 Tested-by 前提 |
| S-E 显示/GPU | P9–P11 | M0 面板参数全集+DDIC 确认；M2 | P9（GPU catalog）可先于 P10/P11 | P9 单独小系列；P10+P11 绑定投递 |
| S-F 输入/无线/电源 | P12–P14 | M3（触摸联动）；帧录制/标定数据 | 三者互不依赖，可与 S-E 并行开发 | P13/P14 小系列优先（主线差距最小） |
| S-G 音频 | P15、P16 | 上游 WCD9378 mobile 合并；PID/分工判别 | 跟踪上游与本地判别并行 | 先跟踪/补缺项，后声卡+UCM |
| S-H 远期 | P17–P22 | 各自独立立项条件（见 §3） | 全并行、互不阻塞 | RFC/可行性报告优先于代码 |

## 2. 每系列细化

### S-A 命名/binding（P1）
- 文件面：`Documentation/devicetree/bindings/{clock,pinctrl,interconnect,power}/qcom,sm8735-*.yaml`（命名待定）。
- 关键决策：SoC 代号取 `sm8735`（营销名）还是 `tuna`（平台名）还是 `sun`；先例 sm8550/sm8650/sm8750 用营销名，kaanapali/eliza/glymur 用平台名——先问 linux-arm-msm 再写代码，避免整系列返工。
- 验收：维护者对命名与 compatible 形式无异议（邮件留痕）即过门禁，无需真机。

### S-B 平台驱动（P2 时钟 / P3 pinctrl / P4 互连 / P5 电源域）
- 文件面：`drivers/clk/qcom/*-tuna.c`、`drivers/pinctrl/qcom/pinctrl-tuna.c`、`drivers/interconnect/qcom/tuna.c`、`drivers/soc/qcom/rpmhpd.c` 数据表 + `include/dt-bindings/{clock,pinctrl,interconnect,power}/qcom,sm8735-*.h`。
- 提取纪律：寄存器表/时钟树从 MiCode `onyx-v-oss`（`58e48d87…`）与社区树提取，逐表标注来源文件+行；下游 vendor hook/私有 binding 不带入；提取值与原厂 FDT 交叉核对，不一致以 FDT+实测为准。
- 验收（每驱动）：probe 无报错、时钟 enable/disable 计数正确、GPIO 输入输出实测、带宽投票不触发 underrun、电源域开关不踩踏固件区；连续冷启动可复现。任一失败回退轨 A，不改分区。

### S-C DTS 骨架（P6）
- 文件面：`arch/arm64/boot/dts/qcom/sm8735.dtsi`、`xiaomi-onyx.dts`、`arch/arm64/boot/dts/qcom/Makefile`。
- 起点即本目录草案：占位值逐项被 M0 资产替换、节点逐个由 disabled 转 okay，每转一个节点对应一个已过门禁的子系统；禁止一次性全开。
- 验收：M1 门禁（RAM-only 到 initramfs shell、日志可达、carveout 与 FDT 一致）。

### S-D 存储/USB PHY（P7 UFS niobe / P8 QMP combo+eUSB2）
- 文件面：`drivers/phy/qualcomm/phy-qcom-qmp-ufs.c`（niobe 表）、`phy-qcom-qmp-combo.c`/`phy-qcom-eusb2-repeater.c`（tuna 表）。
- 风险点：PHY 初始化表错误可致链路训练失败或速率降档；DP altmode 是否启用取决于 ssphy disabled 原因确认，未确认前 P8 只做 USB3。
- 验收：UFS HS 速率实测+读写校验；USB gadget 枚举+host 枚举+PD 协商记录。

### S-E 显示/GPU（P9 Adreno 825 / P10 DPU+DSI PHY / P11 AU655 面板）
- 文件面：`drivers/gpu/drm/msm/adreno/a6xx_catalog.c`（825 条目）、`drivers/gpu/drm/msm/disp/dpu1/dpu_catalog.c`、`drivers/gpu/drm/msm/dsi/phy/dsi_phy_*.c`、`drivers/gpu/drm/panel/panel-*.c`（DDIC 确认后命名）。
- 红线：825 属 a8xx_gen1、829 属 gen2，GMU chipid/zap/protect/speedbin 禁止照抄 829；面板双供运行时识别。
- 验收：KMS modeset 1280×2772 无 underrun、背光/DPMS 循环、GPU 像素校验、simpledrm 接管顺序。

### S-F 输入/无线/电源小件（P12 NT38771 / P13 orne BT / P14 bq27z561）
- P12 形态决策先行：内核驱动只做固件下载+帧传输 uapi，解码留用户态守护进程（与轨 A 共用解码器）；提交前须帧格式/几何在 Linux 侧复核，hakios 18×39 仅线索。
- P13 文件面：`drivers/bluetooth/hci_qca.c` soc 表 + DT serdev；固件只用 `ornbtfw10/ornnv10`，hmt*20 禁用写进 commit message。
- P14 文件面：`drivers/power/supply/bq27xxx_battery.c`；`ti,bq27z561_master` 的 compatible 处理先与维护者讨论（加 fallback 还是改 DT），属性语义（current 符号/capacity）标定后才提交。
- 验收：多点轨迹、BT 配对+A2DP、电量遥测与 Android 对照。

### S-G 音频（P15 WCD9378 mobile / P16 功放+声卡）
- P15 以跟踪上游 v3 系列为主，本地只补 MBHC/EAR 缺项且需他机形态对照；不自维护整套 codec 分叉。
- P16 硬门槛：AW882xx PID 与 AW/SIA 分工、SIA91xx 寄存器表来源；未判别前不写驱动、不做播放实验（G-A）。
- 验收：低增益单通道起步、ACDB/ACF 只用 onyx 本机件、UCM 配置随声卡同投。

### S-H 远期/独立项（P17–P22）
- P17 ath12k WCN7750：先出可行性 RFC（固件形态/总线/Retroid 分支源码核对结论），无固件配合不承诺代码。
- P18 相机：传感器型号枚举后才立项，预期仅 RAW。
- P19 remoteproc：ADSP 先行（音频/传感器/PD 共享），MPSS 单独立项；persist/modemst 绝不可写。
- P20 Mesa KGSL id：轨 A Turnip 实测后确认 `0xffff44030000` 覆盖，必要时一行补丁。
- P21 pmaports：M3 桌面门禁后提交 testing 包。
- P22 linux-firmware：逐固件确认再分发许可，BT 已有条目，zap/ADSP/WLAN 待确认。

## 3. 投递与评审路径（通用）

| 目标树 | 评审入口 | 说明 |
|---|---|---|
| linux（平台/DTS/驱动） | linux-arm-msm + 各子系统列表（linux-clk、linux-gpio、linux-pm、dri-devel 等） | Qualcomm 上游团队活跃，命名/参数问题优先在 RFC 阶段问清 |
| mesa | mesa-dev / freedreno | P20 小补丁 |
| alsa-ucm-conf | alsa-devel | P16 声卡 UCM 随驱动同投 |
| pmaports | postmarketOS GitLab MR | P21，testing 通道起步 |
| linux-firmware | linux-firmware 列表 | P22，许可确认文件随附 |

通用纪律：cover letter 明示测试状态（未测/RFC/onyx 实测+方法）；每补丁独立可编译（bisectable）；参数来源在 commit message 标注（下游文件+commit 或 FDT 资产编号）；Tested-by 只给真实跑过的机型。

## 4. 与 M 阶段对应

S-A/S-B/S-C → M1；S-D → M2；S-E → M3；S-F → M4（P14 提前至 M2 只读）；S-G → M5；P19 的 ADSP 部分 → M5 前置；S-H → M7。门禁定义见上位路线图 §4，本文不放宽任何门禁。

> 本文为云端只读细化，未接触设备。骨架 DTS 为理论草案，编译/启动/功能验证均为零。
