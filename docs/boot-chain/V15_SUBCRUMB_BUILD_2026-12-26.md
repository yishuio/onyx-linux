# V15 子面包屑细分版：品红→白区间审计 + 构建（2026-12-26）

> 主机侧分析+构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认。
> 三禁不变：原镜像/V0–V14 不重试、不切 B 槽、
> 不进 fastbootd；vbmeta flags=3 禁区不变。
> 目标始终 NixOS，hakios 仅借启动入口。
> 输入：V14 20:34:46 发送 OKAY，用户报告
> 「在粉色（应该，有点偏紫）那里重启的」。

## ① 阶段/颜色映射定版（补丁实查）

`v14-breadcrumb.patch` 实际埋点（源码依据）：

| 阶段 | 颜色 | 埋点位置 |
|---|---|---|
| 6 | 品红 0xffff00ff | init/main.c：`mm_core_init()` 后 |
| 7 | 白 0xffffffff | init/main.c：`init_IRQ()` 后 |

**更正**：V14 文档判读表把阶段 6 标为
「init_IRQ（GIC）」、阶段 7 标为
「console_init」，与补丁实际埋点错位一格；
V12 文档表（阶段 6=mm_core_init 后、
阶段 7=init_IRQ 后）正确。V14 文档原文保留，
以本篇为准。

**崩溃区间定版**：品红带已画（mm_core_init
已完成）→ 白带未画（init_IRQ 未完成）之间。
区间内 start_kernel 顺序（ACK 6.6.77
init/main.c 实读）：

```
poking_init → ftrace_init → early_trace_init
→ sched_init → radix/maple_tree_init
→ housekeeping_init → workqueue_init_early
→ rcu_init → trace_init → context_tracking_init
→ early_irq_init → init_IRQ
    (init_irq_stacks → init_irq_scs → irqchip_init)
```

注：品红带画完后有约 2 秒延时才进入区间，
重启发生在延时后（用户观察为品红处重启，
与此一致）。

## ② 区间审计（证据分级）

DTB 实读（HKUB dtb 3,773 B，主机解析）：
GIC 节点 compatible=arm,gic-v3，
reg=GICD 0x17100000/0x10000 +
GICR 0x17180000/0x200000，
redistributor-stride=0x40000（=8 个
redistributor，与 8 核自洽）；
timer interrupts PPI 13/14/11/12
flags 0xff08；psci arm,psci-1.0/smc。
均为 live tree verbatim（V11 审计结论）。

| 候选 | 评估 |
|---|---|
| GICv3 初始化（irqchip_init→gic_of_init→gic_init_bases：读 GICD_TYPER、populate redistributor、gic_dist_init、gic_cpu_init 写 ICC 系统寄存器） | **最可疑（推断）**：区间内唯一直接摸硬件 MMIO/系统寄存器的步骤；ABL 交接时 GIC 安全状态、ICC 陷入 EL3、redistributor 唤醒（GICR_WAKER）任一异常都可硬复位，与秒重启形态吻合。DTB 数值本身无坐实错误 |
| ITS 省略但 CONFIG_ARM_GIC_V3_ITS=y | 源码依据排除：gic_dist_supports_lpis 时调 its_init，无 ITS 子节点则 pr_warn 后 return -ENXIO，调用方忽略返回值，不崩 |
| sched_init / rcu_init | 纯软件初始化，maxcpus=1 下单核路径；崩溃通常 panic 而非硬复位。弱 |
| ftrace/early_trace（CONFIG_FTRACE 未开） | 基本空转。弱 |
| timer PPI | 本区间只 early_irq_init 建 desc，timer 驱动 probe 在 initcall（阶段 9 后），不在区间。排除 |
| mm_core_init 本身 | 品红带在其后已画出，排除 |

结论：无坐实缺陷可修，**选细分定位**而非
猜测修复。GIC 是首要嫌疑，但须先证崩点
在 irqchip_init 内还是更早。

## ③ V15 设计：单变量 = 5 个子阶段带

相对 V14 唯一实质变量：品红→白区间内加
5 个子面包屑（`onyx_subcrumb`），画在屏幕
底部小带 rows [2400+idx*64, +52)，
每条画后约 2 秒 arch-counter 延时，
ramoops 尾 stamp=100+idx。
config/DTB/initrd/bootargs(panic=30)/壳
与 V14 全同，标记 V14→V15。

| 子带 | 颜色 | 位置（完成后画） |
|---|---|---|
| sub0 | 春绿 0xff00ff80 | early_trace_init 后 |
| sub1 | 紫 0xff8000ff | sched_init 后 |
| sub2 | 天蓝 0xff0080ff | rcu_init 后 |
| sub3 | 淡黄 0xffffff80 | early_irq_init 后（init_IRQ 前） |
| sub4 | 淡青 0xff80ffff | irqchip_init 后（init_IRQ 内） |

构建：ACK 6.6.77 树，V14 build 目录复制
增量构建 rc=0（bc 用 ~/workspace/tools/
bc-local）；补丁 `v15-breadcrumb.patch`
（V14 面包屑+子面包屑合集）存产物目录，
源码树四文件已还原、git status 干净。
System.map 实查 onyx_crumb/onyx_subcrumb 在。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v15-subcrumb-UNVERIFIED.img | 9,256,960 B | `2702ac16e901928f72a292295f3fa90cbc4606fd2ded4211feef3a78b725a45e` |
| ramdisk HKUB | 7,749,632 B | `e4a1c1145c137354a9ccc61916f226250e73254e4c228792308b76f4fd7d296e` |
| HKUB kernel（子面包屑） | 3,428,360 B | `3e093d2314e80df99781508c417c94a3b34172ba2ff94732320d9bea035b2e4b` |
| HKUB initrd（=V14） | 851,995 B | `f2856e925414409d0ee783545b1b60921bb5fd0c38dc7c0511a9b7805c8cd021` |
| HKUB dtb（=V14） | 3,773 B | `384389bf3c45783e305f5bd300343b07edde7cb9ab9e1e75422b130f103df4fa` |

路径 `artifacts/v15-subcrumb-20261226-UNVERIFIED/`
（镜像、build-v15.py、build.log、manifest.json、
段文件、hkub-env-v15.txt、v15-breadcrumb.patch、
v15.config、Image-v15-UNVERIFIED、build/）。
静态验收 20/20；`scripts/hkub-pack.py --verify`
独立验容器全 PASS。静态验收只证组装自洽。

## 判读表（RAM-only 一次）

主带约 2 秒一条到品红（约 14 秒），随后
底部子带约 2 秒一条。**看最后一条子带
颜色/拍照**，记发送→重启总时长。

| 最后可见 | 崩溃区间 | 下一步 |
|---|---|---|
| 品红，无子带 | poking/ftrace/early_trace | 查 ftrace 配置/early_trace |
| sub0 春绿 | sched_init | 查调度/topology/maxcpus |
| sub1 紫 | radix/maple/housekeeping/workqueue/rcu 前段 | rcu 前后二分 |
| sub2 天蓝 | trace/context_tracking/early_irq | 查 early_irq desc |
| sub3 淡黄 | init_IRQ 内 irqchip_init（GIC） | GIC 专项：dist/rdist/cpu 三分或查 ABL GIC 状态 |
| sub4 淡青，无白带 | init_IRQ 尾（prio masking 检查） | 查 PMR/DAIF |
| 白带出现 | 崩点已越过 init_IRQ（与 V14 矛盾，记录） | 按 V14 表后续阶段判读 |

研究包攒批带本篇（镜像本体不入包）。
