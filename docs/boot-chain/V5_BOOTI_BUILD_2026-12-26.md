# V5-booti 构建记录（2026-12-26）

> 主机侧构建，零真机操作、零写入设备。产物 UNVERIFIED 禁刷；
> 用户已批准备好后 RAM-only 上机一次，由主会话协调执行，
> 本文不构成刷写授权。三禁不变：原镜像/V0–V4 不重试、
> 不切 B 槽、不进 fastbootd。
> 前置实测：V4（text_offset→0）19:04 上机，屏幕右上角出现
> U-Boot logo、无 ONYX-V0-ALIVE 等标记文字，随后重启进系统
> （`V4_OBSERVATION_2026-12-26.md`）。判读：U-Boot 已真机运行
> 并初始化显示，echo 文字大概率没走显示控制台（只有 logo）。
> 本版守单变量，**不顺手改控制台配置**。

## 单变量

相对 V4 唯一变量：U-Boot bootcmd 三段标记诊断序列 →
原 booti 启动序列。实现方式不是重编译，而是把 kernel 段前
1,407,936 B 的 U-Boot 换回原 booti 构建产物
`backups/uboot-mainline-2026-12-26/build/out/u-boot.bin`
（SHA256 `561400d1…8a29`，即首启原镜像内含的那版），
再重打 V4 的 text_offset=0 修复（5 字节）。这样除 bootcmd
外无构建时间戳等派生差。

bootcmd 原文出处三重核对一致：board env 文件
`artifacts/uboot-booti-env-UNVERIFIED/hakios-onyx.env`
（与构建树 `board/qualcomm/hakios-onyx.env` 逐字节相同，
SHA256 `9d2b92fe…fb9`）、同目录 patch 的 `+` 行、原
u-boot.bin 内嵌 env blob 中的整行字符串。设计依据
`UBOOT_ENV_OFFSET_FIX_2026-12-26.md`（偏移化版，supersede
绝对地址版 `UBOOT_BOOTI_ENV_PATCH_2026-12-26.md`）。
注：该文档记的 env/patch 哈希（`12c120cc…d87` /
`566d5cfb…bf5`）与现存文件哈希对不上，属文档留档偏差；
bootcmd 整行内容与文档描述（四重非 0 检查、setexpr 三式、
ONYX-BOOTI/ONYX-FAIL、sleep 60 reset）逐项吻合，以现存
文件+二进制字符串为准。

bootcmd 全文（逐字）：

```
bootcmd=echo "ONYX: scanning the storage (UFS, as ABL left it)..."; scsi scan; hakios info; hakios load; if test ${linux_kernel_offset} != 0; then if test ${linux_initrd_offset} != 0; then if test ${linux_dtb_offset} != 0; then if test ${prevbl_initrd_start_addr} != 0; then setexpr onyx_kernel_addr ${prevbl_initrd_start_addr} + ${linux_kernel_offset}; setexpr onyx_initrd_addr ${prevbl_initrd_start_addr} + ${linux_initrd_offset}; setexpr onyx_fdt_addr ${prevbl_initrd_start_addr} + ${linux_dtb_offset}; echo "ONYX-BOOTI prevbl=${prevbl_initrd_start_addr} kernel=${onyx_kernel_addr} initrd=${onyx_initrd_addr}:${linux_initrd_size} fdt=${onyx_fdt_addr} bootargs=${bootargs}"; booti ${onyx_kernel_addr} ${onyx_initrd_addr}:${linux_initrd_size} ${onyx_fdt_addr}; fi; fi; fi; fi; echo "ONYX-FAIL kernel_off=${linux_kernel_offset} initrd_off=${linux_initrd_offset} dtb_off=${linux_dtb_offset} prevbl=${prevbl_initrd_start_addr} bootargs=${bootargs}"; echo "ONYX: nothing started; Android in 60 s"; sleep 60; reset
```

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v5-booti-UNVERIFIED.img | 6,922,240 B（与 V4 同长） | `a4de197984ac9698be11432db30c120d6ea5c10ae91e246ffbb71573123c1281` |
| u-boot-v5-booti.bin | 1,407,936 B | `f20a7a1edcf3d342b2c5c55238e1c42308267d0c3257e583ee9a924019ba2951` |
| 原 booti u-boot.bin（换入前） | 1,407,936 B | `561400d17604d6240d1aa238343d4e75ece93423686cfba6f101a91f28f08a29` |
| ramdisk HKUB（不变） | 4,538,368 B | `f523cde381bec220bf63caccbb59fc60d90a65f1917045f7deb536ec398e18f9` |

路径：`artifacts/v5-booti-20261226-UNVERIFIED/`
（镜像、u-boot-v5-booti.bin、build-v5.py、build.log、
manifest.json）。

## diff 审计（对 V4 逐字节）

- 全镜像仅 **970 字节**不同，全部落在 U-Boot 编译后 env
  blob 区（镜像偏移 1,113,489–1,122,288，即 U-Boot 内
  1,109,393–1,118,192）：bootcmd 行替换 + `onyx_v0_pad`
  填充行消失的派生差。env 其余行（bootdelay/stdout/stderr/
  linux_* 默认 0/bootargs 空）两版相同。
- header（首 4,096 B）与 V4 逐字节相同：header v4、
  page 4096、kernel_size 2,374,198、ramdisk_size 4,538,368、
  os_version=0、cmdline 空、signature_size 4096 零段，
  均未顺手改。
- U-Boot ARM64 头实测：magic `ARM\x64`、text_offset=0、
  image_size 0x2afc78、flags 0xa，与 V4 一致。
- 拼接原厂 vendor_boot DTB 段（966,262 B）、ramdisk HKUB、
  signature 段与 V4 逐字节相同。
- strings：bootcmd 整行 verbatim 在，`ONYX-V0-ALIVE` /
  `onyx_v0_pad` 已不在。

## 静态验收

19/19 PASS（沿 V4 清单口径，env 项换为
env-bootcmd-booti-verbatim，diff 项为
diff-confined-to-uboot-env-region；明细在产物目录
`manifest.json`）。另独立复核：从 V5 抽 ramdisk 跑
`scripts/hkub-pack.py --verify` 全 PASS，四条目
kernel/initrd/dtb/env，CRC 与 env 偏移同源断言过；
env 带 bootargs `console=tty0 loglevel=8 maxcpus=1
panic=0 earlyprintk ignore_loglevel printk.devkmsg=on`，
偏移 kernel 0x1000 / initrd 0x381000 / dtb 0x452000。
HKUB 内 Linux kernel Image 头实测 text_offset=0、
image_size 0x380000（恰等于 initrd 偏移差，BSS 尾与
initrd 头相接不重叠）、flags 0xa；initrd 内含诊断
init（`ONYX-FIRSTBOOT-INIT-START` 横幅、分页循环不
exit）；dtb 3,718 B totalsize 自洽。
静态验收只证组装自洽，不证 ABL/U-Boot/booti 真机接受。

## 上机判据（不依赖文字标记）

V4 已证 echo 文字不上屏，故 **ONYX-BOOTI/ONYX-FAIL
看不到不算失败**。以三件事判读：logo 后是否出现内核
日志/initramfs 横幅、停留时长、最终落点。

- **成功向**：logo 后出现内核日志或
  `ONYX-FIRSTBOOT-INIT-START` 横幅/诊断分页，并停住
  不自动回系统（诊断 init 绝不 exit、panic=0）——
  booti+prevbl+HKUB 链成立，转内核/initramfs 阶段；
  恢复靠手动重启，由主会话协调。
- **FAIL 兜底向**：logo 停留约 60 s 后重启进系统——
  四重检查任一为 0 或 booti 返回，走 sleep 60 reset；
  说明 prevbl 未填充或 HKUB env 未导入，下一步查
  prevbl 回读，不重试本镜像。
- **快速回落向**：logo 后远小于 60 s 就黑屏/重启回
  系统或 FB——scsi scan/hakios load/booti 中途崩溃
  或被 ABL 兜底，与 FAIL 兜底区分记录时序。
- **停住无文字向**：logo/黑屏停留数分钟不回落、无
  横幅——内核可能已跑但 console=tty0 无输出，或
  booti 后挂死；记录停留时长与最终手动恢复方式，
  不凭无文字判死。
- 记录项：发送时刻与 fastboot 返回原文、logo 出现
  时刻、文字/横幅有无、停留总时长、最终落点
  （系统/FB/停住手动恢复）。

## 风险与未关闭

- `prevbl_initrd_start_addr` 真机填充未证（源码依据级）；
  为 0 则走 FAIL 兜底，安全回 Android。
- `scsi scan` 以 ABL 留下状态接管 UFS，未真机验证；
  只读扫描设计，无写分区命令在 bootcmd 内。
- booti 重定位/落点与 reserved-memory 重叠未真机验证；
  HKUB 内 dtb 是 3,718 B 自带小 DTB（非原厂拼接段，
  后者是给 ABL/U-Boot 的），其真实值完整性仍是
  live-tree 采集口径，未在本版改动。
- 内核 console=tty0 是否上屏未知（V4 已示 U-Boot
  vidconsole 文字不上屏）；无文字时靠时长/落点判读，
  可能需要下一版单变量加控制台/串口回读手段。
- 全部 UNVERIFIED 禁刷；RAM-only 一次，失败即停、
  不重试同哈希（`a4de1979…c1281`）。

研究包攒批带本篇（镜像本体不入包，沿既有排除口径）。
