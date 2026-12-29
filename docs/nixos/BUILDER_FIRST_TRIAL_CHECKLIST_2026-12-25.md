# aarch64 builder 首验执行清单：nixbuild.net（2026-12-25）

承 `AARCH64_BUILDER_OPTIONS_2026-12-25.md` 推荐 1。**本清单仅细化步骤，未注册、未上传、未启用任何外部服务**；执行须用户先拍板 builder 选型，且注册/邮箱验证由用户本人完成（账号归用户，Muse 不代注册、不持有用户口令）。

目标：首次完成 `nixosConfigurations.onyx-minimal` toplevel 全构建（dry-run 口径 244 drv 待建 + 408 paths 待取，见 `NIXOS_MINIMAL_BUILD_2026-12-25.md`），只证「可构建」，不证可启动；产物仍 UNVERIFIED、禁刷，探针 NO-GO 不变。

## 0. 执行前门（全勾才进第 1 步）

- [ ] 用户拍板选 nixbuild.net 首验（备选 GitHub Actions 公开仓 / Oracle A1，见选项文档）。
- [ ] 上传面复核（本线已查，执行时复跑）：`nixos/` 仅 152K，flake 唯一输入 nixpkgs pin `b0447f79…515c`（flake.lock SHA256 `4495f180…65f`）；树内无 firmware 本体、无 .ko、无 vendor_boot 引用（`.ko` 命中仅两处注释）；`authorized-keys.txt` 只含公钥。**私钥、口令、B 集、★备份、研究包永不进构建输入。**
- [ ] 本地求值基线在手：断言 1534/0、toplevel drvPath 已求值（stage2 lsm=bpf 后复验口径）；构建前后 drvPath 必须一致，不一致即停（说明输入漂移）。
- [ ] 额度纪律定版：只用免费额度、**不启用 billing、不绑卡**；官方口径注册含 25 免费 CPU 小时、无需信用卡，未启用 billing 不收费（2026-12-25 官方页复核，执行时以账号页显示为准）。

## 1. 注册与专用钥（用户操作，Muse 旁观指导）

1. 用户在 nixbuild.net 注册并验证邮箱（无需信用卡、无需先备 SSH 钥）。
2. 生成**专用**构建钥（不复用日常钥/备用钥/Termux 钥）：官方推荐 ECDSA P-384，`ssh-keygen -t ecdsa -b 384 -C onyx-builder -f ~/.ssh/onyx-nixbuild`；daemon 用钥口令留空，权限 0600；comment 须在账号内唯一。
3. 公钥粘贴到账号 SSH keys 设置页；私钥只留本机，永不上传、不进研究包。
4. （可选）再加一把带口令的用户钥管 admin shell，与 daemon 钥分离；新钥默认全权限，可用 `default-permissions` 收紧——首验单人单钥可暂缓，记录决定即可。

## 2. 本机 SSH/Nix 配置（主机侧，可逆）

本机为非 NixOS + 便携 Nix 2.36.1，走官方 SSH Configuration + Nix Configuration 路径，不改系统级配置优先用命令行参数：

1. SSH config 加 Host 块：`Host eu.nixbuild.net`、`ServerAliveInterval 60`、`IdentityFile ~/.ssh/onyx-nixbuild`。
2. 钉 host key（Nix 无法交互确认）：known_hosts 加官方 Ed25519 行，`eu.nixbuild.net <ssh-public-key-redacted>`，指纹 `SHA256:<redacted>`（执行时与官方文档再对一遍，对不上即停）。OpenSSH ≥10.6 可选 hybrid 钉法，首验用 Ed25519 即可。
3. builders 参数（aarch64 条目，官方格式换 system）：`--builders "ssh://eu.nixbuild.net aarch64-linux - 100 1 benchmark,big-parallel,ca-derivations,kvm,nixos-test"`，配合 `--max-jobs 0`（本地不建）和 `builders-use-substitutes true`（远端直连 cache.nixos.org 拉依赖，省上行）。

## 3. 分级冒烟（逐级放行，任一失败停在该级）

1. **连通**：`ssh eu.nixbuild.net` 进 admin shell，记录 Account id、`Free CPU hours left` 起始值；对不上 25 小时口径先问清再建。
2. **小构建**：官方 first-build 形态换 aarch64（`runCommand` 写一行），验证远端调度+结果回传；查 `usage` 扣减量级是否合理。
3. **单包**：先建 toplevel 依赖中一个中等 aarch64 包（如 busybox），确认 substitute 命中率与回传体积。
4. **全构建**：`nix build .#nixosConfigurations.onyx-minimal.config.system.build.toplevel --max-jobs 0 --builders "…aarch64-linux…"`（在 `nixos/` 内，flake.lock 不更新）。全程留日志；中途查一次 `usage`，免费额度消耗过半仍未过半程即停下评估（见回退）。

## 4. 验收与留痕

- [ ] toplevel outPath 记录 + `nix path-info -rS` 闭包大小；drvPath 与第 0 步基线一致。
- [ ] `usage` 前后差 = 本次 CPU 小时消耗，写入构建记录；剩余免费额度登记。
- [ ] 构建日志、命令全文、nix 版本、flake.lock 哈希落 `docs/nixos/` 新记录（证据等级：远端构建实测，非真机验证）。
- [ ] 产物只登记不刷机；UKI v4 授权绑定不受影响。

## 5. 回退/中止

- **额度将尽**：停构建（Ctrl-C 断开即可，远端任务随连接结束；已建 drv 在远端缓存，续建不重来——此点执行时以 `builds` 命令实查为准，不预设）。不启用 billing 补额度，改走 GitHub Actions 公开仓（须用户另行批准公开）或 Oracle A1。
- **构建失败**：分清求值错（本地复现修配置）/远端资源错（重试一次）/上游包错（记录 drv 与日志，缩小到单包复现）；不为过构建改 pin、不更新 flake.lock，改动另开线评审。
- **账号/钥泄露疑虑**：admin shell `ssh-keys` 删钥即断访问；本地删专用钥与 SSH config 块即完全回退，本机无残留状态（未改系统 nix.conf 前提下）。
- **放弃首验**：不删账号亦无费用（未启用 billing）；记录放弃原因，builder 选型回到待拍板清单。

## 边界

构建内容经第三方（德国托管，官方口径）：上传的是 flake 源（152K，含公钥）与待建 drv 闭包，无专有件、无敏感数据，已在第 0 步设门。免费额度 25 CPU 小时/月、超额单价等均以执行时官方页与账号显示为准，本清单不作定版。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变。

来源：docs.nixbuild.net/getting-started（2026-12-25 抓取复核：注册/25 小时/钥型/host key/builders 格式/first build）；nixbuild.net 首页 FAQ（未启用 billing 不收费、德国托管）；本仓 `AARCH64_BUILDER_OPTIONS_2026-12-25.md`、`NIXOS_MINIMAL_BUILD_2026-12-25.md`、flake.lock 实测哈希。

## 口径回填：nixbuild.net 免费额度为不绑卡一次性（2026-12-25，append-only）

本节取代上文边界节「免费额度 25 CPU 小时/月」措辞，历史正文不回改；引用本清单额度口径以本节为准。依据 [ELAINA_BUILDER_MESA_2026-12-25.md](../ELAINA_BUILDER_MESA_2026-12-25.md) §1（伊蕾娜核查转达，本地未独立复核其公开来源原文，执行时以官方页与账号页显示为准）。

- **一次性口径**：新账户含 25 CPU 小时免费额度、支持 `aarch64-linux`、注册不需信用卡；**初始额度用完后须激活 billing（绑卡）才能继续**，激活后每月至多再给 25 CPU 小时。不绑卡应按**一次性 25 CPU 小时**理解，不得按「每月免费 25 小时」规划长期/周期性构建；第 0 步「只用免费额度、不启用 billing、不绑卡」纪律不变，且意味着首验额度耗尽即停、续建须另行拍板（绑卡激活，或改走 GitHub Actions 公开仓——须先定版公开边界——或 Oracle A1）。
- **对首验步骤的影响**：第 3 步分级冒烟的额度纪律按一次性预算执行——连通时记录 `Free CPU hours left` 起始值并与 25 小时口径对账，小构建/单包先行验证扣减量级，全构建中途查 `usage`、消耗过半仍未过半程即停下评估（第 5 步回退不变）；不得预设下月额度自动补充来摊薄本次消耗。第 4 步验收登记剩余免费额度时，须标注其为一次性额度余量、非月度刷新。
- **未决不变**：builder 选型待用户拍板（推荐 nixbuild.net 首验，注册/邮箱验证须用户本人完成）、CI 公开边界待拍板（推荐暂不公开）；未注册、未上传、未绑卡、未启用任何外部服务。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变。
