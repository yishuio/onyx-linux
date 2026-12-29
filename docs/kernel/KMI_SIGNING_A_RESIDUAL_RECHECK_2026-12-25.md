# KMI 签名 (a) 残余清单复核（2026-12-25，主机侧静态）

> UNVERIFIED，禁刷。签名 (a) 保留 protected 表已于 2026-12-25
> 09:49 Asia/Shanghai 用户定版（探针/L0 范围，DECISION_LOG）；
> 本复核只对账残余清单，未碰设备、未改构建、未重签。
> 依据 [SIGNING_DECISION_OE_2026-12-24.md](SIGNING_DECISION_OE_2026-12-24.md)、
> [PROTECTED_INTERSECTION_NZ_2026-12-24.md](PROTECTED_INTERSECTION_NZ_2026-12-24.md)、
> [L0_CLOSURE_RECHECK_2026-12-25.md](L0_CLOSURE_RECHECK_2026-12-25.md)。

## 已闭合（静态层）

- KMI CRC：r510928 stock/fragment 均 3905/3905、kmi-check
  6344/6344 PASS，fragment layout-neutral；只关工具链口径。
- 两表入档：protected 506 / unprotected 8,858，两变体逐字节
  相同（`protected-intersection-nz.json`，`runtime_validated=false`）。
- 交集定版：protected ∩ unsigned 导出 = 0（vendor 面零命中）；
  protected ∩ 降级 signed = 340（30 个 system_dlkm 模块）；
  导入面 22（18 测试 + bluetooth/9pnet_fd/rtl8150）。
- L0 代价零：89 件闭包 protected 导出/导入交集双向 0、全
  vendor_boot 未签名，复算与 v3/v4/v5 staging 一致；30 模块
  拒载清单不在 L0 IN 面，探针日志见拒载不判失败（预期行为）。
- 配置同口径：fragment `MODULE_SIG_PROTECT=y`、`CFI_CLANG=y`
  （PERMISSIVE 关）、`LTO_NONE=y`、`SHADOW_CALL_STACK=y`，
  与 stock 一致；`MODULE_SIG_FORCE` 未设，unsigned vendor
  件不因签名本身被拒。

## 残余清单（(a) 下未关闭）

1. **运行时拒载未验**：340/22 面为静态求交预期，-EACCES、
   taint、日志文案须探针/L0 实测；CFI 与运行时可加载同未验，
   静态全绿不构成加载证据。
2. **30 模块拒载为长期清单**：蓝牙原样链（bluetooth 54 +
   btbcm/btqca/hci_uart）、CAN/802.15.4/TIPC/PPP/L2TP/9p、
   USB 网卡/串口、virtio_pci、kunit 等在 (a) 下不可原样
   加载；换样本/OTA 后须重跑 NZ 交集，不得沿用旧清单。
3. **L1 替代件未落体**：rfkill 15 + libarc4 2 是 unsigned→
   signed 仅有提供方；候选替代符号覆盖已静态证（cfg80211
   7 符号、mac80211 2/2，CRC 相等），但候选 .ko 本体与
   precedence 未验，L1 前须补。
4. **L2 蓝牙靠自建绕行**：btqca/hci_uart 草案静态通过、
   load_uA=0 TODO 阻塞启用；原厂 bluetooth 另卡导入面
   `device_find_any_child`，(a) 下不恢复。
5. **(b)/(c) 决策保留至 L1/L2 前**：(b) 清表仍留 22 导入面、
   蓝牙不全恢复，连 unprotected 一并清须独立明示；
   (c) sign-file 往返仅文件层合成验证（剥尾无损、须先剥尾、
   双登记），keyring 信任/密钥保管/流水线未定，未定版。
6. **R-064 残余维持**：定版关闭的是探针/L0 范围三选一，
   运行时与 L1/L2 面仍开放；不得称签名门全关闭。

## 边界

三门不变：①KMI CRC 闭合 + 签名 (a) 定版，残余运行时；
②★残余 userdata 核心集；③探针第一段已授权待主机执行、
第二段未授权（绑 v4 哈希）。探针 NO-GO、UNVERIFIED 禁刷；
文档待下批批量记账入包。
