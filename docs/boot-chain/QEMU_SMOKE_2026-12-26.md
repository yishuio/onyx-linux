# 最小内核 + 诊断 initramfs QEMU virt 冒烟（2026-12-26）

> 主机侧冒烟，未上机未刷机，产物 UNVERIFIED 禁刷，三门/探针
> NO-GO 不变。目标非复现 HakiOS；借其 U-Boot/HKUB 入口加载
> Linux，目标 NixOS。本线只验 config/init 逻辑，不证明 onyx
> 真机 GIC/PSCI/framebuffer/落点/USB/watchdog（伊蕾娜口径）。

## 前置发现：原 Image 无串口驱动

最小内核（`MIN_KERNEL_BUILD_2026-12-26.md`）配置中
`SERIAL_AMBA_PL011` 未开，唯一 console 是 `console=tty0`
（simpledrm/fbcon）。QEMU virt 的串口是 PL011
（`pl011@9000000`，自生成 DTB 实查），故原 Image 在 QEMU
串口上必然无输出；ramfb 路径亦不通：QEMU 自生成 DTB 无
simple-framebuffer 节点，且本地解包缺 `vgabios-ramfb.bin`。

处置：构建**冒烟变体**——同源码同 `min.config`，仅加
3 项：`SERIAL_AMBA_PL011=y`、`SERIAL_AMBA_PL011_CONSOLE=y`、
`SERIAL_EARLYCON=y`（olddefconfig 后与 min.config 的
`CONFIG_` diff 恰此 3 行，523 个 `=y`）。变体只用于主机
冒烟，不替代首启 Image，不进 HKUB 容器。

## 环境与产物

| 项 | 值 |
|---|---|
| QEMU | 8.2.2（Ubuntu noble `qemu-system-arm 1:8.2.2+ds-0ubuntu1.20`，deb 本地解包未装系统；deb SHA256 `b3fbe4e4…71cc`，依赖 lib 同法解包） |
| 机器 | `-machine virt -cpu cortex-a57 -smp 2 -m 512 -nic none`，DTB 为 QEMU 自生成（不用 onyx DTB） |
| 冒烟 Image | `artifacts/qemu-smoke-UNVERIFIED/Image-smoke-pl011-UNVERIFIED`，3,432,456 B，SHA256 `bda63641f3e381d543222c1fb3f7602686a403452629e91f59faa625f543213a` |
| 冒烟 config | `artifacts/qemu-smoke-UNVERIFIED/smoke.config`，SHA256 `57bbc0bb…058c` |
| 原 Image | `artifacts/min-kernel-UNVERIFIED/Image-UNVERIFIED`，SHA256 `e92d90f8…40a`（与构建文档一致，实算复核） |
| initramfs | `artifacts/initramfs-diag-UNVERIFIED/initramfs-diag.cpio.gz`，SHA256 `151a6db7…a2fc`（同上复核） |
| 串口日志 | `artifacts/qemu-smoke-UNVERIFIED/serial.log`，929 行，SHA256 `7ff3f5a8…135` |

构建：ACK kernel-common 6.6.77 本地树 out-of-tree，
aarch64-linux-gnu-gcc 13.3.0，`-j2`，rc=0；主机工具
flex/bison/bc/m4 为 Ubuntu noble deb 本地解包（bison 需
`M4` 指向解包路径）。

## 运行一：冒烟变体 + 诊断 initramfs（PASS）

命令要点：`-kernel Image-smoke -initrd initramfs-diag.cpio.gz
-append "console=ttyAMA0 earlycon=pl011,0x9000000 loglevel=8
maxcpus=1"`，串口落文件，45 秒 timeout 终止（init 设计为
分页循环不退出，rc=124 为预期）。

实测判读（serial.log 行号）：

- L2 `Linux version 6.6.77+ … #1 SMP`，内核正常启动；
  内建 cmdline `console=tty0` 与 append 串联（L91），
  bootargs 追加路径成立。
- L83 `Run /init as init process`，L89
  `ONYX-FIRSTBOOT-INIT-START`，分段诊断 cmdline/uname/
  cpuinfo/meminfo/interrupts/dev/dmesg 全部打出，
  L765 `ONYX-FIRSTBOOT-INIT-DONE`，随后分页循环
  （page 1、page 2，25 秒/页）按设计运行。
- 无 panic/Oops；arch_timer 中断计数增长（L108），
  devtmpfs 挂载成功（/dev 节点齐）。
- 结论：config 骨架（PSCI/GICv3/timer/initrd gzip/
  devtmpfs）与诊断 init 逻辑在 QEMU virt 上成立；
  busybox applet 实跑无缺失（sh/mount/cat/uname/dmesg/
  ls/sleep/echo/clear/grep/head/tail/wc/sed 均被执行）。

## 运行二：原 Image 对照（盲区量化）

原 Image 同参数（无 earlycon）跑 12 秒：串口日志
**0 字节**；monitor `info status` 为 running，
`info registers` PC 在内核虚拟地址区——内核在跑，
只是无任何可观测输出。这量化了首启盲区：simpledrm/
fbcon 若在真机失败，将无日志可判读（与最小内核文档
未关闭项一致）。

## 发现的问题（待改，非本线擅改）

1. **诊断全文 675 行过长**：`ls /dev` 占 594 行
   （devtmpfs 预置大量 pty 节点，日志中 pty 出现
   381 次）。framebuffer 80 行/页需 9 页、25 秒/页
   一轮约 225 秒，拍照判读成本高。建议 init 改
   `ls /dev | head -40` 或过滤 pty*，重打包后复测。
2. `clear` 输出 ANSI 转义，串口日志可读、fbcon 应可
   处理，真机打屏待实测。
3. cacheinfo 警告（L55）为 QEMU virt 无 cache 拓扑
   所致，与 onyx 无关。

## 盲区（本冒烟不证明）

- SM8735 真机 GICD/GICR 地址、PSCI 次核、memory/
  reserved-memory、simple-framebuffer 延续、ABL
  ramdisk 落点与上限、booti 重定位、USB gadget、
  watchdog——全部仍待真机实测，DTB 真实值 blocker
  不变。
- QEMU 用 cortex-a57 + 自生成 DTB + PL011 串口，
  与 onyx（SM8735 + 自带 Linux DTB + fbcon）无一
  相同；PASS 只排除 config/init 脚本层问题。
- 冒烟变体比原 Image 大 67,584 B，仅主机用；
  首启容器仍用原 Image（3,364,872 B）。
