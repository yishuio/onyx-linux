# PABL-FB OS3 基线适配可行性研究（2026-12-29）

纯主机侧静态研究：未动真机、未刷写、未运行仓库脚本。仓库克隆 `~/workspace/pabl-fb-eval/repo`，onyx 档案 `config/devices/sm8735/xiaomi-onyx.json`，补丁说明 `docs/adaptation/xiaomi.md`。

## 结论先行

**分级：中等——需逐件逆向定位，但大概率可重定位，不必等升 OS4 才有机会；真正的门槛不在偏移，在输入缺失与验证路径。**

- 8 个补丁中 5 个（SPMIDxe、QcomWDogDxe、UFSDxe、UsbConfigDxe、EXFG）在 onyx OS4 与全部 SM8750 机型（haotian/dada/xuanyuan/warsaw/annibale/piano，OS4.0.4–4.0.8）偏移逐字相同，说明这批 DXE 是跨机型共享构建、跨小版本稳定。OS3 同代构建大概率同偏移或小漂移。
- 3 个机型相关补丁（ClockDxe、PmicDxe、QcomChargerDxeLA）onyx 已与 SM8750 家族不同，证明这三件随 SoC/构建批次漂移，OS3 适配须独立定位——与作者给新机型适配时的做法相同（字符串/特征常量锚点重定位）。
- **本地无 uefi 分区材料**：本地只有 OS3.0.303.0 官方包部分提取（boot/vendor_boot/vbmeta）与 A 槽 7 件分区备份，无 uefi.elf、无 abl/xbl。DXE 本体不在手，偏移漂移无法本地实测，只能按跨机型证据估级。补齐输入（官方 OS3 线刷包全量或真机只读 dump uefi_a）是适配第一步。
- 验证只能刷机试：无 RAM 试运行，适配产物第一发即写 boot_a + 改 GPT + 降 abl，属真机不可逆，须逐步授权且 EDL 自救前置我们不满足。

## 1. 8 个补丁意图清单

| 模块 | 补丁点 | 意图 |
|---|---|---|
| ClockDxe | 1 | 跳过 Clock_DriverInit 末尾二次时钟重初始化，保留 ABL 显示时钟状态 |
| SPMIDxe | 2 | 拦截 SPMI 写路径、跳过 Post-ABL 二次初始化（只读 PMIC 环境） |
| QcomWDogDxe | 1 | 跳过二次看门狗初始化 |
| UFSDxe | 3 | 保留 ABL 已初始化 UFS 控制器，跳过二次 IOMMU/UFS 初始化 |
| UsbConfigDxe | 2 | 跳过二次 USB IOMMU 绑定，ExitBootServices 保留 USB0 状态 |
| EXFG | 1 | 跳过电荷泵 I2C 写初始化，只留只读遥测 |
| PmicDxe | 3（含 176B 跳板） | 跳过二次 PMIC 初始化、SPMI 长写写保护、pm_chg_get_vbatt 重定向 EXFG 只读协议 |
| QcomChargerDxeLA | 2 | 跳过 BATT_THERM ADC 查询，固定返回 25°C（温控失效警告来源） |

共同主题：Post-ABL 环境下禁止二次初始化与硬件写，只读复用 ABL 状态。补丁字节多为 `mov w0,#0; ret`（00008052c0035fd6）与相对跳转，意图清晰、可移植。

## 2. 本地 OS3 材料对照

- vendor_boot.img SHA256 `4a050d92…` ≠ 档案期望 `f95107c4…`（OS4），提取步必然被拒——已知。
- vendor_boot header v4、page 4096、DTB 段 966,790 B，与 OS4 形态同构；DTB model 预期同为 Tuna SoC（未逐字核）。
- uefi.elf：本地缺失。DXE 模块存在性/版本/大小无法对照，标未知。
- abl/xbl：本地缺失。NO_AVB 需 OS3.0.11.0 旧 abl，本地亦无。

## 3. 偏移漂移估级（跨机型证据）

- 共享构建证据：5 件偏移跨 7 机型、OS4.0.4–4.0.8 全同；xuanyuan 文档明言 5 件与 haotian 未打补丁字节完全一致。annibale EXFG 二进制不同但锚点定位偏移相同。
- 漂移量级样本：EXFG piano +8 B；QcomChargerDxeLA 各机型 0xDD00–0xE218 区间（最大差 0x518）；PmicDxe 跳板绑定地址逐版本重算（gBS/GUID/缓存槽三址）；ClockDxe onyx 0x4200 vs 家族 0x40E4（差 0x11C，不同构建）。
- 推断 OS3（Android 16）相对 OS4（Android 17）：DXE 属高通平台层，跨大版本可能换构建批次。5 件共享件小漂移概率高；3 件机型件须按作者方法逐件锚点重定位（BATT_THERM 字符串、pm_post_pmic_initialization 特征常量、cp_i2c_init 调用分支均为已公开锚点）。
- 锚点唯一性：作者文档记载 annibale 用字符串唯一引用定位成功，方法可复用；OS3 模块不在手，无法预验唯一性。

**估级：中等。** 不是改哈希的小活，也不是从零逆向；是「补齐输入 + 8 件逐件锚点验证 + 3 件重定位 + 跳板三址重算」的标准新基线适配，与作者给每个新机型做的事同量级。

## 4. 官改叠加变量

- 我们运行官改系统，vbmeta flags=1（只关 hashtree）。伪回锁 GREEN 依赖原厂 VBH 链摘要；官改 boot/vbmeta 与官方不同，摘要必然不符——酷安帖亦注明移植包缺 vbmeta 摘要被检测器识破。适配官方 OS3 不等于适配官改现状。
- 可行形态仍是：官方基线 + PABL-FB 载体 + ESP 放 NixOS UKI。官改层在该形态下被官方基线替代，官改功能（KSU 等）需在尾随内核侧重建。
- B 槽当前不可用未定性；PABL-FB 流程按 A 槽适配、OTA A→B 迁移，全量 OTA 路径与 B 槽现状冲突，须先定性。

## 5. 工作量与风险清单

工作量（主机侧）：补齐 OS3 官方全量材料 → 提取 64 DXE + 73 RawFiles 对照 → 8 件锚点验证/重定位 → 跳板重算 → 构建与静态校验。工具链免费可补（LLVM-14/Python3.11/nuget）。仓库脚本执行须隔离环境与用户明确同意（此前执行风险检查未通过）。

风险：
- PMIC/SPMI/EXFG 补丁错位可能供电异常甚至硬件损坏（作者明令警告）；温度恒定 25°C 使 UEFI 阶段温控失效。
- 验证刷机试：写 boot_a、改 GPT、降 abl、可能清数据；EDL 自救前置不满足；B 槽未定性。
- 许可非商业个人使用，适配成果仅自用。
- 与当前关键路径关系：不解内核 dwc3 枚举；常驻阶段候选，不应抢占 31 日 V42 与 USB 通关资源。

## 建议

机会真实存在，量级中等。排序：先通 USB（31 日 V42）→ 常驻阶段决策时二选一（升 OS4 用现成档案 / OS3 适配自研）。若选适配，第一步补齐官方 OS3 全量材料并主机侧提取对照，再估实测漂移。
