# L0 DT 供应商闭包 v3（2026-12-25，主机侧静态）

> UNVERIFIED，禁刷。探针 NO-GO 不变（★备份+异地、绑哈希 RAM-only
> 授权、签名定版未跨）。专有 `.ko` 只入本机产物，不分发、不入研究包。
> 依据 [L0_RUNTIME_PREREQ_2026-12-25.md](L0_RUNTIME_PREREQ_2026-12-25.md) §3/结论 1、3。

## 补入（供应商根 19，闭包新增 26 件）

`scripts/l0-module-closure.py` 新增 `SUPPLIER_ROOTS` +
`--with-suppliers`（供应商根排在 L0 根之前，加载序先注册供应商）；
`scripts/check-l0-module-set.py --with-suppliers` 同步。逐件理由：

| 根 | 理由 |
|---|---|
| `pinctrl-msm`/`pinctrl-tuna` | SoC pinctrl，usb/ufs/i2c 引脚 |
| `gcc-tuna`/`clk-rpmh` | dwc3/ufs/geni 时钟 |
| `rpmh-regulator` | ufs/usb 电源轨 |
| `spmi-pmic-arb`/`qcom-spmi-pmic` | SPMI 总线/PMIC 容器，pwrkey 父总线 |
| `pinctrl-spmi-gpio`/`pinctrl-spmi-mpp` | PMIC gpio/mpp |
| `i2c-msm-geni` | bq27z561/sc8581 父总线 |
| `phy-msm-ssusb-qmp`/`phy-msm-snps-eusb2`/`phy-generic`/`eud` | dwc3 softdep 前置 + USB PHY |
| `icc-rpmh`/`qnoc-tuna` | interconnect 投票/NoC provider |
| `qcom_hwspinlock` | smem softdep 前置 |
| `qcom_scmi_vendor` | qcom_scmi_client softdep 前置 |
| `arm_smmu` | IOMMU，必需性未知（原厂第一阶段 #71），晚加载语义未证 |

依赖拖入 7 件：`mi_power`、`msm_gpi`（geni DMA）、
`icc_bcm_voter`/`icc_debug`/`qnoc_qos`、`iommu_logger`/
`qcom_iommu_util`。OUT 项仍零进入（脚本 OUT 模式零命中）。

**残余**：dwc3 softdep 前置 `phy-msm-snps-hs` 在样本全集不存在
（无 .ko、候选 config `PHY_QCOM_USB_SNPS_FEMTO_V2` 未设），
无法补入，记为未决——可能原厂内建/改名/softdep 残留，须探针判定。

## 闭包与逐件核查

- 闭包 **89 件 / 9,534,904 B**（v2 63 件 +26），全 vendor_boot 副本、
  全未签名；加载序供应商在消费者之前（pinctrl/gcc/i2c/spmi/phy/
  qnoc 均先于对应根，实测）。
- CRC：4,870 条导入对 fragment-r510928 symvers + 闭包导出，
  **mismatch 0、缺提供方 0**；protected（假设 a 保留表）导出交集 0、
  导入侧不在 unprotected 0；vermagic 后缀一致。判定
  `PASS_STATIC_ONLY`（`l0-module-check.json` 在产物目录）。

## initrd v3 / UKI / init 证据面

产物 `artifacts/probe-image-fragment-r510928-v3-suppliers-UNVERIFIED/`
（v2 未覆盖，marker `onyx-probe-3`）：

- initrd 4,580,722 B，SHA256 `a8881c8b…afea10`，140 条目
- UKI 40,804,352 B，SHA256 `bb7795d7…ab55d`，`accept-uki`
  **ACCEPT_STATIC_ONLY**（cmdline 同 v2，含 pstore 双 token）
- init 新增：失败件 deferred 重试一轮（`ok-retry`/`FAIL-retry`）；
  绑定证据 `binding.log` 双快照（t0/t+5s）：`devices_deferred`、
  udc/scsi_host/i2c-dev/power_supply/input 清单、dwc3/ufshc/i2c/spmi
  设备 driver 绑定或 UNBOUND。驻留 ≠ 绑定，计数不作功能证据。

## 剩余阻塞

运行时 FDT 须含 dtbo 合并（ufshc 默认 disabled）；`phy-msm-snps-hs`
去向未知；arm_smmu 晚加载、glink 对端存活、Gunyah、CFI、dummy
供应商兜底均未知，须探针实测。三道门与 NO-GO/UNVERIFIED 不变。
