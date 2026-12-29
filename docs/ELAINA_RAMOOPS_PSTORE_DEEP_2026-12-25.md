# 伊蕾娜补线结论落盘：ramoops/pstore 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。ramoops 是探针取证面，本结论不改分级、不改 UKI v4 绑定。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）ramoops/pstore 深查线回传结论，2026-12-25 下午经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。结论本身未明示基准版，她随后确认研究包 710 条目版为准；只核查、未提交任何东西。更正：tuna 静态固定、非 dynamic。

## 1. tuna/onyx 原文：同址 2+2，mtdoops 同址别名

- 【已验证（转达）】tuna.dtsi 第二 reserved 块 ramoops `reg 0xa3500000+4MiB`，console 2MiB+pmsg 2MiB，无 record/ftrace/ecc/no-map，静态固定非 dynamic。
- 【已验证（转达）】onyx Xiaomi mtdoops/bootmonitor 同址同 2+2 别名，不在 reserved-memory 预留、只在 tuna 定义，overlay 零覆写；reserved 文件无 ramoops、静态 no-map 三 reusable，段落空档分类查不到、不能当空闲，mtp/pm 无引用、bootargs 无参数。
- 【已验证（转达）】kera 动态 2MiB qcom pmsg2/mem2 不可用、仅 no-map 惯例，tuna 无消费者。Xiaomi 协调/UEFI 分类/HyperOS DTB 查不到。
- 本地对照：本地样本 ramoops 区 `0xa3500000 + 0x400000`、console-size/pmsg-size 各 `0x200000`、无 record 区，与转达逐项一致（样本级，见 `docs/boot-chain/PSTORE_EFI_VARS_DECISION_2026-12-24.md`）；本地此前登记「ramoops 节点未确认、基底 reserved 全表未产出」，转达给出 tuna 原文定位，但 onyx-v-oss 未核未采用、运行时 FDT 未采集，不得据此称本机运行时节点已证。mtdoops/bootmonitor 同址别名本地未登记，只作转达记录；探针后不经 HyperOS 完整启动再收割的纪律不变（Android 可能消费/清零）。

## 2. mainline 形态：裸 ramoops，minidump 非标准

- 【已验证（转达）】mainline 裸 ramoops；`qcom,ramoops` minidump 动态合入查不到、非标准，动态不保证同址固件收集。ION 式私有后端不迁移。
- 【已验证（转达）】binding 必填 compatible/reg、四区至少一（缺省 0、剩余归 oops），ecc/mem/max/flags，旧属性过不了 check；no-map 不要求（Sony 无），叠 UEFI nomap 警告须 A/B，reusable/重叠危险（ishtar 实例）。单 backend 文件四类，config+size 同时给；读不删、unlink 回收、计数清零、开机归档，systemd 默认归档 Unlink、NixOS 默认查不到。max-reason 取值 1/2/≥4/0/INT，正常验证用 always+≥4；取整 2 幂，ECC 16 一致，mem 1 原子失效保持 0。
- 【源码依据（转达）】Sony pdx234 `0xffd00000` 768K（console256/record4/pmsg256/ecc16）；ishtar 无逐板地址不可搬。8650/8750 SoC/MTP 多机原文、三代/Mu 跨重启实测查不到。OnePlus 13 下游强制重启 console 保留非 mainline/UEFI，QCS EFI bootloader 可改写。
- 本地对照：本地样本 config PSTORE/PSTORE_RAM/CONSOLE/PMSG 均 `=y`、PSTORE_BLK 未设，配置层非阻塞，与裸 ramoops 路线同向；无 record 区意味着无 dmesg crash-record，探针后「无 dmesg-ramoops 文件」不得误判 ramoops 失效（本地已登记）。NixOS 归档默认本地未核，stage1 收割后不删原件的纪律不变。

## 3. 存活与 UEFI 跨重启：warm 存活、冷不保，分类决定成败

- 【已验证（转达）】存活取决于复位类型：warm/watchdog/panic 可留，冷/关机/typical DDR 不维持，正常 reboot 被 max-reason=2 过滤。
- 【已验证（转达）】UEFI 决定 RAM、DT 再 carve；UEFI 不知可能占用，只靠 DT 不保证，ABL 地址不能平移。warm DDR 可读，XBL 清零查不到，scratch/ABL/堆局部清零可能；PSCI 冷 RESET2、warm 路径 2025-26 EDK2 不保证，8735 保 DDR 查不到，须真机矩阵。
- 【推断（转达）】Conventional 切 Reserved+WB、DT 同址为首选，次 BsData HOB；裸 Conventional 覆写、RtData 错、UC 避免、图外 XPU 风险；Mu 条目形态先例查不到、uefimem 转录缺。HyperOS 后日志不可信、独立区不保活，首期同址+G6 量化。efi-pstore 不可靠、ERST 排除，blk 跨冷 panic/UFS 另评，USB 抓不到早期，主 ramoops+帧缓冲+落盘。
- 本地对照：本地 pstore 双 guard 已定版 `efi_pstore.pstore_disable=1 pstore.backend=ramoops`（R-069），与转达「efi-pstore 不可靠」同向且更严（fail-closed，宁可无 pstore 不写变量）；UEFI 内存图标记未验（R-055）、运行时 FDT 未采集，分类成败论与本地 reserved-memory 对照一致。warm/冷存活本地零实测，不得称本机已证；探针判据不依赖 ramoops 单独成立。

## 4. 迁移姿势：同址 2+2 改名 no-map，A/B 门序

- 【推断（转达）】首期同址 2+2 改名、加 no-map、A/B 对照、删私有消费者、PSTORE built-in；改址/缩容/重分/ECC/ftrace 非目标。A 同址删私有推荐，B 切分、C 改址、D 原样均否，E 禁用回退；reserved+no-map 首启只读 EFI/iomem，异常停、不 memmap 绕。门序 G0 validate、G1 日志无 OVERLAP、G2 空态、G3 pmsg warm、G4 panic console、G5 冷/warm、G6 HyperOS 可复现、G7 回归；非 ftrace/ECC/record/冷保证/bootmonitor/改址/minidump。风险序 UEFI>DTB>协调>no-map>ECC>循环。
- 【源码依据（转达）】无 record 时 panic 验证看 console+pmsg、非 dmesg。
- 本地对照：本地未实施改名/no-map/A/B，门序只登记转达推断、不定版；与本地既有 R-1..R-7（保留区全表、efivars 禁用、config 复核、后端清单、uefivarstore diff）互补不替代。`panic=` 秒数仍待第二段授权时附带，UKI v4 绑定不变。

## 5. 结论汇总

| 项 | 结论 | 状态 |
|---|---|---|
| tuna/onyx 原文 | ramoops `0xa3500000`+4MiB、console2+pmsg2 静态固定，mtdoops 同址别名、overlay 零覆写 | 转达已验证；本地样本同址一致，运行时未采集、onyx-v-oss 未采用 |
| mainline 形态 | 裸 ramoops，qcom minidump 非标准；binding 四区/max-reason/ECC 语义 | 转达已验证；本地 config 内建、无 record 不误判 |
| 存活/UEFI | warm/watchdog/panic 存活、冷不保；UEFI 分类决定成败，DT 单独不保证 | 转达已验证+推断；本地双 guard 定版、内存图未验、零实测 |
| 迁移 | 同址 2+2 改名 no-map A/B、删私有、built-in，G0-G7 门序 | 转达推断；本地未实施未定版 |

明确查不到（转达）：qcom 合入、8650/8750 原文、跨重启实测、XBL 清零、warm 保 DDR、Mu 先例、Xiaomi 协调、UEFI 分类、DTB 一致、NixOS 默认。

后续：不阻塞真机三步（探针第一段 FD 执行 → WiFi/USB 采 userdata 核心集 → 探针第二段 UKI v4 绑哈希授权）。伊蕾娜已补 earlycon/debug UART 一线，与 QRTR/QMI、kdump/crash 深查维持三线并行，回传后另行落盘核对；本文档待下批批量记账入包。
