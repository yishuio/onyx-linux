# ONYX-LINUX 构建审计（2026-12-24，主机侧非破坏性）

> 范围：只读审计已完成的 Mu-Silicium onyx FD 构建。**未碰设备、未 ADB/Fastboot、
> 未刷写/分区、未覆盖历史报告。** 产物 UNVERIFIED、禁止刷写；静态验收
> ≠ 真机可启动。
> 证据等级：A=本项目主机实测复算（本轮命令）/ B=日志或文件纯文本核对 /
> C=源码依据 / D=未知或待放行。
> 前置：[RESEARCH_INDEX.md](../../RESEARCH_INDEX.md)、
> [BUILD_RESULT_2026-12-24.md](BUILD_RESULT_2026-12-24.md)、
> [BUILD_READINESS.md](BUILD_READINESS.md)、[BUILD_ENV_AUDIT.md](BUILD_ENV_AUDIT.md)。

## 0. 执行风险拦截与审计方法（必读）

本轮对克隆的上游构建树 `research/Mu-Silicium-build` 的工具结果触发系统
执行风险拦截。按规则**未绕过**：未在克隆树内运行 `git submodule status/
git diff/git log`、未运行 venv `pip list`、未执行/重跑上游构建脚本与验收
脚本、未 apply 补丁。替代证据：`.gitmodules`/`.git/modules/*/HEAD`/
`.git/refs/heads/main` 纯文本读取、构建日志文本、venv `*.dist-info`
目录列表、与未改动副本 `research/Mu-Silicium` 的纯文本对照、产物
`sha256sum/stat` 复算、系统工具 `--version`。
**待用户 plain-words 放行后补做**：克隆树内 git status/diff（含子模块
脏状态与 MuPatches 应用状态）、venv pip list/freeze、干净重建复现性验证。

## 1. 源码 HEAD 与子模块

主仓库（B）：构建树与 pristine 副本 `.git/HEAD` 均为 `ref: refs/heads/main`，
`refs/heads/main` 均为 `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`，与
BUILD_RESULT/BUILD_READINESS 记录一致。远端是否已超前：本轮未联网核对（D）。

6 个一级子模块（B：`.gitmodules` 纯文本 + `.git/modules/<path>/HEAD`
纯文本 + `artifacts/build-logs/04-submodules.log` 的 checked out 记录，
三方一致）：

| 路径 | URL（.gitmodules） | branch 字段 | HEAD commit |
|---|---|---|---|
| `Binaries` | github.com/Project-Silicium/Device-Binaries.git | — | `8a0af9f69b01d126f016753f8909bf2d5b4ed3b0` |
| `Common/Mu` | github.com/microsoft/mu_plus.git | `release/202608` | `e9bae897ea93e43cec6cc8a98d490b4b48adce48` |
| `Common/Mu_OEM_Sample` | github.com/microsoft/mu_oem_sample.git | `release/202608` | `9b94609629aa407ee35dd94149529e6b75818677` |
| `Mu_Basecore` | github.com/microsoft/mu_basecore.git | `release/202608` | `e6a6ed8c952a8562f220365c5a45259b2b105657` |
| `Silicium-ACPI` | github.com/Project-Silicium/Silicium-ACPI.git | — | `5c65aab91a82952b5556adc38733096f120ac35e` |
| `Silicon/Silicium/OpensslPkg/Library/OpensslLib/openssl` | github.com/openssl/openssl.git | `67b5686b…`（commit 填入 branch 字段） | `67b5686b4419b4cb8caa502711c41815f5279751` |

与 BUILD_READINESS §2 记录的 gitlink 逐一相同（B）。注意 Mu_Basecore
记录 commit 非分支头，复现必须按 commit 拉取、禁用 `build_uefi.py -u`（C）。
嵌套子模块（Mu_Basecore 内 brotli/oniguruma/libfdt/mipisyst/libspdm/
cmocka/googletest/subhook 及 openssl/libspdm 下多层，B：
`04-submodules.log` 共数十条 checked out 记录）未逐一复核 HEAD（D，
清单以该日志为准）。子模块工作树脏状态：D（待 git 放行）。

## 2. 依赖版本

### 2.1 系统工具（构建时 vs 本轮复核）

| 工具 | 构建时（B：日志） | 本轮复核（A：`--version`/dpkg/which） | 备注 |
|---|---|---|---|
| clang | 23.1.8（日志用 `/usr/lib/llvm-23/bin/*`） | Ubuntu clang 23.1.8 `/usr/local/bin/clang` | 一致 |
| ld.lld | 23.1.8 系（lld-link 同源） | Ubuntu LLD 23.1.8 | 一致 |
| llvm-objcopy | venv 符号链接→llvm-23 | 系统 PATH 无；venv 链接仍在（B） | 重建须带 venv bin 于 PATH 前 |
| gcc（host） | 13.3.0 | gcc 13.3.0-6ubuntu2~24.04.1 | 一致 |
| gcc-aarch64-linux-gnu | apt 装 4:13.2.0-7ubuntu1（gcc-13-aarch64 13.3.0-6ubuntu2~24.04.2cross1，`06-apt.log`） | **当前缺失**（command not found，dpkg 无记录） | ⚠️ 环境已漂移，见 §5 |
| nasm | apt 装 2.16.01-1build1；`07-build.log` 注 system nasm 2.16.01 | **当前缺失** | ⚠️ 同上 |
| mono/mono-devel | apt 装 6.8.0.105+dfsg-3.6ubuntu2 | **当前缺失** | ⚠️ 同上 |
| python3 | 3.12.3（stuart 日志 sys.version_info） | Python 3.12.3 | 一致 |
| uuid-dev | — | dpkg 2.39.3-9ubuntu6.6 | 与 READINESS 修正一致 |

### 2.2 venv pip 包（B：`05-pip.log` Successfully installed + 本轮
`site-packages/*.dist-info` 目录列表，两者一致；未运行 pip list）

直接依赖（`pip-requirements.txt` 纯文本 + 实际解析）：
`edk2-pytool-library~=0.23.18→0.23.18`、`edk2-pytool-extensions~=0.31.4→0.31.7`、
`antlr4-python3-runtime==4.13.2`、`regex==2026.12.10`、`pefile~=2024.8.26→2024.8.26`、
`coloredlogs（未 pin）→15.0.1`；另装 `GitPython 3.2.1`（不在 requirements 内，
B：日志首行 Collecting GitPython）。
传递依赖实装（B）：cffi 2.1.1、chardet 5.2.0、cloudpickle 3.1.3、
cryptography 51.0.1、et-xmlfile 2.0.0、gitdb 4.0.12、humanfriendly 10.1、
joblib 1.6.0、markdown-it-py 4.4.0、mdurl 0.1.2、openpyxl 3.1.5、
pyasn1 0.6.5、pyasn1-modules 0.4.2、pycparser 3.12、Pygments 2.21.1、
pygount 3.2.0、PyYAML 6.0.5、rich 15.0.0、semantic-version 2.10.0、
setuptools 84.2.1、smmap 5.0.3、SQLAlchemy 2.1.10、typing-extensions 4.16.0、
XlsxWriter 3.3.7；venv 内 pip 26.3.1（dist-info，B）。
venv 配置（B：pyvenv.cfg）：`include-system-site-packages=false`，
Python 3.12.3。stuart 日志（08/09）逐包版本打印与上表一致（B）。

## 3. 构建命令（B：日志还原，本轮未重跑）

```bash
# 子模块（04-submodules.log）：浅拉取，EXIT 0（BUILD_RESULT 记录）
git submodule update --init --depth 1 --recursive   # 命令原文未在日志中，D

# venv 依赖（05-pip.log 路径为证）
<venv>/pip install GitPython -r research/Mu-Silicium-build/pip-requirements.txt

# apt 缺口（06-apt.log）：gcc-aarch64-linux-gnu nasm mono-devel 等

# 构建（07 失败→本地补丁 0001→08 成功→补丁 0002/0003→09 成功）
# 入口为 build_uefi.py -d onyx -r RELEASE（taskset 2 核，BUILD_RESULT 记录；
#   精确 shell 原文不在日志中，D），其内部实际执行（08/09 日志首行与 Cmd 行）：
clang --target=aarch64-linux-gnu -c BootShim.S -o BootShim.elf \
  -DREQUIRES_KERNEL_HEADER=1 -DFD_BASE=0xa7100000 -DFD_SIZE=0x300000
llvm-objcopy -O binary BootShim.elf BootShim.bin
stuart TARGET=RELEASE ENABLE_SECUREBOOT=0 FD_BASE=0xa7100000 \
  FD_SIZE=0x300000 FD_BLOCKS=0x300 DEVICE_MODEL=0
```

结果（B）：07 因 mu_nasm nuget（`pkgs.dev.azure.com`）拉取失败 ERROR；
08 成功 73s、Return Code 0、FVMAIN 99%Full（6,806,056/6,807,552 B，
余 1,496 B）、FVMAIN_COMPACT 36%Full（1,157,608/3,145,728 B）；
09 补丁版成功 23s（增量），FD 哈希不变。SecureBoot 关（openssl 不参与
编译，C）；DEBUG 变体未构建（D）。

## 4. 产物 SHA256 复核（A：本轮 `sha256sum`+`stat` 实测）

| 产物 | 大小 | SHA256（本轮复算） | 与记录比对 |
|---|---|---|---|
| `artifacts/onyx-fd-UNVERIFIED/SILICIUM_UEFI.fd` | 3,145,728 B | `e71ae14f1cad74f9f86a3677490082d68c25222465f4ccdb47f9af076fda7944` | ✅ 与 BUILD_RESULT/SHA256SUMS.txt 一致 |
| `…/Mu-onyx-patched-UNVERIFIED.img` | 3,645,440 B | `7bed0fa4ae806c8f77ace1dbaf038e01fed497abcf3c8c663015aa6e5b91661e` | ✅ 一致；验收 ACCEPT_STATIC_ONLY 14/14（B：acceptance-patched.json，未重跑） |
| `…/Mu-onyx.img`（上游默认） | 1,622,016 B | `946fe75ea05bb1069b1e12fa697219f55a082943e309ef8ddef50729ce260970` | ✅ 一致；验收 REJECT（gzip+header 缺陷，B：acceptance.json） |

验收关键值（B）：补丁版 header v4、kernel 非 gzip、ARM64 magic、
text_offset=0、image_size=0x300070（shim 0x70+FD 0x300000）、appended
DTB magic@3,145,840、ramdisk_size=5（占位，onyx 通道未验证）。
构建树根目录 `Mu-onyx.img` 为 3,645,440 B（补丁版，B：目录列表），
本轮未对其复算哈希（避免 exec 触碰克隆树，D）。

## 5. 发现与未解问题

1. ⚠️ **环境漂移（A）**：构建时 apt 安装的 gcc-aarch64/nasm/mono 当前
   均缺失，clang/lld/python/venv 仍在。当前主机**不能直接复现构建**，
   须先按 `06-apt.log` 版本重装（需用户批准 apt 操作）。VM 重置或
   系统层回滚为推测原因（D）。
2. **本地改动完整性 D**：3 处补丁已独立保存于 `../../patches/`
   （手工重构 diff，非 git 导出）；无 git diff 全量核对前，不能断言
   无其他改动，MuPatches 应用状态亦未核。
3. **FVMAIN 余量仅 1,496 B（B）**：新增驱动/表极易溢出；FD 固定
   3 MiB，扩容连带内存布局重评估（C，READINESS §7）。
4. **可复现性未验证（D）**：未做干净重建比对哈希；构建含时间戳/
   路径因素，FD 哈希跨重建是否一致未知。
5. 供应链/许可证结论见 [../../SBOM.md](../../SBOM.md)：Binaries
   闭源 blob 无许可证文件、nuget extdep 无哈希 pin、pip 无哈希 pin。
6. 真机相关全部未验证：ABL 行为、GOP、DT 交接、ramdisk 通道（D）。

## 6. 本轮测试命令与结果

| 命令（本轮实际执行） | 结果 |
|---|---|
| `sha256sum` 三产物 + `stat` | §4，全部与记录一致（A） |
| `clang/ld.lld/gcc/python3 --version`、`which`、dpkg 查询 | §2.1（A） |
| 纯文本读取 `.gitmodules`、6×`.git/modules/*/HEAD`、两树 main ref | §1 三方一致（B） |
| 纯文本对照 onyx.toml、BootShim.S（pristine vs build） | 补丁 0002/0003 差异确认（B） |
| 读取 04–09 构建日志关键行 | §2–3（B） |
| venv dist-info 目录列表 | §2.2 与 05 日志一致（B） |
| git submodule status / git diff / pip list / 重跑构建与验收 | **未执行**——执行风险拦截，未绕过，待 plain-words 放行（D） |
