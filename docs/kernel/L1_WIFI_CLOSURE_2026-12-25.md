# L1 WiFi 闭包与固件供给清单（2026-12-25，主机侧清单核查）

UNVERIFIED，未组镜像、未碰设备。签名工作假设 (a) 保留 protected 表。
方法：复用 `scripts/l0-module-closure.py` 依赖边 + `kmi-real-analysis.py`
ELF 解析；根 = qca_cld3_wcn7750/cfg80211/mac80211/cnss2/icnss2/
cnss_utils/cnss_prealloc/cnss_nl/wlan_firmware_service/rmnet_wlan。

## 模块闭包

- 闭包 **77 件 / 40,315,306 B**（qca_cld3_wcn7750 单件 19.9 MB，
  ipam 6.2 MB，cfg80211/mac80211 各约 2.3 MB）。
- 与 L0 v3 的 89 件重叠 49 件；**L1 增量 28 件 / 34,968,546 B**：
  cfg80211、mac80211、qca_cld3_wcn7750、cnss2、icnss2、cnss_nl、
  cnss_prealloc、cnss_utils、cnss_plat_ipc_qmi_svc、
  wlan_firmware_service、mhi、pci_msm_drv、pcie_pdc、gsim、ipam、
  rmnet_wlan、rmnet_core、rmnet_ctl、rmnet_mem、usb_f_gsi、
  mdt_loader、memory_dump_v2、qcom_aoss、qcom_ramdump、
  qcom_va_minidump、smem_mailbox、rfkill、libarc4。
- cfg80211/mac80211 取 vendor_boot 副本（源偏好序），全闭包仅
  rfkill/libarc4 两件为 system_dlkm 签名件，其余 vendor 未签名。
- rmnet/ipam/usb_f_gsi 是 rmnet_wlan 依赖拖入（IPA 数据通路）；
  若 L1 只需 STA 基本联网，可评估去掉 rmnet_wlan 根，增量随之缩小，
  未在本清单裁剪。

## CRC / protected（假设 a）

- 6,410 条导入对 fragment-r510928 symvers + 闭包导出：
  **CRC mismatch 0、缺提供方 0**。
- protected 导出交集：仅 rfkill 15 + libarc4 2（即 NZ 的
  unsigned→signed 暴露面）；其余 75 件交集 0，导入侧不在
  unprotected 为 0。
- 结论：原厂签名 rfkill/libarc4 在假设 (a) 下会被拒载
  （降级身份导出 protected 符号），必须用候选自建替代件。

## rfkill/libarc4 替代衔接（已证，静态）

- 候选 config：`CONFIG_RFKILL=m`、`CONFIG_CRYPTO_LIB_ARC4=m`、
  `CONFIG_CFG80211` 未设（cfg80211 用 vendor 件，不自建）。
- cfg80211 实际导入 rfkill 7 符号（alloc/blocked/destroy/register/
  resume_polling/set_hw_state_reason/unregister），候选 rfkill
  导出 8 符号，**7/7 覆盖**且 CRC 与原厂相等；缺的 7 个
  （find_type/led_trigger/pause_polling/set_* 等）闭包内无人导入。
- mac80211 导入 libarc4 两符号，候选 **2/2 覆盖**，CRC 相等。
- 边界：候选 .ko 本体未验存在/签名尾/可加载（同 OJ 口径）；
  同名模块 precedence 未验，组镜像时须只放替代件、不放原厂件。

## 固件供给（NON-HLOS image/wcn7750/，LM/LQ 口径）

已供给：bd_o10u.elf（本机预期，推断）、bdwlan.elf/phy_ucode.elf
（AMBIG，取 wcn7750 件、kiwi 禁用）、aux_ucode.elf、bdwlan.bin、
regdb_xiaomi.bin、wpss.mdt + 12 分段（LQ 完整）、
WCNSS_qcom_cfg.ini（vendor symlink）。
persist-only：wlan_mac.bin（读本机 persist，不打包分发）。
未决五件（ONYX-UNRESOLVED-AFTER-MERGED，六源无同名）：
wcn7750/athwlan.bin、wcn7750/athsetup.bin、wifi_module_param.ini、
config.ini、qdss_trace_config.cfg——可能运行时生成/他源/字符串
残留，未证；athwlan 若为真请求则 L1 阻塞，须运行时或字符串
上下文定性。gl/in board 件与 kiwi 件禁用不变。

## 阻塞汇总

1. athwlan/athsetup 等五件未决（最大未知，可能只是字符串残留）。
2. WPSS 远程处理器加载链（cnss2/icnss2 + PAS + glink 对端）
   运行时未证；DT 节点/电源轨供应商闭包未按 L0 方法核。
3. 候选 rfkill/libarc4 .ko 本体与 precedence 未验。
4. 用户空间：wpa_supplicant/hostapd、regdb、MAC 地址来源未定。
5. L0 未通过前不进 L1（冻结口径不变）；探针 NO-GO 不变。
