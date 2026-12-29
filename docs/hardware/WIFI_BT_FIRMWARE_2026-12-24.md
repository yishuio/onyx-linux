# WiFi/蓝牙固件清单离线核对（并行线 J，2026-12-24）

- 证据等级：同版本官方样本 `OS3.0.303.0.WOLCNXM` 离线实测（`firmware/PROVENANCE.md` 六步核验）；与本机逐字节等同未证（U1）。未碰设备、未运行包内脚本、专有二进制不分发，本文只记文件名/大小/SHA256。
- 方法：super sparse 直抽 `vendor_a`（1,760,661,504 B，SHA256 `8308f0bb…f777`）/`odm_a`（1,620,733,952 B，`6de9e5c1…ff1`）→ EROFS 只读提取；tgz 流式选择性抽 `BTFM.bin`/`MODEM-FW.bin`/`NON-HLOS.bin`（FAT16 镜像）→ 自写 `scripts/fat-manifest.py` 清单+逐文件哈希。清单产物：`artifacts/wifi-bt-2026-12-24/{bt-firmware,wcn7750}-manifest.tsv`。

## 1. 固件不在 vendor：三处挂载点（fstab 实证）

`vendor/etc/fstab.qcom`：`modem`→`/vendor/firmware_mnt`、`modemfirmware`→`/vendor/modem_firmware`、`bluetooth`→`/vendor/bt_firmware`（均 vfat ro slotselect）。vendor_a 内 `bt_firmware/`、`firmware_mnt/` 为空挂载点；`firmware/wlan/qca_cld/` 下只有符号链接（见 §2）。即 Linux 侧要复现 WiFi/BT，必须能只读挂载 modem/bluetooth 分区或离线拷贝其 `image/` 内容——**不能只打包 vendor**。

| 镜像 | 大小 B | SHA256 | 内容 |
|---|---|---|---|
| `BTFM.bin`（bluetooth 分区） | 1,667,072 | `cd1a99f1bb8549650287ca063d5c4078d47db74a5365dc784c0e7a5a3837b656` | BT 固件 67 文件/1,130,321 B |
| `NON-HLOS.bin`（modem 分区） | 127,922,176 | `ff72a09a74eb0f1303ff8f0e6f34138683b5f9f5658d27dcb1a1ebc5813112f4` | `image/wcn7750/` 106 文件/21,015,226 B + kiwi 等 |
| `MODEM-FW.bin`（modemfirmware） | 133,451,776 | `033972a3744470d00210c0d8faaee0e83234b2b6c36a48d63c048ea62d5a1dc4` | modem mcfg 配置，无 WLAN/BT 固件 |

## 2. WiFi（WCN7750）

### 2.1 vendor 侧：只有配置与 MAC 链接
- `firmware/wlan/qca_cld/{wcn7750,kiwi_v2,peach,peach_v2,qca6750}/` 五套并存（多平台共用 vendor 镜像），每套仅两条链接：`WCNSS_qcom_cfg.ini`→`/vendor/etc/wifi/<平台>/WCNSS_qcom_cfg.ini`、`wlan_mac.bin`→**`/mnt/vendor/persist/wlan/wlan_mac.bin`**。onyx 应取 `wcn7750` 套；其 ini 7,911 B，SHA256 `48813c834e7ff17661140f017d25a142e926274859df6a77dc65fb41b0a3ae58`，含 `gEnable2x2=1`、`BandCapability=3`（原文照录，不推断规格）。
- MAC 来源实证为 persist 只读文件（与 yupei 方法一致）；`init.target.rc` 建 `/mnt/vendor/persist/wlan`，`init.qcom.rc` 另有 `/persist/WCNSS_qcom_wlan_nv.bin` chown 记录。**禁止写 persist**；DMS 依赖仍未知，手机侧是否另有 modem 参与未证。
- 模块侧字符串实证：`qca_cld3_wcn7750.ko`（19,904,576 B，vermagic 6.6.57；交接记录 12,533,760 B 与样本不符，以样本为准并记差异）请求 `wlan/qca_cld/wcn7750/{WCNSS_qcom_cfg.ini,wlan_mac.bin}`；`icnss2.ko` 请求 `bdwlan.bin`、`regdb_xiaomi.bin` 并管 WPSS remoteproc；`cnss2.ko` 另有 amss/qwlan/otp/utf 等通用名（多平台共用模块，不代表 onyx 实际请求）。

### 2.2 modem 侧：`image/wcn7750/` 全集（106 文件）
- WPSS 固件：`wpss.mdt`（4,844 B，`adafc12f…0d`）+ `wpss.b00–b10,b12`（无 b11）+ `wpss.qdb`；最大段 `wpss.b06` 6,969,463 B。
- 板级校准：`bdwlan.bin` + `bdwlan.b01–b25`（缺 b1e）+ `bdwlan.e01–e1d` 共 74 个 bdwlan*，多为 123,600/125,352 B 且大量同哈希（区域变体占位）；另有 ELF 形态 `bd_o10u.elf`（125,364 B，`fcb649ec…90`）、`bd_o10ugl.elf`、`bd_o10uin.elf`（o10u=onyx 平台名，gl/in 为区域变体推测）及 o9/p82 他机板文件并存——**选错板文件是校准风险，Linux 侧须按 o10u 区域选**，选择机制（hwid/区域属性）未核。
- 其余：`Data.msc` 1,681,178 B、`aux_ucode.elf`、`phy_ucode.elf`、`regdb.bin`/`regdb_xiaomi.bin`（各 24,278 B，哈希不同）、qdss trace cfg×2。
- 同镜像另有 `image/kiwi/` 77 文件/22,605,044 B（amss.bin 等，另一 WLAN 平台，与 vendor kiwi_v2 配置对应）——onyx 不应加载，列为共用镜像噪声。

## 3. 蓝牙（orne，BTFM `image/` 67 文件）

- **orne 1.0 套**：`ornbtfw10.mbn` 133,803 B（`273bc902…d9d`）、`ornbtfw10.tlv` 121,827 B（`65b92728…f70`）、`ornbtfw10.ver` 43 B、`ornnv10.bin` 9,928 B（`fcb7afd5…230`）。镜像内版本串实证：`Patch Release PF=WCN7750ROM=0100 BUILD=BTFW.ORNE.1.0.0-00178-PATCHZ-1.119460.2_DEF`。
- **hmt 2.0 套并存**：`hmtbtfw20.tlv` 275,132 B、`hmtbtfw20.ver`、`hmtnv20.bin` + 60 个 `hmtnv20.b*` 区域 NV 变体；版本串 `PF=WCN7850ROM=0200 BUILD=BTFW.HAMILTON.2.0.1-00450-PATCHZ-1`——**Hamilton/WCN7850 固件，onyx 禁用**（与既有「hmt*20 使芯片复位」警告一致，本次为样本实证并存）。
- 模块侧：`btpower.ko` depends `cnss_utils,qcom_aoss,pinctrl-msm,rfkill`；system_dlkm `btqca.ko` 固件名模板含 `qca/hmtbtfw%02x.tlv` 等通用族，无 orn 模板——主线/厂商 btqca 按 ROM 版本推导请求名时须映射到 orn*10（yupei 链接法），onyx UART 路径与 BD 地址来源（persist `bluetooth/.bt_nv.bin` 类）仍待本机只读采集，禁止照抄 yupei 参数。
- vendor 属性：`ro.vendor.bluetooth.btconfigstore=false`、A2DP offload/LE Audio 等开启（build.prop 原文）；`persist.vendor.qcom.bluetooth.soc` 在样本 vendor 内未检索到（可能为运行时/persist 属性），orne 身份以 BTFM 版本串+FDT 既有记录为准。

## 4. 结论与未关闭

- 关闭：固件清单待核对项（DRIVER_MATRIX §3.5/3.6）——位置、文件名全集、大小、哈希、MAC persist 路径、orn/hmt 并存实证均已落档；Linux 镜像须含 modem `image/wcn7750/` + bluetooth orn*10 + `etc/wifi/wcn7750/WCNSS_qcom_cfg.ini`，且 persist 只读。
- 未关闭：bd 板文件选择机制、WPSS 加载顺序在 onyx 的实际行为、蓝牙 UART/地址、DMS 依赖、U1 本机等同；功能验证为零，L1 WiFi/L2 蓝牙判定不变。
