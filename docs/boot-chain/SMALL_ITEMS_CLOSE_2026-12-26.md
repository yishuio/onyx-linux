# 首启前小项关闭：bootargs 定版 / echo 回读 / 分页 50 行 / 768 MiB supersede（2026-12-26）

> 主机侧，未上机未刷机，产物 UNVERIFIED 禁刷，探针 NO-GO、
> 三门不变。承接伊蕾娜小项关闭清单与 bootargs/echo 方案
> （转达）：七小项中 init 精简已关、DTB 三例与 CPU_IDLE 已关
> （`KERNEL_DTB_FIX_2026-12-26.md`），本线关 bootargs、echo、
> 字体分页保守值与文档 supersede 四项。

## 1. bootargs 默认定版全串 + 断言

`scripts/hkub-pack.py`（SHA256 `bf4c52f2…df5`）默认串由
`console=tty0 loglevel=8 maxcpus=1` 改为定版全串：

```
console=tty0 loglevel=8 maxcpus=1 panic=0 earlyprintk ignore_loglevel printk.devkmsg=on
```

默认即正确，忘传 `--bootargs` 不静默偏离；`--bootargs`
覆盖留调试。自测新增三断言：默认 env bootargs 逐字等于
定版串、覆盖等于传入串、覆盖 env 无绝对地址。
`--selftest` **45/45 PASS**（原 42/42）。

## 2. board env echo 回读 + 失败 echo

`artifacts/uboot-booti-env-UNVERIFIED/hakios-onyx.env`
（SHA256 `9d2b92fe…fb9`，patch `5243d425…fb3` 同步重生成）：

- 四重非 0 判据全过、setexpr 算完三地址后、booti 前一行：
  `ONYX-BOOTI prevbl=… kernel=… initrd=…:<size> fdt=… bootargs=…`
  拍照对照布局验算。
- 失败路径（任一判据为 0，或 booti 返回）一行：
  `ONYX-FAIL kernel_off=… initrd_off=… dtb_off=… prevbl=… bootargs=…`
  区分无 env 条目（offset 全 0）与 prevbl 未填充
  （offset 非 0、prevbl=0）；随后仍 `sleep 60; reset` 回
  Android，零写入。

重构建（隔离树同工具链 aarch64 gcc 13.3，增量 make rc=0）：

| 件 | 大小 | SHA256 |
|---|---|---|
| u-boot.bin | 1,407,936 B | `561400d17604d6240d1aa238343d4e75ece93423686cfba6f101a91f28f08a29` |
| u-boot.dtb | 8,544 B | `525236f0…da4`（未变） |

strings 含 ONYX-BOOTI/ONYX-FAIL 全行；符号
`do_booti`/`do_hakios`/`do_setexpr` 在。

## 3. init 分页 80→50 行 + 重打包 + QEMU 复测

真实 fbcon 行数只能首启照片校准；80 行/页若真实行数更少
会页尾截断，改 50 行保守分页，拍照完整优先。

- `rootfs/init`：`PAGE=50`（注释同步），`sh -n` OK，
  其余诊断/分页逻辑不变。
- 重打包双打一致：`initramfs-diag.cpio.gz` 851,995 B，
  SHA256 `f2856e925414409d0ee783545b1b60921bb5fd0c38dc7c0511a9b7805c8cd021`
  （原 `74a3f3fb…f94`，851,987 B）。cpio 清单不变
  （init/busybox + 15 applet）。
- QEMU 复测（8.2.2 virt、cortex-a57、冒烟变体 Image +
  新 initramfs、105 秒 timeout rc=124 预期）：START/DONE
  齐、无 panic/Oops；诊断 123 行分 **3 页**
  （1-50/51-100/101-150 of 123），一轮
  3 页×25 秒+循环 sleep 25 秒=**约 100 秒**，窗口内跑完
  一轮并进入第二轮。日志
  `artifacts/qemu-smoke-UNVERIFIED/serial-page50.log`
  395 行 SHA256 `e32f658b…ae`。

## 4. 文档 supersede：ABL ramdisk 上限 768 MiB 实测

三份文档的「ABL ramdisk 上限未知」句已被真机只读采集
实测取代，原文保留、文末追加 supersede 注：

- `MIN_KERNEL_BUILD_2026-12-26.md`
- `INITRAMFS_DIAG_BUILD_2026-12-26.md`
- `HKUB_PACK_TOOL_2026-12-26.md`

实测值：fastboot `max-download-size:805306368` = **768 MiB**
（ABL 模式，2026-12-26 采集，见
`LIVE_PROBE_ANALYSIS_2026-12-26.md`）。容器现估
4.2–4.5 MiB，占上限约 0.6%，超限否决项关闭。该值是
download 天花板，不等同 RAM 落点可用量；落点实测与
reserved 验算仍待真机，硬缺口不变。

## 未关闭

- 硬缺口仍两项：live tree 节点值（GIC/memory/MPIDR 等）
  与 ABL ramdisk 落点（prevbl 真机填充）；门禁仍 no-go。
- fbcon 真实行数首启照片校准后可再调 PAGE。
- 全部产物 UNVERIFIED 禁刷。
