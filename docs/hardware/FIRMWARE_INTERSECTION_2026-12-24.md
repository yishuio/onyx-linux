# ONYX 固件需求×供给对账（369 token × vendor/odm，2026-12-24，并行 IC）

> 主机侧只读对账：需求侧 [FIRMWARE_CLOSURE_2026-12-24.md](FIRMWARE_CLOSURE_2026-12-24.md)
> §6 的 369 唯一 token（632 canonical .ko 字符串扫描）× 供给侧
> `firmware/vendor-odm-manifest.tsv`（GI 全量清单，6,195 条目，SHA256
> `ee15659f…3ae`），按 [VENDOR_SUPPLY_2026-12-24.md](VENDOR_SUPPLY_2026-12-24.md)
> （BO）§5 规则分类。未碰设备、未运行包内脚本、未改共享看板，
> 只记路径/大小/哈希，专有内容未转录未分发。样本
> `OS3.0.303.0.WOLCNXM`，与本机（官改系统）逐字节等同未证（U1）。
>
> **范围限定**：供给只含 `vendor_a`+`odm_a`。独立镜像
> NON-HLOS/BTFM/MODEM-FW/dspso 尚无成员清单，故本文 `MISSING`
> 只表示「vendor/odm 内无同名」，不表示包内不存在；每条带判读子类。
> 判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`：**R-070 供给闭包仍未满足**。

## 1. 产出与复算

- `scripts/intersect-firmware-manifest.py`（SHA256 `8a329a13…49c`）：
  从 closure 文档 §6 解析需求表（防漂移），对 manifest 求交；
  `--self-test` 合成 9 token 覆盖六类+反向表+坏输入拒绝，PASS。
- `firmware/firmware-intersection.tsv`（370 行含表头，`b2bf095b…ce1`）：
  每 token 一行 `token/requesters/class/judgment/hits`。
- `firmware/firmware-intersection-reverse.tsv`（303 行含表头，
  `26fe1478…caf`）：反向表（§5）。
- `firmware/firmware-intersection.json`（`60f959e1…bdd`）：汇总、
  onyx 子集逐项、模板实例、输入哈希。
- 三件在 `firmware/` 下，是否入研究包待集成线定版（同 GI manifest）。

分类优先级（每 token 恰一类）：`PERSIST-ONLY`（wlan_mac 两形）>
`TEMPLATE-INST`（`%` 模板）> `OUT-OF-SCOPE`（相机/视频/他型 PA
请求方）> `SUPPLIED`（EXACT 路径后缀命中）> `SUPPLIED-AMBIG`
（多哈希 EXACT 或仅 BASENAME）> `MISSING`（带判读子类）。
编号前缀改名（如 `154_Atlantis_RTP.bin`）只记候选，不升级供给。

## 2. 六类计数（闭合 369，BO §6.3）

| 类 | 数 | 说明 |
|---|---|---|
| `SUPPLIED` | 23 | EXACT 命中，见 §3 |
| `SUPPLIED-AMBIG` | 0 | 无仅-BASENAME 命中、无多哈希 EXACT；GI 的 14 个跨源分叉路径均非需求命中 |
| `MISSING` | 323 | 判读子类见下表 |
| `TEMPLATE-INST` | 10 | 实例见 §4 |
| `PERSIST-ONLY` | 2 | `wlan_mac.bin` 两形，均为指向 persist 的 symlink |
| `OUT-OF-SCOPE` | 11 | `CAMERA_ICP.elf` 有供给；cs40l26 九件+tismartpa 无供给（他型 PA，onyx 装配 AW+SIA） |
| 合计 | **369** | 与 closure §6 请求方计数可复算对账 |

`MISSING` 323 判读子类：

| 子类 | 数 | 含义 |
|---|---|---|
| `WAVEFORM-RENAMED-OR-ABSENT` | 115 | 振动 RTP 波形无同名、亦无编号候选；可选资源，缺失只丢效果 |
| `OTHER-DEVICE-RESIDUE` | 59 | cnss2/icnss2 他机型 board/变体残留（bd_o1/o2/o3/o8/o11/o18/p*、*20/*30 等） |
| `OTHER-GEN-RESIDUE` | 57 | msm_kgsl 他代 GPU 表（a5xx–gen80300 等），onyx 的 gen80600 已供给 |
| `RENAMED-CANDIDATE` | 53 | RTP token 有编号前缀同名候选（odm `firmware/<编号>_<名>`），映射未证 |
| `ONYX-EXPECTED-ELSEWHERE` | 13 | WiFi onyx 件 vendor/odm 全无，预期独立镜像（§3） |
| `EXPECTED-INDEPENDENT-IMAGE` | 12 | 远程处理器 mdt/mbn 十件+spss1t+Q6-SFR，预期 NON-HLOS/dspso |
| `ONYX-UNRESOLVED` | 8 | aw882xx PID monitor 八件全无供给（§3，新发现） |
| `GENERIC-FALLBACK-ABSENT` | 2 | `novatek_ts_fw/mp.bin` 通用名无供给，o10u 双供件已供给 |
| `DISPLAY-UNRESOLVED` | 2 | `maincode.bin`/`fastboot.bin` 无供给 |
| `ASSEMBLY-UNKNOWN` | 1 | `lt9611uxc_fw.bin`，装配待 DT 核对 |
| `NV-UNRESOLVED` | 1 | `aw8697_haptic_nv.bin` 无供给，NV 类可能 persist 派生 |

## 3. onyx 子集（closure §3 展开+§4 蓝牙，共 49 项）

`SUPPLIED` 11 / `PERSIST-ONLY` 1 / `MISSING` 37。子集 MISSING
是阻塞信号（BO §5.3），但须分判读：

- **已供给（11）**：`gen80600_gmu.bin`（vendor，88,964 B）；
  触摸双供 fw/mp 共四件（odm `firmware/o10u/`，各 196,608 B）+
  THP ini 两件（odm，18,276/18,277 B）；`aw882xx_acf.bin`
  （odm，3,392 B）；`sipa.bin`（odm，4,740 B）；
  `aw8697_haptic.bin`（odm，4,101 B）；
  `WCNSS_qcom_cfg.ini` 为 vendor symlink→`etc/wifi/wcn7750/` 实件
  （7,911 B）。本机 42 供面板身份不变，双供取舍仍依 lcd_id。
- **PERSIST-ONLY（1）**：`wlan_mac.bin` symlink→
  `/mnt/vendor/persist/wlan/wlan_mac.bin`，Linux 侧读本机 persist，
  禁止照搬样本值。
- **预期他源（27）**：WiFi 十三件（`athwlan/athsetup`、
  `bd_o10u{,gl,in}.elf`、`bdwlan.{bin,elf}`、`phy/aux_ucode.elf`、
  `regdb_xiaomi.bin`、`qdss_trace_config.cfg`、`config.ini`、
  `wifi_module_param.ini`）vendor/odm 全无同名——`etc/wifi/wcn7750/`
  下只有 cfg ini 一件；远程处理器十二件；蓝牙
  `ornbtfw10.mbn`/`ornnv10.bin`（`hmt*` 亦全无，禁用纪律不变，
  `bt_firmware/` 空目录）。供给应在 NON-HLOS/BTFM 等独立镜像，
  **不得宣称真缺失**，待成员清单后重跑求交。
- **未决（10）**：aw882xx PID monitor 八件在 vendor/odm
  **全无**（全表 `aw882` 仅 acf 一件）——PID 定版前先缺供给源，
  可能内嵌 HAL/ACF 或在他源，未证；扬声器保护 L1/L2 阻塞项，
  L0 静默不受影响。`lt9611uxc_fw.bin` 装配未知；
  `aw8697_haptic_nv.bin` NV 来源未知。

全表 `SUPPLIED` 23 中另 12 件为他代 GPU（gen70900/70e00/71700/
80000 系列+gmu_gen70900）与 `aw8697_rtp_1.bin`，非 onyx 闭包件，
只登记存在性，禁止误入最小闭包。

## 4. 模板实例（10 token，实例不混计 369）

| 模板 | 实例数 | 实例（vendor/odm 内） |
|---|---|---|
| `%s.b00` | 5 | CAMERA_ICP{,_1,_970,_1_970}.b00、evass.b00 |
| `%s.elf` | 5 | CAMERA_ICP{,_1,_170,_970,_1_970}.elf |
| `%s.mbn` | 14 | CAMERA_ICP*4、evass、vpu{30,33,35}*2、gen* zap*3 |
| `%s.mdt` | 5 | CAMERA_ICP{,_1,_970,_1_970}.mdt、evass.mdt |
| 其余六模板 | 0 | spk-prot 两形、3dlut9/paneldata 显示模板、cs40l26-a2h%d、qdss 模板均无实例 |

即 vendor/odm 内 `.mdt` 供给只有相机/EVA 集，需求侧
adsp/cdsp/modem/wcnss/wpss/slpi/spss1t 分段集全在未清单化他源；
分段完整性归 mdt 契约（check-mdt-segments），本文不判。

## 5. 反向表（BO §5.4）

供给 `firmware/` 下 file+symlink 共 356 件，被需求命中 54 件，
未命中 **302 件**：编号 RTP 波形 195（与 §2 的 53 候选同源，
映射未证故不算命中；其余为驼峰改名/铃声等无 token 对应名）、
CAMERA_ICP 分段集 80、EVA/VPU 19、他芯片 wlan cfg symlink 4
（kiwi_v2/peach/peach_v2/qca6750，禁用勿混）、其他 4
（`wigig.ini`、`wlanmdsp.otaupdate`→`/data/vendor/firmware/`、
触摸自测 `.bat`、`water_check.tflite`）。
反向表只覆盖 `firmware/`；`etc/` 等用户空间供给（ACDB/mixer/PAL）
已由 W 线音频清单覆盖（GI 核对 370/370 一致），传感器/指纹/NFC
供给路径仍未知，不得因无 token 命中宣称无需求。

## 6. BO §6 验收对照与未关闭

1. manifest 完整性：GI 已对账（W 口径逐字闭合），本文复用。✔（限 vendor/odm）
2. onyx 子集逐项分类：§3 完成；SUPPLIED 件 path/size 在 TSV，
   哈希在 manifest；MISSING 逐项判读；AMBIG 为 0。✔（限 vendor/odm）
3. 369 六类计数闭合：§2，脚本断言。✔
4. `.mdt` 分段枚举：未做（供给在他源），mdt 契约另行。✘
5. 蓝牙 orne 供给实证：vendor/odm 无，待 BTFM 清单；
   `hmt*20` 未出现。✘
6. 反向表+音频一致性：§5 + GI 370/370。✔（限 firmware/）
7. 无专有内容入清单：仅路径/大小/哈希/链接目标。✔

未关闭：独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso）成员清单与
重跑求交（WiFi 13+远程 12+蓝牙 2 的归宿）、aw882xx PID monitor
供给源、RTP 编号映射证明、显示模板/maincode 归宿、AW PID/面板
双供/bd 区域三处分叉定版（gl/in 即使他源有供给亦禁用）、
Linux `/lib/firmware` 布局与 search path 适配。
供给存在 ≠ 运行时加载成功；探针 NO-GO、UNVERIFIED 禁刷、
L0 冻结（WiFi/蓝牙/音频/振动 OUT）不变，本文件不授权设备动作。
