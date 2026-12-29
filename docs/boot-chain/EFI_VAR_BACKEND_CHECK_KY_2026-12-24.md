# 候选 FD EFI 变量后端静态断言检查器（2026-12-24，并行 KY）

> 主机侧静态检查：未碰设备、未运行/构建树内代码、未改共享看板。
> 实现 [EFI_VARIABLE_BACKEND_2026-12-24.md](EFI_VARIABLE_BACKEND_2026-12-24.md)
> （KH）§6 建议的构建护栏，把「标准后端=RAM 仿真」的四项断言
> 变成可复跑的机器检查。PASS 只证明构建报告/FV 清单与 KH 审计
> 口径一致，不证明真机行为；闭源厂商 DXE 旁路（KH §5）不在
> 本检查覆盖内。探针 NO-GO、候选 FD/img UNVERIFIED 禁刷不变。

## 1. 交付物

- 脚本：`scripts/check-efi-var-backend.py`（388 行，
  SHA256 `3745a1a98eb61b8d91c56137acecd037436d56058945b0770db10417e1bacf64`；
  纯标准库，只读文本报告/清单并哈希文件）
- 本报告。

用法：

```sh
python3 scripts/check-efi-var-backend.py            # 真实构建报告/FV 清单
python3 scripts/check-efi-var-backend.py --self-test
python3 scripts/check-efi-var-backend.py --json
# 输入可覆盖：--build-report / --fv-list / --fd / --artifact-fd
```

退出码：0 `PASS_STATIC_ONLY`、2 `FAIL`、3 `INCOMPLETE`
（输入缺失或 PCD 未找到；缺失永不折成 PASS）。

## 2. 断言定义

| # | 断言 | 判据 |
|---|---|---|
| A1 | `PcdEmuVariableNvModeEnable=1` | BUILD_REPORT.TXT 中**每一处**出现（平台段+模块段）都须为 1，任一冲突即 FAIL |
| A2 | `PcdEmuVariableNvStoreReserved=0` | 同上全出现点判据 |
| A3 | 九项 `PcdFlashNvStorage*`（Variable/FtwWorking/FtwSpare × Base/Base64/Size）全 0 | 同上；任一非零即 FAIL |
| A4 | FV 无 FTW/FVB/第二变量服务 | FVMAIN.Fv.txt GUID 清单与禁止集求交为零；模块名片段 `faulttolerant\|firmwarevolumeblock\|fvbservices\|emuvariable` 零命中；`VariableRuntimeDxe` GUID `CBD2E4D5-…` 恰出现一次（缺席/重复均 FAIL） |
| S1（补充） | `PcdVariableStoreSize=0x10000`、`PcdMaxVariableSize=0x2000` | KH §1 表值；漂移=须重审计 |
| S2（补充） | 构建树 FD 与 artifacts 候选 FD 哈希相等且等于 KH 记录值 `c3c51e90…` | 把构建报告绑定到候选 FD；文件缺失记 SKIP 并明示，不静默通过 |

禁止 GUID 集取自本地树 INF 的 `FILE_GUID`：
`FaultTolerantWriteDxe`、`SmmFaultTolerantWriteDxe`、
`FaultTolerantWriteSmmDxe`、`FaultTolerantWriteStandaloneMm`
（`MdeModulePkg/Universal/FaultTolerantWriteDxe/*.inf`）与
`VariableSmm`、`VariableSmmRuntimeDxe`、`VariableStandaloneMm`
（`MdeModulePkg/Universal/Variable/RuntimeDxe/*.inf`）。
FVB 提供者在 EDK2 无单一规范 GUID，故以模块名片段兜底；
本树 `MdeModulePkg/Universal/` 下亦无 FvbServices 类驱动目录。

## 3. 实跑结果（2026-12-24，主机侧）

真实输入：`research/Mu-Silicium-build/Build/onyxPkg/RELEASE_CLANGPDB/`
下 `BUILD_REPORT.TXT`、`FV/FVMAIN.Fv.txt`、`FV/SILICIUM_UEFI.fd`，
及 `artifacts/onyx-fd-sec-hob-UNVERIFIED/SILICIUM_UEFI-sec-hob-UNVERIFIED.fd`。

- **verdict `PASS_STATIC_ONLY`，exit 0**，17 项检查全 PASS。
- A1：`=1`，2 处（行 119 平台段、1813 模块段）；
  A2：`=0`，2 处（121、1815）；
  A3 九项各 2 处全 0（129–137、1817–1825）；
  S1：`0x2000`（155、1831）、`0x10000`（193、1838）。
  与 KH §1 表逐项一致。
- A4：FVMAIN 清单 104 条 GUID，禁止集零命中，名片段零命中，
  `VariableRuntimeDxe` 恰一次。
- S2：构建 FD == 候选 FD == KH 记录哈希
  `c3c51e90ac45e29a42d655ef57da8403963a7e7bf00f1ad63d7952f526fa7e3f`。

合成自测 **17/17 PASS**，负例证明谓词能失败：
EmuNvMode=0、Reserved 非零、Flash NV 基址非零、FTW spare
大小非零、模块段冲突出现、S1 漂移、FTW GUID 入 FV、
第二变量服务 GUID 入 FV、FVB 模块名入 FV、
VariableRuntimeDxe 缺席/重复、FD 哈希不一致均判 FAIL；
PCD 缺失、空 FV 清单、输入文件缺失判 INCOMPLETE；
FD 文件缺失判 SKIP（非 PASS）。

## 4. 边界与后续

- 证据等级：构建报告/FV 清单静态核对 + 合成负例。
  不覆盖闭源厂商 DXE 二进制旁路、ABL/SEC 真机副作用、
  64 KiB RAM 库实际占用（KH §5/§7 K-2..K-6 仍为探针观测项）。
- 任一断言 FAIL 即后端语义漂移（如上游合并改
  `SiliciumPkg.dsc.inc`、有人填 Flash NV 地址、FD 重建换哈希），
  须重做 KH 审计后才可继续引用其 §0 结论；S2 失败同理。
- 脚本未接入静态回归/索引登记，留集成线定版；
  接入时建议以 `--self-test` 为无输入回归项、真实实跑为
  候选 FD 验收项（KH §7 K-1）。
