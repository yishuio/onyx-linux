# ONYX-LINUX Mu-Silicium 主机侧构建尝试日志（2026-12-24）

> 状态：**未完成构建；无 FD、无 boot image、无可刷写产物。** 本日志不声称真机验证，未接触设备，未执行 fastboot/adb，未刷写，未登录账号，未覆盖历史报告。任何未来产物仍须标注 UNVERIFIED、禁止刷写，并经静态验收与用户单独授权后才可谈 RAM-only 探针。

## 1. 环境（实测）

- 主机：4 核；内存 7.8 GiB，尝试开始时可用约 221 MiB、Swap 可用约 631 MiB（并行任务占用下余量紧张）；`~/workspace` 卷可用约 149G。
- 已有：`clang` 23.1.8（`/usr/local/bin/clang`）、`ld.lld`、`gcc`、Python 3.12.3、`git`。
- 缺失（与 `BUILD_ENV_AUDIT.md` 一致，本次未补装系统包）：`aarch64-linux-gnu-gcc`、`nasm`、`mono`、`uuidgen`/uuid-dev、`dtc`、`mkbootimg`、`nix`；pip 包（edk2-pytool 等）未装入 venv。
- 前置阅读：已读 `BUILD_ENV_AUDIT.md` 与 `UEFI_FEASIBILITY_PHASE1.md` 打包约束（上游 onyx.toml `kernel_compression="gzip"` 与第三方 `none` 证据冲突；BootShim `text_offset=FD_BASE` 缺陷；上游默认产物预期被 `scripts/accept-onyx-image.py` 静态验收 REJECT）。

## 2. 步骤与成败

| 步骤 | 结果 | 证据/备注 |
|---|---|---|
| 浅克隆 Mu-Silicium 到 `research/Mu-Silicium-build`（`git clone --depth 1`，独立目录，未动并行任务的 `research/Mu-Silicium`、`research/UniXNU-onyx`、`research/Mu-Silicium-patchcheck`） | ✅ 完成（约 304 s） | HEAD `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`（`96d84de Add support for SM7225 and Motorola Moto G 5G (kiev) and fixed gta4l (#2216)`）；目录体积约 295M；日志 `artifacts/build-logs/01-clone.log` |
| 子模块浅拉（Binaries、Common/Mu、Common/Mu_OEM_Sample、Mu_Basecore、Silicium-ACPI、openssl） | ⛔ 未执行 | 见 §3 安全拦截；每个子模块的拉取成败与体积因此**无数据**，不得推测 |
| venv + `pip install -r pip-requirements.txt` | ⛔ 未执行 | 同上；pip 依赖缺口保持审计结论 |
| 系统级 apt / 用户空间交叉前缀替代 | ⛔ 未执行 | 未尝试 sudo/apt，未建 `aarch64-linux-gnu-` 软链 |
| 编译 onyx（`build_uefi.py -d onyx`，RELEASE，限并行 -j2 或等价） | ⛔ 未执行 | 无构建日志、无 FD、无 boot image |
| 静态验收 `scripts/accept-onyx-image.py` | ⛔ 未执行 | 无镜像可验收；无验收 JSON；预期 REJECT 仅为背景约束，非本次实测结论 |

克隆文本核对到的子模块清单（`.gitmodules`，仅记录，未拉取）：`Binaries`（Project-Silicium/Device-Binaries）、`Common/Mu`（microsoft/mu_plus，branch release/202608）、`Common/Mu_OEM_Sample`（microsoft/mu_oem_sample，release/202608）、`Mu_Basecore`（microsoft/mu_basecore，release/202608）、`Silicium-ACPI`（Project-Silicium/Silicium-ACPI）、`Silicon/Silicium/OpensslPkg/Library/OpensslLib/openssl`（openssl/openssl）。

`pip-requirements.txt` 文本（仅记录，未安装）：`edk2-pytool-library~=0.23.18`、`edk2-pytool-extensions~=0.31.4`、`antlr4-python3-runtime==4.13.2`、`regex==2026.12.10`、`pefile~=2024.8.26`、`coloredlogs`。

## 3. 确切卡点：执行风险安全拦截

浅克隆完成后，系统对克隆内容发出执行风险安全通知：该未受信内容在普通处理中可能运行代码；在用户明确批准前，不得运行、构建、安装、导入、加载其内容，不得在其内运行 git/包管理器命令，不得把其文件复制进 PATH/配置等。

因此本次尝试在克隆后**主动停止**，未绕过拦截。构建本身（运行上游 `build_uefi.py`、拉子模块、按其 requirements 装包）正是被拦截的动作，属于继续推进的必要步骤，需要用户用 plain words 明确批准是否放行后才能恢复；本日志不自行评估该上游代码的安全性，也不作例外。

## 4. 产物与验收

- FD 产物：**无**。`artifacts/` 下无本次 FD/boot image，未产生含 UNVERIFIED 的镜像文件，无 SHA256 可记录。
- 验收 JSON：**无**（无镜像可验收）。
- 保留文件：克隆目录 `research/Mu-Silicium-build/`（约 295M，HEAD 如上）、克隆日志 `artifacts/build-logs/01-clone.log`、本日志。

## 5. 下一步补齐路径（均待用户批准放行后）

1. 用户明确批准处理该克隆内容后，恢复原计划：子模块 `--depth 1` 逐个浅拉并记录成败/体积（巨大/失败记录卡点换路径）；venv 内装 pip 依赖（免费公开 PyPI）；系统缺口（gcc-aarch64-linux-gnu、nasm、mono、uuid-dev 等）优先用户空间替代、apt 需 sudo/审批则记录不强行。
2. 限并行（-j2 或更低，鉴于可用内存仅约 200 MiB 量级，必要时 -j1）后台构建 RELEASE，全程日志入 `artifacts/build-logs/`，防 OOM。
3. 成功则 FD 复制到 `artifacts/`（文件名含 UNVERIFIED 与 commit 短哈希 `96d84de`），记录大小/SHA256；有 boot image 则跑 `accept-onyx-image.py` 保存 JSON（预期 REJECT 如实记录）；只有 FD 则记录尺寸/哈希并说明无打包镜像。
4. 打包约束不变：`text_offset=0`、`image_size=shim+FD`、压缩 `none`（第三方证据）等须在打包补丁阶段落实；静态验收通过也不等于可上机，RAM-only 探针仍需用户单独授权。
