# ONYX-LINUX 构建就绪核查（Mu-Silicium 源码，主机侧 A 准备 1/3，2026-12-24）

> 范围：浅克隆 + 文本核对 + 本机工具实测。**未构建、未安装任何软件、未拉取子模块、未运行上游脚本（`build_uefi.py`/`setup_env.sh`/`DeviceBuild.py` 均只读文本）、未接触设备、未 fastboot/adb、未刷写、未登录账号。** 文中所有补齐/构建命令均标注「待执行」，不声称构建成功。
> 前置审计：[BUILD_ENV_AUDIT.md](BUILD_ENV_AUDIT.md)。证据分级：`已验证（本项目-主机）` / `已验证（第三方）` / `源码依据` / `理论兼容` / `未知`。

## 1. 浅克隆结果（已验证（本项目-主机））

| 项 | 值 |
|---|---|
| 仓库 | https://github.com/Project-Silicium/Mu-Silicium |
| 本地路径 | `~/workspace/onyx-linux/research/Mu-Silicium`（克隆前不存在，未覆盖任何历史；既有 `research/Mu-Silicium-check` 保留不动） |
| 命令（已执行） | `git clone --depth 1 https://github.com/Project-Silicium/Mu-Silicium ~/workspace/onyx-linux/research/Mu-Silicium` |
| 分支 / HEAD | `main` / `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`（`.git/refs/heads/main` 与 `.git/shallow` 平文核对；`git ls-remote` 远端 `HEAD`/`refs/heads/main` 同值，2026-12-24） |
| 克隆深度 | 1（shallow，单 commit） |
| 文件数 / 体积 | 2402 个文件；工作树+`.git` 共 295 MiB（`du -sh` 实测），其中 `.git` 65 MiB |
| 耗时 | 约 6.5 分钟（网络较慢，后续子模块拉取须预留时间） |
| 子模块状态 | 6 个子模块目录均为空（未 `--recursive`），当前**不可构建** |
| 与 check 副本一致性 | `.gitmodules`、`Resources/Configs/onyx.toml`、`build_uefi.py`、`onyx.fdf`、`BootShim/BootShim.S` 五文件 SHA-256 与 `Mu-Silicium-check` 逐一相同（同 HEAD，符合预期） |

## 2. 子模块清单（源码依据 + ls-remote 只读核对，2026-12-24）

`.gitmodules` 共 6 个。记录 commit 为父仓库 gitlink（同 HEAD 下由 check 副本 `git submodule status` 读出，`-` 前缀=未初始化）：

| # | 名称 / 路径 | URL | 记录 commit | 远端 HEAD（ls-remote） | onyx 构建必需性 |
|---|---|---|---|---|---|
| 1 | `Binaries` | https://github.com/Project-Silicium/Device-Binaries.git | `8a0af9f69b01d126f016753f8909bf2d5b4ed3b0` | 同记录值 | **编译必需**：onyxPkg 三个 `.inc` 共 187 处引用 `Binaries/onyx/...`（APRIORI 54 / DXE 58 / RAW 75），含全部高通闭源 DXE 驱动与 RawFiles |
| 2 | `Common/Mu` | https://github.com/microsoft/mu_plus.git（branch `release/202608`） | `e9bae897ea93e43cec6cc8a98d490b4b48adce48` | 同记录值 | **必需**：`DeviceBuild.py` PackagesPath 含 `Common/Mu`（MsCorePkg 等 Mu 增量包来源，`源码依据`） |
| 3 | `Common/Mu_OEM_Sample` | https://github.com/microsoft/mu_oem_sample.git（branch `release/202608`） | `9b94609629aa407ee35dd94149529e6b75818677` | 同记录值 | **构建系统强制**：PackagesPath + RequiredSubmodule；onyx 实际引用程度 `未知` |
| 4 | `Mu_Basecore` | https://github.com/microsoft/mu_basecore.git（branch `release/202608`） | `e6a6ed8c952a8562f220365c5a45259b2b105657` | `6500085b307d2ff2b3631d58a53a48e6719a3a32`（**已超前于记录值**） | **编译必需**：MdePkg/MdeModulePkg/ArmPkg/EmbeddedPkg/FatPkg/CryptoPkg 等核心包；`build_uefi.py` 还会对它 `git apply` 4 个 `Resources/MuPatches/*.patch`。**必须按记录 commit 拉取，勿跟分支头** |
| 5 | `Silicium-ACPI` | https://github.com/Project-Silicium/Silicium-ACPI.git | `5c65aab91a82952b5556adc38733096f120ac35e` | 同记录值 | **构建系统强制、编译引用已注释**：PackagesPath 含 `Silicium-ACPI`、`Silicium-ACPI/Platforms/Xiaomi`、`Silicium-ACPI/Silicon/Qualcomm` 且为 RequiredSubmodule；但 onyx 的 ACPI 表/驱动在 DSC/FDF 中全部注释（见 §3），默认构建实际不编 ACPI 内容。stuart setup 阶段仍会要求它存在 |
| 6 | `Silicon/Silicium/OpensslPkg/Library/OpensslLib/openssl` | https://github.com/openssl/openssl.git（`.gitmodules` 的 branch 字段填的是 commit `67b5686b...`） | `67b5686b4419b4cb8caa502711c41815f5279751` | `7c7d4fdd966d4b73fb65ca769f433797120854b3`（不同，正常） | **条件必需**：`SiliciumPkg.dsc.inc` 中 OpensslLib/BaseCryptLib 仅 `ENABLE_SECUREBOOT==1` 时选用，默认（不加 `-s`）走 `BaseCryptLibNull`；但同为 RequiredSubmodule，setup 阶段仍强制。首发构建建议不启用 SecureBoot |

要点（`源码依据`）：`Platforms/Xiaomi/onyxPkg/DeviceBuild.py` 的 `GetRequiredSubmodules()` 把以上 6 个**全部**声明为 `RequiredSubmodule(..., True)`，`PackagesPath` 亦包含 Mu/Mu_OEM_Sample/Mu_Basecore/Silicium-ACPI 三条 ACPI 路径。因此即便 ACPI/openssl 在默认配置下不参与编译，**也不能只拉一部分就指望上游入口跑通**；取舍只能在拉取方式（浅拉取 vs 全量）上做，不能在清单上做（除非改 DeviceBuild.py，属本地补丁，须单独记录）。

### 体积估算与取舍

- 上游 `Building.md` 称 `--recursive` 完整源码约 **5 GB**（`源码依据`，上游自述）。主仓库浅克隆实测 295 MiB，故 6 个子模块合计约 4.7 GB 量级（`理论兼容`推算，非实测）。
- 各子模块单独体积**未实测**（`未知`）：本子任务只做克隆与文本核对，未全量拉取子模块，也未用 GitHub API 查询 `size` 字段；`ls-remote` 不提供体积。按内容性质推断 Binaries（多设备闭源驱动+RawFiles）与 Mu_Basecore（完整 EDK2 树）为大头，Silicium-ACPI/openssl 次之——此排序为推断，拉取时以实测 `du` 为准回填。
- 磁盘：可用约 149 GiB（§5 实测），5 GB 无压力；瓶颈是**下载时间**（主仓库 295 MiB 已约 6.5 分钟，按此速率全量递归可能数小时量级，`理论兼容`估算）。
- 待执行拉取命令（优先浅拉取，失败再回退全量；均未执行）：

```bash
# 待执行（在 Mu-Silicium 目录内）：
git submodule update --init --depth 1 --recursive
# 若 stuart setup / MuPatches 的 git apply 因 shallow 失败，对单个子模块回退：
# git submodule update --init Mu_Basecore   # 待执行，全量
```

  shallow 子模块与 stuart `--setup/--update` 的兼容性 `未知`，须在执行阶段验证并记录；Mu_Basecore 记录 commit 不是分支头，`--depth 1` 拉取指定 gitlink 依赖服务端允许按 SHA 拉取（GitHub 一般允许，`理论兼容`）。

## 3. onyxPkg 构建入口核对（源码依据，HEAD `96d84def`）

### 3.1 `Resources/Configs/onyx.toml` 全文要点

```toml
[boot_shim]        requires_kernel_header = true
[uefi_fd]          base = 0xA7100000, size = 0x300000        # FD 3 MiB
[boot_image_kernel] kernel_compression = "gzip", append_dtb = true
[boot_image]       header_version = 4
```

无 `[status]` 段（故产物名 `Mu-onyx.img`，无 model 后缀）、无 `[payload]` 段。`append_dtb=true` 对应 `Resources/DTBs/onyx.dtb`（实测存在，473 KiB）。

### 3.2 `Platforms/Xiaomi/onyxPkg/` 文件与关键段

文件：`onyx.dsc`（78 行）、`onyx.fdf`、`onyx.dec`、`DeviceBuild.py`（204 行）、`Include/{APRIORI,DXE,RAW}.inc`（114/110/376 行）、`Library/{ConfigurationMapLib,MemoryMapLib}`。

- **DSC**：`PLATFORM_NAME=onyx`，`SUPPORTED_ARCHITECTURES=AARCH64`，`BUILD_TARGETS=RELEASE|DEBUG`，`FLASH_DEFINITION=onyxPkg/onyx.fdf`，`USE_CUSTOM_DISPLAY_DRIVER=0`；`!include BonitoPkg/BonitoPkg.dsc.inc`（→ `QcomPkg/QcomPkg.dsc.inc` → `SiliciumPkg/SiliciumPkg.dsc.inc`，Bonito 为 SM8735 平台层，`-march=armv9.2-a+crypto+rcpc`，8 核/4 簇，GICD `0x17100000`）；PCD：系统内存基址 `0x80000000`、UEFI 栈基址 `0xA760D000`/主核栈 `0x40000`（位于 FD 末端 `0xA7400000` 之上）、帧缓冲 1280×2772×32、SMBIOS 型号 "Poco F7"/"onyx"、`PcdPlatformType="LA"`；`[Components]` 仅一行且被注释：`#onyx/AcpiTables.inf`（ACPI 表不编）。
- **FDF**：`[FD.SILICIUM_UEFI]` 的 `BaseAddress=$(FD_BASE)`、`Size=$(FD_SIZE)`、`BlockSize=0x1000`、`NumBlocks=$(FD_BLOCKS)`——三变量由 `build_uefi.py` 从 toml 注入（`FD_BLOCKS=size//4096=0x300`），FDF 本身不写死地址；单区 `0x0|$(FD_SIZE)` 装 `FVMAIN_COMPACT`（含 `SiliciumPkg/Sec/Sec.inf` + GUID 压缩的 FVMAIN）。
- **DtPlatform/ACPI 均注释**：`onyx.fdf` 中 `AcpiTableDxe`、`AcpiPlatformDxe`、`RuleOverride=ACPITABLE onyx/AcpiTables.inf`、`EmbeddedPkg/Drivers/DtPlatformDxe` 及内嵌 `sm8735-xiaomi-onyx.dtb` 的 FREEFORM 文件**全部注释**；仅 `QcomPkg/Drivers/IortDtDxe` 启用（APRIORI 与 FDF 各出现一次）。即默认 FD **不内嵌 DTB、不提供 ACPI 表**，DT 只能靠 boot image 尾部 append 的 `onyx.dtb` / ABL 传入 FDT——与第一阶段报告的 DT/ACPI 未解结论一致。
- **APRIORI/DXE 排序**：`[FV.FvMain]` 依次 `!include Include/APRIORI.inc`（`APRIORI DXE { ... }` 显式派发序：DxeMain→PCD→IortDtDxe→EnvDxe→Runtime/Cpu/Gic/Timer→高通基础驱动链 Smem/DALSYS/HWIO/ChipInfo/...→存储 Sdcc/UFS→显示（`USE_CUSTOM_DISPLAY_DRIVER=0` 时 `SimpleFbDxe`，否则 Binaries 的 DisplayDxe）→USB/充电/按键→BdsDxe 等）、`!include Include/DXE.inc`（与 APRIORI 大量重叠的 INF 清单，另含 BatterySecret/Smp2p/UsbInit/SSR 等 APRIORI 没有的项，GpiDxe/GLinkDxe 在此被注释而 APRIORI 中启用）、`!include Include/RAW.inc`（75 处 `Binaries/onyx/RawFiles/*`，面板 XML 多在 `USE_CUSTOM_DISPLAY_DRIVER==1` 条件内，`SecParti.cfg` 无条件）。APRIORI 与 DXE 清单重叠是上游既有写法（CI 在用，`.github/workflows/active_devices.yml` 跑 `setup_env.sh -p apt && build_active_devices.sh -r DEBUG`），GenFds 是否去重 `未知`，不在本阶段改动。
- **DeviceBuild.py**：stuart 入口；`TOOL_CHAIN_TAG=CLANGPDB` 写死；`Scopes=('onyx','gcc_aarch64_linux','edk2-build')`（解释了对 `aarch64-linux-gnu-` 前缀的依赖）；FD 三变量经 `BLD_*_FD_BASE/SIZE/BLOCKS` 透传；`--setup/--update` 分发到 `Edk2PlatformSetup/Edk2Update`，其余走 `Edk2PlatformBuild`。

### 3.3 `build_uefi.py` 参数（文本核对，未运行）

| 参数 | 含义 | 默认 |
|---|---|---|
| `-d/--device`（必填） | 设备代号，onyx 用 `-d onyx`；按 `Platforms/*/*/onyxPkg` 查找 + 读 `Resources/Configs/onyx.toml` | — |
| `-r/--release` | `RELEASE`\|`DEBUG` | `RELEASE` |
| `-m/--model` | 机型编号 | `0`（onyx 无 status 段，不校验） |
| `-s/--enable-secureboot` | 启用 SecureBoot（连带 openssl 参与编译，见 §2） | 关 |
| `-c/--clean` | 删 `Build/onyxPkg` 后干净构建 | 关 |
| `-u/--update` | 构建前 `git pull` + `git submodule update`（**会移动 HEAD，复现构建时禁用**） | 关 |

- **无并行度参数**（无 `-n/--jobs/--threads`，全文无 concurrent/thread 字样，`源码依据`）。并行度由 stuart/EDK2 BaseTools 内部决定，入口层不可调；限并行只能靠 stuart 透传参数（待 pip 装好后查 `--help`，`未知`）或主机侧 `taskset` 绑核（`理论兼容`，未验证）。
- 流程（文本）：清旧产物 → 撤销 Mu_Basecore 4 个补丁 →（可选 `-u`）→ `make` 编 BootShim（传 `REQUIRES_KERNEL_HEADER/FD_BASE/FD_SIZE`）→ 若无 `Build/` 目录则跑 DeviceBuild `--setup` 与 `--update` → 应用 4 个补丁 → DeviceBuild 编译（传 `TARGET/ENABLE_SECUREBOOT/FD_BASE/FD_SIZE/FD_BLOCKS/DEVICE_MODEL`）→ 打包：shim+FD 拼接 → 按 toml 压缩 → append `onyx.dtb` → `Resources/Scripts/mkbootimg.py --kernel <...> --ramdisk Resources/ramdisk --header_version 4 -o Mu-onyx.img`（ramdisk 为 5 字节占位文件）。产物 FD 路径 `Build/onyxPkg/<RELEASE|DEBUG>_CLANGPDB/FV/SILICIUM_UEFI.fd`。
- 顶层 `import coloredlogs`：pip 依赖缺失时脚本启动即失败（与审计一致）。

### 3.4 `setup_env.sh` / `pip-requirements.txt` / `Building.md`

- `Building.md`：Linux 路径为 `./setup_env.sh -p apt` 后 `python3 build_uefi.py -d [DEVICE]`；克隆须 `--recursive` 约 5 GB；Python ≥3.11。
- `setup_env.sh`（**只读，未运行；不建议原样运行**）：apt 分支装 `pip git mono-devel build-essential lld uuid-dev nasm gcc-aarch64-linux-gnu python3 python3-git python3-pip gettext locales gnupg ca-certificates python3-venv git git-core clang llvm curl lld`（lld 重复出现）；`CI_BUILD=true` 时还会 `apt full-upgrade -y`；随后系统级 `python3 -m pip install -r pip-requirements.txt`，失败则加 `--break-system-packages` 重试；末尾 `export CLANGPDB_AARCH64_PREFIX=aarch64-linux-gnu-` 在子 shell 中执行、对调用方无效（须在构建 shell 内自行 export，`源码依据`）。
- `pip-requirements.txt`：`edk2-pytool-library~=0.23.18`、`edk2-pytool-extensions~=0.31.4`、`antlr4-python3-runtime==4.13.2`、`regex==2026.12.10`、`pefile~=2024.8.26`、`coloredlogs`（未 pin）。注：`regex==2026.12.10` 为未来日期版本号，与当前日期 2026-12-24 相容但属紧 pin，venv 安装时若索引无此版本将直接失败，须记录实际解析结果。

## 4. 依赖缺口逐项复核（本机实测 2026-12-24，已验证（本项目-主机））

| 项 | 审计结论 | 本次复核 | 变化 |
|---|---|---|---|
| clang / ld.lld | ✅ 23.1.8 | ✅ `/usr/local/bin/{clang,ld.lld}` → llvm-23，23.1.8（非 dpkg 包，dpkg 中无 clang/lld/llvm 记录） | 一致 |
| gcc/g++ / make / cmake / git / python3 / objcopy / curl | ✅ | ✅ gcc 13.3.0、Make 4.3、cmake 3.28.3、git 2.43.0、Python 3.12.3、GNU objcopy | 一致 |
| `llvm-objcopy` | ❌ 缺失 | ⚠️ 无版本名缺失，但 **`llvm-objcopy-23` 存在**（`/usr/lib/llvm-23/bin/llvm-objcopy`，23.1.8）。`BootShim/Makefile` 写死 `OBJCOPY=llvm-objcopy`，`build_uefi.py` 调 make 时不传 OBJCOPY → 现状下 BootShim 构建会因找不到命令失败；补一个 PATH 内的符号链接即可（待执行，见 §6） | **审计需修正：工具本体在，只缺无版本名** |
| `uuid-dev` / `uuid.h` | ❌ 缺失 | ✅ **已安装**：dpkg `uuid-dev:amd64 2.39.3-9ubuntu6.6`，`/usr/include/uuid/uuid.h` 存在；仅 `uuidgen` 命令缺失（属 uuid-runtime，非构建必需，`未知`） | **审计需修正** |
| `aarch64-linux-gnu-gcc` | ❌ | ❌ 仍缺（CLANGPDB 前缀定位 + `gcc_aarch64_linux` scope 依赖，`源码依据`） | 一致 |
| nasm / mono | ❌ | ❌ 仍缺（dpkg 无 nasm/mono-devel；仅有字体/主题等同名无关包） | 一致 |
| mkbootimg（系统）/ dtc / nix | ❌ | ❌ 仍缺；注：打包用的是仓库内 `Resources/Scripts/mkbootimg.py`，系统 mkbootimg 非必需（`源码依据`）；dtc 仅 DTB 检查需要 | 一致（mkbootimg 影响降级） |
| python3-venv / pip | 未记录 | ✅ `python3-venv 3.12.3` 已装，`python3 -m venv` 可用；pip 24.0（系统） | 新增实测 |
| gettext / python3-git | 未逐项 | ❌ 缺失（上游 apt 清单含之；python3-git 即 GitPython，stuart 可能需要，`未知`） | 新增实测 |
| pip 包 6 项 | 全缺 | ❌ 全缺：`edk2toolext/edk2toollib/antlr4/regex/pefile/coloredlogs` 及 `git`(GitPython) import 全部失败 | 一致 |
| 子模块 | 未拉取 | ❌ 仍未拉取（新克隆 6 目录为空） | 一致 |

## 5. 主机资源与风险（实测 2026-12-24）

| 项 | 值 |
|---|---|
| CPU | 4 核 |
| 内存 | 7.8 GiB 总量；复核时已用 7.4 GiB、available 仅约 416 MiB，swap 1.0 GiB 已用 577 MiB——**余量极紧张**，与审计时（available 约 334 MiB）一致 |
| 磁盘 | 150 GiB 卷，可用 149 GiB；主仓库 295 MiB，递归子模块约 5 GB + Build 产物，磁盘无风险 |

风险与建议（`理论兼容`，未实测构建）：

- 内存是首要约束：EDK2/CLANGPDB 并行编译 + LLD 链接在 available <0.5 GiB 下极易 OOM/swap 抖动。构建前应确认 available 回升（其他任务释放），首跑用 `RELEASE`（默认），并限并行——但入口无并行参数（§3.3），可选手段按优先级：①查 stuart 透传的线程数参数（待 pip 就绪后 `--help` 核对）；②`taskset -c 0-1` 绑 2 核（待执行，未验证对 BaseTools 子进程的约束效果）；③接受默认并行但全程监控 `free`/OOM 日志，失败后降级重试。
- 下载时间：子模块合计约 4.7 GB，主仓库速率下可能数小时；浅拉取（`--depth 1`）可显著减小 Mu_Basecore/openssl 等历史体积，Binaries 以二进制 blob 为主、浅拉取收益 `未知`。
- 构建产物与补丁会污染工作树（MuPatches apply/撤销、Build/、Mu-onyx.img）；复现性要求记录构建时 HEAD+子模块 commit+本地补丁清单，禁用 `-u`。

## 6. 免费补齐路径（全部待执行，未执行）

```bash
# 待执行 1：venv + pip 依赖（不污染系统 Python，不用 --break-system-packages）
python3 -m venv ~/workspace/onyx-linux/research/venv-mu
~/workspace/onyx-linux/research/venv-mu/bin/pip install -r ~/workspace/onyx-linux/research/Mu-Silicium/pip-requirements.txt
# 并记录 pip freeze 输出（coloredlogs 未 pin、regex 紧 pin，须留实际版本）

# 待执行 2：apt 缺口（上游清单子集；本机已具备项不重装；需 root/sudo，平台若拦截则记录跳过）
sudo apt install -y gcc-aarch64-linux-gnu nasm mono-devel python3-git gettext llvm
# 说明：uuid-dev/build-essential/python3-venv/clang/lld 本机已有（§4），不重复；
#       llvm 包用于提供无版本名 llvm-objcopy，或改用下面符号链接方案（二选一）。

# 待执行 3（llvm 二选一）：给已有 llvm-objcopy-23 补无版本名（放入 venv bin 并确保其在 PATH 前）
ln -s /usr/lib/llvm-23/bin/llvm-objcopy ~/workspace/onyx-linux/research/venv-mu/bin/llvm-objcopy

# 待执行 4：子模块（见 §2，优先 --depth 1）
# git -C ~/workspace/onyx-linux/research/Mu-Silicium submodule update --init --depth 1 --recursive

# 待执行 5：构建 shell 环境（setup_env.sh 的 export 对调用方无效，须手动）
export CLANGPDB_AARCH64_PREFIX=aarch64-linux-gnu-
```

构建命令（**未执行**，且须先完成 §7 打包前置修正与静态验收准备）：

```bash
# 待执行（在 Mu-Silicium 目录、venv 已激活时）：
python3 build_uefi.py -d onyx -r RELEASE
# 预期产物（源码依据）：Build/onyxPkg/RELEASE_CLANGPDB/FV/SILICIUM_UEFI.fd 与 Mu-onyx.img
# 禁用 -u（会 git pull 移动 HEAD）；首跑不加 -s（SecureBoot 关，openssl 不参与编译）
```

## 7. 打包前置警告（构建前必须处理，源码依据）

1. **gzip vs none 冲突**：`onyx.toml` 为 `kernel_compression="gzip"`，`build_uefi.py` 实际打包为 `gzip(BootShim.bin + FD) + onyx.dtb` 作 kernel、header v4。第三方 UniXNU-onyx 实测约束为 `none`（见审计/第一阶段报告，`已验证（第三方）`）。**上游默认产物不得直接上机**；打包前须把 toml 改为 `none`（本地补丁，记录 diff）或自写打包，并过 `scripts/accept-onyx-image.py` 静态验收（要求非 gzip）。
2. **BootShim text_offset/image_size 缺陷**：`BootShim/BootShim.S` 在 `REQUIRES_KERNEL_HEADER=1`（onyx 为 true）时把 ARM64 header 的 text_offset 写为 `FD_BASE=0xA7100000`、image_size 写为 `FD_SIZE=0x300000`（未含 shim 本身）。按第一阶段报告，ABL 以 `load+text_offset` 跳转将跳出 RAM，属 onyx 必挂缺陷。自建前必须打补丁：`text_offset=0`、`image_size=shim+FD`、保留运行时 x0/FDT 传递；补丁后以静态验收脚本复核（text_offset=0、image_size=shim+FD、ARM64 magic、header v4、FD 尺寸）。**本子任务未打补丁、未改上游任何文件。**
3. **FD 尺寸余量**：FD 固定 3 MiB（`0x300000`），含全部高通闭源驱动的 FV 压缩后是否塞得下 `未知`，只能构建时见分晓；若溢出，改 toml 的 size 会连带 FD_BLOCKS 与 BootShim 拷贝长度，须重新评估内存布局（栈基址 `0xA760D000` 与 FD 末端间距）。
4. **DT/ACPI 缺位**：默认 FD 不内嵌 DTB、无 ACPI 表（§3.2），Linux 侧硬件描述依赖 append 的 `onyx.dtb` 与 ABL FDT 的实际传递行为——构建成功 ≠ 能引导 Linux，此为后续阶段问题，不在本子任务解决。

## 8. 结论

源码已就绪到「可开始补依赖」状态：主仓库浅克隆完成且 HEAD 锁定 `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`，onyx 构建入口、子模块清单、参数面全部文本核对完毕。**当前仍不能构建**，最大卡点依次为：①6 个子模块未拉取（合计约 4.7 GB、下载耗时为主要不确定性，且 DeviceBuild 强制全量清单）；②pip 依赖全缺（venv 路径已备，待执行）；③`aarch64-linux-gnu-` 交叉前缀/nasm/mono 缺失 + `llvm-objcopy` 无版本名缺失（apt/符号链接路径已备，待执行）；④内存 available 仅约 0.4 GiB 且入口无并行度参数，OOM 风险高；⑤打包前必须先修 gzip→none 与 BootShim header 缺陷。审计两处修正：`uuid-dev` 实际已装、`llvm-objcopy-23` 本体存在只缺无版本名。

## 来源

- https://github.com/Project-Silicium/Mu-Silicium @ `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`（2026-12-24 浅克隆 depth=1，文本核对：`.gitmodules`、`Building.md`、`setup_env.sh`、`pip-requirements.txt`、`build_uefi.py`、`Resources/Configs/onyx.toml`、`Platforms/Xiaomi/onyxPkg/{onyx.dsc,onyx.fdf,DeviceBuild.py,Include/*.inc}`、`Silicon/Qualcomm/BonitoPkg/BonitoPkg.dsc.inc`、`Silicon/Silicium/SiliciumPkg/SiliciumPkg.dsc.inc`、`BootShim/{BootShim.S,Makefile}`、`.github/workflows/active_devices.yml`）
- 子模块远端只读核对（2026-12-24 `git ls-remote`）：Device-Binaries、Silicium-ACPI、microsoft/mu_basecore、microsoft/mu_plus、microsoft/mu_oem_sample、openssl/openssl、Mu-Silicium 本体
- 本机实测（2026-12-24）：`du`/`ls`/`sha256sum`、工具版本与 dpkg 查询、`nproc`/`free`/`df`、Python import 探针
- 前置文档：[BUILD_ENV_AUDIT.md](BUILD_ENV_AUDIT.md)、[UEFI_FEASIBILITY_PHASE1.md](UEFI_FEASIBILITY_PHASE1.md)、[RESEARCH_INDEX.md](../../RESEARCH_INDEX.md)
