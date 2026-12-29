# 诊断 init 过滤修复 + 重打包 + QEMU 复测（2026-12-26）

状态：主机侧修复+复测完成，UNVERIFIED 禁刷，未上机。
目标非复现 HakiOS；借其 U-Boot/HKUB 入口加载 Linux，目标 NixOS。
承接 `QEMU_SMOKE_2026-12-26.md` 发现的问题 1（诊断全文 675 行、
`ls /dev` 占 594 行、9 页约 225 秒/轮）。

## 修复

`artifacts/initramfs-diag-UNVERIFIED/rootfs/init` 的 dev 段由
`ls /dev` 改为：

```sh
echo "== dev (pty* filtered, head -40) =="
ls /dev 2>/dev/null | grep -v '^pty' | head -40
echo "dev total: $(ls /dev 2>/dev/null | wc -l)"
```

过滤 devtmpfs 预置 pty* 节点并截断 40 行，另打总数一行保留
节点规模信息。其余诊断段与分页逻辑（80 行/页、25 秒/页、
绝不 exit）不变。

## 重打包（可复现验收）

- 打包法与原构建一致：`find . -print0 | LC_ALL=C sort -z |
  cpio --null -o -H newc --owner 0:0 --reproducible |
  gzip -n -9`。先以未改 rootfs 复打，SHA256 与原产物
  `151a6db7…a2fc` 逐字一致，证明打包法无漂移。
- 改后双打 SHA256 一致：
  `74a3f3fb31c814d8bfde31f59889164ab6fd971c86e70d0819ec12baf8da5f94`，
  851,987 B（原 851,937 B，+50 B）。产物已替换
  `artifacts/initramfs-diag-UNVERIFIED/initramfs-diag.cpio.gz`，
  rootfs 与产物同步。
- `sh -n init` OK；cpio 清单 init 755、busybox 755、15 个
  applet 链接、目录齐，与原清单一致（init 1,735 B）。

## QEMU 复测（分页时长）

同 `QEMU_SMOKE_2026-12-26.md` 运行一参数：QEMU 8.2.2 virt、
cortex-a57、冒烟变体 Image（PL011，仅主机用）+ 新
initramfs，`console=ttyAMA0 earlycon=pl011,0x9000000
loglevel=8 maxcpus=1`，70 秒 timeout（rc=124 为预期，
init 分页循环不退出）。日志
`artifacts/qemu-smoke-UNVERIFIED/serial-fix.log`，341 行，
SHA256 `498f425e…db7`。

实测判读：

- L89 `ONYX-FIRSTBOOT-INIT-START`，L213
  `ONYX-FIRSTBOOT-INIT-DONE`，无 panic/Oops。
- dev 段 42 行（标题+40 行+总数），`dev total: 593`，
  日志中 `^pty` 出现 0 次（原 381 次）。
- 诊断全文 **123 行**（原 675 行），分页 **2 页**
  （原 9 页）：page 1 lines 1-80、page 2 lines 81-160
  of 123，随后 `INIT-DONE (loop)`。一轮时长
  2 页×25 秒+循环 sleep 25 秒=**约 75 秒**
  （原约 225 秒），70 秒窗口内已完整跑完一轮分页。
- 结论：过滤修复成立，framebuffer 拍照判读成本降至
  2 屏/轮。

## 盲区与未关闭

- QEMU PASS 只排除 config/init 脚本层问题，不证明 onyx
  真机 GIC/PSCI/framebuffer/落点/USB/watchdog；真机
  /dev 节点构成与 devtmpfs 行为待实测（总数行可对照）。
- 三门/NO-GO/UNVERIFIED 禁刷不变。
