# ONYX-LINUX 构建树纯文本核对（2026-12-24）

> 范围：仅以 `muse.read` 纯文本查看 `research/` 下文件与目录列表，与
> [BUILD_AUDIT_2026-12-24.md](BUILD_AUDIT_2026-12-24.md)、
> [../../patches/README.md](../../patches/README.md)、
> `patches/0001`–`0003` 记录比对。
> **硬约束执行情况：未运行 git、未运行 pip、未用 exec 触碰 `research/`
> （无 git/pip/grep/find/cat/构建）、未碰设备、未覆盖任何历史文件**
> （本文为新建文件，写入前确认不存在）。
> 证据等级沿用审计口径：B=文件纯文本核对 / D=未知或待放行。
> **真实 `git diff`（含子模块脏状态、MuPatches 应用状态、本地改动
> 完整性）仍待用户 plain-words 放行**；本文结论不能替代之。产物仍为
> UNVERIFIED、禁止刷写。

## 0. 结论速览

| 核对项 | 结论 |
|---|---|
| 主仓 HEAD / `refs/heads/main`（build 与 pristine） | ✅ 一致 |
| `.gitmodules` 6 子模块 path/url/branch | ✅ 一致（审计表中 URL 省略 `https://`、openssl branch 缩写，为呈现缩略，非不一致） |
| 6 子模块 `.git/modules/*/HEAD` | ✅ 全部与审计 §1 表逐字一致 |
| 补丁 0002（BootShim.S） | ✅ 一致：build 与 pristine 仅差补丁所述 2 行，`+`/`-` 行逐字吻合 |
| 补丁 0003（onyx.toml） | ⚠️ 语义一致、补丁文本有一处小不一致：唯一差异确为 `gzip→none`，但 hunk 头行号与上下文实际行号差 1（见 §2.2） |
| 补丁 0001（nasm extdep 改名） | ✅ 改名状态一致；❓ 内容逐字节未改无法核（pristine 子模块为空，见 §2.3） |
| `pip-requirements.txt` | ✅ 与审计 §2.2 一致，且与 pristine 逐字相同 |
| venv `*.dist-info`（32 个） | ✅ 与审计 §2.2 全部一致，无多、无缺 |
| 子模块脏状态 / 其他本地改动 / 嵌套子模块 / 远端是否超前 | ❓ 未知（D，待 git 放行或联网核对） |

## 1. 主仓 HEAD、`.gitmodules` 与 6 子模块 HEAD（B）

### 1.1 一致项

- `research/Mu-Silicium-build/.git/HEAD` 与 pristine
  `research/Mu-Silicium/.git/HEAD` 均为 `ref: refs/heads/main`；
  两树 `.git/refs/heads/main` 均为
  `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`，与审计 §1、
  patches/README 基线一致。
- build 树 `.gitmodules` 与 pristine `.gitmodules` 纯文本逐字相同；
  6 条 path/url/branch 与审计 §1 表一致（下表补全审计缩略处）。
- 6 个 `.git/modules/<path>/HEAD` 均成功读到（无失败），内容均为裸
  commit hash（detached HEAD 形态），与审计 §1 表逐字一致：

| 路径 | URL（`.gitmodules` 全文） | branch 字段 | `.git/modules/*/HEAD`（本轮实读） |
|---|---|---|---|
| `Binaries` | `https://github.com/Project-Silicium/Device-Binaries.git` | （无） | `8a0af9f69b01d126f016753f8909bf2d5b4ed3b0` |
| `Common/Mu` | `https://github.com/microsoft/mu_plus.git` | `release/202608` | `e9bae897ea93e43cec6cc8a98d490b4b48adce48` |
| `Common/Mu_OEM_Sample` | `https://github.com/microsoft/mu_oem_sample.git` | `release/202608` | `9b94609629aa407ee35dd94149529e6b75818677` |
| `Mu_Basecore` | `https://github.com/microsoft/mu_basecore.git` | `release/202608` | `e6a6ed8c952a8562f220365c5a45259b2b105657` |
| `Silicium-ACPI` | `https://github.com/Project-Silicium/Silicium-ACPI.git` | （无） | `5c65aab91a82952b5556adc38733096f120ac35e` |
| `Silicon/Silicium/OpensslPkg/Library/OpensslLib/openssl` | `https://github.com/openssl/openssl.git` | `67b5686b4419b4cb8caa502711c41815f5279751`（完整 commit 填入 branch 字段，与其 HEAD 相同；审计表缩写为 `67b5686b…`） | `67b5686b4419b4cb8caa502711c41815f5279751` |

### 1.2 未知项（D）

- HEAD 文件只证明子模块当前 checkout 指向；主仓 index 中的 gitlink
  是否与之相同，本轮未跑 git，未独立核（审计称与 BUILD_READINESS §2
  gitlink 相同，本轮仅复核 HEAD 一侧）。
- 子模块工作树脏状态、嵌套子模块 HEAD、远端是否已超前：均未核
  （待 git 放行 / 联网），与审计 §1 的 D 标注一致。

## 2. 本地补丁文本对照（B，个别 D）

### 2.1 补丁 0002：`BootShim/BootShim.S` ✅ 一致

build 与 pristine 全文逐行对照，仅以下 2 行不同，其余行（含
`_Start` 拷贝循环、`ARM\x64` magic 等）逐字相同：

| 行 | pristine | build |
|---|---|---|
| Text Offset | `.quad FD_BASE         /* Text Offset */` | `.quad 0               /* Text Offset: onyx ABL jump=load+text_offset, must be 0 (local patch) */` |
| Image Size | `.quad FD_SIZE         /* Image Size */` | `.quad FD_SIZE + 112   /* Image Size: shim(112)+FD (local patch) */` |

与 `patches/0002-bootshim-text-offset-image-size.patch` 的 `-`/`+`
行逐字吻合；hunk 头 `@@ -4,10 +4,10 @@` 与实际行号（差异行在第
7、10 行）相符。未发现补丁之外的差异（限于本文件全文对照）。

### 2.2 补丁 0003：`Resources/Configs/onyx.toml` ⚠️ 语义一致，hunk 行号差 1

- build 与 pristine 全文逐行对照，仅 1 行不同：
  pristine `kernel_compression = "gzip"` →
  build `kernel_compression = "none"`；其余（`base = 0xA7100000`、
  `size = 0x300000`、`append_dtb = true`、`header_version = 4` 等）
  逐字相同。与 patches/README 及 0003 的改动语义一致。
- **不一致（补丁文本层面）**：0003 的 hunk 头为
  `@@ -14,7 +14,7 @@ size = 0x300000`，但其上下文行
  （`# Android Boot Image Kernel Configs` … 尾部 `#`）在实际文件中
  位于第 15–21 行（差异行在第 18 行），即 hunk 起始行号应为 15 而非
  14；且上下文省略了第 13 行空行与第 14 行 `#`。此为手工重构 diff
  的行号/上下文瑕疵，不影响构建树现状的判定；但该 .patch 未经
  apply 测试，**在真实 git diff 放行比对（或重新导出）前不应直接
  用于重新应用**——与 patches/README 的既有警告一致，本轮为其提供
  了具体例证。

### 2.3 补丁 0001：`Mu_Basecore/BaseTools/Bin/` nasm extdep 改名 ✅/❓

- build 树 `Mu_Basecore/BaseTools/Bin/` 目录列表含
  `nasm_ext_dep.yaml.disabled-local`，**不含** `nasm_ext_dep.yaml`
  （直接 read 原名返回 No such file or directory，如实记录）；
  `basetoolsbin_ext_dep.yaml`、`iasl_ext_dep.yaml` 仍在原位；
  另有生成物目录 `Mu-Basetools_extdep/`（含 `extdep_state.yaml`），
  与 patches/README「非补丁的本地改动」记录一致。
- `nasm_ext_dep.yaml.disabled-local` 全文为 mu_nasm nuget extdep
  定义：`"id": "nasm-1"`、`"scope": "edk2-build"`、`"type": "nuget"`、
  `"name": "mu_nasm"`、
  `"source": "https://pkgs.dev.azure.com/projectmu/mu/_packaging/Basetools-Binary/nuget/v3/index.json"`、
  `"version": "20016.1.1"`、`"flags": ["set_path", "host_specific"]`，
  与 0001/README 所述禁用对象相符。
- ❓ **未知**：pristine 树 `Mu_Basecore/` 为空目录（子模块未填充），
  `research/Mu-Silicium/Mu_Basecore/BaseTools/Bin` 不存在（read 失败，
  如实记录），故无 pristine 对应文件可比，0001 声称的
  `similarity index 100%`（内容逐字节未改）本轮无法证实或证伪，
  维持 README 的 D 标注。

## 3. venv pip 包与 `pip-requirements.txt`（B）

### 3.1 `pip-requirements.txt` ✅ 一致

build 树 `pip-requirements.txt` 非注释行共 6 行，与审计 §2.2 记录
逐字一致，且与 pristine 同名文件逐字相同（即该文件无本地改动）：

```text
edk2-pytool-library~=0.23.18
edk2-pytool-extensions~=0.31.4
antlr4-python3-runtime==4.13.2
regex==2026.12.10
pefile~=2024.8.26
coloredlogs
```

`GitPython` 不在 requirements 内，与审计「另装」记录一致（见下表）。

### 3.2 `*.dist-info` 目录列表 ✅ 全部一致（32 个）

逐级 read `research/venv-mu/lib/` → `python3.12/site-packages/`
目录列表，提取 `*.dist-info` 共 **32 个**，与审计 §2.2 逐项比对
无多、无缺（名称大小写/下划线为 dist-info 规范化形式，如
`edk2_pytool_library`、`pyyaml`、`sqlalchemy`，非不一致）：

- 直接依赖（requirements 解析结果，6）：
  `edk2_pytool_library-0.23.18`、`edk2_pytool_extensions-0.31.7`、
  `antlr4_python3_runtime-4.13.2`、`regex-2026.12.10`、
  `pefile-2024.8.26`、`coloredlogs-15.0.1`。
- requirements 外另装（1）：`gitpython-3.2.1`。
- 传递依赖（24）：`cffi-2.1.1`、`chardet-5.2.0`、
  `cloudpickle-3.1.3`、`cryptography-51.0.1`、`et_xmlfile-2.0.0`、
  `gitdb-4.0.12`、`humanfriendly-10.1`、`joblib-1.6.0`、
  `markdown_it_py-4.4.0`、`mdurl-0.1.2`、`openpyxl-3.1.5`、
  `pyasn1-0.6.5`、`pyasn1_modules-0.4.2`、`pycparser-3.12`、
  `pygments-2.21.1`、`pygount-3.2.0`、`pyyaml-6.0.5`、`rich-15.0.0`、
  `semantic_version-2.10.0`、`setuptools-84.2.1`、`smmap-5.0.3`、
  `sqlalchemy-2.1.10`、`typing_extensions-4.16.0`、
  `xlsxwriter-3.3.7`。
- venv 自带（1）：`pip-26.3.1`。

合计 6+1+24+1=32，与审计 §2.2 的构成完全吻合。

### 3.3 未知项（D）

未运行 `pip list/freeze`，未核 dist-info 内 `RECORD` 哈希与包文件
完整性；「已安装版本」结论仅基于目录名，与审计口径相同。

## 4. 不一致与未知汇总（卡点）

**不一致（1 处，补丁文本层面）**

1. `patches/0003` hunk 头行号差 1、上下文省略空行与 `#` 行
   （§2.2）。构建树现状本身与补丁语义一致；修复方式为待放行后以
   真实 `git diff` 重新导出 0001–0003 并逐个比对，本轮未改动
   patches/ 下任何文件。

**未知（D，待放行/待其他证据）**

1. 真实 `git status/diff` 全量：本地改动完整性（是否只有 0001–0003
   三处）、子模块脏状态、MuPatches 4 补丁应用状态、index gitlink
   与 HEAD 文件是否一致。
2. 嵌套子模块 HEAD、远端是否超前（未联网核对）。
3. 0001 改名文件与上游原文件是否逐字节一致（pristine 子模块为空，
   无对照物）。
4. venv `pip list/freeze` 与包文件完整性（RECORD 哈希）。
5. 0001–0003 的 apply 可行性（本轮未 apply/test；0003 已知行号
   瑕疵）。

## 5. 本轮实际读取清单（方法留痕）

- 记录侧：`BUILD_AUDIT_2026-12-24.md`、`patches/README.md`、
  `patches/0001/0002/0003` 三个 .patch 全文。
- build 树：`.git/HEAD`、`.git/refs/heads/main`、`.gitmodules`、
  6×`.git/modules/<path>/HEAD`、`BootShim/BootShim.S`、
  `Resources/Configs/onyx.toml`、`Mu_Basecore/BaseTools/Bin/`
  目录列表、`…/nasm_ext_dep.yaml.disabled-local` 全文、
  `…/nasm_ext_dep.yaml`（不存在，read 失败如实记录）、
  `pip-requirements.txt`。
- pristine 树：`.git/HEAD`、`.git/refs/heads/main`、`.gitmodules`、
  `BootShim/BootShim.S`、`Resources/Configs/onyx.toml`、
  `pip-requirements.txt`、`Mu_Basecore/`（空目录）、
  `Mu_Basecore/BaseTools/Bin`（不存在，read 失败如实记录）。
- venv：`research/venv-mu/lib/` 与
  `lib/python3.12/site-packages/` 目录列表。
- 未执行：git、pip、exec 触碰 `research/`、构建、apply 补丁、
  设备操作、覆盖历史文件。
