# ONYX-LINUX：候选 ACK 内核构建与 KMI 对比（2026-12-24，主机侧）

- 用户于 2026-12-24 11:07 Asia/Shanghai 明确确认在 `research/ack-kmi` 内 checkout 并构建 ACK 内核。
- 基线：ACK `kernel/common` commit `4a507830d8909940399dbc711cc4d0bf54f4069b`（tag `android15-6.6-2025-03_r15`），detached HEAD checkout 成功（`research/ack-kmi/logs/checkout-r15.log`）。
- 红线：未碰设备、未 ADB/Fastboot、未刷写、未写分区；产物 UNVERIFIED，禁止刷写。`firmware/` 仅只读解析 .ko。
- 工具链：host clang/lld 23.1.8（`LLVM=-23`），原厂为 Android clang 18.0.0 r510928。`KCFLAGS=-Wno-error`（clang23 新诊断降级，不影响 CRC 口径）。构建 `-j2`。
- 本地工具：apt 锁被系统 replay 占用，bc/flex/bison/libelf/pahole 1.25/cpio 以 Ubuntu .deb 本地解包到 `research/ack-kmi/tools/root`（SHA256 见 `logs/tools-local.log` 与 `tools/debs.list`，cpio 无 Packages 索引校验已注明），未 dpkg 安装。

## 1. 结论

| 版本 | 3905 必需集 | kmi-check（925 .ko，6344 符号） | 判定 |
|---|---|---|---|
| stock（BTF 开） | matched 3900 / mismatch 5 / missing 0 | matched 6339 / mismatch 5 / missing 0 | FAIL（仅 icc 5 个） |
| stock+fragment | matched 3900 / mismatch 5 / missing 0 | matched 6339 / mismatch 5 / missing 0 | FAIL（同上 5 个） |
| stock（BTF 关，首试） | matched 934 / mismatch 2971 / missing 0 | matched 3150 / mismatch 3191 / missing 3 | INVALID 口径，见 §3 |

- **fragment 本身 layout-neutral 实证**：fragment 版 symvers 相对 stock 版 0 个符号删除/CRC 变化，仅新增 46 个导出符号（4229 vs 4183）。8 项 fragment 全部在 olddefconfig 后存活（DEVTMPFS/FHANDLE=y，AUTOFS_FS/CRYPTO_USER_API_HASH/SKCIPHER=m，TMPFS/TMPFS_XATTR/TMPFS_POSIX_ACL=y，EXPORTFS/CRYPTO_USER_API 由 select 拉入）。
- 注意：样本 stock config 中 `TMPFS_XATTR/TMPFS_POSIX_ACL` 实际未设，fragment 的“pin”在此样本上是开启而非 no-op（与 fragment 头部注释的旧记录不一致，以样本 IKCONFIG 为准）；即便如此 CRC 零变化。
- 残余 5 个 mismatch 与 fragment 无关，stock 版同样存在，根因为工具链 counted_by 差异（§4）。用原厂工具链 r510928 重建预期可清零，但尚未实测，不得预设 PASS。

## 2. 配置口径

- stock 版 `.config` = 样本 `stock-ikconfig.txt` + 仅改 `UNUSED_KSYMS_WHITELIST` 指向本地白名单；olddefconfig 后与样本差异仅：CC/CLANG/AS/LLD 版本串、`CONFIG_CC_HAS_COUNTED_BY=y`（新增）、白名单路径。TRIM/MODVERSIONS/CFI/BTF/DWARF5 全部与原厂一致。
- 白名单：初版 3905 必需集导致 `rfkill_init_sw_state/rfkill_resume_polling/rfkill_set_hw_state_reason` 3 个 missing——它们是 vendor 导入、原厂由 system_dlkm `rfkill.ko` 满足，不在 required-from-kernel 内，候选 rfkill 模块导出被 TRIM 裁掉。白名单扩为全部 6344 required imports（`onyx-required-6344-whitelist.txt`，SHA256 `6eec1629…`）后 missing=0。
- 构建目标：BTF 开两版用 `make modules` 取 Module.symvers（不做最终 vmlinux/Image 链接，避开 pahole 全量 BTF 的 OOM 面）；BTF 关首试曾完整构建 `Image modules` 成功（Image SHA256 `80330fb5…`，UNVERIFIED 禁止刷写）。
- fragment 版为 build-stock 副本增量构建（fixdep 依赖追踪，约 2470 个编译单元重编），非全量干净构建；CRC 结论以 symvers 实测为准，干净构建复核列为后续可选。

## 3. BTF 关首试为何 INVALID（重要修正）

任务原计划“关 BTF/DWARF 防 OOM、不影响 CRC”被实测推翻：`include/linux/compiler_types.h:11-52` 中 `__user/__percpu/__rcu` 仅在 `CONFIG_DEBUG_INFO_BTF && CONFIG_PAHOLE_HAS_BTF_TAG` 时展开为 `__attribute__((btf_type_tag(...)))`，关 BTF 改变全树类型声明，genksyms CRC 大面积变化（2971/3905 mismatch，`module_layout` 亦变）。故 BTF 必须与原厂一致开启，pahole 须 1.25（与原厂 `PAHOLE_VERSION=125` 一致）。BTF 关产物保留为 INVALID 证据（`artifacts/kmi-candidate-2026-12-24/*.stock-btfoff-INVALID`）。

## 4. 残余 5 个 mismatch 根因

`devm_of_icc_get / icc_put / icc_set_bw / icc_set_tag / of_icc_get`：`include/linux/interconnect-provider.h:36` 的 `struct icc_provider.nodes[] __counted_by(num_nodes)`。`CONFIG_CC_HAS_COUNTED_BY` 探针要求 clang ≥19.1.3（`init/Kconfig:110-114`），原厂 clang18 为关、host clang23 为开，声明差异只影响这 5 个 icc 导出 CRC。`module_layout` CRC 两版均与原厂一致 `0x4e276f37`。

清零路径（二选一，均未执行）：① 下载并执行 Android clang r510928 预构建工具链重建（新 fetched 代码执行，须用户另行明确批准）；② 强制 counted_by 关以复刻原厂声明环境重建（配置探针为 def_bool，需构建系统层处理并全量复核）。在此之前 KMI 门状态为 **FAIL-5（工具链口径）**，不得称 PASS。

## 5. kmi-check 口径

参考集 = 候选 `Module.symvers` ∪ vendor-only 导出（`vendor-only-exports.symvers`，4189 条，vendor_dlkm+vendor_boot，排除 system_dlkm——其由候选 GKI 模块替代；含 system_dlkm 的全集会与候选重叠冲突报错）。输入 = 三来源 925 .ko 目录，`--vermagic-policy fail`，后缀 `SMP preempt mod_unload modversions aarch64`。

命令（stock 版，fragment 版同理换参考文件）：

```
python3 scripts/kmi-check.py \
  --reference artifacts/kmi-candidate-2026-12-24/Module.symvers.stock \
  --reference artifacts/kmi-candidate-2026-12-24/vendor-only-exports.symvers \
  --input firmware/modules/vendor_dlkm/lib/modules \
  --input firmware/modules/system_dlkm/lib/modules \
  --input firmware/modules/vendor_boot/lib/modules \
  --expect-vermagic-suffix "SMP preempt mod_unload modversions aarch64" \
  --vermagic-policy fail
# EXIT:1 FAIL, matched 6339 / mismatch 5 / missing 0
```

构建命令（两版同形，O= 与日志不同）：

```
make -C kernel-common O=$PWD/build-stock ARCH=arm64 LLVM=-23 \
  CROSS_COMPILE=aarch64-linux-gnu- KCFLAGS=-Wno-error -j2 modules
# stock BTF-on EXIT:0 2026-12-24T06:18:43Z; fragment EXIT:0 2026-12-24T07:06:18Z
```

期间两次 runtime restart 中断构建，均以同命令增量续建（日志 RESUME 标记）；一次 cpio 缺失以本地 .deb 解包解决。

## 6. 产物（SHA256）

| 文件 | SHA256 |
|---|---|
| artifacts/kmi-candidate-2026-12-24/Module.symvers.stock | caea8977413a8bed9787efccdd5ec056abe4d63f37df6ece6d05d53708d77b59 |
| artifacts/kmi-candidate-2026-12-24/Module.symvers.fragment | eb5ff734b496541dc1658c095cb06cf7a30bb97728a16451830270b93b16be78 |
| artifacts/kmi-candidate-2026-12-24/config.stock | 490189c2ec3607adf1b0f50f7186241098cb2db9a5d6e5aa3ff3a41610fea52c |
| artifacts/kmi-candidate-2026-12-24/config.fragment | ace0986d5c391b953699640f3162b4fd664d155f85f0c03c8dd720721865e5bb |
| artifacts/kmi-candidate-2026-12-24/kmi-check.stock.json | f45e5dc3efd82a4e46bf36b54e68309269cde186b0e48e2390fe1525c2194759 |
| artifacts/kmi-candidate-2026-12-24/kmi-check.fragment.json | a26f5a29020d1dfdf8e5fa2268576b302210dd7bd1145af16bc6de2f7a958410 |
| artifacts/kmi-candidate-2026-12-24/vendor-only-exports.symvers | 4f50b0ae9a0a55006bc961e7dd2c24765eea9d4ddfa91e1e402e144260bf3343 |
| research/ack-kmi/logs/build-stock-btfon.log | 86be2888d9ed6244a0aa723885b03cfb4975847ff7ec06afb0af7c43c3ba407d |
| research/ack-kmi/logs/build-fragment.log | c66470d43d30f2a2d8bd22e39c493c4579fd9f3d6574fcaa069b9e990691d29b |

## 7. 未关闭

1. KMI FAIL-5 清零（r510928 工具链批准或 counted_by 强制关复核）。
2. protected 导出面、模块签名策略、CFI type-id、DT 绑定、运行时 probe——CRC 近全等仍不等于可加载。
3. fragment 干净全量构建复核（可选）；候选 Image（BTF 开）未链接，UNVERIFIED 禁止刷写。
4. U1 本机等同、ARB 设备侧、备份★/异地、探针单独授权——门禁不变。

## 8. 静态回归

`scripts/run-static-checks.py`：pass=102 fail=1 skip=16 total=119，链接 2008 条 0 断裂。唯一 FAIL 为并行线 `DRIVER_MATRIX.md` 证据哈希漂移（index L60 cited 63227fced1d1 vs actual c5c361f26983），非本批引入，未代改。日志 `artifacts/kmi-candidate-2026-12-24/static-checks.log`。

## 9. r510928 重建：FAIL-5 清零（2026-12-24/25）

用户 2026-12-24 23:58 Asia/Shanghai 批准下载 Android clang r510928 重建。
工具链：官方 `android.googlesource.com/platform/prebuilts/clang/host/linux-x86/+archive/refs/tags/android-security-15.0.0_r13/clang-r510928.tar.gz`，865M，SHA256 `f11761d8…bbb4ae`；`clang 18.0.0 (11368308, based on r510928)` 与原厂一致，`CONFIG_CC_HAS_COUNTED_BY` 不再出现。

| 版本 | 3905 必需集 | kmi-check（925 .ko，6344） | 判定 |
|---|---|---|---|
| stock-r510928（BTF 开，6344 白名单，-j2，EXIT:0） | 3905/0/0 | PASS 6344/6344 | CRC 清零 |
| fragment-r510928（增量，EXIT:0） | 3905/0/0 | PASS 6344/6344 | CRC 清零 |

5 个 icc_* CRC 全部恢复原厂值，`module_layout=0x4e276f37`；fragment 相对 stock 仍仅 +46 导出。stock 候选符号 4181（clang23 版 4183，多出的 `__scm_destroy/scm_detach_fds` 不在必需集）。产物为 `artifacts/kmi-candidate-2026-12-24/*-r510928` 新文件，旧 symvers 未覆盖；日志 `research/ack-kmi/logs/build-{stock,fragment}-r510928.log`（stock 构建中途一次 service restart 中断，增量续建成功）。

边界：CRC 全等只关闭 FAIL-5 工具链口径；protected/签名三选一、CFI、运行时可加载、探针/备份门禁均未关闭。产物 UNVERIFIED，禁止刷写。
