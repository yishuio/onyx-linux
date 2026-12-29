# ONYX 上游协作草案（Mu-Silicium onyx Inactive / Linux Boot 问题清单）

> **状态：DRAFT ONLY — 只草案，未发送。**
> 本文件是主机侧准备稿。未经用户逐项明确批准，不得把其中任何文本发到 GitHub Issue / PR / Discussion、论坛、邮件或聊天群，不得以用户或项目名义联系上游维护者。发送前须另行确认：发送账号、目标仓库、文本版本、是否公开设备状态、附件范围。
>
> **范围：主机侧。** 未接触真实设备，未执行 ADB/Fastboot，未刷写，未改 GPT/分区/槽位/AVB，未上传固件或敏感数据。
>
> **证据纪律：** 区分「上游源码/公开状态」「本地静态构建/合成测试」「第三方真机线索」「理论推断」「未知」。本地 FD 静态验收通过不等于真机执行；第三方同 SoC/同代号结果不等于本机验证。

- 日期：2026-12-24（Asia/Shanghai）
- 设备：Redmi Turbo 4 Pro，国行型号 `25053RT47C`，代号 `onyx`，SoC Qualcomm SM8735
- 注意：公开资料中 `onyx` 也与 POCO F7 相关；国行与 Global 的固件、分区与兼容性不得仅凭代号混用。向上游提问时应先声明具体型号/区域，避免把国行观察误报为全部 `onyx`。
- 本地依据：
  - [UEFI 可行性 Phase 1](boot-chain/UEFI_FEASIBILITY_PHASE1.md)
  - [DT/ACPI 发布设计](boot-chain/DT_ACPI_PUBLICATION_DESIGN.md)
  - [DtPlatformDxe 审计](boot-chain/DT_PLATFORM_AUDIT.md)
  - [SEC Arg0 管线](boot-chain/SEC_ARG0_PIPELINE.md)
  - [SEC HOB 构建记录](boot-chain/BUILD_SEC_HOB_2026-12-24.md)
  - [探针主机清单复核](boot-chain/PROBE_HOST_CHECKLIST_REVIEW_2026-12-24.md)
  - [PROJECT_STATUS 当前口径](../PROJECT_STATUS.md)
  - [EVIDENCE_INDEX](../EVIDENCE_INDEX.md)

---

## 1. 上游快照（本地已记录，发送前必须复核）

| 对象 | 本地记录 | 口径 |
|---|---|---|
| Mu-Silicium | `https://github.com/Project-Silicium/Mu-Silicium`，记录时 HEAD `96d84defd36bc14748b9d5655cdb9aa9ac7e8035`（2026-12-22，SM7225/kiev，与 onyx 无关） | 源码依据；发送前重新核对 HEAD |
| onyx 最近提交 | `97b118203ba3138caec89c6beefb8e5ec593f934`（2026-11-10，`onyx: Update Port`，Robotix22） | 源码依据；不据此推断维护者承诺 |
| onyx 状态 | **Inactive**；Display / Internal Storage / Side Buttons / USB Device Mode / Mass Storage 为 ✅；USB Host / USB PD / Windows Boot / **Linux Boot 为 ❌** | 公开状态记录；发送前复核 README/状态表 |
| CI / 成品 | CI 只构建 Active 设备；未找到可直接使用的 onyx UEFI release | 公开状态记录；不得宣称「上游从未发布」超出已查范围 |
| Device-Binaries | 记录时 HEAD `8a0af9f69b01d126f016753f8909bf2d5b4ed3b0`，含 onyx vendor DXE 二进制，作为 Mu-Silicium `Binaries` 子模块 | 源码依据；专有二进制不得随草案再分发 |
| UniXNU-onyx | `https://github.com/Firef1yfly/UniXNU-onyx`，记录时 HEAD `e7962aa660c0dba96dfae2c9664f7bea90d58095`（2026-12-06），无 tag/release | 第三方 fork/诊断线索，不是 Mu-Silicium 上游结论 |
| v4.2 release notes | 出现 “onyz” 字样，疑为 onyx 笔误；zip 内部当时未实查 | **未知**；只能礼貌询问，不能断言含/不含 onyx 镜像 |

### 1.1 先问清、不要预设的维护状态

1. `onyx` 标为 Inactive 的原因是什么：缺维护者、缺真机、缺可公开测试者、vendor 二进制问题，还是 Linux/Windows 启动未通？
2. 重新激活（Active）的最低门槛是什么：CI 构建、真机启动日志、显示/存储/USB 回归、维护者认领，分别需要哪些证据？
3. 当前贡献者与正式 maintainer 的关系如何确认？本地记录只能确认贡献者，不能确认正式 maintainer 身份；草案不得点名施压。
4. 上游更希望收到哪种贡献：小步 PR、Issue 讨论、真机测试报告、文档补丁，还是先在 fork 中证明 Linux handoff？
5. 对国行 `25053RT47C` 与其他区域 `onyx`，上游是否要求分开报告？哪些字段可公开、哪些应脱敏？

---

## 2. 本地已完成（可向上游陈述，但必须带限定词）

以下均为**主机侧**结果。向上游陈述时建议逐字保留「host-side / static only / not tested on device」限定。

### 2.1 FD 构建与打包静态验收

- 已在本地构建三代 onyx FD；最新 SEC HOB 版：
  - FD SHA256：`c3c51e90ac45e29a42d655ef57da8403963a7e7bf00f1ad63d7952f526fa7e3f`
  - 打包 img SHA256：`64ae5dd9e4b6534b102c2341e9fd39c931c194827670e9072d5d60fbaf931178`
  - 静态验收：`ACCEPT_STATIC_ONLY` 14/14
  - 标记：**UNVERIFIED，禁止刷写**；运行时零验证。
- 上游默认打包镜像在本地静态验收中被 REJECT，原因与 gzip 及 boot image header 约束有关；本地补丁版才通过静态验收。不得把静态 REJECT 写成「上游镜像真机必坏」之外的更强结论；应表述为「在我们记录的 ABL 打包约束下不满足静态判据」。
- 已记录的 ABL/BootShim 约束（来自交接资料与第三方线索，仍待本机探针证伪/证实）：
  - `text_offset` 必须为 `0`；上游 BootShim 曾填 `FD_BASE=0xA7100000`，在该 ABL 语义下可能跳出 RAM，出现 `Booting OKAY` 但 UEFI 未执行。
  - `image_size` 必须覆盖 `shim + FD`，不能只填 FD 大小；例：112 B shim + `0x300000` FD 时为 `0x300070`。
  - 压缩须为 `none`（本地 `onyx.toml` 修正）；gzip 在本地静态判据下被拒。
  - 必须保留 ABL 传入的运行时 `x0`（FDT 指针候选），不能用静态 DTB 覆盖。

### 2.2 DT 发布方向（设计 + 骨架构建，未真机验证）

- 本地结论：**DT 单发布，禁止 ACPI 与 DT 双发布。** 理由是 vendor 模块为 DT 绑定；双发布可能使 arm64 内核走 ACPI 模式，导致驱动不 probe。此为设计推断，需上游与真机证据复核。
- `EnableACPIFallback=0` 应保持；`onyx.fdf` 中 ACPI 三件套、`DtPlatformDxe`、DTB FREEFORM 段当时均被注释，且注释指向的 `sm8735-xiaomi-onyx.dtb` 在树中不存在，取消注释也不能直接构建。
- stock `DtPlatformDxe` 原样启用已被本地审计否决：
  - NV 变量写入破坏 RAM-only 前提；
  - fail-open 到 ACPI 与「不双发布」冲突；
  - pool 分配契约与保留页要求冲突。
- 替代方向：自备最小 `OnyxDtPublishDxe`（无变量/HII/ACPI 分支，fail-closed 发布 `EFI_DTB_TABLE_GUID`），已接入本地 DSC/FDF 并构建成功；SEC 生产端 HOB 与 DXE 消费端静态链闭合。
- SEC guard 合成负例 53/53 PASS；A1–A6 寄存器审计文本级关闭。两者均为合成/文本证据，不是真机证据。

### 2.3 Linux handoff 已知约束（设计层）

- GKI EFI stub 存在，但 `EFI_ARMSTUB_DTB_LOADER` 关闭：DT 只能经 EFI configuration table 进入；无 DT 时 stub 可能生成空 DTB，探针判读必须防误判。
- ABL 残留 `/chosen` initrd 地址范围可能优先于 LoadFile2；删除/净化 chosen initrd 被本地列为正确性要求，而非可选清理。
- initramfs 不得选 XZ（本地 GKI config 核查口径；发送前按候选基线复核）。
- `EFI_VARS_PSTORE=y` 是既有写 EFI 变量路径；systemd-stub/loader 也可能写 `Loader*` 变量。二者与 Mu-Silicium 变量存储的交互只能列为探针观察项，不能预称 RAM-only 无副作用。
- 本地探针打包工具拒绝 `.dtb/.dtbauto` UKI 段，强制 DT 只走配置表；真实 stub 已做合成 UKI 静态组装演练，仍非启动证据。

---

## 3. 问题清单（按上游可行动性排序）

### P0：不解决就无法可信讨论 Linux Boot

| 编号 | 问题 | 已知证据 | 未知/需上游确认 | 建议提问方式 |
|---|---|---|---|---|
| U-01 | onyx Inactive 与 Linux Boot ❌ 的具体阻塞清单 | 状态表与最近 onyx 提交已记录 | 维护者认定的阻塞排序 | 先问 roadmap/激活门槛，不直接提交大补丁 |
| U-02 | BootShim header 语义：`text_offset=FD_BASE`、`image_size=FD_SIZE` 是否为通用设计，还是 onyx/ABL 特例未适配 | 本地静态判据与第三方线索指向 `text_offset=0`、`image_size=shim+FD` | ABL 实际跳转公式、其他 Xiaomi/Qualcomm 机型是否同语义 | 附最小 diff 思路与静态判据，问应做机型特例还是通用修正 |
| U-03 | `kernel_compression=gzip` 与 ABL 期望不一致 | 本地改为 `none` 后静态通过 | 上游构建系统为何默认 gzip、是否有机型白名单 | 问配置层修正位置：`onyx.toml`、构建脚本还是文档警告 |
| U-04 | 运行时 FDT 所有权：`x0` 是否确为 ABL FDT、地址/大小/保留区如何确认 | 本地 SEC guard 按所有权先于解引用设计；静态保留区含 Kernel/XBL_DT 等 | 真机 `x0` 值、FDT 与 XBL DT 是否同一副本、RamManager 是否尊重保留 | 问上游是否有既有 HOB/协议/调试转储惯例可复用 |
| U-05 | DT 发布路径缺失：FDF 中 DtPlatform/DTB/ACPI 全注释且静态 DTB 不存在 | 源码文本核对 | 上游期望静态 DTB、运行时 FDT 透传，还是 vendor ACPI 路线 | 先讨论设计，再决定 PR 形态 |
| U-06 | ACPI 与 DT 双发布风险 | 本地设计禁止双发布，`EnableACPIFallback=0` | vendor DXE 是否会自发发布 ACPI、IortDtDxe 原地修改对象是否为同一 FDT | 问是否有机型先例与防双发布机制 |
| U-07 | RamManager/内存保留：FDT、initrd、UKI、kernel 放置区是否会被 DXE heap 覆盖 | MemoryMapLib 为静态早期映射，不是运行时整机 RAM 描述 | 运行时 memory map、保留描述符类型、加载地址冲突 | 请求真机日志格式建议：应 dump 哪些 map/HOB/配置表 |
| U-08 | GOP/菜单不可见时如何判读 | 第三方线索只到 `StartImage` 附近，面板未显示菜单、未进 OS；「倒计时」推断已降级 | 显示驱动、panel 初始化、串口可见性、按键输入 | 问最小可观测标记：串口、帧缓冲、LED/震动、USB 日志何者可接受 |

### P1：Linux handoff 与可维护性

| 编号 | 问题 | 说明 |
|---|---|---|
| U-09 | `/chosen` 净化责任归属 | initrd 地址、bootargs 白名单、随机种子删除应由 SEC、DXE 发布驱动、loader 还是内核 stub 处理？本地倾向 DXE 发布前净化副本。 |
| U-10 | initrd 通道 | LoadFile2、`initrd=`、UKI `.initrd` 三者优先级与 ABL chosen 残留的交互，需上游确认是否有既定惯例。 |
| U-11 | EFI 变量副作用 | RAM-only 探针中，pstore、systemd-stub `Loader*`、DtPlatform NV 写分别如何禁用/隔离/观察？变量存储是否落盘、是否跨重启保留？ |
| U-12 | APRIORI/DXE 排序 | 本地发布驱动放在 IortDtDxe 之后、不用 APRIORI；旧 APRIORI 修正不在补丁系列中。需问排序契约与 Depex 惯例。 |
| U-13 | SEC Arg0 传递 | 本地用 `mov x19, x0` 首指令保存、跳板恢复；A1–A6 文本审计通过，但共享 SEC 影响 92 个机型（文本范围）。上游是否接受共享路径改动，还是要求 onyx 专属 SEC/PlatformSecLib 隔离？ |
| U-14 | HOB GUID/结构 | 本地自定 GUID `ff0fe7a7-c766-4676-8a80-9b120b2c0316`、48 B 结构。向上游提交前应问是否已有可复用 GUID/HOB，避免新造私有协议。 |
| U-15 | USB Host / USB PD ❌ | Linux 首发本地 L0 只依赖 USB gadget+SSH，不把 Host/PD 当首发门；但 UEFI 菜单/外设调试可能受影响。需区分 UEFI 层与 Linux 驱动层问题。 |
| U-16 | CI 与 release | Inactive 不进 CI 时，贡献者如何获得可复现构建信号？能否先加手动 workflow、构建矩阵或文档化本地构建命令？v4.2 “onyz” 是否笔误、zip 是否含 onyx，也应一并礼貌确认。 |
| U-17 | vendor 二进制来源/许可证 | Device-Binaries 中 onyx vendor DXE 的来源、版本、再分发边界、SBOM 登记方式；本地不随草案分发专有二进制。 |
| U-18 | 构建依赖可复现性 | 本地曾遇 `mu_nasm` nuget 源超时，改用系统 nasm 并禁用 ext dep；需问上游支持的离线/镜像/锁定版本方式，避免把本地 workaround 当上游修复。 |

### P2：真机探针后才能升级为 Issue 证据的问题

以下现在只能列为观察项，不能写成 bug 报告：

1. `fastboot boot` 是否消耗 A/B slot retry 次数；失败后是否自动切槽或回落。不得建议用 `fastboot set_active` 绕过。
2. ABL 实际加载地址、FDT/initrd 放置、内存保留与静态 MemoryMapLib 的偏差。
3. 串口日志是否可见；M1–M5 标记、SEC guard 三态、DXE 发布标记的实际时序。
4. 配置表是否唯一含 `EFI_DTB_TABLE_GUID`、是否出现 ACPI RSDP、chosen 净化结果、DT 副本描述符类型。
5. GOP 是否点亮、菜单是否可操作、按键/触摸在 UEFI 层是否可用；显示成功不证明 Linux KMS/驱动可用。
6. UFS/USB 在 UEFI 层的枚举成功不证明 Linux vendor 模块可加载；KMI/CRC、签名/protected 表、CFI、DT overlay 合并完整性是另一条线。
7. 面板双供身份、DDIC、ABL 默认面板选择：离线 dtbo 参数不等于本机身份，未采集前不得向上游断言。

---

## 4. 本地补丁的上游化分类（草案判断，未发送）

| 本地补丁/产物 | 内容 | 上游化判断 | 发送前条件 |
|---|---|---|---|
| `0001-disable-mu-nasm-nuget-extdep.patch` | 禁用 nuget nasm ext dep，改系统 nasm | 多半本地 workaround，不宜直接 PR | 先问上游依赖锁定/离线构建政策 |
| `0002-bootshim-text-offset-image-size.patch` | BootShim `text_offset=0`、`image_size=shim+FD` | 潜在上游修复，但影响面需确认 | 附 ABL 语义证据、受影响机型清单、静态判据；先 Issue 讨论 |
| `0003-onyx-toml-kernel-compression-none.patch` | `onyx.toml` 压缩改 `none` | 机型配置修正候选 | 确认 ABL 期望与构建系统默认值来源 |
| `0004-sec-arg0-pipeline.patch` / `0005-sec-onyx-handoff-guard.patch` | SEC Arg0 管线与守卫接线草案 | 锚点草案，**DO NOT APPLY** 原样提交 | 以真实 diff `0007` 为准，拆小、补测试、问共享 SEC 接受度 |
| `0006-onyxdtpublishdxe-integration.patch` | OnyxDtPublishDxe 接入 DSC/FDF | 设计讨论后才可 PR | 先确认 DT 发布路线、HOB/GUID、排序与命名 |
| `0007-sec-producer-hob-applied.patch` | SEC 生产端 HOB 真实 diff | 可讨论但影响共享 SEC | 真机探针证据、A4 共享范围复核、维护者设计同意 |
| FD/img 产物 | 三代 UNVERIFIED 镜像 | **不上传、不分发、不请他人刷写** | 仅可公开哈希与构建命令；二进制分发另行审查许可证 |

---

## 5. 草案文本 A：Issue — onyx Inactive / Linux Boot 阻塞清单询问

> 以下英文仅为草案。发送前须用户批准，并按发送时上游 HEAD/状态表复核。不要附带固件、vendor 二进制、设备标识或未脱敏日志。

```markdown
Title: [onyx] Clarifying Inactive status and Linux Boot blockers

Hi, thanks for the existing onyx port.

I am doing host-side research on a Redmi Turbo 4 Pro (China model
25053RT47C, codename onyx, SM8735) and noticed onyx is currently
listed as Inactive, with Linux Boot marked as not working. I have not
tested anything on a real device yet; all results below are host-side
build/static checks only, and the images are marked UNVERIFIED.

Before preparing any patches, I would like to understand the preferred
direction:

1. What are the main blockers for onyx today: maintainer/tester
   availability, display/GOP, DT/ACPI publication, memory reservation,
   USB host/PD, or Linux handoff specifically?
2. What evidence would be needed to move onyx back to Active
   (CI build, device boot log, regression checklist, maintainer)?
3. For Linux, is the expected DT source the runtime FDT passed by ABL,
   a static DTB in the FD, or a vendor ACPI path? Should ACPI and DT
   ever be published together on this platform?
4. Are there existing HOBs/protocols/conventions for preserving the
   ABL-provided FDT pointer (x0) through SEC into DXE?
5. Is there a preferred minimal log/dump format for a RAM-only probe
   (memory map, configuration tables, chosen node, GOP status)?

Host-side notes that may be relevant:
- A local RELEASE build succeeds and passes our static packaging checks
  only after using text_offset=0, image_size covering shim+FD, and
  kernel_compression=none. Is that expected for this ABL, or should
  BootShim/config handling be generalized differently?
- In onyx.fdf, the ACPI entries, DtPlatformDxe, and the DTB FREEFORM
  section appear commented out, and the referenced static DTB does not
  seem to exist in-tree. Is runtime-FDT publication the intended path?

I am happy to split this into smaller issues or provide build logs /
static-check details if useful. I will not share proprietary firmware
or device-identifying data.

Thanks!
```

### 草案 A 发送前检查

- [ ] 用户明确批准发送及发送账号
- [ ] 复核 Mu-Silicium HEAD、onyx 状态表、最近 onyx 提交、release notes “onyz” 表述
- [ ] 确认是否公开国行型号；不公开序列号/IMEI/MAC/token
- [ ] 不声称已真机启动；保留 host-side/static only 限定
- [ ] 不附 FD/img、固件包、`.ko`、vendor 二进制或敏感分区内容

---

## 6. 草案文本 B：Issue — BootShim header 与 ABL 语义

> 仅在维护者愿意讨论打包约束、或草案 A 得到回复后再考虑单独发送。避免一次抛出全部问题造成维护负担。

```markdown
Title: [onyx][BootShim] text_offset/image_size expectations for ABL-loaded FD

While doing host-side packaging checks for onyx (no device test yet),
I found a possible mismatch between the generic BootShim header and
the ABL loading semantics recorded for this device:

- BootShim currently records text_offset as FD_BASE and image_size
  as FD_SIZE.
- Our static criteria for onyx require text_offset=0 and image_size
  covering shim+FD; otherwise the computed jump target may fall
  outside RAM even though the loader reports success.
- We also had to use kernel_compression=none for onyx packaging
  checks; gzip was rejected by our static criteria.

Questions:
1. Is text_offset=FD_BASE intentional for some Qualcomm ABL variants?
2. Should this be handled per-device (onyx.toml / platform config),
   in BootShim generically, or in the packaging script?
3. Are there other Xiaomi/Qualcomm devices with the same ABL semantics
   that should be included in the regression scope?
4. What static checks would maintainers like to see in CI for boot
   image header fields?

I can provide the exact header fields, hashes, and a minimal diff for
discussion. The resulting image is still UNVERIFIED and has not been
booted on hardware.
```

---

## 7. 草案文本 C：Discussion — DT 单发布与运行时 FDT 所有权

```markdown
Title: [onyx] Design question: runtime FDT publication for Linux handoff

For Linux on onyx, our current host-side design assumption is:

- Publish DT only; do not publish ACPI and DT together.
- Use the ABL runtime FDT as the production DT source, not a static
  in-tree DTB.
- Preserve x0 through SEC, validate ownership/bounds before
  dereferencing, publish a sanitized copy via EFI_DTB_TABLE_GUID,
  and fail closed if validation fails.
- Sanitize /chosen before publication, especially stale initrd
  addresses that may take precedence over LoadFile2/UKI initrd.

Concerns:
- Stock DtPlatformDxe writes NV variables and can fail open to ACPI,
  which conflicts with a RAM-only, DT-only probe.
- IortDtDxe may modify a DT in place; is that the same copy as x0?
- RamManager reservation behavior for FDT/initrd/kernel regions is
  still unknown without a device probe.

Is there an existing Mu-Silicium pattern for this, or would a small
platform DXE driver be acceptable? Are there preferred HOB GUIDs,
dispatch ordering rules, or log markers maintainers would want?
```

---

## 8. 若未来获批发送：协作流程与门禁

1. **先 Issue/Discussion，后 PR。** P0 设计问题未获维护者方向前，不提交共享 SEC、DT 发布驱动等大改动。
2. **一事一帖。** 状态询问、BootShim 打包、DT 设计分开发；不要把 KMI、NixOS、分区、第三方 ROM 等本地议题塞进 Mu-Silicium 上游帖。
3. **证据分级标注。** 每条结论标明 source / static build / synthetic test / third-party device report / unknown；真机日志必须注明镜像哈希、构建 commit、区域型号（脱敏）与观察方法。
4. **不请他人代刷。** 不上传 UNVERIFIED FD/img，不鼓励他人在无备份/无恢复路径时测试；探针仍须 ★备份、异地快照、风险接受与单独授权。
5. **不分发专有物料。** 固件包、分区镜像、`.ko`、ACDB/ACF、vendor DXE 二进制、persist/modemst/userdata 一律不附。
6. **脱敏。** 不公开序列号、IMEI、MAC、账号、token、精确位置；日志发送前逐行检查。Bootloader/KSU 等设备状态是否公开，须用户单独决定，不默认写入草案。
7. **PR 拆分。** 配置修正、BootShim、SEC Arg0、DXE 发布驱动、文档分别成 PR；每 PR 说明影响机型、构建命令、静态测试、未验证项。
8. **许可证/SBOM。** 新代码先确认上游许可证、署名/DCO 要求与文件头惯例；本地自定 GUID/HOB 先问是否复用既有定义。
9. **回复节奏。** Inactive 机型维护资源有限；不催促、不点名施压。无回复时保留本地 fork/补丁系列，不把沉默解读为同意。
10. **回写本地。** 若未来真的发送并收到回复，须把链接、日期、维护者原话要点与决策回写 DECISION_LOG/EVIDENCE_INDEX；本草案本身不构成已联系上游的证据。

---

## 9. 待用户决定（发送前，不在本线执行）

- [ ] 是否允许对外联系 Mu-Silicium 上游；用哪个账号/身份
- [ ] 先发草案 A，还是等 RAM-only 探针有真机日志后再发
- [ ] 是否公开国行型号、Bootloader 状态、本地补丁哈希与构建日志
- [ ] 是否愿意承担 onyx 测试者/维护者角色，或仅做一次性问题询问
- [ ] 英文文本是否需按用户语气改写；是否附中文说明（上游默认英文时不建议双语长文）
- [ ] 若维护者要求真机日志，是否满足 ★备份/异地/探针授权门禁后再采集

---

## 10. 本线结论

- 上游协作的正确第一步是**问清 Inactive 原因、Linux Boot 阻塞排序与 DT 发布期望**，而不是直接提交本地 SEC/DXE 大补丁。
- 本地最有价值的可分享材料是：打包约束静态判据、DT 单发布设计理由、stock DtPlatformDxe 否决理由、SEC/DXE 静态链与合成测试边界。
- 最大未知仍是运行时：`x0` FDT、RamManager 保留、vendor ACPI 自发发布、GOP/串口可观测性、slot retry。探针 NO-GO 不变。
- 本文件仅为草案，**未发送、未联系上游、未碰设备、未改共享看板**。
