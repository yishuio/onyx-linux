# ONYX 设备只读采集包整合（2026-12-24，线 CE）

> 主机侧整合，未接触设备。来源为用户上传的只读采集包；敏感分区与启动链分区在包内**只有 SHA-256、没有内容**，本文同样只登记哈希，不复制任何分区内容。
> 证据等级：**用户设备实测（采集时刻快照）**，高于离线样本推论；但电量/温度/COW/userdata 空闲等为时变值，探针当天须复测，不得沿用本快照放行。
> 本文为独立整合文件，为避免并行冲突未改共享看板（PROJECT_STATUS/TASK_BOARD/RISK_REGISTER/EVIDENCE_INDEX 等）；其中口径更新待集成线回填，历史文档不回改。

## 1. 包校验（主机侧实测）

| 项 | 值 |
|---|---|
| 上传文件 | `workspace/user/files/onyx-muse-collection-20261224.zip` |
| 大小 | 24,097 B |
| SHA256 | `33b999da3f7cddfeb0ed10bc5579e0f1739db50062074085d2e013e839dd8015` |
| 包内结构 | 18 条目：`MUSE_COLLECTION_20261224.md` + `README.txt` + `evidence/` 13 个证据文件 + `evidence/SHA256SUMS` |
| 报告 SHA256 | `9a3631bbfeeca41339343e2466429678c525580a16c848dcb93a7dfb9e5ec400` |
| `evidence/SHA256SUMS` SHA256 | `d201375ef8c01a9e412094b3c75789b2574df1ff5f05a8c231ec52cc09e18f80` |
| 证据复核 | 主机侧 `sha256sum -c SHA256SUMS`：**13/13 OK** |

采集方式（包内自述）：2026-12-24 11:39 Asia/Shanghai，经 DSHA 受保护 root shell 只读查询/哈希，ADB 无线关闭，未写入/刷写/切槽/格式化。主机侧无法独立复核采集通道本身，上述为采集方声明；证据文件哈希自洽已实测。

## 2. 设备基线（快照）

| 项 | 值 |
|---|---|
| 槽位 | `_a` |
| 版本 | `OS3.0.303.0.WOLCNXM`，Android 16 / SDK 36 |
| 指纹 | `Redmi/onyx/onyx:16/BP2A.250605.031.A3/OS3.0.303.0.WOLCNXM:user/release-keys` |
| 安全补丁 | 系统 `2026-03-01`，vendor `2026-02-01` |
| 电量 | 74%（采集时，Discharging） |

与离线官方包同版本（303/WOLCNXM），U1「样本与本机同版本」得到支持；但**逐分区字节等同仍未证**（启动链只有哈希、未与官方包镜像逐项比对，见 §7）。

## 3. R-004 口径更新：super 块设备实测 11.0 GiB，metadata 矛盾未消

| 来源 | 值 |
|---|---:|
| 本机 `super`（`/dev/block/sda33`）块设备 | **11,811,160,064 B = 11.0 GiB**（23,068,672 × 512 B 扇区；`partition_table.tsv` 与 `storage_state.txt` 双证） |
| 本机 `lpdump` metadata「super」/ 组 maximum | 8,053,063,680 B = 7.5 GiB |
| 差值 | 3,758,096,384 B = 3.5 GiB |
| 本机 A 槽 8 个动态分区 extent 求和（主机侧复算 lpdump） | 7,982,714,880 B ≈ 7.434 GiB，距组 maximum 约 67 MiB |

口径裁决（取代「lpdump 一值疑误读」的旧推论）：

1. **实际块设备大小已实测关闭**：11.0 GiB，与离线官方包 super raw 及旧 `/proc/partitions` 一致，不再是理论推论。
2. **metadata 7.5 GiB 是本机真实值、不是误读**：lpdump 内部自洽（A 槽 extent 求和 7.434 GiB ≤ 组 maximum 7.5 GiB）。即 LP metadata 只声明/使用 super 前 7.5 GiB，块设备其后 3.5 GiB 未被当前 metadata 覆盖——原因（出厂预留、OTA 扩容预留、metadata 未随分区扩容更新等）**未知**，不得猜测定版。
3. **R-004 不整体关闭**：关闭的是「块设备多大」子项；「metadata 与块设备为何不一致、3.5 GiB 尾部是否可被 OTA/COW/扩容占用」仍开放。GPT 原始表项（起止 LBA、备份 GPT、空闲表项）本包未采集，PL-02 仍未满足。
4. **R-066 不变且加强**：3.5 GiB 尾部与组内约 67 MiB 余量都**不得计入 Linux 可用空间**，不得据此放松独立分区方案；任何 super metadata 改写仍属破坏性操作，须单独授权。

## 4. 面板身份口径更新

| 项 | 值 |
|---|---|
| `panel_name` | `mdss_dsi_o10u_42_02_0a_dsc_vid` |
| `panel_id` / `panel_build_id` / `panel_type` | `1` / `PC0` / `0` |
| `cell_id` | `<panel-cell-id>` |
| lcd_id strap | TLMM GPIO 27 / GPIO 46（FDT phandle 指向 `/soc/pinctrl@f000000`） |

- **本机激活的 dtbo 面板变体已定版为 `o10u_42_02_0a`**（双供中的 42 变体），不再是「双供未知二选一」；G1/桌面校准应以该变体的 on-command 为准，36 变体只作兼容保留。
- `cell_id=<panel-cell-id>` 与交接记录一致；但**供应商名称映射仍未知**（`PC0`/`panel_id=1` 不得推断为具体厂商），DDIC 型号仍未知。
- strap GPIO27/46 与离线 dtbo 解析一致，触摸双供选择逻辑的引脚面得到本机旁证；strap 电平值本身未采集，Linux 侧读值语义仍待探针。

## 5. 电池口径更新

| 项 | 值 |
|---|---|
| 型号 | `O10U_7550mah_90w` |
| 设计容量 | 7,550,000 µAh（7550 mAh） |
| `charge_full` | 6,479,000 µAh（6479 mAh，约为设计值 85.8%） |
| 循环次数 | 5 |
| 温度/健康 | 32.4 °C / `Good`，Li-poly |

- 设计容量 7550 mAh 本机实证，关闭「样本值 vs 本机」疑问；供应商（atl/lwn 双供）仍未知，型号串不含供应商信息。
- `charge_full` 仅为设计值 85.8% 与循环数 5、健康 Good **不自洽**：不得据此宣称电池衰减 14%，也不得据此标定 battery-guard 阈值。可能为电量计未完成学习/口径差异，属未知；guard 标定仍须受控充放电曲线（G-C3），本快照只登记原始值。
- 74% 为采集时刻值，探针门禁电量须当天复测。

## 6. COW / Virtual A/B 与 userdata 口径更新

- `lpdump` 快照状态：update state `none`、snapuserd/userspace snapshots/io_uring/o_direct/skip_verification 均为 `0`、COW merge size `0`、无 rollback/forward-merge indicator、source fingerprint 空。**采集时刻无进行中的 OTA 快照合并**；此为时变状态，探针/分区操作当天必须复查，出现非 `none` 即停。
- Virtual A/B 属性启用（`ro.virtual_ab.enabled=true`、compression/userspace snapshots/batch writes/io_uring 均为 true）；metadata version 10.2、slot count 3、header flags `virtual_ab_device`。boot indicator 为 `booting from unknown slot`，与槽位 `_a`（属性/by-name）并存登记，不据此改判槽位。
- `userdata`（`/dev/block/sda34`）514,026,614,784 B（478.72 GiB）；报告称可用 264,687,104,000 B（246.51 GiB）。注：原始证据 `storage_state.txt` 中 `df` 因参数不支持失败，空闲量只有报告文本（`stat -f` 数值）支撑、无独立原始文件，证据等级按「报告值」登记；布局设计仍只用约数并标注估算，实施前实测。
- by-name 共 136 项、39 对 A/B；关键分区大小：`boot_a` 96 MiB、`init_boot_a` 8 MiB、`vendor_boot_a` 96 MiB、`dtbo_a` 24 MiB、`vbmeta_a` 128 KiB、`recovery_a` 100 MiB、`metadata` 64 MiB、`persist` 32 MiB。

## 7. KSU/SUSFS 与哈希登记

- `ksud 2.1.1 (uapi: 7)`，管理器 `KernelSU_SUSFS`，`finasu-sui v13.5.4.3`，已装模块 18 项（清单见包内 `ksu_modules.tsv`，本文不逐项复制）。
- SUSFS 启用 `hide_mounts`、`avc_spoof`、uname spoof（伪装为 stock `6.6.77-android15-8-g4a507830d890-ab13636293-4k`）与 cmdline spoof；真实 `/proc/version` 为自定义内核 `6.6.77-android15-8-g8d05d8f2439f6-ab10018436-4k`。**再次实证 R-001 纪律**：uname/cmdline/boot 属性均可被伪装，不得据此判断锁状态或内核基线；`fgetpriority`/`nomount` 的 `susfs_hide_modules` 控制不可用（两项失败登记）。
- 启动链哈希（`boot_a`/`init_boot_a`/`vendor_boot_a`/`dtbo_a`/`vbmeta_a`/`recovery_a`）与敏感分区哈希（`persist`/`modemst1`/`modemst2`/`fsg`/`fsc`）已在包内登记，文件哈希经 §1 复核；本文不重复抄录哈希值以外的任何内容，引用时以包内 `boot_chain_hashes.txt`/`sensitive_hashes.txt` 为准。整镜像拷贝未执行，哈希不能替代镜像备份。

## 8. 对门禁的影响（不变项）

- ★备份仍未满足：启动链/敏感分区只有哈希、无整镜像；userdata 文件级备份未执行；研究成果异地快照未执行。**探针 verdict 仍 NO-GO**，P-06..P-22 中与本包相关的静态项（槽位/版本/面板/电池/COW 快照）已获得基线值，但当天复测与单独探针授权要求不变。
- 本包未采集：GPT 原始表项、ARB/`anti_version` 设备侧值、strap 电平、电池供应商、面板供应商名/DDIC、逐分区与官方包的字节比对。上述仍为开放项，不得以本包宣称关闭。
- 集成线待回填：RISK_REGISTER R-004/R-066、EVIDENCE_INDEX 本包登记、PROJECT_STATUS/TASK_BOARD 口径、RESEARCH_INDEX 指针。本文先行作为口径依据，冲突时以本文实测值为准、历史推论降级。
