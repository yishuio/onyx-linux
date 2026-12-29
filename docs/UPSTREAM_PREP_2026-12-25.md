# 上游贡献预备清单（2026-12-25）

> 状态：**预备 only，未实际提交、未联系任何上游。** 主机侧盘点。
> 对外发送/提交须用户逐项批准（账号、目标、文本版本、公开范围），
> 沿用 [UPSTREAM_DRAFT_2026-12-24.md](UPSTREAM_DRAFT_2026-12-24.md) 门禁。
> 证据口径：本地构建/静态=已证（主机）；真机运行时一律未证。

## 1. 可上游化 patch 清单（按就绪度）

| # | Patch | 目标上游 | 就绪度 | 阻塞/前置 |
|---|---|---|---|---|
| U1 | `research/ack-btqca/btqca-wcn7750-orn.patch` `4fbc380e…4934d`（242 行，4 文件 +82/−1：btqca WCN7750 orn 模板、`qcom,wcn7750-bt` binding、八轨 regulator） | Linux mainline `drivers/bluetooth` + `Documentation/devicetree/bindings/net/bluetooth/` | **最高**：独立 worktree 编译/modpost/dt_binding_check 全过（[BTQCA_WCN7750_BUILD_2026-12-25.md](hardware/BTQCA_WCN7750_BUILD_2026-12-25.md)），CRC 零 mismatch | load_uA=0 TODO 未决（八轨投票值）；协议分支为推断待真机实测；无 Tested-by。提交前须定 load 值口径或在 commit message 明示 |
| U2 | `patches/0003-onyx-toml-kernel-compression-none.patch` `b01563cb…2935`（27 行） | Mu-Silicium | 高：机型配置单行修正，静态验收依据齐 | 先 Issue 问 ABL 期望（草案 A/B 已备）；确认构建系统默认值来源 |
| U3 | `patches/0002-bootshim-text-offset-image-size.patch` `5af62b07…f676`（28 行） | Mu-Silicium BootShim | 中：潜在通用修复，但 112 B shim 硬编码、影响面（其他 Xiaomi/Qualcomm 机型）未核 | 先 Issue 讨论通用 vs 机型特例；附静态判据；真机探针证据更佳 |
| U4 | `patches/0006-onyxdtpublishdxe-integration.patch` `d2b56bd0…3ecb`（856 行）+ `0007-sec-producer-hob-applied.patch` `412154cc…54b1f2`（645 行） | Mu-Silicium | 低：设计未获维护者方向，自定 HOB GUID、共享 SEC 影响 92 机型（文本范围） | 草案 C 设计讨论先行；探针真机证据；拆小 PR |
| U5 | Mesa Adreno 825 设备表 backport（`patches-draft/mesa-825-backport.md` `4904d758…3fb4`，草案未应用） | **不投 Mesa 上游**（825 条目主线已有）；投 nixpkgs 或本地 overlay | 中：单文件 +28 行，checker 依据齐 | M0 拍板选 A 后先本地 overlay 验证，再议 nixpkgs PR；2027-02 前推进 |
| — | `patches/0001`（nasm extdep）、`0004/0005`（锚点草案 DO NOT APPLY）、`patches-draft/ack-counted-by-off-ny.patch`（已被 r510928 路线取代）、`sipolicy-callback.md`（未定版） | 不上游 | 本地 workaround/已被取代/未定版 | — |

## 2. 各上游提交规范核查（提交前复核当日版本）

### Linux mainline（U1）
- 邮件列表流程：`git format-patch` + `git send-email`，或 b4；收件人用
  `scripts/get_maintainer.pl` 对每个文件取（bluetooth 子系统维护者 +
  linux-bluetooth 列表；binding 另抄 devicetree 列表与 dt-bindings 维护者）。
- 每 patch 须 `Signed-off-by:`（DCO）；commit message 说明硬件、为何需要
  新 compatible、固件名（orn 模板来源须交代，不得含专有数据）。
- 提交前自检：`scripts/checkpatch.pl --strict`、`make dt_binding_check
  DT_SCHEMA_FILES=...qualcomm-bluetooth.yaml`（本地已过，提交基线须换
  mainline 最新并重跑）、`W=1` 编译对应模块。
- 拆分惯例：binding 一 patch、驱动一 patch（如涉 DT 实例再一 patch）；
  cover letter 说明测试状态——**如实写未真机测试**，不得冒充 Tested-by。
- 新 compatible 须有 binding 文档且 example 通过 DTC_CHK（本地已过）。

### Mu-Silicium（U2–U4）
- GitHub PR 流程；Inactive 机型先 Issue/Discussion 问方向（草案 A/B/C
  已备，见 UPSTREAM_DRAFT_2026-12-24 §5–7），一事一帖。
- PR 拆分：配置修正、BootShim、SEC、DXE 分别成 PR；每 PR 写影响机型、
  构建命令、静态测试、未验证项；不附 UNVERIFIED 镜像/专有二进制。
- 许可证/文件头/DCO 以仓库当日 CONTRIBUTING 为准，提交前复核。

### nixpkgs / Mesa（U5）
- Mesa 上游已有 825 条目，无可投内容；backport 只进本地 overlay 或
  nixpkgs `mesa` 包 patches（PR 须附上游 commit 引用与 checker 证据）。
- nixpkgs PR 规范：`CONTRIBUTING.md`、commit 前缀 `mesa: ...`、passthru
  tests；aarch64 构建验证缺 builder 时如实标注。

## 3. 通用门禁（全部适用）

1. 未经用户逐项批准不发送、不提交、不以用户/项目名义联系维护者。
2. 不附固件、分区镜像、`.ko`、vendor 二进制、persist/modemst/userdata、
   设备标识（序列号/IMEI/MAC/token）；日志逐行脱敏。
3. 证据分级如实标注：host-side/static/synthetic ≠ 真机验证；
   国行 `25053RT47C` 与 Global `onyx` 不混报。
4. 提交基线当日复核（上游 HEAD、状态表、CONTRIBUTING），本地记录会过期。
5. 回复/合并结果回写 DECISION_LOG/EVIDENCE_INDEX；沉默不解读为同意。

## 4. 建议顺序

U2（最小、机型配置）→ U1（价值最高，等 load_uA 口径+最好有真机证据）
→ U3（讨论后）→ U5（M0 选 A 后）→ U4（探针+设计讨论后）。
探针 NO-GO、产物 UNVERIFIED 禁刷不变；本文件未改共享看板。
