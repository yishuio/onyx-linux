# 伊蕾娜补线结论落盘：音频用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。音频 L2 OUT、H-PD-2 BLOCKED 不变，不改 UKI v4 绑定、不阻塞真机三步。本文与既有音频 codec、蓝牙、传感器等深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）音频用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 790 条目版为基准核对；只核查、未提交任何东西。已补相机用户态深查一线，与网络用户态、输入用户态维持三线并行。

## 1. 结论先行

- 【已验证（转达）】音频用户态路径：PipeWire + WirePlumber + UCM2/ACP → MultiMedia → q6apm/GPR → AudioReach topology（tplg）→ LPASS/SoundWire → WCD/WSA；postmarketOS（nura）默认 PipeWire。
- 【推断（转达）】难点在三件套一致：machine/DT、codec topology 固件、UCM 配置须互相匹配，缺失时只剩 Dummy/Pro 设备。
- 【已验证（转达）】不消费 ACDB：厂商 PAL/AGM 与社区 UCM 两条路，ACDB 只作参考重建，直接复用【查不到】。
- 【推断（转达）】蓝牙 HCI 起来后 BlueZ + PipeWire 不是 A2DP 阻塞点；风险在控制器，HFP、LE Audio 实验性，offload 无等价路径。
- 【推断（转达）】UCM 借结构不借数值；扬声器保护校准未明时低音量、短时测试，能响 ≠ 完成。
- 【查不到（转达）】sndcard、codec/amp、UCM/topology、无线芯片、零售蓝牙实测、mobile-nixos 记录（转达侧未读 onyx 原文，本地口径优先，见本地对照）。
- 本地对照：onyx 样本音频拓扑本地已定版 WCD9378 + 2×AW882xx + 2×SIA91xx，WCD939x/WSA 节点 disabled 疑公共超集、不得认定有 WSA 功放，不得预设 WCD9395+WSA8845；WCD9378 主线仅 SDCA 已合并。音频闭包 63 件在册，主阻塞用户态 pd-mapper + adsprpcd（H-PD-2 BLOCKED），音频 L2 OUT 不变。无线芯片本地样本已定 WCN7750（BTFM 版本串、`qcom,wcn7750-bt` 实测），不得称芯片未知；蓝牙闭包与 btqca 草案（load_uA=0 TODO 阻塞启用、未进主候选）不变。

## 2. PipeWire / UCM

- 【已验证（转达）】pmOS 以 WirePlumber 替代 callaudiod；Qualcomm 侧 PipeWire/WirePlumber + UCM2 为现行路径。
- 【已验证（转达）】SM8350 先例：aplay 可用但 PipeWire 只剩 Dummy（-EINVAL no backend）；【推断（转达）】FE/BE 靠 UCM 序列 + graph，须先通 ALSA 层。
- 【源码依据（转达）】alsa-ucm-conf 双树 + validator，ACP 消费；【推断（转达）】validator 通过不证真机可用。
- 【已验证（转达）】x1e 最活跃，QCS8550 社区麦克风未处理；8450/8650/8750 手机 UCM【查不到】；【推断（转达）】声卡名须严格一致。
- 【源码依据（转达）】8550/8650/8750 fallback 到 8450/sc8280xp，8650 直驱补丁未合入；【推断（转达）】8735 须新增条目。
- 【源码依据（转达）】AudioReach q6apm topology probe 请求须与 UCM 匹配；WSA 保护补丁状态待核。
- 【已验证（转达）】Pixel 3a 通话、OnePlus 6 扬声器/麦/听筒先例；【推断（转达）】NixOS 现成增量打包可行。
- 本地对照：本地 pin 内 pd-mapper/adsprpcd 不在、H-PD-2 BLOCKED，UCM/topology 本地未采集、未立项；转达路径只登记，音频仍 L2 OUT，不因用户态现成而提前。ACDB≠.tplg，本地不消费 ACDB 口径同向。

## 3. 蓝牙音频

- 【已验证（转达）】软件编解码 SBC-XQ/AAC/aptX/LDAC/LC3 可用；Adaptive/LHDC【查不到】，【推断（转达）】降级处理。
- 【已验证（转达）】LE Audio 功能齐但 BlueZ 实验开关未产品化，onyx 实测【查不到】。
- 【源码依据（转达）】hci_qca 覆盖 WCN7850 等；onyx 芯片转达侧【查不到】、不能断定（本地已定 WCN7750，见 §1）。
- 【查不到（转达）】A2DP offload 等价路径；【推断（转达）】AP 软件解码功耗不可比，HFP offload 合入【查不到】、默认 false。
- 【已验证（转达）】HFP CVSD/mSBC/LC3，开麦切 HFP 降质；【推断（转达）】耳机 modem 路由难。
- 【已验证（转达）】X13s/Fairphone 5/OnePlus 6 播放先行、通话最后。
- 本地对照：本地蓝牙 orn*10 固件供给已闭、hmt*20 禁用，btqca 草案 CRC 零 mismatch 但 load_uA 维持 0+TODO（阻塞降为 L2 功能定版）；LHDC 走 ADSP offload 无通道、coex 无 mainline 通道与转达同向。语音/IMS/紧急呼叫排除分级不变，蓝牙音频不提前立项。

## 4. 迁移与验收

- 【已验证（转达）】立体声、无 3.5 mm、USB-C HiRes；耳机 USB 数字/蓝牙/模拟【查不到】，【推断（转达）】分开验收。
- 【源码依据（转达）】相邻 codec 不同、结构相似不复制数值。
- 【已验证（转达）】topology + UCM 成对，缺一不工作；【推断（转达）】校准缺失时 graph/增益/EQ/限幅/麦克风全错。
- 【源码依据（转达）】WSA 保护 SP V/I、R0/T0，onyx【查不到】；【推断（转达）】绕过有过热过冲风险。
- 【推断（转达）】验收门：G0 库存 → G1 耳机 → G2 扬声器低音量 → G3 麦克风 → G4 听筒（阻塞）→ G5 VoIP AEC → G6 VoiceCall → G7 回归；通话最后。
- 【推断（转达）】非目标：VoLTE 全兼容、HiRes、空间音频、Adaptive/LHDC、唤醒、最大响度、模拟通路；故障分层定位。
- 明确查不到（转达）：codec/amp、麦/听筒/模拟、sndcard、UCM、topology、无线、ACDB 复用、offload、零售实测。用户态现成，成败在三件套与校准，通话最后。
- 本地对照：本地扬声器保护校准未采集、AW882xx/SIA91xx 数值未登记，能出声≠有保护，先低音量限增益口径同向；验收门只登记不定版，音频 L2 OUT、H-PD-2 BLOCKED、快充/suspend 后置不变。转达「codec/amp 查不到」不覆盖本地 WCD9378 拓扑定版。
- 来源（转达，未本地复核原文）：nura.eco（PipeWire 默认、callaudiod→WirePlumber、q6voice）、dragonwingdocs.qualcomm.com 音频指南、github.com/omnipha/linux-qualcomm-sm8350 issue 174、github.com/alsa-project/alsa-ucm-conf、lwn.net、docs.pipewire.org、collabora.com LE Audio、source.android.com 蓝牙 HCI 要求、gsmarena.com Redmi Turbo 4 Pro、lore.kernel.org alsa-devel。
