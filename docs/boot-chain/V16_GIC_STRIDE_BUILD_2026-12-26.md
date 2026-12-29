# V16 GIC stride 编码修复版：审计 + 构建（2026-12-26）

> 主机侧分析+构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认。
> 三禁不变：原镜像/V0–V15 不重试、不切 B 槽、
> 不进 fastbootd；vbmeta flags=3 禁区不变。
> 目标始终 NixOS，hakios 仅借启动入口。
> 输入：V15 20:42:40 发送 OKAY，用户报告底部子带
> 最后是黄色（淡黄 sub3，early_irq_init 后），
> sub4 淡青未出，即崩在 init_IRQ/irqchip_init 区间。

## ① GIC 节点审计（逐属性，证据分级）

生成 DTB 实读（V15 HKUB dtb 3,773 B，FDT 解析）与
live tree（LIVE_TREE_COLLECT_2026-12-26，本机实测）/
原厂基底样本（CPU_PSCI_GIC_AUDIT_KS_2026-12-24）对照：

| 属性 | 生成 DTB | live/原厂 | 评估 |
|---|---|---|---|
| compatible | `arm,gic-v3` | 同 | 一致 |
| interrupt-controller / #interrupt-cells | 有 / `<3>` | 同 | 一致 |
| reg | GICD 0x17100000/0x10000 + GICR 0x17180000/0x200000（2/2 cells） | 同地址同大小（样本 /soc 1/1 cells，物理值同） | 一致 |
| **redistributor-stride** | **`<0x40000>`，len=4 一 cell** | **`<0 0x40000>` uint64，len=8**（binding 亦 uint64） | **坐实缺陷，见下** |
| #redistributor-regions | 缺 | `<1>` | 源码依据无害：读不到默认 1（irq-gic-v3.c gic_of_init） |
| interrupts（VGIC maintenance PPI 9） | 缺 | `<1 9 4>` | 无 GICC/GICH/GICV 区时不消费；弱 |
| ITS 子节点 msi-controller@17140000 | 省略（无 #address-cells/#size-cells/ranges） | reg 0x17140000/0x20000，#msi-cells=<1> | 源码依据排除：its_init 无子节点 warn 后 -ENXIO，调用方忽略（V15 已核） |
| msi-parent/ranges | 缺 | — | 无 MSI 消费者，弱 |
| CPU reg/MPIDR | 0x0..0x700 步进 0x100，enable-method psci | live verbatim 同 | 一致；affinity 匹配走 GICR_TYPER[63:32] |
| timer PPI | 13/14/11/12 flags 0xff08 | live verbatim 同 | 一致；probe 不在本区间 |
| psci | arm,psci-1.0/smc | 同 | 一致 |

### 坐实缺陷：stride 一 cell 编码

源码链（ACK 6.6.77 实读）：

1. `gic_of_init` 用 `of_property_read_u64(node,
   "redistributor-stride", &redist_stride)` 读取，
   失败则 `redist_stride = 0`。
2. `of_property_read_u64_index` 要求属性长度
   ≥8 字节（of_find_property_value_of_size），
   4 字节值返回 -EOVERFLOW。
3. 故 V9–V15 实际运行 stride=0，
   `gic_iterate_rdists` 步进退化为
   `SZ_64K*2`（128 KiB，VLPIS 时再 +128 KiB），
   而真实 redistributor 间距 256 KiB。
4. `gic_update_rdist_properties`（gic_init_bases
   内、gic_dist_init 前）遍历全部 redistributor
   且回调恒返回 1 继续走：stride=0 且无 VLPIS 时
   第二步落在 rdist0 的 SGI_base 页，把 SGI 寄存器
   当 GICR_TYPER 读，LAST 位随机，步进可走出
   2 MiB GICR 区 → MMIO 异常/SError 硬复位，
   与 sub3 后秒重启形态吻合。

保留不确定性：若本机 GICR_TYPER.VLPIS 置位，
128+128=256 KiB 步进恰好正确，则此缺陷不解释
崩溃、崩点在 irqchip_init 更深处（GICD_CTLR、
ICC 系统寄存器 SRE/EL 前提、GICR_WAKER 唤醒）。
编码本身与 binding/live 不符是坐实的，
修复是单变量且必做，故选修复而非先细分。

根源：`scripts/dtb-gen.py` 生成 stride 时写一 cell。
本版只修产物 DTB；dtb-gen.py 源头修复待攒批
（避免与上机变量混杂时改共享工具）。

## ② V16 设计：单变量 = stride 拓宽 uint64

相对 V15 唯一实质变量：HKUB dtb 内
redistributor-stride 由 len=4 `<0x40000>`
拓宽为 len=8 `<0 0x40000>`（FDT 二进制补丁：
插入 4 字节、修正 totalsize/off_dt_strings/
size_dt_struct，dtb 3,773→3,777 B）。
内核（V15 子面包屑 Image 逐字节同）、initrd、
bootargs panic=30、壳全同，标记 V15→V16。
保留子带是为了直接验证 sub4 淡青/白带是否出现。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v16-gic-stride-UNVERIFIED.img | 9,256,960 B | `d14c237ac33001f7675204c2c6c6eee1e2614bb3837cd37c2d4ec29607251c23` |
| ramdisk HKUB | 7,749,632 B | `07f5b7c275c9c1faf27febb1278aa8010cf03e7e437679e3e368e5d1cc743afc` |
| HKUB kernel（=V15） | 3,428,360 B | `3e093d2314e80df99781508c417c94a3b34172ba2ff94732320d9bea035b2e4b` |
| HKUB initrd（=V15） | 851,995 B | `f2856e925414409d0ee783545b1b60921bb5fd0c38dc7c0511a9b7805c8cd021` |
| HKUB dtb（stride 拓宽） | 3,777 B | `dd6312cbdd0ef8579daeaf51548ddd7886e827373ee35e5c46e064689530cf31` |

路径 `artifacts/v16-gic-stride-20261226-UNVERIFIED/`
（镜像、build-v16.py、build.log、manifest.json、
段文件、hkub-env-v16.txt、firstboot-v16.dtb）。
静态验收 20/20；`scripts/hkub-pack.py --verify`
独立验容器全 PASS；FDT 复解析 stride len=8
值 0x40000。静态验收只证组装自洽。

## 判读表（RAM-only 一次）

主带约 2 秒一条到品红，底部子带约 2 秒一条。
**看最后一条子带/主带颜色**，记总时长。

| 最后可见 | 判读 | 下一步 |
|---|---|---|
| sub4 淡青 + 白带及后续主带 | stride 缺陷即崩因，irqchip_init 已过 | 按主带阶段继续（console/initcall/init 横幅） |
| 仍停 sub3 淡黄 | stride 非崩因（或 VLPIS 步进本就对），崩在 irqchip_init 更深处 | V17 细分 gic_init_bases：TYPER 读/quirks/dist_init/cpu_init(ICC/WAKER) 子带 |
| sub4 淡青无白带 | init_IRQ 尾 prio masking | 查 PMR/DAIF |
| 形态与 V15 不同（更早停/横幅） | 记录不重试 | 按实际阶段判读 |

研究包攒批带本篇（镜像本体不入包）。
