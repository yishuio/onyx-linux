# aarch64 builder 免费方案调研（2026-12-25）

需求：NixOS onyx-minimal toplevel 全构建（244 drv 待建，aarch64 原生；本机 x86_64 无 binfmt、内存不足）。公开免费优先；额度均**待核**（以开通时官方页为准，搜索结果含未来日期条目，不作定版）。

| 方案 | 形态 | 免费额度（待核） | 门槛/风险 |
|---|---|---|---|
| GitHub Actions `ubuntu-24.04-arm` | CI 原生 arm64，公开仓标准 runner 免费 | 公开仓 4 vCPU/16GB/14GB SSD，标准用量免费（官方文档口径） | 须公开仓（研究包已分享协作，公开与否用户定）；14GB 磁盘对 toplevel 偏紧，须裁剪/缓存；单 job 时长上限待核 |
| nixbuild.net | Nix 远程 builder 服务，支持 aarch64-linux | 注册含 25 免费 CPU 小时、无需信用卡（官方 getting-started 口径） | 免费额度用完即付费，须设硬上限防超额；构建内容经第三方 |
| Oracle Always Free A1 | 自有 ARM VM 装 Nix 作 remote builder | 1,500 OCPU 小时+9,000 GB 小时/月 ≈ 2 OCPU/12GB，200GB 存储（官方文档口径，2026 年曾减半，待核） | 注册需卡验证（用户仅招行万事达借记卡，能否过待核）；容量抢占、闲置回收；2 核构建慢但可常驻缓存 |
| nix-community builder | 社区 80 核 Ampere 共享机 SSH 构建 | 免费 | 仅知名社区成员/受信任者，申请不确定，不作主线 |
| 本机 binfmt/qemu-user | 模拟构建 | 免费 | 已评估：慢且内存不足，不推荐全构建，仅冒烟 |

## 推荐

1. **首选 nixbuild.net 免费额度**做首次 toplevel 全构建验证：零公开、零绑卡、原生 aarch64，25 CPU 小时对 minimal 大概率够（待实测）；用前设额度警戒，不自动续费。
2. **长期 GitHub Actions 公开仓 arm runner**：若用户同意公开仓，免费可持续，配 Cachix 公开缓存（免费）缓解 14GB 磁盘。
3. Oracle A1 作常驻备选，前提是借记卡能过验证且抢到容量；不为此绑信用卡。

未开通任何账号，未上传构建内容。探针 NO-GO 不变。

来源：docs.github.com hosted runners reference；docs.nixbuild.net/getting-started；docs.oracle.com Always Free Resources；discourse.nixos.org nix-community builder 公告（2025-01-09）。均 2026-12-25 检索，额度待开通时复核。
