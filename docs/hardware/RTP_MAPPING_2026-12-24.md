# ONYX 振动 RTP 编号映射分析（53 件 RENAMED-CANDIDATE，2026-12-24，并行 KD）

> 主机侧只读元数据分析：输入仅
> `firmware/firmware-intersection.tsv`（IC 对账，SHA256
> `b2bf095b…ce1`）、`firmware/vendor-odm-manifest.tsv`（GI 全量清单，
> SHA256 `ee15659f…3ae`）与 dtbo 既有解析
> [INPUT_MISC_2026-12-24.md](INPUT_MISC_2026-12-24.md) §3.1。
> 未读固件内容、未碰设备、未改共享看板，只记路径/大小/哈希前缀。
> 样本 `OS3.0.303.0.WOLCNXM`，与本机（官改系统）逐字节等同未证（U1）。
>
> **结论先行**：53 件候选的「编号+同名」对应关系在元数据层高度自洽
> （49 HIGH / 3 MEDIUM-HIGH / 1 MEDIUM，见 §3），且同一规则可扩展到
> IC 判 `WAVEFORM-RENAMED-OR-ABSENT` 的 115 件中 103 件（§2）；
> 但**谁在运行时拼出编号文件名仍未证**，故全部仍是候选，
> 不得升级为 `SUPPLIED`，R-070 不因本文关闭。振动维持 L2/OUT。

## 1. 产出与复算

- `scripts/map-rtp-waveforms.py`：纯元数据映射器，
  `--self-test` 合成 A/B/C/D 四层+离群降级+vendor 排除，PASS；
  实跑带回归锚点断言（168/50/3/103/12/53/195/156，输入变更须
  重新推导，不得放宽断言蒙混）。
- `docs/hardware/RTP_MAPPING_2026-12-24.tsv`（169 行含表头）：
  168 个触觉 RTP 需求 token 逐项 tier/候选/编号/大小/哈希前缀/
  置信度/理由码。本文 §3 表为其中 53 件候选按编号排序的摘录。

需求口径：IC 表中 `RENAMED-CANDIDATE` 53 +
`WAVEFORM-RENAMED-OR-ABSENT` 115 = 168，请求方恒为
`aw8697-haptic.ko,si_haptic.ko` 双模块（双供共用同一波形集的
元数据证据；芯片格式是否相同 `未知`）。`aw8697_rtp_1.bin`
（已供给）与 `tismartpa_*`（他型 PA）不入本口径。
供给口径：odm `firmware/<编号>_<名>` 且名含 rtp 者 195 件，
编号 0–217 加孤例 521，无重号；vendor 侧无编号 RTP
（`ims_rtp_daemon` 等为 IMS 语音 RTP，与触觉无关，勿混）。

## 2. 可证伪映射规则（四层）

供给后缀 = 去掉 `<编号>_` 前缀后的文件名。逐 token 恰一层：

| 层 | 规则 | 数 | 例 |
|---|---|---|---|
| A | 后缀与 token 逐字节相同 | 50 | `Atlantis_RTP.bin` → `154_Atlantis_RTP.bin` |
| B | 后缀仅大小写不同 | 3 | `alert_rtp.bin` → `164_alert_RTP.bin` |
| C | 归一化唯一命中：去 `_RTP.bin`/`_rtp.bin` 尾、去全部非字母数字、case-fold（snake_case token × camelCase 供给名） | 103 | `CFM_Headshot_RTP.bin` → `141_cfmHeadshot_RTP.bin`；`signal_clock_unit_rtp.bin` → `178_signalClockUnit_RTP.bin` |
| D | 归一化亦无命中 | 12 | 见下 |

即 IC 的 53 件候选 = A50+B3；115 件「无编号候选」中 103 件其实
有归一化唯一候选（C 层），IC 当时只认逐字同名故未记。
C 层无一例多义命中；供给侧归一化重名仅 `ringTone4` 一组
（10–20 号 11 件，均为 0 B 占位，无对应 token）。

D 层 12 件（`未知`，不得宣称真缺失，亦不得硬凑映射）：
`Blues/Echo/Glockenspiel/Leisure_RTP.bin`（铃声带）、
`game_turbo_rtp.bin`、`keyboard_{clicky,linear}_{down,up}_rtp.bin`、
`notification_setting_rtp.bin`、`taskcard_remove_rtp.bin`、
`wakeup_voice_assistant_rtp.bin`。它们可能是他机型残留、
改名更彻底（如同义替换）、或供给在 vendor/odm 之外；
编号空缺（21/22/29/34/37 等）与之数量级相容但
**不得逐一指派**，无证据。

编号带结构（供给 195 件，命中 = A+B+C 156 件）：

| 编号带 | 件数 | 命中 | 判读 |
|---|---|---|---|
| 0–20 | 21 | 0 | 全 0 B 占位（click/tick/pop/ringTone1–4 等基础 effect，疑 RAM 波形 `wf_0..wf_9`/DT 内置，文件仅占位） |
| 23–49 | 24 | 24 | 铃声带，大文件（中位约 393 KB） |
| 50–71 | 22 | 22 | 通知带（中位约 22 KB） |
| 72–99 | 24 | 23 | 手势/FOD/NFC 带；唯一未命中 `99_POCO_RTP.bin`（他品牌残留，禁用勿入闭包） |
| 101–139 | 33 | 33 | 游戏场景带 |
| 140–156 | 17 | 17 | CFM 14 件 + Atlantis/DigitalUniverse/Reveries 铃声 3 件 |
| 157–192 | 36 | 36 | FOD/手势/feedback/signal 系统带 |
| 201–217 | 17 | 0 | 无 token 对应（Boundary/Positive/Mute/CameraShutter 等），疑新版 HAL effect，ko 表未跟进 |
| 521 | 1 | 1 | `AcousticGuitar` 孤例，见 §3 |

dtbo 双节点 `effect_max=197`、`effect_id_boundary=10`
（INPUT_MISC §3.1）：全部 A/B/C 命中编号 ≤192，落在
effect_max 内；未命中的 201–217 与 521 恰在界外——
编号即 effect id 的判读与 DT 上限互相印证（`源码/样本依据`，
非运行时实证）。空缺号 21/22/29/34/37/89/94/95/97/100/105/
117/129/136/138/139 与 193–200 整段（effect_max 197 附近
预留）只登记，不指派语义。

内容哈希旁证（仅元数据）：53 件候选大小 1,543–968,978 B、
全非零、哈希在全 manifest 内各唯一；编号供给中非零同哈希
仅三组（175/180、212/213、90/93），其中 90/93 是 C 层两 token
（`task_cleanall`/`notification_cleanall`）指向内容相同的两文件，
提示 C 层个别件可能是同一波形的双名登记，运行时取哪件 `未知`。

## 3. 53 件逐项置信度

置信度只由可证伪元数据谓词合成（脚本逐项输出理由码）：
后缀唯一、非零、哈希全表唯一、±2 邻号全部命中（带内聚）、
编号 ≤197。HIGH = A 层且谓词全过（49 件）；
MEDIUM-HIGH = B 层大小写差（3 件：alert/lockdown/screenshot，
文件系统大小写敏感，若加载方按 token 拼名将落空，
若按 HAL 表内供给名打开则无碍，何者为真 `未知`）；
MEDIUM = `521_AcousticGuitar_RTP.bin`（A 层逐字同名、
大小 577,722 B 与铃声带相容，但编号远超 effect_max=197
且无邻号，疑他版本 HAL 编号或后加件，映射存疑）。

**HIGH 不等于已证供给**：它只说「若编号映射成立，这件就是
唯一合理对应物」。运行时拼名者未证（§4）前，53 件维持
`RENAMED-CANDIDATE`，Linux 侧不得据此生成
`/lib/firmware/<token>` 符号链接并宣称闭包。

| 编号 | token | 候选供给 | 大小 B | 置信度 |
|---|---|---|---|---|
| 23 | `Candy_RTP.bin` | `firmware/23_Candy_RTP.bin` | 354,482 | HIGH |
| 24 | `Carousel_RTP.bin` | `firmware/24_Carousel_RTP.bin` | 968,978 | HIGH |
| 25 | `Celesta_RTP.bin` | `firmware/25_Celesta_RTP.bin` | 529,441 | HIGH |
| 26 | `Childhood_RTP.bin` | `firmware/26_Childhood_RTP.bin` | 402,244 | HIGH |
| 27 | `Country_RTP.bin` | `firmware/27_Country_RTP.bin` | 363,465 | HIGH |
| 28 | `Cowboy_RTP.bin` | `firmware/28_Cowboy_RTP.bin` | 254,224 | HIGH |
| 30 | `Fairyland_RTP.bin` | `firmware/30_Fairyland_RTP.bin` | 406,269 | HIGH |
| 31 | `Fantasy_RTP.bin` | `firmware/31_Fantasy_RTP.bin` | 384,039 | HIGH |
| 33 | `Glee_RTP.bin` | `firmware/33_Glee_RTP.bin` | 346,195 | HIGH |
| 38 | `Lollipop_RTP.bin` | `firmware/38_Lollipop_RTP.bin` | 302,503 | HIGH |
| 39 | `MiMix2_RTP.bin` | `firmware/39_MiMix2_RTP.bin` | 767,817 | HIGH |
| 40 | `Mi_RTP.bin` | `firmware/40_Mi_RTP.bin` | 446,131 | HIGH |
| 41 | `MiHouse_RTP.bin` | `firmware/41_MiHouse_RTP.bin` | 722,132 | HIGH |
| 42 | `MiJazz_RTP.bin` | `firmware/42_MiJazz_RTP.bin` | 955,946 | HIGH |
| 43 | `MiRemix_RTP.bin` | `firmware/43_MiRemix_RTP.bin` | 467,988 | HIGH |
| 45 | `Orange_RTP.bin` | `firmware/45_Orange_RTP.bin` | 232,767 | HIGH |
| 46 | `WindChime_RTP.bin` | `firmware/46_WindChime_RTP.bin` | 41,270 | HIGH |
| 48 | `ToyRobot_RTP.bin` | `firmware/48_ToyRobot_RTP.bin` | 450,780 | HIGH |
| 49 | `Vigor_RTP.bin` | `firmware/49_Vigor_RTP.bin` | 341,343 | HIGH |
| 50 | `Bottle_RTP.bin` | `firmware/50_Bottle_RTP.bin` | 23,848 | HIGH |
| 51 | `Bubble_RTP.bin` | `firmware/51_Bubble_RTP.bin` | 27,851 | HIGH |
| 52 | `Bullfrog_RTP.bin` | `firmware/52_Bullfrog_RTP.bin` | 50,295 | HIGH |
| 53 | `Burst_RTP.bin` | `firmware/53_Burst_RTP.bin` | 20,969 | HIGH |
| 54 | `Chirp_RTP.bin` | `firmware/54_Chirp_RTP.bin` | 38,528 | HIGH |
| 55 | `Clank_RTP.bin` | `firmware/55_Clank_RTP.bin` | 5,527 | HIGH |
| 56 | `Crystal_RTP.bin` | `firmware/56_Crystal_RTP.bin` | 18,030 | HIGH |
| 57 | `FadeIn_RTP.bin` | `firmware/57_FadeIn_RTP.bin` | 5,151 | HIGH |
| 58 | `FadeOut_RTP.bin` | `firmware/58_FadeOut_RTP.bin` | 30,232 | HIGH |
| 59 | `Flute_RTP.bin` | `firmware/59_Flute_RTP.bin` | 40,024 | HIGH |
| 60 | `Fresh_RTP.bin` | `firmware/60_Fresh_RTP.bin` | 9,911 | HIGH |
| 61 | `Frog_RTP.bin` | `firmware/61_Frog_RTP.bin` | 30,870 | HIGH |
| 62 | `Guitar_RTP.bin` | `firmware/62_Guitar_RTP.bin` | 123,020 | HIGH |
| 63 | `Harp_RTP.bin` | `firmware/63_Harp_RTP.bin` | 46,324 | HIGH |
| 64 | `IncomingMessage_RTP.bin` | `firmware/64_IncomingMessage_RTP.bin` | 15,106 | HIGH |
| 65 | `MessageSent_RTP.bin` | `firmware/65_MessageSent_RTP.bin` | 9,288 | HIGH |
| 66 | `Moment_RTP.bin` | `firmware/66_Moment_RTP.bin` | 9,304 | HIGH |
| 67 | `NotificationXylophone_RTP.bin` | `firmware/67_NotificationXylophone_RTP.bin` | 9,892 | HIGH |
| 68 | `Potion_RTP.bin` | `firmware/68_Potion_RTP.bin` | 22,985 | HIGH |
| 69 | `Radar_RTP.bin` | `firmware/69_Radar_RTP.bin` | 18,810 | HIGH |
| 70 | `Spring_RTP.bin` | `firmware/70_Spring_RTP.bin` | 24,347 | HIGH |
| 71 | `Swoosh_RTP.bin` | `firmware/71_Swoosh_RTP.bin` | 21,338 | HIGH |
| 85 | `screenshot_rtp.bin` | `firmware/85_screenshot_RTP.bin` | 2,016 | MEDIUM-HIGH |
| 107 | `crawl_RTP.bin` | `firmware/107_crawl_RTP.bin` | 18,835 | HIGH |
| 111 | `grenade_RTP.bin` | `firmware/111_grenade_RTP.bin` | 2,322 | HIGH |
| 114 | `punch_RTP.bin` | `firmware/114_punch_RTP.bin` | 3,948 | HIGH |
| 115 | `pan_RTP.bin` | `firmware/115_pan_RTP.bin` | 3,628 | HIGH |
| 116 | `bandage_RTP.bin` | `firmware/116_bandage_RTP.bin` | 7,060 | HIGH |
| 154 | `Atlantis_RTP.bin` | `firmware/154_Atlantis_RTP.bin` | 252,000 | HIGH |
| 155 | `DigitalUniverse_RTP.bin` | `firmware/155_DigitalUniverse_RTP.bin` | 135,530 | HIGH |
| 156 | `Reveries_RTP.bin` | `firmware/156_Reveries_RTP.bin` | 161,131 | HIGH |
| 164 | `alert_rtp.bin` | `firmware/164_alert_RTP.bin` | 4,089 | MEDIUM-HIGH |
| 169 | `lockdown_rtp.bin` | `firmware/169_lockdown_RTP.bin` | 1,543 | MEDIUM-HIGH |
| 521 | `AcousticGuitar_RTP.bin` | `firmware/521_AcousticGuitar_RTP.bin` | 577,722 | MEDIUM |

## 4. 未证环节与证伪路径

已证（元数据层）：编号唯一性、四层规则无多义、带结构与
effect_max 互洽、双请求方共用、候选非零且哈希唯一。
候选（本文主张）：53 件（及 C 层 103 件）编号文件即 token
波形的实际供给，编号为 effect id。
未知：① 拼名者——ko 内只有裸 token 字符串，编号前缀由
驱动（按 effect id 查表拼名）、`miev.ko`、还是用户空间
vibrator HAL（odm `vendor.xiaomi.hardware.vibratorfeature.service`
+ `libaachaptics.so`，manifest 仅记存在）打开后下发，
三者皆与现有元数据相容；② AW8697 与 SIH6887 是否共用
同一 RTP 格式/同一文件集；③ B 层大小写与 521 孤例的成因；
④ D 层 12 件与 201–217 无 token 件的归宿；
⑤ 本机（官改）odm 波形集与样本是否一致（U1）。

证伪/证实路径（均主机侧或待授权，不在本线执行）：
1. 解析 vendor `etc/Hapticsconfig.xml`（21,836 B）/
   `etc/HapticsPolicy.xml`（3,975 B）与 vibratorfeature
   service、`libaachaptics.so`、`miev.ko` 的字符串表
   （manifest 已登记路径/大小/哈希；读内容属专有固件分析，
   须集成线定版口径后另行授权）——若其中出现
   `<编号>_<名>` 全名或 effect id→文件名表，映射即证实；
   若只有裸 token 且无编号，候选降级。
2. 与他机型同代 Xiaomi 样本 manifest 对照编号带：
   同 token 编号漂移则编号为机型/HAL 版本相关，Linux 侧
   必须按本机表生成映射，禁止跨机型照搬。
3. 设备侧（须单独授权，探针后）：dmesg/`request_firmware`
   实际请求名、HAL 打开路径，一锤定音；在此之前
   不得以振动做任何确认反馈（L2 约束不变）。

对 R-070 的影响：RTP 子项由「53 候选映射未证」细化为
「156/168 有唯一编号候选（A50+B3+C103）、12 未知、
拼名机制未证」；供给闭包仍未满足，R-070 不关闭。
探针 NO-GO、UNVERIFIED 禁刷、L0/L1 振动 OUT 不变；
本文不授权任何设备动作。
