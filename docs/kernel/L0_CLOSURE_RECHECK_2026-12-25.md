# L0 89 件闭包复算复核（2026-12-25，主机侧静态）

> UNVERIFIED，禁刷。探针 NO-GO 不变：第一段 FD 已授权待主机执行、
> 第二段 UKI 未授权（绑 v4 哈希）。本复核只重跑主机侧闭包与静态
> 检查，未碰设备；依据
> [L0_SUPPLIER_CLOSURE_V3_2026-12-25.md](L0_SUPPLIER_CLOSURE_V3_2026-12-25.md)。

## 复算一致

- `scripts/l0-module-closure.py --with-suppliers`：25 根（供应商 19 +
  L0 根 6），闭包 **89 件 / 9,534,904 B**，`problems`、
  `missing_targets`、`out_incidental`、`variant_modules` 均空；
  watch 拖入仍 `repeater`/`redriver`/`wcd_usbss_i2c` 三件。
  自测 20/20 PASS。
- `scripts/check-l0-module-set.py --with-suppliers`：
  `PASS_STATIC_ONLY`，89 件 / 9,534,904 B，`bad_modules` 空；
  导入合计 **4,870**、导出 1,247，CRC mismatch 0、缺提供方 0；
  protected 表 506 / unprotected 8,858，protected 导出交集 0、
  导入侧命中 0；89 件全 vendor_boot 副本、全未签名，vermagic
  单形态（`6.6.57-android15-8-gec8b9cedb7ab-4k … aarch64`）
  后缀 89/89 OK。
- 与登记逐件一致：v3/v4 产物 `l0-module-check.json` 的
  `load_order` 与 `modules` 与本次复算完全相同；v3/v4/v5 草案
  staging 均为 89 件 `.ko` / 9,534,904 B。v5 双钥草案未替换
  v4 授权绑定，闭包口径三版一致。
- 加载序供应商先于消费者抽查全过：pinctrl_tuna/gcc_tuna/
  phy_msm_ssusb_qmp 先于 dwc3_msm，i2c_msm_geni 先于
  bq27z561，spmi_pmic_arb 先于 pm8941_pwrkey，
  qnoc_tuna/arm_smmu 先于 ufs_qcom（位置序号见复算输出）。

## 残余不变

符号闭包 ≠ DT 供应商闭包：运行时 FDT 须含 dtbo 合并
（ufshc 默认 disabled）；`phy-msm-snps-hs` 仍不在闭包
（原厂出货即无、实机 HS PHY 已在闭包，接受缺失口径不变）；
arm_smmu 晚加载、glink 对端、Gunyah、CFI、dummy 供应商兜底
均未证。静态全绿不构成运行时可加载/绑定证据，须探针实测；
三门与 NO-GO、UNVERIFIED 禁刷不变。
