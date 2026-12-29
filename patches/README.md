# ONYX-LINUX 本地补丁独立保存（2026-12-24）

> 证据等级：A=本项目主机实测复算 / B=日志或文件纯文本核对 / C=源码依据 / D=未知或待放行。
> **导出方式说明（重要）**：本轮审计中克隆的上游构建树 `research/Mu-Silicium-build`
> 触发系统执行风险拦截，按规则未绕过——**未在该树内运行 `git diff/status/log`、
> 未运行 venv pip、未执行上游脚本**。以下 .patch 为纯文本对照
> `research/Mu-Silicium`（同 HEAD `96d84def…` 未改动副本）与构建树对应文件后
> **手工重构的 unified diff**（B 级），不是 git diff 导出。待用户在主对话以
> plain words 明确放行「在克隆树内运行 git diff」后，须逐个与真实 git diff
> 比对确认，再用于任何重新应用。补丁本身未在本轮被 apply/test。

基线：Mu-Silicium HEAD `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`（B：两树
`.git/refs/heads/main` 纯文本一致）。产物 UNVERIFIED、禁止刷写；静态验收
不等于真机可启动。

## 补丁清单

| # | 文件 | 改动 | 目的 | 风险 | 回滚 |
|---|---|---|---|---|---|
| 0001 | `0001-disable-mu-nasm-nuget-extdep.patch` | `Mu_Basecore/BaseTools/Bin/nasm_ext_dep.yaml` 重命名为 `nasm_ext_dep.yaml.disabled-local`（内容据纯文本观察未改，B；是否与上游逐字节一致 D） | nuget 源 `pkgs.dev.azure.com` 多轮超时（`07-build.log`，B）；AARCH64 构建不用 x86 nasm 载荷，系统 nasm 2.16.01 替代 | 若后续构建目标需要 mu_nasm 特定版本/路径，extdep 缺失会使 stuart update 报错或用错 nasm；掩盖了 nuget 源不可达问题 | 把文件改回 `nasm_ext_dep.yaml`，重跑 stuart update（需放行执行上游工具链） |
| 0002 | `0002-bootshim-text-offset-image-size.patch` | `BootShim/BootShim.S`：ARM64 header `text_offset: FD_BASE→0`，`image_size: FD_SIZE→FD_SIZE+112`（shim 112 B=0x70，B：acceptance-patched.json） | 上游值使 ABL `jump=load+text_offset` 跳出 RAM，onyx 必挂（C，见 BUILD_READINESS §7）；image_size 须含 shim | 112 为当前 shim 尺寸硬编码，shim 代码变动后须同步；仅修 header，未验证 ABL 实际行为、x0/FDT 传递（D，真机未测） | 还原两行 `.quad` 为 `FD_BASE`/`FD_SIZE` 后重构建；产物回到上游缺陷状态，不得上机 |
| 0003 | `0003-onyx-toml-kernel-compression-none.patch` | `Resources/Configs/onyx.toml`：`kernel_compression "gzip"→"none"` | 第三方 UniXNU-onyx 实测约束为 none（已验证-第三方，见既有报告）；gzip 镜像静态验收 REJECT（B：acceptance.json 5 项 FAIL） | 镜像体积变大（补丁版 3,645,440 B vs 上游 1,622,016 B，A 复算）；分区/RAM 载入上限未真机验证（D） | 改回 `"gzip"` 重构建；产物不得上机（已知缺陷） |

应用顺序：0001（构建环境）→ 0002+0003（打包）后重构建，静态验收须
`ACCEPT_STATIC_ONLY` 14/14（B：acceptance-patched.json 已记录，本轮未重跑脚本）。

## 非补丁的本地改动（不入 .patch，须知悉）

- venv 符号链接（B：目录列表）：`research/venv-mu/bin/{llvm-objcopy,
  aarch64-linux-gnu-nm/-objcopy/-strip}` → `/usr/lib/llvm-23/bin/llvm-*`。
  回滚=删链接；重建环境时须重做，否则 BootShim Makefile 找不到
  `llvm-objcopy`（C）。
- 构建生成物（B）：构建树内 `Build/`、`Conf/{build_rule,target,tools_def}.txt`、
  `BootShim/{BootShim.bin,BootShim.elf}`、根目录 `Mu-onyx.img`（补丁版，
  3,645,440 B）、`Mu_Basecore/BaseTools/Bin/Mu-Basetools_extdep/`（extdep 下载）。
  非源码改动，干净重建应删除后重跑（未执行，待放行）。
- 上游机制自动应用的补丁（C/B）：`build_uefi.py` 对 Mu_Basecore 应用
  `Resources/MuPatches/{Auth-Service,Boot-Manager,Timer,Usb-Bus}.patch`
  共 4 个（目录纯文本核对），属上游流程而非本地改动；其在当前构建树中
  是否处于已应用状态 D（未跑 git diff 核对）。
- 是否还有其他本地源码改动：D。无 git diff 全量核对前不能断言只有以上
  3 处；BUILD_RESULT 记录的改动与纯文本对照结果一致，但完整性待放行后
  `git status/diff`（含子模块）确认。

## 2026-12-24 追加：真实 diff 导出与 0006
用户针对执行风险确认后实跑 git：0002 与手工重构逐字一致；0003 已用真实
`git diff` 重新导出（hunk 头 @@ -15,7，修正差1行）；0001 改名经 SHA256
4571e1ea… 证实逐字节一致；本地改动完整性关闭（仅 0001-0003 + 上游
MuPatches 4 个）。新增 0006-onyxdtpublishdxe-integration.patch（骨架移入
onyxPkg + DSC/FDF 各一行，真实 diff 导出，构建 Success，见
docs/boot-chain/BUILD_SKELETON_2026-12-24.md）。修正前补丁备份
backups/2026-12-24-skeleton-build-pre/。

## 2026-12-24 追加：0007 SEC生产端HOB
0004/0005锚点草案手工落位后的真实diff导出为
0007-sec-producer-hob-applied.patch（相对落位前备份树，含新增
OnyxHandoff.c/h；守卫本体原创实现，源真相edk2/SecOnyxHandoff/）。
构建Success、验收14/14，见docs/boot-chain/BUILD_SEC_HOB_2026-12-24.md。
应用顺序：0001→0002+0003→0006→0007。
