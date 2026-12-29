# V11 ramoops 区分版：DTB 审计 + 构建（2026-12-26）

> 主机侧分析+构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认。
> 三禁不变：原镜像/V0–V10 不重试、不切 B 槽、不进
> fastbootd；vbmeta flags=3 禁区不变。目标始终
> NixOS，hakios 仅借启动入口解包命令名。
> 输入：V9（19:44:49 发送）与 V10（19:54:02 发送）
> 均停在 `Starting kernel ...` 超 120 s，无横幅、
> 无 USB 枚举（电脑 pnputil Ports 类无设备）。
> tiny 与 all-merge 共同早期卡点嫌疑上升，
> USB 遗留时钟/电源未排除。

## ① 生成 DTB 审计（V9 3,718 B / V10 4,390 B vs live tree）

对照源：`LIVE_TREE_COLLECT_2026-12-26.md` 双采、
`collection-live.json`、原厂 `vendor_boot_a.img`
基底两棵 FDT（主机解析，ramoops/chosen/aliases/
uart 节点实读）。V10 DTB = V9 DTB + USB 节点，
其余逐字相同（主机 diff 实测仅节点增删）。

| 项 | 审计结论 |
|---|---|
| memory | 21 段 verbatim（live 22 段含零大小段已剔除并记录），合计 15.23 GiB。V9 内核落点 0xb7c00000+image_size 0x380000=0xb7f80000 在 memory@a7000000（..0xb8000000）内，距段尾 512 KiB。**V10 警告**：若 prevbl 与 V9 相同，all-merge OS 区 0xb7c00000..0xb8690000 跨 memory 空洞 0xb8000000..0xb81c0000（1.75 MiB）；ABL 对大 ramdisk 的实际落点未知，V10 卡死可能含此因，不能与 V9 等同归因 |
| reserved-memory | 5 段全在可用 memory 内、生成版统一 no-map。qdss/trust_ui/oem live 为 reusable，no-map 更强、首启安全。**ramoops 是真缺陷**：生成版只有 `ramoops_region@a3500000` reg+no-map，**无 compatible、无 console/pmsg-size**，驱动永不绑定；原厂节点为 `ramoops_region`（无 unit-address）compatible="ramoops"、reg 0xa3500000+0x400000、console-size=0x200000、pmsg-size=0x200000、**无 no-map**（两棵基底 FDT 一致，主机实读）。V11 已按原厂逐字修正 |
| framebuffer | `framebuffer@fc800000` reg 大小 0xd89000 = stride 5120×2772 精确；与 cont-splash no-map（0xfc800000+0x2b00000）重叠、且在 memory@fb800000 内。live tree 无 simple-framebuffer 节点，格式 a8r8g8b8 借用未证。simpledrm probe 失败/写错缓冲仍是「活着没显示」主嫌疑，本版不改（避免与 ramoops 变量混杂） |
| GIC | GICD 0x17100000+0x10000、GICR 0x17180000+0x200000、stride 0x40000（8 核整除）与 live verbatim。ITS 0x17140000 省略：DTB 内无 MSI 设备，不构成卡点。PDC 省略同理 |
| timer | arm,armv8-timer PPI 13/14/11/12 flags 0xff08，live verbatim |
| PSCI/CPU | psci arm,psci-1.0 method=smc（根节点，内核按 compatible 查找）；8 核 MPIDR 0x0..0x700 enable-method=psci，live verbatim。maxcpus=1 次核不拉起 |
| chosen | 生成版空，booti 回填 bootargs 与 linux,initrd-start/end。无 stdout-path、无 aliases。bootargs `earlyprintk` 无 earlycon 驱动即惰性（见下） |
| initrd/DTB 落点 | 以 V8 照片 prevbl≈0xb7bab000（末位存疑）估算：V9 RD 0xb822c000..0xb82fc01b、DTB 0xb82fd000，均在 memory@b81c0000 段内，RD−OS 余量 0x2ac000，与 kernel image 不冲突。booti 对 FDT 有 lmb 搬移（U-Boot 源码依据），最终地址未知但由 U-Boot 保证不与 OS/RD 重叠检查通过后才跳 |
| soc/ranges | 无 /soc 节点，设备挂根、根 #address/#size-cells=2/2。V10 ssusb ranges 空（恒等映射）、dwc3 SPI 133、hsphy 地址 live 实测；clocks/iommu/power-domain refs 未转录，USB 遗留状态未知不变 |
| root compatible | `xiaomi,onyx`,`qcom,sm8735`，非原厂 `qcom,tuna-mtp` 等。arm64 通用 machine 可匹配；tiny 内核 ARCH_QCOM 关、all-merge 开。未证致命，记录在案 |
| 内核入口 | 两内核 text_offset=0、flags 0xa（bit3=任意 2MiB 对齐放置）、RELOCATABLE/RANDOMIZE_BASE 均关。booti 搬移后跳入已实证（Starting kernel） |

earlycon 评估（有地址证据、仍否决）：原厂
aliases serial0 = `qcom,geni-debug-uart@a9c000`
（SPI 579，主机实读原厂 FDT），ACK 有
`OF_EARLYCON_DECLARE(qcom_geni,...)`，但两内核
`SERIAL_QCOM_GENI` 均未开，且该 UART 引脚不
外露、无串口线可接，输出无观测者。ramoops
才是可用通道。

## ② pstore/ramoops 现状与只读采集方案

- 两内核 config 均**无 PSTORE 家族**（连 not-set
  行都没有：tinyconfig 关 `MISC_FILESYSTEMS`，
  pstore 菜单被门控）。原厂 ikconfig
  `PSTORE=y/PSTORE_RAM=y/PSTORE_CONSOLE=y/
  PSTORE_PMSG=y`。
- 结论：V9/V10 内核**从未写过 ramoops 区**
  （无驱动 + DTB 无 compatible，且该区 no-map
  被分配器排除）。现在强制重启回 Android 读
  `/sys/fs/pstore`，只能拿到 Android 自己上一
  次启动的 console-ramoops 残留（若未被
  Android 消费/清零），**拿不到我们的日志**。
  仍值得只读看一眼作基线（确认 Android 侧
  pstore 通路活着、记录格式/时间戳），不删
  任何文件——删除即擦除记录。
- 只读命令清单（Android 已启动、adb 可用时，
  不执行于本任务）：
  `adb shell su -c 'ls -la /sys/fs/pstore/'`
  `adb shell su -c 'cat /sys/fs/pstore/console-ramoops-0'`
  （文件名以 ls 实际为准；dmesg-ramoops-* 若有
  一并 cat。不要 rm、不要 mount -o remount。）
- V11 上机后收割顺序：卡屏满判读时长 →
  长按电源强制重启回 Android → **第一时间**
  跑上面两条并保存输出（Android 可能消费/
  轮换记录，见 RAMOOPS_2026-12-24 时序纪律）。

## ③ V11 设计：panic=5 + ramoops 落盘

相对 V9 的可观测性组合（壳不变：header v1/
page2048、gzip U-Boot+原厂 DTB 拼接、bootcmd
逻辑/时长编码不变，标记 V9→V11）：

1. 内核：tiny Image 重编，min.config +
   `MISC_FILESYSTEMS/PSTORE/PSTORE_CONSOLE/
   PSTORE_PMSG/PSTORE_RAM=y`（514→524 =y，
   fragment `pstore.fragment`）。同 ACK 6.6.77
   树 out-of-tree 构建 rc=0；主机缺 bc，
   HZ=250 未变，用垫片回放 min 构建的
   timeconst.h（值逐字相同，记录在案）。
   pstore console 带 CON_PRINTBUFFER
   （源码依据 fs/pstore/platform.c），ramoops
   probe 后回放此前全部 printk——早期日志
   不丢，前提是活到 device initcall。
2. DTB：仅 ramoops 节点按原厂逐字修正
   （compatible/console-size/pmsg-size、去
   no-map、节点名去 unit-address），其余与
   V9 DTB 节点级 diff 为零（主机实测）。
   分区布局与原厂一致，Android 驱动才能
   按同偏移读回 console 区。
3. bootargs：仅 `panic=0`→`panic=5`。
4. initrd 与 V9 逐字节相同；padding 公式
   不变，initrd offset=0x691000（新
   image_size 0x390000）。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v11-ramoops-UNVERIFIED.img | 9,256,960 B | `801dbe94d886486d43a3fd76e7253f61a50d6a293922ba3bce2a2d794451d285` |
| ramdisk HKUB | 7,749,632 B | `6d69d9fb25b2e59b0754036f8285268951a35e034498ec02f1971f7567b33353` |
| HKUB kernel（tiny+pstore） | 3,428,360 B | `be23c616720d68adec2a0d4c910832e4bd3efaa95bed5db89177a4b68e65bada` |
| HKUB initrd（=V9） | 851,995 B | `f2856e925414409d0ee783545b1b60921bb5fd0c38dc7c0511a9b7805c8cd021` |
| HKUB dtb（ramoops 修正） | 3,773 B | `384389bf3c45783e305f5bd300343b07edde7cb9ab9e1e75422b130f103df4fa` |

路径 `artifacts/v11-ramoops-20261226-UNVERIFIED/`
（镜像、build-v11.py、build.log、manifest.json、
段文件、firstboot-v11.dts/dtb、pstore.fragment、
v11.config、build/ 内核构建树）。静态验收
20/20（19 项口径 + kernel-config-pstore-family
一项）；`scripts/hkub-pack.py --verify` 独立验
容器全 PASS；vmlinux 符号实查 pstore/ramoops
initcall 在。静态验收只证组装自洽。

## ④ 上机判读表（RAM-only 一次）

发送后计时，屏幕与重启时刻是第一信号；
回 Android 后 pstore 是第二信号。

| 现象 | 判读 |
|---|---|
| Starting kernel 后约 5–20 s 自动重启 | **panic 实证**（panic=5 生效）；回 Android 立即读 pstore，console-ramoops 末尾即 panic 原因 |
| 卡屏 >120 s，强制重启后 pstore 日志到 init 横幅/分页循环 | **活着没显示**实证；转修 simplefb/fbcon 或直接上 USB/rootfs 通道 |
| 卡屏 >120 s，pstore 日志停在某 initcall/probe 中途 | **hang 点定位**到该驱动/阶段，下一版单变量处理它 |
| 卡屏 >120 s，pstore 无我们的记录（只有 Android 旧记录或空） | 死在 ramoops probe（device initcall）之前，或 ABL/Android 清了该区；下一步查更早期（入口/DTB 解析/memblock/GIC） |
| 屏幕出横幅/滚动 | fbcon 通了（与 V9 差异只在 pstore/ramoops/panic，须谨慎归因） |
| 红标记约 40–115 s | LOAD/BOOTI 新现象，记录不重试 |

研究包攒批带本篇（镜像本体不入包）。
