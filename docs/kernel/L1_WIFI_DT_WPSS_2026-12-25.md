# L1 WiFi DT 供应商闭包与 WPSS 加载链（2026-12-25，主机侧只读）

UNVERIFIED，未组镜像、未碰设备。承接
[L1_WIFI_CLOSURE_2026-12-25.md](L1_WIFI_CLOSURE_2026-12-25.md) 阻塞 2
（DT 节点/电源轨供应商闭包未按 L0 方法核）与阻塞 1（固件五件未决）。
方法：只读解析 ★备份的本机 `vendor_boot_a.img` 基座 FDT（取较大一份，
3354 节点）与 `dtbo_a.img`（单 entry，1682 节点），复用
`scripts/parse-bt-vreg-dt.py` 的 FDT 解析器；模块侧只查
`firmware/ko-manifest.tsv` 与样本 .ko 字符串存在性，不转录专有内容。
证据分级：**已证**＝DT/清单直接读出；**推断**＝命名/结构对应推出；
**未知**＝运行时或本机取值未采集。

## 1. 节点与 status（已证）

| 节点 | 位置 | compatible | status |
|---|---|---|---|
| `qcom,wcn7750`（icnss 主节点） | dtbo `fragment@68/__overlay__` → `/soc` | `qcom,wcn7750`，`wcn-hw-version="wcn7750"` | 无 status 属性（默认启用） |
| `qcom,icnss-direct-link` | dtbo `fragment@68` | `qcom,icnss-direct-link` | 无 status |
| `remoteproc-wpss@97000000` | 基座 `/soc` | `qcom,tuna-wpss-pas`，`firmware-name="wcn7750/wpss.mdt"` | `ok` |
| `qcom,smp2p-wpss` | 基座 + dtbo fragment@68 增补 wlan-1/2/3 in/out 子节点 | `qcom,smp2p`，remote-pid 13 | 无 status |
| `glink-edge`（label `wpss`） | remoteproc-wpss 子节点，含 `qcom,wpss_qrtr` 通道 | — | 无 status |
| `bt_tuna` | dtbo `fragment@64` | `qcom,wcn7750-bt`（L2，见 LR 文档） | 无 status |
| `pcie@1c00000` / `pcie0_msi` | 基座 | `qcom,pci-msm` / `qcom,pci-msi` | **disabled** |

关键判定（已证+推断）：PCIe 在基座即 disabled，基座无 cnss compatible
节点——onyx 的 WiFi 不是 cnss2/PCI 路径，而是 **icnss2 集成路径**
（`qcom,wcn7750` + WPSS remoteproc）。L1 闭包根里的 cnss2/mhi/
pci_msm_drv/pcie_pdc 因此大概率是共用模块噪声而非本机必需件，
裁剪可显著缩小增量；但 cnss_utils/cnss_prealloc 等被 icnss2 依赖的
件不能随之去掉，须按依赖边复算（未在本线做）。

## 2. DT 供应商闭包（已证，fixup/phandle 解析）

`qcom,wcn7750` 的供应商引用全部可解析，无悬空 fixup：

- **电源轨 5 路**（rpmh-regulator，`__fixups__` 解析）：
  vdd-1.2-io→L2G、vdd-1.3-rfa→S2B、vdd-1.8-io→L3G、vdd-1.8-xo→S1B、
  vdd-cx-mx→S3B，各带 `-config [min,max,0,0,0]`（load 全 0，
  与蓝牙八轨同一口径，投票值未知、阻塞照抄启用）。
- **WPSS remoteproc 供应商**：clocks `xo`→`qcom,tuna-rpmh-clk`
  （rsc drv@2 clock-controller）；cx/mx-supply→rpmh cxlvl/mxlvl
  level 节点；`qcom,qmp`→`qcom,aoss-qmp`（power-controller@c300000）；
  memory-region→`wpss_region@97000000`（25 MiB，no-map）；
  中断 wdog/fatal/handover/ready/stop-ack/shutdown-ack 六路。
- **icnss 主节点其余引用**：`qcom,rproc-handle`→remoteproc-wpss；
  `qcom,wlan-msa-fixed-region`→`wlan_msa_region@a6400000`（12 MiB）；
  iommus→apps-smmu（SID 5120）+ iommu-group（direct-link 同组）；
  interconnects→pcie_noc（`pcie_to_memnoc`/`memnoc_to_ddr` 两路，
  名字带 pcie 但 PCIe 本体 disabled，推断为共用命名）；
  pinctrl sw_ctrl→gpio80 `wcn_sw_ctrl`（fragment@63/67 两份同名
  mux，cnss/icnss 各一份）；`wlan-en-gpio=35`（与蓝牙 wl-reset
  同脚）、`sw-ctrl-gpio=80`、`dev/host-sol-gpio=32/132`；
  smem-states 三路（wlan / soc-wake / ep-powersave）；
  `tsens="sys-therm-3"`；`qcom,fw-prefix` 为空串。
- **基座供应商节点 status**：rpmh-clk、aoss-qmp、ipcc、apps-smmu
  均无 status（默认启用）；gpi-dma 为 `ok`。无一 disabled，
  即 DT 层不缺供应商节点，缺的是对应驱动件是否入闭包（见 §3）。

与 L0 v3 供应商闭包对照（推断）：pinctrl-tuna/gcc-tuna/clk-rpmh/
rpmh-regulator/icc-rpmh/qnoc-tuna 已在 v3 89 件内，WiFi 五轨与
xo 时钟的供应商驱动大概率已被 L0 覆盖；新增面主要是
remoteproc/PAS、smp2p、glink/qrtr、aoss-qmp 四组。

## 3. WPSS 加载链（已证结构，运行时未证）

链路（DT+清单实证，箭头为依赖方向）：

```
icnss2.ko ──qcom,rproc-handle──> remoteproc-wpss (qcom,tuna-wpss-pas)
   │                                  │ firmware-name=wcn7750/wpss.mdt
   │                                  ├─ qcom_q6v5_pas.ko / qcom_q6v5.ko (vendor_boot+vendor_dlkm 双份同哈希)
   │                                  ├─ mdt_loader.ko (vendor_boot)
   │                                  ├─ cx/mx level + xo clk + aoss-qmp
   │                                  └─ smp2p-wpss (pid13) + glink-edge/qrtr
   ├─ WLFW QMI (board_id) ──> BDF/regdb 下载 (KU 决策树)
   └─ wlan_firmware_service.ko / hwid.ko (bd 选择)
qca_cld3_wcn7750.ko ──> cfg80211/mac80211 (vendor 件) + WCNSS_qcom_cfg.ini + wlan_mac.bin(persist)
```

- 已证：`qcom_q6v5_pas.ko`、`qcom_q6v5.ko`、`mdt_loader.ko` 均在
  样本清单内（vendor_boot 有份）；候选 config `CONFIG_REMOTEPROC=y`、
  `CONFIG_RPMSG=y`，但 `CONFIG_QRTR`、`CONFIG_QCOM_AOSS_QMP`、
  `CONFIG_CFG80211` 未设——即 qrtr/aoss-qmp 若需用，须靠 vendor
  模块件或改 config，候选 vmlinux 不内建。
- 已证：L1 闭包 77 件含 mdt_loader、qcom_aoss，但清单增量表未见
  qcom_q6v5/qcom_q6v5_pas（可能在与 L0 重叠的 49 件内，未逐件
  复核）——组 L1 镜像前必须确认 PAS 两件在闭包内，否则 WPSS
  remoteproc 无驱动绑定、整链不成立。
- 未知：PAS 认证（TZ 侧）对自建内核的接受度、glink 对端在
  Linux 侧的存活、WLFW QMI 服务是否随 WPSS 固件自带、
  `wlan_firmware_service` 与用户空间的配合、加载时序
  （remoteproc 先于 icnss2 probe 的保证机制）。
- 推断：`qcom,qrtr-mhi-cnss` 节点（dev-id 4359）是 MHI/PCI
  共用残留，onyx icnss 路径不依赖它。

## 4. 固件五件未决去向（字符串归属已证，请求真实性未知）

六源无同名供给（LM 口径不变）。本线新增字符串归属核查：

| 件 | 字符串所在 .ko | 供给侧近邻 | 判定 |
|---|---|---|---|
| `wcn7750/athwlan.bin` | qca_cld3_wcn7750 | 无 | 未知：真请求则 L1 阻塞 |
| `wcn7750/athsetup.bin` | qca_cld3_wcn7750 | 无 | 未知：同上 |
| `wifi_module_param.ini` | qca_cld3_wcn7750 | vendor 只有 WCNSS_qcom_cfg.ini | 未知：可能可选/运行时生成 |
| `config.ini` | qca_cld3_wcn7750 等多件 | 无 | 推断：通用名字符串残留可能性高 |
| `qdss_trace_config.cfg` | icnss2 | NON-HLOS 有 `_debug_v1/_perf_v1` 两变体 | 推断：按模式拼名取变体，裸名不请求 |

五件均无法在主机侧定性为真请求；关闭路径只有运行时
（dmesg/firmware 请求日志）或对 qca_cld3 做字符串上下文反汇编
（19.9 MB 专有件，成本高，L1 立项时再评估）。在此之前
athwlan/athsetup 按潜在阻塞登记，不预设无害。

## 5. 阻塞汇总（更新 L1 闭包文档 §阻塞）

1. **PAS 两件在闭包内的确认**（新，组镜像前必查）+ TZ/PAS 对
   自建内核的接受度未知。
2. athwlan/athsetup 五件未决（不变，字符串归属已定位到
   qca_cld3/icnss2）。
3. cnss2/PCI 根可裁剪性（新，PCIe disabled 实证）——裁剪后
   增量与 CRC/protected 须复算。
4. 五轨 load 投票值未知（与蓝牙八轨同类问题）。
5. rfkill/libarc4 替代件本体与 precedence（不变）；
   用户空间 wpa_supplicant/regdb/MAC（不变）。
6. L0 未通过前不进 L1；探针 NO-GO 不变。
