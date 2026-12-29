# Haptics 路径 manifest 元数据盘点（KW，2026-12-24）

主机侧、只读、**仅元数据**：数据源为 `firmware/vendor-odm-manifest.tsv`
（6,195 条，vendor_a+odm_a）与 `firmware/ko-manifest.tsv`（925 条，仅取
文件名/大小/来源三列）。未读任何专有文件内容（XML/so/ko/bin 本体均未打开），
未碰设备，未改共享看板。承接 KD（RTP 映射 156/168 候选）与 KN
（公开源无法定版拼名者），目标是把「下一步最小授权范围」收窄到具体文件。

manifest 列为 source/path/size/sha256/link_target/type，**无 mode/owner/SELinux
标签列**——权限只能从路径形态推断（见 §5），不能当实证。

## 1. Service 与接口层（odm 为主）

| source | path | size (B) | sha256 前缀 |
|---|---|---|---|
| odm_a | `bin/hw/vendor.xiaomi.hardware.vibratorfeature.service` | 255,144 | `fdf4010135f8` |
| odm_a | `etc/init/vendor.xiaomi.hardware.vibratorfeature.service.rc` | 6,610 | `5a5d33f7c665` |
| odm_a | `etc/vintf/manifest/vendor.xiaomi.hardware.vibratorfeature.service.xml` | 321 | `861ee84a3f63` |
| odm_a | `etc/permissions/vendor.hardware.vibratorfeature-permission.xml` | 159 | `bcae78aaba7f` |
| vendor_a | `lib64/vendor.hardware.vibratorfeature.IVibratorExt-V1-ndk_platform.so` | 77,176 | `35c3fad5eed7` |
| vendor_a | `lib64/android.hardware.vibrator-V1-ndk_platform.so` | 110,608 | `176506f751d1` |
| vendor_a | `lib64/hw/vibrator.default.so` | 51,616 | `5e4633f3cfdb` |
| vendor_a | `lib64/libvibratorutils.so` | 35,264 | `d3649ad737cc` |

要点：小米 vibratorfeature service 本体在 **odm**（与 RTP 波形同分区），
AIDL 接口库与默认 vibrator HAL 在 vendor。`vibrator.default.so` 是 AOSP
默认实现形态，与小米 service 并存——谁实际注册 IVibrator、谁处理
perform(Effect) 仅凭文件名不能定版（KN 已述映射知识必在 vendor 层内）。

## 2. XML 配置（vendor）

| source | path | size (B) | sha256 前缀 |
|---|---|---|---|
| vendor_a | `etc/Hapticsconfig.xml` | 21,836 | `0a81641aa9ae` |
| vendor_a | `etc/HapticsPolicy.xml` | 3,975 | `45be7db06467` |

两文件仅 vendor 一份，odm 无同名覆盖（跨源同路径排查各 1 条）。
21.8 KB 的 config 体量足以容纳 effect_id→文件名映射表（194 件 RTP
逐件登记约需此量级），但这只是体量相容性推断，内容未读、不得升级为实证。

## 3. so 层

| source | path | size (B) | sha256 前缀 |
|---|---|---|---|
| odm_a | `lib64/libaachaptics.so` | 102,088 | `fcd2c0f104d8` |
| vendor_a | `lib64/soundfx/libhapticgenerator.so` | 102,976 | `85eaa2398beb` |
| odm_a | `lib64/libmieventnodewatch.so` | 52,056 | `2dddb97167f1` |

- `libaachaptics.so` 在 odm，与 service、波形同分区，是拼名者候选之一
  （KN 建议优先序：HAL service/`libaachaptics.so` 与两份 XML 在前）。
- `libhapticgenerator.so` 在 vendor `soundfx/`——音频效果链形态，
  更可能服务 ADSP PCM 路径（§6），与 RTP 编号拼名关系弱（推断）。
- `miev` 在 vendor/odm 全表仅 `libmieventnodewatch.so` 一条，
  无 `miev` 命名的 service/XML/配置；`miev.ko` 只在 ko 清单出现（§4）。
- haptic/vibrator 命中中**无 symlink、无 32 位 `lib/` 变体**，全为 lib64 实体文件。

## 4. ko 层（ko-manifest 元数据；vendor/odm 内 .ko 为 0 条）

| source | name | size (B) |
|---|---|---|
| vendor_dlkm + vendor_boot | `aw8697-haptic.ko` | 352,648 |
| vendor_dlkm + vendor_boot | `si_haptic.ko` | 256,368 |
| vendor_dlkm + vendor_boot | `qcom-hv-haptics.ko` | 203,920 |
| vendor_dlkm + vendor_boot | `swr_haptics_dlkm.ko` | 49,928 |
| vendor_boot（仅） | `miev.ko` | 36,024 |

双供驱动（AW8697/SIH6887）与 PMIC/SWR 路径四件在两处同名同大小；
`miev.ko` 仅 vendor_boot 一份、vendor_dlkm 无——加载时机/依赖形态与
其余四件不同（元数据事实，语义未证）。vendor/odm 文件系统内无任何
`.ko`，驱动供给全在 dlkm/vendor_boot，符合既有口径。

## 5. 位置与权限线索（推断级）

- service 在 `bin/hw/` + 专属 init rc + vintf manifest + permissions XML
  四件套齐全，是标准 vendor HAL 注册形态。
- vibratorfeature 的 rc 为 6,610 B，在全表 196 个 `.rc` 中排第 187 位
  （中位数 386 B）——显著偏大，推断含大量 sysfs 节点 chown/chmod 段；
  若属实，rc 内容本身就能列出 HAL 实际触碰的驱动节点，是低成本定位线索。
- 无 haptic/vibrator 命名的 ueventd 文件；节点权限若存在，只能在上述
  rc 或通用 ueventd 文件内容里，manifest 层面不可见。
- manifest 无 mode/owner 列，以上均为路径形态推断，不得当权限实证。

## 6. 波形与旁路数据

- odm `firmware/` 共 283 条，其中编号 RTP
  （`<编号>_<名>_RTP.bin`）**194 件**，编号 0–521、唯一编号 194，
  21 件 0 B 占位，总量 14,273,038 B。KD 的 168 token 候选与
  `effect_max=197` 互洽口径不变；201–217、521 等超界件仍在表内，
  与 KD「无 token 件/存疑件」分类一致。
- odm `firmware/aw8697_haptic.bin`（4,101 B）、`aw8697_rtp_1.bin`
  （120,000 B）：驱动侧固件形态，与编号波形分开登记。
- vendor `etc/acdbdata/haptics_data/` 下 15 件 `.pcm`
  （click/tick/thud/pop 等 + reserved_1..8）：ADSP 音频触觉旁路，
  与 RTP 编号体系是两条路径，不得混算供给。
- `aac` 关键词其余 15 条均为相机 actuator/eeprom/sensor 模组，
  与触觉无关，已排除；`effect` 348 条绝大多数为相机/音频效果，
  已排除。

## 7. 下一步最小授权范围评估

拼名者三选一（HAL / `miev` / 驱动，KN 结论全部存活）在元数据层面
收窄为以下可授权单元，按信息量/侵入度排序（建议非决策）：

1. **两份 XML 内容**（`etc/Hapticsconfig.xml` 21,836 B +
   `etc/HapticsPolicy.xml` 3,975 B，vendor）：纯文本配置，
   若含 effect_id→文件名表则一举定版；侵入度最低。
2. **init rc 内容**（odm，6,610 B）：纯文本，可列 HAL 触碰的
   sysfs 节点，反推拼名发生在哪一侧接口。
3. **`libaachaptics.so` + vibratorfeature service 字符串**
   （odm，102,088 + 255,144 B）：只取字符串表中的
   `_RTP.bin` 模板/路径格式串，不反汇编、不分发。
4. 仍不定版时才轮到 `miev.ko`（36,024 B）与
   `aw8697-haptic.ko`/`si_haptic.ko` 字符串。

每级只授权该级文件、只记录模板/映射结论，不转录专有内容本体；
任一级定版即停，不自动升级到下一级。未授权前 KD 156/168 维持
`RENAMED-CANDIDATE`，不升级 SUPPLIED，R-070 不关闭，振动 L2/OUT、
探针 NO-GO 不变。
