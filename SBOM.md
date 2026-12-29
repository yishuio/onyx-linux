# ONYX-LINUX SBOM 清单（Mu-Silicium onyx FD 构建，2026-12-24）

> 范围：2026-12-24 已完成构建的软件物料。证据等级 A=本轮实测复算 /
> B=日志或文件纯文本核对 / C=源码依据 / D=未知或待放行。
> 克隆树触发执行风险拦截，未在其中运行 git/pip/上游脚本（见
> docs/boot-chain/BUILD_AUDIT_2026-12-24.md §0）；许可证仅记录本轮
> 纯文本实际读到的文件，未读到的标 D，不凭常识补全。
> 产物 UNVERIFIED、禁止刷写。

## 1. 源码组件

| 组件 | 版本/commit | 来源 | 许可证（实读） | 哈希/校验 |
|---|---|---|---|---|
| Mu-Silicium（主仓库，含 onyxPkg、BootShim、onyx.dtb、ramdisk 占位） | `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`（B） | github.com/Project-Silicium/Mu-Silicium | BSD-2-Clause 风格多版权方（B：根 LICENSE 全文，含 Qualcomm/Linux Foundation/AOSP 等版权行，无 SPDX 行） | commit 即校验；浅克隆 depth=1（B） |
| Binaries（Device-Binaries，高通闭源 DXE 驱动+RawFiles） | `8a0af9f69b01d126f016753f8909bf2d5b4ed3b0`（B） | github.com/Project-Silicium/Device-Binaries | ⚠️ **根目录无 LICENSE 文件**（B：目录列表仅 README.md+各设备目录+clean_up.py）；README 未声明许可证 | commit；blob 本体无签名/哈希清单（D） |
| Common/Mu（mu_plus） | `e9bae897ea93e43cec6cc8a98d490b4b48adce48`，branch release/202608（B） | github.com/microsoft/mu_plus | D（本轮未读其 LICENSE；EDK2 系通常 BSD-2-Clause-Patent，不作断言） | commit |
| Common/Mu_OEM_Sample | `9b94609629aa407ee35dd94149529e6b75818677`，release/202608（B） | github.com/microsoft/mu_oem_sample | D（未读） | commit |
| Mu_Basecore（mu_basecore，EDK2 核心） | `e6a6ed8c952a8562f220365c5a45259b2b105657`，release/202608（B，非分支头） | github.com/microsoft/mu_basecore | BSD-2-Clause-Patent（B：License.txt 首部 SPDX 行） | commit |
| Silicium-ACPI | `5c65aab91a82952b5556adc38733096f120ac35e`（B） | github.com/Project-Silicium/Silicium-ACPI | D（未读）；默认构建 ACPI 内容注释不编（C） | commit |
| openssl（OpensslLib 子模块） | `67b5686b4419b4cb8caa502711c41815f5279751`（B） | github.com/openssl/openssl | Apache-2.0（B：LICENSE.txt 首部）；SecureBoot 关时不参与编译（C） | commit |
| Mu_Basecore 嵌套子模块：brotli `db24a98a…`、oniguruma `4ef89209…`、libfdt `cfff8054…`、mipisyst `370b5944…`、libspdm `f55cf6d4…`、cmocka `1cc9cde3…`、googletest `86add134…`、subhook `83d4e1eb…` 等 | 见 `artifacts/build-logs/04-submodules.log`（B，数十条含 openssl/libspdm 多层嵌套） | 各自 GitHub 上游（日志注册行，B） | D（未逐项读） | commit（日志） |
| 本地补丁 0001–0003 | 见 patches/（B，手工重构 diff） | 本项目 | 随上游文件许可证 | patches/README.md |
| 上游 MuPatches ×4（Auth-Service/Boot-Manager/Timer/Usb-Bus） | 随主仓库（B：目录列表） | 主仓库 Resources/MuPatches | 随主仓库 | build_uefi.py 自动 apply（C），应用状态 D |

## 2. 构建期下载的外部依赖（extdep）

| 组件 | 版本 | 来源（纯文本实读） | 哈希 pin | 状态 |
|---|---|---|---|---|
| Mu-Basetools（预编译 BaseTools 二进制） | v2026080000.0.12（B：basetoolsbin_ext_dep.yaml） | github.com/microsoft/mu_basecore releases tar.gz | ✅ sha256 `fcd72edf6e4e72bca0d3c81e77e59f4e8d4504e26ddff45cab4c05dd3366f203` 写死于 yaml（B）；本轮未复算下载包（D） | 已下载至 Mu_Basecore/BaseTools/Bin/Mu-Basetools_extdep/ 并实际使用（B：08/09 日志） |
| mu_nasm（nuget） | 20016.1.1（B：nasm_ext_dep.yaml.disabled-local） | ⚠️ `pkgs.dev.azure.com/projectmu/mu/_packaging/Basetools-Binary/nuget/v3/index.json` | ❌ 无 sha256 字段（B） | 拉取超时失败，已本地禁用（补丁 0001），系统 nasm 2.16.01 替代 |
| edk2-acpica-iasl（nuget） | 20230628.0.1（B：iasl_ext_dep.yaml） | ⚠️ `pkgs.dev.azure.com/projectmu/acpica/_packaging/mu_iasl/nuget/v3/index.json` | ❌ 无 sha256（B） | scope=cibuild，本构建未触发（C：yaml 注释） |

## 3. Python 依赖（venv，B：05-pip.log + dist-info 列表）

来源：PyPI（日志为默认索引下载，未记录 index URL 与 wheel 哈希，B/D）；
`pip-requirements.txt` 无 `--hash` pin（B：纯文本），`coloredlogs` 未 pin、
多项 `~=` 范围，解析结果不锁定——换时间重装可能得到不同版本。
直接：edk2-pytool-library 0.23.18、edk2-pytool-extensions 0.31.7、
antlr4-python3-runtime 4.13.2、regex 2026.12.10、pefile 2024.8.26、
coloredlogs 15.0.1、GitPython 3.2.1（requirements 外另装）。
传递：cffi 2.1.1、chardet 5.2.0、cloudpickle 3.1.3、cryptography 51.0.1、
et-xmlfile 2.0.0、gitdb 4.0.12、humanfriendly 10.1、joblib 1.6.0、
markdown-it-py 4.4.0、mdurl 0.1.2、openpyxl 3.1.5、
pyasn1 0.6.5、pyasn1-modules 0.4.2、pycparser 3.12、Pygments 2.21.1、
pygount 3.2.0、PyYAML 6.0.5、rich 15.0.0、semantic-version 2.10.0、
setuptools 84.2.1、smmap 5.0.3、SQLAlchemy 2.1.10、
typing-extensions 4.16.0、XlsxWriter 3.3.7、pip 26.3.1。
各包许可证：D（本轮未逐项读 dist-info METADATA，待放行后补）。

## 4. 系统工具链

clang/LLD 23.1.8（A 本轮复核）、host gcc 13.3.0（A）、Python 3.12.3（A）、
uuid-dev 2.39.3-9ubuntu6.6（A）；构建时 apt（Ubuntu 归档，B：06-apt.log）
gcc-aarch64-linux-gnu 4:13.2.0-7ubuntu1 / gcc-13-aarch64
13.3.0-6ubuntu2~24.04.2cross1、nasm 2.16.01-1build1、
mono-devel 6.8.0.105+dfsg-3.6ubuntu2——⚠️ 三者当前已缺失（A），
环境漂移，复现前须重装。apt 包签名校验由 apt 默认机制承担（C），
本轮未核 apt 源配置（D）。

## 5. 产物

| 产物 | 大小 | SHA256（A 本轮复算） |
|---|---|---|
| SILICIUM_UEFI.fd | 3,145,728 B | `e71ae14f1cad74f9f86a3677490082d68c25222465f4ccdb47f9af076fda7944` |
| Mu-onyx-patched-UNVERIFIED.img | 3,645,440 B | `7bed0fa4ae806c8f77ace1dbaf038e01fed497abcf3c8c663015aa6e5b91661e` |
| Mu-onyx.img（上游默认，缺陷） | 1,622,016 B | `946fe75ea05bb1069b1e12fa697219f55a082943e309ef8ddef50729ce260970` |

FD 内含 Binaries 闭源驱动与 RawFiles（C：onyxPkg .inc 引用），
再分发 FD/img 前须解决 §6-1 许可证问题。

## 6. 许可证 / 供应链 / 脚本安全检查结论

1. ⚠️ **Binaries 无许可证（B）**：闭源高通驱动 blob 仓库根目录无
   LICENSE、README 不声明授权。本地研究构建与再分发是两回事；
   公开发布含 blob 的 FD/img 前必须取得/确认授权依据，否则只发
   源码+补丁+构建说明。主仓库 LICENSE 的多版权行（含 Qualcomm）
   不等于 blob 授权（C）。
2. ⚠️ **nuget extdep 无哈希 pin 且源为 Azure DevOps 私有源形态（B）**：
   mu_nasm/iasl 的 yaml 只有版本+源 URL，无 sha256；完整性依赖
   TLS+源可信。本构建已禁用 mu_nasm；iasl 未触发。建议维持禁用、
   系统包替代，并记录此偏离（补丁 0001）。
3. ✅ **Mu-Basetools 有 sha256 pin（B）**：唯一带哈希的下载依赖；
   但预编译二进制本身不可审计（C），且本轮未复算其包哈希（D）。
4. ⚠️ **pip 无哈希锁定（B）**：requirements 无 --hash、coloredlogs
   未 pin、~= 范围；且 GitPython 为 requirements 外另装。建议生成
   带哈希的 lock 文件（待放行 pip freeze）后纳入仓库。
5. ⚠️ **上游脚本风险（B：setup_env.sh 纯文本实读）**：`setup_env.sh`
   apt 分支在 `CI_BUILD=true` 时 `sudo apt full-upgrade -y`；pip
   失败自动 `--break-system-packages` 重试（污染系统 Python）；
   pacman 分支克隆 AUR 包并 `makepkg -sic`（执行第三方构建脚本）；
   末尾 export 在子 shell 无效。**结论：不要原样运行**，本项目实际
   用 venv+apt 子集替代（B：05/06 日志），维持此做法。
6. **build_uefi.py（C，READINESS 文本核对）**：自动 apply/撤销
   MuPatches、触发 extdep 下载、调用 make/stuart/mkbootimg；
   `-u` 会 git pull+submodule update 移动 HEAD，复现构建禁用。
   `Binaries/clean_up.py` 未审（D），不要运行。
7. git 子模块均以 commit 锁定（B），但浅克隆+嵌套数十个上游仓库
   的完整性只靠 git 对象哈希与 GitHub 传输（C）；无签名 tag 核对
   记录（D）。
8. 本轮审计未执行任何上游脚本/二进制，未联网下载（A：方法记录）。

## 7. 追加（2026-12-24 并行线 O）：固件样本与 ACK 来源登记

> 本节仅追加登记，不改写 §1–§6 原文与结论。证据等级沿用文首
> A=本轮实测复算 / B=日志或文件纯文本核对 / C=源码依据 /
> D=未知或待核。固件与 ACK 候选构建均为主机侧工作：未碰设备、
> 未 ADB/Fastboot、未刷写、未运行固件包内脚本、不分发专有二进制。
> `firmware/` 不进公开仓库/研究打包；下载与登记不构成刷写授权。

### 7.1 官方固件样本（Fastboot 包）

| 物料 | 版本/标识 | 来源 | 许可证/分发 | 哈希/校验 |
|---|---|---|---|---|
| onyx 国行 Fastboot 整包 `onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz` | `OS3.0.303.0.WOLCNXM`，包内日期 2026-04-14；`misc.txt`：device=onyx、custom_bulid_number=`onyx.cn.1.1.0098`（B：`firmware/PROVENANCE.md`） | 双 T1 索引 xiaomirom.com / xiaomifirmware.com 文件名、版本、日期一致（另 mobileosupdates、mifw.pro 同名佐证）；最终主机为小米官方域名 `cdnorg.d.miui.com`，实际下载走新加坡镜像 `bkt-sgp-miui-ota-update-alisgp.oss-ap-southeast-1.aliyuncs.com`，两者同 ETag `3F4FCCC5F6400D1846A853820EF4F042-400`、同 Content-Length（B） | ⚠️ 小米/高通等专有固件，整包及提取二进制**不分发**；包内未见可据以再分发的许可证文本（D：未逐成员审许可证） | 实测 10,781,814,919 B；MD5 `ee24015b1823b0e01f1c55cf4b82c2e8`（前 10 位与文件名后缀一致）；SHA256 `b3a4f529c5e14b4c8ef6dc4f7ca2a55ff4fbee57969a2bbe3f134542a95c7618`（B，溯源记录） |
| 下载过程 | 2026-12-24T00:54:43Z–02:03:10Z，64 分段并行+断点续传，中途服务重启一次后续传完成（B） | 同上镜像 | — | 索引大小一记 11.6 GB、一记 10.8 GB；实测 10.78 GB 与后者一致，11.6 记为索引单位误标（B） |
| 包内自证元数据 | `anti_version.txt`=1；vbmeta AVB0、algo=2（SHA256_RSA4096）、flags=0、release avbtool 1.3.0（B） | 整包只读提取 | 专有，随整包不分发 | ⚠️ vbmeta 哈希链逐分区 verify **未做**，离线信任根/小米公钥预期指纹未知（D）；ARB 设备侧未核（D）。本登记只证「双索引一致+官方域名/同 ETag 镜像+包内自洽」，不证绝对真实性 |
| 选择性提取分区 | tgz 109 成员；super.img sparse 10,196,658,420 B；vendor_boot.img、boot.img 各 100,663,296 B；vbmeta.img 12,288 B；vbmeta_system.img 4,096 B（B） | 整包只读提取，未运行包内脚本 | 专有，不分发 | super sparse→raw 11,811,160,064 B；`partitions/vendor_dlkm_a.img` SHA256 `4a171d373fbe824286c8bf50bac3719e999d3d12dd8ff3c7143eb4bca64af2ea`；`system_dlkm_a.img` SHA256 `aba934628567ff208dbc9aeef599e052e8606210638e7f447e854093fe284e44`；均为 EROFS（B） |
| 内核模块全集（.ko） | vendor_dlkm 394 + system_dlkm 96 + vendor_boot ramdisk 435 = 925 条记录，去重并集 630 个名字（vendor∩boot 293、system∩boot 2）；system_dlkm 内核目录 `6.6.77-android15-8-g4a507830d890-ab13636293-4k`，vendor 多为 6.6.57 世代 vermagic（B） | 上述分区/ramdisk 只读提取；计数与交接本机记录 394/96 吻合 | ⚠️ 二进制不分发。模块 license 字符串实测：632 个 canonical 模块全含 GPL 家族 license（B：`docs/kernel/PROTECTED_SIGNING_2026-12-24.md` §4）——此为模块元数据事实，**不等于**整包/专有固件获得再分发授权 | 清单 `firmware/ko-manifest.tsv`（925 行+表头，含逐条 SHA256/vermagic）SHA256 `749bdcaaa06bed42d33f4c3be044bbb0c1e23e0e7a94111510ef57c7e9e11100`（A 本节复算）；`firmware/ko-stats.json` SHA256 `9c0a67c57b1b62af891af187fee20d8ca9f52528ac58c4b8fd451c24f7ce8a36`（A）；`firmware/lp-metadata.json` SHA256 `5dab794fefdc16e8d5be3cda7fbea285179648245453bae295be669c408ecbbe`（A） |
| 模块签名物料 | system_dlkm 96/96 带 PKCS#7 签名尾（`id_type=2`、`sig_len=681`，blob 内含 `Build time autogenerated kernel key`，一次性构建密钥）；vendor_dlkm 394 + vendor_boot 435 全未签名（B） | .ko 只读解析 | 签名私钥不在样本内，候选内核无法复现该信任；重签=改专有二进制，仅限本机、不分发，且须单独决策（C） | 汇总 `artifacts/kmi-2026-12-24/protected-signing-summary.json`（符号名/计数/哈希，无专有二进制） |
| 溯源记录 | `firmware/PROVENANCE.md` 六步核验链+提取清单（B） | 本项目 | 随项目文档 | SHA256 `73a484d9452cf1e5140ea66890b23945f09d098d890667e5b39e1f93700338e1`（A 本节复算） |

样本定级为「同版本官方样本」；与用户本机逐字节等同未证（U1 残余，D），
不得把样本结论表述为本机实测。分段 `parts/` 与 super.raw 已清理
（可由 tgz 重建），原始 tgz 本地保留（B）。

### 7.2 固件提取/分析工具（主机侧）

| 工具 | 版本 | 来源 | 用途/状态 |
|---|---|---|---|
| erofs-utils（fsck.erofs） | 1.7.1-1build2（B） | Ubuntu 归档（apt） | vendor_dlkm/system_dlkm EROFS 全量只读提取 |
| android-sdk-libsparse-utils | 1:34.0.4-1build3（B） | Ubuntu 归档（apt） | 已装未用 simg2img；sparse 转换改用自写脚本 |
| lz4 / cpio | lz4 1.9.4；cpio 版本未登记（B/D） | 系统包 | vendor_boot ramdisk 27,533,782 B LZ4 legacy → cpio 66,760,960 B |
| `scripts/sparse2raw.py`（自写） | SHA256 `a80d0dc623c36b1c1cbd5e27287d724287ca362b6b8a43aed4c1b11e22346ea0`（A） | 本项目 | super sparse→raw |
| `scripts/lp-unpack.py`（自写） | SHA256 `6f4e2ce35f2b9fb92cec7d70aceace006004b8ea46f22e052731d80023c44671`（A） | 本项目 | LP 动态分区元数据解析 |
| `scripts/kmi-real-analysis.py`（自写） | SHA256 `7142606735784a6b47200d48cf5c2554616718860d0b20cf97bb1e4ff0d8502c`（A） | 本项目 | 925 条 .ko 符号/CRC/依赖离线解析 |
| `scripts/extract-stock-kernel-exports.py`（自写） | SHA256 `db84aeb098db6cd1a421ce1ad563c0eaf105a815d9941ffe6cb72fa6a1378e82`（A） | 本项目 | 原厂内核 `__ksymtab/__kcrctab` 导出表提取（8692 条） |
| `scripts/check-protected-signing.py`（自写） | SHA256 `28f4beeac69b101952af081648deae1b826805f9210984e8fc1a0625bb1d25b9`（A） | 本项目 | protected/签名面核对，实际运行 exit 0（B） |

apt 包签名校验由 apt 默认机制承担（C，沿用 §4 口径）；本节未复核
apt 源配置（D）。

### 7.3 ACK（Android Common Kernel）来源登记

| 物料 | 版本/commit | 来源 | 许可证（实读） | 校验/状态 |
|---|---|---|---|---|
| ACK `kernel/common`（样本基线，候选构建基线） | `4a507830d8909940399dbc711cc4d0bf54f4069b`，`refs/tags/android15-6.6-2025-03_r15`（peeled）；committer 2025-06-12、author 2025-04-03，subject `ANDROID: sbitmap: Fix sbitmap_spinlock()`；对应样本内核 `6.6.77-android15-8-g4a507830d890-ab13636293-4k`（B：`research/ack-kmi/BUILD_LOG.md` §1） | `https://android.googlesource.com/kernel/common`，`git ls-remote` 核对后 `git fetch --depth=1`（浅 fetch，对象约 256 MB，B） | D：本节未实读树内 COPYING/LICENSE，不凭常识断言；待构建线补读后回填本表 | commit 即内容校验；⚠️ 未做签名 tag 核对（D），完整性靠 git 对象哈希+googlesource 传输（C） |
| ACK `kernel/common`（设备 KSU 内核基线，仅对照） | `8d05d8f2439f6a6659b324db458b27fb2f53bb50`，`refs/heads/deprecated/android15-6.6-2025-03` HEAD；committer 2026-03-30，晚于 r15 标签 commit 约 9.5 个月（B） | 同上，一并浅 fetch | D（同上） | 与 r15 同 KMI 世代（android15-6.6-2025-03，gen 8，同报 6.6.77）；两 commit 祖先关系未验证（D）。**样本 .ko 的 KMI 比对基线是 r15，不是 8d05**；`kernel/onyx-systemd.fragment` 头部以 8d05 为基线的表述对应设备 KSU 内核，引用时须区分 |
| 原厂内核工具链标识 | clang r510928（样本 boot.img 内核版本串/IKCONFIG 提取，B） | 随固件样本 | — | 候选构建首试 host clang/lld 23.1.8（§4，A）；r510928 工具链（多 GB）未下载。genksyms CRC 与编译器版本无关性为原理推断（C），须以候选 symvers 实测关闭 |
| 候选构建状态 | 用户于 2026-12-24 明确确认在 `research/ack-kmi/` 内 checkout 并构建 ACK 内核（stock+fragment 两版取 symvers）；构建由并行构建线执行 | 本地 `research/ack-kmi/kernel-common` | — | 本节登记时点**不预称**构建成功/symvers 通过；产物、命令、哈希与 protected 两表条数以构建线报告为准，完成后须回填本节与 BUILD_MATRIX。产物一律 UNVERIFIED、禁止刷写 |

### 7.4 本节供应链结论

1. ✅ **固件来源链已登记且可复算**：双索引→官方域名/同 ETag 镜像→
   MD5 前缀实证→SHA256→包内自证→计数世代自证（B）。残余上限：
   T1 索引非小米官方发布页、vbmeta 逐分区 verify 未做、信任根
   未知、U1/ARB 未核（D）——恢复骨干为「文件级就绪」，不是
   「恢复已演练」。
2. ⚠️ **专有物料分发边界**：整包、提取分区、.ko、ramdisk 均不进
   公开仓库/打包/再分发；可公开的仅为本项目自写脚本、符号名/
   计数/哈希类分析产物与文档。与 §6-1（Binaries blob）同一原则：
   本地研究使用 ≠ 再分发授权。
3. ⚠️ **签名是独立于 CRC 的第二道门**：system_dlkm 一次性构建
   密钥签名不可复现，候选内核换钥后该批模块降级为 unsigned；
   protected-exports 表默认非空、unprotected 表与 whitelist 口径
   联动。KMI 门关闭标准 = CRC 全等 **且** 两张生成表条数/交集
   入档（B/C：PROTECTED_SIGNING §6），SBOM 回填时须一并登记
   构建线所选口径（保留/清空/重签三选一及 DECISION_LOG 记录）。
4. ⚠️ **ACK 浅 fetch 完整性口径**：depth=1、commit 锁定，但无
   签名 tag 核对、无完整历史、祖先关系未验（D）；构建树内
   git/构建脚本执行已获用户针对性确认，仍限主机侧，产物
   UNVERIFIED。许可证实读（COPYING）与工具链最终版本待构建线
   回填，在此之前本表 ACK 许可证行保持 D。
5. 本节未执行任何固件包内脚本、未运行 ACK 树内代码、未联网
   下载新物料（A：方法记录）；哈希复算仅针对上表标注 A 的
   本项目文件。

## 8. systemd-boot/stub 二进制（并行V，2026-12-24）

- Debian trixie arm64 `systemd-boot-efi 257.13-1~deb13u1`（未签名包，
  非 `-signed` 变体），deb.debian.org 获取，.deb 126,624 B，
  SHA256 `0e4529d9a72b35c31f34151ef8a0df20f322cfef679f4f5439394e60505b91a2`；
  信任链 HTTPS+InRelease/Packages 哈希链实测，PGP 签名未验。
- 内含 `linuxaa64.efi.stub`（97,280 B，SHA256 `2ca0d2b4…dcf94`）、
  `systemd-bootaa64.efi`（114,688 B，SHA256 `90b2d5b5…9eac`）、
  `addonaa64.efi.stub`（6,144 B，SHA256 `489aeb17…97c3`），
  均 arm64、证书表为空；许可证 LGPL-2.1-or-later，随镜像分发须保留
  声明并履行源码提供义务。只提取未运行，详见
  `artifacts/systemd-stub-debian-trixie-UNVERIFIED/PROVENANCE.md`。

## 9. 追加 V4（2026-12-24 并行 EZ，约 12:05 Asia/Shanghai）

> 本节仅 append-only 登记 §8 之后物料面变化，不改写 §1–§8。
> 主机侧，未碰设备/ADB/Fastboot，未刷写。证据等级沿用文首
> A=本节实测复算 / B=既有文档纯文本核对 / C=源码依据 / D=未知。
> 产物 UNVERIFIED、禁止刷写；探针 NO-GO 不变。

### 9.1 无新增二进制物料（关键结论）

- ACK 候选构建：`artifacts/kmi-candidate-2026-12-24/` 本节实查
  仍为空（A），无候选内核/symvers/protected 两表入仓；§7.3
  「不预称」维持，KMI 门未关闭，签名三选一未决。
- vendor/odm 供给：`firmware/vendor-odm-manifest.tsv` 仍不存在
  （A），供给闭包未满足（R-070）；§7.1 专有物料不分发边界不变。
- dropbear：本机无合格二进制（apt 候选 2022.83-4 低于下限已
  拒绝，B：`docs/nixos/DROPBEAR_SMOKE_2026-12-24.md`）；自建
  路线已评估未执行（B：`docs/nixos/DROPBEAR_BUILD_2026-12-24.md`，
  要求 ≥2026.95、`-h` 含 `-D`、强制 `--enable-bundled-libtom`、
  源码 SHA256+签名双验后才解包）。**尚未下载 dropbear 源码包**，
  故无新哈希可登记；执行批取源时须按该文登记来源/版本/哈希。
- Mesa：仅稀疏浅取源码文本侦察，未构建、未求值 Nix（B：
  `docs/nixos/MESA_PIN_2026-12-24.md`）。flake pin nixpkgs
  `b0447f79471269529c92a48bdf402ffc87ed515c` 内 Mesa 26.3.3
  默认含 KGSL/Zink，但设备表 86 条无 Adreno 825 条目
  （checker FAIL 6/3）；825 条目仅在 Mesa 主线。回移草案
  `patches-draft/mesa-825-backport.md` 未应用/未构建，M0
  回移 vs 整 pin 升级未决——不构成已入仓物料。
- SiPolicy 草案 `patches-draft/sipolicy-callback.md` 未应用/
  未构建；`patches/` 仍为 0001–0007（A：目录列表）。

### 9.2 用户提供物料与研究包

| 物料 | 标识 | 来源/分发 | 哈希 |
|---|---|---|---|
| 设备只读采集包 `onyx-muse-collection-20261224.zip` | 2026-12-24 11:39 采集、11:46 上传；slot `_a`、OS3.0.303.0.WOLCNXM | 用户提供；含设备状态证据，启动链/敏感分区仅哈希；**不外发、不入研究包**；非整镜像备份 | SHA256 `33b999da3f7cddfeb0ed10bc5579e0f1739db50062074085d2e013e839dd8015`（A 本节复算） |
| 研究包 `onyx-linux-research-2026-12-24.tar.gz` | 292 条目、11,069,813 B，2026-12-24 12:02:56 Asia/Shanghai 快照 | 本项目打包；firmware 专有内容排除（仅 5 元数据文件），同卷快照不满足异地门禁 | SHA256 `e29ec4df674621f0fbae8d04302602780d1d38c59d93ddb67d1429a9cd833554`（A 本节复算） |

用户 11:59 说明本机为官改系统（小改、底层与官方通用）：SBOM
口径上官方同版本样本仍作离线分析基线（§7.1），但不证明逐字节
等同 U1，super 内部等同已被实测否定；官改改动正是官方包无法
还原部分，★备份/异地门禁不豁免。

### 9.3 自写脚本面

`scripts/*.py` 现 39 个（A：计数），均为本项目自写、纯标准库
为主，合成/静态证据 only；逐个哈希以 EVIDENCE_INDEX 登记为准，
本节不重复造表。静态 PASS 不折算构建/KMI/恢复/真机验证。

### 9.4 待回填清单（不变+新增）

1. ACK 候选：命令/编译器/config 偏离/symvers 两版/protected
   两表条数与交集/签名三选一决策（§7.3–7.4）。
2. vendor/odm manifest 落地后登记供给闭包与 mdt 段对账。
3. dropbear 执行批：源码来源/版本/SHA256/签名核验/构建开关
   （含 bundled-libtom 日志行）/冒烟判定档。
4. Mesa M0 决策后：回移补丁实物哈希或新 pin commit+Mesa 版本，
   及 checker 复跑结果。
5. ACK 树 COPYING 实读、pip lock、Binaries 许可证（§6 遗留）。

## 10. 追加 V5（2026-12-24 并行 FQ，约 12:09 Asia/Shanghai）

> 本节仅 append-only 登记 §9 之后物料面变化，不改写 §1–§9。
> 主机侧，未碰设备/ADB/Fastboot，未刷写，未运行固件包内脚本。
> 证据等级沿用文首 A=本节实测复算 / B=既有文档纯文本核对 /
> C=源码依据 / D=未知。产物 UNVERIFIED、禁止刷写；探针 NO-GO 不变。

### 10.1 关键路径仍无新增二进制物料

- ACK 候选构建：`artifacts/kmi-candidate-2026-12-24/` 本节实查
  仍为空（A），无候选内核/symvers/protected 两表入仓；§7.3
  「不预称」与 §9.1 维持，KMI 门未关闭，签名三选一未决。
- 全量供给：`firmware/vendor-odm-manifest.tsv` 仍不存在（A），
  供给闭包未满足（R-070）。下述音频子集清单不替代全量 manifest。
- dropbear/Mesa/SiPolicy：§9.1 状态无实物变化——dropbear 源码
  未下载、无合格二进制，T5 仍 `SMOKE_BLOCKED`（B）；Mesa 回移
  草案与 SiPolicy 草案仍未应用/未构建，`patches/` 仍 0001–0007、
  `patches-draft/` 仍两件（A：目录列表）。
- 自写脚本：`scripts/*.py` 仍 39 个（A：计数；含
  `inventory-vendor-odm-audio.py`，SHA256
  `e9c43fe6454a2220730d47b8a9feefddb6a6c9dbc451528aac20bf2b2f82859f`，
  A 本节复算）；逐个哈希以 EVIDENCE_INDEX 登记为准。

### 10.2 vendor/odm 音频子集清单（新增分析物料，非供给闭包）

| 物料 | 标识 | 来源/分发 | 哈希 |
|---|---|---|---|
| `artifacts/audio-inventory-2026-12-24/vendor-odm-audio-manifest.tsv` | 371 行（表头+370 音频行）；扫描 vendor 3808 + odm 2002 文件（B：同目录 summary） | 本项目自写脚本对 §7.1 官方样本 vendor/odm 只读提取树的离线盘点；清单为路径/计数/哈希类分析产物，专有二进制本体不入仓、不分发 | SHA256 `1e516cc65e37c5bead8f40472720eb99b7e222fee3cf8d3956aec28dbe530916`（A 本节复算） |
| `artifacts/audio-inventory-2026-12-24/summary.json` | 分类计数（acdb/acf-aw/adsp-fw/mixer/pal-config 等） | 同上 | SHA256 `d62c4a0b71f14062818892fe8c2c282f643ab7e0d93856e003a783fbd41684ee`（A） |

口径：音频子集落盘只推进需求/供给对账的音频一角；全量
vendor/odm manifest、369 token 供给对账与 mdt 段对账仍开放，
R-070 不关闭。详见
`docs/hardware/VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md`。

### 10.3 专有 scratch 提取物登记（存在性，非新来源）

- `firmware/scratch-hashtree/super.img`（约 2.7 GiB，A：du）与
  `firmware/scratch-wifi/`（约 3.3 GiB，含 `vendor_a.img`、
  `odm_a.img`、提取树与日志，A：目录列表）为 §7.1 同一官方
  样本的选择性提取中间物，供 hashtree 六分区复算与
  WiFi/vendor 盘点线使用；来源、许可证与不分发边界与 §7.1
  完全一致，不构成新物料来源。scratch 内容不进研究包/公开
  仓库；部分提取文件不得作对账输入，hashtree 仍 2/8，
  仅全六 `PASS_STATIC_ONLY` 才记 8/8（B）。
- 本节未对 scratch 大文件复算哈希（避免与执行线竞读 IO）；
  其完整性由各执行线按 §7.1 整包哈希链自证，登记为 D。

### 10.4 研究包与文档增量

| 物料 | 标识 | 来源/分发 | 哈希 |
|---|---|---|---|
| 研究包 `onyx-linux-research-2026-12-24.tar.gz` | 299 条目、11,138,127 B，2026-12-24 12:07:03 Asia/Shanghai 快照（B：FG 记录；条目数 A 本节复算） | 本项目打包；firmware 专有内容排除（仅 5 元数据文件，无 `.ko`/`.tgz`），同卷快照不满足异地门禁；取代 §9.2 的 292 条目指针，旧包原件保留于 backups | SHA256 `3658d883138ae1e5576bcbb59a258df68117fca1d7ba3f2889f2d252e7088100`（A 本节复算） |
| `docs/STAGE_REPORT_V5_2026-12-24.md` | 144 行，汇总至 12:07 CST | 本项目文档 | SHA256 `b5456ff918253d4f29582dd09baa50887d567a46daed167e9983d2cba357e194`（A） |
| `docs/BRIEFING_V5_2026-12-24.md` | 63 行一页简报 | 本项目文档 | SHA256 `253fca1fac28cb1403445183fe952f4f16da91f65d2dccdb74354d02778855ea`（A） |
| `docs/audit/CONSISTENCY_V5_2026-12-24.md` | 73 行只读审计，核心路线无新冲突 | 本项目文档 | SHA256 `5b33f35b8c3275b002fb4bc40dc011a272d87ddc6eaafb530e9a35e51eabf337`（A） |

快照后并行新文件（含本节）不在 299 条目包内；索引/证据登记
同步至新哈希由集成线同批完成，引用计数须带时点（R-072 不关闭）。

### 10.5 待回填清单（承 §9.4，无关闭项）

1. ACK 候选：命令/编译器/config 偏离/symvers 两版/protected
   两表条数与交集/签名三选一决策（§7.3–7.4）。
2. 全量 vendor/odm manifest 落地后登记供给闭包与 mdt 段对账
   （音频子集已登记于 §10.2，不替代）。
3. dropbear 执行批：源码来源/版本/SHA256/签名核验/构建开关
   （含 bundled-libtom 日志行）/冒烟判定档。
4. Mesa M0 决策后：回移补丁实物哈希或新 pin commit+Mesa 版本，
   及 checker 复跑结果。
5. hashtree 执行线结果（8/8 或 FAIL/INCOMPLETE 原样登记）与
   scratch 清理/保留决定。
6. ACK 树 COPYING 实读、pip lock、Binaries 许可证（§6 遗留）。

## 11. 追加 V6（2026-12-24 并行 GE，约 12:11 Asia/Shanghai）

> 本节仅 append-only 登记 §10 之后物料面变化，不改写 §1–§10。
> 主机侧，未碰设备/ADB/Fastboot，未刷写，未运行固件包内脚本。
> 证据等级沿用文首 A=本节实测复算 / B=既有文档纯文本核对 /
> C=源码依据 / D=未知。产物 UNVERIFIED、禁止刷写；探针 NO-GO 不变。

### 11.1 关键路径物料变化（dropbear EQ-1 关闭，其余不变）

- ACK 候选构建：`artifacts/kmi-candidate-2026-12-24/` 本节实查
  仍为空（A），无候选内核/symvers/protected 两表入仓；§7.3
  「不预称」与 §10.1 维持，KMI 门未关闭，签名三选一未决。
- 全量供给：`firmware/vendor-odm-manifest.tsv` 仍不存在（A），
  供给闭包未满足（R-070）。§10.2 音频子集清单不替代全量 manifest。
- dropbear EQ-1 已关闭（B：[DROPBEAR_EQ1_2026-12-24.md](docs/nixos/DROPBEAR_EQ1_2026-12-24.md)，
  SHA256 `9fc7a9594a90150554c0d6a03df75ebcd434e999211a172e89893e4f8f94c2db`，A 本节复算）：
  上游 2026.95 tarball（2,388,379 B，SHA256 `931b8ed5…ad36`）+
  `.asc`/`SHA256SUM.asc` 取源，签名钥指纹与 2015 邮件列表独立
  公告逐字一致、双签名 gpg Good、清单/实算/FreeBSD distinfo
  三方哈希一致；仓外 `/root/onyx-dropbear-eq1-20261224/`（0700）
  x86_64 首建 rc=0（gcc 13.3.0，强制 bundled libtom、禁 zlib/PAM，
  未 install），`dropbear` 335,896 B `8d63c32a…fb1`、
  `dropbearkey` 184,320 B `5530efe3…954`，`-V` 原文
  `Dropbear v2026.95`、`-h` 含 `-D`。源码/产物不入仓、不进
  initrd、不进研究包；T5 仍待 EQ-2/EQ-3 逻辑冒烟（上限
  `SMOKE_LOGIC_ONLY`），pin aarch64 最终件未关闭。§10.1/§10.5
  「源码未下载」口径由此取代。
- Mesa/SiPolicy：草案仍未应用/未构建，`patches/` 仍 0001–0007、
  `patches-draft/` 仍两件（A：目录列表）。
- 自写脚本：`scripts/*.py` 仍 39 个（A：计数）；逐个哈希以
  EVIDENCE_INDEX 登记为准。

### 11.2 专有 scratch 提取物（存在性更新，非新来源）

- `firmware/scratch-hashtree/super.img` 本节实查约 4.2 GB
  （4,202,649,088 B，A：stat）仍增长，hashtree 六分区复算
  执行中、仍 2/8，仅全六 `PASS_STATIC_ONLY` 才记 8/8（B）；
  `firmware/scratch-wifi/`（约 3.2 GiB，含 vendor/odm 镜像、
  提取树与日志，A：目录列表）续增。均为 §7.1 同一官方样本
  选择性提取中间物，来源/许可证/不分发边界与 §7.1 一致，
  不构成新物料来源，不进研究包/公开仓库；部分文件不得作
  对账输入。本节未复算 scratch 大文件哈希（避竞读 IO），
  完整性登记为 D。

### 11.3 研究包与文档增量

| 物料 | 标识 | 来源/分发 | 哈希 |
|---|---|---|---|
| 研究包 `onyx-linux-research-2026-12-24.tar.gz` | 304 条目、11,166,359 B，2026-12-24 12:10:04 Asia/Shanghai 快照（B：FT 记录；条目数/大小 A 本节复算） | 本项目打包；firmware 专有内容排除（仅 5 元数据文件，无 `.ko`/`.tgz`），同卷快照不满足异地门禁；取代 §10.4 的 299 条目指针，旧包原件保留于 backups | SHA256 `be2f9a7fe28f20fa70f7522246863604f68de7227978a8db9573cf560a5f2965`（A 本节复算） |
| `docs/STAGE_REPORT_V6_2026-12-24.md` | 147 行，汇总至约 12:10 CST | 本项目文档 | SHA256 `6f6ea122eb8cea053c5c6ec99b6521400a08d56b387b2696386662e4e483835c`（A） |
| `docs/BRIEFING_V6_2026-12-24.md` | 68 行一页简报 | 本项目文档 | SHA256 `fe8a4f1950d122fe4b54148c4b1a2bd931819a2155d6c8409bed3de45956a6e9`（A） |
| `docs/nixos/DROPBEAR_EQ1_2026-12-24.md` | 118 行 EQ-1 执行批记录 | 本项目文档 | SHA256 `9fc7a9594a90150554c0d6a03df75ebcd434e999211a172e89893e4f8f94c2db`（A） |

快照后并行新文件（含本节）不在 304 条目包内；索引/证据登记
同步至新哈希由集成线同批完成，引用计数须带时点（R-072 不关闭）。

### 11.4 待回填清单（承 §10.5，dropbear 项部分关闭）

1. ACK 候选：命令/编译器/config 偏离/symvers 两版/protected
   两表条数与交集/签名三选一决策（§7.3–7.4）。
2. 全量 vendor/odm manifest 落地后登记供给闭包与 mdt 段对账
   （音频子集已登记于 §10.2，不替代）。
3. dropbear EQ-2/EQ-3 逻辑冒烟判定档与 pin aarch64 最终件
   来源/哈希（EQ-1 取源双验/首建已登记于 §11.1）。
4. Mesa M0 决策后：回移补丁实物哈希或新 pin commit+Mesa 版本，
   及 checker 复跑结果。
5. hashtree 执行线结果（8/8 或 FAIL/INCOMPLETE 原样登记）与
   scratch 清理/保留决定。
6. ACK 树 COPYING 实读、pip lock、Binaries 许可证（§6 遗留）。

## 12. 追加 V7（2026-12-24 并行 GQ，约 12:13 Asia/Shanghai）

> 本节仅 append-only 登记 §11 之后物料面变化，不改写 §1–§11。
> 主机侧，未碰设备/ADB/Fastboot，未刷写，未运行固件包内脚本。
> 证据等级沿用文首 A=本节实测复算 / B=既有文档纯文本核对 /
> C=源码依据 / D=未知。产物 UNVERIFIED、禁止刷写；探针 NO-GO 不变。

### 12.1 关键路径物料变化（无新增二进制物料）

- ACK 候选构建：`artifacts/kmi-candidate-2026-12-24/` 本节实查
  仍为空（A，0 项），无候选内核/symvers/protected 两表入仓；
  KMI 门未关闭，签名三选一未决、不得默认。
- 全量供给：`firmware/vendor-odm-manifest.tsv` 仍不存在（A），
  供给闭包未满足（R-070）。音频子集清单不替代全量 manifest。
- dropbear：EQ-1 关闭承 §11.1（2026.95 双验、仓外首建、产物
  不入仓不进 initrd），本节无新取源/构建；T5 仍待 EQ-2/EQ-3
  逻辑冒烟（上限 `SMOKE_LOGIC_ONLY`），pin aarch64 最终件未关闭。
- Mesa/SiPolicy：草案仍未应用/未构建，`patches/` 仍 0001–0007、
  `patches-draft/` 仍两件（A：目录列表）。
- 自写脚本：`scripts/*.py` 仍 39 个（A：计数）；逐个哈希以
  EVIDENCE_INDEX 登记为准。

### 12.2 专有 scratch 提取物（存在性更新，非新来源）

- `firmware/scratch-hashtree/super.img` 本节实查 5,466,019,328 B
  （A：stat）仍增长，hashtree 六分区复算执行中、仍 2/8，仅
  全六 `PASS_STATIC_ONLY` 才记 8/8（B）；`firmware/scratch-wifi/`
  约 4.7G（A：du）续增。均为 §7.1 同一官方样本选择性提取
  中间物，来源/许可证/不分发边界与 §7.1 一致，不构成新物料
  来源，不进研究包/公开仓库；部分文件不得作对账输入。本节
  未复算 scratch 大文件哈希（避竞读 IO），完整性登记为 D。

### 12.3 研究包与文档增量

| 物料 | 标识 | 来源/分发 | 哈希 |
|---|---|---|---|
| 研究包 `onyx-linux-research-2026-12-24.tar.gz` | 308 条目、11,184,943 B，2026-12-24 12:12:06 Asia/Shanghai 快照（B：GH 记录；条目数/大小 A 本节复算） | 本项目打包；firmware 专有内容排除（仅 5 元数据文件，无 `.ko`/`.tgz`），同卷快照不满足异地门禁；取代 §11.3 的 304 条目指针，旧包原件保留于 backups，指针以 EVIDENCE_INDEX 登记处为准 | SHA256 `9c8e914fdba886dace7b51361bced3949b2792d9f53538e1c7499abfc56098d3`（A 本节复算） |
| `docs/STAGE_REPORT_V7_2026-12-24.md` | 153 行，汇总至 12:12 CST | 本项目文档 | SHA256 `822c97a163170f583f4fb983153bf2cf76dd817ef0f7bf37df0ba79660faca20`（A） |
| `docs/BRIEFING_V7_2026-12-24.md` | 72 行一页简报 | 本项目文档 | SHA256 `ab4816f5d748d58fc35663f01492ac3ac23ad9e1e5d6b50573a35e8ffa325c2d`（A） |
| `docs/audit/CONSISTENCY_V6_2026-12-24.md` | 65 行只读审计，核心路线无新冲突 | 本项目文档 | SHA256 `0dce7fb7c6664d430f63ed56519d1d01b04aa478b2ca5f826379a9c1e5dd31b5`（A） |

快照后并行新文件（含本节）不在 308 条目包内；索引/证据登记
同步至新哈希由集成线同批完成，引用计数须带时点（R-072 不关闭）。

### 12.4 待回填清单（承 §11.4，无关闭项）

1. ACK 候选：命令/编译器/config 偏离/symvers 两版/protected
   两表条数与交集/签名三选一决策（§7.3–7.4）。
2. 全量 vendor/odm manifest 落地后登记供给闭包与 mdt 段对账
   （音频子集已登记于 §10.2，不替代）。
3. dropbear EQ-2/EQ-3 逻辑冒烟判定档与 pin aarch64 最终件
   来源/哈希（EQ-1 取源双验/首建已登记于 §11.1）。
4. Mesa M0 决策后：回移补丁实物哈希或新 pin commit+Mesa 版本，
   及 checker 复跑结果。
5. hashtree 执行线结果（8/8 或 FAIL/INCOMPLETE 原样登记）与
   scratch 清理/保留决定。
6. ACK 树 COPYING 实读、pip lock、Binaries 许可证（§6 遗留）。


## 13. HB：dropbear EQ-2/EQ-3 判定登记（约 12:15 CST，append-only）

> 本节更正 §11/§12 待回填清单中“EQ-2/EQ-3 判定档待登记”的时点口径，不改写历史；无新取源、无新构建、无新二进制物料入仓。主机侧登记 only，未碰设备，探针 **NO-GO** 不变。

- **判定档已登记**：[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)（99 行，SHA256 `4b4b1bbcef47e70f4c9c45f43ba139ebc80ecd214210f326e986b04901c252d9`）。执行件为 EQ-1 已登记的仓外 x86_64 dropbear/dropbearkey 2026.95（哈希复算与 EQ-1 一致），S-A+S-B 逻辑冒烟 SMK-01..09/11/12 全过、SMK-10 BLOCKED，判定上限 `SMOKE_LOGIC_ONLY`。
- **物料边界**：冒烟根新建于 `/root` 下 0700，临时钥对/host key 只在冒烟根内生成并随整目录删除；源码、产物、临时钥均不入仓、不进 initrd、不进研究包。S-B 随行 dash 与主机动态库仅为仓外冒烟构成，不登记为 stage1 物料，不证明 busybox applet 形态或 pin 件 NSS 面。
- **待回填清单更正**：EQ-2/EQ-3 判定档一项关闭；仍待 pin `pkgs.dropbear` aarch64 最终件来源/版本/开关/哈希与 S-C 身份运行登记，齐备前不是 `SMOKE_PASS_T5`，不得宣称 stage1 SSH 就绪。ACK 候选、全量 vendor/odm manifest、Mesa M0、hashtree 结果等待回填项不变；本节追加后证据登记漂移留集成批同步，R-072 不关闭。

## 14. 追加 V8（2026-12-24 并行 HD，约 12:15 Asia/Shanghai）

> 本节仅 append-only 登记 §12/HB §13 之后物料面变化，不改写 §1–§13。
> 主机侧，未碰设备/ADB/Fastboot，未刷写，未运行固件包内脚本。
> 证据等级沿用文首 A=本节实测复算 / B=既有文档纯文本核对 /
> C=源码依据 / D=未知。产物 UNVERIFIED、禁止刷写；探针 NO-GO 不变。

### 14.1 关键路径物料变化（无新增二进制物料）

- ACK 候选构建：`artifacts/kmi-candidate-2026-12-24/` 本节实查
  仍为空（A，0 项），无候选内核/symvers/protected 两表入仓；
  KMI 门未关闭，签名三选一未决、不得默认。
- 全量供给：`firmware/vendor-odm-manifest.tsv` 仍不存在（A），
  供给闭包未满足（R-070）。音频子集清单不替代全量 manifest。
- dropbear：EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY`
  （B：[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)，
  SMK-01..09/11/12 全过、SMK-10 BLOCKED，临时钥删除不入仓）；
  本节无新取源/构建，pin aarch64 最终件/`SMOKE_PASS_T5` 未关闭，
  不得宣称 SSH 就绪。§12.4/HB §13 待回填第 3 项逻辑冒烟判定档部分关闭。
- Mesa/SiPolicy：草案仍未应用/未构建，`patches/` 仍 0001–0007、
  `patches-draft/` 仍两件（A：目录列表）。
- 自写脚本：`scripts/*.py` 仍 39 个（A：计数）；逐个哈希以
  EVIDENCE_INDEX 登记为准。

### 14.2 专有 scratch 提取物（存在性更新，非新来源）

- `firmware/scratch-hashtree/super.img` 本节实查 6,763,570,688 B
  （A：stat）仍增长，hashtree 六分区复算执行中、仍 2/8，仅
  全六 `PASS_STATIC_ONLY` 才记 8/8（B）；`firmware/scratch-wifi/`
  约 5.5G（A：du）续增。均为 §7.1 同一官方样本选择性提取
  中间物，来源/许可证/不分发边界与 §7.1 一致，不构成新物料
  来源，不进研究包/公开仓库；部分文件不得作对账输入。本节
  未复算 scratch 大文件哈希（避竞读 IO），完整性登记为 D。

### 14.3 研究包与文档增量

| 物料 | 标识 | 来源/分发 | 哈希 |
|---|---|---|---|
| 研究包 `onyx-linux-research-2026-12-24.tar.gz` | 312 条目、11,214,391 B，2026-12-24 12:13:57 Asia/Shanghai 快照（B：GS 记录；条目数/大小 A 本节复算） | 本项目打包；firmware 专有内容排除（仅 5 元数据文件，无 `.ko`/`.tgz`），同卷快照不满足异地门禁；取代 §12.3 的 308 条目指针，旧包原件保留于 backups，指针以 EVIDENCE_INDEX 登记处为准 | SHA256 `cb67617600f4360cd18690bc0b5093bacd0a9db65a155c51c9b287177e1b4157`（A 本节复算） |
| `docs/STAGE_REPORT_V8_2026-12-24.md` | 154 行，汇总至 12:13 CST | 本项目文档 | SHA256 `1eb82c4f12ebed7827dcc4ee9899ec85be5cd8c8e7d907167b54cb2e41c196b8`（A） |
| `docs/BRIEFING_V8_2026-12-24.md` | 72 行一页简报 | 本项目文档 | SHA256 `5568a159ac1dd803514a5d7ff19e55f2100b1c51246a3d83324073588dae0cf0`（A） |
| `docs/audit/CONSISTENCY_V7_2026-12-24.md` | 66 行只读审计，核心路线无新冲突 | 本项目文档 | SHA256 `c77cb585f497dbb680bee7254ebd1c7c4bba7e6256ee3f1707b873625717cd69`（A） |
| `docs/nixos/DROPBEAR_EQ23_2026-12-24.md` | 99 行 EQ-2/EQ-3 逻辑冒烟记录，判定 `SMOKE_LOGIC_ONLY` | 本项目文档 | SHA256 `4b4b1bbcef47e70f4c9c45f43ba139ebc80ecd214210f326e986b04901c252d9`（A） |

快照后并行新文件（含本节）不在 312 条目包内；索引/证据登记
同步至新哈希由集成线同批完成，引用计数须带时点（R-072 不关闭）。

### 14.4 待回填清单（承 §12.4/HB §13，第 3 项部分关闭）

1. ACK 候选：命令/编译器/config 偏离/symvers 两版/protected
   两表条数与交集/签名三选一决策（§7.3–7.4）。
2. 全量 vendor/odm manifest 落地后登记供给闭包与 mdt 段对账
   （音频子集已登记于 §10.2，不替代）。
3. dropbear pin aarch64 最终件来源/哈希与 S-C 身份判定
   （EQ-2/EQ-3 逻辑冒烟判定档已登记于 §14.1）。
4. Mesa M0 决策后：回移补丁实物哈希或新 pin commit+Mesa 版本，
   及 checker 复跑结果。
5. hashtree 执行线结果（8/8 或 FAIL/INCOMPLETE 原样登记）与
   scratch 清理/保留决定。
6. ACK 树 COPYING 实读、pip lock、Binaries 许可证（§6 遗留）。

## 15. 追加 V9（2026-12-24 并行 HU，约 12:18 Asia/Shanghai）

> 本节仅 append-only 登记 §14 之后物料面变化，不改写 §1–§14。
> 主机侧，未碰设备/ADB/Fastboot，未刷写，未运行固件包内脚本。
> 证据等级沿用文首 A=本节实测复算 / B=既有文档纯文本核对 /
> C=源码依据 / D=未知。产物 UNVERIFIED、禁止刷写；探针 NO-GO 不变。

### 15.1 关键路径物料变化（无新增二进制物料）

- ACK 候选构建：`artifacts/kmi-candidate-2026-12-24/` 本节实查
  仍为空（A，0 项），无候选内核/symvers/protected 两表入仓；
  KMI 门未关闭，签名三选一未决、不得默认。
- 全量供给：`firmware/vendor-odm-manifest.tsv` 仍不存在（A），
  供给闭包未满足（R-070）。音频子集清单不替代全量 manifest。
- dropbear：EQ-2/EQ-3 逻辑面关闭至上限 `SMOKE_LOGIC_ONLY`
  （B：[DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)，
  SMK-01..09/11/12 全过、SMK-10 BLOCKED，临时钥删除不入仓）；
  本节无新取源/构建，pin aarch64 最终件/`SMOKE_PASS_T5` 未关闭，
  不得宣称 SSH 就绪。§14.4 待回填第 3 项逻辑冒烟判定档部分关闭。
- Mesa/SiPolicy：草案仍未应用/未构建，`patches/` 仍 0001–0007、
  `patches-draft/` 仍两件（A：目录列表）。
- 自写脚本：`scripts/*.py` 本节实查 40 个（A：计数；§14 登记
  39 个，并行新增 1 个未在本节逐件登记）；逐个哈希以
  EVIDENCE_INDEX 登记为准。

### 15.2 专有 scratch 提取物（存在性更新，非新来源）

- `firmware/scratch-hashtree/super.img` 本节实查 8,561,346,048 B
  （A：stat）仍增长，hashtree 六分区复算执行中、仍 2/8，仅
  全六 `PASS_STATIC_ONLY` 才记 8/8（B）。为 §7.1 同一官方样本
  选择性提取中间物，来源/许可证/不分发边界与 §7.1 一致，
  不构成新物料来源，不进研究包/公开仓库；部分文件不得作
  对账输入。本节未复算 scratch 大文件哈希（避竞读 IO），
  完整性登记为 D。

### 15.3 研究包与文档增量

| 物料 | 标识 | 来源/分发 | 哈希 |
|---|---|---|---|
| 研究包 `onyx-linux-research-2026-12-24.tar.gz` | 316 条目、11,176,820 B，2026-12-24 12:16:13 Asia/Shanghai 快照（B：HG 记录；大小 A 本节复算） | 本项目打包；firmware 专有内容排除（仅 5 元数据文件，无 `.ko`/`.tgz`），同卷快照不满足异地门禁；取代 §14.3 的 312 条目指针，旧包原件保留于 backups，指针以 EVIDENCE_INDEX 登记处为准 | SHA256 `d59e4ca927afac78c90f4704b12ed5316ffd63b76503dbab26ff6791f8cfcd20`（A 本节复算） |
| `docs/STAGE_REPORT_V9_2026-12-24.md` | 160 行，汇总至 12:15 CST | 本项目文档 | SHA256 `b1734c711be4de2ee69abdb419b4c2eba2b217b33bd769e98e29ca5aea20e830`（A） |
| `docs/BRIEFING_V9_2026-12-24.md` | 78 行一页简报 | 本项目文档 | SHA256 `f3096a45ca40dfdb20fa3609c2a988bb79075c052474f6b4d98d995bc84ded9f`（A） |
| `docs/audit/CONSISTENCY_V8_2026-12-24.md` | 65 行只读审计，核心路线无新冲突 | 本项目文档 | SHA256 `4d6f11ec8db7f002333d1b9b990a7aff557679b01b380b25e9f3845dccceb215`（A） |
| `docs/nixos/DROPBEAR_EQ23_2026-12-24.md` | 99 行 EQ-2/EQ-3 逻辑冒烟记录，判定 `SMOKE_LOGIC_ONLY` | 本项目文档 | SHA256 `4b4b1bbcef47e70f4c9c45f43ba139ebc80ecd214210f326e986b04901c252d9`（A，承 §14.3） |

快照后并行新文件（含本节）不在 316 条目包内；索引/证据登记
同步至新哈希由集成线同批完成，引用计数须带时点（R-072 不关闭）。

### 15.4 待回填清单（承 §14.4，第 3 项部分关闭）

1. ACK 候选：命令/编译器/config 偏离/symvers 两版/protected
   两表条数与交集/签名三选一决策（§7.3–7.4）。
2. 全量 vendor/odm manifest 落地后登记供给闭包与 mdt 段对账
   （音频子集已登记于 §10.2，不替代）。
3. dropbear pin aarch64 最终件来源/哈希与 S-C 身份判定
   （EQ-2/EQ-3 逻辑冒烟判定档已登记于 §15.1）。
4. Mesa M0 决策后：回移补丁实物哈希或新 pin commit+Mesa 版本，
   及 checker 复跑结果。
5. hashtree 执行线结果（8/8 或 FAIL/INCOMPLETE 原样登记）与
   scratch 清理/保留决定。
6. ACK 树 COPYING 实读、pip lock、Binaries 许可证（§6 遗留）。

## 16. 并行 ID：全量 vendor/odm manifest 物料登记（append-only，约 12:19 CST）

> 本节为追加登记，不改写 §15 及上方历史；§15.4 待回填第 2 项「全量 manifest 落地后登记」中 manifest 本体部分关闭，供给闭包/mdt 对账部分未关闭。主机侧登记 only，未碰设备；专有内容未转录、未打包分发。

| 物料 | 标识 | 来源/分发 | 哈希 |
|---|---|---|---|
| `firmware/vendor-odm-manifest.tsv` | 719,991 B、6,196 行（表头+6,195 条：vendor_a 4,033 / odm_a 2,162；file 5,495/dir 385/symlink 315），schema `source/path/size/sha256/link_target/type` | GI 由官方同版本样本 vendor_a/odm_a EROFS 只读提取生成，提取树已清理；是否入研究包待集成线定版 | SHA256 `ee15659fce080285d6e5772231dcba29b0cd1641f8138d7b8f165c73c132e3ae`（本线复算） |
| `firmware/vendor-odm-manifest.json` | 汇总（计数/类型/跨源同路径 18、哈希不一致 14） | 同上 | SHA256 `425bd94091adf1779b1ef6fd4fb72719eada001aa169d2c855531c5a3bd6b7bf`（本线复算） |
| `docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md` | GI 专题（输入/计数/分叉/抽查/边界） | 本项目文档 | SHA256 `ca88f073b2615e2515341c380458a4f0c7bf42da5e7a0bce16a45599efc05db3`（本线复算） |

- 全量 `firmware/vendor-odm-manifest.tsv` 已落盘（GI，约 12:19 CST 本线复算）：719,991 B、6,196 行（表头+6,195 条），SHA256 `ee15659fce080285d6e5772231dcba29b0cd1641f8138d7b8f165c73c132e3ae`；`vendor_a` 4,033 条（file 3,505/dir 225/symlink 303）、`odm_a` 2,162 条（file 1,990/dir 160/symlink 12），合计 file 5,495/dir 385/symlink 315。汇总 `firmware/vendor-odm-manifest.json` SHA256 `425bd94091adf1779b1ef6fd4fb72719eada001aa169d2c855531c5a3bd6b7bf`，专题 [VENDOR_ODM_MANIFEST_2026-12-24.md](docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md) SHA256 `ca88f073b2615e2515341c380458a4f0c7bf42da5e7a0bce16a45599efc05db3`。音频子清单 370/370 命中且 size+哈希一致、被全量覆盖；跨源同路径 file 18 个、14 个哈希不一致，取舍须逐项登记、禁止默认 odm 覆盖。抽查在表：`gen80600_gmu.bin`、`aw882xx_acf.bin`、`sipa.bin`、wcn7750 ini；不在 vendor/odm 表内：`bd_o10u.elf`、`ornbtfw10.mbn`/`ornnv10.bin`、任何 `hmt*`（`bt_firmware/` 空目录），供给应在独立镜像/persist，不得宣称 MISSING。
- **manifest 存在 ≠ 供给闭包，R-070 不关闭**：369 token 需求求交分类、NON-HLOS/BTFM/MODEM-FW/dspso 独立镜像成员清单、`.mdt` 分段枚举、反向表、AW PID/面板双供/bd 区域三处分叉定版均未做；供给存在 ≠ 运行时加载成功。候选目录本线实查仍空（0 项），无 symvers/protected 两表，不预称 KMI、签名三选一不得默认；hashtree 执行中仍记 2/8，仅全六 `PASS_STATIC_ONLY` 记 8/8，FEC 未验；dropbear 仍上限 `SMOKE_LOGIC_ONLY`。三道未跨之门不变，②★备份+异地仍为当前唯一需用户拍板项；探针 NO-GO、UNVERIFIED 禁止刷写、R-001 纪律不变。本节不授权任何设备动作；并行追加将致证据登记漂移（R-072 不关闭），须集成批同批同步，manifest 是否入研究包由集成线定版（专有内容未转录、未打包分发）。

## 17. 追加 V10（2026-12-24 并行 IM，约 12:21 Asia/Shanghai）

> 本节仅 append-only 登记 §16 之后物料面变化，不改写 §1–§16。
> 主机侧，未碰设备/ADB/Fastboot，未刷写，未运行固件包内脚本。
> 证据等级沿用文首 A=本节实测复算 / B=既有文档纯文本核对 /
> C=源码依据 / D=未知。产物 UNVERIFIED、禁止刷写；探针 NO-GO 不变。

### 17.1 关键路径物料变化（无新增二进制物料）

- ACK 候选构建：`artifacts/kmi-candidate-2026-12-24/` 本节实查
  仍为空（A，0 项），无候选内核/symvers/protected 两表入仓；
  KMI 门未关闭，签名三选一未决、不得默认。
- 全量供给：`firmware/vendor-odm-manifest.tsv` 已落盘（A 本节
  复算 719,991 B、SHA256 `ee15659f…e3ae`，§16 已登记本体）；
  但 369 token 求交、独立镜像成员清单、`.mdt` 枚举、反向表
  未做，供给闭包未满足（R-070 不关闭），manifest 存在 ≠ 闭包。
- dropbear：上限仍 `SMOKE_LOGIC_ONLY`（B，§15.1），本节无新
  取源/构建，pin aarch64 最终件/`SMOKE_PASS_T5` 未关闭，
  不得宣称 SSH 就绪。
- Mesa/SiPolicy：草案仍未应用/未构建，`patches/` 仍 0001–0007、
  `patches-draft/` 仍两件（A：目录列表）。
- 自写脚本：`scripts/*.py` 本节实查 40 个（A：计数，与 §15
  一致）；逐个哈希以 EVIDENCE_INDEX 登记为准。

### 17.2 专有 scratch 提取物（存在性更新，非新来源）

- `firmware/scratch-hashtree/super.img` 本节实查 10,193,028,608 B
  （A：stat）仍增长，hashtree 六分区复算执行中、仍 2/8，仅
  全六 `PASS_STATIC_ONLY` 才记 8/8（B）。为 §7.1 同一官方样本
  选择性提取中间物，来源/许可证/不分发边界与 §7.1 一致，
  不构成新物料来源，不进研究包/公开仓库；部分文件不得作
  对账输入。本节未复算 scratch 大文件哈希（避竞读 IO），
  完整性登记为 D。

### 17.3 研究包与文档增量

| 物料 | 标识 | 来源/分发 | 哈希 |
|---|---|---|---|
| 研究包 `onyx-linux-research-2026-12-24.tar.gz` | 324 条目、11,248,506 B，2026-12-24 12:19:30 Asia/Shanghai 快照（B：HX 记录；大小/条目 A 本节复算） | 本项目打包，原子落盘；firmware 专有内容排除（仅 5 元数据文件，无 `.ko`/`.tgz`，manifest 本体未入包），同卷快照不满足异地门禁；取代 §15.3 的 316 条目指针，旧包原件保留于 backups，指针以 EVIDENCE_INDEX 登记处为准 | SHA256 `468ad3e59e6e048b37ee2874203bf749199fcfecbffa3d280c7b68a772822e98`（A 本节复算） |
| `docs/STAGE_REPORT_V12_2026-12-24.md` | 151 行，汇总至约 12:20 CST | 本项目文档 | SHA256 `25fdcf74e0d3f295d3a290e60c92eb5aff072ede070572d9a933a289cf9095c4`（A） |
| `docs/BRIEFING_V12_2026-12-24.md` | 80 行一页简报 | 本项目文档 | SHA256 `cd4414aaabb2086c4030be2f1df37f90118d2e817c6db30af4469c505c7f3dec`（A） |
| `docs/audit/CONSISTENCY_V10_2026-12-24.md` | 65 行只读审计，核心路线无新冲突 | 本项目文档 | SHA256 `876ef168e040e5e66fe7cab8d3e170c390ba1ff01100ff92d789f4c8a4177f0c`（A） |

快照后并行新文件（含本节）不在 324 条目包内；索引/证据登记
同步至新哈希已由 IF 同批完成（约 12:21 CST 55/0/1），并行
续改仍可再漂移，引用计数须带时点（R-072 不关闭）。

### 17.4 待回填清单（承 §15.4，第 2 项本体已登记、闭包未关闭）

1. ACK 候选：命令/编译器/config 偏离/symvers 两版/protected
   两表条数与交集/签名三选一决策（§7.3–7.4）。
2. 供给闭包：369 token 求交、独立镜像成员清单、`.mdt` 分段
   对账、反向表（manifest 本体已登记于 §16，不替代闭包）。
3. dropbear pin aarch64 最终件来源/哈希与 S-C 身份判定
   （EQ-2/EQ-3 逻辑冒烟判定档已登记于 §15.1）。
4. Mesa M0 决策后：回移补丁实物哈希或新 pin commit+Mesa 版本，
   及 checker 复跑结果。
5. hashtree 执行线结果（8/8 或 FAIL/INCOMPLETE 原样登记）与
   scratch 清理/保留决定。
6. ACK 树 COPYING 实读、pip lock、Binaries 许可证（§6 遗留）。

## 18. 2026-12-24 并行 JE：SBOM V11（append-only，约 12:24 CST）

> 本节为追加当前口径，不改写上方历史正文；与 §17（IM V10）冲突时
> 以本节为准。主机侧登记 only，未碰设备、未刷写；无新二进制物料
> 取源/构建。全部产物仍 UNVERIFIED、禁止刷写；探针 NO-GO、三道
> 未跨之门不变。V10 后唯一实质增量为 369 token 供给对账完成
> （判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED`，供给仍未闭包）。

### 18.1 既有物料状态增量

- ACK 候选：本节实查 `artifacts/kmi-candidate-2026-12-24/` 仍空
  （0 项，A：目录列表），无 symvers/protected 两表，不预称 KMI，
  签名三选一不得默认（R-064 残余高不变）。
- 固件供给：全量 manifest 本节复算 719,991 B、6,196 行、SHA256
  `ee15659fce080285d6e5772231dcba29b0cd1641f8138d7b8f165c73c132e3ae`
  （A）；369 token 对账六类闭合（SUPPLIED 23 / AMBIG 0 /
  MISSING 323 / TEMPLATE-INST 10 / PERSIST-ONLY 2 / OUT-OF-SCOPE
  11，onyx 子集 11/1/37，27 件预期独立镜像不得宣称真缺失，
  aw882xx PID monitor 八件全无为新未决），反向表命中 54、
  未命中 302（B：对账专题登记）。独立镜像成员清单+重跑求交、
  `.mdt` 枚举、PID 供给源、RTP 映射、三处分叉未做，供给闭包
  未满足（R-070 不关闭），对账完成 ≠ 闭包，供给存在 ≠ 运行时加载。
- dropbear：上限仍 `SMOKE_LOGIC_ONLY`（B，§15.1），本节无新
  取源/构建，pin aarch64 最终件/`SMOKE_PASS_T5` 未关闭，
  不得宣称 SSH 就绪。
- Mesa/SiPolicy：草案仍未应用/未构建，`patches/` 仍 0001–0007、
  `patches-draft/` 仍两件（承 §17.1，本节未复查目录）。
- 自写脚本：`scripts/*.py` 本节实查 41 个（A：计数，新增
  `scripts/intersect-firmware-manifest.py`）；逐个哈希以
  EVIDENCE_INDEX 登记为准。

### 18.2 专有 scratch 提取物（存在性更新，非新来源）

- `firmware/scratch-hashtree/super.img` 本节实查 10,196,658,420 B
  （A：stat），大小短时稳定但无全六结果登记，hashtree 仍 2/8，
  仅全六 `PASS_STATIC_ONLY` 才记 8/8（B）。为 §7.1 同一官方样本
  选择性提取中间物，来源/许可证/不分发边界与 §7.1 一致，
  不构成新物料来源，不进研究包/公开仓库；部分文件不得作
  对账输入。本节未复算 scratch 大文件哈希（避竞读 IO），
  完整性登记为 D。
- 对账三件位于 `firmware/` 下（专有目录内元数据）：正表
  `firmware-intersection.tsv` 370 行 SHA256
  `b2bf095bd82aaa4f0c7df228b8955d94db721e511cced495d2662017aa5e5ce1`、
  反向表 `firmware-intersection-reverse.tsv` 303 行 SHA256
  `26fe14786bc3aa9c6b107576dc665da9af2e6a101bab2d8982baca5f54d66caf`、
  汇总 `firmware-intersection.json` SHA256
  `60f959e110e643662cfb3e0f8e261b301f81040349508baeee8572959b70cbdd`
  （A 本节复算）；未入研究包，是否入包待集成线定版，专有内容
  未转录分发。

### 18.3 研究包与文档增量

| 物料 | 标识 | 来源/分发 | 哈希 |
|---|---|---|---|
| 研究包 `onyx-linux-research-2026-12-24.tar.gz` | 329 条目、11,280,999 B，2026-12-24 12:22:30 Asia/Shanghai 快照（B：IO 记录；大小/条目 A 本节复算） | 本项目打包，原子落盘；firmware 专有内容排除（仅 5 元数据文件，无 `.ko`/`.tgz`，manifest/对账本体未入包），同卷快照不满足异地门禁；取代 §17.3 的 324 条目指针，旧包原件保留于 backups，指针以 EVIDENCE_INDEX 登记处为准 | SHA256 `2940ef8947ba8be3e080b074ba4b4b2f9129516a369332032526869b25735f85`（A 本节复算） |
| `docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md` | 141 行，369 token 对账专题，判定 `INTERSECTION_DONE_SUPPLY_UNCLOSED` | 本项目文档 | SHA256 `5a733798997d02c9283ee78b4e2cb9e6caa54fa05f42e13780e84ab920f8d806`（A） |
| `scripts/intersect-firmware-manifest.py` | 424 行，对账脚本（合成自测覆盖六类+反向表+坏输入拒绝 PASS，B） | 本项目脚本 | SHA256 `8a329a1398ce77aef6090d28ed74f4ef81cea5e763c81d497380dd9037b5649c`（A） |
| `docs/STAGE_REPORT_V14_2026-12-24.md` | 164 行，汇总至约 12:23 CST | 本项目文档 | SHA256 `2d30964539e402219870d22fce68aa1342670b92d416c0515610ccbbfc0a4ea4`（A） |
| `docs/BRIEFING_V14_2026-12-24.md` | 83 行一页简报 | 本项目文档 | SHA256 `672d18dcb88ba59a81101e63b3e03dd22fa92b254c99f63ed5b80d1cbb76a409`（A） |
| `docs/audit/CONSISTENCY_V13_2026-12-24.md` | 65 行只读审计，核心路线无新冲突 | 本项目文档 | SHA256 `45adf84ac6e6fdd5b8479f7b1702deb98041c8ab237c96f6129c8346eff63aff`（A） |

快照后并行新文件（含对账专题与本节）不在 329 条目包内；回归
现行口径 IE 约 12:21–12:22 CST 全套实跑 80/0/9、链接 1298/0
（9 SKIP 不折入），证据哈希约 12:23 CST 同步窗口 55/0/1，
并行续改仍可再漂移，引用计数须带时点（R-072 不关闭）。

### 18.4 待回填清单（承 §17.4，第 2 项对账/反向表已登记、闭包未关闭）

1. ACK 候选：命令/编译器/config 偏离/symvers 两版/protected
   两表条数与交集/签名三选一决策（§7.3–7.4）。
2. 供给闭包余项：独立镜像成员清单+重跑求交、`.mdt` 分段
   对账、PID monitor 供给源、RTP 映射证明、三处分叉定版
   （369 求交与反向表已登记于 §18.1–18.2，不替代闭包）。
3. dropbear pin aarch64 最终件来源/哈希与 S-C 身份判定
   （EQ-2/EQ-3 逻辑冒烟判定档已登记于 §15.1）。
4. Mesa M0 决策后：回移补丁实物哈希或新 pin commit+Mesa 版本，
   及 checker 复跑结果。
5. hashtree 执行线结果（8/8 或 FAIL/INCOMPLETE 原样登记）与
   scratch 清理/保留决定。
6. ACK 树 COPYING 实读、pip lock、Binaries 许可证（§6 遗留）。

## 19. 2026-12-24 并行 MN：SBOM V12（append-only，约 12:47 CST）

> 本节为追加当前口径，不改写上方历史正文；与 §18（JE V11）
> 冲突时以本节为准。主机侧登记 only，未碰设备、未刷写。
> 全部产物仍 UNVERIFIED、禁止刷写；探针 NO-GO、三道未跨之门
> 不变。依据：[阶段报告 V21](docs/STAGE_REPORT_V21_2026-12-24.md)、
> [简报 V21](docs/BRIEFING_V21_2026-12-24.md)、
> [一致性审计 V19](docs/audit/CONSISTENCY_V19_2026-12-24.md)。

### 19.1 既有物料状态增量

- ACK 候选：本节实查 `artifacts/kmi-candidate-2026-12-24/` 仍空
  （0 项，A：目录列表），无 symvers/protected 两表，不预称 KMI，
  签名三选一不得默认（R-064 残余高不变）。
- hashtree：真实六分区 + 回归两分区全部 PASS、全量
  `PASS_STATIC_ONLY` exit 0，样本内部 **8/8**、G-D5 hashtree
  部分关闭（B：[EC 结果](docs/recovery/HASHTREE_EXEC_RESULT_2026-12-24.md)，
  LT 已回填恢复侧）。**FEC 未验**（`fec_verified=false`，合成
  实现不替代真实复算），包内 CRC/MD5 清单另一半未关闭，
  G-D5 不整体关闭；只证同版本官方样本内部自洽。专有 scratch
  `super.img` 不进研究包/公开仓库，保留/清理决定待定。
- 固件供给：六源合并求交 SUPPLIED 48 / AMBIG 2 / MISSING 296，
  ACF 内嵌改判 SUPPLIED-EMBEDDED 8 后 MISSING **288**
  （48/2/8/288/10/2/11），onyx 子集 27/2/1/8/**11**
  （B：[合并求交](docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md)
  及 LZ 改判）。R-070 推进至 **6/7 仍未满足**；供给存在 ≠
  运行时加载，manifest/对账表本体入包口径仍待显式定版，
  专有内容不打包不分发。
- Nix/dropbear：便携 Nix 2.36.1 已落地并求值成功
  （B：[KV](docs/nixos/NIX_ACQUISITION_KV_2026-12-24.md)），
  `tools/nix-kv/` 为本地工具树、**不进研究包**；pin 内
  dropbear 求值 **2026.95 达标**（attr
  `legacyPackages.aarch64-linux.dropbear`），busybox 1.37.0、
  systemd 262.2、mesa 26.3.3（B：[ME 求值](docs/nixos/FLAKE_LOCK_EVAL_ME_2026-12-24.md)）。
  求值 ≠ 产物获取：可写 store xattr 方案、A2 获取、S-C 身份
  未闭合，上限仍 `SMOKE_LOGIC_ONLY`、T5 未关闭、空钥
  fail-closed 不变，不得宣称 SSH 就绪。
- Mesa/SiPolicy/btqca：`patches-draft/` 本节实查三件
  （`mesa-825-backport.md`、`sipolicy-callback.md`、
  `btqca-wcn7750-orn.md`，A：目录列表），均未应用/未构建；
  Mesa 路径 B 当前无可升目标、M0 未拍板，不代选。
- 自写脚本：`scripts/*.py` 本节实查 58 个（A：计数）；逐个
  哈希以 EVIDENCE_INDEX 登记为准。

### 19.2 研究包与文档增量

| 物料 | 标识 | 来源/分发 | 哈希 |
|---|---|---|---|
| 研究包 `onyx-linux-research-2026-12-24.tar.gz` | 402 条目、11,523,076 B，2026-12-24 12:42:59 Asia/Shanghai 快照（B：LS 记录；大小/条目 A 本节复算） | 本项目打包，原子落盘，解包 402/402 OK；专有 `firmware/` 排除（仅 5 元数据文件，无 `.ko`/`.tgz`，manifest/对账本体未入包）、`tools/` 排除；同卷快照不满足异地门禁；取代 §18.3 的 329 条目指针，旧包原件保留于 backups，指针以 EVIDENCE_INDEX 登记处为准 | SHA256 `8aef23df70ad3b5bdf593c6f7fe907f6fda4a34938e1a317c3d59971beb4dd73`（A 本节复算） |
| `nixos/flake.lock` | 593 B，lock v7，nixpkgs rev 与 flake pin 逐字相同 | 本项目文件（ME 审查落仓） | SHA256 `4495f1807a6fdc6505ef04b501f2b1f5b6ee5eca79713e48dcef69dd5c9b965f`（A） |
| `docs/STAGE_REPORT_V21_2026-12-24.md` | 190 行，汇总至约 12:44 CST | 本项目文档 | SHA256 `63a91d48f3c3bc71499deb89ff89878202bc5164b6dbb17270407f4be2574899`（A） |
| `docs/BRIEFING_V21_2026-12-24.md` | 88 行一页简报 | 本项目文档 | SHA256 `17b3010b1b9dbaa48059f59424dd253eb5db112fe31911a940bd7d7f91f7261c`（A） |
| `docs/audit/CONSISTENCY_V19_2026-12-24.md` | 66 行只读审计，核心路线无新冲突 | 本项目文档 | SHA256 `d1bf18b2978d79d80349c6d3d2ba31805664bf90553cbbd3fd51de347a74f071`（A） |

快照后并行新文件（含本节）不在 402 条目包内；回归现行口径
KT 全套实跑 **87 pass / 0 fail / 10 skip**、链接 1632/0
（10 SKIP 不折入，env:nix SKIP 系回归未接 KV 路径），证据
哈希 MC 约 12:45 CST 同步后 57/0/1；并行续改仍可再漂移，
引用计数须带时点（R-072 不关闭）。

### 19.3 待回填清单（承 §18.4，hashtree 结果已登记）

1. ACK 候选：命令/编译器/config 偏离/symvers 两版/protected
   两表条数与交集/签名三选一决策（§7.3–7.4）。
2. 供给闭包余项：子集 MISSING 11 去向、RTP 映射证明、
   AMBIG/bd/面板分叉定版、`.mdt` 完整性、`/lib/firmware`
   布局、manifest/对账表入包口径（合并求交与 EMBEDDED
   改判已登记于 §19.1，不替代闭包）。
3. dropbear pin aarch64 最终件来源/哈希与 S-C 身份判定
   （pin 版本求值已登记于 §19.1，产物未获取）。
4. Mesa M0 决策后：回移补丁实物哈希或新 pin commit+Mesa 版本，
   及 checker 复跑结果。
5. FEC 真实复算结果、包内 CRC/MD5 清单核查结果与 scratch
   清理/保留决定（hashtree 8/8 已登记于 §19.1）。
6. ACK 树 COPYING 实读、pip lock、Binaries 许可证（§6 遗留）。

## 20. 2026-12-24 并行 NH：SBOM V13（append-only，约 13:01 CST）

> 本节为追加当前口径，不改写上方历史正文；与 §19（MN V12）
> 冲突时以本节为准。主机侧登记 only，未碰设备、未刷写。
> 全部产物仍 UNVERIFIED、禁止刷写；探针 NO-GO、三道未跨之门
> 不变。依据：[阶段报告 V23](docs/STAGE_REPORT_V23_2026-12-24.md)、
> [简报 V23](docs/BRIEFING_V23_2026-12-24.md)、
> [一致性审计 V20](docs/audit/CONSISTENCY_V20_2026-12-24.md)。

### 20.1 既有物料状态增量

- ACK 候选：本节实查 `artifacts/kmi-candidate-2026-12-24/` 仍空
  （0 项，A：目录列表），无 symvers/protected 两表，不预称 KMI，
  签名三选一不得默认（R-064 残余高不变）。
- Nix 链（取代 §19.1「产物未获取/S-C/T5 未关闭」口径）：
  MD tmpfs 会话 store 定版（`tools/nix-kv/` 本地工具树不进
  研究包）；MO dropbear A2 substitute 本体成功，pin aarch64
  **2026.95** 身份 manifest 落
  `artifacts/dropbear-pin-2026-12-24-UNVERIFIED/`（closure/src-tree
  按 MO 口径不进研究包），manifest 本节复算 SHA256
  `46ae38629d0ee4c7cb34376032dcf1f20b858d5cd277e28432dbfa37577db15c`
  （含 ND 回填 runtime 断言）；MU 静态 busybox 1.37.0 已获取、
  applet 并集 15/15，产物
  `artifacts/busybox-static-pin-2026-12-24-UNVERIFIED/` 不进研究包；
  MX qemu-aarch64（`tools/qemu-mx/`，不进研究包）目标件冒烟
  busybox 全过、aarch64 dropbear+ash 回环登录成功错钥拒绝；
  ND 裁定 **`SMOKE_PASS_T5`**（身份
  `SC_IDENTITY_READY_RUNTIME_ASSERTED`，B：
  [T5 裁定](docs/nixos/DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md)）。
  边界：T5 ≠ stage1 SSH 就绪，真实唯一钥源（用户动作）、
  T4 derivation、reproducibility（A5）未跑、qemu 不证
  ACK/gadget/NSS，空钥 fail-closed 不变。
- 打包器：MV 默认 require 钥关闭 MT 无钥镜像残余，自测 79/79；
  `scripts/package-probe-image.py` 1693 行，本节复算 SHA256
  `d3ec2b607f35f9ce642fc1ab7d4df23238afbd48c8d565a38e7a199d2670224a`。
  MR：`lsm=` 默认净效果禁用 SELinux 待拍板（A/B/C 未代选，
  NB 已入决策队列），`root=fstab` 与探针 cmdline 分线。
- 固件供给：LQ mdt 在表七集完整、三集零供给未决；
  R-070 仍 **6/7 未满足**（承 §19.1 的 48/2/8/288 口径），
  供给存在 ≠ 运行时加载，manifest/对账表入包口径待定版，
  专有内容不打包不分发。
- hashtree/FEC：承 §19.1，样本内部 8/8、G-D5 hashtree 部分
  关闭；**FEC 未验**、包内 CRC/MD5 半未关闭，G-D5 不整体关闭。
- Mesa/SiPolicy/btqca 草案均未应用/未构建不变；Mesa M0、
  SiPolicy A/B、pstore 三选一、LSM A/B/C 均未拍板，不代选。
- 自写脚本：`scripts/*.py` 本节实查 59 个（A：计数）；
  逐个哈希以 EVIDENCE_INDEX 登记为准。

### 20.2 研究包与文档增量

| 物料 | 标识 | 来源/分发 | 哈希 |
|---|---|---|---|
| 研究包 `onyx-linux-research-2026-12-24.tar.gz` | 429 条目、11,576,456 B，2026-12-24 12:58:03 Asia/Shanghai 快照（B：MZ 记录；大小/条目 A 本节复算） | 本项目打包，原子落盘，解包 429/429 OK；专有 `firmware/` 排除（仅 5 元数据文件，无 `.ko`/`.tgz`）、`tools/`（含 nix-kv/qemu-mx）排除、dropbear/busybox pin 产物树排除；同卷快照不满足异地门禁；取代 §19.2 的 402 条目指针，旧包原件保留于 backups，指针以 EVIDENCE_INDEX 登记处为准 | SHA256 `272fd0cc07b0b5b0df20593078934d4cd8b8ab34a83b5164320caec1d3b667d8`（A 本节复算） |
| `docs/STAGE_REPORT_V23_2026-12-24.md` | 204 行，汇总至约 13:00 CST | 本项目文档 | SHA256 `8f489d142aae57fe615210366e9f245403a9b9dd80174e5717fb6f8e4e0e25a0`（A） |
| `docs/BRIEFING_V23_2026-12-24.md` | 84 行一页简报 | 本项目文档 | SHA256 `b3ff43fae08297ccff56e3b22ac3b0b9aefc2e74605bb91975a600165e7f5f30`（A） |
| `docs/audit/CONSISTENCY_V20_2026-12-24.md` | 67 行只读审计，核心路线无新冲突 | 本项目文档 | SHA256 `a332068d2b0dac90f5d30cfa6025f75fdf97c606efbff0370e25a0f7b47ddc0e`（A） |
| `docs/nixos/DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md` | 111 行，裁定 `SMOKE_PASS_T5` | 本项目文档 | SHA256 `97d4a3097fe6a0d9ef6eb85ec6c44854fb8e988a64178d4160bfba73247fc962`（A） |
| `docs/nixos/QEMU_AARCH64_SMOKE_MX_2026-12-24.md` | 112 行，qemu 目标件冒烟 | 本项目文档 | SHA256 `e70f11e1af406d499055a7ce35c104be0bcf19f5b87ce8ebbb31493c2722547f`（A） |

快照后并行新文件（含本节）不在 429 条目包内；回归现行口径
LV/MS 全套实跑 **99 pass / 0 fail / 14 skip**（14 SKIP 不折入），
证据哈希 NC 约 13:00 CST 同步后 57/0/1；并行续改仍可再漂移，
引用计数须带时点（R-072 不关闭）。

### 20.3 待回填清单（承 §19.3，dropbear S-C/T5 已登记）

1. ACK 候选：命令/编译器/config 偏离/symvers 两版/protected
   两表条数与交集/签名三选一决策（§7.3–7.4）。
2. 供给闭包余项：子集 MISSING 11 去向、RTP 映射证明、
   AMBIG/bd/面板分叉定版、`/lib/firmware` 布局、
   manifest/对账表入包口径（mdt 七集完整已登记于 §20.1，
   不替代闭包）。
3. 真实唯一钥源注入、T4 derivation、dropbear A5
   reproducibility（T5 裁定已登记于 §20.1）。
4. Mesa M0 决策后：回移补丁实物哈希或新 pin commit+Mesa 版本，
   及 checker 复跑结果。
5. FEC 真实复算结果、包内 CRC/MD5 清单核查结果与 scratch
   清理/保留决定（hashtree 8/8 已登记于 §19.1）。
6. ACK 树 COPYING 实读、pip lock、Binaries 许可证（§6 遗留）。

## 2026-12-24 并行 NM：T5/FEC 口径回填（append-only，约 13:05 CST）

> 本节为追加当前口径，不改写上方历史；与上方「非
> `SMOKE_PASS_T5`、runtime 未跑、busybox 语法未实跑」
> 及「FEC 未验/只登记哈希」表述冲突时以本节为准。
> 主机侧登记 only，未碰设备。依据一致性 V21
> V21-05/V21-06：[CONSISTENCY_V21_2026-12-24.md](docs/audit/CONSISTENCY_V21_2026-12-24.md)。

- **T5 通过（MX/ND，取代 NB 段登录链口径）**：MX 以
  qemu-aarch64 实跑 MU 静态 busybox 目标件（`--list`、
  `grep -E`、`od -An -tx1`、隔离 netns 内 `ip` 配置+
  回读全过）与 MO pin dropbear 2026.95 aarch64 目标件
  （`-V`/`-h` 含 `-D` 等必需旗标、server+dbclient+
  busybox ash 回环登录成功、错钥拒绝）；ND 按 EK §6
  裁定 **`SMOKE_PASS_T5`**，身份升级为
  `SC_IDENTITY_READY_RUNTIME_ASSERTED`（A4 已回填）。
  依据 [QEMU_AARCH64_SMOKE_MX_2026-12-24.md](docs/nixos/QEMU_AARCH64_SMOKE_MX_2026-12-24.md)、
  [DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md](docs/nixos/DROPBEAR_T5_ADJUDICATION_ND_2026-12-24.md)。
- **T5 边界不变**：无单次运行在 aarch64 目标件跑完
  SMK 全矩阵（权限负例/双钥/`command=` 在 x86 同版本件
  完成，等价性靠同版本+src 967/967 逐文件相同）；
  qemu-user 不证 ACK 内核/vendor 模块/UDC/gadget/NSS/
  devtmpfs/熵源；reproducibility（A5）仍 not-run；
  SMK-10 sk 仍 BLOCKED。**T5 ≠ stage1 SSH 就绪**：
  真实唯一钥源（用户动作）、T4 derivation、闭包裁剪/
  32 MiB 对照、设备通道均未关闭，空钥 fail-closed 不变。
  R-071 版本门子项关闭、残余降为运行时面（见
  RISK_REGISTER NM 节），不新增风险编号。
- **FEC 抽样级实证（LX/NJ，取代「FEC 未验」口径）**：
  8 分区全部 `PASS_SAMPLED_ONLY`，合计 **32,836 /
  40,001,536 码字 parity 逐字节一致、零 mismatch**，
  每分区 FEC 哈希与 EC checkpoint 8/8 相等（输入绑定）。
  依据 [AVB_FEC_SAMPLED_LX_2026-12-24.md](docs/recovery/AVB_FEC_SAMPLED_LX_2026-12-24.md)。
  边界：`fec_verified=false` 不变、未抽 99.92% 未验证、
  纠错恢复未演练、全量验证需向量化/C 决策；G-D5
  hashtree 部分关闭、FEC 仅抽样级、CRC/MD5 半以 LU
  判定为准，**G-D5 不整体关闭**，不证信任根/U1/ARB/可刷。
- 三道未跨之门不变：① 候选 symvers CRC + protected
  交集（本节实查 `artifacts/kmi-candidate-2026-12-24/`
  仍空 0 项，不预称 KMI、签名三选一不得默认）；
  ② ★备份整镜像 + 异地快照（当前唯一需用户拍板主项，
  研究包 MZ 429 条目同卷快照不满足异地）；③ 绑镜像
  哈希的探针单独授权。探针 **NO-GO**、全部产物
  UNVERIFIED 禁止刷写不变；本节不授权任何设备动作，
  本次追加致证据登记漂移、R-072 不关闭。

## 2026-12-25 今晨口径回填（V23 修复，append-only）

FAIL-5 已用官方 clang r510928 清零（3905/3905、kmi-check 6344/6344）；探针 UKI v3（89 件供应商闭包）静态 ACCEPT；★A 集 7/7 整镜像采集+异地 Drive 加密快照完成，残余 B 集内容与 userdata 核心集（中继停滞，等 WiFi/USB）；L1 WiFi 推荐基线 75 件、显示/触控 93 件、音频 63 件、btqca .ko 静态通过；NixOS minimal 断言 2→0、全构建等 aarch64 builder。三门：①KMI CRC 闭合残余签名定版+运行时 ②★残余 B 集+userdata ③探针绑哈希授权未给。探针 NO-GO，UNVERIFIED 禁刷；本节取代此前「候选目录仍空/★为唯一待拍板」口径，历史正文保留不改。物料面：研究包现行 513 条目/`851c3d42…1355`；authorized-keys.nix `c0a32081…a95a`。

## 追加（2026-12-25 SBOM manifest 转换，append-only）

本清单 §1–§4、§7.1、§7.3、§8、§11.1 条目已转机器可读
`docs/ci/sbom-manifest.json`（68 条），由
`scripts/generate-sbom.py` 生成 CycloneDX 1.5 并已接
`scripts/run-static-checks.py` 回归（见
[CI_SBOM_PREP_2026-12-25.md](docs/ci/CI_SBOM_PREP_2026-12-25.md)
§6）。本文件仍为人工登记真源；新物料先登记于此再同步
manifest，许可证未实读不填。产物 UNVERIFIED、禁止刷写，
探针 NO-GO 不变。

## 2026-12-25 SBOM 口径漂移回填（append-only）

> 本节为追加当前口径，不改写上方历史；与上方尾节
> 「残余 B 集内容与 userdata」「探针绑哈希授权未给」
> 「研究包 513 条目」及 §20「Mesa M0、SiPolicy A/B、
> pstore 三选一、LSM A/B/C 均未拍板」等表述冲突时
> 以本节为准。主机侧登记 only，未碰设备。依据
> [SBOM_MANIFEST_RECHECK_2026-12-25.md](docs/ci/SBOM_MANIFEST_RECHECK_2026-12-25.md)
> （55 行，`bba5e3c7…9b43`）。

- **清单复跑一致**：`docs/ci/sbom-manifest.json` 68 条/
  29,130 B `ab0bf16d…bd0f`、名称唯一；生成器自测
  13/13，CycloneDX 1.5 共 69 组件（68+nixpkgs），
  两跑字节一致、输出 `4c5edddd…bb85e`；license 恰
  7 条（未实读不填口径未破）、sha256 3 条。本文件
  仍为人工登记真源，manifest 为其 §1–§4、§7.1、
  §7.3、§8、§11.1 的机器可读转换。
- **覆盖未完备**：manifest 仍为转换时覆盖面，§5
  产物、§9–§15 增量及此后新物料未同步；无 Mesa、
  btqca 条目（overlay/btqca 草案均未接线/未启用，
  是否入 manifest 待集成批定版），不得称物料完备。
  CycloneDX schema 未用官方校验器验；CI 未启用、
  仓库未公开、公开边界与 aarch64 builder 待拍板。
- **三门现行口径**：①KMI CRC 层闭合（3905/3905、
  kmi-check 6344/6344）+签名 (a) 保留 protected 表
  定版，残余运行时拒载/CFI 未验，(b)/(c) 留至
  L1/L2 前；②★A 集 7/7+异地 Drive 加密快照+B 集
  加密上云完成，残余仅 userdata 核心集（等
  WiFi/USB）；③探针第一段 FD 已授权待主机执行、
  第二段 UKI 未授权（绑 v4 哈希 `c4c84aed…83f1b`，
  v5 双钥草案未替换 v4）。
- **定版同步**：LSM A 显式 bpf-only（stage2 已落地）、
  SiPolicy 探针期 A 介质纪律、pstore 双 guard 均已
  定版，取代 §20 未拍板口径；Mesa M0 仍未定版
  （overlay 草案零接线），双钥未启用（公钥真源仍
  单钥），builder 未注册。研究包现行 576 条目，
  本批回填不新增文件、条目数不变，整包哈希以当批
  汇报为准。探针 NO-GO、全部产物 UNVERIFIED 禁刷
  不变；本节不授权任何设备动作。
