# ONYX 固件需求×合并供给对账（369 × vendor/odm+四独立镜像，2026-12-24，并行 LM）

> 主机侧只读重跑求交：需求侧 [FIRMWARE_CLOSURE_2026-12-24.md](FIRMWARE_CLOSURE_2026-12-24.md)
> §6 的 369 唯一 token × 合并供给六源——`vendor_a`+`odm_a`
> （GI `firmware/vendor-odm-manifest.tsv`，6,195 条目）+
> NON-HLOS/BTFM/MODEM-FW/dspso（IW
> [INDEPENDENT_IMAGES_MANIFEST_2026-12-24.md](INDEPENDENT_IMAGES_MANIFEST_2026-12-24.md)
> `firmware/independent-images-manifest.tsv`，2,312 条目），按
> [VENDOR_SUPPLY_2026-12-24.md](VENDOR_SUPPLY_2026-12-24.md)（BO）§5
> 分类、§6 判 R-070。承接 IC
> [FIRMWARE_INTERSECTION_2026-12-24.md](FIRMWARE_INTERSECTION_2026-12-24.md)
> §6 未关闭项「独立镜像清单后重跑求交」；IC 原件未覆盖，本文独立输出。
> 未碰设备、未运行包内脚本、未改共享看板，只记路径/大小/哈希，
> 专有内容未转录未分发。样本 `OS3.0.303.0.WOLCNXM`，与本机
> （官改系统）逐字节等同未证（U1）。
>
> **判定 `MERGED_INTERSECTION_DONE_SUPPLY_UNCLOSED`：R-070 供给闭包
> 仍未满足**（§6 逐项）。供给存在 ≠ 运行时加载成功。

## 1. 产出与复算

- `scripts/intersect-firmware-merged.py`（SHA256 `73b7d577…566`）：
  import 复用 IC 分类逻辑（不复制，保证口径可比），仅把指向
  「预期独立镜像」的判读标签改名（§2）并登记 AMBIG 取舍；
  `--self-test` 合成覆盖 AMBIG 分辨/标签改名/mdt 枚举/迁移/
  IW 反向分组，PASS。
- `firmware/firmware-intersection-merged.tsv`（370 行含表头，
  `fc18f085…342`）：每 token 一行，schema 同 IC。
- `firmware/firmware-intersection-merged-reverse.tsv`（1,564 行
  含表头，`e5336248…722`）：双视图反向表（§5）。
- `firmware/firmware-intersection-merged.json`（`83ea1621…a3`）：
  汇总、与 IC 的类迁移、onyx 子集逐项、模板实例数、mdt 分段
  枚举、输入哈希（两 manifest+closure+IC TSV）。
- 三件在 `firmware/` 下，是否入研究包待集成线定版（同 GI/IC/IW 口径）。
- 供给 file+symlink 共 7,102 件：vendor_a 3,808、odm_a 2,002、
  NON-HLOS 603、BTFM 67、MODEM-FW 530、dspso 92。未清单化来源：
  mi_ext/product/system/system_ext/persist/tz 等，缺失判读不覆盖
  这些来源，不得宣称真缺失。

## 2. 六类计数（闭合 369，BO §6.3）与 IC 对比

| 类 | IC（vendor/odm） | LM（合并六源） | 变化 |
|---|---|---|---|
| `SUPPLIED` | 23 | **48** | +25 |
| `SUPPLIED-AMBIG` | 0 | **2** | +2（§3） |
| `MISSING` | 323 | **296** | −27 |
| `TEMPLATE-INST` | 10 | 10 | 实例数大增（§4） |
| `PERSIST-ONLY` | 2 | 2 | wlan_mac 两形不变 |
| `OUT-OF-SCOPE` | 11 | 11 | 不变 |
| 合计 | 369 | **369** | 脚本断言闭合 |

类迁移共 27 件（全 MISSING→SUPPLIED/AMBIG，逐项在 JSON
`transitions_vs_ic`），分两组：

- **onyx 相关 16 件**：WiFi 八件（`bd_o10u{,gl,in}.elf`、
  `bdwlan.bin`、`aux_ucode.elf`、`regdb_xiaomi.bin` SUPPLIED；
  `bdwlan.elf`、`phy_ucode.elf` AMBIG，§3）+ 远程八件
  （`adsp/cdsp/wpss/modem.mdt`、`adsp_dtb/cdsp_dtb/modem_dtb.mdt`、
  `soccp.mbn`，source 见 §4）。gl/in 在表但**禁用不变**，
  供给存在只登记，区域取舍依 KU 选择机制+本机参数定版。
- **他机型/他芯片 11 件**（`OTHER-DEVICE-RESIDUE` 59→48 的全部
  来源）：`bd_o9{,in}.elf`、`bd_p82*` 六件（NON-HLOS
  `image/wcn7750/` 内他机型 board 件）、`amss.bin`/`amss20.bin`/
  `phy_ucode20.elf`（`image/kiwi/` 他芯片）。只登记存在性，
  **禁止入 onyx 闭包**，与 gl/in/hmt 同纪律。

`MISSING` 296 判读子类（IC 标签 `ONYX-EXPECTED-ELSEWHERE`/
`EXPECTED-INDEPENDENT-IMAGE` 因所指来源已搜完而改名，含义为
「六源内仍无同名、归宿未明」，非真缺失）：

| 子类 | 数 | 与 IC 变化 |
|---|---|---|
| `WAVEFORM-RENAMED-OR-ABSENT` | 115 | 不变（RTP 映射未证，KD/KN/KW/LB 线） |
| `RENAMED-CANDIDATE` | 53 | 不变（编号候选不升级） |
| `OTHER-GEN-RESIDUE` | 57 | 不变 |
| `OTHER-DEVICE-RESIDUE` | 48 | 59→48（上） |
| `ONYX-UNRESOLVED-AFTER-MERGED` | 5 | WiFi 五件：`wcn7750/athwlan.bin`、`wcn7750/athsetup.bin`、`wifi_module_param.ini`、`config.ini`、`qdss_trace_config.cfg`；六源无同名（qdss 只有 `_debug/_perf_v1` 变体，§4 模板实例），可能运行时生成/他源/字符串残留，未证 |
| `REMOTE-UNRESOLVED-AFTER-MERGED` | 4 | `wcnss.mdt`、`slpi.mdt`、`spss1t.mdt`、`Q6-SFR.bin`；六源无同名无分段（§4），可能未装配/他源，未证 |
| `ONYX-UNRESOLVED` | 8 | aw882xx PID monitor 八件六源全无（KE/KO 线，ACF 内嵌待证） |
| `GENERIC-FALLBACK-ABSENT` | 2 | 不变 |
| `DISPLAY-UNRESOLVED` | 2 | 不变 |
| `ASSEMBLY-UNKNOWN` | 1 | `lt9611uxc_fw.bin` 不变 |
| `NV-UNRESOLVED` | 1 | `aw8697_haptic_nv.bin` 不变 |

## 3. onyx 子集（49 项）与 AMBIG 取舍

`SUPPLIED` 27 / `SUPPLIED-AMBIG` 2 / `PERSIST-ONLY` 1 /
`MISSING` 19（IC 为 11/0/1/37）。新增供给 18 件 = §2 onyx
相关 16 件 + 蓝牙 `ornbtfw10.mbn`（BTFM，133,803 B）/
`ornnv10.bin`（9,928 B；子集外字符串项，不在 369 内）。

- **AMBIG 两件取舍已登记**：`bdwlan.elf`（kiwi 88,860 B /
  wcn7750 125,352 B）与 `phy_ucode.elf`（kiwi 299,660 B /
  wcn7750 283,276 B）均为同名多哈希，目录即芯片分界——取
  `image/wcn7750/` 件、kiwi 件禁用（judgment 字段记
  `take-wcn7750;kiwi-prohibited`）。类仍记 `SUPPLIED-AMBIG`，
  待 `/lib/firmware` 布局定版时落位后才可入闭包（BO §5.2）。
- **子集 MISSING 19**（阻塞信号，逐项判读）：WiFi 五件+
  远程四件（上表，归宿未明）；aw882xx PID 八件（供给源未明，
  扬声器保护 L1/L2 阻塞、L0 静默不受影响）；`lt9611uxc_fw.bin`
  装配未知；`aw8697_haptic_nv.bin` NV 来源未知。
- 已供给件中三处分叉仍不定版：bd 区域（国行 `bd_o10u.elf`
  125,364 B 为预期，KU 机制+本机 project/country/board_id
  只读采集定版）、面板双供（依 lcd_id，本机 42 供已闭合）、
  AW PID（八件全无供给，PID 定版与供给源双未决）。

## 4. 模板实例与 mdt 分段枚举（BO §6.4）

模板实例（不混计 369）：`%s.b00` 46、`%s.mdt` 46、`%s.elf` 23、
`%s.mbn` 494（主体 MODEM-FW `modem_pr/mcfg` 配置树与 NON-HLOS
TA 集，实例存在 ≠ 需求命中）、`qdss_trace_config_%s%s.cfg` 4
（kiwi v1/v2 + wcn7750 debug/perf_v1；裸名 token 仍 MISSING，
变体不升级供给）；其余五模板仍 0。

mdt 分段集枚举（`.mdt` 头 + `.bNN` 分段，含头总字节）：

| 集 | source:path | 分段数 | 总字节 |
|---|---|---|---|
| adsp | NON-HLOS `image/adsp.mdt` | 55 | 30,225,490 |
| cdsp | NON-HLOS `image/cdsp.mdt` | 15 | 3,559,405 |
| modem | MODEM-FW `image/modem.mdt` | 34 | 76,591,235 |
| wpss | NON-HLOS `image/wcn7750/wpss.mdt` | 12 | 8,348,246 |
| adsp_dtb / cdsp_dtb | NON-HLOS `image/` | 各 3 | 164,836 / 46,140 |
| modem_dtb | MODEM-FW `image/` | 3 | 137,204 |
| wcnss / slpi / spss1t | 六源全无 | 0 | 0 |

分段编号跳号属 MDT 正常形态；分段完整性（ELF program header
对照）归 mdt 契约（check-mdt-segments）判定，本文只枚举，
不判完整、不判可加载。dspso 92 件为 ADSP/CDSP 用户空间
`.so`/shell，无 mdt 本体，与 IW 结论一致。

## 5. 反向表（BO §5.4，双视图）

- **IC 可比视图**（vendor/odm `firmware/` 未命中，IC 规则）：
  **302 件，与 IC 逐数一致**（编号 RTP 195、CAMERA_ICP 80、
  EVA/VPU 19、他芯片 wlan symlink 4、其他 4）——合并供给未
  改变 vendor/odm 侧反向结论，RTP 编号映射仍未证。
- **IW 严格视图**（四镜像内未被需求/子集 EXACT 命中的
  1,261 件，模板实例不算命中）：mdt 分段伴随件 401、
  `modem_pr` mcfg 配置树 489、dspso 用户空间 92、
  wcn7750 余件 89（bdwlan 编号 b/e 件 74 + wpss 分段 12 +
  qdss 变体 2 + `Data.msc`）、kiwi 他芯片 71（禁用）、
  hmt 他型 63（禁用）、orn 余件 2（`.tlv`/`.ver`）、
  其他 54（NON-HLOS TA/VM mdt 头与 `.jsn` 等 52 + MODEM-FW 2）。
  反向存在只登记：mcfg/dspso/TA 集多为 modem/ADSP 用户空间
  供给，无 token 命中不得宣称无需求（传感器/指纹/NFC 供给
  路径仍未知）。

## 6. BO §6 验收对照与 R-070 判定

1. manifest 完整性：GI（vendor/odm）+ IW（四镜像 FAT/ext4
   解析）均已对账。✔（限六源；mi_ext 等未清单化）
2. onyx 子集逐项分类：§3 完成，SUPPLIED 件 path/size 在 TSV、
   哈希在 manifest，AMBIG 取舍已登记，MISSING 逐项判读。✔
3. 369 六类计数闭合：§2，脚本断言。✔
4. `.mdt` 分段枚举：§4 完成（含三集零供给的显式枚举）；
   分段完整性未判。◐
5. 蓝牙 orne 供给实证：BTFM 两件实证；`hmt*20` 63 件在表
   标禁用、不入闭包。✔
6. 反向表+音频一致性：§5 双视图 + GI 音频 370/370 复用。✔
7. 无专有内容入清单：仅路径/大小/哈希/链接目标。✔

即 BO §6 由 IC 时的 4/7 推进到 **6/7（第 4 项部分）**，但
**R-070 仍未满足**，理由不在判据计数而在实质未决项：
子集 MISSING 19 件归宿/供给源未明（WiFi 5+远程 4+PID 8+
lt9611+NV）；RTP 编号映射未证（53 候选+115 波形）；
AMBIG 两件与 bd/面板/PID 三分叉未落位定版；mdt 分段完整性
未判；Linux `/lib/firmware` 布局与 search path 适配
（FAT `image/` 前缀、wcn7750 子目录、kiwi/hmt/gl/in 排除
规则）未定版；未清单化来源（mi_ext/product/system/persist/
tz）仍可能藏供给。供给存在 ≠ 运行时加载成功；探针 NO-GO、
UNVERIFIED 禁刷、L0 冻结（WiFi/蓝牙/音频/振动 OUT）不变，
本文件不授权设备动作。索引/研究包登记待集成线。

## 7. 并行 LZ：aw882xx PID 八 token 改判 SUPPLIED-EMBEDDED（append-only，2026-12-24）

> 本节承接 §2/§3/§6，取代其中「aw882xx PID 八件供给源未明/
> ACF 内嵌待证」表述；历史不改写。依据
> [AW882XX_ACF_TYPE_A_2026-12-24.md](AW882XX_ACF_TYPE_A_2026-12-24.md)
> （KO，样本静态实证）与
> [AW882XX_PID_MONITOR_SUPPLY_2026-12-24.md](AW882XX_PID_MONITOR_SUPPLY_2026-12-24.md)
> （KE 机制）。主机侧登记 only，未碰设备。

- **改判**：`aw882xx_pid_{1852,2013,2032,2055,2055a,2071,2113,2308}_monitor.bin`
  八 token 由 `MISSING`（`ONYX-UNRESOLVED`）改判
  **`SUPPLIED-EMBEDDED`**（新增子类，不并入 `SUPPLIED`，以免
  冒充独立文件供给）：供给形态为 `odm/firmware/aw882xx_acf.bin`
  （3,392 B，SHA256 `c05c69e6…15e`，与 manifest 一致）内嵌
  type-0xa monitor 条目 2 条（#1 off 1012、#6 off 2348，各
  168 B，f20=0/1 与两颗 smart PA 分组同构，10/10 CRC-8
  匹配，大小方程闭合）。八 token 为家族超集，实际取用内嵌
  条目、不按 PID 文件名取一；独立文件在六源全无的事实不变。
- **计数更新**（§2 口径）：369 类分布变为 `SUPPLIED` 48 /
  `SUPPLIED-AMBIG` 2 / **`SUPPLIED-EMBEDDED` 8** / `MISSING`
  296→**288** / `TEMPLATE-INST` 10 / `PERSIST-ONLY` 2 /
  `OUT-OF-SCOPE` 11，闭合 369。onyx 子集 49 变为 `SUPPLIED`
  27 / `AMBIG` 2 / `PERSIST` 1 / **`EMBEDDED` 8** / `MISSING`
  19→**11**（WiFi 5 + 远程 4 + lt9611 + NV）。TSV/JSON 原件
  不改写，本节为现行口径；脚本重跑分类支持待集成批。
- **边界**：内嵌存在 ≠ 运行时 monitor 保护生效（`hal_monitor`
  下 HAL 是否另写 `monitor_update` 覆盖、PID 定版、保护参数
  适配均未证）；扬声器保护 L1/L2「保护表来源未定版」子项
  关闭，L1/L2 整体不关闭。§6 BO §6 仍 6/7（第 4 项部分），
  **R-070 仍未满足、不预关**：子集 MISSING 11 归宿未明、RTP
  映射未证、AMBIG/bd/面板分叉未落位、mdt 完整性未判、
  `/lib/firmware` 布局未定版、未清单化来源仍可能藏供给。
  供给存在 ≠ 运行时加载；探针 NO-GO、UNVERIFIED 禁刷、L0
  冻结不变。本节不授权任何设备动作。
