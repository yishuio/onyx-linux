# V0 诊断镜像构建记录（2026-12-26）

> 用户已批准「做 V0 诊断镜像」（主机侧构建）。
> **未上机、未执行、零真机写入、未改记忆。**
> 产物 UNVERIFIED 禁刷；执行须用户针对那一步
> 另行签字，本文不构成执行授权。三禁不变：
> 原镜像 `19615453…cf6fd` 不重试、不切 B 槽、
> 不进 fastbootd。设计依据 `V0_DIAG_PLAN_2026-12-26.md`。

## 构建

- 隔离副本构建：原构建树
  `backups/uboot-mainline-2026-12-26/build/`
  复制到 `artifacts/v0-diag-20261226-UNVERIFIED/`
  后增量构建，原树未改动；构建后副本源码树已删，
  保留 env、build.log、manifest 与产物。
- 唯一主动变量：`board/qualcomm/hakios-onyx.env`
  的 bootcmd 逐字替换为设计定版文本
  （ONYX-V0-ALIVE/STILL/RESET，10s+20s 后 reset，
  prevbl 只 echo 回读）。其余 env 行不变；
  另加 `onyx_v0_pad` 填充行使 env 文件长度与
  原版同为 2,023 B（派生填充，明列）。
- 工具链同原构建：aarch64-linux-gnu-gcc 13.3.0，
  host 工具本地解包（bison/flex/m4/dtc，
  须设 `BISON_PKGDATADIR` 与 `M4` 指向解包树）。
  `make -j2` rc=0。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| u-boot-v0.bin | 1,407,936 B（与原版同尺寸） | `5b66b87125102029e8a9cfbc8de60fe7aa08df9797a9779b2315e93c99ae2774` |
| boot-v0-diag-UNVERIFIED.img | 5,089,280 B（与原镜像同总长） | `8e09c6c270c38a268bdbd3049fb6c808dc68f12b2c815bfc5ada0d238ba97796` |
| kernel 段 gzip(u-boot)+拼接 DTB | 547,314 B（原 547,485，gzip 重压缩派生差 −171） | `e33d8fdd771113b6071c086929cae8c8820085b35037376a11f666463e8cc884` |

路径：`artifacts/v0-diag-20261226-UNVERIFIED/`
（boot 镜像、u-boot-v0.bin、hakios-onyx-v0.env、
build.log、manifest.json）。不预发电脑。

## diff 审计（对原镜像逐项）

- header v1/page 2048；除 kernel_size
  （547,485→547,314）与 id（mkbootimg SHA1
  按新 kernel 重算，原版 id 算法已复核一致）外，
  其余 header 字段、cmdline/extra/name/os_version
  全空、second/recovery_dtbo=0 均不变。
- ramdisk 段字节级不变：HKUB 4,538,368 B，
  SHA256 `f523cde3…e18f9` 与原版一致。
- 拼接 DTB 8,544 B 字节不变（`525236f0…dda4`）。
- gzip level 9/mtime 0；同参数压缩原版
  u-boot.bin 得原 gzip 长度，参数口径一致。
- strings：bootcmd 全行含三段 ONYX-V0 标记，
  bootcmd 内无 scsi/hakios/booti 字样。

## 静态验收

19/19 PASS（按 V0 形态适配：原
env-bootargs-verbatim 项换为
env-bootcmd-v0-verbatim，layout 项因 ramdisk
原样延续原 SAFE 结论）。清单与 diff 明细在
产物目录 `manifest.json`。静态验收只证组装
自洽，不证 ABL 接受。

## 边界

执行前五项 no-go 与观察表/停止条件按
`V0_DIAG_PLAN_2026-12-26.md` §4/§6；
签字时填新哈希 `8e09c6c2…7796`。
研究包攒批带本篇（镜像本体不入包，
沿既有排除口径）。
