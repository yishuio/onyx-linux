# 首启最小 DTB 生成工具（2026-12-26）

> 主机侧工具，未上机未刷机，产物 UNVERIFIED 禁刷。目标是 NixOS
> 首启，不是复现 HakiOS。设计依据：伊蕾娜最小 DTB / live tree
> 采集清单结论（2026-12-26，转达，未本地复核原文）。

## 落地物

- `scripts/dtb-gen.py` SHA256
  `688251e7a8d2b94312fafe03babb4d6d0bff4d7dcba62b362c40461478a6f99b`
  子命令 `template`（采集表 JSON 模板 + DTS 骨架）/ `gen`
  （采集表→DTS）/ `verify`（反读 DTS 与采集表逐项对照）/
  `--selftest`。
- `artifacts/dtb-gen-UNVERIFIED/collection-template.txt`：模板实跑输出。

## 采集表与纪律（工具强制，非文档约定）

每字段 `{value, source}`，source ∈ measured/borrowed/missing：

- 必测（borrowed 直接拒绝）：`gicd`、`gicr`（全段不裁剪）、
  `memory`（逐段不合并）、`cpus_mpidr`（逐核抄）、`psci_method`。
  禁照抄 sm8750 GIC 地址——工具不内置任何地址默认值，缺失即拒绝生成。
- 可借（须显式 `--allow-borrowed`，生成 DTS 内标
  `BORROWED-UNVERIFIED`）：`reserved`、`framebuffer`、`msm_id`、
  `board_id`（借 U-Boot 控制 DT，待 live tree 核对）。
- 可选：`gicr_stride` 缺失不 invent；但 GICR 总大小须能被核数
  整除，否则拒绝（stride 验算对不上先停）。
- 交叉校验：memory 段不重叠/非零；MPIDR 不重复；framebuffer
  stride ≥ width×4、format 白名单、地址须落 cont-splash
  reserved 段内；reserved 名字不重复。
- 生成 DTS：compatible `"xiaomi,onyx", "qcom,sm8735"`；节点仅
  chosen（空，bootargs 只走 HKUB env、无 initrd 地址）/psci/
  cpus/memory/reserved-memory/GICv3/timer/simple-framebuffer；
  ITS 与 watchdog 省略（首启不开 QCOM_WDT 的 DT 侧对应）。

## 反读校验

`verify` 从生成 DTS 反解析 memory/MPIDR/GIC reg/psci method/
reserved/framebuffer 参数与采集表逐项比对，并拒绝 DTS 内出现
watchdog/msi-controller/bootargs。防生成器与采集表漂移、防手改 DTS。

## 合成自测（实跑）

`python3 scripts/dtb-gen.py --selftest` → **11/11 PASS**，rc=0：
借用值无开关拒绝、带开关生成且双处标记、反读干净、缺 gicd
拒绝、borrowed memory 禁止、GICR stride 不一致拒绝、
framebuffer 出 cont-splash 拒绝、反读抓篡改、模板全 missing、
无 watchdog/ITS/bootargs。合成地址非真机数据、非 sm8750 抄值。

## 未关闭

- 真实采集表未填：GIC/memory/MPIDR/reserved 真实值待 live tree
  只读采集（清单已备）；填表后 `gen`+`verify`+dtc 编译为下一步，
  本机无 dtc，DTB 编译未做。
- timer PPI 13/14/11/10 为 armv8-timer 通用值，须与 live tree
  逐条对照后才可定版。
- 三门/NO-GO/UNVERIFIED 禁刷不变。
