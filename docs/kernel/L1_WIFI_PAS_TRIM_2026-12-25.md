# L1 WiFi PAS 确认与 cnss2/PCI 裁剪复算（2026-12-25，主机侧只读）

UNVERIFIED，未组镜像、未碰设备。承接
[L1_WIFI_CLOSURE_2026-12-25.md](L1_WIFI_CLOSURE_2026-12-25.md)（77 件）
与 [L1_WIFI_DT_WPSS_2026-12-25.md](L1_WIFI_DT_WPSS_2026-12-25.md) §3/§5
阻塞 1、3。方法：复用 `scripts/l0-module-closure.py` 依赖边复现
77 件闭包（77 件 / 40,315,306 B 与原文逐字一致），再增删根复算；
CRC/protected 复用 `check-l0-module-set.py` 同口径（fragment-r510928
symvers + 闭包导出、protected 506 / unprotected 8,858、假设 (a)）。

## 1. PAS 两件逐件确认（已证）

| 件 | 在 77 件内 | 说明 |
|---|---|---|
| `mdt_loader` | **在** | vendor_boot，15,872 B，未签名；导入 16，CRC mismatch 0、缺提供方 0、protected 导出/导入交集均 0 |
| `qcom_q6v5_pas` | **不在** | 也不在与 L0 重叠的 49 件内（77 件全表逐件核）；WPSS remoteproc（`qcom,tuna-wpss-pas`）无驱动绑定，整链不成立——DT 文档的担心成立 |
| `qcom_q6v5` | 不在 | 同上 |

## 2. 补入 PAS 闭包增量（已证，静态）

以 `qcom_q6v5_pas` 为根补入，依赖拖入共 **+4 件 / +295,256 B**：
`qcom_q6v5_pas`（122,152 B）、`qcom_q6v5`（110,496 B）、
`qcom_sysmon`（46,432 B）、`qcom_pil_info`（16,176 B），
全 vendor_boot、全未签名。逐件核查：导入 117/55/54/17，
CRC mismatch 0、缺提供方 0、protected 导出交集 0、
导入侧不在 unprotected 0。补后闭包 **81 件 / 40,610,562 B**。

## 3. cnss2/mhi/pci 裁剪复算（已证，静态）

依据 DT 实证（PCIe disabled、icnss2 集成路径），去掉 `cnss2` 根
（其余根不变），闭包 **77 → 71 件 / 38,278,282 B（-2,037,024 B）**，
恰好掉 6 件：`cnss2`、`mhi`、`pci_msm_drv`、`pcie_pdc`、
`cnss_plat_ipc_qmi_svc`、`memory_dump_v2`。即 mhi/pci 两件
只被 cnss2 拖入，剩余闭包内无人依赖被裁件（闭包自洽，
missing_targets 为空）。`cnss_utils`/`cnss_prealloc`/`cnss_nl`
被 icnss2 等保留根依赖，未随裁——与 DT 文档预判一致。

## 4. 裁剪 + 补 PAS 合并口径（推荐 L1 组镜像基线）

**75 件 / 38,573,538 B**（77 - 6 + 4）。全闭包复核：
5,884 条导入，**CRC mismatch 0、缺提供方 0**；protected
导出交集仍仅 rfkill 15 + libarc4 2（签名替代件问题不变，
见闭包文档），其余 73 件交集 0，导入侧不在 unprotected 0。

## 边界

- 静态闭包/CRC/protected 只证符号层可加载性；PAS/TZ 认证接受度、
  glink 对端、WLFW QMI、加载时序、五轨 load 投票、固件五件
  未决、rfkill/libarc4 替代件本体均未证（同前两文档阻塞表）。
- 裁 cnss2 是按本机 DT 的推断性裁剪：若运行时 icnss2 实际
  按名请求 cnss2 服务，须回滚本裁剪（+6 件）再判。
- L0 未通过前不进 L1；探针 NO-GO、UNVERIFIED 禁刷不变。
