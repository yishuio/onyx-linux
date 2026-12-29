# CI / SBOM 预备（2026-12-25，主机侧，未启用任何服务）

> 原则：公开、免费资源优先，不默认收费 API/CI/构建服务。本文只做
> 方案与脚本合成验证，不创建仓库、不启用 CI、不上传代码。
> 产物 UNVERIFIED；SBOM 记录声明输入，不证明来源/许可证合规/可复现。

## 1. 现状（已证，本地实读）

- 静态回归入口 `scripts/run-static-checks.py` 已存在（最新口径
  103 pass / 0 fail / 16 skip，见看板），不联网、不碰设备，
  天然适合 CI 首个 job。
- `SBOM.md` 是手写清单（Mu-Silicium FD 构建，2026-12-24），
  无机器可读格式、无自动生成。
- GitHub OAuth 已授权但 App 安装/仓库访问未验证（记忆口径），
  仓库尚不存在于 CI 语境。

## 2. 免费 CI 方案对比（推断/待核，启用前须查官方当期条款）

| 方案 | 免费面（待核） | 适配 | 风险 |
|---|---|---|---|
| GitHub Actions（公开仓库） | 公开仓库通常免费额度大；私有仓库有分钟数上限 | 静态回归 + SBOM 生成 + flake 求值（x86_64 runner） | 代码公开才享大额度；aarch64 原生 runner 可用性待核；专有 blob/firmware 绝不入仓 |
| GitLab CI（SaaS 免费层） | 免费分钟数有限（待核） | 同上 | 额度与 runner 规格待核 |
| Woodpecker / Forgejo Actions（自托管） | 软件免费，算力自备 | 完全可控、可接 aarch64 机器 | 需自有常开机器（当前无）；维护成本 |
| 本地 cron + 静态回归（现状延伸） | 零费用 | 现在就能跑，已有入口 | 无异地冗余、无 PR 门禁 |

推荐分阶段：**先本地 cron 化静态回归（零成本、零暴露）→ 若决定
公开源码（不含 blob/firmware/备份）再上 GitHub Actions 公开仓库 →
aarch64 全构建等原生 builder（自托管或免费额度核实后）**。
不推荐现在为 CI 把仓库公开：Binaries 无许可证、firmware 专有，
公开边界未定版（见 SBOM.md §6）。

## 3. SBOM 生成脚本（合成验证通过）

新增 `scripts/generate-sbom.py`
（SHA256 `3adc7e1b…61db`）：

- 输入：`--flake-lock`（Nix 节点→组件，含 narHash 属性）、
  `--manifest`（JSON 清单，`file` 字段自动哈希）、`--file`
  （产物文件哈希）；输出 CycloneDX 1.5 JSON。
- 确定性：组件按 bom-ref 排序去重、默认无时间戳，同输入字节
  一致，适合 CI diff 门禁。
- 自测 `--self-test` **6/6 PASS**：flake 节点解析（root 跳过）、
  重复 ref 去重、文件哈希、确定性、无时间戳、无名条目拒绝。
- 实跑：`--flake-lock nixos/flake.lock` 产出 1 组件
  （nixpkgs `b0447f794712`），输出 SHA256 `b75829ff…ad7`
  （/tmp 临时件，未入仓）。

缺口：手写 SBOM.md 的 EDK2/子模块/工具链条目未转 manifest；
许可证字段靠 manifest 声明不自动探测；未接 run-static-checks
（待批量记账时接线）；CycloneDX schema 未用官方校验器验
（离线无校验器，结构按 1.5 字段手写，标推断）。

## 4. CI job 草案（未启用，仅设计）

```yaml
# 草案，勿直接启用：公开边界与免费额度核实后另行拍板
jobs:
  static:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4  # 版本待核 pin 哈希
      - run: python3 scripts/run-static-checks.py
      - run: python3 scripts/generate-sbom.py --self-test
      - run: python3 scripts/generate-sbom.py --flake-lock nixos/flake.lock -o sbom.cdx.json
```

门禁建议：静态回归 FAIL 阻断；SBOM diff 只报告不阻断（先观察
漂移）；actions 须 pin commit 哈希（供应链，见 SBOM.md §6 教训）。

## 5. 待拍板

1. 仓库公开边界（源码/补丁/文档可公开？blob/firmware 永不入仓）。
2. aarch64 builder 来源（与 NixOS 全构建同一问题）。
3. SBOM.md 条目转 manifest 的投入时机（建议 L1 前）。

## 6. 追加（2026-12-25 SBOM 接线批，append-only）

- **manifest 转换完成**：新增 `docs/ci/sbom-manifest.json`
  （68 条，SHA256 `ab0bf16d…bd0f`），把 SBOM.md §1 源码组件
  （含嵌套子模块 8 件短 commit）、§2 extdep、§3 Python
  直接 7+传递 25、§4 工具链、§7.1 固件样本（专有不分发
  注记）、§7.3 ACK 两基线+clang r510928、§8 systemd stub、
  §11.1 dropbear 转机器可读。许可证只记 SBOM.md 实读项
  （7 条带 licenses），未读一律不填、不凭常识补；证据等级
  与注记走 `onyx:evidence-grade`/`onyx:note` properties，
  每条带 `onyx:declared-in=SBOM.md`。§5 产物与 §9–§15
  增量登记未转（产物哈希以 EVIDENCE_INDEX 为准，避免双登记
  漂移）；后续新物料入 SBOM.md 时须同步 manifest。
- **脚本增强**：`scripts/generate-sbom.py` 支持 manifest
  properties 透传（排序）、sha256 64 位小写 hex 校验；
  自测 6/6→**13/13 PASS**（新增排序、properties、无许可证
  不发明、坏/大写哈希拒绝、坏 property 拒绝、非列表拒绝）。
  实跑 `--flake-lock nixos/flake.lock --manifest
  docs/ci/sbom-manifest.json` 产 69 组件（68+nixpkgs），
  两跑字节一致，输出 SHA256 `4c5edddd…5e07`（/tmp 临时件，
  未入仓；确定性口径下可复算）。
- **接 run-static-checks**：新增 `check_sbom()` 三条记录——
  `sbom:self-test`（13/13、PASS 行数与汇总一致）、
  `sbom:declared-inputs`（真 manifest+flake 生成、确定性、
  锚点：组件数=manifest+1、Device-Binaries 无 licenses、
  Mu-Basetools 有哈希、mu_basecore 有许可证、declared-in
  全覆盖）、`sbom:cyclonedx-schema` **SKIP**（离线无官方
  校验器，结构按 1.5 手写，schema 符合性未验）。
- 边界不变：SBOM 只记录声明输入，不证明来源/许可证合规/
  可复现/物料完备；CI 未启用、仓库未公开、公开边界与
  aarch64 builder 仍待拍板（§5）。产物 UNVERIFIED，
  探针 NO-GO 不变，未碰设备。
