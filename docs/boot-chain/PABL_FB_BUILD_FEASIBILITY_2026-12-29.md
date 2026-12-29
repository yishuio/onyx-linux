# PABL-FB 构建可行性主机侧验证 — 2026-12-29

> 对象：WASDDestroy/post-abl-fastboot，HEAD `914a983`（2026-12-28），克隆于
> `~/workspace/pabl-fb-eval/repo`（13 MB，不入 Git）。
> 目标基线：onyx 当前 `OS3.0.303.0.WOLCNXM`。纯主机侧，未动真机、未下载固件二进制。
> 证据等级：A=代码/配置/本地实测可核；B=作者文档自述；C=推断；未知=查不到不猜。

## 结论先行

**分级：基线不兼容，须等换基线（或做一次新基线适配）。** 不是缺工具链——工具链全免费可补；
卡点是 DXE 输入被单基线哈希强锁：onyx 档案锁定 HyperOS 4 `OS4.0.4.0.XOLCNXM`，
提取脚本 Fail-Fast 校验输入 SHA-256，8 个 DXE 二进制补丁是固定文件偏移，
补丁后哈希逐件锁定。我们 OS3.0.303.0 的 vendor_boot 哈希与档案期望值不一致（本地实测，A），
直接喂 OS3 材料会在提取步被拒；强行绕过校验则补丁偏移是否命中正确指令未知，产物不可信。
31 日直发 V42 不变；PABL-FB 维持常驻阶段候选 A，前置条件见文末清单。

## 1. 构建输入清单与本地对位

| 输入 | 要求（A，仓库文档/配置） | 本地现状 | 对位 |
| --- | --- | --- | --- |
| 设备档案 | `config/devices/sm8735/xiaomi-onyx.json`，PakalaPkg | 已读全文 | ✅ |
| 闭源 DXE 来源 | 从锁定基线固件提取：uefi ELF（SHA `9421d88d…`）、vendor_boot（SHA `f95107c4…`）、Android DTB（SHA `1fa1615f…`），期望 73 个 raw 文件，含两块面板 XML | 本地只有 OS3.0.303.0 官方包与 A 槽分区备份（boot/dtbo/init_boot/recovery/vbmeta/vendor_boot），无 uefi 分区备份；已提取 vendor_boot SHA `4a050d92…` ≠ 期望 `f95107c4…` | ❌ 基线不对 |
| DXE 补丁 | 8 件（SPMI/WDog/Clock/UFS/UsbConfig/EXFG/Pmic/Charger），固定偏移写指令，补丁后 SHA 逐件锁定于档案 `patched_dxe_sha256` | 补丁表在仓内可读 | ⚠️ 偏移版本特定，见 §2 |
| 上游源码 | mu_aloha_platforms 锁定提交 `14ef986c…` + 15 子模块，setup 脚本浅克隆 | 未克隆（见 §3 安全拦截） | 可补，免费 |
| 工具链 | WSL2 Ubuntu 22.04 / CI Ubuntu 24.04 + LLVM-14、Python 3.11 锁定依赖（edk2-pytool 等）、nuget.exe + mono | 本机 Ubuntu、Python 3.12.3、clang 23、mono 已有；无 python3.11、无 LLVM-14、无 nuget | 可补，免费：apt/官方源装 python3.11 与 llvm-14，nuget 由 setup 脚本按哈希下载 |
| NO_AVB 运行时输入 | OS3.0.11.0 旧 abl + GPT 更名 + VBH 静态回退（档案内含 OS4.0.4.0 的 VBH digest） | 本地无 OS3.0.11.0 abl | ❌ 且属刷写步，须逐步授权 |

## 2. 基线差异分析

- 提取脚本自述 "Enforces single-baseline Fail-Fast verification"（A）：输入 uefi/vendor_boot/DTB
  哈希、PE .reloc、补丁后哈希任一不符即中止。设计上就不接受跨基线材料。
- 补丁形态（A）：如 ClockDxe 在偏移 `0x04200` 写一条分支、SPMIDxe 两处写 `mov w0,#0; ret`，
  均为绝对文件偏移，无模式匹配。OS3.0.303.0 的 DXE 与 OS4.0.4.0 是否同源、偏移是否漂移：
  **未知**——本地无 OS4 材料可比对，仓库文档未述跨版本兼容性，不猜。
- 即使 DXE 本体同源，档案的 VBH digest、bootimg os_patch_level（2026-10-01）也绑定 OS4 基线，
  NO_AVB 首装回退值不可沿用 OS3。
- 因此「在 OS3.0.303.0 上构建」实际等于「为 OS3.0.303.0 做一次新基线适配」：
  重新提取、逐件核对 8 个补丁落点、重锁哈希、重算 VBH，工作量与风险接近新增机型档案，
  且产物仍需真机验证。收益不抵成本，不推荐在调试阶段做。

## 3. 主机侧实测记录与卡点（单列）

已实测（A）：
- 仓库克隆成功，HEAD `914a983` 与评估基线一致，13 MB。
- 本地材料盘点：OS3.0.303.0 官方 tgz 在盘（约 10.8 GB）；已提取镜像仅 boot/vbmeta/
  vbmeta_system/vendor_boot 四件；A 槽分区备份 7 件，无 uefi/abl/xbl。
- vendor_boot 哈希比对不一致（`4a050d92…` vs 期望 `f95107c4…`），提取步必然 Fail-Fast。
- 工具链盘点：Python 3.12.3（需 3.11）、clang 23（需 LLVM-14）、mono 有、nuget 无。

**卡点一（执行拦截）**：克隆内容未通过运行时执行风险检查，构建/干跑其脚本被系统拦截，
本次未运行 setup/build/extract 任一脚本，未克隆 mu_aloha 子模块。结论基于静态阅读与本地哈希实测；
真要实跑构建，须用户明确同意后另行安排隔离环境。
**卡点二（基线哈希）**：如上，OS3 材料进不了提取步，这是设计行为不是故障。
**卡点三（输入缺失）**：OS4.0.4.0 固件材料、OS3.0.11.0 旧 abl 本地均无；
按任务约束未下载固件二进制。

## 4. 常驻阶段采用前置清单

1. 基线决策：升 HyperOS 4 `OS4.0.4.0.XOLCNXM`（与官改/KSU 现状的兼容成本另评），
   或等作者扩基线；不做 OS3 私自适配。
2. 材料准备：OS4.0.4.0 线刷包本地提取（哈希对档案）、OS3.0.11.0 abl、boot 与 LUN4 GPT 全量备份。
3. 构建环境：隔离环境装 Python 3.11 + LLVM-14 + nuget/mono，克隆锁定提交上游，
   跑 extract → build → verify 全链，产物哈希与 Release 对照。
4. 恢复骨干：EDL 自救能力为作者官方前置，我们恢复骨干未成立，须先补。
5. 真机步逐步授权：刷 boot_a、改 GPT、降 abl、清数据，每步单独确认；
   电池温控警告（菜单久留/无人充电）写入操作规程。
6. UKI/ESP 实测：在 PABL-FB 上验证 BOOTAA64.EFI 与 NixOS UKI 引导、DTB 交接，
   此项无公开实测，是采用决策的最后一道门。

## 5. 判读

调试阶段维持 U-Boot 入口与 31 日 V42 计划。PABL-FB 构建本身无付费或闭源工具障碍，
唯一硬门槛是基线；常驻阶段若决定升 OS4 基线，构建链可在一台隔离主机上完整复现。
