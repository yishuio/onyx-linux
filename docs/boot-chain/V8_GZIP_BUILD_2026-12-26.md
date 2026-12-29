# V8 gzip 构建（2026-12-26）

> 主机侧构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认，由主会话协调。
> 三禁不变：原镜像/V0–V7 不重试、不切 B 槽、不进
> fastbootd；vbmeta flags=3 禁区不变。目标始终
> NixOS，hakios 仅借启动入口解包命令名。
> 输入：`V7_OBSERVATION_2026-12-26.md`（19:27:53
> 发送 OKAY 0.347s，用户报告一直黑屏无 logo，
> 19:28:34 已回 fastboot、约 41 秒，已正常 reboot
> 恢复）与 `V7_HEADER_V1_BUILD_2026-12-26.md` 变量序。

## V7 结果判读（含歧义，不定案过头）

V7 相对 V6（header v4，logo+很多行小字约 10 秒
重启 = LOAD-FAIL，vidconsole 已生效，真机实测）
唯一实质变量 header v4→v1。结果黑屏无 logo、
约 41 秒回 fastboot。**两种解释都成立，现有
证据分不开**（修正观察文件“U-Boot 未执行、
v4 为必要条件”的过强定案，保留原文、此处追加
口径）：

1. **ABL 未执行**：ABL 对 v1+未压缩 kernel 段
   拒载/不跳，约 41 秒是 ABL 侧兜底回 FB 的
   时长（推断）。
2. **U-Boot 盲跑**：U-Boot 已执行、hakios load
   仍失败、走 V7 诊断 sleep 40 后 reset，但 v1
   链下显示未初始化（无 logo、无字），约 41 秒
   与 sleep 40+启动开销精确吻合（时序推断）。

两种解释的共同点：v1+未压缩组合没有带来
/chosen initrd 地址的可用证据，且丢了 V6 的
显示信号。V8 按既定变量序只动 gzip：原链
（据述成立）是 v1+gzip+拼接小 DTB，ABL 的
解压路径可能正是执行 U-Boot 并写
linux,initrd-start/end 的那条；原链当年无标记
的共同病灶 text_offset 下溢已修 0，gzip 内装
修复版，不重蹈（源码+主机实测）。

## 单变量与对照基线

对照基线 **V7**。相对 V7 唯一变量：kernel 段
未压缩 U-Boot+原厂 DTB 拼接 → **gzip(U-Boot
text_offset=0 修复版)+原厂 DTB 拼接**。

- gzip 参数：level 9、mtime 0，头 10 字节
  `1f8b0800 00000000 0203` 与原链（V0 kernel
  段实测）逐字节相同；解压往返逐字节等于
  本版 U-Boot（主机实测）。
- header v1/page2048、kernel/ramdisk/second/
  tags 地址、os_version=0、cmdline 空、
  second/recovery_dtbo=0 与 V7 逐字相同；
  HKUB ramdisk 逐字节不变；原厂 DTB 段
  （966,262 B）逐字节不变、仍拼在 gzip 流后。
- bootcmd 逻辑与时长编码不变（失败 sleep
  40/55/70/85/100/115、标记重复 3 次）；
  呈现层两处：标记改名 V7→V8、加 ANSI 颜色
  （失败红 `ESC[31m`、BOOTI 绿 `ESC[32m`，
  VIDEO_ANSI=y 源码依据；env blob 1,202 B
  内放得下，bootcmd 970 B、pad 39 B）。用户
  只报时长+颜色，不依赖拍照读字。
- 段级 diff：kernel 段 2,374,198 →
  1,505,268 B（gzip 539,006 + DTB 966,262），
  ramdisk 偏移随之提前（布局派生，非主动
  变量）；U-Boot 本体除 env blob 外与 V7
  逐字节相同；整镜像 6,916,096 → 6,045,696 B。
- 交叉验证：同段喂本地 mkbootimg.py
  `--header_version 1 --pagesize 2048`，同大小、
  仅差 2 字节（second_addr 高位取原链值，
  同 V7 口径），id SHA1 一致（主机实测）。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v8-gzip-UNVERIFIED.img | 6,045,696 B | `de3109c134c820134f1c6c9821d89b528b4533861cc9134b49eb3e089b3754ae` |
| kernel 段（gzip+原厂 DTB） | 1,505,268 B | `5b310143143a9e890b7266f98c80ad0d99890d8490ccbfa5d7832d01e3f58b7d` |
| u-boot-v8.bin.gz | 539,006 B | `432bec3b1c971c0606b25b377e255c977a2ca1712d8916c4895101c0ea544dd0` |
| u-boot-v8-gzip.bin（解压后） | 1,407,936 B | `59e05eec830dfec2d2a231593f3a2c5f59dbf37f538ec93649437f0f0b970cd1` |
| ramdisk HKUB（不变） | 4,538,368 B | `f523cde381bec220bf63caccbb59fc60d90a65f1917045f7deb536ec398e18f9` |

路径 `artifacts/v8-gzip-20261226-UNVERIFIED/`
（镜像、build-v8.py、build.log、manifest.json、
hakios-onyx-v8.env、kernel/ramdisk 段、
u-boot-v8-gzip.bin、u-boot-v8.bin.gz）。
静态验收 19/19（gzip-header-original-chain、
gzip-roundtrip-uboot、stock-dtb-identical-
appended、env-bootcmd-v8-ansi-verbatim 等，
明细在 manifest.json）。静态验收只证组装
自洽，不证 ABL 接受/解压。

## 上机判读表（RAM-only 一次，掐表，不需拍照）

记录发送、logo 出现（如有）、reset/回 FB 三
时刻。用户只报：有无 logo、总时长、末尾标记
颜色（红/绿/无）、大概行数。时长档沿 V7。

| 现象 | 判读 | 说明 |
|---|---|---|
| logo+很多行，约 40–50 s，红标记 | `ONYX-V8-LOAD-FAIL` | gzip 恢复执行+显示，但 /chosen 仍无 initrd 地址：假设①基本排除，转下节（patch 路升第一） |
| logo，约 55–65/70–80/85–95 s，红 | KOFF0/IOFF0/DOFF0 | load 成功、offset 为 0：/chosen 已写、env 导入异常 |
| logo，约 100–110 s，红 | PREVBL-EMPTY-OR-0 | offsets 已导入、prevbl 单独缺失：patch U-Boot 导出 ramdisk 地址 |
| logo，约 115–125 s，红（先绿后红） | BOOTI-RETURNED | 四重全过、booti 返回：查 LMB/reserved 重叠 |
| >150 s 不 reset / 持续滚动 | booti 已跳内核 | 内核运行或挂死，转内核阶段；手动重启恢复 |
| 一直黑屏无 logo，约 40 s 回 FB | 与 V7 同形，仍歧义 | ABL 未执行 或 U-Boot 盲跑 sleep 40：gzip 未改变 v1 链行为，转下节 V9 |
| 黑屏且远小于 40 s / 远超 50 s 回 FB | 新现象 | 记录时序原文，不重试同哈希；远超可能盲跑进更高档（load 已过但无显示） |

注意：黑屏约 40 秒**不能**单独证明 U-Boot
没跑（sleep 40 盲跑同形）；要分开两者需
USB 串口日志或改 sleep 档位错开 ABL 兜底
时长，均属下一版变量，不混入 V8。

## 若 V8 仍黑屏/LOAD-FAIL：下一候选对比

| | V9 小 DTB | 回 v4 + patch U-Boot |
|---|---|---|
| 组合 | v1+gzip+U-Boot 自有 DTB 8,544 B（最接近原链全形） | v4/page4096+未压缩（V6 已证 logo+日志上屏）+重编译 U-Boot |
| 改动 | 单变量换拼接段，主机侧分钟级 | 重编译：扫内存 HKUB magic 或导出 ramdisk 地址绕开 /chosen，合并开 ACM usbtty（电脑捕获全日志，解决拍不清字） |
| 验证什么 | 原厂大 DTB（两棵拼接 FDT）是否干扰 ABL 选树/合并与 /chosen 生成 | 不依赖 ABL 写 /chosen，确定性最高；顺带拿到完整日志通道 |
| 风险/代价 | 仍可能黑屏歧义，再耗一轮上机；小 DTB 同时是 U-Boot 入口 FDT 来源，显示/驱动节点更少 | 改动最大：扫描范围/误报、ACM 的 PHY/role 靠 ABL 遗留状态未知（V7 文档核查，config/源码依据）；新构建须重新静态验收 |
| 证据基础 | 原链自述成立（未本地复现） | V6 真机实测执行+显示；HKUB CRC 主机实测全对 |

**推荐序**：

1. **V8 黑屏（无 logo）→ 先 V9**：这是原链
   最后一个未对齐变量，成本最低；V9 若仍
   黑屏，原链全形在本机不成立即可定案，
   不再在 v1 链上耗轮次，直接转 patch 路。
2. **V8 logo+LOAD-FAIL → 跳过 V9，直接
   patch 路**：执行与显示已恢复、卡点明确
   在 /chosen 不写，换小 DTB 改变 /chosen
   生成的概率低，不值得一轮；patch+ACM
   一版同时解决绕开 /chosen 与日志捕获。
3. V8 进更高档（offset/prevbl/booti）则按
   判读表对应项走，不预设。

研究包攒批带本篇（镜像本体不入包，沿既有
排除口径）。
