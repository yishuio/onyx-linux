# L1 显示/触控闭包预备清单（2026-12-25，主机侧只读）

UNVERIFIED，未组镜像、未碰设备。签名工作假设 (a) 保留 protected 表。
方法：复用 `scripts/l0-module-closure.py` 依赖边 + `kmi-real-analysis.py`
ELF 解析（同 L1 WiFi 清单口径）；根 = msm_drm / nt38771_touch /
xiaomi_touch。L0 冻结不变（触控 OUT、framebuffer 失败可接受），
L0 未通过前不进 L1。

## 模块闭包

- 符号闭包 **93 件 / 14,497,912 B**（msm_drm 6.0 MB、nt38771_touch
  1.0 MB、xiaomi_touch 0.25 MB）；91 件 vendor_boot + 2 件
  vendor_dlkm（nt38771_touch、xiaomi_touch 仅在 vendor_dlkm），
  全未签名，missing 0。
- 与 L0 v3（89 件）重叠 56 件；**L1 增量 37 件 / 9,997,784 B**：
  msm_drm、msm_ext_display、drm_display_helper、panel_event_notifier、
  nt38771_touch、xiaomi_touch、msm_hw_fence、msm_mmrm、sync_fence、
  synx_driver、smmu_proxy_dlkm、hdcp_qseecom_dlkm、qseecom_proxy、
  smcinvoke_dlkm、si_core_module、mem_object、gunyah_loader、
  gh_irq_lend、gh_mem_notifier、mdt_loader、qcom_q6v5、
  qcom_q6v5_pas、qcom_sysmon、qcom_pil_info、qcom_aoss、
  qcom_ramdump、qcom_va_minidump、llcc_qcom、ipclite、altmode_glink、
  fsa4480_i2c 及 mca_* 充电类 7 件（xiaomi_touch 依赖拖入，
  与显示/触控功能无关，组镜像时可评估裁剪，未裁）。
- 拖入面注意：q6v5_pas/mdt_loader 把远程处理器 PAS 加载链带进
  显示闭包（HDCP/TEE 路径），altmode/fsa4480 是 USB-C altmode 面；
  L1 若只需本地面板点亮，这两簇是否可裁须源码/运行时定性，
  本清单未裁剪。

## CRC / protected（假设 a）

- 5,545 条导入对 fragment-r510928 symvers + 闭包导出：
  **CRC mismatch 0、缺提供方 0**。
- protected 导出交集 0、导入侧不在 unprotected 0
  （表 506 / 8,858）；93 件全未签名，无 rfkill/libarc4 式
  签名降级问题——显示/触控面在假设 (a) 下无拒载件。
- 边界：静态口径；CFI、DT probe、运行时绑定未证。

## Panel（本机 o10u_42_02_0a，已证身份）

- 本机面板 = `qcom,mdss_dsi_o10u_42_02_0a_dsc_vid`
  （dtbo fragment@113；三重佐证见 PANEL_IDENTITY 文档），
  1280×2772@120 DSC video mode、DFPS 120/90/60/30、
  DCS 背光（max 16383）、三轨电源 vddio 1.8/vddldo 1.2/vci 3.0 V、
  reset GPIO14、TE GPIO77、ESD irq GPIO47。
  36 供节点保留双供支持，不得把 42 写死为全机型事实。
- panel 参数全在 dtbo 内（on-command 4316 B 变体），无独立
  panel 固件文件需求；msm_drm 字符串 token
  `paneldata_0x%08x.bin`/`3dlut9_%08x.bin` 模板实例 0、
  `fastboot.bin`/`maincode.bin` MISSING（DISPLAY-UNRESOLVED，
  六源无同名）——可能字符串残留/他源，若为真请求则阻塞
  相应功能（校准/快启），须运行时或字符串上下文定性。
- 默认面板选择机制未证：dtbo `qcom,dsi-default-panel` 指向
  nt37801 参考面板，ABL/驱动如何选 o10u 节点未知（探针观测项）；
  运行时 FDT 必须含 dtbo 合并（基底 DT 无 panel 节点）。

## Touch（NT38771 SPI + THP）

- 节点 `novatek@0`（`novatek,NVT-ts-spi`，qupv3_se4_spi，
  SPI gpio16–19，irq GPIO78，lcd_id strap GPIO27/46，
  panel 引用耦合两 o10u 节点）；`xiaomi_touch`
  （`xiaomi-touch`）同在 dtbo。旁置 st_fts 节点是否启用未知，
  不得与 NT38771 混同。
- 固件供给（odm_a，LM 口径）：双供 fw/mp 各 196,608 B +
  THP ini 各约 18.3 KB，**四件+两 ini 全 SUPPLIED**；
  通用名 `novatek_ts_fw/mp.bin` MISSING
  （GENERIC-FALLBACK-ABSENT，预期走 o10u 专用名）。
- 最大未知：42 供 ↔ tm/csot 对应与本机实际加载份未证，
  strap 电平未采；禁止试错加载固件代替识别（既有纪律）。
  THP 用户空间 daemon/校准链未定（INPUT_SCALE 口径）。

## DT 供应商（符号闭包外，须另补）

符号闭包 ≠ DT 供应商闭包（同 L0 教训）。下列供应商件不在
93 件内、样本中存在，组 L1 镜像时须按 DT 补入并重算
CRC/protected：`dispcc_tuna`（显示时钟，关键）、`gcc_tuna`、
`clk_rpmh`、`rpmh_regulator`（面板三轨）、`pinctrl_tuna`、
`spi_msm_geni`（触控 SPI 父总线，关键）、`i2c_msm_geni`、
`qcom_spmi_pmic`、`arm_smmu`、`icc_rpmh`、`qnoc_tuna`、
`qcom_hwspinlock`。其中多数已在 L0 v3 供应商集内
（gcc/clk-rpmh/rpmh-regulator/pinctrl/spmi/i2c/smmu/icc/qnoc/
hwspinlock），L1 真增量供应商主要是 dispcc_tuna + spi_msm_geni。
`mca_qcom_panel`/`dump_display`/`speed_touch` 未被符号闭包
拖入，是否 DT/功能必需未定性。

## 阻塞汇总

1. 触控固件选份（tm/csot）与 strap 电平未证——触控最大阻塞，
   须只读采集（GPIO27/46 电平、固件名节点），不得试错。
2. 默认面板选择机制（ABL/驱动选供）未证；运行时 FDT 须含
   dtbo 合并，UEFI 阶段 GOP/面板状态与 Linux modeset 衔接未证。
3. msm_drm 四 token 未决（paneldata/3dlut 模板 0 实例、
   fastboot/maincode MISSING），真请求与否未定性。
4. DT 供应商补闭包（dispcc_tuna、spi_msm_geni 为真增量）
   未组入、未重算；PAS/HDCP 与 altmode 拖入簇可裁性未定。
5. 用户空间：KMS/DRM 消费方（compositor/libdrm）、THP daemon、
   背光/亮度策略未定；GPU 硬件渲染仍 L2（Mesa 825 未定版），
   L1 显示只到 KMS 点亮口径。
6. L0 未通过前不进 L1；探针 NO-GO、UNVERIFIED 禁刷不变。
