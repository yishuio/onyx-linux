# 晨间总结（2026-12-25，主机侧）

探针 **NO-GO**，全部产物 UNVERIFIED 禁刷。L0 未通过前不进 L1。

## 昨夜/今晨进展

- **KMI FAIL-5 清零**：官方 clang r510928 重建 stock/fragment 两版
  3905/3905、kmi-check 6344/6344；fragment Image 构建、CFI 配置与
  原厂一致，探针 UKI v1→v3（L0 闭包 63→供应商闭包 89）静态验收过。
- **★备份大半齐**：A 集 7/7 整镜像只读采集+哈希复算过，加密异地
  快照已上用户 Drive 私有并回读对账；B 集仅哈希登记，userdata
  核心集约 4.89 GiB 仅清单、内容未采（移动数据耗流量，等 WiFi）。
- **L1 WiFi 三文档**（静态，未组镜像）：闭包 77 件→裁 cnss2/PCI
  噪声 6 件+补 PAS 4 件，推荐基线 **75 件 / 38,573,538 B**，
  5,884 条导入 CRC mismatch 0、protected 交集仅 rfkill/libarc4；
  本机是 icnss2 集成路径非 cnss2/PCI（PCIe disabled 实证），
  WPSS 加载链结构已证、运行时未证。依据
  [L1_WIFI_CLOSURE_2026-12-25.md](kernel/L1_WIFI_CLOSURE_2026-12-25.md)、
  [L1_WIFI_DT_WPSS_2026-12-25.md](kernel/L1_WIFI_DT_WPSS_2026-12-25.md)、
  [L1_WIFI_PAS_TRIM_2026-12-25.md](kernel/L1_WIFI_PAS_TRIM_2026-12-25.md)。

## 三门与残余

1. **候选 KMI**：CRC 层闭合。残余：签名三选一定版（现工作假设
   (a) 保留 protected 表，30 个 system_dlkm 降级模块拒载；
   sign-file 合成验证已过，(c) 重签文件层可行）、CFI/运行时可加载未验。
2. **★备份+异地**：A 集+异地完成。残余：B 集内容用户侧加密备份、
   userdata 核心集内容未采；备份成立不等于恢复已证。
3. **探针授权**：授权包+P-04 两段式顺序已冻结（FD 零外接先行、
   UKI 登记 USB 介质自动执行），绑哈希单独授权未给。

L1 残余（不阻塞 L0）：athwlan/athsetup 等固件五件未决、PAS/TZ
接受度、五轨 load 投票、rfkill/libarc4 替代件本体、用户空间
wpa_supplicant/regdb/MAC。

## 待用户拍板

1. **签名定版**：推荐分阶段——探针/L0 选 (a) 保留表，L1/L2 前
   再定 (b) 清表/(c) 重签且优先评估 (c)。
2. **B 集**：persist/modemst 等内容由用户加密存自有介质后对账
   （内容不进 VM）；未勾选则 ★未齐。
3. **userdata**：等 WiFi/USB 时采核心集 4.89 GiB 加密存 VM，
   不走移动数据中继。
4. **探针两段授权**：每段绑定哈希单独授权（FD img
   `64ae5dd9…31178`、UKI v3 `bb7795d7…ab55d`），且在 ★齐后。
