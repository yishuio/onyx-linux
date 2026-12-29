# HakiOS U-Boot 路线主机侧评估（2026-12-26）

> 只读公开源码，未运行/未构建其代码，未碰设备，不改记忆文件。
> 依据：[HAKIOS_ONYX_RESEARCH_2026-12-26.md](HAKIOS_ONYX_RESEARCH_2026-12-26.md)；
> 本线 2026-12-26 只读抓取 oosexgang/hakios-uefi、defixoff/hakios-onyx-16.5
> 文本核查。真机声称仍自述级；探针 NO-GO、产物 UNVERIFIED 禁刷不变。

## 1. 许可证：可复用，条件清楚

| 部分 | 许可证 | 复用条件 |
|---|---|---|
| U-Boot 本体（上游 v2026.07，hakios-uefi/u-boot/BASE） | GPL-2.0+（U-Boot 通例） | 分发二进制须提供对应源码、保留版权与许可证文本 |
| 作者 U-Boot 改动（hakios-uefi/u-boot/files/cmd、lib/efi_loader；onyx u-boot/files/drivers/ufs） | 文件头 SPDX：GPL-2.0+ / ufs-qcom.c 为 GPL-2.0-only | 同上；GPL-2.0-only 文件使整体按 GPL-2.0 分发最稳妥 |
| onyx DTS sm8735-onyx.dts | SPDX BSD-3-Clause | 保留版权声明即可，可进 Linux/U-Boot 上游风格树 |
| 设备仓其余自有代码（devices/、tools/、xnuloader/） | MIT（LICENSE 明示） | 保留版权与许可文本 |
| XNU 衍生（xnu/、drivers/） | APSL 2.0 | 与 U-Boot 路线无关，不取 |
| prebuilt DTB / 固件 blob | 来源不明、vendor | **不取、不分发**（与既有纪律一致） |

结论：许可证不构成障碍。照搬 U-Boot 部分 = GPL 合规分发（附源码）；
DTS 为 BSD-3，可直接借鉴。注意 hakios-uefi 仓本身无顶层 LICENSE 文件，
以各文件 SPDX 头为准，复用时逐文件保留。

## 2. 配置/DTS 与本地对照

他的 onyx U-Boot 极薄（defconfig 注释自述 "first light only"）：

- 基于上游 `qcom_defconfig` + `hakios_onyx_defconfig`，U-Boot v2026.07
  **无 SM8735 clock/pinctrl/PHY 驱动**；DTS 只描述免驱动件：
  simple-framebuffer（0xFC800000，1280×2772，与本地 splash 区一致）、
  PSCI、apps SMMU（0x15000000）、UFS（0x1d84000，adopt-running-link）、
  USB dwc3（0x0a600000，peripheral）。
- reserved-memory 41 项 no-map，称生成自 live tree；与本地样本 44 项
  口径同源：splash 0xFC800000+0x2B00000、wlan-msa 结束 0xA6400000+0xC00000
  =0xA7000000（本地 FD 区起点）、xbl-ramdump 0xB8000000、tz-merged
  0xD8000000、llcc-lpi 0xFF800000 均逐项吻合（本地
  MEMORY_LAYOUT_DRYRUN_2026-12-25）。差异：他多 hakios-payload
  0xF0000000+64MiB 自留窗；本地动态池 11 项他未列（自述只取 fixed）。
- compatible `qcom,tuna-mtp`/`qcom,tuna`、msm-id 0x28f、board-id 8
  与本地 tuna 口径一致。
- 环境脚本 bootcmd：`scsi scan`（UFS as ABL left it）→ hakios load/boot
  （ramdisk 内 loader.efi）；失败睡 60s reset 回 Android，零写入；
  关 capsule 更新、关 watchdog autostart、panic hang 留屏。
- 缺口（对 Linux 同样成立）：无 clock/pinctrl/PHY → U-Boot 阶段
  USB 仅靠 ABL 遗留状态（EFI_QCOM_USB_DEVICE 兼容路径）、无串口
  控制台（vidconsole 留屏）、无存储写入路径设计。

## 3. 加载候选 Linux 的适配量：小到中

三条加载方式评估：

1. **booti（推荐）**：U-Boot 原生 `booti <Image> <initrd> <dtb>`，
   候选 Image 本就是 arm64 Image（text_offset=0、image_size
   0x2310000、ARMd magic，本地已静态验收）。需把 Image+initrd+DT
   放进 boot image ramdisk 段或经其 USB 传输 staged，bootcmd 改
   booti。工作量：打包脚本 + env 改动，主机侧可完成静态验收。
2. **EFI stub / bootefi**：U-Boot 提供 EFI 运行时，UKI v4 本就是
   PE/EFI 应用，理论可 `bootefi` 直接跑；但 U-Boot EFI 与 EDK2
   差异（内存图、DT 发布、变量后端）未验，UKI 无 .dtb 节、
   依赖固件 DT 发布——U-Boot 需配置 fdt 发布。工作量中，不确定性高。
3. **bootm**：需 FIT/uImage 包装，无增益，不推荐。

关键未决（与路线无关、两条路线共享）：

- **DT 来源**：运行时 FDT（x0，含 dtbo 合并）vs 静态 DTB。
  U-Boot 路线下 ABL 传给 U-Boot 的 x0 FDT 可被 U-Boot 转交 booti，
  这是相对 EDK2 的潜在优势（EDK2 侧 DT 发布设计未验）；但他现在
  用的是 prebuilt 静态 DTB 转交与否未见实现，须自研核查。
- **内存布局**：payload 窗 0xF0000000+64MiB 容纳 Image(36.1MB)+
  initrd(4.6MB)+DT 有余；与本地 Kernel 区 0xA8000000+256MiB
  口径不同，须按 reserved 全表重新 dry-run，动态池落位仍未知。
- **ABL 接受性**：gzip(U-Boot)+appended DTB+header v1 为自述真机
  证据；若为真，gzip 悬案对 U-Boot 路线直接闭合，但仍须自有
  真机证据（探针线已停，不在本评估范围）。

## 4. 与 Mu-Silicium UEFI 路线取舍

| 维度 | U-Boot 路线 | Mu-Silicium EDK2 路线 |
|---|---|---|
| ABL 格式证据 | gzip+v1 自述真机（未核实） | gzip/none 悬案，#2236 无答复 |
| 成熟度 | first-light，无 clock/pinctrl/PHY | FD 静态 14/14，闭源 DXE 54 件写面未排除 |
| DT 转交 | x0 FDT 可直传 booti（待实现核查） | EFI DT 发布设计未验 |
| 长期形态 | RAM-only 入口好；常驻双系统需 ESP/持久化自研 | UEFI 常驻形态更完整（变量 RAM 仿真等已设计） |
| 许可证 | GPL-2.0 / BSD-3 DTS，清楚 | BSD-2-Clause-Patent 等 |
| 风险 | 上游 U-Boot 无 SM8735 支持，长期维护自担 | onyx Inactive，维护者只认真机日志 |

**推荐：双轨，U-Boot 作 RAM-only 探针/首启入口候选，EDK2 保留
常驻形态。** 理由：U-Boot 路线主机侧适配量最小（booti+打包），
且其格式声称若真可绕开 gzip 悬案；但证据自述级、无 SM8735
上游支持，不值得押注替代 EDK2。下一步主机侧（不上机）：
①按 reserved 全表对 payload 窗做 dry-run；②核查 U-Boot 转交
x0 FDT 的实现路径；③booti 打包静态验收。真机验证仍等探针
边界之外的自有证据机会，NO-GO 不变。
