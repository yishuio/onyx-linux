# V14 面包屑阶段延时版：bootargs 核查 + 秒重启分析 + 构建（2026-12-26）

> 主机侧分析+构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认。
> 三禁不变：原镜像/V0–V13 不重试、不切 B 槽、
> 不进 fastbootd；vbmeta flags=3 禁区不变。
> 目标始终 NixOS，hakios 仅借启动入口。
> 输入：V13 20:28:14 发送 OKAY，panic=30（相对
> V12 唯一变量），用户报告「和刚刚一样，秒没」
> （彩带后立马重启，未延时 30 秒）；回安卓
> boot_completed=1，pstore 空。

## ① bootargs 是否真传到内核（源码核查）

链路四段，逐段有据：

1. **HKUB env 带 bootargs**：env 条目含
   `bootargs=console=tty0 loglevel=8 maxcpus=1
   panic=30 earlyprintk ignore_loglevel
   printk.devkmsg=on`（hkub-env-v13.txt 实读）。
2. **hakios load 导入**：`cmd/hakios.c` take_env
   对 env 条目执行 `env import -t <addr> <size>`
   整段导入，bootargs 覆盖 U-Boot 内置空值
   （内置 env `bootargs=` 实读）。V8 照片
   `environment of 253 bytes from the image`
   与此一致。
3. **booti 写 chosen/bootargs**：booti →
   image_setup_libfdt → fdt_chosen
   （boot/fdt_support.c:331），
   board_fdt_chosen_bootargs 弱符号默认返回
   `env_get("bootargs")`，onyx/hakios 侧无
   override（src 全树 grep 无），写入
   /chosen/bootargs；initrd-start/end 同路径。
4. **内核接收**：setup_machine_fdt 读
   chosen/bootargs；config
   `CONFIG_CMDLINE="console=tty0"` +
   `CONFIG_CMDLINE_EXTEND=y`（非 FORCE），
   bootloader cmdline 追加生效。

**但 panic= 的解析时机是关键**：panic_timeout
是 core_param（kernel/panic.c:775），在
start_kernel 的 parse_args 才赋值
（init/main.c:914），而 setup_arch 在其之前
（:899）。即面包屑阶段 1–5（setup_arch 内）
期间 panic_timeout 仍是 CONFIG_PANIC_TIMEOUT=0。
panic() 语义（panic.c:403-419）：>0 延时后
emergency_restart；=0 不重启、停机；<0 立即
重启。

## ② 秒重启来源分析

V11 panic=5、V12 panic=5、V13 panic=30 全部
「彩带后秒重启」，延时从未出现。候选：

| 候选 | 评估 |
|---|---|
| panic 在 setup_arch 内（阶段 ≤5） | 此时 panic_timeout=0，panic() 应停机不重启，与秒重启矛盾；除非崩溃形态不是 panic() |
| panic 在 parse_args 后（阶段 ≥6）但 mdelay 失效 | panic 延时循环用 mdelay(PANIC_TIMER_STEP)，依赖 loops_per_jiffy 校准；校准未完成/异常时 30 s 可被压缩到近乎瞬间。不能排除 |
| 非 panic() 复位：SError/同步异常在向量未就绪时升级、EL3 固件复位、triple fault 类 | 立即复位、与 panic= 值无关，与三版同速秒重启最吻合。V9/V10（tiny 无 PSTORE、panic=0）卡屏 >120 s 不复位，说明崩溃点/形态在 V11 内核变更后不同，或 V9/V10 是 parse 后 panic 停机、V11+ 是更早/更硬的 fault |
| watchdog | V9/V10 同链路挂 120 s+ 未咬，tiny 内核 CONFIG_WATCHDOG 未开；gh-watchdog 若 ABL 已武装则 V9 也应被咬。弱 |
| init 主动 reboot | 需活到阶段 11 后且 init 执行 reboot；诊断 init 是横幅+分页循环不 exit、不 reboot。弱 |
| bootargs 未传 | 若未传 panic_timeout=0 应停机而非秒重启，且①链路完整。排除为秒重启解释 |

结论（推断）：秒重启大概率不是 panic()
延时路径，而是硬 fault/EL3 类立即复位，
或 panic 后 mdelay 校准失效。两种情形下
panic= 都救不了观测窗——必须把延时做进
面包屑本身，且不用 mdelay。

## ③ V14 设计：单变量 = 面包屑每阶段延时

相对 V13 唯一实质变量：面包屑内核重编，
每阶段画带后 busy-wait 约 2 秒，12 阶段
共约 24 秒。延时用 arch counter
（cntpct_el0/cntfrq_el0），不依赖 mdelay
校准、不依赖 panic_timeout 解析。阶段 0
在 head.S 同法延时（x9–x12 scratch，x0
不动，MMU 开仍跳过）。bootargs panic=30
保留，config/DTB/initrd/壳与 V13 全同，
标记 V13→V14，padding/偏移不变。

效果：彩带逐条出现（约 2 秒一条），可数
可拍；即使最后一条来不及拍，发送→重启
总时长也编码阶段（约 2×(最后阶段+1) 秒，
误差含 ABL/U-Boot 前置数秒）。

构建：ACK 6.6.77 树，V12 build 目录复制
增量构建 rc=0；主机缺 bc，垫片回放
HZ=250 的 timeconst.h（与 V11/V12 同法，
值不变）；补丁 `v14-breadcrumb.patch`
存产物目录，源码树三文件已还原并 cmp
验证。System.map 实查 onyx_crumb 在。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v14-crumbdelay-UNVERIFIED.img | 9,256,960 B | `c6a544198ac80bbabc5df914eb97086b7f6f6fc5d3fd8e181e3d14d5483447d7` |
| ramdisk HKUB | 7,749,632 B | `4cea3b476db2de77899385e9a8e608af83c567b621774ead48121155c70c31c3` |
| HKUB kernel（面包屑+延时） | 3,428,360 B | `14a91a8864c622e2e3b163302f00c9495f480da45160c7fade798b96dc84765b` |
| HKUB initrd（=V13） | 851,995 B | `f2856e925414409d0ee783545b1b60921bb5fd0c38dc7c0511a9b7805c8cd021` |
| HKUB dtb（=V13） | 3,773 B | `384389bf3c45783e305f5bd300343b07edde7cb9ab9e1e75422b130f103df4fa` |

路径 `artifacts/v14-crumbdelay-20261226-UNVERIFIED/`
（镜像、build-v14.py、build.log、manifest.json、
段文件、hkub-env-v14.txt、v14-breadcrumb.patch、
v14.config、Image-v14-UNVERIFIED、build/）。
静态验收 20/20；`scripts/hkub-pack.py --verify`
独立验容器全 PASS。静态验收只证组装自洽。

## 判读表（RAM-only 一次）

发送后盯屏幕：彩带约 2 秒一条逐条出现，
**数最后一条 / 拍照**，并记录发送→重启
总时长。回安卓后读 pstore。

| 最后阶段 n（带数 n+1） | 颜色 | 约总时长* | 崩溃区间 | 下一步 |
|---|---|---|---|---|
| 0（1 条） | 红 | ~2 s | primary_entry→setup_arch 早期 | 查 head.S/early_ioremap 前置 |
| 1（2 条） | 橙 | ~4 s | setup_machine_fdt | 审计 DTB 结构/compatible |
| 2（3 条） | 黄 | ~6 s | arm64_memblock_init | 审计 memory/reserved 段 |
| 3（4 条） | 绿 | ~8 s | paging_init | 查线性映射/保留区冲突 |
| 4（5 条） | 青 | ~10 s | bootmem_init | 查 memblock 释放 |
| 5（6 条） | 蓝 | ~12 s | setup_arch 尾→parse_args/mm 前 | 查 cmdline 解析/smp_prepare |
| 6（7 条） | 品红 | ~14 s | init_IRQ（GIC） | 审计 GICD/GICR/ITS 节点 |
| 7（8 条） | 白 | ~16 s | console_init | 查 console 注册 |
| 8（9 条） | 灰 | ~18 s | kernel_init 前（sched/rcu/timers） | 查 timer/PSCI |
| 9（10 条） | 暗红 | ~20 s | initcall 链（含 ramoops probe） | initcall 面包屑加密 |
| 10（11 条） | 暗绿 | ~22 s | initramfs/console_on_rootfs | 查 initrd；pstore 空=清区/收割成立 |
| 11（12 条） | 暗蓝 | ~24 s | init 执行期 | 查 init 横幅/USB |
| 无带秒重启 | — | <2 s | 与 V12/V13 矛盾（曾见多色带） | 记录不重试，核发送/哈希 |
| 12 条全出后卡住不重启 | — | >60 s | 内核活到 init 且未崩 | 长按重启；转 USB/横幅观测 |

\* 总时长为内核段估算，另加 ABL/U-Boot
前置数秒；以带数为准、时长为辅。
若带出现间隔明显不是约 2 秒（如全挤在
1 秒内），说明 cntfrq 与实际计数频率
不符，记录间隔比例再校准。

研究包攒批带本篇（镜像本体不入包）。
