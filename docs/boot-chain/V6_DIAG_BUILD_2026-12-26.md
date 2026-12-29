# V6 诊断版构建 + V5 FAIL 源码级分析（2026-12-26）

> 主机侧分析+构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认，由主会话协调。
> 三禁不变：原镜像/V0–V5 不重试、不切 B 槽、不进 fastbootd。
> 输入：`V5_OBSERVATION_2026-12-26.md`（19:10:14 发送 OKAY
> 0.433s，只有 logo、无内核日志/横幅，19:11:28 用户报仍在
> 开机动画，即发送后约 74 s 已 reset 并进入 Android 开机
> 动画、未到桌面）、`V5_BOOTI_BUILD_2026-12-26.md`。
> 时序对照 V4：19:04:20 发送、19:05:09 报 logo、19:05:32
> 报进系统，bootcmd 三段 sleep 合计 30 s 后 reset。

## 时序判读（先定性）

V5 bootcmd 失败分支原文核对（env 文件与二进制内嵌 env
一致）：`echo ONYX-FAIL ...; sleep 60; reset`，确为 60 s。
74 s 总时长 = ABL 加载+U-Boot 初始化+scsi scan/hakios load
+sleep 60+reset+ABL/kernel 到开机动画，余量约 14 s，与
FAIL 兜底吻合（证据等级：真机时序+源码原文，推断）。
反证约束：`CONFIG_PANIC_HANG=y`、watchdog 未 autostart，
若 scsi scan/hakios load/booti 挂死或 panic，不会自行在
约 60 s 量级 reset；能 reset 说明脚本走到了 sleep 60，
即四重非 0 检查至少一项为 0/空，或 booti 快速返回后落入
同一兜底。scsi scan 挂起基本排除；scsi scan 失败本身被
`;` 忽略、不阻断后续（源码依据）。

## 源码级链路（谁填充什么）

源码树 `backups/uboot-mainline-2026-12-26/build/u-boot-src`，
配置 `build/out/.config`，board env
`artifacts/uboot-booti-env-UNVERIFIED/hakios-onyx.env`。

- `prevbl_initrd_start_addr`：`CONFIG_SAVE_PREV_BL_FDT_ADDR=y`
  与 `CONFIG_SAVE_PREV_BL_INITRAMFS_START_ADDR=y` 均开。
  `arch/arm/lib/save_prev_bl_data.c`：取入口寄存器 x0
  （`save_boot_params(reg0)`，ABL 按 Linux 协议传的 FDT
  地址），先过 `is_addr_accessible`（须落在 mem_map DRAM
  bank 内）与 `fdt_valid`，再读该 FDT `/chosen` 的
  `linux,initrd-start`（64/32 位都试），非 0 才
  `env_set_addr("prevbl_initrd_start_addr", ...)`；任一
  失败则该变量根本不存在（不是 0）。V5 的
  `test ${prevbl_initrd_start_addr} != 0` 在变量不存在时
  展开为空，检查不通过（推断，hush 展开语义）。
- `hakios load`（无参，`cmd/hakios.c:do_hakios_load`）：
  `previous_boot_ramdisk()` 同样从 x0 的 FDT `/chosen` 读
  `linux,initrd-start`/`linux,initrd-end`，缺任一或
  end<=start 即失败返回。成功则把该段当 HKUB 容器：
  `take_container` 对**每个**条目先验 CRC32，再分发；
  本容器条目 kernel/initrd/dtb 只打印 skipped，
  `env` 条目走 `take_env` → `env import -t` 导入
  `linux_kernel_offset=0x1000`、`linux_initrd_offset=
  0x381000`、`linux_dtb_offset=0x452000` 及 sizes/bootargs
  （主机侧从 V5 ramdisk 实测解析，四条目 CRC 全对，
  env 文本格式正常）。任一条目 CRC 坏（注释明言：前级
  ramdisk 所在内存可能已被 U-Boot 用过）则整 load 失败、
  env 不导入、三个 offset 保持默认 0。
- 即 offsets 与 prevbl **同源依赖**：ABL 传给 U-Boot 的
  FDT `/chosen` 里必须有指向本镜像 ramdisk（HKUB）的
  `linux,initrd-start/end`。HakiOS 原链是 header v1
  （其自述真机成立，未本地复现）；V2–V5 是 header v4，
  ABL 对 v4 boot.img 的 ramdisk 段（generic ramdisk，
  init ramdisk 在 init_boot）是否加载、是否写
  initrd-start、写的是否本段，本地无真机证据（未知）。
- `scsi scan`：booti 路径并不需要它（HKUB 在 RAM 里），
  是原 loader 链遗留；失败被忽略，挂起已被时序排除。
  其耗时未知但被 74 s 总时长上界约束在数秒量级（推断）。
- echo 不上屏：env 本来就是 `stdout=serial,vidconsole`、
  `CONFIG_CONSOLE_MUX=y`、`CONFIG_VIDEO_SIMPLE=y`、
  DTS simple-framebuffer@fc800000 1280x2772，logo 由
  video uclass `show_splash` 画出（真机已见）。文字为何
  不见（stdio 绑定时机/设备名/刷新/颜色）本地未定案
  （未知）；单靠 env 改 stdout 不保证上屏，故 V6 以
  时长编码为主信号、echo 为辅。

## 假设排序（概率从高到低）

1. **ABL 未在 FDT /chosen 写本 ramdisk 的
   linux,initrd-start/end**（或写的是 init_boot 的
   ramdisk）：hakios load 在 `previous_boot_ramdisk`
   失败 + prevbl 变量不存在，四重检查全灭，走
   sleep 60。统一解释全部现象。证据：源码依据
   （同源依赖）+ header v4 与 HakiOS v1 差异（推断）。
2. **ramdisk 在位但 HKUB 条目 CRC 坏 / magic 不对**
   （ABL 落点与 U-Boot 自用内存重叠被踩，或落的不是
   HKUB）：load 失败、offsets 为 0，prevbl 可能非 0。
   证据：源码依据（CRC 先验+注释），发生与否未知。
3. **env 导入失败**：offsets 为 0。主机侧 env 文本与
   CRC 均正常，概率低（源码+主机实测）。
4. **load 成功、offsets 非 0，但 prevbl 单独缺失**：
   `save_prev_bl_data` 的 is_addr_accessible/fdt_valid
   额外门槛比 hakios load 更严（后者直读 x0 FDT 不验
   bank），存在分叉可能。证据：源码依据。
5. **四重检查全过、booti 快速返回**（LMB/reserved
   重叠、Image/DTB 校验拒绝）：落同一 sleep 60。
   kernel Image 头主机实测正常（text_offset=0、
   image_size 与 initrd 相接），概率最低但未排除。
6. scsi scan 失败/挂起：失败不阻断、挂起与时序矛盾，
   基本排除（源码+时序）。

## V6 单变量设计

相对 V5 唯一变量：U-Boot bootcmd → 诊断版。其余
（header v4/page4096、text_offset=0、原厂 DTB 拼接段、
HKUB ramdisk、os_version/cmdline/signature）逐字节不变。
实现：原地 patch V5 U-Boot 编译 env blob（偏移
1,109,183、长 1,202 B）中的 bootcmd 行，余量以
`onyx_v6_pad` 填充，blob 长度不变。

诊断 bootcmd 要点（全文在产物 `hakios-onyx-v6.env` 与
manifest）：先 `setenv stdout/stderr vidconsole` 再 echo
（上屏尝试，辅信号）；`scsi scan` 保持无条件（与 V5
一致，不改变其语义）；`if hakios load` 显式判返回码；
三个 offset 与 prevbl（空/0 合并）逐项检查；每失败点
echo 标记后 sleep **不同时长**再 reset；全过则与 V5
相同 setexpr+booti，booti 返回 sleep 85 reset。

选型理由：(a) 纯 echo 上屏不可靠（stdout 本已含
vidconsole 仍不上屏，原因未定案）；(b) 时长编码不依赖
任何显示/串口通道，V4/V5 时序已证 reset 时刻可观测，
15 s 间隔远大于 ABL/U-Boot 初始化抖动；(c) 其他屏幕
信号（清屏/画图）需改 DTS/config，非 env 级、破坏
单变量。故 (b) 为主、(a) 顺带。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v6-diag-UNVERIFIED.img | 6,922,240 B | `f700a4ba82aaa578afc7da62b8dfd4df0627cc76b2350767cf85b25e55a29807` |
| u-boot-v6-diag.bin | 1,407,936 B | `5df5b3c3bbc298c81b66db8fa8e09bb3d496f2686efde8e6a655f2c7c9594292` |

路径 `artifacts/v6-diag-20261226-UNVERIFIED/`
（镜像、u-boot-v6-diag.bin、build-v6.py、build.log、
manifest.json、hakios-onyx-v6.env）。静态验收 19/19
（沿 V5 口径，diff 项为 diff-confined-to-uboot-env-blob；
与 V5 逐字节 diff 960 B，全部在 env blob 内，镜像偏移
1,113,479–1,114,480）。bootcmd 长 945 B，pad 条目 64 B。

## 上机判读表（RAM-only 一次，掐表）

记录三个时刻：发送、logo 出现、reset（屏幕切到开机
动画/黑屏重启）。以 **logo→reset** 为主判据（ABL 加载
抖动不计），发送→reset 为辅；各档含 scsi/hakios 数秒
开销，15 s 间隔留足余量。若 echo 文字这次上屏，直接
读 V6-* 标记，与时长互证。

| logo→reset | 判读 | 卡点 |
|---|---|---|
| 约 10–20 s | `V6-LOAD-FAIL` | hakios load 失败：/chosen 无 initrd-start/end、ramdisk 非 HKUB、条目 CRC 坏、或 env 导入失败（假设 1/2/3） |
| 约 25–35 s | `V6-KOFF0` | load 成功但 kernel_offset=0（env 导入异常，假设 3 变体） |
| 约 40–50 s | `V6-IOFF0` | initrd_offset=0（同上） |
| 约 55–65 s | `V6-DOFF0` | dtb_offset=0（同上） |
| 约 70–80 s | `V6-PREVBL-EMPTY/0` | offsets 已导入、prevbl 单独缺失（假设 4） |
| 约 85–95 s | `V6-BOOTI-RETURNED` | 四重全过、booti 返回（假设 5） |
| >120 s 不 reset / 出现内核日志或横幅 | booti 已跳内核 | 内核运行或挂死，转内核阶段；手动重启恢复 |
| logo 后远小于 10 s 回落 | 脚本外崩溃 | 与 V5 时序不符的新现象，记录原文时序 |

注意：scsi scan 若本身耗时异常长，各档整体后移；
logo→reset 与发送→reset 双记可校正。失败不重试同哈希
（`f700a4ba…9807`）。

## 下一步修复方向（按 V6 结果）

- LOAD-FAIL：优先单变量回 header v1/page2048（HakiOS
  原链格式）+ 同 V6 bootcmd，验 ABL 是否因此写
  initrd-start；或改 HKUB 载体（拼进 kernel 段尾/
  fastboot stage），绕开 ramdisk 落点依赖。
- PREVBL 缺失：patch U-Boot 使 hakios load 成功时把
  ramdisk 地址导出 env（previous_boot_ramdisk 已有
  start），或放宽 save_prev_bl 的 bank 检查；属源码
  改动，单独一版。
- BOOTI-RETURNED：查 booti LMB/reserved 重叠与
  Image/DTB 落点，下一版加 booti 前内存布局回读
  （时长编码或 fastboot oem console 类通道评估）。
- 内核已跳：转 initramfs/console 阶段，U-Boot 入口链
  关闭。

研究包攒批带本篇（镜像本体不入包，沿既有排除口径）。
