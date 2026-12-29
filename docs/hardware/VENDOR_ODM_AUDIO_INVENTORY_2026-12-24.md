# ONYX vendor/odm 音频离线清单（ACDB/mixer/PAL/ACF，2026-12-24 并行 W）

- 范围：主机侧只读。未碰设备、未刷写、未运行包内脚本；只记文件清单、大小与 SHA256，专有文件内容不转录、不打包、不分发（提取树在 `firmware/` 下，清单完成后已清理，可由已核验 Fastboot 包重建）。
- 证据等级：`已验证（本项目，离线样本）`——同版本官方样本 `OS3.0.303.0.WOLCNXM` 的 super 内 vendor_a/odm_a 实测；与本机逐字节等同未证（U1 残余；且用户 2026-12-24 补充本机为官改系统、底层与官方共通，不得假设逐字节等同）。Linux 音频功能验证仍为零。
- 目的：关闭并行 I 遗留的「vendor/odm 未解包，ACDB/mixer/PAL/ACF 清单缺，G-A1 未关闭」中的**清单**部分。G-A1 其余部分（分工判别定版、保护参数确认）见 §5，未全关。

## 1. 提取链（可复现）

1. super.img（sparse，10,196,658,420 B）由并行 J 线从已核验 tgz 解出，本线只读复用，未重复解压。
2. 新脚本 `scripts/sparse-lp-extract.py`（SHA256 `fd0093d982e087b9ee531d38aafd89149ec60ace956a2fed23a2a74e43214ccb`）：sparse chunk 映射 + liblp 元数据解析，直接从 sparse super 选择性提取逻辑分区，不落盘 11.8 GB raw。**自校验**：提取 vendor_dlkm_a/system_dlkm_a 的 SHA256 与 `firmware/PROVENANCE.md` 既有记录逐字一致（`4a171d37…` / `aba93462…`），证明提取链无误。
3. 提取结果：`vendor_a` 1,760,661,504 B，SHA256 `8308f0bbab313d6a3b0231b7cfe109c3d614c90235f4182095a112793029f777`；`odm_a` 1,620,733,952 B，SHA256 `6de9e5c1dec1f96a4f8ae5cb69fd0caec05150a55ded58f1762ccd80d9447ff1`。均为 EROFS（LZ4_0PADDING），fsck.erofs 1.7.1 全量提取 rc=0（服务重启致工具丢失后，以本地 apt 缓存 deb 解包工具完成，未改系统状态结论）。
4. 清单脚本 `scripts/inventory-vendor-odm-audio.py`（SHA256 `e9c43fe6454a2220730d47b8a9feefddb6a6c9dbc451528aac20bf2b2f82859f`）：扫描 vendor 3808 + odm 2002 个条目（含符号链接），音频相关 370 行。文本配置只记关键词计数，不转录内容。
5. 清单产物（仅路径/大小/哈希）：`artifacts/audio-inventory-2026-12-24/vendor-odm-audio-manifest.tsv`（370 行，SHA256 `1e516cc65e37c5bead8f40472720eb99b7e222fee3cf8d3956aec28dbe530916`）、`summary.json`（SHA256 `d62c4a0b71f14062818892fe8c2c282f643ab7e0d93856e003a783fbd41684ee`）。

| 类别 | 数量 | 字节 |
|---|---|---|
| acdb（校准数据本体 .acdb/.qwsp） | 28 | 57,849,876 |
| acdb-aux（acdbdata 下模型/触觉数据） | 70 | 249,112,668 |
| acf-aw | 2 | 3,568 |
| fw-sia | 1 | 4,740 |
| mixer（mixer_paths + AGM mixer 插件） | 19 | 1,062,222 |
| pal-config（resourcemanager/module config/PAL·AGM·GSL 库） | 30 | 12,240,677 |
| adsp-fw（adsprpcd/pd-mapper/rfsa/adsp 等） | 41 | 74,232,594 |
| audio-lib | 71 | 27,335,580 |
| audio-etc | 108 | 21,692,817 |

## 2. 关键文件（onyx 专属层在 odm，vendor 为公共超集）

### 2.1 ACDB：odm 两套 Fluence，vendor 十二套参考 SKU

- odm（onyx 专属）：`odm/etc/acdbdata/Fluence/Fluence_acdb_cal.acdb`（3,288,470 B，`c8b85f75…`）+ `Fluence_workspaceFileXml.qwsp`（986,752 B）；**及 sia 变体** `odm/etc/acdbdata/Fluence/sia91xx/Fluence_acdb_cal_sia.acdb`（3,257,330 B，`c92d7df9…`）+ `Fluence_workspaceFileXml_sia.qwsp`（989,168 B）。两套并存、大小相近、哈希不同——运行时选哪套、按什么条件切换 `未知`（文本配置中未找到 Fluence 路径引用，仅 odm build.prop 有 `ro.vendor.audio.algorithm.support=Fluence`；选择逻辑推定在闭源 HAL/PAL 内，`理论兼容`）。
- vendor（公共超集，禁止当 onyx 配置）：IDP_UPD、kera_{cdp,mtp,qrd}、sun_{cdp,mtp,qrd,qrd_sku2}、tuna7_mtp、tuna_{cdp,mtp,qrd} 共 12 套 .acdb+.qwsp。onyx 平台名为 tuna，但 vendor 的 tuna_mtp 套与 odm Fluence 套不是同一文件，**不得混用**（扬声器保护参数错配风险同既有禁令）。
- acdb-aux 70 件为 ffv/nn_ns/nn_vad 模型与 haptics PCM，非扬声器校准本体，清单中单列防误计。

### 2.2 功放固件：ACF 与 SIA 固件名双双定版

- `odm/firmware/aw882xx_acf.bin`（3,392 B，SHA256 `c05c69e65aee96a04976116c3bd2462b0c0a5dee0023274f1339447a5827b15e`）：并行 I 由模块字符串推定的固件名实证存在，且只在 odm（vendor 无）。另有 `odm/etc/init/init.awinic.rc`（176 B）。
- `odm/firmware/sipa.bin`（4,740 B，SHA256 `1c4f317889986fa5389a06facdcf199d34c176dd87f88339b40e2ca18114af86`）：SIA91xx 固件文件名定版（此前 `未知` 关闭）。注意 odm/firmware 其余多为触觉 RTP 波形与 CAMERA_ICP/evass 等非音频件，已排除出清单（aw8697 为触觉驱动，非 AW882xx，勿混）。
- AW882xx PID 仍 `未知`：ACF 内容未解析（专有格式，只记哈希），不得据 ACF 存在宣称 PID。

### 2.3 mixer：odm overlay 为 onyx 判别材料

- odm：`odm/etc/audio/sku_tuna/mixer_paths_tuna_mtp.xml`（58,539 B，与 vendor 同名文件哈希一致 `fbb54076…`，即基底为公共版）+ **onyx overlay 两件**：`mixer_paths_overlay_static.xml`（20,563 B，`f5e38ad2…`）、`mixer_paths_overlay_dynamic.xml`（2,391 B，`e674891e…`）。vendor 侧 sku_{kera,sun,tuna} 共 14 件 mixer_paths 为参考超集。
- overlay_static 关键词计数：aw882xx×8、sia91×4、speaker×34、spkr×27、receiver×3。路径/控件名级判别（只记名称，不转录取值）：
  - `speaker` 路径同时含 `aw_dev_0/1_switch`、`aw882xx_spk_sw_gpio_switch` 与 `SpkrLeft/Right Sipa Scene/Mute`——**AW 与 SIA 在同一扬声器路径中同时启用**，非二选一。
  - `speaker-top` = aw_dev_0 + SpkrLeft Sipa；`speaker-bot` = aw_dev_1 + SpkrRight Sipa（与并行 I 的 channel 0=左/1=右配对一致，top/bot 与左/右的对应为 `理论兼容`）。
  - `handset` 路径亦含 aw_dev_0 + SpkrLeft Sipa + `sia91xx_spk_sw_gpio_switch`——听筒场景同样双功放参与（`已验证（本项目，离线样本）`控件名级；声学分工/串并联仍 `未知`）。
- 结论更新：功放分工由「配对定版、关系未知」推进为「双功放同路径协同、每声道一 AW 一 SIA」；低增益单通道实验约束不变（共享 reset，见并行 I）。

### 2.4 PAL/AGM/GSL 与 ADSP

- PAL 配置 onyx 层：`odm/etc/audio/sku_tuna/resourcemanager_tuna_mtp.xml`（109,525 B，`8fa2b46a…`，与 vendor 同名 91,736 B 不同文件——odm 版为 onyx 定制）、`odm/etc/audio/audio_module_config_primary.xml`（30,485 B，vendor 版 28,774 B 不同）。vendor 参考 SKU resourcemanager 共 11 件。
- 用户态闭源库实证齐备：`libar-pal.so`（4,559,888 B）、`libgsl.so`（lib64 2,284,144 B / lib 2,038,416 B）、`libar-gsl.so`、`libagm.so` + pcm/compress 插件、`libpalclient/libagmclient`、AIDL `vendor.qti.hardware.{pal,agm}-V1-ndk.so` 等 16 件（清单 pal-config 类）。与深挖报告「厂商路线背负闭源用户态」一致，NixOS 适配量仍 `未知`。
- ADSP 侧：`vendor/bin/{adsprpcd,audioadsprpcd,pd-mapper}`、`libadsprpc.so`、audio-adsprpc init rc、odm `lib/rfsa/adsp/capi_elus_{rx,tx}.so`（小米音频算法 skel，odm 专属）齐备；但 **ADSP 固件镜像本体不在 vendor/odm**（vendor/dsp 为空目录、firmware_mnt 为挂载点，固件在 NON-HLOS/dsp 分区，未在本批范围）——audiopd 启动链仍缺固件清单一项。
- audio-lib 71 件含 audio HAL（libaudiocorehal.qti 2,348,976 B 等）、蓝牙音频、soundfx；audio-etc 108 件含 odm 测试音 wav（spk/top_spk/bottom_spk/rcv 等，侧面互证双扬声器+听筒布局）、mis_* 小米音效配置、ftm_test_config 参考 SKU 件。

## 3. 对既有结论的修正/关闭

| 项 | 此前 | 本批后 |
|---|---|---|
| ACDB 清单 | 未知（C-011） | **odm Fluence + sia 两套定版**；选套逻辑未知 |
| mixer overlay | 未知 | **odm overlay static/dynamic 定版**，基底与 vendor 公共版同哈希 |
| AW ACF 文件 | 仅模块字符串 | **`odm/firmware/aw882xx_acf.bin` 实证**，3,392 B |
| SIA 固件名 | 未知 | **`odm/firmware/sipa.bin` 定版**，4,740 B |
| PAL 配置 | 未知 | **odm resourcemanager/module config 定版**（与 vendor 版不同文件） |
| 功放分工 | 配对、关系未知 | 双功放同路径协同（控件名级）；串并联/声学分工仍未知 |
| ADSP 固件 | 未知 | 用户态件齐备；固件镜像不在 vendor/odm，仍缺 |

## 4. 残余未知与门禁

- G-A1 清单部分关闭；仍未关：ACDB 选套逻辑、扬声器保护参数确认（G-A6）、AW PID、ADSP 固件镜像清单与 audiopd 启动顺序、PAL 库与 NixOS glibc/PipeWire ABI 适配量。
- 一切安全门禁（G-A/G-C）与禁止项不变：禁止跨机型/跨 SKU 替代 ACDB/ACF（包括 vendor tuna_mtp 套替代 odm Fluence 套）、禁止据清单宣称音频可用、首次播放仍须 G-A5 低增益单通道。
- 下一步离线动作（可选）：NON-HLOS.bin 内 ADSP 固件清单（只记清单哈希）；ACF/sipa.bin 头部格式只读判别（不转录调音参数）。
