# ONYX-LINUX：KMI 真实分析（2026-12-24，主机侧）

- 范围：官方同版本国行 `OS3.0.303.0.WOLCNXM` Fastboot 包样本（溯源见 `firmware/PROVENANCE.md`）的真实 `.ko` 离线解析 + 原厂内核导出表提取 + 候选 ACK 基线核对。**未碰设备、未 ADB/Fastboot、未刷写、未运行包内脚本、不分发专有二进制**（产物仅符号名/CRC/计数/哈希）。
- 工具：`scripts/kmi-real-analysis.py`（新，stdlib 只读 ELF 解析）、`scripts/extract-stock-kernel-exports.py`（新）、既有 `scripts/kmi-check.py`/`vendor-deps.py` 交叉验证。
- 产物目录：`artifacts/kmi-2026-12-24/`。

## 1. 一句话结论

样本内部 KMI 完全自洽：925 条 `.ko` 全解析，导入 CRC 零冲突、模块间互引 CRC 零 mismatch，vendor 向内核索要的 3905 个符号与原厂内核导出表 **3905/3905 CRC 全等**。候选自建内核的通过标准因此被钉死为这 3905 条（`required-from-kernel.symvers`）；候选构建本身被执行风险检查拦截，待用户针对 ACK 源码 checkout/构建的明确批准（§6）。

## 2. 样本与解析覆盖

| 来源 | 记录 | vermagic 世代 | 说明 |
|---|---|---|---|
| vendor_dlkm | 394 | 6.6.57（3 种 release 串） | 与本机计数吻合 |
| system_dlkm | 96 | 6.6.77-`g4a507830d890` | GKI 模块，带模块签名尾 |
| vendor_boot ramdisk | 435 | 6.6.57 | 其中 293 条与 vendor_dlkm 逐字节相同 |
| 合计 | **925** | 后缀全为 `SMP preempt mod_unload modversions aarch64` | 去重后 632 条（630 名 + zram/zsmalloc 双变体） |

- 925/925 解析成功，SHA256 与 `firmware/ko-manifest.tsv` 逐条一致，零错误。
- 无 `__version_ext_*` 扩展段；全部未定义符号都有 `__versions` 条目（唯一多出的是每模块一条 `module_layout`，共 632）。
- **`module_layout` CRC 三来源全同：`0x4e276f37`**（394+96+435 条无一例外）——6.6.57 vendor 与 6.6.77 GKI 的模块 ABI 指纹一致，vermagic release 差异确为伪矛盾（实证，非仅原理）。
- 签名：system_dlkm 96/96 带签名尾；vendor_dlkm/vendor_boot 0/829 带签名。原厂 config `MODULE_SIG=y`+`MODULE_SIG_PROTECT=y`+`MODULE_SIG_FORCE` 未设：未签名 vendor 模块可加载但受 protected 导出限制——候选内核的 protected 符号面须单独核对（§7），CRC 全等不覆盖这一层。

## 3. 导入/导出 CRC 全量统计

- 导入：唯一符号 **6344**，canonical 边 34472；**同一符号跨模块期望 CRC 冲突 0**（样本世代未混杂）。
- 导出（`__ksymtab*`+`__kcrctab*` 解析）：唯一符号 **4529**，边 4540，CRC 缺失 0，导出 CRC 冲突 0。解析正确性旁证：system_dlkm 导出 351 条与包内 `modules.symbols` 的 351 条 alias 计数吻合。
- 内部一致性：导入边中由模块集自身满足 **4959** 条，**CRC mismatch 0**；未满足 29513 条 / 唯一符号 **3905**，即向内核索要的必需集（`required-from-kernel.symvers`，SHA256 `aa0a56b7…`）。
- 既有 `kmi-check.py` 正式比对（参考 = 原厂内核导出 ∪ vendor 导出，输入三来源全集，vermagic policy=fail）：**PASS，required 6344 / matched 6344 / mismatch 0 / missing 0，modules_checked 925**（`kmi-check-vs-stock.json`）。
- 工具缺陷记录：既有 `vendor-deps.py` 的导出计数与真实样本不符（如 vendor_dlkm 报 exported 22636、crc_unverifiable 2839），其导出解析不可靠；本批结论以新脚本 + kmi-check 为准，vendor-deps 仅依赖图部分可参考，修复列入后续。

## 4. 原厂内核导出表（新提取）

- boot.img header v4，内核 Image 36,387,328 B，SHA256 `b99ee1d9…`，版本串 `6.6.77-android15-8-g4a507830d890-ab13636293-4k`，工具链 Android clang 18.0.0 r510928。
- IKCONFIG 提取成功（`stock-ikconfig.txt`，7743 行，SHA256 `4fb30c55…`）：`MODVERSIONS/CFI_CLANG/TRIM_UNUSED_KSYMS/MODULE_SIG_ALL=y`，`DEVTMPFS/FHANDLE/AUTOFS_FS` 未设（与 fragment 前提一致），`USB_CONFIGFS_NCM/ACM=y`，`EFI_STUB=y`，无 KSU（样本为纯原厂，与设备 KSU 内核不同）。
- `__ksymtab`/`__kcrctab` 定位提取：普通表 3328 条 + GPL 表 5364 条 = **8692** 条导出（`stock-kernel-exports.symvers`，SHA256 `e2ee270e…`）。定位经字母序单回绕 + 必需集全等双重校验；脚本按内核哈希拒绝其他构建。
- **vendor 必需 3905 符号在原厂导出中全部存在且 CRC 全等（1836 普通 + 2069 GPL，mismatch 0，missing 0）**。这是候选内核的对照组基线。

## 5. 依赖图

- modinfo `depends` 边 1200 条（`depends-edges.tsv`），**环 0，缺失目标 0**（连字符/下划线归一后）。
- `modules.load`：vendor_boot 142、vendor_dlkm 556 行/394 唯一、system_dlkm 78，全部在 manifest 内。
- 关键模块传递闭包（depends 口径，含自身）：ufs_qcom 37、dwc3-msm 35、msm_drm 79、msm_kgsl 55、nt38771_touch 93、qca_cld3_wcn7750 52、cnss2 40、bq27z561 11、hl7603 5、aw882xx 51、wcd9378 43。`dwc3`/`usb_f_ncm`/`usb_f_acm`/`ufshcd` 核心为 GKI 内建（modules.builtin 实证），不在 .ko 集内，符合 USB 审计预期；充电 IC 模块名为 `sc8581_sy6541.ko`。
- 导入量最大：msm_drm 832、msm_kgsl 527、qca_cld3_wcn7750 525；导出量最大：ipam 293、cfg80211 150、metis 149。

## 6. 候选内核基线修正与构建状态

- **基线修正（重要）**：样本内核 `g4a507830d890` = ACK commit `4a507830d8909940399dbc711cc4d0bf54f4069b`，为 tag `android15-6.6-2025-03_r15`；此前文档的 `8d05d8f2…` 是设备 KSU 内核 `/proc/version` 对应的 `deprecated/android15-6.6-2025-03` 分支 HEAD（2026-03-30，晚约 9.5 个月）。对样本做 KMI 比对的正确基线是 **r15**；fragment 头部与多份文档的 8d05 表述须按此修正理解（同 KMI 世代，CRC 应一致，但须实测证明，不得预设）。
- 构建未执行：ACK 源码浅 fetch 后被系统执行风险检查拦截（checkout/构建 fetched 代码须用户明确批准），未绕过。fetched 对象在 `research/ack-kmi/kernel-common/.git`（约 256 MB，未 checkout），记录见 `research/ack-kmi/BUILD_LOG.md`。
- 资源评估：4 vCPU（1.5 共享）、可用 RAM 约 0.7 GiB、盘 137 GB；host clang/lld 23.1.8，缺 bc/flex/bison/pahole/libelf 头。vmlinux 链接+BTF 的 OOM 风险高；symvers 专用构建应关 `DEBUG_INFO_BTF`/DWARF（不影响 CRC），并处理 `TRIM_UNUSED_KSYMS`：裸 GKI 构建会裁掉 vendor 必需导出，须以 3905 必需集作 whitelist 或关 TRIM（导出集变大、单符号 CRC 不变），否则 missing 是构建口径假象而非 KMI 失败。genksyms CRC 与编译器版本无关性为原理推断，首试可用 host clang 23，r510928 工具链（多 GB）暂不值得下。
- 批准后流程：r15 stock 配置构建 → symvers 对 3905 必需集比对（对照组）→ 叠 fragment 再构建 → 同比对（fragment 逐项洗清）→ protected 符号面核对。

## 7. 仍未关闭

1. 候选 symvers（等批准构建）——KMI 门的最后一块。
2. protected 导出：未签名 vendor 模块引用了哪些 protected 符号、候选内核签名策略下是否拒载，未核。
3. CRC 全等 ≠ 可加载/可 probe：CFI type-id、DT 绑定、固件、依赖闭包运行时行为仍须探针。
4. U1 样本与本机逐字节等同未证（设备内核为 KSU 版，基线 commit 本就不同）；ARB 设备侧未核。

## 8. 产物清单（SHA256）

| 文件 | SHA256（前 16） |
|---|---|
| artifacts/kmi-2026-12-24/kmi-real-summary.json | 9bf9e6dd5b5824e5 |
| artifacts/kmi-2026-12-24/vendor-exports.symvers | 26c115f188fad1ae |
| artifacts/kmi-2026-12-24/required-imports.symvers | 86873cf21881eb1d |
| artifacts/kmi-2026-12-24/required-from-kernel.symvers | aa0a56b7de9b2dab |
| artifacts/kmi-2026-12-24/stock-kernel-exports.symvers | e2ee270ea6ce2d7f |
| artifacts/kmi-2026-12-24/stock-ikconfig.txt | 4fb30c55e3761a1b |
| artifacts/kmi-2026-12-24/kmi-check-vs-stock.json | d0432ddb28210432 |
| artifacts/kmi-2026-12-24/depends-edges.tsv | 8f478bf22f0e4997 |
| scripts/kmi-real-analysis.py | 7142606735784a6b |
| scripts/extract-stock-kernel-exports.py | db84aeb098db6cd1 |
