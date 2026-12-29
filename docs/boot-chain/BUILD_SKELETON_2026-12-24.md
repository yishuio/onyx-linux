# ONYX-LINUX 骨架接入构建验收（2026-12-24）

> 用户针对执行风险明确确认原话：「我确认继续在该树内运行 git diff、
> apt 重装工具、移入骨架并实际构建」。全程主机侧：未碰设备、未
> ADB/Fastboot、未刷写、未写分区、未覆盖历史（修正前补丁/DSC/FDF
> 备份于 `backups/2026-12-24-skeleton-build-pre/`）。
> 产物 UNVERIFIED、禁止刷写；静态验收 ≠ 真机可启动。

## 1. 构建树真实核对（git/pip 实跑）

- 主仓 `research/Mu-Silicium-build` HEAD `96d84def…`（`git log`），
  `git status --short`（接入前）：`M BootShim/BootShim.S`、
  `m Mu_Basecore`、`M Resources/Configs/onyx.toml`，无其他改动。
- 6 子模块 `git submodule status` 与审计一致：Binaries `8a0af9f6…`、
  Common/Mu `e9bae897…`、Common/Mu_OEM_Sample `9b946096…`、
  Mu_Basecore `e6a6ed8c…`、Silicium-ACPI `5c65aab9…`、
  openssl `67b5686b…`。除 Mu_Basecore 外 5 个子模块工作树干净。
- Mu_Basecore 脏状态 = 上游 MuPatches 4 个已应用
  （Auth-Service/Boot-Manager/Timer/Usb-Bus，10 文件）+ 本地 0001
  nasm 改名。无其他本地改动，完整性疑问关闭。
- 0001 改名逐字节证实：上游原文件与改名文件 SHA256 均为
  `4571e1ea66d3c754ecc36ee01786f3b3cad02224bc5db56469a07a0f733b8135`。
- `pip freeze`（venv-mu）31 包，与审计/dist-info 核对一致
  （pip 自身不在 freeze 内，合计 32）。
- 补丁真实 diff 导出：0002 与手工重构逐字一致；0003 修正 hunk 头
  `@@ -14,7` → `@@ -15,7`（真实 `git diff` 导出，含 index 行）；
  0001 补入哈希证实说明。修正前版本已备份。

## 2. apt 重装工具（日志 10-apt-reinstall.log，EXIT 0）

- gcc-aarch64-linux-gnu 13.3.0（Ubuntu 13.3.0-6ubuntu2~24.04.2）
- nasm 2.16.01
- mono-devel 6.8.0.105+dfsg-3.6ubuntu2
与首次构建版本一致，环境漂移关闭。

## 3. 骨架接入（patches/0006）

- `edk2/OnyxDtPublishDxe/{.c,.h,.inf}` 复制到
  `Platforms/Xiaomi/onyxPkg/Drivers/OnyxDtPublishDxe/`
  （.c/.h 与源骨架逐字节一致，.inf 仅更新头注记）。
- `onyx.dsc` [Components] 加一行；`onyx.fdf` FVMAIN 在 IortDtDxe
  后加一行 INF，stock DtPlatformDxe 保持注释（route A）。
- 接入改动独立保存为 `patches/0006-onyxdtpublishdxe-integration.patch`
  （真实 git diff 导出）。

## 4. 实际构建

命令（限 2 核，增量构建，未用 -u/-c）：

```sh
cd research/Mu-Silicium-build
export PATH="$HOME/workspace/onyx-linux/research/venv-mu/bin:$PATH"
export CLANGPDB_AARCH64_PREFIX=aarch64-linux-gnu-
taskset -c 0,1 python3 build_uefi.py -d onyx -r RELEASE
```

- 第一次（日志 `11-build-skeleton.log`，EXIT 1）：骨架 2 处编译
  错误——`AllocatePages(EfiACPIReclaimMemory, Pages)` 签名错误
  （MemoryAllocationLib 的 AllocatePages 只有 Pages 参数且为
  BootServices 页，设计稿伪代码未落到真实 API）、CopyMem const
  丢弃。修正：改用 `gBS->AllocatePages(AllocateAnyPages,
  EfiACPIReclaimMemory, …)` / `gBS->FreePages`，CopyMem 显式
  转型；源骨架与树内副本同步修正（.c SHA256
  `e79b779ca5e9d577e67eddd4122db27b2e7507c9091a91d35b53452729bd6efb`）。
- 第二次（日志 `12-build-skeleton2.log`，EXIT 0，约 22s）：
  **Success，51 images verified**（此前 50，+1 为新驱动）。
  `OnyxDtPublishDxe.efi` 11,264 B，Guid.xref 含
  `fdefac98-81d9-432d-93a6-58b114d83831 OnyxDtPublishDxe`。
- FV 余量实测（溢出风险关闭）：FVMAIN 总量自动扩容
  6,807,552 → 6,819,840 B（+12,288），used 6,806,056 →
  6,817,416（+11,360），free 1,496 → 2,424 B，未溢出；
  FVMAIN_COMPACT 3,145,728 total / 1,160,408 used（36%Full）/
  1,985,320 free。FD 仍恰 3 MiB。

## 5. 新产物与静态验收（UNVERIFIED）

`artifacts/onyx-fd-skeleton-UNVERIFIED/`：

| 文件 | 大小 | SHA256 |
|---|---|---|
| SILICIUM_UEFI-skeleton-UNVERIFIED.fd | 3,145,728 | `54b148180882e7473a0582ef089c79cc9c3fbd3c823880ddecfffc8e3eba4843` |
| Mu-onyx-skeleton-UNVERIFIED.img | 3,645,440 | `b919ad959a6539624c68972ec58b260f6a474b911fb625c542a360ad0b38dc35` |
| acceptance-skeleton.json | 2,113 | `3dd2339e6ca1f14a5df9072a6f72bcdff5977743012577b0f9f7e4a184d476d9` |

`scripts/accept-onyx-image.py` 验收 **ACCEPT_STATIC_ONLY 14/14**。
旧产物（e71ae14f…/7bed0fa4…）未动，哈希复算不变。

## 6. 边界与下一步

- SEC 生产端 HOB 尚不存在，驱动预期 fail-closed（无 HOB 不发布）；
  本构建只证明编译/链接/FV 容纳/打包静态层，不证明运行时行为。
- 批次 2 SEC Arg0/守卫（0004/0005）仍未 apply；A4 共享范围未知。
- RAM-only 探针仍 WAIT-DEVICE：备份门禁、样本/KMI、电量/恢复
  预案、用户单独授权，缺一 NO-GO。
