# Haptics XML 映射结构解析（LB，2026-12-24）

主机侧、样本离线：承接 KD（RTP 映射 156/168 候选）、KN（公开源无法
定版拼名者）、KW（manifest 元数据与最小授权分级），执行 KW 第 1 级——
解析 vendor `etc/Hapticsconfig.xml` 与 `etc/HapticsPolicy.xml` 的映射
结构。**只记录模板/关系结论，不转录专有本体**；未碰设备，未改共享
看板。

> **结论先行（阴性结果）**：两份 XML **不含任何文件名**——无 `_RTP`、
> 无 `.bin`、无 `firmware` 字样（全文含注释 grep 均为 0），无
> effect_id→文件名表、无 `<编号>_<名>` 模板。它们是 Qualcomm 触觉
> HAL 的**波形合成参数与能力策略**配置（文件头 Qualcomm 版权注释），
> 不是小米 RTP 编号映射表。KW「21.8 KB 体量与逐件映射表相容」的推断
> 被证伪：体量来自参数字段重复。**拼名者不在 XML 层**；KD 156/168
> 维持 `RENAMED-CANDIDATE` 不升级，R-070 不关闭，振动 L2/OUT、
> 探针 NO-GO 不变。

## 1. 输入与溯源（实测）

- 样本同版本官方 Fastboot 包 `OS3.0.303.0.WOLCNXM`
  （`firmware/PROVENANCE.md`），与本机官改系统逐字节等同未证（U1）。
- 选择性提取 `super.img` → `scripts/sparse-lp-extract.py` 取
  `vendor_a`（1,760,661,504 B，SHA256 `8308f0bb…f777`，与 GI 登记
  逐字一致）→ `fsck.erofs --extract --no-preserve` rc=0 → 仅取两份
  XML 解析，提取树与分区镜像已清理，不留专有副本。
- 两文件大小/哈希与 GI manifest 逐字一致：
  `etc/Hapticsconfig.xml` 21,836 B `0a81641a…c5f2`；
  `etc/HapticsPolicy.xml` 3,975 B `45be7db0…e33`；odm 无同名覆盖
  （KW 已登记）。

## 2. Hapticsconfig.xml 结构（聚合结论）

根 `haptics_param_values`，四段，全文除 `effect` 属性外无其他属性、
无非数值文本：

| 段 | 形态 | effect id |
|---|---|---|
| `predefined_effect` | 6 个 `Hapticseffect` | 0–5 |
| `compose_effect` | 9 个 `Hapticseffect` | 0–8 |
| `oneshot_effect` | 19 个通用参数字段（无 effect 分项） | — |
| `ringtone_effect` | 3 个通用参数字段（无 effect 分项） | — |

每个 `Hapticseffect` 含约 19–22 个数值参数字段（通道数/掩码、
`wave_design_mode`、f0 跟踪、overdrive/brake、脉冲强度三档、
`pulse_width_ms`/`pulse_sharpness`、重复/延迟/周期等；部分含
PWL 分段 `num_pwl`/`pwl_time`/`pwl_acc` 数值表）。即这是
**参数化波形合成**（RAM/PWL 路径）配置：predefined 0–5 与 AOSP
`Effect` 枚举量级（CLICK/DOUBLE_CLICK/TICK/THUD/POP/HEAVY_CLICK
六件，形态对应为推断、未逐项定版）、compose 0–8 与 AIDL compose
primitive 量级相容。`ringtone_effect` 只有通用参数、**没有铃声
编号→文件映射**，与 KD 铃声带（23–49 号）无文本关联。

## 3. HapticsPolicy.xml 结构（聚合结论）

根 `hapticsPolicyConfiguration`，四段能力策略：

- `hapticsONAPI`：`maxMs=3000`；
- `hapticsPerformAPI`：`effect_id` 数值表恰为 **0–5**（与 config
  predefined 段逐字对应）；
- `hapticsComposeAPI`：`SupportCompose=True`；
- `hapticsComposePwleAPI`：`SupportComposePWLE=False`。

无文件名、无路径、无编号波形引用；effect_id 上限 5 与 dtbo
`effect_max=197`、`effect_id_boundary=10`（KD/INPUT_MISC）是
**两套 id 空间**：XML 的 0–5 是标准 AIDL predefined effect，
RTP 编号（≤192 命中带）不在此表内，XML 不能为「编号即 effect id」
判读提供任何增证或反证。

## 4. 对拼名者与 KD 升级条件的判定

- **证伪**：KW 第 1 级假设「XML 含 effect_id→文件名表则一举定版」
  不成立；HAL 若拼名，映射知识不在这两份 XML（可能在 service/
  `libaachaptics.so` 代码内、init rc 触碰的 sysfs 接口形态里，
  或驱动/`miev.ko` 内——KN 三选一全部存活，权重不变）。
- **KD 候选升级条件未满足**：156/168（A50+B3+C103）仍无运行时
  拼名证据，维持 `RENAMED-CANDIDATE`；D 层 12 件、201–217 无
  token 件、521 孤例、B 层大小写差成因均未被 XML 触及。
  Linux 侧仍不得据此生成 `/lib/firmware/<token>` 链接宣称闭包。
- **旁路形态增证（推断级）**：XML 参数化合成 + vendor
  `etc/acdbdata/haptics_data/` 15 件 `.pcm`（KW §6）+ odm 编号
  RTP 三者并存，提示 onyx 触觉至少有「标准 predefined/compose
  参数路径」与「小米编号 RTP 路径」两条并行路径；谁在何时走哪条
  未知，不得混算供给。
- 下一步仍按 KW 分级（建议非决策，须另行授权）：② init rc 纯文本
  （odm 6,610 B，看 HAL 触碰的 sysfs 节点）→ ③ `libaachaptics.so`
  + vibratorfeature service 仅取 `_RTP.bin` 模板字符串 → ④
  `miev.ko`/双供驱动字符串。本线不自动升级到下一级。

## 5. 边界

样本依据、非本机等同（U1）、非运行时实证；XML 阴性结果只排除
「这两份文件是映射表」，不排除 HAL/驱动/miev 任一拼名者。
R-070 不关闭，索引/研究包登记待集成线，产物 UNVERIFIED 禁刷、
探针 NO-GO 不变；本文不授权任何设备动作。
