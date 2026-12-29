# ONYX-LINUX SEC 生产端 HOB 移植构建（2026-12-24）

> 全自动云端批。主机侧：未碰设备、未 ADB/Fastboot、未刷写、未写
> 分区、未覆盖历史（落位前备份 `backups/2026-12-24-sec-hob-pre/`
> 14 文件 SHA256 校验 OK）。产物 UNVERIFIED、禁止刷写；静态验收
> ≠ 真机可启动，探针仍 WAIT-DEVICE。

## 1. 落位（0004+0005 草案手工 apply）

0004/0005 为锚点草案、不可机械 apply（见 SEC_ARG0_PATCH_NOTES），
本批对照真实构建树逐 hunk 手工落位，真实 diff 导出为
`patches/0007-sec-producer-hob-applied.patch`（18,323 B，SHA256
`412154cc31a9c3595ec10b24bcabdf9b87fa344a9d3652e4b7d98a4c1754b1f2`，
相对落位前树，不含既有 0006）。改动 4 文件 + 新增 2 文件：

- `ModuleEntryPoint.S`（0004）：首指令 `mov x19, x0`；跳转目标改
  经 x1、恢复 `mov x0, x19` 后 `blr x1`。A1–A6 审计 onyx 链已
  PASS（SEC_ARG0_A1A6_AUDIT.md），A4 共享范围仍未知。
- `Sec.c`（0004+0005）：`SecEntry(UINT64)→SecMain(Arg0)` 签名链；
  `#ifdef ONYX_FDT_HANDOFF` 内 GUID/静态状态/SerialPortWrite 标记
  助手；校验点在串口后、`InitializeMemory()` 前，HOB 发布在其后、
  `BuildCpuHob` 前；拒绝继续启动。
- `Sec.inf`：`[Sources]` 加 `OnyxHandoff.c/h`，`[LibraryClasses]`
  加 `MemoryMapLib`、`FdtLib`（SerialPortLib/PrintLib 本已在表）。
- `onyx.dsc`：显式 `FdtLib|MdePkg/Library/BaseFdtLib/BaseFdtLib.inf`
  + `[BuildOptions.common.EDKII.SEC]` `-DONYX_FDT_HANDOFF=1`。

守卫本体为本项目原创实现（非整文件移植 UniXNU H1/H2）：源真相
`edk2/SecOnyxHandoff/OnyxHandoff.{c,h}`（SHA256 `fec80d75…` /
`c4b25c8e…`），树内副本 CRLF 化。语义：所有权先于解引用（静态
`Kernel=0xA8000000+0x10000000`/`XBL_DT=0x81A00000+0x40000` Reserv
区，头 40 B 单区包含才读 x0）→ `FdtCheckHeader` → totalsize
40 B–16 MiB 且整树单区包含 → `fdt_check_full`（BaseFdtLib 内
libfdt 符号，FdtLib.h 未声明、自声明 extern，链接成功）→
`/chosen` initrd 范围必需（缺失拒绝，fail-closed 核心）→ 512 B
向上取整后单区包含 → FDT/initrd 不重叠。只校验不保留、不分配、
不写 FDT/initrd 内存。三处 0008 已知缺陷不带入（无 DescribeHolder
桩、无未用 magic 宏、取整注释与实现一致）。

与草案的偏离（记录）：① HOB 用整合定版 48 B 结构 + 消费者 GUID
`ff0fe7a7-c766-4676-8a80-9b120b2c0316`（0005 草案 GUID 尾字节与
64 B 结构已作废，SEC_ARG0_PIPELINE §10）；拒绝时亦发布
Status=REJECTED、FDT/initrd 字段清零、ResultCode 为负数细因
（-1 参数/-2 非所有/-3 FDT 无效/-4 initrd 缺失/-5 范围无效）。
② 上游串口初始化在 `#ifndef MDEPKG_NDEBUG` 段内，RELEASE 下
标记通路会消失，故校验点前无条件 `SerialPortInitialize()`
（DEBUG 下二次初始化，幂等性源码依据、未真机验证）。
③ M2 接受标记由 Sec.c 经 SerialPortWrite 发出（守卫内 DEBUG
在 RELEASE 被消除，首构建实测 FD 内缺失后补，日志 13→14）。

## 2. 构建与验收

命令（限 2 核，增量）：

```sh
cd research/Mu-Silicium-build
export PATH="$HOME/workspace/onyx-linux/research/venv-mu/bin:$PATH"
export CLANGPDB_AARCH64_PREFIX=aarch64-linux-gnu-
taskset -c 0,1 python3 build_uefi.py -d onyx -r RELEASE
```

- 日志 13（首构建 EXIT 0，约 22s）：Success，51 images verified；
  FD 内 M1/M3/M4/M5 在、M2 缺失（DEBUG 消除）→ 补 M2 后日志 14
  重构建 EXIT 0，Success 51 images。
- SEC 编译行含 `-DONYX_FDT_HANDOFF=1`（日志 14 实查，防静默
  失效）；FD 内五标记 M1–M5 各 1 处（grep 实查）。
- FVMAIN 不变 6,819,840/6,817,416/free 2,424（SEC 不在 FVMAIN）；
  FVMAIN_COMPACT used 1,160,408→1,168,600（+8,192），free
  1,977,128，FD 仍恰 3 MiB。Sec.efi 65,536 B。

产物 `artifacts/onyx-fd-sec-hob-UNVERIFIED/`：

| 文件 | 大小 | SHA256 |
|---|---|---|
| SILICIUM_UEFI-sec-hob-UNVERIFIED.fd | 3,145,728 | `c3c51e90ac45e29a42d655ef57da8403963a7e7bf00f1ad63d7952f526fa7e3f` |
| Mu-onyx-sec-hob-UNVERIFIED.img | 3,645,440 | `64ae5dd9e4b6534b102c2341e9fd39c931c194827670e9072d5d60fbaf931178` |
| acceptance-sec-hob.json | 2,078 | `c67a6fc23935ba7e1ef429f71170945380ef303d3cc65583edcd98ce99ef6184` |

`accept-onyx-image.py --shim-size 112 --fd … --require-dtb`：
**ACCEPT_STATIC_ONLY 14/14**。旧产物（e71ae14f…/54b14818…）未动。

## 3. 边界、回退与下一步

- 生产端+消费端静态链已闭合（SEC 发布 48 B HOB → DXE
  OnyxDtPublishDxe fail-closed 读取），但运行时行为零验证：x0
  实际值、静态保留区与 ABL 实际放置一致性、initrd 属性存在性、
  串口标记可见性、RamManager 是否踩踏 FDT/initrd 均未知。
- 回退：恢复 `backups/2026-12-24-sec-hob-pre/tree/` 四文件并删
  树内 `OnyxHandoff.c/h`，重构建即回骨架版（54b14818… 形态）；
  最快回滚为删 onyx.dsc 开关行（守卫本体仍编译、无调用点）。
- 下一步主机侧：0010 式 host 测试移植（守卫负例合成测试）、
  A4 共享范围补审计。真机侧不变：备份门禁、样本/KMI、电量/
  恢复预案、用户单独授权 RAM-only 探针，缺一 NO-GO。
