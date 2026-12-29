# 伊蕾娜补线结论落盘：Snapdragon mainline USB PHY（QMP/eUSB2/HS）现状（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。USB PHY 不改 L0 分级（USB gadget+SSH 为 L0 IN、强标记即 gadget 枚举+SSH），不阻塞真机三步。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）USB PHY 线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。伊蕾娜只核查、未提交任何东西。

## 1. 框架成熟、init/tuning 表逐代不可复制

- 【已验证（转达）】SM8550/8650 是 SNPS eUSB2 + PMIC repeater + QMP combo，SM8750 是 M31 eUSB2 + repeater + QMP v8；框架成熟但 init/tuning/swing 表逐 SoC/PMIC，不可跨代复制，能 probe 出链路 ≠ 模拟正确。
- 本地对照（口径区分）：onyx vendor 样本形态与「eUSB2+repeater」同向——dtbo 有 `eusb2-repeater@fd00 qcom,pmic-eusb2-repeater`（fragment@0，SPMI 子节点），vendor_dlkm 侧有 `phy-msm-snps-eusb2`、`phy-msm-ssusb-qmp` 模块名（样本级登记，L0_RUNTIME_PREREQ §3），模块名指向 SNPS 形态但**不构成 mainline compatible/表数据就绪证明**，init/tuning/swing 数值本地未采集。L0 走 vendor 闭包（dwc3-msm 根、89 件），USB PHY 供应商件不在闭包内、候选 config `PHY_QCOM_QMP` 未设，dwc3 deferred probe/降级风险已登记；mainline PHY 表问题与 L0 vendor 路线是两层口径，不得混同。

## 2. 现代 HS 非经典 D+/D- PHY

- 【已验证（转达）】现代 HS 非经典 D+/D- PHY：SoC eUSB2 → PMIC repeater 转 USB2 电气，旧 phy-qcom-qusb2 不套 8550 后；repeater tuning 匹配 PMIC+走线，枚举 ≠ 眼图裕量。
- 本地对照：`phy-msm-snps-hs` 缺失已解释（原厂出货即无，实机 HS PHY `hsphy@88e3000` 已在闭包，softdep insmod 不消费，接受缺失），与转达「非经典 HS PHY」同向，不得按 qusb2 形态预设。注意本地 `repeater.ko`/`redriver` 在 L0 闭包内但无 DT 命中，dtbo 的 `qcom,pmic-eusb2-repeater` 是另一个驱动、不是 `repeater.ko`（L0_RUNTIME_PREREQ §1），绑定路径主机侧不可见；repeater tuning/眼图裕量本地未测，gadget 枚举（强标记）不证明模拟裕量。

## 3. 已验证坑：warm reboot / OTG 时序 / suspend

- 【已验证坑（转达）】warm reboot repeater 残留不重枚举（2026-12-11 补丁合入查不到）、OTG CM.Lx 编程时序、suspend 插拔 dwc3 关时钟访问 reset、QMP suspend 时钟泄漏。
- 本地对照：四坑本地均未实施未验——探针为 RAM-only 单次启动、回退靠人工在场+`panic=`，不依赖 warm reboot 重枚举；suspend L2/G6 默认禁用，suspend 插拔与 QMP 时钟泄漏不阻塞 L0。OTG/角色切换本地未定版（Type-C/PD 线顺序：固件可见→UCSI→peripheral→保守 PD sink→普通 OTG），CM.Lx 时序须待 OTG 立项时单独核，不得预设已处理。补丁合入状态为转达查不到，不得称已修复。

## 4. onyx 推断与查不到项

- 【推断（转达）】onyx 标称 USB2，首确认 SNPS 还是 M31、repeater PMIC、Gunyah EL1 可见性，QMP SS 表非第一阻塞；规格不能证明无 QMP/DP 布线。
- 【查不到（转达）】SM8735 compatible/IP/repeater/QMP/地址时钟复位电源/init 校准全部。
- 本地对照：本地样本已部分回答「SNPS 还是 M31」——vendor 模块名 `phy-msm-snps-eusb2` + dtbo `qcom,pmic-eusb2-repeater` 节点为样本级 SNPS 形态证据，不得称芯片/IP 已确证或 mainline 表可用；repeater 所在 PMIC 实例、Gunyah EL1 可见性本地未登记未验。标称 USB2 与本地登记一致，但 `phy-msm-ssusb-qmp` 模块名在样本中存在，QMP/DP 布线有无本地未判明，不得据规格排除。SM8735 mainline 数据查不到与本地「缺 mainline 数据表」口径一致。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| 形态/表 | 8550/8650 SNPS eUSB2+repeater+QMP，8750 M31 eUSB2+repeater+QMP v8；init/tuning/swing 逐 SoC/PMIC 不可复制，probe 出链路≠模拟正确 | 转达已验证；本地 dtbo repeater 节点+vendor SNPS 模块名样本级在册，表数值未采集，L0 供应商缺口已登记 |
| HS 电气 | SoC eUSB2→PMIC repeater 转 USB2 电气，qusb2 不套 8550 后；枚举≠眼图裕量 | 转达已验证；本地 snps-hs 缺失已解释、`repeater.ko`≠dtbo repeater 驱动，tuning/眼图未测 |
| 坑 | warm reboot repeater 残留不重枚举（补丁合入查不到）、OTG CM.Lx 时序、suspend 插拔 dwc3 reset、QMP suspend 时钟泄漏 | 转达已验证坑；本地探针 RAM-only、suspend 默认禁用，均未实施未验 |
| onyx | 标称 USB2，首确认 SNPS/M31、repeater PMIC、EL1 可见性；规格不能证明无 QMP/DP 布线；SM8735 数据全查不到 | 转达推断/查不到；本地样本指向 SNPS 形态（样本级），PMIC 实例/EL1/QMP 布线未判明 |

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补音频 codec WCD/WSA 一线，与 Adreno GMU/GPU devfreq、UFS PHY/host 维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包（现 651 条目）。
