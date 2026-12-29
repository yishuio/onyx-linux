# ONYX 音频预备清单（aw882xx + ADSP 链，2026-12-25）

主机侧只读整理，未碰设备。音频为 L2，L0 静音功放口径不变；本文只做预备盘点，不组镜像、不声称可出声。

## 1. 模块闭包（样本实测复算）

以 `depends-edges.tsv` 复算，根 = aw882xx/sia91xx(+tuning)/machine/adsp_loader/q6 组（q6/q6_pdr/q6_notifier/spf_core/gpr）/wcd9378/lpass_cdc/qcom_q6v5_pas/frpc-adsprpc：

- 单根闭包：aw882xx 51、sia91xx 51、machine 50、wcd9378 43、lpass_cdc 29、adsp_loader 25、qcom_q6v5_pas 25、spf_core 24、gpr 23、q6_notifier 21、q6_pdr 20、frpc-adsprpc 20、q6 1、sia91xx_tuning 1。
- **并集 63 件**（含 glink/qmi/pdr/smem/scm/mdt_loader 等传输与加载层，及 wcd9xxx/wsa883x/wsa884x/wcd939x 等超集拖入件——超集存在 ≠ 装配，入镜像前须按 DT 实际节点裁剪）。
- 集不对称不变：音频 Q6 组、frpc-adsprpc、adsp_loader 仅 vendor_dlkm；charger_pd 消费组 vendor_boot 亦有副本。L2 镜像须两集合并。
- 双功放形态已证（样本 dtbo）：aw882xx@34/@35（左/右，hal_monitor、aw-cali-mode=none）+ sipa_i2c_L/R 双路协同；aw PID 未定（8 候选，含 2308），只能上机读 chip id 或 ACF 判别。

## 2. CRC / protected

- 全局口径直接覆盖本子集：r510928 候选 kmi-check **6344/6344 PASS**（925 .ko 全集），本闭包 63 件导入 CRC 无 mismatch、缺提供方 0（继承全集结论，未逐件重跑）。
- protected：vendor unsigned ∩ protected = **0**（NZ 全集结论），本闭包全为 vendor 未签名件，签名工作假设 (a) 保留表下零拒载面；导入侧 22 面全为 signed 导入方，与本闭包无关。
- 边界：CRC/protected 静态通过 ≠ CFI/DT probe/运行时加载已证。

## 3. 固件 / ACF 供给

- `odm/firmware/aw882xx_acf.bin` 3,392 B 实证供给；10 条目含 2 条 type-0xa monitor（各 168 B，左右声道各一），八件独立 `aw882xx_pid_*_monitor.bin` 改判 **SUPPLIED-EMBEDDED**（家族超集）。内嵌存在 ≠ hal_monitor 运行时保护生效，HAL 是否另写 monitor_update 未知。
- `sipa.bin` 供给实证；SIA 固件文件名未明示（request_firmware 存在，token 求交口径见固件闭合文档）。
- ADSP 固件：NON-HLOS/dspso 已清单化（IW），adsp mdt 七集分段完整性静态通过（LQ，SEG-OK 55+空段 2）；分段完整 ≠ PAS 加载证明。ACDB/mixer/PAL 清单已补（G-A1 清单部分关闭），选套逻辑未关。

## 4. H-PD-2 阻塞现状

**仍 BLOCKED，但缺口已收窄。** 已填实：dspso/NON-HLOS 清单、adsp mdt 分段完整性、ACF/ACDB/mixer/PAL 清单。仍缺：

1. `pd-mapper` 注册表来源与哈希、`adsprpcd` 三 PD（audiopd/charger_pd/sensorspd）启动参数与共存关系——用户态件全缺，是当前主阻塞。
2. 三 PD 是否可独立启停未知；ADSP 四路共享单点（R-044）：无备援通道禁止重启 ADSP，实验重启可能同时断 USB/SSH。
3. 加载顺序与每级可观测判据未定版（remoteproc → pd-mapper → PDR UP → …）；audiopd 拉起时序只有第三方设备方法参考，onyx 配置未知。
4. aw PID、SIA 固件文件名、ACDB 选套、hal_monitor 运行时行为未定。

结论：内核侧链条样本内可拼齐（闭包 63、CRC/protected 零面、固件供给基本齐），卡点在用户态 PD 注册层与运行时时序。L2 启动前须先补 pd-mapper/adsprpcd 证据；在此之前音频保持 OUT，探针 NO-GO 不变。
