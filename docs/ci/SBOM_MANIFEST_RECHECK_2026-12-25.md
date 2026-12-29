# SBOM 清单复核（2026-12-25，主机侧，未碰设备）

> 只报不改。依据 `CI_SBOM_PREP_2026-12-25.md` §6 与
> 根 `SBOM.md` 尾节。SBOM 只记录声明输入，不证明来源、
> 许可证合规、可复现或物料完备；产物 UNVERIFIED。

## 1. 复跑一致（本线实跑）

- `docs/ci/sbom-manifest.json` 29,130 B，SHA256
  `ab0bf16d…bd0f`，与登记一致；68 条、名称 68 唯一无重复。
- `scripts/generate-sbom.py` 8,632 B，SHA256
  `ff5a1efc…4492`（§6 增强后形态；§3 旧哈希 `3adc7e1b…61db`
  为增强前，已被 §6 取代，勿单独引用）。
- 自测 **13/13 PASS**；实跑 `--flake-lock nixos/flake.lock
  --manifest docs/ci/sbom-manifest.json` 两跑字节一致，
  CycloneDX 1.5、69 组件（68+nixpkgs `b0447f794712`）、
  输出 SHA256 `4c5edddd…bb85e`，与登记 `4c5edddd…5e07`
  一致（临时件未入仓）；bom-ref 69 唯一且已排序，
  默认无时间戳，确定性口径成立。
- 字段面：68 条全部带 `onyx:evidence-grade`/`onyx:note`/
  `onyx:declared-in=SBOM.md` 三 properties；带 `license`
  7 条（Mu-Silicium、mu_basecore、openssl、systemd stub
  四件），生成件 licenses 恰 7，未实读不填口径未破；
  带 sha256 3 条（Mu-Basetools、官方 Fastboot 包、
  systemd deb）；无 `file` 字段条目（产物哈希以
  EVIDENCE_INDEX 为准的双登记回避口径不变）。
- 锚点复核：Device-Binaries 无 licenses（闭源 blob
  注记在）、Mu-Basetools 有哈希、mu_basecore 有许可证，
  与 `run-static-checks.py` `check_sbom()` 三记录
  （self-test/declared-inputs PASS、cyclonedx-schema
  SKIP）登记一致；本线未重跑全量回归（下批记账跑）。

## 2. 覆盖与漂移观察（只报不改）

- manifest 覆盖面仍为转换时口径：SBOM.md §1–§4、§7.1、
  §7.3、§8、§11.1；§5 产物与 §9–§15 增量未转，
  此后新物料亦未同步——实查 manifest 无 Mesa、btqca
  条目（overlay 草案与 btqca 草案均为 12-25 增量，
  且未接线/未启用，是否入 manifest 待集成批定版，
  不得据此称物料完备）。
- `SBOM.md` 尾二节口径已滞后：仍记「残余 B 集内容与
  userdata」「探针绑哈希授权未给」「研究包 513 条目」，
  已被现行口径取代（B 集加密上云完成、残余仅 userdata
  核心集；探针第一段已授权待主机、第二段未授权绑 v4；
  研究包现行 575 条目）。历史正文保留不改，待下批
  append-only 回填节同步。
- CycloneDX schema 仍未用官方校验器验（离线无校验器，
  结构按 1.5 手写，标推断）；CI 未启用、仓库未公开、
  公开边界与 aarch64 builder 仍待拍板。

## 3. 结论

清单与生成器静态面无漂移、确定性可复算；完备性与
许可证合规未证，覆盖增量与 SBOM.md 尾节回填待下批。
三门不变，探针 NO-GO、UNVERIFIED 禁刷。
