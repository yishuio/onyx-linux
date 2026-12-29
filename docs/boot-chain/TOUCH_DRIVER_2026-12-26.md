# Novatek NVT-ts-spi / THP 驱动移植评估与骨架（2026-12-26，分线）

主机侧评估 + 骨架编译验证，零写入：未上机、未刷写、未重启。
产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。
前置：TOUCH_VARIANT_2026-12-26（无驱动可绑）、
docs/hardware/PANEL_TOUCH_DEEPDIVE.md §2（THP 依赖链）。

## 结论先行

- NT38771 是 THP 件：只出电容原始帧，坐标用户态算。
  公开渠道**没有** `novatek,NVT-ts-spi` 的 Linux 驱动源码，
  也没有 NT38771 固件下载/帧读取协议文档。移植不是
  "搬一个驱动"，是三段缺口：①SPI 协议（固件 SRAM 下载 +
  THP 帧流）无公开规格；②帧解码（质心/跟踪）须自写标定；
  ③平台件（GENI SPI 时钟/pinctrl/GPIO78 中断）无 SM8735 数据。
- 本线交付最小骨架：能绑 compatible、注册 MT input、
  数 IRQ、sysfs 回读，帧读取显式 `-ENOSYS` 不猜命令。
  价值是 bring-up 判读分层（绑上+IRQ 活 vs 无驱动），
  不是触控功能。

## 公开源码来源与许可证（2026-12-26 核）

| 来源 | 内容 | 许可证 | 对 onyx 用途 |
|---|---|---|---|
| ACK 6.6.77 树内 `novatek-nvt-ts.c`（commit `4a507830d`） | NT11205/NT36672A I2C 坐标包驱动，`TOUCHSCREEN_NOVATEK_NVT_TS depends I2C` | GPL-2.0-or-later（文件头 SPDX 实测） | 模板（input/MT/PM 形态），协议不可用 |
| 上游 lore 系列 2026-12-02（Qianhui Xu，v5） | 给 nvt-ts 加 SPI 传输抽象 + NT36536 坐标包解码 + no-flash 固件下载（分区容器/CRC/SRAM 分块/BOOT_RDY） | 投稿至 linux-input，默认 GPL-2.0（内核投稿惯例，未合入主线，状态以 lore 线程为准） | SPI 传输形态与 no-flash 下载流程**类别**参考；NT36536≠NT38771，命令/帧格式不得照抄 |
| 厂商 `nt38771_touch`+`xiaomi_touch` | 预编译 .ko（589,824 B，depends msm_drm 等），固件 `novatek_nt38771_o10u_fw_{tm,csot}.bin`、THP ini | 专有，无源码 | 厂商路线前提件（KMI 门禁），不入研究包、不再分发 |
| hakios-onyx XNU 驱动（第三方记录） | onyx 本机 NT38771 参数线索：SE4 SPI 0xa90000、19.2 MHz、THP 帧 64B 头+18×39 int16 | 其仓库许可证未在本线复核，**不引用其代码** | 仅参数线索，须 Linux 侧复核 |
| yupei/sheng THP 解码先例 | `/dev/xiaomi-touch` ioctl+mmap / `/proc/nvt_thp_*` + 质心解码 + uinput | 各仓库自有 | 解码框架形态，几何/阈值不可迁移 |

来源链接（lore）：
- SPI 传输 v5：https://lore.kernel.org/linux-input/20261202091015.4003538-3-xiaqinghuan@mail.ustc.edu.cn/
- NT36536 解码：https://lore.kernel.org/linux-input/20261202034023.1744045-5-xiaqinghuan@mail.ustc.edu.cn/
- no-flash 下载：https://lore.kernel.org/linux-input/20261202034023.1744045-7-xiaqinghuan@mail.ustc.edu.cn/

## ACK 树对照（实测）

- 树：`research/ack-kmi/kernel-common` @ `4a507830d`，
  与设备 6.6.77 同基线，本线未改树。
- `drivers/input/touchscreen/` 仅 `novatek-nvt-ts.c` 一个
  novatek 件；grep `NVT-ts-spi|nt38771|xiaomi_touch`
  在 drivers/input + include **零命中**。
- touch 变体 config 已内建 SPI/SPI_QCOM_GENI/EVDEV/
  TOUCHSCREEN/NOVATEK_NVT_TS（684 个 =y），骨架所需
  子系统齐，缺的只是驱动本体与 DT 中断/pinctrl 转写。

## 骨架与编译验证

- 源码：`artifacts/touch-driver-UNVERIFIED/novatek-nvt-ts-spi-onyx.c`
  （3,895 B，SHA256 `5b36157d…3747`，GPL-2.0-or-later 自写）
  - `spi_driver` 匹配 `novatek,NVT-ts-spi`；probe 注册
    MT input（10 slot，ABS 0..1279/0..2771，样本几何标注）；
  - DT 有 irq 才 `devm_request_threaded_irq`（falling，
    样本 GPIO78 未转写前 irq=0 只绑不中断并 warn）；
  - IRQ 只计数 + sysfs `irq_count` 回读；`read_frame()`
    返回 `-ENOSYS`，**不发任何 SPI 传输**（协议未知不猜，
    尤其 SE4 GPI-only 未上时钟触碰有复位整机第三方警告）。
- 编译：复用 build-touch 树内 `novatek-nvt-ts.o` 的真实
  savedcmd（aarch64 gcc 13.3，ACK 头 + touch config autoconf），
  单文件 `-c` 成功 rc=0，零警告输出；
  `.o` 6,936 B SHA256 `282f539d…a39b`，符号含
  `__spi_register_driver/input_mt_init_slots/devm_request_threaded_irq`
  未定义引用（内建链接时由核心解析），initcall 已生成。
- 只证明骨架对 ACK 6.6.77 头文件/config 可编译，
  不证明绑定、中断、帧流或坐标。未并入任何变体镜像。

## 移植路线与缺口（按依赖序）

1. live 补采（通道恢复后）：novatek 节点全属性、
   spi@a90000、GPIO78/27/46、双供 strap——TOUCH_VARIANT
   残余①，未关闭。
2. 平台件：SM8735 tlmm/gcc 数据或遗留状态假设签字，
   GENI SPI 时钟/DMA 先于 SPI 访问就绪。
3. 协议：固件下载 + THP 帧流规格。公开无源；候选路径
   厂商 .ko 路线（KMI+msm_drm 依赖+ini）先行积累帧录制，
   或实测逆向。坐标模式（0x31400 第三方线索）可用性未知。
4. 解码：质心+跟踪+uinput 按 18×39（待复核）标定，
   录制回放离线调参；DPMS/panel notifier 联动后置。
5. 骨架并入变体（config 符号 + DT irq 转写）须在
   1/2 关闭后单变量组装，不与首启变量叠加。

go/no-go 不变：组装就绪，执行 no-go，等用户确认首启那一步。
