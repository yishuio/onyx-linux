# phy-msm-snps-hs 去向核查（2026-12-25，主机侧只读）

> UNVERIFIED，探针 NO-GO 不变。承接
> [L0_SUPPLIER_CLOSURE_V3_2026-12-25.md](L0_SUPPLIER_CLOSURE_V3_2026-12-25.md)
> 残余项：dwc3-msm softdep pre 四件中唯一未补入者。

## 结论

**接受缺失，不补件、不内建。** `phy-msm-snps-hs` 是 dwc3-msm
跨 SoC 共用 softdep 里的通用 HS PHY 名，在 onyx 上没有对应
硬件节点——本机 HS PHY 是 eUSB2，已由 v3 闭包内的
`phy-msm-snps-eusb2` 覆盖。缺失不阻塞 dwc3-msm 加载/probe，
至多是 softdep 排序提示落空。

## 已证

- **样本全集不存在**：`firmware/ko-manifest.tsv` 925 条中
  snps 仅 `phy-msm-snps-eusb2.ko`（vendor_dlkm/vendor_boot
  各一，同哈希）；`firmware/vendor-odm-manifest.tsv` 6,195 条
  snps 零命中。无改名件可认领。
- **候选/原厂 config 均未内建**：`config.stock-r510928` 与
  `config.fragment-r510928` 中 `PHY_QCOM_USB_SNPS_FEMTO_V2`、
  `PHY_QCOM_USB_HS_28NM`、`PHY_QCOM_SNPS_EUSB2` 等全部
  `is not set`；`vmlinux.symvers.fragment-r510928` 无
  femto/snps_hs 符号。原厂即以内建缺席 + 无 .ko 形态出货，
  说明原厂运行时同样没有这个驱动。
- **DT 无对应节点**：实机 FDT 的 HS PHY 是
  `hsphy@88e3000`（`qcom,usb-snps-eusb2-phy`，okay），
  SS PHY `ssphy@88e8000`（`qcom,usb-ssphy-qmp-dp-combo`，
  disabled）；无 `qcom,usb-snps-femto-v2-phy` 节点
  （ACK `phy-qcom-snps-femto-v2.c:505` 的 compatible）。
  即使补入 femto 驱动也无节点可绑。
- **softdep 语义（源码依据）**：ACK `include/linux/module.h`
  `MODULE_SOFTDEP` 只是 `MODULE_INFO(softdep, …)` 元数据，
  供 modprobe/kmod 做加载排序；内核 finit_module 本身不解析、
  不因 pre 件缺失拒绝加载。本项目 init 是逐件 insmod，
  softdep 根本不被消费——排序已由闭包加载序显式保证。

## 推断

- dwc3-msm 的 softdep pre
  `phy-generic phy-msm-snps-hs phy-msm-ssusb-qmp eud`
  是 Qualcomm 跨平台共用清单（不同 SoC 的 HS PHY 分别是
  femto/eUSB2/28nm 等），onyx 只命中其中 eusb2 一支，
  且该支以 `phy-msm-snps-eusb2` 名义在闭包内。原厂
  modules.load 亦无 snps-hs 可加载，与此一致。
- dwc3 probe 真正依赖的是 DT `phys` phandle 指向的
  hsphy/ssphy 供应商是否注册（eusb2 + ssusb-qmp 均已补入），
  而非 softdep 名单完整性。

## 未知

- dwc3-msm 闭源 probe 内部是否按名查找 snps-hs 相关符号/
  接口（主机侧无源码；CRC 核查显示其导入全部有提供方，
  无悬空符号，故大概率不查）。
- ssphy disabled 下 USB3/DP 路径行为（L0 只跑 USB2 NCM，
  不依赖；L1 再议）。

## 处置建议

1. **接受降级（实为无降级）**：v3 闭包维持 89 件，不补件、
   不改 config 内建 femto（无节点、徒增 layout 风险，
   且会破坏 fragment layout-neutral 结论）。
2. 探针 binding.log 已含 dwc3 绑定快照；若 dwc3 UNBOUND，
   先查 eusb2/ssusb-qmp 注册与 phys phandle，不要先怀疑
   snps-hs。
3. 本项从「未决残余」降级为「已解释缺失」，不再阻塞
   L0 探针准备；运行时绑定仍须探针实测。
