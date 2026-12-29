# ONYX RTP 编号前缀拼接机制：公开源码/文档核查（2026-12-24，并行 KN）

> 承接 KD [RTP_MAPPING_2026-12-24.md](RTP_MAPPING_2026-12-24.md)
> （SHA256 `bd1e233b5e89b24304a8a2130172969520f1bb2f10e9b2f39e9ad37f8200cab0`）。
> 本线只用公开免费源与本地元数据；未读专有二进制/XML 内容，
> 未碰设备，未改共享看板/索引/changelog。
> 检索时间：2026-12-24 约 12:31–12:35 Asia/Shanghai。
>
> **结论先行**：公开源**没有**给出 onyx（或同代小米 AW8697/SIH6887
> vendor 栈）把裸 token 拼成 `<编号>_<名>_RTP.bin` 的源码依据。
> 公开源只能旁证三件事：① 主线 AW8697 驱动是 FF_RUMBLE 型、
> 不含小米 RTP 文件名表；② 小米 vendor HAL 可用
> `IVibrator/vibratorfeature` 实例暴露 AIDL vibrator；
> ③ AOSP AIDL `perform(Effect, …)` 只传 effect 枚举、不传文件名，
> 故文件名/effect-id 映射若存在，必在 vendor HAL、vendor 驱动
> 或 `miev` 等闭源层内。KD 的 156/168 唯一编号候选**不升级**，
> 拼名者仍未知，R-070 不关闭，振动维持 L2/OUT，探针 NO-GO 不变。

## 1. 问题与 KD 已证部分（本地元数据依据）

KD 已证（元数据层，非运行时实证）：

- 需求 168 个 RTP token，请求方恒为
  `aw8697-haptic.ko,si_haptic.ko`；供给 odm 编号 RTP 195 件，
  编号 0–217 加孤例 521、无重号。
- 四层映射 A50+B3+C103+D12；156/168 有唯一编号候选，
  C 层零多义；全部命中编号 ≤192。
- dtbo 双 haptic 节点 `effect_max=197`、`effect_id_boundary=10`，
  与「编号即 effect id」判读互洽，但不证明运行时拼名。
- 未知拼名者三选一：vendor 驱动按 effect id 查表拼名、
  `miev.ko` 参与、或用户空间 vibrator HAL 打开编号文件后下发。
  三者皆与现有元数据相容。

本线问题：公开源码/文档能否在这三者中定版其一，或给出
`<编号>_<名>` 的拼接代码/表？

## 2. 源码依据（公开源实际说了什么）

### 2.1 主线 AW8697 驱动：FF_RUMBLE，无 RTP 文件名表

公开 patch 系列为 Xiaomi POCO F3 的 AW8697 新增主线驱动，
基于 AW86927 驱动，支持 FF_RUMBLE、probe 时校准 LRA 谐振，
绑定复用 `awinic,aw86927.yaml`：

- 系列说明：<https://lkml.iu.edu/2610.1/12248.html>
- 驱动 patch：<https://lkml.iu.edu/2610.1/12414.html>

检索摘录中未见小米 RTP 文件名表、effect-id→文件名映射或
编号前缀拼接。**判读边界**：这只证明该公开主线驱动不做
此事；它不是 onyx 的 vendor `aw8697-haptic.ko`，
不能反推 vendor 驱动也不拼名（`未知`）。

同族旁证：公开 AW8695 驱动说明其芯片有 RTP 模式，但主线
只实现 RAM 模式、上传基本正弦波播放，并称当时无对应
用户空间 API。此为 AW 家族「RTP 是芯片播放模式」而非
「RTP 文件名机制」的旁证，不涉及 onyx 编号命名。

### 2.2 小米 vendor HAL 实例名：`vibratorfeature` 有公开实证（他机型）

公开 GitHub issue 记录 marble 的小米 vendor 提供 AIDL 实例
`android.hardware.vibrator.IVibrator/vibratorfeature`，
服务为 `/vendor/bin/hw/vendor.xiaomi.hardware.vibratorfeature.service`，
且框架侧有选 `/vibratorfeature` 的小米逻辑：

- <https://github.com/yudharn/Porting-HyperOS-Marble/issues/4>

**判读边界**：这是他机型（marble）移植记录，只证明
「小米 vendor HAL 用 vibratorfeature 实例」这一形态真实存在，
与 onyx 本地 manifest 中同名 service 的存在记录相容；
它不说明 onyx 上谁打开编号 RTP 文件，也不说明 effect
如何映射到文件名。

### 2.3 AOSP AIDL 契约：`perform` 传枚举，不传文件名

AOSP `IVibrator.aidl` 中 `perform(in Effect effect,
in EffectStrength strength, in IVibratorCallback callback)`
与 `getSupportedEffects()` 均为 effect 枚举级接口：

- <https://cs.android.com/android/platform/superproject/main/+/main:hardware/interfaces/vibrator/aidl/android/hardware/vibrator/IVibrator.aidl;l=261;drc=22754c5fa75bdd210d7e597bad78176d6b9390a0?hl=zh-cn>

**源码依据**：标准 AIDL 层不携带文件名或编号字符串。
因此若 onyx 运行时确实打开 `<编号>_<名>_RTP.bin`，
effect→文件名的知识必定位于 AIDL 之下的 vendor 层
（HAL 实现、驱动或中间模块），公开 AIDL 无法定版。

### 2.4 小米开源 vibrator effect 库：编号文件形态存在，但非 onyx 形态

公开检索命中 `xiaomi-mediatek-devs/android_hardware_xiaomi`
的 vibrator effect 库二手摘要（DeepWiki，非源码原文，
证据等级降一级）：其 `effect_stream` 含 `effect_id`，
从 `/vendor/etc/vibrator/` 加载 `effect_X.bin` /
`primitive_effect_X.bin`，并有 effect-id 编码与缓存逻辑：

- <https://deepwiki.com/xiaomi-mediatek-devs/android_hardware_xiaomi/5.1-vibrator-effects-system>

**判读边界**：这证明「小米 HAL 侧按 effect id 拼编号文件名
加载波形」这一**形态**在公开小米相关代码中存在，
使 KD 三选一中的「用户空间 HAL 拼名/打开」成为有公开
先例的候选；但其文件名形态（`effect_X.bin`）、平台
（MediaTek 系）与 onyx 的 `<编号>_<名>_RTP.bin`、AW/SIH
双供均不同，**不得**据此认定 onyx 同机制（`推断`，见 §4）。

## 3. 阴性检索（未找到即如实记，不等于不存在）

2026-12-24 本线及前序检索中，以下查询无相关公开源
建立 onyx 编号拼接机制：

| 查询方向 | 结果 |
|---|---|
| `154_Atlantis_RTP.bin` / `Atlantis_RTP.bin` 精确名 | 无相关公开源 |
| `Hapticsconfig.xml` / `HapticsPolicy.xml` 小米 | 无相关公开源（本地仅 manifest 元数据：21,836 B / 3,975 B，内容未读） |
| `libaachaptics.so` 精确名 | 无相关公开源 |
| `miev` + haptic/小米内核 | 无直接公开源说明其职责 |
| `si_haptic` / `sih6887` 驱动 | 无公开驱动源码命中 |
| `effect_id_boundary` / `effect_max` + aw8697 | 无公开 vendor 驱动/binding 命中 |
| MiCode `Xiaomi_Kernel_OpenSource` + aw8697 | 仅仓库/分支索引类结果，未定位到含拼名机制的公开 vendor 驱动源码 |

阴性检索的含义仅限「本次公开检索未找到」；
vendor 驱动/HAL/`miev` 本就可能闭源，未找到不构成
「机制不存在」或「某层不参与」的证据。

## 4. 推断（明确标注，不得当作源码依据）

1. **HAL 拼名是三选一中公开先例最强者（推断）**：
   §2.4 的小米 effect 库先例 + §2.2 的 vibratorfeature
   实例形态 + onyx 本地 manifest 中 service 与
   `libaachaptics.so` 的存在记录，三者方向一致；
   且 AIDL 只传枚举（§2.3），映射知识放在 HAL 侧
   与接口分层相容。但 onyx HAL 内容未读，此为
   形态类比，不是 onyx 实证。
2. **编号即 effect id 仍为互洽判读（推断）**：
   KD 命中编号 ≤192 与 `effect_max=197` 互洽、
   201–217 与 521 在界外，支持编号为 effect-id
   空间；公开源未给出 onyx 的 id 分配表，
   `effect_id_boundary=10` 的语义（疑基础 effect
   与扩展 effect 分界，与 0–20 零字节占位带相容）
   亦为推断。
3. **驱动拼名与 `miev` 参与均未被排除（未知）**：
   主线 AW8697 不拼名（§2.1）不能排除 vendor 驱动
   拼名；`miev.ko` 双模块依赖关系为本地元数据，
   公开源无其职责说明，三选一仍全部存活。

## 5. 未知与证伪路径（不变，承 KD §4）

未知：① 拼名者究竟为驱动/`miev`/HAL 中哪一层；
② AW8697 与 SIH6887 是否共用同一 RTP 格式/文件集；
③ B 层大小写差与 521 孤例成因；④ D 层 12 件与
201–217 无 token 件归宿；⑤ 本机（官改）odm 波形集
与样本一致性（U1）。

证伪/证实仍只有 KD §4 三条，均不在本线执行：

1. 解析 vendor `etc/Hapticsconfig.xml` /
   `etc/HapticsPolicy.xml` 与 vibratorfeature service、
   `libaachaptics.so`、`miev.ko` 字符串表
   （专有内容分析，须另行授权定版口径）。
2. 同代小米样本 manifest 对照编号带漂移。
3. 设备侧观察实际请求名/HAL 打开路径（须单独授权）。

## 6. 对项目状态的影响

- KD 156/168 候选维持 `RENAMED-CANDIDATE` 等级，
  不升级 `SUPPLIED`；Linux 侧不得据此生成
  `/lib/firmware/<token>` 链接宣称闭包。
- R-070 不因本线关闭；振动维持 L2/OUT；
  探针 NO-GO、UNVERIFIED 禁刷不变。
- 本线唯一增量：公开源把「HAL 侧按 effect id 加载
  编号波形文件」从纯猜测提升为**有小米公开先例的
  推断**，同时确认公开源无法定版 onyx 拼名者——
  后续若授权专有内容分析，优先序建议为
  HAL service/`libaachaptics.so` 与两份 XML 在先，
  `miev.ko`/驱动在后（此为建议，非已定决策）。
