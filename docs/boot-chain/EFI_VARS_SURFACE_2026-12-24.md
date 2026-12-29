# EFI 变量面观测清单（2026-12-24，并行 BL）

> 主机侧设计 only：未碰设备、未改共享看板/历史文档。本文把散落在
> [RAMOOPS_2026-12-24.md](RAMOOPS_2026-12-24.md) §3、
> [SYSTEMD_STUB_SOURCE_EVAL_2026-12-24.md](SYSTEMD_STUB_SOURCE_EVAL_2026-12-24.md) §3、
> [DT_PLATFORM_AUDIT.md](DT_PLATFORM_AUDIT.md)、
> [GKI_STUB_CONFIG.md](../kernel/GKI_STUB_CONFIG.md) §6 的变量写入面
> 合并为一张写入者清单 + 探针观测表。不构成上机授权；探针 NO-GO 不变。

## 0. 前提与口径

- RAM-only 前提 = 「什么都没写」：任意 EDK2 载荷改 NVRAM
  （`uefivarstore` 512 KiB）即不再是纯 RAM-only
  （[UEFI_FEASIBILITY_PHASE1.md](UEFI_FEASIBILITY_PHASE1.md) §5.2，
  持久化副作用`未知`）。
- Mu-Silicium 变量后端行为`未知`：`SetVariable` 是否真落
  `uefivarstore`、是否跨重启保留、与 HyperOS 变量是否共存，
  均无证据。**不得假设「大概不落盘」**（DT 审计同口径）。
- 观测目标不是证明「没写」，而是逐写入者标注
  预期/非预期/未知，使任何变化可归因；读不到基线记`未知`，
  不为采集而写任何东西（runbook P-05/§6 口径不变）。

## 1. 写入者清单（全集，按阶段）

| # | 写入者 | 阶段 | 变量/形态 | 证据等级 | 当前处置 |
|---|---|---|---|---|---|
| V-1 | stock `DtPlatformDxe` | DXE | `DtAcpiPref`，NV+BootServices；缺失/非法/loader 失败三情形无条件写，写失败阻断 DT 发布 | 源码依据（审计 :172–183） | **已否决入 FV**，自备驱动替代；探针中若出现该变量=镜像装配错误，立即停 |
| V-2 | `OnyxDtPublishDxe`（自备） | DXE | 设计上无变量/HII/ACPI 分支，只做配置表发布 | 源码依据+静态检查 | 预期零写入；出现任何变量变化不得归因于它，先查 V-3/V-4 |
| V-3 | 厂商 DXE 二进制集（QcomPkg 等） | DXE/BDS | 未知：闭源二进制是否 `SetVariable` 无清单 | `未知` | 最大未知面；只能靠前后 diff + 逐项排除归因，禁止预称无副作用 |
| V-4 | EDK2 通用驱动（`VariableRuntime`/`BdsDxe` 在 DXE.inc 内） | BDS | 理论上可写 `BootOrder`/`BootNext` 类标准变量；本树是否触发未核 | 理论兼容 | 观测项：标准变量名出现变化记非预期，上报后专项评估 |
| V-5 | systemd-boot loader（257.13 已取） | loader | `Loader*` 变量读写，volatile 为主，具体集合随版本变 | 源码/手册依据（集合未逐项核） | 预期内但须逐项登记；NV 属性的 `Loader*` 记非预期 |
| V-6 | systemd-stub（UKI 内） | stub | 同 V-5 面；与 loader 同版本同源 | 同上 | 同上；stub 与 loader 两次写入须在时间线上可区分（见 §3） |
| V-7 | 内核 `EFI_VARS_PSTORE` | 内核运行期 | pstore console/crash 记录写 EFI 变量；样本 `=y` 且默认启用（`DEFAULT_DISABLE` 未设） | 样本实测（IKCONFIG）+源码依据 | RAMOOPS §3 三选一未定版；首选 cmdline 禁用 efivars 后端，未定版前探针镜像不得默认放行 |
| V-8 | 内核/userspace 其余路径 | 运行期 | `EFIVAR_FS=n`、`EFI_BOOTLOADER_CONTROL=n`（样本）：无 efivarfs、无 bootctl 写 BootOrder、无 `LoaderEntryOneShot` 钩子 | 样本实测 | **负面清单**：generation/条目管理走 ESP 文件；若观测到 userspace 变量写，说明候选 config 偏离样本，先查 config |
| V-9 | SecureBoot 链 | 构建期 | 构建默认关（`-s` 未启用走 BaseCryptLibNull）；签名 stub/shim 已否决 | 源码依据 | 预期无 `SecureBoot`/`db`/`MokList` 类写入；出现即装配错误 |

注：V-5/V-6 的具体变量名集合（如 `LoaderInfo`/`LoaderEntrySelected`
类）本文**未逐项核对 257.13 手册/源码**，只作观测候选名登记，
不得引用为已证集合（主机侧续查见 §5 H-2）。

## 2. 探针前（主机侧可先行，全部未执行项明示）

- [ ] H-1 镜像禁止项扫描复核：FV 内无 stock DtPlatformDxe、
      SecureBoot 关、cmdline 含 efivars pstore 禁用参数
      （V-7 选 1 时；参数名以 r15 `efi-pstore.c` 文本核对为准，
      RAMOOPS R-2 未关闭）。
- [ ] H-2 257.13 loader/stub 变量集合文本核对：手册+源码列出
      变量名/属性（volatile vs NV）/触发条件，填入 §1 V-5/V-6
      预期表；核对前预期表为空=任何 `Loader*` 变化都记「待归因」，
      不得事后追认为预期。
- [ ] H-3 候选内核 final `.config` 复核 `EFI_VARS_PSTORE`/
      `EFIVAR_FS`/`EFI_BOOTLOADER_CONTROL` 三项与样本一致；
      偏离须登记理由（V-7/V-8 口径以候选为准重述）。
- [ ] H-4 基线采集方式定版：`uefivarstore` 只读元数据类别
      （大小/哈希类，不导出内容、不记设备标识）；
      读不到的降级口径=全程`未知`+判定降 INCONCLUSIVE 相关子项，
      不得用「无变化证据」冒充「无变化」。

## 3. 探针中观测（与日志模板 §5 时间线对齐）

| 时点 | 观测 | 判读 |
|---|---|---|
| T0 前 | 基线元数据登记（H-4） | 无基线则 §4 diff 整体记`未知` |
| DXE/BDS 段 | 屏幕/串口标记与变量面无直接观测手段 | 此段写入（V-3/V-4）只能事后 diff 归因，不得现场干预 |
| loader/stub 段 | 记录是否经 loader 菜单、UKI 直启或 ESP 条目 | 决定 V-5 与 V-6 哪个写入者在场；两者都在场时变化不可拆分，记合并归因 |
| 内核段 | stage-1 回报 pstore 后端清单 | 含 efi 后端且 V-7 未选 1/2 定版=非预期，触发 §4 上报 |
| 退出/复位后 | 只读复读元数据与基线 diff | 见 §4 判定表 |

## 4. 事后判定表（任一非预期→下次探针前专项评估）

| 结果 | 判定 | 下一步 |
|---|---|---|
| 无变化（有基线且 diff 为空） | RAM-only 前提本项 PASS | 证据包登记哈希；不外推为「后端不落盘」 |
| 仅预期集内变化（H-2 已填表且属性相符） | PASS（带登记） | 逐项写入探针日志；volatile 变化跨重启消失与否另记 |
| `DtAcpiPref`/SecureBoot 类出现 | FAIL（装配错误） | 停：查 FV 组成与构建参数，不以写变量「修正」 |
| pstore 记录落变量（V-7 未定版） | 非预期 | RAMOOPS §3 三选一必须定版后才谈下一次 |
| 未知变量/标准变量变化（V-3/V-4 面） | 非预期，未归因 | 上报；逐项排除法定位写入者前，RAM-only 口径降级为「未证」 |
| 基线或复读缺失 | `未知` | 子项 INCONCLUSIVE；不得引用为无副作用证据 |

## 5. 未关闭

- V-3 厂商二进制变量面、V-4 本树触发条件、变量后端落盘/
  跨重启/与 HyperOS 共存语义：全部`未知`，探针观测项
  （上游草案 U-11 同项，未发送）。
- H-1..H-4 均未执行；V-7 三选一未定版（RAMOOPS §3）。
- 本文不改变 L0 冻结、DT 单发布、探针 NO-GO 与
  UNVERIFIED 禁止刷写口径；变量写入的显式接受（改变
  RAM-only 前提）须用户单独批准，默认不选。
