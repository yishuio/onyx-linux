# ONYX aw882xx PID monitor 八件供给源追踪（2026-12-24，并行 KE）

> 主机侧只读追踪：vendor/odm 全量 manifest、对账表、音频文档、
> 本地固件元数据（tar 成员表）与样本模块 `aw882xx_dlkm.ko`
> 静态反汇编。未碰设备、未改共享看板、未运行包内脚本；
> 专有内容只记路径/大小/哈希/符号名，未转录未分发。
> 独立镜像成员清单归并行 IW，本文不重复造表，只判供给源
> 假设的证据等级。样本 `OS3.0.303.0.WOLCNXM`，与本机
> （官改系统）逐字节等同未证（U1）。

## 1. 八件确切名单与已证事实

需求侧（[FIRMWARE_CLOSURE_2026-12-24.md](FIRMWARE_CLOSURE_2026-12-24.md)
§3/§6，请求方 `aw882xx_dlkm.ko`，按 chip PID 选一）：

`aw882xx_pid_{1852,2013,2032,2055,2055a,2071,2113,2308}_monitor.bin`

- 对账（[FIRMWARE_INTERSECTION_2026-12-24.md](FIRMWARE_INTERSECTION_2026-12-24.md)
  §2/§3）：八件全 `MISSING / ONYX-UNRESOLVED`，vendor/odm 内无同名。
- 本线复核 `firmware/vendor-odm-manifest.tsv`（6,196 行，
  SHA256 `ee15659f…e3ae`）：路径字段含 `aw882|awin` 或任一 PID
  数字者仅两件——`odm_a firmware/aw882xx_acf.bin`（3,392 B，
  SHA256 `c05c69e6…15e`）与 `odm_a etc/init/init.awinic.rc`
  （176 B）。路径含 `monitor` 者仅
  `adsp_sleep_monitor.conf`（vendor/odm 各一）与三个无关
  `lib*monitor.so`，无改名候选。
- DT（[AUDIO_CHARGING_OFFLINE_2026-12-24.md](AUDIO_CHARGING_OFFLINE_2026-12-24.md)）：
  两颗 `aw882xx_smartpa@34/@35` 均为
  `monitor-mode=hal_monitor`、`aw-cali-mode=none`；具体 PID
  未知（模块 detected 候选含 2116，但无
  `pid_2116_monitor.bin` token，2055a 为文件名变体而非
  detected 名——文件名集与 chip-id 集不完全同构，勿互推）。
- tar 成员表（`firmware/tar-list.txt`）：包内有
  `images/{NON-HLOS,BTFM,MODEM-FW,dspso,persist,super}.img/bin`
  成员名，仅证明镜像存在，不证明内含 monitor 件。

## 2. 模块静态证据（样本 .ko 反汇编，`已验证（静态）`）

`firmware/modules/vendor_dlkm/lib/modules/aw882xx_dlkm.ko`
（332,280 B，SHA256 `a17f1948…b50`，与 ko-manifest 一致）：

1. **文件名按 PID 预置，非 probe 必需**：`aw882xx_init`
   按 chip id（0x2113/0x2055/0x2032/…）把对应
   `aw882xx_pid_*_monitor.bin` 字符串拷入设备结构体
   （偏移 +0x60，24 B）。全模块 `request_firmware` 调用点
   仅两处：一为 `aw882xx_request_firmware` 请求
   `aw882xx_acf.bin`（重试 work）；二为 sysfs
   `monitor_update_store` 以结构体 +0x60 的文件名为名请求
   monitor bin，随后 `aw882xx_monitor_parse_fw` 解析并
   `aw882xx_monitor_start`。即 monitor bin 加载由**用户空间
   写 `monitor_update` sysfs 节点触发**，probe/初始化路径
   不请求它；无人写则永不请求、缺失不报错。
2. **monitor 数据可内嵌 ACF**：`aw882xx_dev_parse_acf`
   遍历 ACF multi-bin 条目，条目类型 `0xa`（10）时以条目
   偏移/大小直接调用 `aw882xx_monitor_parse_fw`（与独立
   bin 同一解析函数）。故供给形态有二：独立
   `pid_*_monitor.bin`，或 ACF 内嵌 type-10 条目。
   onyx 的 `aw882xx_acf.bin` 仅 3,392 B，是否含 type-10
   条目**未证**（ACF 内容未解析，专有格式）；体积偏小
   只能算弱线索，不得据此宣称无内嵌。
3. **模式门控**：`aw882xx_monitor_init`（probe 调用）读 DT
   `monitor-mode` 字符串，与 `hal_monitor`/`kernel_monitor`
   strcmp 后建 sysfs 组与 timer。onyx 为 `hal_monitor`：
   monitor 循环由 HAL 侧驱动（`aw882xx_hal_monitor_*` /
   `aw_dev_%d_monitor` 符号群），与「bin 由 sysfs 写触发
   加载」同构——HAL 决定是否/何时写 `monitor_update`。

## 3. 供给源假设证据等级

| 假设 | 等级 | 依据 |
|---|---|---|
| ACF 内嵌（type-10 条目） | **中（首选待证）** | 解析路径实证存在（§2.2）；acf 已供给且与 monitor 同属 Awinic 调音数据；但 3,392 B 是否含 type-10 未解析 |
| 真缺失但未被请求（hal 模式下 HAL 不写 `monitor_update`，或写而失败被容忍） | **中** | 加载仅 sysfs 写触发（§2.1）；DT `hal_monitor`；vendor/odm 无件而系统可运行（官改底层通用，用户确认）与此相容；HAL 实际行为未证 |
| 独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso） | 低 | 四镜像为远程处理器固件文件系统，AP 侧 I2C smart PA 的调音表无先例置于其中；acf 同类件在 `odm/firmware/`，monitor 若独立供给预期同目录；成员清单未出（IW），不能排除 |
| persist | 低 | manifest 内 persist symlink 仅 `wlan_mac.bin` 与 rfs 树，无 aw 引用；monitor 为静态调音表非校准/NV，且 `aw-cali-mode=none`；`persist.img` 成员存在但内容未清单 |
| 改名供给（vendor/odm 内异名） | **已排除（vendor/odm 范围）** | 路径字段全表排查：`aw882/awin/PID 数字/monitor` 无候选（§1） |
| HAL/用户空间内嵌或下发（非文件形态） | 低–中 | `hal_monitor` + sysfs 触发与此相容，但无 HAL 库字符串证据（未查 PAL/AGM 库内嵌表），不得宣称 |

结论：八件在 vendor/odm **确无供给且无改名**（已证）；
最可能为 **ACF 内嵌** 或 **hal 模式下根本不请求独立 bin**
（二者可并存：内嵌解析后 HAL 仍可写 sysfs 覆盖更新）。
不得宣称真缺失为故障，也不得宣称供给已闭包。

## 4. 关闭路径（主机侧优先）

1. **ACF 条目表元数据解析**（只记条目类型/偏移/大小，
   不转录内容）：若含 type-10 条目，供给源关闭为 ACF
   内嵌，八 token 应改判 `SUPPLIED-EMBEDDED`（取一，
   依 PID）；若不含，转 2。
2. IW 独立镜像清单出后对八名求交（预期无命中，命中则
   改判）；同时查 PAL/AGM/HAL 库字符串中
   `monitor_update`/`aw_dev_` 引用，判 HAL 是否写 sysfs。
3. PID 定版（只读采集 chip id 或 ACF 条目判别）后只需
   一件，其余七件为家族超集残留，可降级
   `OTHER-DEVICE-RESIDUE` 类处理。

未关闭前：扬声器保护 L1/L2 仍阻塞（保护表来源未定版），
L0 静默不受影响，**R-070 不关闭**，探针 NO-GO、
UNVERIFIED 禁刷不变；本文不授权任何设备动作。
