# ONYX-LINUX 风险登记（整合版，2026-12-24）

共 63 条，明细保留在原文件（不覆盖历史）：
- R-001..R-041：docs/risk/RISK_REGISTER_UPDATE.md（高24/中13/低4，R-001 高→中）
- R-042..R-063：docs/risk/RISK_REGISTER_SUPPLEMENT.md（高16/中6，父子映射防重复计权）

## 最高残余风险
- R-034 ramdisk/FDT/DT 交接未解
- R-035 KMI CRC 真实匹配未验证
- R-051 / R-055（见补充登记）
- R-033 槽位重试消耗未知
- 恢复骨干未成立：官方包 T1 线索、ARB 未知、备份 ★ 门禁未满足、异地快照缺失

## 全局停止条件
任一成立即停相关阶段：备份门禁缺失、镜像哈希/验收不符、电量/恢复预案未确认、证据不足报 PASS、需写分区/GPT/切槽/重锁而无单独授权、敏感数据外传风险。详见两份登记与 RECOVERY_BACKUP_CHECKLIST.md。

## 2026-12-24 并行 L 更新（KMI / 签名 / super 矛盾新证据）

> 本节为追加更新，不改写上方及两份明细登记的历史结论。证据来源：
> [KMI_REAL_ANALYSIS_2026-12-24.md](docs/kernel/KMI_REAL_ANALYSIS_2026-12-24.md)、
> [PROTECTED_SIGNING_2026-12-24.md](docs/kernel/PROTECTED_SIGNING_2026-12-24.md)、
> [DUAL_BOOT_PARTITION_LAYOUT.md](docs/recovery/DUAL_BOOT_PARTITION_LAYOUT.md) §1。
> 均为同版本官方国行样本 `OS3.0.303.0.WOLCNXM` 的主机侧离线实测；
> 样本与本机逐字节等同（U1）仍未证，不得把样本结论写成本机实测。

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-035 KMI CRC 全量匹配 | 高 | **中（门禁不变）** | 样本侧已关闭大半：925 条 `.ko` 全解析（哈希与 manifest 逐条一致）、导入唯一符号 6344 跨模块期望 CRC 冲突 0、模块间互引 mismatch 0、`module_layout` CRC 三来源全同 `0x4e276f37`（vermagic 6.6.57/6.6.77 伪矛盾实证）；原厂内核导出 8692 条，vendor 必需 3905 符号 3905/3905 CRC 全等，`kmi-check` 对原厂 PASS 6344/6344。风险性质由「数据未取得」变为「候选自建内核待证」：关闭须候选 stock 与叠 fragment 两版 symvers 对 3905 必需集逐符号全等（构建已获用户批准、进行中，结果未出前不预称通过），且须同时满足 R-064。任一 mismatch 未定位仍停，不以容忍补丁绕过 |
| R-013（R-035 父条） | 中 | 中（不变） | vermagic 伪矛盾与 CRC 样本侧已实证；fragment/工具链/protected 仍可破局，见 R-064/R-065 |
| R-057 样本世代漂移/不等同 | 中 | 中（不变） | 同版本国行样本已取得且计数（394/96/435）与本机记录吻合、世代自证通过；U1 本机逐字节等同仍未知，结论上限仍为「同版本官方样本」 |
| R-004 `super` 大小矛盾 | 中 | **中（不变，不关闭）** | 离线新证据偏向 11.0 GiB：官方包 super raw 11,811,160,064 B（恰 11.0 GiB）、LP 组 maximum ≈10.99 GiB、A 槽 8 逻辑分区求和 ≈9.53 GiB，与 `sda33` 11.0 GiB 一致；与 lpdump 7.5 GiB 及「A 槽已用 7612.91/7680 MiB」不可能同时成立，lpdump 一值疑误读/口径不同（理论兼容推论）。设备侧 GPT 未实测，R-004 不关闭；布局计算仍不得引用 super 尺寸/余量，见 R-066 |
| R-036 存储布局/OTA | 中（不落盘时） | 中（不变） | super 组内约 1.46 GiB 未分配量级不改变选项 C（super 内放 Linux）否决：OTA 重建 super 仍覆盖其中逻辑分区 |
| 恢复骨干（上方最高残余行） | 未成立 | **文件级就绪、仍未成立** | 官方同版本 Fastboot 包已下载并过六步核验（SHA256 `b3a4f529…`，10,781,814,919 B，`anti_version=1`，vbmeta flags=0）；但设备侧 ARB 未核、备份 ★ 门禁未满足、异地快照缺失、恢复未演练。不得承诺「刷官方包即可恢复」 |

### 新增条目（父子映射，统计勿与父条重复计权）

| 条目 | 风险 | 残余 | 缓解/门禁 |
|---|---|---|---|
| R-064【新增】签名/protected 第二道门（父：R-035/R-013）：CRC 全等不覆盖签名层。system_dlkm 96/96 为一次性构建密钥 PKCS#7 签名，候选内核换钥后必然降级为 unsigned/vendor 身份（结构性不可复现）；vendor 829 条全未签名，原厂 `MODULE_SIG_PROTECT=y`。候选构建 protected-exports 表默认非空、unprotected 表状态与 whitelist 口径联动，两表不对称最易漏检；unsigned cfg80211/mac80211 等导出若命中 protected 表将被拒载（命中数待 r15 清单/生成头核对，未证）。暴露面量化较小：unsigned→signed 仅 14 边/10 符号（rfkill 8 + libarc4 2），同名导出重叠仅 `zs_*` 11 个；license 层干净。另 `FW_CS_DSP`、`ANDROID_GKI_VFS_EXPORT_ONLY` 两 namespace 提供方未证，缺失即拒载 | **高** | KMI 门关闭标准追加：候选 CRC 全等 **且** 两张生成表条数/交集清单入档；保留 protected 表须先与 4189 unsigned + 351 降级 signed 导出求交，清空清单或重签 system_dlkm 须记 DECISION_LOG 明示安全取舍，不得默认；探针观察 `exports protected symbol`/`Protected symbol` 拒载日志 |
| R-065【新增】ACK 基线误认与文档漂移（父：R-035/R-013）：样本内核实为 ACK r15 commit `4a507830d890…`（tag `android15-6.6-2025-03_r15`），此前多份文档的 `8d05d8f2…` 是设备 KSU 内核对应的 deprecated 分支 HEAD（晚约 9.5 个月）。同 KMI 世代 CRC 应一致属推断未实测；若误以 8d05 构建比对或引用其 defconfig 结论（如 USB gadget 审计基线），结论口径错位。另既有 `vendor-deps.py` 导出解析对真实样本计数错误（结论已以新脚本 + kmi-check 为准），工具信任须逐项复核 | 中 | 候选构建与比对只认 r15；引用旧文档 8d05 表述时按基线修正理解，关键结论（fragment、USB config）在 r15 上复核后才升级；vendor-deps 仅依赖图部分可参考，修复前不作导出计数依据 |
| R-066【新增】super 余量误用（父：R-004/R-036）：离线证据显示 super 组内约 1.46 GiB 未分配量级，易被误读为「Linux 可用空间」或据此放松独立分区方案；且 11.0 GiB 推论若被当作设备实测，会掩盖 GPT 未核状态 | 中 | 该余量明确不得计入 Linux 可用空间，选项 C 否决不变；11.0 GiB 只作理论兼容推论记录，R-004 关闭须设备侧 GPT 只读快照对账（PL-02） |

### 最高残余风险（更新后）

- R-034 ramdisk/FDT/DT 交接未解、R-051 UDC/角色/ADSP 链、R-055 RamManager 踩踏（不变，须探针 dump 证伪）
- **R-064 签名/protected 第二道门（新增，残余高）**——与 R-035 同属 KMI 门，候选构建时一并核对
- R-035 降为中但门禁不变：候选两版 symvers + R-064 两表入档前，KMI 门不关闭、不进探针
- R-033 槽位重试消耗未知（不变）
- 恢复骨干文件级就绪但仍未成立：设备侧 ARB 未核、备份 ★ 门禁未满足、异地快照缺失

全局停止条件不变；追加一条：候选构建未记录 protected/unprotected 两张生成表条数与交集，即视为 KMI 验收不完整，停在主机侧补核，不进探针。

## 2026-12-24 并行 CP 更新（设备只读采集实测回填）

> 本节为追加更新，不改写上方历史结论。依据：[DEVICE_COLLECTION_2026-12-24.md](docs/evidence/DEVICE_COLLECTION_2026-12-24.md)（线 CE），用户上传只读采集包（11:39 快照，证据 13/13 哈希 OK），主机侧未接触设备。时变值（电量/COW/userdata 空闲）探针当天复测。

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-004 `super` 大小矛盾 | 中（不关闭） | **中（不变，部分关闭）** | 「块设备多大」子项实测关闭：本机 `super` 11,811,160,064 B = 11.0 GiB（双证），取代离线推论。但 `lpdump` metadata 8,053,063,680 B（7.5 GiB）经复算自洽（A 槽 extent 求和 ≈7.434 GiB），是本机真实值，**推翻上方「lpdump 一值疑误读」推论**：metadata 只覆盖前 7.5 GiB，尾部 3.5 GiB 未被覆盖、原因未知（预留/扩容/未更新均不得猜测定版），OTA/COW 是否会占用尾部未知。GPT 原始表项未采集，PL-02 未满足；R-004 整体不关闭，关闭须 GPT 只读快照对账 + metadata 尾部成因证据 |
| R-066 super 余量误用 | 中 | **中（不变，口径加强）** | 误用对象由「组内约 1.46 GiB 未分配」更新为实测口径：metadata 外尾部 3.5 GiB + 组内约 67 MiB 余量，**均不得计入 Linux 可用空间**，不得据此放松独立分区方案或改写 super metadata（破坏性操作，单独授权）；选项 C 否决不变 |
| R-057 样本世代漂移/不等同 | 中 | 中（不变） | 本机版本 `OS3.0.303.0.WOLCNXM`/补丁 2026-03-01 与官方样本同版本，U1「同版本」得支持；逐分区字节等同仍未证（启动链只有哈希、未与官方包逐项比对），结论上限不变 |
| R-001 锁状态判读 | 中 | 中（不变，再实证） | 本机 SUSFS 伪装 uname（冒充 stock r15 串）/cmdline、隐藏 mounts，真实 `/proc/version` 为自定义内核；属性/uname 不得判锁或定基线纪律再实证，不得重锁/关保护验证 |
| 恢复骨干 | 文件级就绪、未成立 | **不变** | 本包启动链/敏感分区只有哈希、无整镜像，哈希不能替代备份；★备份、userdata 文件级备份、异地快照、设备侧 ARB 仍缺，探针 NO-GO 不变 |

### 新增观察（不新增编号，防重复计权）

- **电池 `charge_full` 不自洽**（父：功耗/battery-guard）：6479 mAh 为设计值 85.8%，与循环 5、健康 Good 不自洽；不得宣称衰减 14%，不得据此标定 guard 阈值，标定仍须受控充放电曲线，未标定前 guard 阈值保持占位 fail-closed。
- **面板身份定版**（父：G1 显示门禁）：本机 `o10u_42_02_0a`（`cell_id=<panel-cell-id>`）关闭双供二选一；供应商名/DDIC/strap 电平未知，`panel_id=1`/`PC0` 不得推断厂商，36 变体兼容保留不删。
- **COW 时变性**（父：R-036 存储/OTA）：采集时 update state `none` 仅为快照；探针/分区操作当天复查，非 `none` 即停。userdata 可用约 246.51 GiB 为报告值（无独立原始文件），布局只用约数、实施前实测。

最高残余风险不变（R-034/R-051/R-055/R-064/R-033 与恢复骨干未成立）；全局停止条件不变，追加一条：以采集快照的时变值（电量/COW/空闲）代替探针当天复测放行，即停。

## 2026-12-24 并行 DB 更新 V3（写入面 / 供给 / 登记滞后）

> 本节为追加更新，不改写上方历史结论。依据：[CONSISTENCY_V3_2026-12-24.md](docs/audit/CONSISTENCY_V3_2026-12-24.md)（V3-01..13）、[STAGE_REPORT_V3_2026-12-24.md](docs/STAGE_REPORT_V3_2026-12-24.md) 及下表专题。主机侧登记 only，未碰设备。**计数口径：顶部「共 63 条」为历史时点；并行 L 后至少 66 条，本节新增 R-067..R-072 后至少 72 条**，父子映射防重复计权，不得再称 63/66 为全集。最高残余集合暂不变（R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立），探针 NO-GO 不变。

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-034 ramdisk/FDT/DT 交接 | 高 | **高（不变，子项关闭）** | `ramoops_region 0xa3500000+4 MiB` 位置离线关闭、与 FD 区不重叠（[RESERVED_MEM_2026-12-24.md](docs/hardware/RESERVED_MEM_2026-12-24.md)）；但 overlay 合并完整性、RamManager/内存图标记、动态池落位、运行时 x0/FDT 仍未证。位置关闭 ≠ 交接成立，关闭仍须探针观测 |
| R-035 / R-064 KMI 与签名门 | 中 / 高 | **不变** | 候选构建进行中、无 symvers/protected 两表落盘（审计时点候选目录为空）；样本侧 PASS 不得预称候选通过。关闭标准不变：两版 symvers 对 3905 全等且两表交集入档，签名三选一等两表后定版 |
| R-004 / R-066 super | 中 / 中 | **不变（成因面新增挂接）** | 块设备 11.0 GiB 子项关闭、metadata 7.5 GiB 真实、尾部 3.5 GiB 成因未知（[SUPER_CAUSE_2026-12-24.md](docs/hardware/SUPER_CAUSE_2026-12-24.md)）：OTA/恢复路径是否占用或扩域尾部无公开证据保证，不得指认成因、不得改 metadata 扩域或缩 GPT。旧「1.46 GiB 未分配 / lpdump 疑误读」表述已作废、不得再引用；组内余量约 67 MiB 与约 62 MiB 两口径（extent 求和差 vs 末端差）集成批须统一标注。R-004 关闭仍须 GPT 只读快照对账（PL-02）+ 尾部成因证据 |
| 恢复骨干 / G-D5 | 文件级就绪、未成立 | **不变（G-D5 部分关闭）** | vbmeta 离线链 15 分区结构/RSA-4096/hash 复算通过，hashtree super 外 2/8 逐字节吻合、剩余 6/8 仅复算设计（[VBMETA_CHAIN_2026-12-24.md](docs/recovery/VBMETA_CHAIN_2026-12-24.md)、[HASHTREE_REST_2026-12-24.md](docs/recovery/HASHTREE_REST_2026-12-24.md)）。离线一致性 ≠ 设备信任根/ARB 已验；★备份整镜像、userdata 文件级、异地、逐分区本机比对、真实演练仍缺。采集包哈希不得误读为备份满足 |
| 图形路线（旧「可能需 yupei 补丁 / Gallium 备选」） | 待验 | **降级为历史表述** | 裸 chip-id 通配匹配 825（源码依据）、上游 Gallium 无 KGSL 后端、GL 唯一 Zink→Turnip 已记 DECISION_LOG V3。残余转入运行时 patch 字节、pin 版 Mesa 三复跑、GMU 固件本体未定位/zap 保留区；L0 GPU OUT 不变，源码匹配 ≠ 渲染验证 |
| 面板双供身份 | 未知 | **节点身份关闭** | 本机 `o10u_42_02_0a` 三字段互证定版；tm/csot、DDIC、strap 电平、触摸固件选择仍未知，不得反推。换屏/换机后失效重采；Linux modeset/背光/触摸零验证，G1/G3 不变 |

### 新增条目（父子映射，统计勿与父条重复计权）

| 条目 | 风险 | 残余 | 缓解/门禁 |
|---|---|---|---|
| R-067【新增】SiPolicy 文件系统删除回调（父：探针写入面/R-034 邻接）：`ENABLE_SECUREBOOT=0` 时回调仍注册，任一卷含 `\EFI\Microsoft\Boot\bootmgfw.efi` 且同目录 `SiPolicy.p7b` 可写打开即可被静默删除，进 BDS 即可能、不需选择启动项。触发条件窄、现有分区面不含该组合，但内部卷内容变化（第三方 ROM/REC 写入 FAT 卷）不在介质纪律覆盖内；onyx 实际卷枚举与删除是否发生未知，零上机验证 | **中** | DECISION_LOG V3 二选一（介质纪律 / 禁用回调补丁）探针授权前定版；介质清单禁止组合+登记+前后 diff 为执行面，补丁草案未构建不得称已消除。违规发现即探针结论降级并专项归因 |
| R-068【新增】EFI 变量写入面与后端持久性未知（父：R-034/R-055 邻接）：写入者 V-1..V-9 中厂商 DXE 二进制集（V-3）是否 `SetVariable` 无清单、为最大未知面；Mu-Silicium 变量后端是否真落盘、跨重启/与 HyperOS 共存语义全部未知，不得假设不落盘。BDS 回退介质自动发现、预置 `ufpdevicefw.efi` 默认启动与否、Fat 驱动元数据写同属未证面（介质清单 F-3/F-4/F-7） | **中** | 探针前 H-1..H-4（禁止项扫描/预期写集/基线元数据/复读 diff）；无基线记未知/INCONCLUSIVE，不得以「无变化证据」冒充无变化；非预期变化未归因前 RAM-only 口径降级为未证。显式接受变量写入须单独批准 |
| R-069【新增】`EFI_VARS_PSTORE` 默认启用与 RAM-only 冲突（父：R-068/R-034）：样本 `=y` 且默认启用，pstore console/crash 记录可写 EFI 变量；ramoops 保留区位置已定但 overlay 合并/RamManager 未证，后端优先级无源码依据前不得口头假设无记录落入。另无 KPSS 看门狗，USB 拉起前挂死 = 无日志盲区仍在 | **中** | DECISION_LOG V3 三选一（cmdline 禁用 efivars 首选 / ramoops 唯一后端证据 / 显式接受须单独批准）未定版前探针镜像不默认放行；`panic=` 显式定版，探针人工在场，不以看门狗为回退假设 |
| R-070【新增】固件供给侧未闭包（父：驱动矩阵/L0 远程处理器 OUT）：需求侧 369 token、mdt 契约与对账脚本（自测 22/22）已齐，但 `firmware/vendor-odm-manifest.tsv` 未落盘、vendor/odm 与 WiFi/蓝牙真实清单无产出、mdt 真实对账在回归中为 SKIP；GPU `gen80600_gmu.bin` 本体未定位等单项缺口散在专题。易把「需求清单齐/脚本自测过」误读为供给满足 | **中** | 清单落盘后按供给契约跑对账并回填；在此之前不得宣称固件/分段闭包，SKIP 不折入 PASS，L0 OUT 与专有不分发不变 |
| R-071【新增】dropbear 版本门未断言（父：stage1 SSH/L0 调试通道）：`-D` 需 ≥2025.87、建议 ≥2026.95，旧版未知选项处置未实测（按起不来计）；nixpkgs pin 未求值，版本满足与否未知。若接线漏断言，首发 SSH 通道可能静默起不来或落入权限检查回归口径 | **低** | 构建期断言 `dropbear -V` 版本且 `-h` 含 `-D`、绝对路径、目录模式断言；未断言前不得宣称 stage1 SSH 已就绪。空钥 fail-closed 不变 |
| R-072【新增】索引/流水滞后与哈希指针漂移（父：证据可发现性）：V3 审计时点 RESEARCH_INDEX 未收 45 份、CHANGELOG 止于 CL 批、研究包实测大小/哈希与登记指针不一致（指针已断）；新专题结论若只存在于专题内，探针/构建集成易漏（V3-07 同类已由本批 DB 登记缓解一部分） | **低** | 集成批一次性补收索引+CHANGELOG 批量补记、重打包同批回填实测哈希（避免自引用）；引用计数/哈希带时点。研究包同卷快照不满足异地门禁不变 |

### 新增观察（不新增编号，挂父条防重复计权）

- **热管理用户态缺位**（父：功耗/battery-guard）：纯 Linux 无 thermal-engine 时占位 trip/display cooling 可能空转，QMI 类 cooling 依赖 modem/CDSP 固件响应；L0 只读+guard、禁写 trip/关 cooling/emulation 已记 DECISION_LOG V3，Linux 热功能零验证。
- **设备采集时变性**（父：探针门禁，CP 段已登记）：电量/COW/userdata 空闲为 11:39 快照，`charge_full` 不自洽不得标定；boot indicator `unknown slot` 与槽位 `_a` 并存不得单引其一。探针当天复测，非 `none` 即停（不变）。
- **回归 SKIP 增项**（父：CI 口径）：70/0/4 中固件包大文件与 mdt 真实供给为 SKIP，静态/合成 PASS 非构建/启动/KMI/恢复验证（不变）。

### 最高残余风险（V3 更新后）

- 不变：R-034 交接未解、R-051 UDC/角色/ADSP 链、R-055 RamManager 踩踏、**R-064 签名/protected 第二道门（残余高）**、R-033 槽位重试消耗未知、恢复骨干文件级就绪但未成立。
- 新增探针前置面 R-067/R-068/R-069（残余中）：不定版二选一/三选一、不备变量基线，探针授权不放行；但不取代上述最高残余集合。
- R-035 残余中、门禁不变：候选两版 symvers + R-064 两表入档前 KMI 门不关闭。

全局停止条件不变；V3 追加：① 探针介质含 SiPolicy 禁止组合或未知介质在场；② pstore 三选一未定版即放行探针镜像；③ 无变量基线/diff 宣称零写入/无副作用；④ dropbear 版本未断言宣称 stage1 SSH 就绪；⑤ 供给清单未落盘宣称固件闭包满足——任一成立即停相关阶段，回到主机侧补登记/补核。

## 2026-12-24 并行 EJ 更新：官改系统口径（append-only）

> 本节为追加重估，不改写上方历史结论，不新增风险编号（防重复计权）。依据：[SUPER_CAUSE_2026-12-24.md §8](docs/hardware/SUPER_CAUSE_2026-12-24.md)、[SUPER_METADATA_2026-12-24.md §8](docs/hardware/SUPER_METADATA_2026-12-24.md)。用户 2026-12-24 11:59 Asia/Shanghai 自述当前为官改系统、只改很少、底层与官方通用，并推测 super 7.5 GiB 声明域源于此。主机侧登记 only，未碰设备；风险计数仍至少 72 条，最高残余集合不变，探针 NO-GO 不变。

| 条目 | 重估 | 依据与关闭条件 |
|---|---|---|
| R-004 super 成因子项 | **收窄，残余中（不变）** | 成因最可信解释更新为官改制作/刷入时重建 super/LP metadata（F1–F3 形态 + 用户自述双支撑），成因排查降为可选；但具体环节（官改包自带 super / 刷入工具重建 / 其它）未证，GPT 原始表项/PL-02 仍未采集，R-004 不整体关闭。不得把用户推测升级为已证实成因 |
| R-066 super 余量误用 | **不变** | 官改解释只说明 metadata 为何声明 7.5 GiB，不使 3.5 GiB 物理尾部或声明域内余量变为可用空间；官方恢复/OTA 扩域仍可能覆盖尾部。尾部禁用、不得改 metadata 扩域不变 |
| OTA / 恢复（挂 R-036 与恢复骨干，不新增编号） | **不变** | 官改接受官方 OTA 能否直升、是否覆盖改动、槽位翻转及 7.5 GiB 组上限内扩组行为均未知；OTA 前单独评估、★备份—探针窗口冻结建议不变。官方恢复覆盖官改改动，★整镜像/userdata 文件级/异地门禁不因「改动很少」豁免；「不必在意」不构成处置授权 |
| U1 本机—样本等同（挂既有条目） | **不变，未证** | 「底层通用」支持官方同版本样本继续作分析基线，但改动清单未知，不证明逐分区字节等同；super 内部等同已被实测否定。官改不得等同 AOSP/移植类第三方 ROM 套用风险口径，也不得反向宣称等同官方原厂状态 |

全局停止条件不变；EJ 追加一条表述纪律：以「官改改动很少」为由跳过★备份、OTA 单独评估、U1 核对或尾部禁用，即停相关阶段，回到主机侧补登记/补核。

## 2026-12-24 并行 EY 更新 V4（工具层增量 / 关键路径无结果）

> 本节为追加重估，不改写上方历史结论，不新增风险编号（防重复计权，计数仍至少 72 条）。依据：[CONSISTENCY_V4_2026-12-24.md](docs/audit/CONSISTENCY_V4_2026-12-24.md)（V4-01..13）、[STAGE_REPORT_V4_2026-12-24.md](docs/STAGE_REPORT_V4_2026-12-24.md)、[DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md) 及下表专题。主机侧登记 only，未碰设备。官改口径已由 EJ 段登记，本节不重复；最高残余集合不变（R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立），探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。**工具/设计层完成度不得折算为 KMI/供给/恢复/探针门禁进度**（V4-05）。

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-035 / R-064 KMI 与签名门 | 中 / 高 | **不变** | 本线时点实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空：无 stock/fragment 两版 symvers、无 protected/unprotected 两表。样本侧 3905/3905、6344/6344 不得预称候选通过；关闭标准不变（两版 symvers 对 3905 全等 + 两表与 4189 unsigned/351 降级 signed 交集入档），签名三选一等两表后定版、不得默认 |
| R-070 固件供给未闭包 | 中 | **不变** | 本线时点实查 `firmware/vendor-odm-manifest.tsv` 仍不存在，vendor/odm 与 WiFi/蓝牙清单未落盘，mdt 真实对账仍 SKIP。需求侧 369 token/脚本自测齐 ≠ 供给满足；清单落盘并跑对账前不得宣称闭包，SKIP 不折入 PASS |
| R-034 ramdisk/FDT/DT 交接 | 高 | **高（不变，子项再关闭）** | dtbo reserved-memory 全扫关闭（[RESERVED_DTBO_2026-12-24.md](docs/hardware/RESERVED_DTBO_2026-12-24.md)：142 fragment 仅三个动保留区，qseecom 动态池 20→200 MiB、新增 shm/splash，合并固定区 46 项，离线样本层）；但 overlay 合并完整性、RamManager 踩踏（R-055）、运行时 x0/FDT 仍未证。离线关闭 ≠ 交接成立，关闭仍须探针观测 |
| 热管理（父：功耗/battery-guard，DB 段观察） | 观察 | **观察（依据补齐，残余不变）** | dtbo 热区全表落盘（[THERMAL_DTBO_2026-12-24.md](docs/hardware/THERMAL_DTBO_2026-12-24.md)：注入 23 区，板级 NTC 12 区 trip 全 125 °C 占位、无 cooling-maps，纯 Linux 不构成自动保护；电池温度认 `batt_therm`，与 `charger_therm` 为两个量不得混用）。battery-guard 阈值三类分表登记（[BATTERY_GUARD_THRESHOLDS_2026-12-24.md](docs/hardware/BATTERY_GUARD_THRESHOLDS_2026-12-24.md)），45/50 °C 保守占位、登记 ≠ 标定，`charge_full` 不自洽不得标定不变。L0/L1 只读+guard、禁写 trip/关 cooling/emulation 不变 |
| R-071 dropbear 版本门未断言 | 低 | **低（不变，阻塞定位）** | staging T1–T3 合成满足（模板入仓、materializer 自测 26/26、[STAGING_T3_E2E_2026-12-24.md](docs/nixos/STAGING_T3_E2E_2026-12-24.md) 三项验收实测），但 dropbear T5 冒烟本机无 ≥2026.95 二进制、当前不能跑（[DROPBEAR_SMOKE_2026-12-24.md](docs/nixos/DROPBEAR_SMOKE_2026-12-24.md) 记 `SMOKE_BLOCKED`；自建路线评估见 [DROPBEAR_BUILD_2026-12-24.md](docs/nixos/DROPBEAR_BUILD_2026-12-24.md)，未下载未编译）。物化/合成 PASS 不证 SSH 登录可用；版本断言（`-V` ≥2026.95 且 `-h` 含 `-D`）与真实钥注入（用户动作）未齐前不得宣称 stage1 SSH 就绪，空钥 fail-closed 不变 |
| R-067/R-068/R-069 探针写入面 | 中/中/中 | **不变** | P-05M 介质子门禁已挂 runbook/日志模板/主机清单、介质扫描脚本自测 38/38 接回归（[PROBE_MEDIA_2026-12-24.md](docs/boot-chain/PROBE_MEDIA_2026-12-24.md)），为执行面备齐；但 SiPolicy 二选一（A 介质纪律现为唯一防线 / B 禁用回调补丁草案未构建）与 pstore 三选一、EFI 变量基线 H-1..H-4 仍未定版/未执行。未定版探针不放行，「RAM-only = 零写入」维持目标表述 |
| 恢复骨干 / G-D5 | 文件级就绪、未成立 | **不变** | hashtree 执行准备定版（[HASHTREE_EXEC_PREP_2026-12-24.md](docs/recovery/HASHTREE_EXEC_PREP_2026-12-24.md)：执行门 E-1..E-5、禁降级开关），但 `super.img` 未解出、W manifest 未产出，hashtree 仍 2/8、FEC 未验；启动链样本区段冻结表已备（[BOOT_SEGMENT_FREEZE_2026-12-24.md](docs/evidence/BOOT_SEGMENT_FREEZE_2026-12-24.md)），本机区段采集未授权未执行，整分区哈希不等不能判定有效内容被改、官改背景下判定目标为差异定位。vbmeta 盐归纳更正已回填（[VBMETA_CHAIN_2026-12-24.md](docs/recovery/VBMETA_CHAIN_2026-12-24.md) §7：boot 内嵌描述符盐与顶层不同，7/7 数值结论不变）。★整镜像/userdata 文件级/异地/ARB 仍缺，哈希与冻结表不替代备份 |
| R-072 索引/登记漂移 | 低 | **低（不变，未关闭）** | V4 审计时点 RESEARCH_INDEX 未收 11 份、证据哈希 1 FAIL 为并行接线续改脚本登记未同批同步；回归计数多口径并存（EB 11:59 CST 实跑 75/0/7，其后接线首跑含登记漂移 FAIL，引用必须带时点、预期值不得当实测）。研究包已推进至 292 条目快照（同卷不满足异地门禁），登记同步留集成批。哈希吻合只证登记与字节一致 |
| 图形路线（挂既有条目） | 待验 | **表述收窄，残余不变** | 「yupei 补丁不再必需」只对含 825 条目的 Mesa 主线成立；pin Mesa 26.3.3 设备表无 825 条目、checker FAIL（[MESA_PIN_2026-12-24.md](docs/nixos/MESA_PIN_2026-12-24.md)），回移草案 checker PASS_STATIC_ONLY 9/0 未应用未构建（[mesa-825-backport.md](patches-draft/mesa-825-backport.md)），M0 路径 A 回移 vs B 整 pin 升级待决（[MESA_OVERLAY_LANDING_2026-12-24.md](docs/nixos/MESA_OVERLAY_LANDING_2026-12-24.md)）。checker PASS 只关设备识别逻辑面，等价性残余/运行时 chip_id/GMU/zap 未关闭，L0 GPU OUT 不变 |
| OTA / L-006（挂 R-036） | 中 | **不变** | OTA payload 解析器落盘接回归（自测 22/22、blob 永不读、签名恒不验、L-006/PL-04 恒 false），但无真实 OTA 样本，onyx 写入集/固件分区归属/官改 OTA 路径仍未知，L-006 未关闭。★备份—探针窗口冻结 OTA 建议、OTA 前单独评估不变；清单无某名不证明运行时不触碰 |

### 新增观察（不新增编号，挂父条防重复计权）

- **桌面/输入设计层推进**（父：G1..G6 门序）：desktop host 分档 D0–D3 与中文输入/缩放勾选材料已备（[DESKTOP_HOST_2026-12-24.md](docs/nixos/DESKTOP_HOST_2026-12-24.md)、[INPUT_SCALE_2026-12-24.md](docs/nixos/INPUT_SCALE_2026-12-24.md)），档位开启以 G 门实测为前置、整数缩放 2 冻结、默认 Fcitx5+Rime 待实测；未改构建输入，不得叙述为桌面可构建/可用，Mesa M0 未定版前骨架不引用 overlay。
- **super 组内余量双口径**（父：R-066，V4-12）：末端余量约 62 MiB 与 extent 求和差约 67 MiB（含间隙）为口径差非事实冲突，集成批统一标注；两者均禁用不变。

### 最高残余风险（V4 更新后）

- 不变：R-034 交接未解、R-051 UDC/角色/ADSP 链、R-055 RamManager 踩踏、**R-064 签名/protected 第二道门（残余高）**、R-033 槽位重试消耗未知、恢复骨干文件级就绪但未成立。
- 探针前置面 R-067/R-068/R-069（残余中）不变：SiPolicy/pstore 未定版、变量基线未备，探针授权不放行。
- 关键路径无结果（候选目录空、供给清单缺）与工具层进展须分开陈述，不得折算门禁进度。

全局停止条件不变；V4 追加表述纪律：① 以 staging 合成/Mesa checker/OTA 解析器/回归 PASS 宣称 SSH 就绪、渲染验证、L-006 关闭或启动验证；② 以 hashtree 执行准备宣称 8/8；③ 引用回归计数/研究包哈希不带时点或把预期值当实测——任一成立即停相关宣称，回到主机侧补登记/补核。

## 2026-12-24 并行 FO 更新 V5（一致性 V5 / 关键路径仍无结果）

> 本节为追加重估，不改写上方历史结论，不新增风险编号（防重复计权，计数仍至少 72 条）。依据：[CONSISTENCY_V5_2026-12-24.md](docs/audit/CONSISTENCY_V5_2026-12-24.md)（V5-01..08，约 12:07 CST）、[STAGE_REPORT_V5_2026-12-24.md](docs/STAGE_REPORT_V5_2026-12-24.md)、[BRIEFING_V5_2026-12-24.md](docs/BRIEFING_V5_2026-12-24.md) 及下表专题。主机侧登记 only，未碰设备。最高残余集合不变（R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立），探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。**看板/决策材料/判据机检化等登记与工具层完成度不得折算为 KMI/供给/恢复/探针门禁进度**（V5-03）。

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-035 / R-064 KMI 与签名门 | 中 / 高 | **不变** | 本线 2026-12-24 12:09 CST 实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项）：无 stock/fragment 两版 symvers、无 protected/unprotected 两表。样本侧 3905/3905、6344/6344 不得预称候选通过；关闭标准不变（两版 symvers 对 3905 全等 + 两表与 4189 unsigned/351 降级 signed 交集入档），签名三选一等两表后定版、不得默认 |
| R-070 固件供给未闭包 | 中 | **中（不变，音频子清单部分落盘）** | vendor/odm 音频清单已落盘（[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)：提取链自校验、音频相关 370 行、odm Fluence 双套 ACDB、AW+SIA 双功放同路径协同、ACF/`sipa.bin` 定版）；但本线 12:09 CST 实查全量 `firmware/vendor-odm-manifest.tsv` 仍不存在，WiFi/蓝牙清单与 mdt 真实对账仍未闭包，ADSP 固件镜像本体不在 vendor/odm。音频子清单 ≠ 供给闭包，SKIP 不折入 PASS，ACDB 选套/保护参数/AW PID 仍未知，禁止跨 SKU 替代不变 |
| 恢复骨干 / G-D5（hashtree） | 文件级就绪、未成立 | **不变（执行中，未关闭）** | hashtree 真实六分区执行线已选择性解出 `firmware/scratch-hashtree/super.img`，本线 12:09 CST 实查约 2.87 GB 且仍在增长（预期 sparse 约 10.2 GB 量级），未见全六结果登记。执行中/部分文件/烟雾子集均不构成证据，hashtree 仍 2/8、FEC 未验；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8。部分解出文件不得作对账输入，scratch 专有内容不入研究包、不分发。★整镜像/userdata 文件级/异地/ARB 仍缺 |
| R-072 索引/登记漂移 | 低 | **低（不变，结构性复发确认）** | V5-01/V5-02：回归计数随接线合法推进（75→77→79），引用必须带时点；任何被登记文件追加（含登记同步本身）即令证据哈希失效一处，55/0/1 只在同步后窗口成立。V5 审计口径为 EU 79/1/9 实跑（唯一 FAIL 登记漂移）+ 预期 80/0/9 待复跑；其后并行线对 80 口径的登记时点互有先后，集成批终局复跑前不得把 80/0/9 当作已定版实测引用。研究包已滚动至 299 条目快照（同卷不满足异地、登记待集成批），简报/阶段报告 V4 数字已被取代、单独引用得旧口径（V5-05） |
| R-071 dropbear 版本门未断言 | 低 | **低（不变，路线定版未执行）** | 自建路线已定版（pin aarch64 为最终件、x86_64 自建先行上限 `SMOKE_LOGIC_ONLY`、强制 bundled-libtom、≥2026.95 且 `-h` 含 `-D`、源码双验），但源码未下载、T5 仍 `SMOKE_BLOCKED`（V5-07）。路线定版 ≠ 物料到位；版本断言与真实钥注入（用户动作）未齐前不得宣称 stage1 SSH 就绪，空钥 fail-closed 不变 |
| R-067/R-068/R-069 探针写入面 | 中/中/中 | **不变** | V5 审计未发现新冲突，SiPolicy 二选一、pstore 三选一、EFI 变量基线 H-1..H-4 仍未定版/未执行，P-05M 介质子门禁为执行面备齐不替代定版。未定版探针不放行，「RAM-only = 零写入」维持目标表述 |
| R-004 / R-066 super | 中 / 中 | **不变（双口径部分关闭）** | 官改口径已入档（EJ 段），组内余量约 62 MiB（末端）与约 67 MiB（extent 求和差）双口径已在 EY 段与恢复看板标注，历史行单记 67 MiB 引用须以标注为准（V4-12 部分关闭）。3.5 GiB 尾部与声明域余量均禁用、R-004 不整体关闭（GPT/PL-02 仍缺）、OTA 单独评估不变 |
| 决策材料效力（挂探针门禁，不新增编号） | — | **观察** | 决策队列与用户回复模板（[DECISION_QUEUE_2026-12-24.md](docs/DECISION_QUEUE_2026-12-24.md)、[USER_REPLY_TEMPLATES_2026-12-24.md](docs/USER_REPLY_TEMPLATES_2026-12-24.md)）只把五步队列做成最小回复形态，不产生或提前任何授权（V5-08）；用户未回复时默认继续主机侧并行、设备侧不动。②★备份+异地仍为当前唯一需用户拍板项 |

### 最高残余风险（V5 更新后）

- 不变：R-034 交接未解、R-051 UDC/角色/ADSP 链、R-055 RamManager 踩踏、**R-064 签名/protected 第二道门（残余高）**、R-033 槽位重试消耗未知、恢复骨干文件级就绪但未成立。
- 探针前置面 R-067/R-068/R-069（残余中）不变；关键路径无结果（候选目录空、全量供给清单缺、hashtree 执行中未出结果）与工具/登记层进展须分开陈述。

全局停止条件不变；V5 追加表述纪律：① 以音频子清单宣称供给闭包、或以 hashtree 执行中/部分文件宣称 8/8 或 G-D5 关闭；② 把预期或时点互异的 80/0/9 当作已定版实测、或引用回归/研究包数字不带时点；③ 以决策队列/回复模板存在宣称用户已授权——任一成立即停相关宣称，回到主机侧补登记/补核。

## 2026-12-24 并行 GD 更新 V6（V5 口径回填 / dropbear EQ-1 / 关键路径仍无结果）

> 本节为追加重估，不改写上方历史结论，不新增风险编号（防重复计权，计数仍至少 72 条）。依据：[STAGE_REPORT_V6_2026-12-24.md](docs/STAGE_REPORT_V6_2026-12-24.md)、[BRIEFING_V6_2026-12-24.md](docs/BRIEFING_V6_2026-12-24.md)、[CONSISTENCY_V5_2026-12-24.md](docs/audit/CONSISTENCY_V5_2026-12-24.md) 及下表专题。主机侧登记 only，未碰设备。最高残余集合不变（R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立），探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。**看板 V5 回填/报告简报 V6/索引补收等登记层完成度不得折算为 KMI/供给/恢复/探针门禁进度。**

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-035 / R-064 KMI 与签名门 | 中 / 高 | **不变** | 本线 2026-12-24 12:11 CST 实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项）：无 stock/fragment 两版 symvers、无 protected/unprotected 两表。样本侧 3905/3905、6344/6344 不得预称候选通过；关闭标准不变（两版 symvers 对 3905 全等 + 两表与 4189 unsigned/351 降级 signed 交集入档），签名三选一等两表后定版、不得默认 |
| R-070 固件供给未闭包 | 中 | **中（不变）** | 本线 12:11 CST 实查全量 `firmware/vendor-odm-manifest.tsv` 仍不存在；vendor/odm 音频子清单 370 行不替代全量 manifest，WiFi/蓝牙清单（scratch-wifi 约 3.8G 中间物在场、未落清单）与 mdt 真实对账仍未闭包，ADSP 固件本体不在 vendor/odm。SKIP 不折入 PASS，禁止跨 SKU 替代 ACDB/ACF 不变 |
| 恢复骨干 / G-D5（hashtree） | 文件级就绪、未成立 | **不变（执行中，未关闭）** | 本线 12:11 CST 实查 `firmware/scratch-hashtree/super.img` 约 4.0G 且仍在增长，未见全六结果登记。执行中/部分文件/烟雾子集均不构成证据，hashtree 仍 2/8、FEC 未验；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8。scratch 专有内容不入研究包、不分发；★整镜像/userdata 文件级/异地/ARB 仍缺 |
| R-071 dropbear 版本门未断言 | 低 | **低（不变，EQ-1 关闭、T5 未关闭）** | EQ-1 执行批关闭（[DROPBEAR_EQ1_2026-12-24.md](docs/nixos/DROPBEAR_EQ1_2026-12-24.md)：上游 2026.95 取源、签名+清单+第三方三方双验、bundled-libtom 首建 rc=0、`-V` 原文与 `-h` 含 `-D` 实查，源码/产物仓外不入仓不进 initrd）。但 EQ-2/EQ-3 逻辑冒烟未跑（上限 `SMOKE_LOGIC_ONLY`）、pin aarch64 最终件未产出，T5/`SMOKE_PASS_T5` 未关闭；x86_64 自建 PASS 不证 aarch64/设备 SSH，真实钥注入（用户动作）未齐不得宣称 stage1 SSH 就绪，空钥 fail-closed 不变 |
| R-072 索引/登记漂移 | 低 | **低（不变，结构性复发）** | 回归口径推进为 DV 约 12:07 CST 实跑 **80/0/9**（链接 880/0，取代 FO 段「预期 80 待复跑」表述，引用仍须带时点、9 项 SKIP 连同 PASS 引用）；证据哈希 55/0/1 只在同步后窗口成立，任何被登记文件追加（含本节）即再漂移，须集成批同批同步。研究包已滚动至 304 条目/11,166,359 B/SHA256 `be2f9a7f…2965`（本线复算，登记同步留集成批，同卷不满足异地）；V5 简报/阶段报告数字已被 V6 取代、单独引用得旧口径 |
| R-067/R-068/R-069 探针写入面 | 中/中/中 | **不变** | SiPolicy 二选一、pstore 三选一、EFI 变量基线 H-1..H-4 仍未定版/未执行，P-05M 介质子门禁为执行面备齐不替代定版。未定版探针不放行，「RAM-only = 零写入」维持目标表述 |
| 决策材料效力（挂探针门禁，不新增编号） | 观察 | **观察（不变）** | 决策队列五步顺序不变，②★备份+异地仍为当前唯一需用户拍板项；决策队列/回复模板仅为格式材料，不产生或提前任何授权，用户未回复时设备侧不动 |

### 最高残余风险（V6 更新后）

- 不变：R-034 交接未解、R-051 UDC/角色/ADSP 链、R-055 RamManager 踩踏、**R-064 签名/protected 第二道门（残余高）**、R-033 槽位重试消耗未知、恢复骨干文件级就绪但未成立。
- 探针前置面 R-067/R-068/R-069（残余中）不变；关键路径无结果（候选目录空、全量供给清单缺、hashtree 执行中未出结果）与登记/工具层进展须分开陈述，dropbear EQ-1 关闭只关取源/双验/首建逻辑面。

全局停止条件不变；V6 追加表述纪律：① 以 dropbear EQ-1/x86_64 自建宣称 T5 关闭、aarch64 件就绪或 stage1 SSH 就绪；② 以 hashtree 执行中/scratch 增长宣称 8/8；③ 引用 80/0/9 或研究包 304 条目不带时点——任一成立即停相关宣称，回到主机侧补登记/补核。

## 2026-12-24 并行 GP 更新 V7（V6 口径回填 / 一致性 V6 / 关键路径仍无结果）

> 本节为追加重估，不改写上方历史结论，不新增风险编号（防重复计权，计数仍至少 72 条）。依据：[STAGE_REPORT_V7_2026-12-24.md](docs/STAGE_REPORT_V7_2026-12-24.md)、[BRIEFING_V7_2026-12-24.md](docs/BRIEFING_V7_2026-12-24.md)、[CONSISTENCY_V6_2026-12-24.md](docs/audit/CONSISTENCY_V6_2026-12-24.md) 及下表专题。主机侧登记 only，未碰设备。最高残余集合不变（R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立），探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。**看板 V6 回填/报告简报 V7/索引补收等登记层完成度不得折算为 KMI/供给/恢复/探针门禁进度。**

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-035 / R-064 KMI 与签名门 | 中 / 高 | **不变** | 本线 2026-12-24 12:13 CST 实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项）：无 stock/fragment 两版 symvers、无 protected/unprotected 两表。样本侧 3905/3905、6344/6344 不得预称候选通过；关闭标准不变（两版 symvers 对 3905 全等 + 两表与 4189 unsigned/351 降级 signed 交集入档），签名三选一等两表后定版、不得默认 |
| R-070 固件供给未闭包 | 中 | **中（不变）** | 本线 12:13 CST 实查全量 `firmware/vendor-odm-manifest.tsv` 仍不存在；vendor/odm 音频子清单 370 行（[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）不替代全量 manifest，WiFi/蓝牙清单与 mdt 真实对账仍未闭包，ADSP 固件本体不在 vendor/odm。SKIP 不折入 PASS，禁止跨 SKU 替代 ACDB/ACF 不变 |
| 恢复骨干 / G-D5（hashtree） | 文件级就绪、未成立 | **不变（执行中，未关闭）** | 本线 12:13 CST 实查 `firmware/scratch-hashtree/super.img` 5,443,112,448 B 且仍在增长，未见全六结果登记。执行中/部分文件/烟雾子集均不构成证据，hashtree 仍 2/8、FEC 未验；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8。scratch 专有内容不入研究包、不分发；★整镜像/userdata 文件级/异地/ARB 仍缺 |
| R-071 dropbear 版本门未断言 | 低 | **低（不变，EQ-1 关闭、T5 未关闭）** | EQ-1 关闭承 GD 段（[DROPBEAR_EQ1_2026-12-24.md](docs/nixos/DROPBEAR_EQ1_2026-12-24.md)：2026.95 取源双验、bundled-libtom 首建、`-h` 含 `-D` 实查，仓外不入仓）；EQ-2/EQ-3 逻辑冒烟未见结果登记（上限 `SMOKE_LOGIC_ONLY`）、pin aarch64 最终件未产出，T5/`SMOKE_PASS_T5` 未关闭。x86_64 自建不证 aarch64/设备 SSH，真实钥注入（用户动作）未齐不得宣称 stage1 SSH 就绪，空钥 fail-closed 不变 |
| R-072 索引/登记漂移 | 低 | **低（不变，结构性复发、量级放大）** | 一致性 V6 确认：回归 80/0/9 已多跑实测落定（约 12:07–12:09 CST、9 项 SKIP 连同引用、引用带时点），但登记漂移一度放大至证据哈希 52 PASS / 3 FAIL / 1 SKIP，55/0/1 只在同步后窗口成立；任何被登记文件追加（含本节）即再漂移，须集成批同批同步、终局「冻结追加→同步→复跑→只报数字」。研究包已滚动至 308 条目/11,184,943 B/SHA256 `9c8e914f…98d3`（本线复算，指针以登记处现行口径为准，同卷不满足异地）；V6 简报/阶段报告数字已被 V7 取代、单独引用得旧口径 |
| R-067/R-068/R-069 探针写入面 | 中/中/中 | **不变** | SiPolicy 二选一、pstore 三选一、EFI 变量基线 H-1..H-4 仍未定版/未执行，P-05M 介质子门禁为执行面备齐不替代定版。未定版探针不放行，「RAM-only = 零写入」维持目标表述 |
| 决策材料效力（挂探针门禁，不新增编号） | 观察 | **观察（不变）** | 决策队列五步顺序不变，②★备份+异地仍为当前唯一需用户拍板项；决策队列/回复模板仅为格式材料，不产生或提前任何授权，用户未回复时设备侧不动 |

### 最高残余风险（V7 更新后）

- 不变：R-034 交接未解、R-051 UDC/角色/ADSP 链、R-055 RamManager 踩踏、**R-064 签名/protected 第二道门（残余高）**、R-033 槽位重试消耗未知、恢复骨干文件级就绪但未成立。
- 探针前置面 R-067/R-068/R-069（残余中）不变；关键路径无结果（候选目录空、全量供给清单缺、hashtree 执行中未出结果）与登记/工具层进展须分开陈述，dropbear EQ-1 关闭只关取源/双验/首建逻辑面。

全局停止条件不变；V7 追加表述纪律：① 以看板/报告 V7 回填宣称门禁推进、或以 dropbear EQ-1 宣称 T5/SSH 就绪；② 以 hashtree 执行中/scratch 增长宣称 8/8；③ 引用 80/0/9、55/0/1 或研究包 308 条目不带时点、或把同步窗口数字当现行口径——任一成立即停相关宣称，回到主机侧补登记/补核。

## 2026-12-24 并行 GZ 更新 V8（V7 口径回填 / 一致性 V7 / dropbear EQ-2/EQ-3 逻辑面关闭 / 关键路径仍无结果）

> 本节为追加重估，不改写上方历史结论，不新增风险编号（防重复计权，计数仍至少 72 条）。依据：[STAGE_REPORT_V8_2026-12-24.md](docs/STAGE_REPORT_V8_2026-12-24.md)、[BRIEFING_V8_2026-12-24.md](docs/BRIEFING_V8_2026-12-24.md)、[CONSISTENCY_V7_2026-12-24.md](docs/audit/CONSISTENCY_V7_2026-12-24.md)、[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md) 及下表专题。主机侧登记 only，未碰设备。最高残余集合不变（R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立），探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。**看板 V7 回填/报告简报 V8/一致性 V7/索引补收等登记层完成度不得折算为 KMI/供给/恢复/探针门禁进度。**

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-035 / R-064 KMI 与签名门 | 中 / 高 | **不变** | 本线 2026-12-24 约 12:15 CST 实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项）：无 stock/fragment 两版 symvers、无 protected/unprotected 两表。样本侧 3905/3905、6344/6344 不得预称候选通过；关闭标准不变（两版 symvers 对 3905 全等 + 两表与 4189 unsigned/351 降级 signed 交集入档），签名三选一等两表后定版、不得默认 |
| R-070 固件供给未闭包 | 中 | **中（不变）** | 本线约 12:15 CST 实查全量 `firmware/vendor-odm-manifest.tsv` 仍不存在；vendor/odm 音频子清单 370 行（[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）不替代全量 manifest，WiFi/蓝牙清单与 mdt 真实对账仍未闭包，ADSP 固件本体不在 vendor/odm。SKIP 不折入 PASS，禁止跨 SKU 替代 ACDB/ACF 不变 |
| 恢复骨干 / G-D5（hashtree） | 文件级就绪、未成立 | **不变（执行中，未关闭）** | 本线约 12:15 CST 实查 `firmware/scratch-hashtree/super.img` 6,430,709,248 B 且仍在增长，未见全六结果登记。执行中/部分文件/烟雾子集均不构成证据，hashtree 仍 2/8、FEC 未验；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8。scratch 专有内容不入研究包、不分发；★整镜像/userdata 文件级/异地/ARB 仍缺 |
| R-071 dropbear 版本门未断言 | 低 | **低（不变，EQ-2/EQ-3 逻辑面关闭、T5 未关闭）** | EQ-2/EQ-3 逻辑冒烟关闭至上限 `SMOKE_LOGIC_ONLY`（[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)：x86_64 EQ-1 件、SMK-01..09/11/12 全过含权限负例与 forced-command 语义、SMK-10 按定版记 BLOCKED，临时钥跑后删除不入仓）。但 S-C pin aarch64 身份未闭合、不是 `SMOKE_PASS_T5`，busybox applet 形态与 pin 件 NSS 面未证；x86_64 逻辑 PASS 不证 aarch64/设备 SSH，真实钥注入（用户动作）未齐不得宣称 stage1 SSH 就绪，空钥 fail-closed 不变 |
| R-072 索引/登记漂移 | 低 | **低（不变，结构性复发）** | 一致性 V7 确认核心路线无新冲突、回归 80/0/9 口径定版（约 12:07–12:09 CST 多跑实测、9 项 SKIP 连同引用、引用带时点）；登记漂移一度 53/2/1，其后同步窗口证据哈希 55/0/1（约 12:13 CST），只在同步后窗口成立，任何被登记文件追加（含本节）即再漂移，须集成批终局同步。研究包本线实测已再滚动至 312 条目/11,214,391 B/SHA256 `cb676176…4157`（指针以登记处现行口径为准，同卷不满足异地）；V7 简报/阶段报告数字已被 V8 取代、单独引用得旧口径 |
| R-067/R-068/R-069 探针写入面 | 中/中/中 | **不变** | SiPolicy 二选一、pstore 三选一、EFI 变量基线 H-1..H-4 仍未定版/未执行，P-05M 介质子门禁为执行面备齐不替代定版。未定版探针不放行，「RAM-only = 零写入」维持目标表述 |
| 决策材料效力（挂探针门禁，不新增编号） | 观察 | **观察（不变）** | 决策队列五步顺序不变，②★备份+异地仍为当前唯一需用户拍板项；决策队列/回复模板仅为格式材料，不产生或提前任何授权，用户未回复时设备侧不动 |

### 最高残余风险（V8 更新后）

- 不变：R-034 交接未解、R-051 UDC/角色/ADSP 链、R-055 RamManager 踩踏、**R-064 签名/protected 第二道门（残余高）**、R-033 槽位重试消耗未知、恢复骨干文件级就绪但未成立。
- 探针前置面 R-067/R-068/R-069（残余中）不变；关键路径无结果（候选目录空、全量供给清单缺、hashtree 执行中未出结果）与登记/工具层进展须分开陈述，dropbear EQ-2/EQ-3 关闭只关 x86_64 逻辑面。

全局停止条件不变；V8 追加表述纪律：① 以看板/报告 V8 回填宣称门禁推进、或以 dropbear `SMOKE_LOGIC_ONLY` 宣称 T5 关闭/aarch64 件就绪/stage1 SSH 就绪；② 以 hashtree 执行中/scratch 增长宣称 8/8；③ 引用 80/0/9、55/0/1 或研究包 312 条目不带时点、或把同步窗口数字当现行口径——任一成立即停相关宣称，回到主机侧补登记/补核。

## 2026-12-24 并行 HL 更新 V9（V8 口径回填 / 一致性 V8 / 关键路径仍无结果）

> 本节为追加重估，不改写上方历史结论，不新增风险编号（防重复计权，计数仍至少 72 条）。依据：[STAGE_REPORT_V9_2026-12-24.md](docs/STAGE_REPORT_V9_2026-12-24.md)、[BRIEFING_V9_2026-12-24.md](docs/BRIEFING_V9_2026-12-24.md)、[CONSISTENCY_V8_2026-12-24.md](docs/audit/CONSISTENCY_V8_2026-12-24.md)、[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md) 及下表专题。主机侧登记 only，未碰设备。最高残余集合不变（R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立），探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。**看板/报告简报 V9/一致性 V8/索引补收等登记层完成度不得折算为 KMI/供给/恢复/探针门禁进度；V8 后唯一实质增量为 dropbear EQ-2/EQ-3 逻辑面关闭（上限 `SMOKE_LOGIC_ONLY`），无门禁跨越。**

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-035 / R-064 KMI 与签名门 | 中 / 高 | **不变** | 本线 2026-12-24 12:16 CST 实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项）：无 stock/fragment 两版 symvers、无 protected/unprotected 两表。样本侧 3905/3905、6344/6344 不得预称候选通过；关闭标准不变（两版 symvers 对 3905 全等 + 两表与 4189 unsigned/351 降级 signed 交集入档），签名三选一等两表后定版、不得默认 |
| R-070 固件供给未闭包 | 中 | **中（不变）** | 本线 12:16 CST 实查全量 `firmware/vendor-odm-manifest.tsv` 仍不存在；vendor/odm 音频子清单 370 行（[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）不替代全量 manifest，WiFi/蓝牙清单与 mdt 真实对账仍未闭包，ADSP 固件本体不在 vendor/odm。SKIP 不折入 PASS，禁止跨 SKU 替代 ACDB/ACF 不变 |
| 恢复骨干 / G-D5（hashtree） | 文件级就绪、未成立 | **不变（执行中，未关闭）** | 本线 12:16 CST 实查 `firmware/scratch-hashtree/super.img` 7,185,745,408 B 且仍在增长，未见全六结果登记。执行中/部分文件/烟雾子集均不构成证据，hashtree 仍 2/8、FEC 未验；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8。scratch 专有内容不入研究包、不分发；★整镜像/userdata 文件级/异地/ARB 仍缺 |
| R-071 dropbear 版本门未断言 | 低 | **低（不变，EQ-2/EQ-3 逻辑面关闭、T5 未关闭）** | EQ-2/EQ-3 逻辑冒烟关闭至上限 `SMOKE_LOGIC_ONLY`（[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)：SMK-01..09/11/12 全过、SMK-10 按定版记 BLOCKED，临时钥删除不入仓；一致性 V8 确认 GT/GU「待跑」口径已被 GB 取代）。但 S-C pin aarch64 身份未闭合、不是 `SMOKE_PASS_T5`，busybox 真件/pin 件 NSS 面未证；x86_64 逻辑 PASS 不证 aarch64/设备 SSH，真实钥注入（用户动作）未齐不得宣称 stage1 SSH 就绪，空钥 fail-closed 不变 |
| R-072 索引/登记漂移 | 低 | **低（不变，结构性复发）** | 一致性 V8 确认核心路线无新冲突；回归 80/0/9 为约 12:07–12:14 CST 多跑实测口径（GR 约 12:13–12:14 CST 链接 1070/0，引用带时点、9 项 SKIP 连同引用），证据哈希 55/0/1 只在约 12:15 CST 同步后窗口成立，任何被登记文件追加（含本节）即再漂移，须集成批终局同步。研究包本线复算 312 条目/11,214,391 B/SHA256 `cb676176…4157`（指针以登记处现行口径为准，同卷不满足异地）；V8 简报/阶段报告数字已被 V9 取代、单独引用得旧口径 |
| R-067/R-068/R-069 探针写入面 | 中/中/中 | **不变** | SiPolicy 二选一、pstore 三选一、EFI 变量基线 H-1..H-4 仍未定版/未执行，P-05M 介质子门禁为执行面备齐不替代定版。未定版探针不放行，「RAM-only = 零写入」维持目标表述 |
| 决策材料效力（挂探针门禁，不新增编号） | 观察 | **观察（不变）** | 决策队列五步顺序不变，②★备份+异地仍为当前唯一需用户拍板项；决策队列/回复模板仅为格式材料，不产生或提前任何授权，用户未回复时设备侧不动 |

### 最高残余风险（V9 更新后）

- 不变：R-034 交接未解、R-051 UDC/角色/ADSP 链、R-055 RamManager 踩踏、**R-064 签名/protected 第二道门（残余高）**、R-033 槽位重试消耗未知、恢复骨干文件级就绪但未成立。
- 探针前置面 R-067/R-068/R-069（残余中）不变；关键路径无结果（候选目录空、全量供给清单缺、hashtree 执行中未出结果）与登记/工具层进展须分开陈述，dropbear EQ-2/EQ-3 关闭只关 x86_64 逻辑面。

全局停止条件不变；V9 追加表述纪律：① 以看板/报告 V9 回填宣称门禁推进、或以 dropbear `SMOKE_LOGIC_ONLY` 宣称 T5 关闭/aarch64 件就绪/stage1 SSH 就绪；② 以 hashtree 执行中/scratch 增长宣称 8/8；③ 引用 80/0/9、55/0/1 或研究包 312 条目不带时点、或把同步窗口数字当现行口径——任一成立即停相关宣称，回到主机侧补登记/补核。

## 2026-12-24 并行 HV 更新 V10（V9 口径回填 / 一致性 V9 / 关键路径仍无结果）

> 本节为追加重估，不改写上方历史结论，不新增风险编号（防重复计权，计数仍至少 72 条）。依据：[STAGE_REPORT_V10_2026-12-24.md](docs/STAGE_REPORT_V10_2026-12-24.md)、[BRIEFING_V10_2026-12-24.md](docs/BRIEFING_V10_2026-12-24.md)、[CONSISTENCY_V9_2026-12-24.md](docs/audit/CONSISTENCY_V9_2026-12-24.md)、[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md) 及下表专题。主机侧登记 only，未碰设备。最高残余集合不变（R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立），探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。**看板/报告简报 V10/一致性 V9/索引补收等登记层完成度不得折算为 KMI/供给/恢复/探针门禁进度；V9 后无实质增量，无门禁跨越。**

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-035 / R-064 KMI 与签名门 | 中 / 高 | **不变** | 本线 2026-12-24 12:18 CST 实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项）：无 stock/fragment 两版 symvers、无 protected/unprotected 两表。样本侧 3905/3905、6344/6344 不得预称候选通过；关闭标准不变（两版 symvers 对 3905 全等 + 两表与 4189 unsigned/351 降级 signed 交集入档），签名三选一等两表后定版、不得默认 |
| R-070 固件供给未闭包 | 中 | **中（不变）** | 本线 12:18 CST 实查全量 `firmware/vendor-odm-manifest.tsv` 仍不存在；vendor/odm 音频子清单 370 行（[VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md](docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md)）不替代全量 manifest，WiFi/蓝牙清单与 mdt 真实对账仍未闭包，ADSP 固件本体不在 vendor/odm。SKIP 不折入 PASS，禁止跨 SKU 替代 ACDB/ACF 不变 |
| 恢复骨干 / G-D5（hashtree） | 文件级就绪、未成立 | **不变（执行中，未关闭）** | 本线 12:18 CST 实查 `firmware/scratch-hashtree/super.img` 8,570,131,968 B 且仍在增长，未见全六结果登记。执行中/部分文件/烟雾子集均不构成证据，hashtree 仍 2/8、FEC 未验；仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关）才记 8/8。scratch 专有内容不入研究包、不分发；★整镜像/userdata 文件级/异地/ARB 仍缺 |
| R-071 dropbear 版本门未断言 | 低 | **低（不变，EQ-2/EQ-3 逻辑面关闭、T5 未关闭）** | EQ-2/EQ-3 逻辑冒烟关闭至上限 `SMOKE_LOGIC_ONLY`（[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)：SMK-01..09/11/12 全过、SMK-10 按定版记 BLOCKED，临时钥删除不入仓）。但 S-C pin aarch64 身份未闭合、不是 `SMOKE_PASS_T5`，busybox 真件/pin 件 NSS 面未证；x86_64 逻辑 PASS 不证 aarch64/设备 SSH，真实钥注入（用户动作）未齐不得宣称 stage1 SSH 就绪，空钥 fail-closed 不变 |
| R-072 索引/登记漂移 | 低 | **低（不变，结构性复发）** | 一致性 V9 确认核心路线无新冲突；回归 80/0/9 为约 12:07–12:14 CST 多跑实测口径（GR 约 12:13–12:14 CST 链接 1070/0，引用带时点、9 项 SKIP 连同引用），证据哈希约 12:16–12:17 CST 一度 53/2/1、55/0/1 只在同步后窗口成立，任何被登记文件追加（含本节）即再漂移，须集成批终局同步。研究包本线复算 316 条目/11,176,820 B/SHA256 `d59e4ca9…cd20`（HG 快照、HP 已同步登记，指针以登记处现行口径为准，同卷不满足异地；重打包短暂 0 B 竞写窗口已登记，后续宜临时文件+原子改名）；V9 简报/阶段报告数字已被 V10 取代、单独引用得旧口径 |
| R-067/R-068/R-069 探针写入面 | 中/中/中 | **不变** | SiPolicy 二选一、pstore 三选一、EFI 变量基线 H-1..H-4 仍未定版/未执行，P-05M 介质子门禁为执行面备齐不替代定版。未定版探针不放行，「RAM-only = 零写入」维持目标表述 |
| 决策材料效力（挂探针门禁，不新增编号） | 观察 | **观察（不变）** | 决策队列五步顺序不变，②★备份+异地仍为当前唯一需用户拍板项；决策队列/回复模板仅为格式材料，不产生或提前任何授权，用户未回复时设备侧不动 |

### 最高残余风险（V10 更新后）

- 不变：R-034 交接未解、R-051 UDC/角色/ADSP 链、R-055 RamManager 踩踏、**R-064 签名/protected 第二道门（残余高）**、R-033 槽位重试消耗未知、恢复骨干文件级就绪但未成立。
- 探针前置面 R-067/R-068/R-069（残余中）不变；关键路径无结果（候选目录空、全量供给清单缺、hashtree 执行中未出结果）与登记/工具层进展须分开陈述，dropbear EQ-2/EQ-3 关闭只关 x86_64 逻辑面。

全局停止条件不变；V10 追加表述纪律：① 以看板/报告 V10 回填宣称门禁推进、或以 dropbear `SMOKE_LOGIC_ONLY` 宣称 T5 关闭/aarch64 件就绪/stage1 SSH 就绪；② 以 hashtree 执行中/scratch 增长宣称 8/8；③ 引用 80/0/9、55/0/1 或研究包 316 条目不带时点、或把同步窗口数字当现行口径——任一成立即停相关宣称，回到主机侧补登记/补核。

## 2026-12-24 并行 ID 更新：R-070 全量 manifest 落盘回填（append-only，约 12:19 CST）

> 本节为追加重估，不改写上方历史结论，不新增风险编号（计数仍至少 72 条）。主机侧登记 only，未碰设备。最高残余集合不变，探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-070 固件供给未闭包 | 中 | **中（不变，manifest 本体子项关闭）** | 全量 `firmware/vendor-odm-manifest.tsv` 已落盘（GI，约 12:19 CST 本线复算）：719,991 B、6,196 行（表头+6,195 条），SHA256 `ee15659fce080285d6e5772231dcba29b0cd1641f8138d7b8f165c73c132e3ae`；`vendor_a` 4,033 条（file 3,505/dir 225/symlink 303）、`odm_a` 2,162 条（file 1,990/dir 160/symlink 12），合计 file 5,495/dir 385/symlink 315。汇总 `firmware/vendor-odm-manifest.json` SHA256 `425bd94091adf1779b1ef6fd4fb72719eada001aa169d2c855531c5a3bd6b7bf`，专题 [VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md) SHA256 `ca88f073b2615e2515341c380458a4f0c7bf42da5e7a0bce16a45599efc05db3`。音频子清单 370/370 命中且 size+哈希一致、被全量覆盖；跨源同路径 file 18 个、14 个哈希不一致，取舍须逐项登记、禁止默认 odm 覆盖。抽查在表：`gen80600_gmu.bin`、`aw882xx_acf.bin`、`sipa.bin`、wcn7750 ini；不在 vendor/odm 表内：`bd_o10u.elf`、`ornbtfw10.mbn`/`ornnv10.bin`、任何 `hmt*`（`bt_firmware/` 空目录），供给应在独立镜像/persist，不得宣称 MISSING。 关闭仍须：369 token 求交分类、NON-HLOS/BTFM/MODEM-FW/dspso 成员清单、`.mdt` 分段枚举、反向表、三处分叉定版。manifest 落盘不得折算供给闭包/运行时加载/门禁跨越；跨源 14 处哈希不一致禁止默认 odm 覆盖；不在表内项不得宣称 MISSING |
| R-035/R-064、恢复骨干/G-D5、R-071、R-072 | 中/高、未成立、低、低 | **不变** | 候选目录仍空、无 symvers/两表，签名三选一不得默认；hashtree 执行中仍 2/8、FEC 未验，★/异地/ARB 仍缺；dropbear 上限 `SMOKE_LOGIC_ONLY`、T5 未关闭；本节追加本身致登记漂移，R-072 结构性复发不关闭 |

- **manifest 存在 ≠ 供给闭包，R-070 不关闭**：369 token 需求求交分类、NON-HLOS/BTFM/MODEM-FW/dspso 独立镜像成员清单、`.mdt` 分段枚举、反向表、AW PID/面板双供/bd 区域三处分叉定版均未做；供给存在 ≠ 运行时加载成功。候选目录本线实查仍空（0 项），无 symvers/protected 两表，不预称 KMI、签名三选一不得默认；hashtree 执行中仍记 2/8，仅全六 `PASS_STATIC_ONLY` 记 8/8，FEC 未验；dropbear 仍上限 `SMOKE_LOGIC_ONLY`。三道未跨之门不变，②★备份+异地仍为当前唯一需用户拍板项；探针 NO-GO、UNVERIFIED 禁止刷写、R-001 纪律不变。本节不授权任何设备动作；并行追加将致证据登记漂移（R-072 不关闭），须集成批同批同步，manifest 是否入研究包由集成线定版（专有内容未转录、未打包分发）。
- 表述纪律追加：以 manifest 存在宣称供给闭包、WiFi/蓝牙/ADSP 供给已齐、或任一驱动可用——任一成立即停相关宣称，回到主机侧补求交/补清单。

## 2026-12-24 并行 IL 更新 V11（V10/V11/V12 口径回填 / 一致性 V10 / manifest 落盘 / 关键路径仍无候选结果）

> 本节为追加重估，不改写上方历史结论，不新增风险编号（防重复计权，计数仍至少 72 条）。依据：[STAGE_REPORT_V11_2026-12-24.md](docs/STAGE_REPORT_V11_2026-12-24.md)、[BRIEFING_V11_2026-12-24.md](docs/BRIEFING_V11_2026-12-24.md)、[STAGE_REPORT_V12_2026-12-24.md](docs/STAGE_REPORT_V12_2026-12-24.md)、[BRIEFING_V12_2026-12-24.md](docs/BRIEFING_V12_2026-12-24.md)、[CONSISTENCY_V10_2026-12-24.md](docs/audit/CONSISTENCY_V10_2026-12-24.md)、[VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md) 及下表专题。主机侧登记 only，未碰设备/ADB/Fastboot，未刷写/分区/GPT/切槽/重锁。最高残余集合不变（R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立），探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。**看板/报告简报 V11–V12/一致性 V10/索引补收等登记层完成度不得折算为 KMI/供给/恢复/探针门禁进度；V10 后唯一实质增量为全量 vendor/odm manifest 落盘（ID 节已回填 R-070），无门禁跨越。**

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-035 / R-064 KMI 与签名门 | 中 / 高 | **不变** | 本线 2026-12-24 12:21 CST 实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项）：无 stock/fragment 两版 symvers、无 protected/unprotected 两表。样本侧 3905/3905、6344/6344 不得预称候选通过；关闭标准不变（两版 symvers 对 3905 全等 + 两表与 4189 unsigned/351 降级 signed 交集入档），签名三选一等两表后定版、不得默认 |
| R-070 固件供给未闭包 | 中 | **中（不变，manifest 本体子项已关闭）** | 更正 HV 段「manifest 仍不存在」时点口径（不改历史行）：本线 12:21 CST 复算全量 `firmware/vendor-odm-manifest.tsv` 719,991 B、6,196 行（表头+6,195 条），SHA256 `ee15659f…e3ae`，与 GI/ID 登记一致；音频子清单 370/370 被全量覆盖，`gen80600_gmu.bin`/`aw882xx_acf.bin`/`sipa.bin` 在表，`bd_o10u.elf`/`ornbtfw10.mbn`/`ornnv10.bin`/`hmt*` 不在 vendor/odm 表内不得宣称 MISSING，跨源同路径 14 处哈希不一致禁止默认 odm 覆盖。关闭仍须 369 token 求交分类、NON-HLOS/BTFM/MODEM-FW/dspso 成员清单、`.mdt` 分段枚举、反向表与三处分叉定版；manifest 存在 ≠ 供给闭包、供给存在 ≠ 运行时加载，SKIP 不折入 PASS |
| 恢复骨干 / G-D5（hashtree） | 文件级就绪、未成立 | **不变（未见全六结果，未关闭）** | 本线 12:21 CST 实查 `firmware/scratch-hashtree/super.img` 10,196,658,420 B 且短时复查大小稳定，但未见全六分区结果登记；大小稳定/部分文件/烟雾子集均不构成证据，hashtree 仍 2/8、FEC 未验。仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关 `--no-hash-super`/`--allow-no-regression`/`--no-expect-table`）才记 8/8。scratch 专有内容不入研究包、不分发；★整镜像/userdata 文件级/异地/ARB 仍缺 |
| R-071 dropbear 版本门未断言 | 低 | **低（不变，EQ-2/EQ-3 逻辑面关闭、T5 未关闭）** | EQ-2/EQ-3 逻辑冒烟关闭至上限 `SMOKE_LOGIC_ONLY`（[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)：SMK-01..09/11/12 全过、SMK-10 按定版记 BLOCKED，临时钥删除不入仓）。但 S-C pin aarch64 身份未闭合、不是 `SMOKE_PASS_T5`，busybox 真件/pin 件 NSS 面未证；x86_64 逻辑 PASS 不证 aarch64/设备 SSH，真实钥注入（用户动作）未齐不得宣称 stage1 SSH 就绪，空钥 fail-closed 不变 |
| R-072 索引/登记漂移 | 低 | **低（不变，结构性复发）** | 一致性 V10 确认核心路线无新冲突、探针 NO-GO 不变；HN 约 12:18–12:19 CST 全套回归实跑 79/1/9（链接 1229/0，唯一 FAIL 为登记漂移），GR 约 12:13–12:14 CST 80/0/9 与证据哈希 55/0/1 只在同步窗口成立，引用须带时点、9 项 SKIP 连同引用；其后证据哈希一度漂移至 52/3/1，任何被登记文件追加（含本节）即再漂移，须集成批终局同步。研究包本线复算 HX 版 324 条目/11,248,506 B/SHA256 `468ad3e5…22e98`，临时文件+原子改名已消除此前 0 B 竞写窗口，指针以登记处现行口径为准、同卷不满足异地；V10/V11 简报与阶段报告数字已被 V12 取代、单独引用得旧口径 |
| R-067/R-068/R-069 探针写入面 | 中/中/中 | **不变** | SiPolicy 二选一、pstore 三选一、EFI 变量基线 H-1..H-4 仍未定版/未执行，P-05M 介质子门禁为执行面备齐不替代定版。未定版探针不放行，「RAM-only = 零写入」维持目标表述 |
| 决策材料效力（挂探针门禁，不新增编号） | 观察 | **观察（不变）** | 决策队列五步顺序不变，②★备份+异地仍为当前唯一需用户拍板项；决策队列/回复模板仅为格式材料，不产生或提前任何授权，用户未回复时设备侧不动 |

### 最高残余风险（V11 更新后）

- 不变：R-034 交接未解、R-051 UDC/角色/ADSP 链、R-055 RamManager 踩踏、**R-064 签名/protected 第二道门（残余高）**、R-033 槽位重试消耗未知、恢复骨干文件级就绪但未成立。
- 探针前置面 R-067/R-068/R-069（残余中）不变；关键路径无候选结果（候选目录空、hashtree 未见全六结果）与 manifest 落盘/登记层进展须分开陈述，dropbear EQ-2/EQ-3 关闭只关 x86_64 逻辑面。

全局停止条件不变；V11 追加表述纪律：① 以 manifest 存在宣称供给闭包/WiFi/蓝牙/ADSP 供给已齐/任一驱动可用，或以看板/报告 V11–V12 回填宣称门禁推进；② 以 dropbear `SMOKE_LOGIC_ONLY` 宣称 T5 关闭/aarch64 件就绪/stage1 SSH 就绪，或以 hashtree scratch 大小稳定宣称 8/8；③ 引用 80/0/9、79/1/9、55/0/1 或研究包 324 条目不带时点、或把同步窗口数字当现行口径——任一成立即停相关宣称，回到主机侧补登记/补核。本节不授权任何设备动作；后续并行追加将使证据登记再次漂移，须集成批同批同步（R-072 不关闭）。

## 2026-12-24 并行 IV 更新：R-070 对账完成回填（append-only，约 12:23 CST）

> 本节为追加重估，不改写上方历史，不新增风险编号（计数仍至少 72 条）。依据 [FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md)（IC）。主机侧登记 only，未碰设备。最高残余集合不变，探针 NO-GO、UNVERIFIED 禁止刷写不变。

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-070 固件供给未闭包 | 中 | **中（不变，对账子项关闭）** | 369 token × vendor/odm 6,195 条目对账已执行（IC）：六类闭合 SUPPLIED 23 / AMBIG 0 / MISSING 323 / TEMPLATE-INST 10 / PERSIST-ONLY 2 / OUT-OF-SCOPE 11，反向表已做（命中 54/未命中 302），判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，BO §6 满足 4/7（限 vendor/odm）。取代上方「369 token 求交/反向表未做」表述。关闭仍须：独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso）成员清单+重跑求交、`.mdt` 分段枚举、aw882xx PID monitor 供给源（八件全无为新发现，L1/L2 阻塞）、RTP 映射证明、三处分叉定版。MISSING 只表示 vendor/odm 内无同名，27 件 onyx 子集预期他源不得宣称真缺失；对账完成不得折算供给闭包/运行时加载/门禁跨越 |
| R-035/R-064、恢复骨干/G-D5、R-071、R-072 | 中/高、未成立、低、低 | **不变** | 候选目录仍空、无 symvers/两表，签名三选一不得默认；hashtree 未见全六结果仍 2/8、FEC 未验，★/异地/ARB 仍缺；dropbear 上限 `SMOKE_LOGIC_ONLY`、T5 未关闭；本节追加本身致登记漂移，R-072 结构性复发不关闭 |

- 表述纪律追加：以对账完成宣称供给闭包、或以 MISSING 宣称 WiFi/蓝牙/远程处理器固件真缺失、或以 SUPPLIED 宣称驱动可用——任一成立即停相关宣称，回到主机侧补独立镜像清单/补核。三道未跨之门不变，②★备份+异地仍为当前唯一需用户拍板项；本节不授权任何设备动作。

## 2026-12-24 并行 IZ 更新 V12（V11 后口径回填 / 一致性 V12 / 369 对账完成 / 关键路径仍无候选结果）

> 本节为追加重估，不改写上方历史结论，不新增风险编号（防重复计权，计数仍至少 72 条）。依据：[STAGE_REPORT_V13_2026-12-24.md](docs/STAGE_REPORT_V13_2026-12-24.md)、[BRIEFING_V13_2026-12-24.md](docs/BRIEFING_V13_2026-12-24.md)、[STAGE_REPORT_V14_2026-12-24.md](docs/STAGE_REPORT_V14_2026-12-24.md)、[CONSISTENCY_V12_2026-12-24.md](docs/audit/CONSISTENCY_V12_2026-12-24.md)、[FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md) 及下表专题。主机侧登记 only，未碰设备/ADB/Fastboot，未刷写/分区/GPT/切槽/重锁。最高残余集合不变（R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立），探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。**看板/报告简报 V13–V14/一致性 V12/索引补收等登记层完成度不得折算为 KMI/供给/恢复/探针门禁进度；V11 后唯一实质增量为 369 token 需求×vendor/odm 供给对账完成（IV 节已回填 R-070），无门禁跨越。**

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-035 / R-064 KMI 与签名门 | 中 / 高 | **不变** | 本线 2026-12-24 约 12:23 CST 实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项）：无 stock/fragment 两版 symvers、无 protected/unprotected 两表。样本侧 3905/3905、6344/6344 不得预称候选通过；关闭标准不变（两版 symvers 对 3905 全等 + 两表与 4189 unsigned/351 降级 signed 交集入档），签名三选一等两表后定版、不得默认 |
| R-070 固件供给未闭包 | 中 | **中（不变，对账子项已关闭）** | 更正 IL 段「369 token 求交/反向表未做」时点口径（不改历史行）：对账已执行（IC，判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，BO §6 满足 4/7 限 vendor/odm），六类闭合 SUPPLIED 23 / AMBIG 0 / MISSING 323 / TEMPLATE-INST 10 / PERSIST-ONLY 2 / OUT-OF-SCOPE 11，反向表命中 54/未命中 302；本线约 12:23 CST 复算 manifest 719,991 B、6,196 行、SHA256 `ee15659f…e3ae` 一致。MISSING 只表示 vendor/odm 内无同名，onyx 子集 27 件预期独立镜像（WiFi 13+远程 12+蓝牙 orne 2）不得宣称真缺失；aw882xx PID monitor 八件全无为新未决（L1/L2 阻塞、L0 静默不受影响）。关闭仍须独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso）成员清单+重跑求交、`.mdt` 分段枚举、PID monitor 供给源、RTP 映射证明与三处分叉定版；对账完成 ≠ 供给闭包、供给存在 ≠ 运行时加载，SKIP 不折入 PASS，跨源 14 处哈希不一致禁止默认 odm 覆盖不变 |
| 恢复骨干 / G-D5（hashtree） | 文件级就绪、未成立 | **不变（未见全六结果，未关闭）** | 本线约 12:23 CST 实查 `firmware/scratch-hashtree/super.img` 10,196,658,420 B，未见全六分区结果登记；大小稳定/部分文件/烟雾子集均不构成证据，hashtree 仍 2/8、FEC 未验。仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关 `--no-hash-super`/`--allow-no-regression`/`--no-expect-table`）才记 8/8。scratch 专有内容不入研究包、不分发；★整镜像/userdata 文件级/异地/ARB 仍缺 |
| R-071 dropbear 版本门未断言 | 低 | **低（不变，EQ-2/EQ-3 逻辑面关闭、T5 未关闭）** | EQ-2/EQ-3 逻辑冒烟关闭至上限 `SMOKE_LOGIC_ONLY`（[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)：SMK-01..09/11/12 全过、SMK-10 按定版记 BLOCKED，临时钥删除不入仓）。但 S-C pin aarch64 身份未闭合、不是 `SMOKE_PASS_T5`，busybox 真件/pin 件 NSS 面未证；x86_64 逻辑 PASS 不证 aarch64/设备 SSH，真实钥注入（用户动作）未齐不得宣称 stage1 SSH 就绪，空钥 fail-closed 不变 |
| R-072 索引/登记漂移 | 低 | **低（不变，结构性复发）** | 一致性 V12 确认核心路线无新冲突、探针 NO-GO 不变；IE 约 12:21–12:22 CST 全套回归实跑 **80/0/9**（链接 1298/0，9 项 SKIP 不折入，证据哈希子项 55/0/1 同步窗口），取代 HN 79/1/9 为现行实跑口径，引用仍须带时点；55/0/1 只在同步窗口成立，任何被登记文件追加（含本节）即再漂移，须集成批终局同步。研究包本线复算 IO 版 329 条目/11,280,999 B/SHA256 `2940ef89…f85`，原子落盘，指针以登记处现行口径为准、同卷不满足异地，manifest/对账本体未入包、入包口径待集成线定版；V11/V12 简报与阶段报告数字已被 V13/V14 取代、单独引用得旧口径 |
| R-067/R-068/R-069 探针写入面 | 中/中/中 | **不变** | SiPolicy 二选一、pstore 三选一、EFI 变量基线 H-1..H-4 仍未定版/未执行，P-05M 介质子门禁为执行面备齐不替代定版。未定版探针不放行，「RAM-only = 零写入」维持目标表述 |
| 决策材料效力（挂探针门禁，不新增编号） | 观察 | **观察（不变）** | 决策队列五步顺序不变，②★备份+异地仍为当前唯一需用户拍板项；决策队列/回复模板仅为格式材料，不产生或提前任何授权，用户未回复时设备侧不动 |

### 最高残余风险（V12 更新后）

- 不变：R-034 交接未解、R-051 UDC/角色/ADSP 链、R-055 RamManager 踩踏、**R-064 签名/protected 第二道门（残余高）**、R-033 槽位重试消耗未知、恢复骨干文件级就绪但未成立。
- 探针前置面 R-067/R-068/R-069（残余中）不变；关键路径无候选结果（候选目录空、hashtree 未见全六结果）与对账完成/登记层进展须分开陈述，dropbear EQ-2/EQ-3 关闭只关 x86_64 逻辑面。

全局停止条件不变；V12 追加表述纪律：① 以对账完成宣称供给闭包、或以 MISSING 宣称 WiFi/蓝牙/远程处理器固件真缺失、或以 SUPPLIED 宣称驱动可用，或以看板/报告 V13–V14 回填宣称门禁推进；② 以 dropbear `SMOKE_LOGIC_ONLY` 宣称 T5 关闭/aarch64 件就绪/stage1 SSH 就绪，或以 hashtree scratch 大小稳定宣称 8/8；③ 引用 80/0/9、55/0/1 或研究包 329 条目不带时点、或把同步窗口数字当现行口径——任一成立即停相关宣称，回到主机侧补独立镜像清单/补登记/补核。本节不授权任何设备动作；后续并行追加将使证据登记再次漂移，须集成批同批同步（R-072 不关闭）。

## 2026-12-24 并行 JN 更新 V13（V12 后口径回填 / 一致性 V13–V14 / 无实质增量 / 关键路径仍无候选结果）

> 本节为追加重估，不改写上方历史结论，不新增风险编号（防重复计权，计数仍至少 72 条）。依据：[STAGE_REPORT_V15_2026-12-24.md](docs/STAGE_REPORT_V15_2026-12-24.md)、[BRIEFING_V15_2026-12-24.md](docs/BRIEFING_V15_2026-12-24.md)、[STAGE_REPORT_V16_2026-12-24.md](docs/STAGE_REPORT_V16_2026-12-24.md)、[CONSISTENCY_V13_2026-12-24.md](docs/audit/CONSISTENCY_V13_2026-12-24.md)、[CONSISTENCY_V14_2026-12-24.md](docs/audit/CONSISTENCY_V14_2026-12-24.md)、[FIRMWARE_INTERSECTION_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md) 及下表专题。主机侧登记 only，未碰设备/ADB/Fastboot，未刷写/分区/GPT/切槽/重锁。最高残余集合不变（R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立），探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。**看板/报告简报 V15–V16/一致性 V13–V14/路线 V12/索引补收等登记层完成度不得折算为 KMI/供给/恢复/探针门禁进度；V12 后无实质增量、无门禁跨越。**

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-035 / R-064 KMI 与签名门 | 中 / 高 | **不变** | 本线 2026-12-24 约 12:25 CST 实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空（0 项）：无 stock/fragment 两版 symvers、无 protected/unprotected 两表。样本侧 3905/3905、6344/6344 不得预称候选通过；关闭标准不变（两版 symvers 对 3905 全等 + 两表与 4189 unsigned/351 降级 signed 交集入档），签名三选一等两表后定版、不得默认 |
| R-070 固件供给未闭包 | 中 | **中（不变，对账子项已关闭）** | 对账维持 `INTERSECTION_DONE_SUPPLY_UNCLOSED`（IC，BO §6 满足 4/7 限 vendor/odm），六类闭合 SUPPLIED 23 / AMBIG 0 / MISSING 323 / TEMPLATE-INST 10 / PERSIST-ONLY 2 / OUT-OF-SCOPE 11，反向表命中 54/未命中 302；本线约 12:25 CST 复算 manifest 719,991 B、SHA256 `ee15659f…e3ae` 一致。MISSING 只表示 vendor/odm 内无同名，onyx 子集 27 件预期独立镜像（WiFi 13+远程 12+蓝牙 orne 2）不得宣称真缺失；aw882xx PID monitor 八件全无（L1/L2 阻塞、L0 静默不受影响）。关闭仍须独立镜像（NON-HLOS/BTFM/MODEM-FW/dspso）成员清单+重跑求交、`.mdt` 分段枚举、PID monitor 供给源、RTP 映射证明与三处分叉定版；对账完成 ≠ 供给闭包、供给存在 ≠ 运行时加载，SKIP 不折入 PASS，跨源 14 处哈希不一致禁止默认 odm 覆盖不变 |
| 恢复骨干 / G-D5（hashtree） | 文件级就绪、未成立 | **不变（未见全六结果，未关闭）** | 本线约 12:25 CST 实查 `firmware/scratch-hashtree/super.img` 10,196,658,420 B，未见全六分区结果登记；大小稳定/部分文件/烟雾子集均不构成证据，hashtree 仍 2/8、FEC 未验。仅全六分区 exit 0 `PASS_STATIC_ONLY`（禁降级开关 `--no-hash-super`/`--allow-no-regression`/`--no-expect-table`）才记 8/8。scratch 专有内容不入研究包、不分发；★整镜像/userdata 文件级/异地/ARB 仍缺 |
| R-071 dropbear 版本门未断言 | 低 | **低（不变，EQ-2/EQ-3 逻辑面关闭、T5 未关闭）** | EQ-2/EQ-3 逻辑冒烟关闭至上限 `SMOKE_LOGIC_ONLY`（[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)：SMK-01..09/11/12 全过、SMK-10 按定版记 BLOCKED，临时钥删除不入仓）。但 S-C pin aarch64 身份未闭合、不是 `SMOKE_PASS_T5`，busybox 真件/pin 件 NSS 面未证；x86_64 逻辑 PASS 不证 aarch64/设备 SSH，真实钥注入（用户动作）未齐不得宣称 stage1 SSH 就绪，空钥 fail-closed 不变 |
| R-072 索引/登记漂移 | 低 | **低（不变，结构性复发）** | 一致性 V13–V14 确认核心路线无新冲突、探针 NO-GO 不变；IE 约 12:21–12:22 CST 全套回归实跑 **80/0/9**（链接 1298/0，9 项 SKIP 不折入）为现行实跑口径，引用须带时点；证据哈希 55/0/1 只在同步窗口成立，本线约 12:25 CST 复跑已回 **54/1/1**（并行追加漂移复发，含本节追加即再漂移），须集成批终局同步。研究包本线复算 IO 版 329 条目/11,280,999 B/SHA256 `2940ef89…f85`，原子落盘，指针以登记处现行口径为准、同卷不满足异地，manifest/对账本体未入包、入包口径待集成线定版；V13/V14 简报与阶段报告数字已被 V15/V16 取代、单独引用得旧口径 |
| R-067/R-068/R-069 探针写入面 | 中/中/中 | **不变** | SiPolicy 二选一、pstore 三选一、EFI 变量基线 H-1..H-4 仍未定版/未执行，P-05M 介质子门禁为执行面备齐不替代定版。未定版探针不放行，「RAM-only = 零写入」维持目标表述 |
| 决策材料效力（挂探针门禁，不新增编号） | 观察 | **观察（不变）** | 决策队列五步顺序不变，②★备份+异地仍为当前唯一需用户拍板项；决策队列/回复模板仅为格式材料，不产生或提前任何授权，用户未回复时设备侧不动 |

### 最高残余风险（V13 更新后）

- 不变：R-034 交接未解、R-051 UDC/角色/ADSP 链、R-055 RamManager 踩踏、**R-064 签名/protected 第二道门（残余高）**、R-033 槽位重试消耗未知、恢复骨干文件级就绪但未成立。
- 探针前置面 R-067/R-068/R-069（残余中）不变；关键路径无候选结果（候选目录空、hashtree 未见全六结果）与对账完成/登记层进展须分开陈述，dropbear EQ-2/EQ-3 关闭只关 x86_64 逻辑面。

全局停止条件不变；V13 追加表述纪律：① 以对账完成宣称供给闭包、或以 MISSING 宣称 WiFi/蓝牙/远程处理器固件真缺失、或以 SUPPLIED 宣称驱动可用，或以看板/报告 V15–V16 回填宣称门禁推进；② 以 dropbear `SMOKE_LOGIC_ONLY` 宣称 T5 关闭/aarch64 件就绪/stage1 SSH 就绪，或以 hashtree scratch 大小稳定宣称 8/8；③ 引用 80/0/9、55/0/1、54/1/1 或研究包 329 条目不带时点、或把同步窗口数字当现行口径——任一成立即停相关宣称，回到主机侧补独立镜像清单/补登记/补核。本节不授权任何设备动作；后续并行追加将使证据登记再次漂移，须集成批同批同步（R-072 不关闭）。

## 2026-12-24 并行 KZ 更新 V14（KH 变量后端审计 / KI pstore 决策分析回填）

> 本节为追加重估，不改写上方历史结论，不新增风险编号（计数仍至少 72 条）。依据：[EFI_VARIABLE_BACKEND_2026-12-24.md](docs/boot-chain/EFI_VARIABLE_BACKEND_2026-12-24.md)（KH）、[PSTORE_EFI_VARS_DECISION_2026-12-24.md](docs/boot-chain/PSTORE_EFI_VARS_DECISION_2026-12-24.md)（KI）。主机侧登记 only，未碰设备/ADB/Fastboot，未刷写/分区/GPT/切槽/重锁。最高残余集合不变（R-034/R-051/R-055/R-064/R-033 + 恢复骨干未成立），探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。**KH/KI 为实质分析增量，但无门禁跨越：R-068/R-069 残余均维持中，不得以标准后端结论宣称整机零写入已证。**

### 既有条目重估

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-068 EFI 变量写入面与后端持久性 | 中 | **中（不变，范围收窄）** | KH 源码+配置+构建报告三方一致：标准 EDK2 变量服务在本树 onyx 配置下为 **RAM 仿真 NV 后端**（`PcdEmuVariableNvModeEnable=TRUE`/构建报告 FIXED=1、`PcdEmuVariableNvStoreReserved=0`、Flash NV/FTW PCD 全 0、FV 无 FTW/FVB 模块），NV 库为 64 KiB runtime pool、初始化为空库、不读不回写 Flash/UFS，`SetVariable` NV 路径最终 `CopyMem` 进 RAM、reclaim 亦 RAM 内完成。R-068 改述为「标准后端=RAM 仿真（KH 源码审计，不落 `uefivarstore`）；残余=闭源厂商 DXE 二进制旁路持久写（DXE.inc 58 条 + APRIORI.inc 54 条 `Binaries/onyx` INF，可绕过变量服务直写 UFS/`uefivarstore`/TZ）+ 真机未验证」。BDS/`Loader*`/pstore 经标准服务的「落盘」属性降级为 RAM 内写入；但整机「RAM-only 零写入」仍未证，变量基线 H-1..H-4 未执行、无基线记未知/INCONCLUSIVE 不变。新增护栏：候选 FD 验收须静态断言 EmuNvMode=1、Reserved=0、Flash NV/FTW PCD 全 0、FV 无 FTW/FVB，任一漂移须重做 KH 审计；探针观测增补 K-1..K-6，其中复位后 `uefivarstore` 元数据 diff（K-5）因标准后端已排除，任何变化可直接归因闭源二进制/ABL 侧 |
| R-069 `EFI_VARS_PSTORE` 与 RAM-only 冲突 | 中 | **中（不变，落盘担忧化解、定版仍缺）** | KH 使 pstore 经标准后端的「落盘」担忧化解为 64 KiB RAM 占用/记录跨重启丢失语义；KI 三选一分析完成：**默认推荐选 1 双保险** `efi_pstore.pstore_disable=1 pstore.backend=ramoops`（ACK r15 源码依据，fail-closed：ramoops 失败则无 pstore、也不写 EFI 变量）；选 2 源码顺序大概率成立但 fail-open（ramoops 失败自动落入变量写），不推荐作首次探针默认；选 3（3a fallback/3b EFI 主后端）取证更弱（仅 dmesg、无 console/pmsg）且破 RAM-only 前提，默认不选。ramoops 样本区 `0xa3500000+4 MiB` 仅 console 2 MiB + pmsg 2 MiB、无 record/ftrace/ecc/no-map，无 dmesg-ramoops 文件为布局预期、不得误判 ramoops 全失效。**推荐 ≠ 拍板**：用户选择与 `panic=` 秒数未定，扫描器 pstore token 现为错误/过弱且仅 WARN（须 exact-token fail-closed，KI-2/KI-3）、stage-1 后端注册证据/DT 回报/逐文件哈希/`/dev/pmsg0` 标记未补（KI-4..KI-7）、候选 final `.config` PSTORE 家族待复核（KI-1）、变量基线/diff 未备（KI-8）。KI §8「变量后端持久化仍未知」子项已被 KH 标准后端结论取代，闭源旁路部分仍未知。未定版探针镜像不默认放行不变 |
| R-067 SiPolicy 删除回调 | 中 | **不变** | KH/KI 未触及 SiPolicy 面；A 介质纪律现为唯一防线 / B 禁用回调补丁草案未构建，二选一仍待探针授权前定版，P-05M 介质子门禁不替代定版 |

### 最高残余风险（V14 更新后）

- 不变：R-034 交接未解、R-051 UDC/角色/ADSP 链、R-055 RamManager 踩踏、**R-064 签名/protected 第二道门（残余高）**、R-033 槽位重试消耗未知、恢复骨干文件级就绪但未成立。
- 探针前置面 R-067/R-068/R-069（残余中）不变；KH 只排除标准变量后端落盘，闭源旁路与真机行为仍未知；KI 只给出 pstore 推荐，未拍板、未接线。

全局停止条件不变；V14 追加表述纪律：① 以 KH 标准后端 RAM 仿真宣称整机零写入已证、取消变量基线/diff、或把闭源 DXE 旁路写成已排除；② 以 KI 推荐选 1 冒充用户已拍板、默认把双保险 cmdline 写进探针镜像、或以现扫描器 WARN 级 pstore 检查 PASS 作为 pstore 门禁；③ 以 KH/KI 文档完成宣称 R-068/R-069 关闭或探针门禁推进——任一成立即停相关宣称，回到主机侧补护栏断言/扫描器收紧/stage-1 证据面。本节不授权任何设备动作；后续并行追加将使证据登记再次漂移，须集成批同批同步（R-072 不关闭）。

## 2026-12-24 并行 LZ 更新：R-070 aw882xx monitor 内嵌改判重估（append-only）

> 本节为追加重估，不改写上方历史结论，不新增风险编号
> （计数仍至少 72 条）。依据
> [docs/hardware/AW882XX_ACF_TYPE_A_2026-12-24.md](docs/hardware/AW882XX_ACF_TYPE_A_2026-12-24.md)
> （KO）、[docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md](docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md)
> §7（LZ 改判）、[DRIVER_MATRIX.md](DRIVER_MATRIX.md) §19。
> 主机侧登记 only，未碰设备/ADB/Fastboot，未刷写/分区/GPT/
> 切槽/重锁。探针 NO-GO、产物 UNVERIFIED 禁止刷写不变。

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-070 固件供给未闭包 | 中 | **中（不变，monitor 供给子项关闭）** | KO 样本静态实证：`odm/firmware/aw882xx_acf.bin`（3,392 B，SHA256 `c05c69e6…15e`）内嵌 type-0xa monitor 条目 2 条（#1/#6，各 168 B，f20=0/1 双 PA 分组，10/10 CRC-8 匹配，大小方程闭合）；aw882xx PID 八 token 由 `MISSING` 改判 **`SUPPLIED-EMBEDDED`**（家族超集、实际取用内嵌条目，独立文件六源全无不变）。369 现行分布 `SUPPLIED` 48 / `AMBIG` 2 / `EMBEDDED` 8 / `MISSING` 288 / `TEMPLATE-INST` 10 / `PERSIST-ONLY` 2 / `OUT-OF-SCOPE` 11；onyx 子集 `MISSING` 19→11（WiFi 5+远程 4+lt9611+NV）。扬声器保护「保护表来源未定版」子项关闭，L1/L2 整体不关闭（HAL 触发/覆盖、PID 定版、运行时生效未证）。**R-070 仍未满足、不预关**：关闭仍须子集 MISSING 11 归宿、RTP 映射证明、AMBIG/bd/面板分叉落位、mdt 分段完整性、`/lib/firmware` 布局与 search path 定版、未清单化来源（mi_ext/product/system/persist/tz）排查；BO §6 维持 6/7（第 4 项部分）。内嵌供给 ≠ 运行时加载/保护生效，改判不得折算供给闭包或门禁跨越 |

全局停止条件不变；LZ 追加表述纪律：以 `SUPPLIED-EMBEDDED`
宣称独立 monitor 文件已供给、扬声器保护已生效、或 R-070
已关闭——任一成立即停相关宣称，回到主机侧补证据。本节不
授权任何设备动作；后续并行追加将使证据登记再次漂移，须
集成批同批同步（R-072 不关闭）。

## 2026-12-24 并行 MJ 更新：logfs/blackbox 写面重估 R-068（append-only）

> 本节为追加重估，不改写上方历史结论，不新增风险编号
> （计数仍至少 72 条）。依据
> [docs/boot-chain/CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md](docs/boot-chain/CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md)
> （LP）、[docs/boot-chain/PROBE_DAY_RUNBOOK.md](docs/boot-chain/PROBE_DAY_RUNBOOK.md)
> §12（MJ 回填）、
> [docs/boot-chain/PROBE_LOG_TEMPLATE.md](docs/boot-chain/PROBE_LOG_TEMPLATE.md)
> §12。主机侧登记 only，未碰设备/ADB/Fastboot，未刷写/
> 分区/GPT/切槽/重锁。探针 NO-GO、产物 UNVERIFIED
> 禁止刷写不变；最高残余集合不变。

| 条目 | 原残余 | 新残余 | 依据与关闭条件 |
|---|---|---|---|
| R-068 EFI 变量写入面与后端持久性 | 中 | **中（不变，残余收窄为 W1 清单 + logfs 面）** | LP 字符串层审计：候选 FV 内闭源厂商 DXE 实为 54 件（W1 11 + W2 27 + W3 16，KH「58+54」口径修正）；FV 内 54 件字符串零命中 `SetVariable`/`uefivarstore`、无第二变量服务混入，变量旁路在字符串层未见实证（GUID 协议调用无痕，不宣称零风险）。**新登记持久写面 logfs/blackbox**：7 件链接 blackbox 日志库（`WriteUefiLogToBlackBoxPartition` 等），PmicDxe 有 logfs 挂载/写串、ULogDxe 有 `SpecialLogPartition`/`LOGFS:\`，官方包 stem 含 `logfs_ufs_8mb`；`EnableLogFsSyncInRetail` 门控与触发条件（每次启动/仅异常）未知，本机 logfs 分区确切名称/大小未核。EnvDxeEnhanced reset reason 保存/清除落点未知，一并观测。R-068 残余改述为「W1 11 件能力清单已定版（logfs/RPMB/storsec/keymaster/MSD/TA 加载）；触发条件与真机行为未知」。关闭条件增补：探针前后 logfs 只读 diff 与 KH K-5 `uefivarstore` diff 并列登记（runbook §12），logfs 变化归因 blackbox/ULog、不与变量后端混淆；无基线/diff 非空/门控未证任一成立，RAM-only 口径记`未证`。启用 DisplayDxe/GpiDxe/SPSSDxe 或引入未引用件（尤其 `VariableDxe`）触发 LP 审计重做 |
| R-067 SiPolicy 删除回调 / R-069 pstore | 中/中 | **不变** | LP/MJ 未触及 SiPolicy 与 pstore 面；A/B 二选一、pstore 三选一仍待探针授权前定版 |

全局停止条件不变；MJ 追加表述纪律：① 以 logfs 字符串
存在宣称探针必写、或以单次 diff 空宣称 logfs 零写已证/
门控已关闭；② 以变量词零命中宣称闭源旁路已排除；
③ 把 logfs 默认排除在 RAM-only 口径外宣称整机零写——
任一成立即停相关宣称，回到主机侧补证据。本节不授权
任何设备动作；后续并行追加将使证据登记再次漂移，须
集成批同批同步（R-072 不关闭）。

## 2026-12-24 并行 NB 更新：LSM 默认禁用 SELinux 与 Nix 链重估（append-only，约 12:58 CST）

- **Nix 链增量（取代 ML「可写 store/A2/S-C 未闭合」口径）**：ME `flake.lock` 落仓并只读求值成功，MM 三修复（删失效 `boot.initrd.systemd.enable`、journald 新名、`loglevel` 去重至单个 7）后断言失败 3→2、余两条均为空钥同根 fail-closed；MD 定版 tmpfs 会话 store（xattr 阻塞根因实查，不伪造移除）；MO dropbear A2 substitute 本体执行成功，身份 `SC_IDENTITY_READY_RUNTIME_NOT_RUN`（pin 2026.95、src 与上游 tarball 967/967 逐文件相同、bundled libtom 排除法成立），**非 `SMOKE_PASS_T5`**，runtime `-V`/`-h`（A4）与 reproducibility（A5）未跑。依据 [FLAKE_FIX_MM_2026-12-24.md](docs/nixos/FLAKE_FIX_MM_2026-12-24.md)、[NIX_WRITABLE_STORE_MD_2026-12-24.md](docs/nixos/NIX_WRITABLE_STORE_MD_2026-12-24.md)、[DROPBEAR_A2_MO_2026-12-24.md](docs/nixos/DROPBEAR_A2_MO_2026-12-24.md)。
- **busybox**：MF 实证 pin 默认动态链接、裸拷不成立；MU 已获取 `pkgsStatic.busybox` 1.37.0 静态件（1 路径 substitute、applet 并集 15/15 缺失 0），但 `grep -E`/`od -An -tx1`/busybox `ip` 语法冒烟未实跑（无 qemu-aarch64），applet 存在 ≠ 语法已证，形态定版归接线批。依据 [BUSYBOX_STATIC_FETCH_MU_2026-12-24.md](docs/nixos/BUSYBOX_STATIC_FETCH_MU_2026-12-24.md)。
- **LSM 待拍板（新）**：MR 实证合并 `lsm=landlock,yama,bpf` 净效果为仅 bpf（+capability）、**SELinux 被禁用**（landlock/yama 未编译、死名静默忽略），非无害默认；候选 A `mkForce ["bpf"]`（与现净效果等效、建议项）/ B `mkForce []` / C `mkForce ["selinux" "bpf"]` 待用户拍板，未代选、未改构建输入，不得保留隐式默认。`root=fstab` 与探针打包禁词冲突，探针 cmdline 须与 stage2 分线定版。依据 [CMDLINE_DEFAULTS_MR_2026-12-24.md](docs/nixos/CMDLINE_DEFAULTS_MR_2026-12-24.md)。
- **无钥残余关闭**：MT 试装发现打包器默认调用可产无钥镜像，MV 已修复为三入口默认 require 唯一钥源、无 opt-out（自测 79/79、变异校验真能失败）；真实钥注入仍为用户动作，空钥 fail-closed 不变。依据 [PACKAGER_DEFAULT_REQUIRE_MV_2026-12-24.md](docs/nixos/PACKAGER_DEFAULT_REQUIRE_MV_2026-12-24.md)。
- **mdt/供给**：LQ 判在表七集（adsp/cdsp/modem/wpss/三 dtb）分段完整、编号跳号对应 `p_filesz==0` 空段，wcnss/slpi/spss1t 六源零供给仍未决；BO §6.4 推进，**R-070 仍 6/7 未满足**，分段完整 ≠ PAS/加载证明。依据 [MDT_COMPLETENESS_LQ_2026-12-24.md](docs/hardware/MDT_COMPLETENESS_LQ_2026-12-24.md)。
- **写面**：LP 闭源 DXE 实为 FV 内 54 件、blackbox/logfs 日志写面新登记，MJ 观测纪律已回填 runbook §12；RAM-only 零写入仍为目标表述、未证，SFN PASS 不替代 P-05M/探针授权。依据 [CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md](docs/boot-chain/CLOSED_DXE_WRITE_SURFACE_LP_2026-12-24.md)。
- **回归（取代 KT 87/0/10）**：LV/MS 终跑约 12:52–12:56 CST **99 pass / 0 fail / 14 skip**（total 113，链接 1772→1798/0，证据哈希 57/0/1），时点量、SKIP 不折入 PASS、R-072 不关闭。依据 [CI_STATIC_CHECKS.md](docs/ci/CI_STATIC_CHECKS.md) LV 节。
- 三道未跨之门不变：① 候选 symvers CRC + protected 交集（本段实查 `artifacts/kmi-candidate-2026-12-24/` 仍空 0 项，不预称 KMI、签名三选一不得默认）；② ★备份整镜像 + 异地快照（当前唯一需用户拍板项，LSM 为可延后子决策、不连带）；③ 绑镜像哈希的探针单独授权。探针 **NO-GO**、全部产物 UNVERIFIED 禁止刷写不变；本段不授权任何设备动作。依据 [CONSISTENCY_V20_2026-12-24.md](docs/audit/CONSISTENCY_V20_2026-12-24.md) V20-01/03/07/08。

- **LSM 风险登记（不新增编号、待定版）**：隐式默认 `lsm=` 静默禁用 SELinux 且 pin 升级可静默改安全形态，landlock/yama 死名误导审查；定版前不得以「默认无害」引用，探针判读建议核对 dmesg `initializing lsm=` 行。vendor 模块对 SELinux 禁用的反应、systemd 无 policy permissive 行为未知。候选 A/B/C 见 DECISION_LOG V17，未代选。
- A2 身份就绪、busybox applet、mdt 分段完整均为主机/样本侧证据，不下调 T5/语法/PAS/运行时加载残余；MV 关闭打包层无钥残余，真实钥注入与运行时停泊门仍在。

## 2026-12-24 并行 NM：T5/FEC 口径回填（append-only，约 13:05 CST）

> 本节为追加当前口径，不改写上方历史；与上方「非
> `SMOKE_PASS_T5`、runtime 未跑、busybox 语法未实跑」
> 及「FEC 未验/只登记哈希」表述冲突时以本节为准。
> 主机侧登记 only，未碰设备。依据一致性 V21
> V21-05/V21-06：[CONSISTENCY_V21_2026-12-24.md](docs/audit/CONSISTENCY_V21_2026-12-24.md)。

- **T5 通过（MX/ND，取代 NB 段登录链口径）**：MX 以
  qemu-aarch64 实跑 MU 静态 busybox 目标件（`--list`、
  `grep -E`、`od -An -tx1`、隔离 netns 内 `ip` 配置+
  回读全过）与 MO pin dropbear 2026.95 aarch64 目标件
  （`-V`/`-h` 含 `-D` 等必需旗标、server+dbclient+
  busybox ash 回环登录成功、错钥拒绝）；ND 按 EK §6
  裁定 **`SMOKE_PASS_T5`**，身份升级为
  `SC_IDENTITY_READY_RUNTIME_ASSERTED`（A4 已回填）。
  依据 [QEMU_AARCH64_SMOKE_MX_2026-12-24.md](docs/nixos/QEMU_AARCH64_SMOKE_MX_2026-12-24.md)、
  [DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md](docs/nixos/DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md)。
- **T5 边界不变**：无单次运行在 aarch64 目标件跑完
  SMK 全矩阵（权限负例/双钥/`command=` 在 x86 同版本件
  完成，等价性靠同版本+src 967/967 逐文件相同）；
  qemu-user 不证 ACK 内核/vendor 模块/UDC/gadget/NSS/
  devtmpfs/熵源；reproducibility（A5）仍 not-run；
  SMK-10 sk 仍 BLOCKED。**T5 ≠ stage1 SSH 就绪**：
  真实唯一钥源（用户动作）、T4 derivation、闭包裁剪/
  32 MiB 对照、设备通道均未关闭，空钥 fail-closed 不变。
  R-071 版本门子项关闭、残余降为运行时面（见
  RISK_REGISTER NM 节），不新增风险编号。
- **FEC 抽样级实证（LX/NJ，取代「FEC 未验」口径）**：
  8 分区全部 `PASS_SAMPLED_ONLY`，合计 **32,836 /
  40,001,536 码字 parity 逐字节一致、零 mismatch**，
  每分区 FEC 哈希与 EC checkpoint 8/8 相等（输入绑定）。
  依据 [AVB_FEC_SAMPLED_LX_2026-12-24.md](docs/recovery/AVB_FEC_SAMPLED_LX_2026-12-24.md)。
  边界：`fec_verified=false` 不变、未抽 99.92% 未验证、
  纠错恢复未演练、全量验证需向量化/C 决策；G-D5
  hashtree 部分关闭、FEC 仅抽样级、CRC/MD5 半以 LU
  判定为准，**G-D5 不整体关闭**，不证信任根/U1/ARB/可刷。
- 三道未跨之门不变：① 候选 symvers CRC + protected
  交集（本节实查 `artifacts/kmi-candidate-2026-12-24/`
  仍空 0 项，不预称 KMI、签名三选一不得默认）；
  ② ★备份整镜像 + 异地快照（当前唯一需用户拍板主项，
  研究包 MZ 429 条目同卷快照不满足异地）；③ 绑镜像
  哈希的探针单独授权。探针 **NO-GO**、全部产物
  UNVERIFIED 禁止刷写不变；本节不授权任何设备动作，
  本次追加致证据登记漂移、R-072 不关闭。

## 2026-12-25 今晨口径回填（V23 修复，append-only）

FAIL-5 已用官方 clang r510928 清零（3905/3905、kmi-check 6344/6344）；探针 UKI v3（89 件供应商闭包）静态 ACCEPT；★A 集 7/7 整镜像采集+异地 Drive 加密快照完成，残余 B 集内容与 userdata 核心集（中继停滞，等 WiFi/USB）；L1 WiFi 推荐基线 75 件、显示/触控 93 件、音频 63 件、btqca .ko 静态通过；NixOS minimal 断言 2→0、全构建等 aarch64 builder。三门：①KMI CRC 闭合残余签名定版+运行时 ②★残余 B 集+userdata ③探针绑哈希授权未给。探针 NO-GO，UNVERIFIED 禁刷；本节取代此前「候选目录仍空/★为唯一待拍板」口径，历史正文保留不改。新风险面：异地口令单副本（待用户抄存）、userdata 中继停滞、stage1 L3 注释行预期 FAIL（授权文本须引用）；R-072 登记漂移本批修复后仍结构未关闭。

## 2026-12-25 RISK 计数口径修正（伊蕾娜审阅，append-only）

编号至 R-072；「风险至少 72 条」为编号上限口径，本文件内唯一编号出现 22 个，全量枚举不在本文件。引用风险计数须带此口径，不得称本文件登记 72 条。R-072 登记漂移本批再修（V23 入包、指针 529），结构仍未关闭。

## 2026-12-25 下午定版回填（append-only，约 14:30 CST）

> 本节只追加现行口径，不改写上方历史正文；与上方
> 今晨 V23 节「残余 B 集内容 / 签名定版残余 /
> 探针绑哈希授权未给 / stage1 L3 预期 FAIL」等
> 表述冲突时以本节为准。主机侧登记 only，未碰
> 设备，不授权任何设备动作，不预关任何条目。
> 依据 [RISK_REGISTER_RECHECK_2026-12-25.md](docs/risk/RISK_REGISTER_RECHECK_2026-12-25.md)
> （25 行，`504ea8b9…e69`）与 DECISION_LOG
> 2026-12-25 三节定版记录。

- **签名 (a) 定版**：用户 2026-12-25 09:49
  Asia/Shanghai 定版保留 protected 表，适用于
  探针/L0，签名三选一在该范围关闭；L1/L2 前
  再议 (b) 清表 / (c) 重签。残余不变：CFI 与
  运行时可加载未验，R-064 不得称整体关闭。
- **★B 集已上云**：B 集五分区已加密上传 Drive
  私有并回读一致（2026-12-25 10:01），不再
  残余；★残余仅 userdata 核心集（等 WiFi/USB，
  中继停滞实证在册）。恢复骨干仍未成立，不得
  承诺刷官方包即可恢复。
- **探针第一段已授权待执行**：用户 2026-12-25
  11:41 接受 userdata 残余、仅授权第一段 FD
  单次 RAM-only（img 3,645,440 B，
  `64ae5dd9…31178`，零外接介质，180 s 观测）；
  用户暂无电脑/U盘，执行待有主机，现场勾
  P-05M/06/07/08，载荷哈希或设备状态重大变化
  授权作废须重确认。第二段 UKI 未授权，须绑
  v4 哈希 `c4c84aed…83f1b` 并附带 `panic=`
  秒数；v5 双钥草案不得沿用 v4 授权。执行包
  [PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md)。
- **LSM/SiPolicy/pstore 定版**：用户 2026-12-25
  11:59 按推荐定版——LSM A 显式 bpf-only
  （探针/stage2 同选，stage2 已落地）、SiPolicy
  探针期 A 介质纪律（B 补丁留 FD 下次重建）、
  pstore 双 guard `efi_pstore.pstore_disable=1
  pstore.backend=ramoops`。UKI v4 已含
  `lsm=bpf` 与双 guard，公钥真源全文注入，
  stage1 L3 预期 FAIL 已转绿，accept 17/17
  ACCEPT_STATIC_ONLY；只证打包形态，不下调
  运行时残余。
- **R-064 至 R-072 残余不变**：九条无一整体
  关闭，残余等级与关闭条件续
  [RISK_R064_R072_RECHECK_2026-12-25.md](docs/risk/RISK_R064_R072_RECHECK_2026-12-25.md)；
  R-072 仅指针层更新（一致性 V29 全绿：证据
  哈希 60/0/1、回归 109/0/17、链接 2769/0，
  见 [CONSISTENCY_V29_2026-12-25.md](docs/audit/CONSISTENCY_V29_2026-12-25.md)；
  研究包条目数引用须带时点），登记漂移结构
  未关闭，本节追加本身亦属该漂移面。
- **登记缺口（只报，本节不新增编号）**：
  ① 所有权类风险面此前正文命中 0——SMEM
  outbound 单写者、hwspinlock 双 OS 同身份
  互释锁、SPMI APID 写错外设整机崩、SDAM
  跨 OS 共享状态、watchdog 节点 `reserved`
  姿势（伊蕾娜 39 份结论转达、未本地复核
  原文，本地样本级口径见
  [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)）；
  是否新增编号或挂父条待后续评估，不下调
  任何残余。② 口令/私钥单副本面已扩为异地
  口令、B 集口令、备用私钥三件（均 VM 单
  副本待用户抄存），另手机 B 集明文文件夹
  待用户确认删除。③ builder 上传面纪律已在
  首验清单定版（私钥/口令/B 集/研究包永不进
  构建输入），注册待用户拍板，未注册未上传。
  待拍板全表见
  [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md)。
- **计数口径不变**：编号至 R-072，本文件唯一
  编号 22 个，不得称本文件登记 72 条；文首
  「共 63 条」为 2026-12-24 历史口径，引用
  须带时点。
- 三门现行：① KMI CRC 闭合 + 签名 (a) 定版，
  残余运行时；② ★残余 userdata 核心集；
  ③ 探针第一段已授权待主机执行、第二段未
  授权（绑 v4 哈希）。探针未执行前 **NO-GO**，
  全部产物 UNVERIFIED 禁止刷写不变。

- 2026-12-26 真机只读采集：GPT 原始条目缺项关闭，R-004 残余收窄为 super 尾部成因/OTA-COW 占用未知；R-004/R-066 不整体关闭，尾部禁用、PL-09 未授权不变。依据 docs/boot-chain/LIVE_PROBE_ANALYSIS_2026-12-26.md。
