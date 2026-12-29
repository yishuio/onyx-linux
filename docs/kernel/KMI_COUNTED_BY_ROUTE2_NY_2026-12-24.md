# ONYX-LINUX NY：KMI FAIL-5 清零路线②（counted_by 强制关）— 待批准执行

- 日期：2026-12-24（Asia/Shanghai），主机侧，未碰设备。
- 状态：**未执行重建**。本线读取 ACK 构建日志时触发执行风险检查：
  已抓取的 ACK 源码树在普通处理中可运行代码（hooks/filters/构建脚本），
  未经用户对「在 ACK 副本上应用 patch 并重建」这一步的明确批准，
  不得 checkout/apply/build/test 其内容。故本线只做纯文本核查与
  patch 草案落盘，**不宣称 FAIL-5 已清零**，KMI 门仍为 FAIL-5。
- 产物 UNVERIFIED，禁止刷写。不下载工具链（路线①未走）。

## 1. 已核实的基线事实（纯文本读）

依据 `docs/kernel/KMI_CANDIDATE_BUILD_2026-12-24.md`
（SHA256 `00291fa37316d3fb60378dd26c997e4673801f5efcba2f67c9caa22fcb91e1fd`）：

- stock 与 stock+fragment 两版均为 matched 3900 / mismatch 5 / missing 0
  （3905 必需集），kmi-check 6339/5/0；fragment layout-neutral。
- 5 个 mismatch：`devm_of_icc_get / icc_put / icc_set_bw / icc_set_tag /
  of_icc_get`，根因为 `struct icc_provider.nodes[] __counted_by(num_nodes)`
  （`include/linux/interconnect-provider.h:36`）。
- `CONFIG_CC_HAS_COUNTED_BY` 探针要求 clang ≥19.1.3
  （`init/Kconfig:110-114`）；原厂 clang18 关、host clang23 开；
  现 build-stock `.config` 实查 `CONFIG_CC_HAS_COUNTED_BY=y`、
  `CONFIG_CLANG_VERSION=230108`、`CONFIG_PAHOLE_VERSION=125`。
- `include/linux/compiler_types.h:312-314`：探针开时
  `__counted_by(member)` → `__attribute__((__counted_by__(member)))`，
  关时展开为空——即原厂声明形态。

5 个符号 CRC 对照（本线实查两份 symvers 原文）：

| 符号 | 候选 stock/fragment | 原厂 stock-kernel-exports |
|---|---|---|
| devm_of_icc_get | 0xd9261ec1 | 0xcc6ed93c |
| icc_put | 0xa5520429 | 0xc3da920e |
| icc_set_bw | 0x912111d7 | 0x54401b7c |
| icc_set_tag | 0xe96fdcf5 | 0x27eaa7a4 |
| of_icc_get | 0xa5fa9ca9 | 0xb1cf4f18 |

候选 `Module.symvers.stock` SHA256
`caea8977413a8bed9787efccdd5ec056abe4d63f37df6ece6d05d53708d77b59`
（与候选构建文档 §6 登记一致）。

注意：树内还有其他 `__counted_by` 使用点（clk-provider、fs、
cfg80211、mmp_disp、dm-verity-loadpin 等头文件，纯文本 grep 实查）。
它们在当前 3905/6344 口径下未产生 mismatch；强制关后必须全量复核
3905 与 6344 两口径，确认无新增 mismatch/missing，不能只看 icc 5 个。

## 2. Patch 草案（独立保存，未应用）

`patches-draft/ack-counted-by-off-ny.patch`：仅改 `init/Kconfig`
一处，`CC_HAS_COUNTED_BY` 的 `def_bool $(success,...)` 改为
`def_bool n`。理由：复刻原厂 `.config` 形态（该符号未设），
比改 `compiler_types.h` 更贴近 clang18 的真实声明环境，
且只动构建系统探针、不动任何驱动/头文件语义。
仅用于 ACK 副本验证，不得作为内核改动出货。

预期（推断，未实测）：olddefconfig 后 `CONFIG_CC_HAS_COUNTED_BY`
消失，`__counted_by` 全树展开为空，5 个 icc CRC 回到原厂值，
其余 3900 个不变。**在重建实测前不得预设 PASS。**

## 3. 获批后执行步骤（命令预案，未运行）

前提：用户明确批准在 `research/ack-kmi` 的 ACK 副本上应用
上述 patch 并重建（host clang23，不下载 r510928，不碰设备）。

```
# 副本隔离：cp -a kernel-common kernel-common-ny（或新 worktree），
# 在副本内 apply patches-draft/ack-counted-by-off-ny.patch，记录 diff
# 配置：以 artifacts/kmi-candidate-2026-12-24/config.stock 为基，
#       olddefconfig 后确认 CONFIG_CC_HAS_COUNTED_BY 未设，
#       与 config.stock 的差异仅此一项（+版本串/白名单路径）
make -C kernel-common-ny O=$PWD/build-ny-countedby-off ARCH=arm64 \
  LLVM=-23 CROSS_COMPILE=aarch64-linux-gnu- KCFLAGS=-Wno-error -j2 modules
# 复核 1：5 个 icc CRC 与原厂表逐项相等
# 复核 2：compare-3905.py 全量 3905（预期 matched 3905/0/0，待实测）
# 复核 3：scripts/kmi-check.py 925 .ko / 6344（命令同候选文档 §5，
#         换 NY symvers；预期 6344/0/0，待实测）
# 复核 4：module_layout 仍 0x4e276f37；fragment 版同法复跑一遍
# 记录：patch diff、命令、日志、symvers/config SHA256 入 artifacts
#       新目录（UNVERIFIED 标注），回填候选构建文档与看板
```

若 5 个仍不匹配：说明 counted_by 非唯一差异（如 clang23 其他
声明级差异），保留日志、如实报告，不静默换 baseline/config，
再议路线①（r510928 工具链，须另行批准下载并执行）。

## 4. 边界

- CRC 全等（若达成）只证 KMI 符号面与原厂样本一致，不证
  protected 导出面、签名、CFI、DT 绑定或可加载/可启动。
- 探针 NO-GO、三门未跨、★备份+异地未完成，均不变。
- 本文档与 patch 草案的 SHA256 见 NY 汇报。
