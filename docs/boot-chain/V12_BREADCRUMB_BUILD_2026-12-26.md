# V12 面包屑区分版：V11 三分分析 + 构建（2026-12-26）

> 主机侧分析+构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认。
> 三禁不变：原镜像/V0–V11 不重试、不切 B 槽、不进
> fastbootd；vbmeta flags=3 禁区不变。目标始终
> NixOS，hakios 仅借启动入口解包命令名。
> 输入：V11 20:08:07 发送 OKAY，用户报告「闪了一下
> 直接重启」（40 秒内报告，精确时长未知）；回安卓
> boot_completed=1；`adb su ls /sys/fs/pstore` 为空。

## ① V11 三分分析

### 先定性：大概率 panic，且 panic 点很早

- V9/V10（panic=0）停在 `Starting kernel` 超 120 s
  不重启；V11 相对 V9 只改 panic=0→5、内核
  +PSTORE、ramoops 节点原厂修正，结果变成快速
  自动重启。panic() 源码（kernel/panic.c:403-419）：
  panic_timeout>0 时延时后 emergency_restart()。
  「闪一下直接重启」与早期 panic + 5 s 延时吻合。
- 非 panic 重启三候选均弱：
  - watchdog：V9/V10 同链路挂 120 s+ 未被咬，
    V11 无新增 watchdog 配置（tiny 内核
    CONFIG_WATCHDOG 未开），咬合时机突变无解释。
  - U-Boot 兜底 reset：只在 LOAD-FAIL 分支
    sleep 40–115 后执行；V9–V11 均已 booti
    跳内核（Starting kernel 实证），不在该路径。
  - ABL 兜底：booti 后 ABL 已交出控制，无已知
    定时回收机制；且 V9/V10 未回收。
- 结论（推断，非实证）：内核早期 panic，V9/V10
  的「卡屏」即 panic=0 下的 panic 停机画面，
  不是活着没显示（该假设降级但未完全排除：
  V11 的 PSTORE 重编本身也可能引入新 panic 点，
  概率低，见下）。

### pstore 为空的三种解释

ramoops 时机（ACK 6.6.77 源码实查，纠正 V11
文档「device initcall」口径）：

- 驱动注册：`postcore_initcall(ramoops_init)`
  （fs/pstore/ram.c:966-975）。
- DT 设备创建：`arch_initcall_sync(
  of_platform_default_populate_init)`
  （drivers/of/platform.c:630），其中
  reserved_mem_matches 含 compatible="ramoops"
  （:540）专门为 /reserved-memory 子节点建
  platform device，随即 probe。
- probe 成功后 pstore_register 注册 console，
  带 CON_PRINTBUFFER（fs/pstore/platform.c:422），
  console_init_seq 以 syslog_seq 为起点回放
  此前全部 printk（kernel/printk/printk.c:3414）。
  即：**只要活到 arch_initcall_sync 且 probe
  成功，早期日志必然落入 console 区**，panic
  后安卓应能读到 console-ramoops-0。
- 分区布局：console-size=0x200000、
  pmsg-size=0x200000、record-size 缺省 0，
  dump_mem_sz=0，console prz 在区首、pmsg 在
  +0x200000，与原厂一致。

三种解释及权重：

1. **panic 在 arch_initcall_sync 之前**（最可能）。
   即死在 head.S/setup_arch/mm/sched/IRQ/console
   初始化等早期阶段，ramoops 从未 probe，
   console 区无我们的记录。V9/V10 同点 panic
   与此一致。子情形：panic 就在 ramoops probe
   本身（memremap 0xa3500000 失败类），同样
   无记录，V12 阶段带可区分（见判读表）。
2. **记录写了但被清/被收割**（不能排除）。
   pstore 文件内核侧只经 unlink 删除
   （fs/pstore/inode.c pstore_unlink），读不删；
   为空意味着：ABL 在重启路径清 0xa3500000 区，
   或安卓启动期有服务收割 pstore 到 /data 后
   删除原件（HyperOS 行为未知），或安卓内核
   probe 时判定 prz 头无效而丢弃。注意本次
   pstore 连安卓自身旧记录也没有，与「启动期
   收割清空」或「ABL 清区」相容，但也与
   「从未有过有效记录」相容，分不开。
   ABL 每启动清 ramoops 会使原厂崩溃日志
   机制整体失效，一般 unlikely，但小米
   实现未知，不下定论。
3. **非 panic 重启**（弱，见上）。

### 候选评估（选最有信息量一件）

| 候选 | 信息量评估 |
|---|---|
| framebuffer 修正（去 cont-splash no-map 重叠 + stdout-path） | simpledrm/fbcon 在 device initcall 才 probe；若 panic 在 arch_initcall 前，屏幕依旧无输出，零信息。且改 DTB 引入新变量。否决为本版 |
| bootargs initcall_debug + loglevel | 无输出通道（tty0 无 fb 绑定、串口不外露、pstore 未 probe 前无记录），日志无处可读。否决 |
| DTB 精简（去 framebuffer/保留区） | 猜测式改动，无证据指向具体节点；改了仍无观测。否决 |
| **早期面包屑（选定）** | 内核在 12 个阶段点直接往 cont-splash framebuffer 物理区画彩色横带，屏幕即观测者，不依赖 pstore 存活/收割/ABL 行为；同时往 ramoops 区尾写 magic+阶段号作第二通道。一次上机定位 panic 区间到阶段级 |

安卓侧原始读保留内存（/dev/mem）评估：原厂
内核 DEVMEM/STRICT_DEVMEM 配置未核实，安卓
通常禁用或严格限制 /dev/mem，su 也不保证可读
任意物理地址；不作为主通道，仅列只读核查命令。

## ② V12 设计：单变量 = 内核面包屑补丁

相对 V11 唯一实质变量：内核补丁
（`v12-breadcrumb.patch`，3 文件）。config
（tiny+PSTORE 524 =y）、DTB（ramoops 原厂
修正版）、initrd、bootargs（panic=5）、壳
（header v1/page2048、gzip U-Boot+原厂 DTB
拼接、bootcmd 逻辑/时长编码）全部与 V11
相同，标记 V11→V12。padding 不变
（image_size 同为 0x390000，initrd offset
0x691000）。

补丁内容：

- `arch/arm64/kernel/head.S` primary_entry 入口：
  MMU 关闭时（查 SCTLR_EL1.M，MMU 开则跳过，
  避免误映射 fault）往 fb 0xfc800000 画
  阶段 0 红带（160 行），并写 ramoops 尾
  magic。只用 x9–x11 scratch，x0 FDT 指针
  不动。
- `arch/arm64/kernel/setup.c` 新增 onyx_crumb()：
  early_ioremap 分块（32 行/块，避 256 KiB
  fixmap 上限）画带 + ramoops 尾
  （0xa3500000+0x3ff000，pmsg 区尾，不碰
  prz 头）写 magic 0x4f4e5958 + 阶段号。
- `init/main.c` 在 mm_core_init/init_IRQ/
  console_init/kernel_init 入口/do_basic_setup
  后/console_on_rootfs 后调用阶段 6–11。

阶段带：阶段 n 画行 [n*220, n*220+160)，
全宽 1280，stride 5120，a8r8g8b8。

| 阶段 | 颜色 | 位置 |
|---|---|---|
| 0 | 红 | primary_entry（head.S，MMU 关） |
| 1 | 橙 | setup_arch：early_ioremap_init 后 |
| 2 | 黄 | setup_machine_fdt 后（DTB 解析过） |
| 3 | 绿 | arm64_memblock_init 后 |
| 4 | 青 | paging_init 后（页表/线性映射过） |
| 5 | 蓝 | bootmem_init 后 |
| 6 | 品红 | mm_core_init 后 |
| 7 | 白 | init_IRQ 后（GIC 初始化过） |
| 8 | 灰 | console_init 后 |
| 9 | 暗红 | kernel_init 入口（initcall 前） |
| 10 | 暗绿 | do_basic_setup 后（全部 initcall 过，含 ramoops probe） |
| 11 | 暗蓝 | console_on_rootfs 后（initramfs 已展开） |

构建：同 ACK 6.6.77 树、V11 build 目录复制
增量构建，rc=0；主机缺 bc，HZ=250 未变，
垫片回放 V11 timeconst.h（值逐字相同，
与 V11 同法）。补丁应用后已还原源码树
三文件并 cmp 验证与原件一致。System.map
实查 onyx_crumb 符号在。

已知风险/歧义（明示）：

- fb 物理地址/stride/格式借用未证：若 DPU
  实际扫描的不是 0xfc800000，横带不可见，
  与「死在阶段 0 前」外观相同；但 booti 已
  跳内核实证（V9 照片），阶段 0 带缺失更
  可能指向 fb 地址问题而非未入内核。此时
  ramoops 尾 magic + pstore + 重启时长为
  剩余信号。
- 阶段 0 在 MMU 开时跳过：若 booti 以 MMU
  开交接（与 U-Boot booti 常规不符），红带
  缺失但后续带应出现，可区分。
- 写 cont-splash 区为 RAM-only 诊断，重启
  后 ABL 重绘 splash，不落盘；不写分区。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v12-breadcrumb-UNVERIFIED.img | 9,256,960 B | `a98136cb95522f20576ba13f7f1317a2c8165e9988233ad23e5e4bf3c4889ece` |
| ramdisk HKUB | 7,749,632 B | `ed812e5219c8d3cb5086b6f3c0f35c130223bef4caf60ae2edc1a2f2f2d20119` |
| HKUB kernel（tiny+pstore+面包屑） | 3,428,360 B | `60f91e9b65911d7d0d51559346051ce360a4081cffc8b2a6828df3c132ec3ecb` |
| HKUB initrd（=V11） | 851,995 B | `f2856e925414409d0ee783545b1b60921bb5fd0c38dc7c0511a9b7805c8cd021` |
| HKUB dtb（=V11） | 3,773 B | `384389bf3c45783e305f5bd300343b07edde7cb9ab9e1e75422b130f103df4fa` |

路径 `artifacts/v12-breadcrumb-20261226-UNVERIFIED/`
（镜像、build-v12.py、build.log、manifest.json、
段文件、v12-breadcrumb.patch、v12.config、
build/ 内核构建树）。静态验收 20/20
（19 项口径 + kernel-breadcrumb-symbol 一项）；
`scripts/hkub-pack.py --verify` 独立验容器
全 PASS。静态验收只证组装自洽。

## ③ 上机判读表（RAM-only 一次）

发送后**盯屏幕拍照**（横带在重启前一闪而过，
能拍到几条是几条；颜色顺序自上而下即阶段
0→11）。回安卓后第一时间读 pstore。

| 现象 | 判读 |
|---|---|
| 无任何横带，快速重启 | fb 地址/扫描问题或 MMU 开交接跳过阶段 0 且死在阶段 1 前；看 pstore 与时长再分 |
| 横带到阶段 n（n<9）后重启 | panic 区间 = 阶段 n 之后、n+1 之前，定位到具体子系统（DTB/memblock/paging/mm/IRQ/console） |
| 到阶段 9、不到 10 | 死在 initcall 链（含 ramoops probe 本身）；pstore 应仍为空，与解释 1 子情形吻合 |
| 到阶段 10/11 后重启 | initcall 全过、ramoops 已 probe；pstore 应有 console 记录——若仍为空，解释 2（清区/收割）成立，转查安卓侧收割 |
| 横带全出 + 横幅/滚动 | 内核活到 init，V11 快速重启另有原因，重新归因 |
| 卡屏不重启 >120 s | 与 V11 行为不同，面包屑补丁改变了时序/路径，记录不重试 |

## ④ 安卓侧只读采集清单（不执行于本任务）

回安卓后第一时间跑（不删任何文件）：

```
adb shell su -c 'ls -la /sys/fs/pstore/'
adb shell su -c 'cat /sys/fs/pstore/console-ramoops-0'
adb shell su -c 'dmesg | grep -iE "pstore|ramoops"'
adb shell su -c 'ls -la /data/misc/pstore/ 2>/dev/null; ls /data/tombstones/ 2>/dev/null | head'
adb shell 'getprop ro.boot.bootreason; getprop sys.boot.reason'
```

目的：确认 pstore 后端注册、是否有收割目录、
上次重启原因记录。/dev/mem 原始读保留区
仅在确认 DEVMEM 可用且用户批准后另行评估，
本清单不含。

研究包攒批带本篇（镜像本体不入包）。
