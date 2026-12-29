# PABL-FB（WASDDestroy/post-abl-fastboot）参考评估 — 2026-12-29

> 评估对象：https://github.com/WASDDestroy/post-abl-fastboot ，版本 v3.1.0，HEAD `914a983`（2026-12-28）。
> 证据等级：A=代码/配置可核；B=作者文档自述含实机记录；C=推断。
> 本文件为参考评估，不构成任何刷写授权。全部产物对 onyx 仍 UNVERIFIED、禁止刷写。

## 结论先行

PABL-FB 是目前唯一公开的、带 onyx 完整档案且有真机验证记录的 Post-ABL EDK2/UEFI 方案，
三引导目标（PABL-FB 菜单 / UEFI ESP / Android 尾随内核）正是 ONYX-LINUX 常驻形态想要的形状。
但它与我们当前状态**不对位**：基线锁定 HyperOS 4 `OS4.0.4.0.XOLCNXM`（Android 17），
NO_AVB 还需降级刷入 OS3.0.11.0 的旧版 `abl` 并改 GPT 分区表（vbmeta 更名）。
我们当前是 `OS3.0.303.0.WOLCNXM` 官改系统、AVB flags=1、B 槽当前不可用未定性。
**判读：常驻阶段的强候选与形态蓝图，调试阶段不替换 U-Boot 入口；31 日直发 V42 不变。**
融合路径：U-Boot 链打通 USB/SSH 后，常驻载体二选一时把 PABL-FB 作为 UEFI ESP 方案实测对象。

## 1. onyx 档案与对位（单列）

| 项 | PABL-FB onyx 档案 | 我们当前 | 对位 |
| --- | --- | --- | --- |
| 机型 | Redmi Turbo 4 Pro / onyx / 25053RT47C，SM8735，PakalaPkg（silicon Sm8750） | 同机型 | ✅ |
| 固件基线 | `OS4.0.4.0.XOLCNXM` 单一基线提取 DXE/DTB/面板 XML | `OS3.0.303.0.WOLCNXM` 官改 | ❌ 需先升 OS4 或按其基线重提取 |
| NO_AVB 条件 | 旧版 abl（`OS3.0.11.0.WOLCNXM`，bootloader 3.0.306.0，仅 abl 不需 xbl）+ GPT 更名 `vbmeta_a→xbmeta_a`、`pvmfw_*→qvmfw_*` | flags=1 只关 hashtree，flags=3 已实测禁区 | ❌ 机制完全不同：它绕开 vbmeta 分区而非关校验 |
| 槽位 | 按槽 A 适配；警告小米平台原厂 Fastboot 直接切槽易黑砖，须 OTA/线刷到 A | 当前 A 槽，B 槽不可用未定性，三禁含不切 B | ⚠️ A 槽一致，但其全量 OTA A→B 流程我们不能照走 |
| 显示 | 1280×2772 DSC VID，原厂 Panel_O10U_42_02_0a/36_02_0b XML | 面板 mdss_dsi_o10u_42_02_0a、CSOT | ✅ 同面板族 |
| 内存图 | UEFI FD 0xFF300000/4MiB、ramoops 0xA3500000、Display 0xFC800000/43MiB、GIC 0x17100000/0x17180000 ITS 0x17140000 | 与我们 live 采集一致（ramoops/splash/GIC 全对上） | ✅ 互印 |

适配状态证据（B 级，作者文档）：v3.0.0 #236 构建真机完成菜单启动、尾随内核引导、
GREEN 清数据首启与 noavb-orange 免清数据进系统、全量 OTA A→B 迁移、KernelSU root 保留；
v3.1.0 #244 构建复测菜单/尾随/系统启动通过；#249 仅版本号差异、静态校验过。
Release 节奏：v3.0.0 于 2026-12-26 发布，项目仍标 Alpha。Issue 量小（个位数），
有一例 dada 机型 UFSDxe 崩溃已关。无第三方独立复现记录，证据封顶作者自述+代码可核。

## 2. 启动链机制

- 载体：`uefi_onyx_nosb_v4.img`（BootImg v4，约 2.69 MB），BootShim + LZMA 压缩 FD，
  ABL 加载后跳 0xFF300000 执行 EDK2；闭源 DXE（65 组件）从用户本地原厂固件提取并打
  8 个二进制补丁（Clock/SPMI/WDog/UFS/UsbConfig/EXFG/Pmic/Charger），仓库不含闭源二进制（A）。
- 合体 boot：PABL-FB 占 boot 分区前段（尾随区起始 0x800000），安卓 boot.img 作为
  「尾随内核」紧凑存储（含 AVB0 元数据供 KeyMint 读 VBH），`fastboot flash boot/kernel_boot`
  自动落尾随区，`fastboot flash pabl_fb` 只更新前段。形态与 SunUEFI 合体 BOOT 同族，
  差别：SunUEFI 是 piano 单机项目，PABL-FB 是多设备框架 + NO_AVB + 增强 Fastboot + OTA Bridge。
- ESP 引导：Primary Boot OS 三选一（pabl/esp/android）持久化于 misc 0x1000，
  ESP 为标准 UEFI 引导路径（BDS）。文档未给 BOOTAA64.EFI/UKI 实测记录，ESP 细节证据 B-。
- RAM-only 试运行：**未见文档支持**。安装路径即刷 boot_a + 改 GPT + 换 abl；
  其 `fastboot boot` 是 PABL-FB 自身提供的功能（内存引导二进制），不是用原厂 ABL
  RAM 试运行 PABL-FB 的已验证路径。理论上 BootImg v4 可被 `fastboot boot` 送入，
  但 NO_AVB 前提（vbmeta 更名+旧 abl）不满足时 ABL 校验行为未知，且我们 flags=1
  下 v4 镜像历史表现（V1/V7）不佳。判读：不可假设可 RAM 试运行，须作者确认或自研验证。

## 3. 对我们路线的影响

- UEFI ESP 引导 NixOS UKI：形态现成（三目标切换、misc 持久化、音量键强制进菜单），
  但 UKI/BOOTAA64 实测缺失，EFI 变量持久性、DTB 交接（其 linux-onyx.dtb 仅 72 字节桩）
  均未验证。我们的 UKI v4 候选可在常驻阶段以此为载体试，但先决条件是基线对位。
- USB：UsbConfigDxe/UsbfnDwc3Dxe 原厂 DXE 提供 Fastboot gadget（枚举在 UEFI 层），
  与我们 Linux 内核 dwc3 枚举卡点不同层，不直接解 V42 问题；但证明同机 USB 硬件链
  在原厂 DXE 下可枚举，对照价值在 PHY/时钟初始化顺序（ClockDxe 补丁跳过二次重初始化，
  与我们 RCG 投票链判读同方向，B 级旁证）。
- 显示/触控：显示走原厂面板 XML + SimpleFb，1280×2772 已适配；触控无驱动记录，
  菜单靠音量+电源键（与我们大字页观测纪律兼容）。
- 与 U-Boot 路线对比：U-Boot 入口 RAM-only 零写、容器自有、调试期最优；
  PABL-FB 常驻形态完整（菜单/ESP/OTA/伪 GREEN 锁态）但安装即写分区+改 GPT+降 abl，
  且许可为非商业个人使用（上游 EDK2/Mu 部分 BSD），不可把其原创代码并入我们发行物，
  只能整件使用或借形态自研。**判读：保留 U-Boot 打通链，PABL-FB 列常驻阶段候选 A，
  自研合体 BOOT（借 SunUEFI/PABL 形态）为候选 B，届时以基线对位成本再选。**

## 4. 风险与授权边界

以下每一步均为真机不可逆或高风险，须用户针对那一步单独授权，笼统批准不替代：
刷 boot_a、改 GPT（partition:4）、降级刷 abl、EDL 操作、清 metadata/userdata、
OTA 迁移、B 槽相关任何动作。另：Alpha 稳定性（偶发竞态黄屏寄存器转储）、
电池温控警告（UEFI 阶段温度采样被补丁恒定化，严禁无人值守充电/久留菜单）、
伪回锁 GREEN 上下文对 KeyMint/Play Integrity 的长期影响未知、非商业许可约束。
推荐 EDL 自救能力为其官方前置；我们恢复骨干未成立，此项不满足。

## 5. 下一步建议（不改变现计划）

1. 31 日照常 RAM-only 直发 V42，判读表不变。
2. 主机侧可先行：按其 onyx 档案核对内存图/DXE 清单与我们采集的差异（零写入）；
   向作者确认 RAM-only 试运行与 OS3 基线可能性（用户亲笔短句，附真机背景）。
3. 常驻阶段决策点再评估：升 OS4.0.4.0 基线成本 vs 自研合体 BOOT 成本。
