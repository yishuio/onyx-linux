# U-Boot env 偏移化修正（2026-12-26）

> 主机侧隔离构建，未上机未刷机，产物 UNVERIFIED 禁刷，
> 探针 NO-GO、三门不变。修正 UBOOT_BOOTI_ENV_PATCH 的绝对地址
> 方案：容器 env 不再带绝对地址，落点无关。

## 问题

上一版容器 env 供 `onyx_*_addr` 绝对地址，打包侧须预知 ABL
ramdisk 落点（`--ramdisk-base`），落点一变镜像即失效，且落点
本身只能真机实测。改偏移后打包与落点解耦。

## 改动

1. **board env**（隔离树 `board/qualcomm/hakios-onyx.env`，
   全文与 patch 在 `artifacts/uboot-booti-env-UNVERIFIED/`，
   env SHA256 `12c120cc…d87`，patch SHA256 `566d5cfb…bf5`）：
   - 内置默认全 0/空：`linux_kernel/initrd/dtb_offset`、
     `linux_kernel/initrd/dtb_size`、`bootargs=`。
   - bootcmd：`scsi scan; hakios info; hakios load;` 后四重
     非 0 检查（kernel/initrd/dtb offset +
     `prevbl_initrd_start_addr`），全过才
     `setexpr onyx_*_addr ${prevbl_initrd_start_addr} + ${linux_*_offset}`
     算绝对地址并
     `booti ${onyx_kernel_addr} ${onyx_initrd_addr}:${linux_initrd_size} ${onyx_fdt_addr}`；
     任一为 0（无 env 条目/容器损坏/prevbl 未填充）不尝试
     booti，`sleep 60; reset` 回 Android，零写入。
   - 基址来源【源码依据】：`prevbl_initrd_start_addr` 由
     `arch/arm/lib/save_prev_bl_data.c` 在
     `CONFIG_SAVE_PREV_BL_INITRAMFS_START_ADDR=y` 时从 ABL
     FDT `/chosen` 的 initrd-start 填充，即 HKUB 容器所在
     ramdisk 起始；`hakios load` 的 `previous_boot_ramdisk()`
     读同一来源。defconfig 两开关
     （`SAVE_PREV_BL_FDT_ADDR`/`SAVE_PREV_BL_INITRAMFS_START_ADDR`）
     与 `CONFIG_CMD_SETEXPR=y` 均已开，无需改 defconfig。
2. **容器 env 带 bootargs**：bootargs 单一来源为 HKUB env
   条目，boot image cmdline 保持为空（双来源避免）。
   `hkub-pack.py` 默认 `console=tty0 loglevel=8 maxcpus=1`
   （首启单核分离变量），`--bootargs` 可覆盖，恒生成。
3. **hkub-pack.py 同源生成 + 偏移断言**
   （SHA256 `16a16475…68d`）：
   - 删除 `--ramdisk-base` 与 `onyx_*_addr` 生成；env 六个
     `linux_*_offset/size` 与条目表同源生成（不变）+ bootargs。
   - verify 新增断言：`env-no-absolute-addrs`（env 无任何
     `*_addr`）、`env-bootargs-present`、
     `env-offsets-nonzero-aligned-ordered`（四条目 offset
     非 0、4 KiB 对齐、表序递增、区间不重叠）；原
     offset/size 与条目表一致断言保留。

## 重构建与静态验收

同工具链（aarch64-linux-gnu-gcc 13.3.0）增量 `make -j2` rc=0。

| 件 | 大小 | SHA256 |
|---|---|---|
| u-boot.bin | 1,407,936 B | `e591e7261607e307a23491af78b410cdd15dc3e3854177ca7473947e07a3b88b` |
| u-boot.dtb | 8,544 B | `525236f04e205c6df173d03499ace7f8ee98d5dfda946980e283c65ce394dda4`（未变） |

- strings 含 `linux_kernel_offset=0`、`bootargs=` 与新 bootcmd
  （setexpr 三式齐）；符号 `do_booti`/`do_hakios`/`do_setexpr` 在。
- `hkub-pack.py --selftest` **42/42 PASS**（原 38/38，新增
  无绝对地址/默认 bootargs/偏移断言）；合成数据。
- `check-uboot-booti-pack.py` kernel 区零 reserved 交集不变。
- 回归 `run-static-checks.py` **117 pass / 0 fail / 17 skip**。

## 未关闭

- `prevbl_initrd_start_addr` 真机填充与 ABL ramdisk 落点/
  大小上限只能真机实测（未做）；setexpr 结果格式与 booti
  消费为源码依据，未上机。
- 自带 Linux DTB 真实值（GIC/memory/MPIDR）仍待 live tree
  只读采集；本产物 UNVERIFIED 禁刷。
