# V18 UDC compatible 单变量版：构建（2026-12-26）

> 主机侧构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认。
> 三禁不变：原镜像/V0–V17 不重试、不切 B 槽、
> 不进 fastbootd；vbmeta flags=3 禁区不变。
> 目标始终 NixOS，hakios 仅借启动入口。
> 输入：V17 21:08:28 发送 OKAY，屏幕控制台
> 小字上屏（all-merge 内核活、init 跑），电脑侧
> 90 秒无 USB gadget 枚举（Ports/Net/USB 类
> 均无 VID 1d6b/PID 0104）。

## 核对：DTB 节点与驱动匹配（关键更正）

V17 DTB 实读 USB 拓扑：

- `/hsphy@88e3000` compatible
  `qcom,usb-snps-eusb2-phy`；
- `/ssusb@a600000`（父/glue）compatible
  `qcom,dwc-usb3-msm`（vendor 名），reg
  0xa600000/0x1000000，#address/#size-cells 2/2；
- `/ssusb@a600000/dwc3@a600000`（子/core）
  compatible `snps,dwc3`，SPI 133，
  dr_mode=otg，maximum-speed=high-speed，
  dma-coherent。子节点无 phys/clocks/
  power-domains 转录（已知未知，见 V17）。

伊蕾娜 U1 稿主张父 compatible 换
`qcom,snps-dwc3`。核对本机内核（ACK 6.6
all-merge）后**更正**：Image strings 实读
`qcom,dwc3` 在、`qcom,snps-dwc3` 不在；
`qcom,snps-dwc3` 是 2025 年新主线 dwc3
flatten 引入的 binding 名，6.6 的 dwc3-qcom
of_match 只有 `qcom,dwc3`。若按 U1 原稿
换名，glue 仍不绑定、等于白跑一版。
本版单值替换为 **`qcom,dwc3`**，方向与
U1 一致（vendor 名→主线 glue 名），取值
按本机内核实证。

## V18 设计（相对 V17 单变量）

- 唯一实质变量：DTB `/ssusb@a600000`
  compatible `qcom,dwc-usb3-msm` →
  `qcom,dwc3`（属性 18→10 B，DTB
  4,394→4,386 B，totalsize −8）。
- 其余全同 V17：all-merge 内核逐字节同、
  configfs initrd（仅横幅 V17→V18）、
  bootargs、HKUB padding（initrd offset
  0xd91000）、壳（标记 V17→V18）。
- stride uint64 修复保留（复解析 len=8）。

已知未知不变：clocks/power-domain/phy
引用未转录，glue 绑定后 probe 可能因
时钟/电源/phy 缺失失败或挂；dr_mode=otg
依赖 role switch，init 以
onyx.usb_role=gadget 请求 gadget。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v18-udc-compatible-UNVERIFIED.img | 16,601,088 B | `242d2f97b07fa10a5a1eafe73f330c6af7b53dd188dd3a1f9c61277d8e9a1189` |
| ramdisk HKUB | 15,093,760 B | `93d773133c45418c43011a8c76361efb301375510f1eb472bcb21ff81bd15308` |
| HKUB dtb（compatible 修复） | 4,386 B | `63cf94537d46c9c8d812f86659b14f659d3acb55add8b28b93f7c380ee049dbd` |

路径 `artifacts/v18-udc-compatible-20261226-UNVERIFIED/`
（镜像、build-v18.py、build.log、manifest.json、
段文件、hkub-env-v18.txt、firstboot-v18.dtb、
initramfs-v18.cpio.gz）。静态验收 20/20；
`scripts/hkub-pack.py --verify` 独立验容器
全 PASS。静态验收只证组装自洽。

## 判读表（RAM-only 一次，手机保持插电脑）

发送后 30–90 s 电脑侧监视枚举，用户看横幅。

| 现象 | 判读 | 下一步 |
|---|---|---|
| 枚举 COM（1d6b/0104）/未知 USB/网络适配器 | **glue 绑定+USB 通** | 开串口读心跳 fail=；ECM ping 10.42.0.2 |
| 横幅 ALIVE、无枚举 | glue 绑定但 probe/role/phy 未通，或仍未绑定 | 读 fail=（no-udc/udc-bind-failed）；下一变量 clocks/phy/power 转录或 dr_mode=peripheral |
| 小字停、无横幅无枚举 | probe 挂/新崩点 | 记录时长与最后行关键词；panic=30 是否重启 |
| 秒重启 | 新崩点 | 记录不重试；回 V17 基线 |
| 红标记 LOAD/BOOTI 失败 | 壳/布局新现象 | 记录不重试 |

研究包攒批带本篇（镜像本体不入包）。
