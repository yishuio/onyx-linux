# 诊断 initramfs 构建（2026-12-26）

状态：主机侧构建+静态验收完成，UNVERIFIED 禁刷，未上机。
目标非复现 HakiOS；借其 U-Boot/HKUB 入口加载 Linux，目标 NixOS。

## 设计（伊蕾娜诊断 init 设计，转达）

- `/init` 先打 `ONYX-FIRSTBOOT-INIT-START` 横幅，挂 proc/sys/dev
  (devtmpfs) 后分段打 cmdline/uname/cpuinfo/meminfo/interrupts/
  ls dev/dmesg 关键词+dmesg tail，结尾 `ONYX-FIRSTBOOT-INIT-DONE`。
- 诊断全文存 `/tmp/diag.txt`，随后分页循环重打：每屏 80 行、
  每屏 sleep 25 秒、页码/行号定位，绝不 exit（PID 1 退出即 panic）。
- 判读：无 START=内核早期 panic；有 START 无 DONE=init 问题；
  有 DONE 加分页循环=已进用户空间。framebuffer 只有输出没输入，
  首启靠打屏拍照判读。

## 构建

- busybox：静态 aarch64 1.37.0，取自既有 pin
  `artifacts/busybox-static-pin-2026-12-24-UNVERIFIED/output/bin/busybox`，
  1,660,872 B，SHA256
  `5f44d4e681ea8c8a8c412ae26f881f5bfbcf96fa005ee02aa00c9e4870224357`
  （与该目录 SHA256SUMS 一致），ELF aarch64 statically linked。
- rootfs：`bin/busybox` + 15 个 applet 链接
  (sh/mount/cat/uname/dmesg/ls/sleep/echo/clear/mkdir/grep/head/
  tail/wc/sed，均在 applet-list.txt 内)、`init`(755)、
  proc/sys/dev/tmp 空目录。
- 打包：cpio newc、owner 0:0、mtime 固定 0、排序、
  `gzip -n -9`，可复现（重打哈希一致）。
- 产物 `artifacts/initramfs-diag-UNVERIFIED/initramfs-diag.cpio.gz`：
  851,937 B，SHA256
  `151a6db72bfc6a733142b6943e8fcf225f31300efa3e017c47b12a81a8c3a2fc`；
  解压后 cpio 1,665,536 B。

## 主机验收（实跑）

- `sh -n init` OK（主机 sh 语法检查；aarch64 busybox 未在主机执行）。
- gzip magic `1f8b`、mtime 0；cpio magic `070701` (newc)。
- cpio 清单：init 755、busybox 755、链接指向 busybox、目录齐。
- 重打包 SHA256 一致，可复现。

## 大小预算对账

- initramfs.gz 851,937 B（约 0.81 MiB）；最小 Image
  （`artifacts/min-kernel-UNVERIFIED/Image-UNVERIFIED`，并行线产物）
  3,364,872 B。kernel+initrd 合计约 4.2 MB，远低于此前容器
  10–18 MiB 估算；DTB/env 为小件。ABL ramdisk 上限仍未知，
  只能真机实测，预算按保守上限 80% 内（伊蕾娜口径，转达）。

## 未验证

- 未上机、未 QEMU 冒烟（本线只做主机静态验收）；
  busybox applet 实际行为、devtmpfs 挂载、fbcon 打屏均待实测。
- 三门/NO-GO/UNVERIFIED 禁刷不变。

> **Supersede（2026-12-26）**：本文「ABL ramdisk 上限未知」句已被真机实测取代——fastboot `max-download-size:805306368`（768 MiB，ABL 模式，2026-12-26 只读采集）。见 `SMALL_ITEMS_CLOSE_2026-12-26.md` 与 `LIVE_PROBE_ANALYSIS_2026-12-26.md`。落点可用量仍待实测，不等同上限。
