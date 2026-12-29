# L0 模块集与 initrd v2（2026-12-25，主机侧静态）

> UNVERIFIED，禁刷。探针 NO-GO 不变（★备份+异地、绑哈希 RAM-only 授权未跨）。
> 专有 `.ko` 只入本机产物，不分发、不入研究包。本文只记名/大小/哈希前缀。

## 选集口径（L0 冻结，DRIVER_MATRIX §7.3）

根模块（`scripts/l0-module-closure.py` 默认根）：

| 面 | 根 | 理由 |
|---|---|---|
| USB gadget+SSH | `dwc3-msm` | UDC/角色链；NCM/ACM 核心为 GKI 内建面 |
| UFS | `ufs_qcom` + `phy-qcom-ufs-qmp-v4-niobe` | DT compatible 变体，PHY 须手加 |
| 充电遥测 | `bq27z561` + `sc8581_sy6541` | 只读遥测/guard；快充 OUT，不改写充电参数 |
| 按键 | `pm8941-pwrkey` | PMIC PON 电源键 |
| framebuffer | （不带 `msm_drm`） | 冻结为"帧缓冲级、失败可接受"，KMS 属 L1；stage-1 不带 SDE，显示全黑仍可经 USB/SSH 诊断 |

OUT 项（触控/WiFi/蓝牙/音频/GPU/传感器/相机/基带/指纹/NFC/suspend/快充）
无一进入闭包（脚本 OUT 模式零命中）。观察项 `redriver`/`repeater`/
`wcd_usbss_i2c` 为 `dwc3-msm` 直接依赖（USB 物理层/角色），非音频面；
`miev` 为 `ufs_qcom`/`wcd_usbss_i2c`/`mca_charge_mievent` 的依赖被拖入，
不带任何振动执行件模块（aw8697/si_haptic 等均不在内）。

## 闭包与逐件核查（`scripts/check-l0-module-set.py`）

- 闭包 **63 件 / 7,098,864 B**，全部取 `vendor_boot` 副本（源偏好序），
  全部未签名；依赖边来自 `artifacts/kmi-2026-12-24/depends-edges.tsv`，
  加载序为依赖优先拓扑序（非原厂 modules.load）。
- CRC：逐件 `__versions` 共 3,703 条导入，对
  `Module.symvers.fragment-r510928` + 闭包内模块导出求并集，
  **mismatch 0、缺提供方 0**（63/63）。
- Protected（签名工作假设 a 保留表，未代选）：r510928 构建
  protected 表 506 / unprotected 表 8,858；逐件
  **导出 ∩ protected = 0、导入侧不在 unprotected = 0**，
  与 NZ"vendor unsigned 零命中"一致，假设 a 下无 -EACCES 面。
- Vermagic：63 件均为 `6.6.57-android15-8-gec8b9cedb7ab-4k SMP preempt
  mod_unload modversions aarch64`；候选内核 release
  `6.6.77-4k-g4a507830d890`。ACK `kernel/module/version.c:same_magic`
  在有 CRC 时忽略 release 首段，后缀逐字一致，故静态口径可加载；
  运行时未证。
- 未证：CFI、DT probe 绑定、固件请求、加载序与原厂相对序
  （PHY/ICE 先于 ufs_qcom 已在拓扑序中满足）、任一模块运行时行为。

## initrd v2 / UKI

产物目录 `artifacts/probe-image-fragment-r510928-v2-modules-UNVERIFIED/`
（v1 未覆盖）：v1 staging + `lib/modules/` 63 件 +
`etc/onyx/l0-load-order.txt`/`l0-modules.tsv` + `bin/insmod`；
init 的 T3/T4 占位改为按加载序逐件 insmod、失败记录不驻留
（`$STATE/modules.log`，marker `S1-MOD-<ok>-<fail>`），其余不变；
marker 改 `onyx-probe-2`。

- initrd 4,102,875 B，SHA256 `5a310c5b…28522c`，114 条目
- UKI 40,326,656 B，SHA256 `c93bd33d…ebe6`，`accept-uki`
  **ACCEPT_STATIC_ONLY**（cmdline 与 v1 相同，含 pstore 双 token）
- 逐件核查 JSON：同目录 `l0-module-check.json`（`4fbf923b…9fd8`）

## 模块清单（加载序）

| # | 文件 | 大小 B | 导入 | 导出 | SHA256 前缀 |
|---|---|---|---|---|---|
| 1 | `debug_symbol.ko` | 16960 | 11 | 2 | `2432dff10097…` |
| 2 | `gh_arm_drv.ko` | 16104 | 10 | 5 | `be37d507de4f…` |
| 3 | `gh_dbl.ko` | 28936 | 18 | 10 | `911eaf9be3e9…` |
| 4 | `gh_msgq.ko` | 29848 | 23 | 6 | `3b8e0b9619d8…` |
| 5 | `gh_rm_drv.ko` | 202416 | 78 | 65 | `e7344ce1798b…` |
| 6 | `qcom-scm.ko` | 177064 | 85 | 92 | `03993b0f8bd4…` |
| 7 | `secure_buffer.ko` | 58976 | 39 | 3 | `2df008fd605f…` |
| 8 | `mem_buf_dev.ko` | 175168 | 86 | 64 | `8459cf984a84…` |
| 9 | `msm_dma_iommu_mapping.ko` | 25512 | 27 | 4 | `8dc58ddef8f5…` |
| 10 | `qcom_dma_heaps.ko` | 152224 | 132 | 19 | `4582c66dffe1…` |
| 11 | `smem.ko` | 32328 | 22 | 7 | `6db1f8764e0a…` |
| 12 | `minidump.ko` | 163504 | 130 | 6 | `d20c52a53d08…` |
| 13 | `qcom_ipc_logging.ko` | 54792 | 49 | 20 | `3cda47d5bef1…` |
| 14 | `crm-v2.ko` | 80928 | 65 | 8 | `f5f048db5120…` |
| 15 | `debug-regulator.ko` | 52776 | 57 | 5 | `e9d2ea0a0f39…` |
| 16 | `proxy-consumer.ko` | 20720 | 23 | 5 | `dab1780f5fce…` |
| 17 | `gdsc-regulator.ko` | 52104 | 70 | 1 | `224884591019…` |
| 18 | `clk-qcom.ko` | 422936 | 161 | 141 | `b9eccbd87382…` |
| 19 | `socinfo.ko` | 94192 | 30 | 13 | `cbd3f3ad5139…` |
| 20 | `hwid.ko` | 23728 | 9 | 9 | `227b12e4f530…` |
| 21 | `mca_sysfs.ko` | 32632 | 35 | 8 | `b15148de6142…` |
| 22 | `redriver.ko` | 17672 | 8 | 10 | `cdb9bbe32f93…` |
| 23 | `repeater.ko` | 17952 | 18 | 7 | `4b5c48eff6f6…` |
| 24 | `miev.ko` | 36024 | 43 | 5 | `3fc43a1008bc…` |
| 25 | `qti-regmap-debugfs.ko` | 27256 | 34 | 4 | `a15cd21791e1…` |
| 26 | `qmi_helpers.ko` | 40704 | 41 | 13 | `3265b9738873…` |
| 27 | `qcom_glink.ko` | 99176 | 81 | 16 | `c15b49cb283a…` |
| 28 | `qcom_glink_smem.ko` | 21840 | 34 | 4 | `39ff1d1f6cb7…` |
| 29 | `qcom_smd.ko` | 42032 | 62 | 2 | `b2186def1442…` |
| 30 | `rproc_qcom_common.ko` | 69328 | 77 | 18 | `7456e8837d6d…` |
| 31 | `pdr_interface.ko` | 37600 | 37 | 4 | `97e0e2e47639…` |
| 32 | `qti_pmic_glink.ko` | 41816 | 60 | 3 | `71865b724727…` |
| 33 | `ucsi_qti_glink.ko` | 34536 | 46 | 2 | `394c4ab101d2…` |
| 34 | `wcd_usbss_i2c.ko` | 91552 | 73 | 12 | `b29fa7417889…` |
| 35 | `dwc3-msm.ko` | 231232 | 198 | 10 | `21a1e653045b…` |
| 36 | `phy-qcom-ufs.ko` | 49352 | 43 | 21 | `f40a188865f6…` |
| 37 | `qcom_ice.ko` | 31272 | 42 | 9 | `3bf998660ca9…` |
| 38 | `mi_schedule.ko` | 157544 | 67 | 33 | `20172e251ed6…` |
| 39 | `cmd-db.ko` | 19896 | 18 | 6 | `3e1dbde59778…` |
| 40 | `qcom_rpmh.ko` | 114128 | 94 | 12 | `029c6c9c40bf…` |
| 41 | `dcvs_fp.ko` | 17592 | 14 | 1 | `a8301ba85cdb…` |
| 42 | `qcom-dcvs.ko` | 122872 | 70 | 32 | `f92f9f28086f…` |
| 43 | `cpu_phys_log_map.ko` | 12856 | 9 | 1 | `06ee4ef70f51…` |
| 44 | `qcom_llcc_pmu.ko` | 26760 | 28 | 1 | `8511a30063a6…` |
| 45 | `qcom_scmi_client.ko` | 13504 | 3 | 1 | `500121a88a75…` |
| 46 | `qcom-pmu-lib.ko` | 56664 | 57 | 9 | `dea134b8deaf…` |
| 47 | `mist.ko` | 127432 | 51 | 44 | `4872495c7242…` |
| 48 | `metis.ko` | 584640 | 210 | 149 | `986d502f59de…` |
| 49 | `sched-walt.ko` | 1154776 | 351 | 77 | `055ee16a09bd…` |
| 50 | `ufshcd-crypto-qti.ko` | 26312 | 15 | 1 | `c9932fabe7b1…` |
| 51 | `ufs_qcom.ko` | 1027080 | 389 | 4 | `6a0c8d08d0fe…` |
| 52 | `phy-qcom-ufs-qmp-v4-niobe.ko` | 27816 | 23 | 0 | `0b1354e1a306…` |
| 53 | `mca_event.ko` | 21504 | 21 | 5 | `c59ccf29d511…` |
| 54 | `mca_log.ko` | 31208 | 23 | 5 | `126531f2c7a4…` |
| 55 | `mca_hwid.ko` | 12952 | 13 | 1 | `2321a2624c8b…` |
| 56 | `mca_parse_dts.ko` | 21144 | 11 | 11 | `225081456f7d…` |
| 57 | `mca_platform_fg_ic_ops.ko` | 66080 | 3 | 67 | `d7802c701e3e…` |
| 58 | `mca_strategy_class.ko` | 15376 | 3 | 4 | `fd33c220a687…` |
| 59 | `bq27z561.ko` | 311080 | 63 | 0 | `ac8a2368ee69…` |
| 60 | `mca_charge_mievent.ko` | 49760 | 13 | 2 | `c607244fb7d3…` |
| 61 | `mca_platform_cp_class.ko` | 77448 | 17 | 54 | `99edb87efa2d…` |
| 62 | `sc8581_sy6541.ko` | 170248 | 44 | 3 | `06f52d0b538a…` |
| 63 | `pm8941-pwrkey.ko` | 29000 | 36 | 2 | `198c1fcffbef…` |
