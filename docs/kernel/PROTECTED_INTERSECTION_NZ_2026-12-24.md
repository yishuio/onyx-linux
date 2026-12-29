# ONYX-LINUX：候选 protected/unprotected 表计数与交集核查 NZ（2026-12-24，主机侧只读）

- 范围：ACK r15 候选构建（stock/fragment 两变体）的生成表
  `gki_module_protected_exports.h` / `gki_module_unprotected.h`、候选
  `Module.symvers.stock` / `Module.symvers.fragment`，与原厂样本导出集
  （4189 unsigned / 351 signed 降级）及 3905 required-from-kernel 集求交。
  **未碰设备、未改共享看板、未应用任何 patch**；产物仅符号名/计数/哈希。
- 工具：[`scripts/check-protected-intersection-nz.py`](../../scripts/check-protected-intersection-nz.py)
  （214 行，SHA256 `9c6cd632…bb6cd`，合成自测 4/4 PASS，实跑 exit 0）；
  结果 [`artifacts/kmi-candidate-2026-12-24/protected-intersection-nz.json`](../../artifacts/kmi-candidate-2026-12-24/protected-intersection-nz.json)
  （SHA256 `546469de…0167b`，含 340 命中全清单与全部输入哈希）。
- 前置：[PROTECTED_SIGNING_2026-12-24.md](PROTECTED_SIGNING_2026-12-24.md)
  §6 的验收追加项——两张生成表条数/交集入档。本篇关闭其中可离线关闭的
  部分；签名三选一仍未定版、不得默认，运行时拒载仍须探针。

## 1. 一句话结论

两变体两表逐字节相同：**protected 506 条、unprotected 8858 条**。
**protected ∩ 4189 unsigned = 0**——vendor unsigned 模块（含 cfg80211/
mac80211）导出面零命中，保留 protected 表不会因导出保护拒载 vendor 模块；
**protected ∩ 351 降级 signed = 340**——换钥降级后若加载原厂 system_dlkm
模块，30 个模块（bluetooth 54、can-dev 34、kunit 32、usbnet 32 等）将因
`exports protected symbol` 被拒（-EACCES），仅 zsmalloc 的 11 个 `zs_*`
不在表内。导入侧：3905 required 中 3883 在 unprotected 表内，余 **22 个
导入方全部是 signed 模块**（多为 `*_test`），vendor unsigned 导入全覆盖；
该 22 个在降级加载时另构成导入侧 -EACCES 面。

## 2. 表来源与生成机制（源码依据）

| 表 | 来源 | 生成 |
|---|---|---|
| protected（506） | 树内单文件 `android/abi_gki_protected_exports_aarch64`（506 行，SHA256 `a5e3a744…10d1`） | `kernel/module/Makefile` 通配纳入，`gen_gki_modules_headers.sh` 排序去重生成头 |
| unprotected（8858） | `android/abi_gki_aarch64` + `abi_gki_aarch64_*` 共 33 个厂商符号清单的并集（`include/config/abi_gki_kmi_symbols`，SHA256 `b40cbff2…f8cf`） | 同上脚本排序去重生成头 |

- **unprotected 表不是 TRIM whitelist**：候选 config 的
  `CONFIG_UNUSED_KSYMS_WHITELIST` 指向 `onyx-required-3905-whitelist.txt`
  （6344 条 = required-imports 全集，SHA256 `6eec1629…4f83`），只决定
  `TRIM_UNUSED_KSYMS` 裁剪面；unprotected 表由上述 33 清单并集生成，
  与 whitelist 无关。两变体 config 均 `MODULE_SIG=y`、
  `MODULE_SIG_PROTECT=y`、`MODULE_SIG_ALL=y`、`TRIM_UNUSED_KSYMS=y`。
- 两道检查的启用条件（`kernel/module/gki_module.c`）：均以
  `NR_UNPROTECTED_SYMBOLS != 0` 为总开关——本候选 8858 条，两道检查
  **均启用**。清空 unprotected 表会同时关闭导入保护与导出保护；
  只清空 protected 清单只关导出保护，导入保护（§4 的 22 个）仍在。
- 检查语义（`kernel/module/main.c`）：导出侧 `verify_exported_symbols`
  对 `!sig_ok` 模块导出 protected 符号返回 -EACCES；导入侧 unsigned
  模块只能解析 unsigned 模块导出或 unprotected 表内符号，否则 -EACCES。

## 3. 计数与交集（stock = fragment，下表两变体同值）

| 项 | 计数 |
|---|---|
| protected 表 | 506（唯一 506） |
| unprotected 表 | 8858（唯一 8858） |
| protected ∩ unprotected | 177 |
| **protected ∩ unsigned 4189** | **0** |
| **protected ∩ signed 降级 351** | **340**（受影响模块 30 个，见 §5） |
| signed 中不在 protected | 11（恰为 `zs_*` 全集） |
| unprotected ∩ unsigned 4189 | 11（恰为 `zs_*` 全集） |
| unprotected ∩ signed 351 | 188 |
| required-from-kernel 3905 ∩ unprotected | 3883（余 22，见 §4） |
| required-from-kernel ∩ protected | 0 |
| 候选 Module.symvers ∩ protected | 266（stock 4183 / fragment 4229 条中；27 个候选模块提供方） |
| 候选 Module.symvers ∩ unprotected | stock 3998 / fragment 4016 |
| 候选 vmlinux.symvers ∩ protected | 0（stock 3907 / fragment 3937 条） |
| 候选 vmlinux 不在 unprotected | stock 22（即 §4 的 22 个）/ fragment 34（多 12 个 fragment 新增导出） |

注：候选自建模块导出 266 个 protected 符号本身不构成问题——它们以候选
密钥签名（`MODULE_SIG_ALL=y`）时是 signed 身份；问题只在原厂 system_dlkm
模块换钥降级为 unsigned 后导出同名 protected 符号。

## 4. 导入侧 22 个：required 不在 unprotected 表

`__hw_addr_sync_dev`、`clk_has_parent`、`clk_hw_init_rate_request`、
`clk_set_rate_range`、`dev_addr_add`、`dev_addr_del`、`dev_uc_add_excl`、
`device_find_any_child`、`fat_time_fat2unix`、`fat_time_unix2fat`、
`hid_is_usb`、`input_get_poll_interval`、`input_get_timestamp`、
`input_grab_device`、`input_match_device_id`、`input_release_device`、
`input_set_poll_interval`、`input_setup_polling`、`kernel_read`、
`kernel_write`、`rtc_month_days`、`usb_check_int_endpoints`。

脚本解析 632 个 canonical 样本模块 `__versions` 实测：这 22 个的导入方
**全部为 signed 模块**，无一 unsigned 导入方——故 vendor unsigned 模块的
kernel 导入面被 unprotected 表全覆盖，原厂与候选口径一致。导入方构成：
`clk_test`/`dev_addr_lists_test`/`fat_test`/`hid-uclogic-test`/
`input_test`/`lib_test` 等测试模块占 18 个；非测试 4 个为
`bluetooth.ko`（`device_find_any_child`）、`9pnet_fd.ko`
（`kernel_read`/`kernel_write`）、`rtl8150.ko`（`usb_check_int_endpoints`）。
降级后若加载这些模块，导入侧另报 `Protected symbol: … (err -13)`。

## 5. 导出侧受影响降级模块（30 个，340 符号）

bluetooth 54、can-dev 34、kunit 32、usbnet 32、virtio_pci_modern_dev 18、
l2tp_core 17、ieee802154 16、rfkill 15、ppp_generic 11、usbserial 11、
virtio_pci_legacy_dev 11、btbcm 8、mac802154 8、ptp 8、mii 7、6lowpan 6、
9pnet 6、slhc 6、wwan 6、btqca 5、can 5、pppox 5、cdc_ether 4、tipc 4、
hci_uart 3、pps_core 3、libarc4 2、r8152 1、regmap-ram 1、regmap-raw-ram 1。
（96 个 signed 模块中 31 个有导出，30 个命中；唯一不命中者为 zsmalloc。）
全清单见结果 JSON `protected_hit_downgraded_modules` 与
`protected_intersect_signed_downgraded`。

## 6. 对签名三选一的含义（不代选）

- **(a) 保留 protected 表**：vendor 面已证零命中，代价集中在 system_dlkm
  降级模块——30 个模块不可原样加载（或须以候选自建模块/内建替代，
  候选 symvers 已含 266 个 protected 导出）。另 22 个导入面同理。
- **(b) 清空 protected 清单**：只关导出保护，340 面消失，但 §4 的 22 个
  导入面仍在（除非同时清空 unprotected，那等于整体关闭 KMI 身份保护，
  安全含义更大，须明示区分）。
- **(c) 候选密钥重签 system_dlkm**：恢复 signed 身份，340 导出面与 22
  导入面同时消失；改动专有二进制、仅本机使用不分发。vendor 面本就零
  命中，不受影响。

## 7. 输入哈希（SHA256 前 16，全量见结果 JSON）

| 输入 | 字节 | SHA256 前 16 |
|---|---|---|
| build-stock protected 头 | 12505 | `374a730a8c477347` |
| build-stock unprotected 头 | 249157 | `4f97b1e41975c6e5` |
| build-fragment 两头 | 同上 | 与 stock 逐字节相同 |
| protected 源清单 | 10183 | `a5e3a74473c92588` |
| unprotected 并集输入 | 213463 | `b40cbff21f515e6f` |
| Module.symvers.stock | 243872 | `caea8977413a8bed` |
| Module.symvers.fragment | 246598 | `eb5ff734b496541d` |
| vmlinux.symvers.stock | 224287 | `463e4723448ea263` |
| vmlinux.symvers.fragment | 226025 | `8eb324fff87586d6` |
| config.stock / config.fragment | 211445 / 211666 | `490189c2ec3607ad` / `ace0986d5c391b95` |
| vendor-exports.symvers（4189+351） | 342547 | `26c115f188fad1ae` |
| required-from-kernel.symvers（3905） | 260746 | `aa0a56b7de9b2dab` |

## 8. 边界

- 证据等级：离线样本 + 候选构建产物静态求交；运行时拒载/taint/日志
  仍须 RAM-only 探针，探针 NO-GO、产物 UNVERIFIED 禁刷不变。
- 本篇不关闭 KMI 门：候选 symvers 另有 5 个 icc 符号 CRC mismatch
  （`compare3905.{stock,fragment}.json`），与本表核查独立，须另行归因。
- R-064 残余：由「两表未核」收窄为「三选一未定版 + 运行时未验」；
  交集数据已入档，决策仍须显式记录，不得默认。
- 索引/回归接线/研究包登记待集成线。
