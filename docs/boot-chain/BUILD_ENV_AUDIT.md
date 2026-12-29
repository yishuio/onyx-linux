# ONYX-LINUX 构建环境审计（主机侧，2026-12-24）

> 范围：只审计本云端主机工具链与 Mu-Silicium 构建依赖缺口。未安装任何软件，未接触设备，未构建，未刷写。证据：本机命令实测（`已验证（本项目-主机）`）+ 上游源码文本（`源码依据`）。

## 1. 主机资源（实测 2026-12-24）

| 项 | 值 |
|---|---|
| OS / 内核 | Ubuntu 24.04 系用户态，`Linux 7.0.0-58-generic x86_64` |
| CPU | 4 核 |
| 内存 | 7.8 GiB 总量（审计时可用约 334 MiB，余量紧张；EDK2 并行构建需限并行度） |
| 磁盘 | `~/workspace` 所在卷 150G，可用约 149G |

上游 `Building.md` 称完整源码约 5GB（`--recursive`），磁盘充足；内存是主要约束，建议构建时 `-n 2` 级别限并行（具体参数待构建脚本核对，`未知`）。

## 2. 工具链实测

| 工具 | 状态 | 版本/备注 |
|---|---|---|
| clang | ✅ `/usr/local/bin/clang` | Ubuntu clang 23.1.8 |
| lld / ld.lld | ✅ | 与 clang 同源（版本未单独记录） |
| gcc / g++ | ✅ | 13.3.0（Ubuntu 24.04） |
| make | ✅ | GNU Make 4.3 |
| cmake | ✅ | 已安装（版本未记录） |
| git | ✅ | 2.43.0 |
| python3 | ✅ | 3.12.3（上游要求 ≥3.11，满足） |
| objcopy | ✅ | GNU objcopy |
| aarch64-linux-gnu-gcc | ❌ 缺失 | `setup_env.sh` 设 `CLANGPDB_AARCH64_PREFIX=aarch64-linux-gnu-`，缺此交叉前缀可能影响 CLANGPDB 工具链定位（`源码依据`+`未知`：clang 本体可交叉编译，但 EDK2 工具链定义是否硬依赖该前缀需构建时验证） |
| nasm | ❌ 缺失 | 上游 apt 清单含 nasm（EDK2 BaseTools 可能需要） |
| mono | ❌ 缺失 | 上游 apt 清单含 mono-devel（部分 EDK2 工具） |
| uuidgen / uuid-dev | ❌ 缺失 | `/usr/include/uuid/uuid.h` 不存在 |
| llvm-objcopy | ❌ 缺失 | 有 GNU objcopy 可部分替代（`理论兼容`） |
| mkbootimg | ❌ 缺失 | 打包 boot image 需自写脚本或装 android 工具（免费公开） |
| dtc | ❌ 缺失 | DTB 编译/反编译需要 |
| nix | ❌ 缺失 | NixOS Flake 求值/构建无法在本机进行；设计稿未求值与此一致 |

Python 包（`pip-requirements.txt`，上游 Mu-Silicium HEAD `96d84defd36bc14748b9d5655cdb9aa9ac7e8035` 浅克隆文本核对）：

| 包 | 要求 | 本机 |
|---|---|---|
| edk2-pytool-library | ~=0.23.18 | ❌ 未安装（实测 import 失败） |
| edk2-pytool-extensions | ~=0.31.4 | 未逐项实测（首个失败即停），按缺失处理 |
| antlr4-python3-runtime | ==4.13.2 | 同上 |
| regex | ==2026.12.10 | 同上 |
| pefile | ~=2024.8.26 | 同上 |
| coloredlogs | 未 pin | `build_uefi.py` 直接 import，缺失将启动即失败 |

## 3. 上游构建依赖清单（源码依据）

来源：`Project-Silicium/Mu-Silicium`（https://github.com/Project-Silicium/Mu-Silicium ，HEAD `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`，2026-12-24 浅克隆文本核对）`Building.md` + `setup_env.sh` + `pip-requirements.txt` + `Resources/Configs/onyx.toml`。

- 克隆：`git clone --recursive`，约 5GB（含 Mu_Basecore、Binaries、Silicium-ACPI 等子模块；本机现有 `research/Mu-Silicium-check` 为浅克隆文本核对用，子模块目录为空，**不可直接构建**）。
- apt 依赖：`pip git mono-devel build-essential lld uuid-dev nasm gcc-aarch64-linux-gnu python3 python3-git python3-pip gettext locales gnupg ca-certificates python3-venv git-core clang llvm curl`。
- pip 依赖：见 §2 表。
- 构建命令：`python3 build_uefi.py -d onyx`（`-r DEBUG|RELEASE`，默认 RELEASE）。
- onyx 配置（`onyx.toml` 实测文本）：`requires_kernel_header=true`；`uefi_fd.base=0xA7100000`、`size=0x300000`；`kernel_compression="gzip"`、`append_dtb=true`；`boot_image.header_version=4`。
  - 注意：gzip 与 UniXNU-onyx 第三方实测的 `none` 压缩相冲突（见第一阶段报告），打包时须以第三方约束为准并静态验收，不得直接用上游默认产物上机。
- BootShim 上游现状（`BootShim/BootShim.S` 实测文本）：ARM64 header 的 text_offset 字段写 `FD_BASE`、image_size 写 `FD_SIZE`——正是第一阶段报告确认的 onyx 必挂缺陷（ABL `jump=load+text_offset` 跳出 RAM；image_size 未含 shim）。自建必须先打补丁：`text_offset=0`、`image_size=shim+FD`、保留运行时 x0/FDT。

## 4. 缺口与处置（只记录，未安装）

| 缺口 | 影响 | 免费公开处置（待执行，非收费） |
|---|---|---|
| pip 包全缺 | `build_uefi.py` 无法启动 | venv 内 `pip install -r pip-requirements.txt` |
| gcc-aarch64-linux-gnu / nasm / mono-devel / uuid-dev | BaseTools/工具链定位可能失败 | apt 安装上游清单（需 sudo，平台审批若拦截则跳过并记录） |
| 子模块未拉取 | 无 Mu_Basecore/Binaries 无法构建 | `git submodule update --init --recursive`（约 5GB，磁盘可承受） |
| mkbootimg / dtc 缺失 | 打包与 DTB 检查受限 | 自写 Python 打包/验收（已先行 `scripts/accept-onyx-image.py` 只读校验）或 apt 装 `device-tree-compiler` |
| nix 缺失 | NixOS Flake 无法求值 | 后续单独评估官方 Nix 安装（免费）；本阶段设计稿保持未求值标注 |
| 内存余量小 | 并行构建 OOM 风险 | 限并行度、RELEASE 先行 |

## 5. 结论

主机具备 clang/lld/python/git 基础，但**当前不能直接构建 onyx FD**：pip 依赖、交叉工具链组件、子模块三项缺口未补。补齐均为免费公开路径，无需收费 CI/API。补齐后仍须先打 BootShim/打包补丁并过静态验收，才谈得上 RAM-only 探针（探针另需用户单独授权）。

## 来源

- https://github.com/Project-Silicium/Mu-Silicium @ `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`（2026-12-24 浅克隆文本核对：Building.md、setup_env.sh、pip-requirements.txt、Resources/Configs/onyx.toml、BootShim/BootShim.S、build_uefi.py）
- 本机实测命令输出（2026-12-24）：工具存在性/版本、df、free、nproc、uname
- 第一阶段报告：[UEFI_FEASIBILITY_PHASE1.md](UEFI_FEASIBILITY_PHASE1.md)
