# ONYX-LINUX：USB gadget 配置离线核查（NCM+ACM）

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735，HyperOS 3 / Android 16，原厂内核 6.6.77 GKI，ACK 基线 `android15-6.6-2025-03` commit `8d05d8f2439f6a6659b324db458b27fb2f53bb50`）
- 日期 / 上游访问日期：2026-12-24（Asia/Shanghai）
- 性质：**离线只读文本研究。** 未接触设备，未 adb/fastboot，未克隆/运行上游代码，未装依赖、未构建、未登录账号；仅读本项目文档、公开网页与公开源码文本 API（android.googlesource `?format=TEXT`、GitHub API 只读）。本文只新增本文件，不改 fragment、不改设计稿。
- 前置：`INITRAMFS_USB_DESIGN.md` §0 结论 3 / §2.1 核查清单、`../kernel/KERNEL_REUSE_FEASIBILITY.md`、`../kernel/ACK_FRAGMENT.md`、`kernel/onyx-systemd.fragment`、交接包 `~/workspace/user/files/ONYX_LINUX_PACKAGE.md` USB/config 段（行 712、1485、1600–1608）。
- 证据等级：`已验证（本项目）`（交接资料实机只读采集）/ `已验证（第三方）`（公开项目真机记录，本项目未复现）/ `源码依据`（公开源码/config 文本）/ `理论兼容` / `未知`。defconfig 缺项 ≠ 关闭（Kconfig 默认/select 可拉起）；defconfig 有项 ≠ 实机 config 必然如此（KSU/SUSFS 补丁面 `未知`，见 KERNEL_REUSE_FEASIBILITY §2.1）。

## 0. 核心结论

1. **NCM+ACM 在 ACK 基线层可离线确认到 `源码依据` 级，且是内建（`=y`）而非模块。** 精确基线 commit 的 `arch/arm64/configs/gki_defconfig`（785 行）含 `CONFIG_USB_GADGET=y`、`CONFIG_USB_CONFIGFS=y`、`CONFIG_USB_CONFIGFS_ACM=y`、`CONFIG_USB_CONFIGFS_NCM=y`、`CONFIG_USB_CONFIGFS_ECM=y`、`CONFIG_USB_CONFIGFS_EEM=y`、`CONFIG_USB_DWC3=y`、`CONFIG_TYPEC=y`、`CONFIG_NET=y`。`USB_CONFIGFS_ACM/NCM` 为 bool，分别 `select USB_U_SERIAL+USB_F_ACM` / `select USB_U_ETHER+USB_F_NCM+CRC32`（`drivers/usb/gadget/Kconfig` 同 commit 文本核对）；`USB_CONFIGFS` `select USB_LIBCOMPOSITE`，后者 `select CONFIGFS_FS`。故 `F_ACM/F_NCM/U_SERIAL/U_ETHER/LIBCOMPOSITE/CONFIGFS_FS` 虽未在 defconfig 中显式出现，Kconfig 依赖链上被拉起为内建——这是 select 语义推导，仍须在未来主机侧 `olddefconfig` 后复核存活（§4 H 项），不得只凭本文断言最终 `.config`。
2. **onyx 实机层仍未确认到 gadget function 级。** 交接资料实机摘录只有 `CONFIG_USB=y`、`USB_DWC3=y`、`USB_GADGET=y`、`USB_CONFIGFS=y`、`TYPEC=y`、模块 `dwc3_msm`/`usb_f_gsi`/`usb_f_qdss` 已加载（`已验证（本项目）`）；`CONFIG_USB_F_NCM/F_ACM`、`CONFIG_USB_CONFIGFS_NCM/ACM` 未在摘录中出现。实机 `USB_GADGET/CONFIGFS/DWC3=y` 与基线 defconfig 一致，增强了「function 亦为基线内建」的推论强度，但当前运行内核含 KSU/SUSFS 补丁、补丁范围 `未知`，故 onyx 侧只能标 `源码依据`（基线）+ `未知`（实机全量 config），**不能标 `已验证（本项目）`**。
3. **主机侧枚举不能证明 gadget 侧可用（命名空间陷阱，本次核查实锤其必要性）。** onyx 摘录的 `CONFIG_USB_NET_CDCETHER=m`、`USB_NET_CDC_NCM=m`、`USB_NET_CDC_EEM=m` 是主机侧 usbnet 驱动；且基线 defconfig 中只有 `USB_NET_CDC_EEM=m`，`CDCETHER/CDC_NCM` 两行**不存在**——即这两项来自基线之外的 vendor/系统配置层，与 gadget 侧 `F_NCM` 无任何对应关系。同理 defconfig 的 `CONFIG_USB_ACM=m` 是主机侧 CDC-ACM 串口驱动，不是 `USB_F_ACM`。任何以这三项 `=m` 论证 gadget NCM/ACM 可用的说法均不成立。
4. **fragment 无需为 NCM+ACM 追加任何项。** 既定 fragment（`DEVTMPFS/FHANDLE/AUTOFS_FS/CRYPTO_USER_API_*` + tmpfs pin）不含 USB 项，yupei 的 `kernel/yupei-linux.fragment`（1322 B，文本核对）同样不含任何 USB/CONFIGFS 行——同 SoC 第三方在不改 USB config 的前提下已真机跑通 USB NCM gadget + SSH（`已验证（第三方）`）。基线已内建 = 零改动 = 对 vendor 模块 KMI CRC 零新增风险。可选的「pin」处置见 §3.2，默认不加。
5. **RNDIS 是唯一明确不在基线内的 function。** defconfig 无 `CONFIG_USB_CONFIGFS_RNDIS` 行（亦无 `USB_F_RNDIS`）；Kconfig 中其为 bool、`select USB_U_ETHER+USB_F_RNDIS`。Windows 主机场景（INITRAMFS_USB_DESIGN 决策点 D-USB-2）若确需 RNDIS，属 fragment 新增项，须单独做布局论证 + CRC 比对（§3.3），不得顺手加入。
6. **UDC 侧的真正未知不在 config，而在角色/ADSP 链。** 控制器 glue 是 vendor 模块 `CONFIG_USB_DWC3_MSM=m`（MiCode `sun_perf.config`，`源码依据`），onyx 实机 `dwc3_msm` 已加载（`已验证（本项目）`）；但 UDC 是否在 peripheral 角色下注册、是否依赖 ADSP `charger_pd` PDR、强制 peripheral 的 sysfs 节点路径，onyx 上全部 `未知`（yupei 为 `/sys/devices/platform/soc/*.ssusb/mode=peripheral` 且需启动 ADSP，`已验证（第三方）`，不得照抄路径）。这是本核查的最大未知（§5）。

## 1. 逐项核查表

列说明：onyx = 交接资料实机摘录；yupei = 同 SoC 第三方项目记录；ACK = 基线 commit `8d05d8f2439f6a6659b324db458b27fb2f53bb50` 的 `gki_defconfig` + Kconfig 文本；厂商 BSP = MiCode `onyx-v-oss`（`58e48d87fdc02f1e2978547f75ea524962217cc5`，6.6.56 世代）`arch/arm64/configs/vendor/sun_perf.config` 文本。访问日期均为 2026-12-24，URL 见 §6。

| 项 | onyx 证据 | yupei 证据 | ACK GKI defconfig 证据 | 厂商 BSP 证据 | 证据等级 | 缺口 | fragment 追加？布局中性判断 |
|---|---|---|---|---|---|---|---|
| `CONFIG_USB_GADGET` | `=y`（实机摘录） | NCM gadget 真机可用（蕴含） | `=y`；menuconfig tristate，`select USB_COMMON+NLS` | sun_perf 无此行（属 GKI 层） | 已验证（本项目） | 无 | 否。已内建，零改动 |
| `CONFIG_USB_CONFIGFS` | `=y`（实机摘录） | 未单列；其 gadget 组装方式未在 PORTING.md 明示 configfs 与否 | `=y`；tristate，`select USB_LIBCOMPOSITE` | sun_perf 无此行 | 已验证（本项目） | yupei 组装路径细节未知，不影响 onyx 基线结论 | 否。已内建 |
| `CONFIG_USB_CONFIGFS_ACM` | 摘录未出现 | PORTING/README 无 ACM 记录（仅 NCM+SSH） | `=y`；bool，`depends USB_CONFIGFS+TTY`，`select USB_U_SERIAL+USB_F_ACM` | sun_perf 无此行 | 源码依据（基线）；onyx 实机未知 | ①实机 config 全量未采；②`TTY` 未在 defconfig 显式出现，依赖链须 olddefconfig 复核 | 否。基线已 `=y`；若 olddefconfig 后丢失，先归因依赖而非加 fragment |
| `CONFIG_USB_CONFIGFS_NCM` | 摘录未出现 | USB NCM gadget 第一里程碑、SSH over USB 真机可用 | `=y`；bool，`depends USB_CONFIGFS+NET`（`NET=y` 在 defconfig），`select USB_U_ETHER+USB_F_NCM+CRC32` | sun_perf 无此行 | 已验证（第三方，yupei）；源码依据（onyx 基线） | onyx 实机未采；yupei 内核为更新世代 GKI（6.6.118 出厂），与 onyx 基线非同一 commit | 否。基线已 `=y` |
| `CONFIG_USB_CONFIGFS_ECM` | 摘录未出现 | 无记录 | `=y`；bool，`select USB_U_ETHER+USB_F_ECM` | sun_perf 无此行 | 源码依据 | 同 ACM | 否。已内建，可作 NCM 后备 function，无需新增 |
| `CONFIG_USB_CONFIGFS_EEM` | 摘录未出现 | 无记录 | `=y`；bool，`select USB_U_ETHER+USB_F_EEM+CRC32` | sun_perf 无此行 | 源码依据 | 同上 | 否。已内建；设计未采用，仅记录 |
| `CONFIG_USB_CONFIGFS_RNDIS` | 摘录未出现；主机侧 `USB_NET_RNDIS_HOST` 未启用（实机） | 无记录 | **无此行**；Kconfig bool，`select USB_U_ETHER+USB_F_RNDIS` | sun_perf 仅 `# CONFIG_USB_NET_RNDIS_WLAN is not set`（主机侧无关项） | 源码依据（基线缺失）；onyx 实机未知 | 是否被 vendor 层在别处打开未知（onyx_perf 未取到，§5） | **默认否**。新增 = bool 拉起 `F_RNDIS=y` 内建，布局影响预期小但未证；仅 D-USB-2 触发时单独评审+CRC（§3.3） |
| `CONFIG_USB_F_NCM` | 摘录未出现；无 `usb_f_ncm.ko` 记录 | 蕴含于 NCM gadget 可用 | defconfig 无显式行；tristate，由 `CONFIGFS_NCM=y` select 拉起为内建；Makefile `obj-$(CONFIG_USB_F_NCM) += usb_f_ncm.o` | sun_perf 无此行 | 源码依据 | 实机形态（y/m/无）未采；预期内建、无 `.ko`，stage-1 模块清单不应列它 | 否。select 链已覆盖 |
| `CONFIG_USB_F_ACM` | 摘录未出现 | 无记录 | 同上，由 `CONFIGFS_ACM=y` select 拉起；`usb_f_acm.o` | sun_perf 无此行 | 源码依据 | 同上；另 `/dev/ttyGS*` 节点与 `DEVTMPFS` 缺失的交互见 INITRAMFS §2.1-4 | 否 |
| `CONFIG_USB_F_ECM` / `F_RNDIS` / `F_EEM` | 摘录未出现 | 无记录 | ECM/EEM 由对应 CONFIGFS bool select 拉起；RNDIS 无拉起者 | sun_perf 无此行 | 源码依据 | 同上 | 否（RNDIS 见上行） |
| `CONFIG_USB_LIBCOMPOSITE` | 摘录未出现 | 蕴含 | defconfig 无显式行；tristate，`depends USB_GADGET`，`select CONFIGFS_FS`，由 `USB_CONFIGFS=y` select 拉起；`libcomposite.o` | sun_perf 无此行 | 源码依据 | 实机未采 | 否 |
| `CONFIG_USB_U_SERIAL` / `USB_U_ETHER` | 摘录未出现 | 蕴含（NCM 侧） | tristate，分别由 `CONFIGFS_ACM` / `CONFIGFS_NCM/ECM/EEM` select 拉起；`u_serial.o`/`u_ether.o` | sun_perf 无此行 | 源码依据 | 实机未采；`U_SERIAL_CONSOLE`（gadget serial console）状态未核，见下 | 否 |
| `CONFIG_CONFIGFS_FS` | 摘录未出现（但 Android configfs gadget 正常工作为旁证，不作证据） | 蕴含 | defconfig 无显式行；`fs/configfs/Kconfig` tristate，由 `USB_LIBCOMPOSITE` select 拉起 | sun_perf 无此行 | 源码依据 | 实机未采；挂载点（`/sys/kernel/config` vs Android `/config`）为 userspace 约定，非 config 项 | 否 |
| `CONFIG_USB_DWC3`（核心） | `=y`（实机摘录） | dwc3-msm 真机工作 | `=y`；tristate，`depends (USB\|\|USB_GADGET)&&HAS_DMA`，模式 choice 默认 `DUAL_ROLE`（USB 与 GADGET 均开时） | sun_perf 无此行（核心属 GKI 层） | 已验证（本项目） | 模式 choice 的实机取值（HOST/GADGET/DUAL_ROLE）未采；`USB=y`+`GADGET=y` 使 DUAL_ROLE 为 Kconfig 默认推导，标源码依据 | 否。已内建；模式不得经 fragment 改动（改 choice 即改角色语义与布局面） |
| `CONFIG_USB_DWC3_MSM`（vendor glue/UDC） | 模块 `dwc3_msm` 已加载（实机）；FDT `ssusb@a600000` `qcom,dwc-usb3-msm`、`dwc3@a600000` `snps,dwc3` | dwc3-msm 仅 device mode 创建 UDC，须强制 peripheral + 启动 ADSP | ACK 树无此项（vendor 专有）；ACK 内 `USB_DWC3_QCOM` 存在但 defconfig 未启用 | `CONFIG_USB_DWC3_MSM=m`（sun_perf） | 已验证（本项目，模块存在）；源码依据（=m） | **最大缺口**：UDC 注册条件、角色控制节点、ADSP 依赖、与 `usb_role` switch（实机 `/sys/class/usb_role/a600000.ssusb-role-switch/role=none`）关系，onyx 全未知 | 否。vendor 模块，原厂提供；fragment 不得触碰。stage-1 须按 `modules.dep` 闭包加载它及其依赖 |
| PHY：`USB_MSM_EUSB2_PHY` / `USB_M31_MSM_EUSB2_PHY` / `USB_MSM_SSPHY_QMP` | FDT `hsphy@88e3000` `qcom,usb-snps-eusb2-phy` okay；`ssphy@88e8000` `qcom,usb-ssphy-qmp-dp-combo` disabled（实机） | 未单列 | defconfig 无此行（vendor 项） | 三项均 `=m`（sun_perf） | 已验证（本项目，FDT）；源码依据（=m） | HS PHY 模块在 onyx 的确切 `.ko` 名与加载闭包未填实；SS PHY disabled 对 USB2 NCM 无影响（理论兼容） | 否。vendor 模块 |
| `CONFIG_TYPEC` / 角色链 | `TYPEC=y`；Type-C `data_role=host [device]`、`power_role=source [sink]`、PD 3.0、UCSI/altmode 存在（实机） | 角色经 ADSP `charger_pd` PDR + pmic_glink | `TYPEC=y`（defconfig） | sun_perf 本次 grep 未见 TYPEC 行（不作推断） | 已验证（本项目，Android 侧状态） | Linux userspace 下无 ADSP 时角色能否切 peripheral 未知（D-USB-1） | 否 |
| `CONFIG_USB_F_GSI` / `F_QDSS` / `F_CCID` / `F_CDEV` + 对应 `CONFIGFS_F_*` | `usb_f_gsi`、`usb_f_qdss` 已加载（实机） | 未单列 | defconfig 无此行（vendor 项） | 全部 `=m`（sun_perf：`USB_F_GSI/QDSS/CCID/CDEV`、`USB_CONFIGFS_F_GSI/QDSS/CCID/CDEV`、`USB_F_FS_IPC_LOGGING`） | 已验证（本项目）+ 源码依据 | GSI（modem 数据面）是否自动绑定 UDC 抢占 stage-1 gadget 未知；stage-1 不加载它们即可规避（设计已定），但其模块若在 first-stage 闭包内被连带加载须核查 | 否。不加载、不启用 |
| 主机侧 `USB_NET_CDCETHER` / `USB_NET_CDC_NCM` / `USB_NET_CDC_EEM` | 三项均 `=m`（实机摘录） | — | defconfig 仅 `USB_NET_CDC_EEM=m`；`CDCETHER/CDC_NCM` **无行** | sun_perf 无此三行 | 已验证（本项目）；源码依据（基线差异） | 两项 `=m` 的来源层（vendor fragment/system_dlkm 模块清单）未定位；与 gadget 无关，仅防误读 | 否。与 gadget 无关，不得以此论证 function 可用 |
| 主机侧 `CONFIG_USB_ACM` | 摘录未出现 | — | `=m`（defconfig，主机侧 CDC-ACM 驱动） | sun_perf 无此行 | 源码依据 | 防与 `USB_F_ACM` 混淆 | 否 |
| `CONFIG_U_SERIAL_CONSOLE`（gadget serial console） | 未知 | 无记录 | 本次未核（不在 defconfig grep 命中内；Kconfig 位置待查） | 未核 | 未知 | 决定 `console=ttyGS0` 是否可用（INITRAMFS §4.3 降级链第 1 级） | 否（暂）。若缺失且确需，新增须单独论证；ACM getty 不依赖它 |

## 2. 证据链说明

### 2.1 为什么「基线内建」推论对 onyx 有强度、但仍不是实机验证

- 基线定位精确：原厂 `/proc/version` 的 `g8d05d8f2439f6` 对应 ACK commit `8d05d8f2439f6a6659b324db458b27fb2f53bb50`（KERNEL_REUSE_FEASIBILITY §2.1，`源码依据`）。本次直接读该 commit 的 defconfig/Kconfig 文本，不是读相近分支。
- 实机摘录与基线在已采项上逐项吻合：`USB_DWC3/GADGET/CONFIGFS/TYPEC=y`、`USB_NET_CDC_EEM=m` 均与 defconfig 一致（`已验证（本项目）`×`源码依据`）。吻合项越多，未采项偏离基线的先验越低——但这是推论，不是证据。
- 反例同在摘录内：`CDCETHER/CDC_NCM=m` 不在基线 defconfig，证明出厂 config 确有基线外层（vendor/system 叠加）；叠加层理论上也能关掉某个 CONFIGFS bool。且运行内核含 KSU/SUSFS，补丁面 `未知`。故 function 级结论封顶 `源码依据`。
- 自建路线（a′）下此推论自动升级：自建内核的 config 由我们以 defconfig+fragment 生成，`CONFIGFS_ACM/NCM=y` 是构建输入而非推测；剩余风险只剩 olddefconfig 依赖存活与 CRC 比对，均为主机侧可验项（§4）。纯原厂二进制路线（a）则永远停在推论级，除非取得全量 config.gz。

### 2.2 yupei 证据的适用边界

- yupei（同 SM8735）真机：USB NCM gadget 为第一里程碑、SSH over USB（172.16.42.1）可用、USB-C host/device 双模式可用（README/PORTING.md，`已验证（第三方）`）；其 fragment 不含 USB 项，证明「GKI 基线 USB config 原样 + vendor dwc3-msm 模块」足以支撑 NCM gadget，无需 config 改动。
- 边界：yupei 出厂内核 6.6.118（更新世代 GKI）、其构建基线与 onyx 的 2025-03 commit 不同；yupei 无 ACM 记录，ACM 可用性不能由 yupei 转移；yupei 的 peripheral 强制路径与 ADSP 前置是其板级事实，onyx 只能作假设清单（D-USB-1），不能作结论。

### 2.3 厂商 BSP 证据的适用边界

- `sun_perf.config`（onyx-v-oss，6.6.56 世代）证明 vendor 层以 `=m` 提供 dwc3-msm glue、三类 PHY、GSI/QDSS/CCID/CDEV function——即 gadget 框架与 NCM/ACM/ECM function 不在 vendor 层、只在 GKI 层，与基线 defconfig 的分工自洽（`源码依据`）。
- 边界：该分支比出厂（6.6.77/Android 16 世代）旧一个世代且无 `onyx-w-oss`；`onyx_perf.config` 本次因 GitHub API 限流未取到（§5），sun 层之上的 onyx 板级 config 叠加 `未知`。BSP 证据只用于「分工结构」判断，不用于断言出厂 config 逐项值。

## 3. fragment 处置

### 3.1 不追加（默认结论）

NCM+ACM 所需全部 config 项在基线 defconfig 中已 `=y` 或被 select 拉起，`kernel/onyx-systemd.fragment` 现有 8 项（5 新增 + 3 pin）无需增删。零改动即对 KMI CRC 零新增风险，这是最强的布局中性论证——强于任何「新增但预期中性」的论证。stage-1 模块清单相应修正：`usb_f_ncm`/`usb_f_acm`/`libcomposite`/`u_ether`/`u_serial` 预期为内建、无 `.ko` 可加载，清单中只列 vendor 侧 `dwc3_msm` + PHY + 平台闭包（INITRAMFS §1.2 第 1 层据此填实，属设计稿后续修订，本文不落改）。

### 3.2 可选 pin（不推荐默认启用）

可考虑把 `CONFIG_USB_CONFIGFS_NCM=y`、`CONFIG_USB_CONFIGFS_ACM=y` 以 pin 形式加入 fragment，防未来基线漂移静默丢 function。代价：fragment allowlist 与 checker 须同步扩展并逐项写理由（ACK_FRAGMENT 规则）；且 pin 的「no-op」前提是基线确为 `=y`——本次已以 defconfig 文本证实该前提（`源码依据`），故 pin 相对基线确为 no-op、布局风险为零。取舍：当前基线已钉死 commit，漂移风险低；pin 的收益在换基线时才兑现。建议：换基线评审时再加，现在不加，保持 fragment 最小 allowlist。

### 3.3 RNDIS 的条件处置

仅当 D-USB-2 判定主机必须为 Windows 且 NCM 开箱驱动实测不可用时，才评审新增 `CONFIG_USB_CONFIGFS_RNDIS=y`：其为 bool，拉起 `USB_F_RNDIS` 为内建（`U_ETHER` 已内建）；新增代码面为一个 function 驱动，不给导出结构体加字段的预期成立，但按既定纪律「默认有罪」——须走 CRC 全量比对（KMI 计划）后才可定版，且 `=m` 化路径不存在（bool 无模块形态；单独 `USB_F_RNDIS=m` 不注册 configfs function 类型，此点为 Kconfig 结构推导，`理论兼容`，评审时须在树内复核）。在此之前 fragment 不预置 RNDIS。

### 3.4 明确禁止的 fragment 动作

- 不得为「确保可用」把已内建项改 `=m` 或反之（改变符号导出/CRC 面，且内建 function 无 `.ko` 交付路径）。
- 不得改 `USB_DWC3` 模式 choice、不得加 `USB_DWC3_QCOM` 替代 vendor `dwc3_msm`（两 glue 并存/抢 probe 风险，`理论兼容`级警告，未实测）。
- 不得用主机侧项（`USB_NET_CDC_NCM` 等）冒充 gadget 修复。

## 4. 验收清单

`[主机]` 离线/构建侧可验；`[上机]` 须用户单独授权的 RAM-only 探针；`[采集]` 只读采集授权后可做。本文不授权任何一项的执行。

- [ ] H-USB-1 `[主机]` 基线 config 存活复核：ACK 基线 commit 上 `gki_defconfig` + 现 fragment 合并、`olddefconfig` 后逐项断言 `USB_GADGET/CONFIGFS/CONFIGFS_ACM/CONFIGFS_NCM/CONFIGFS_ECM/LIBCOMPOSITE/F_ACM/F_NCM/U_SERIAL/U_ETHER/CONFIGFS_FS/DWC3/TYPEC` 均为 `=y`（含 select 拉起项与 `TTY` 依赖链）；任一丢失先归因 Kconfig 依赖，不直接加 fragment。此项同时关闭 §1 表中全部「select 推导」缺口。
- [ ] H-USB-2 `[主机]` CRC 门：候选内核 `Module.symvers` 与原厂 `.ko` 全集（含 `dwc3_msm`、PHY、GSI 等 USB vendor 模块）逐符号比对，USB 相关模块 mismatch 为零（承 KMI_OFFLINE_CHECK_PLAN；样本完整性为前置）。
- [ ] H-USB-3 `[主机]` stage-1 模块闭包填实：以 `modules.dep` 计算 `dwc3_msm` + HS PHY + 平台层闭包，确认清单内无内建 function 的虚构 `.ko`、无 GSI/QDSS 连带加载；体积入 manifest。
- [ ] H-USB-4 `[主机]` configfs 组装虚拟演练（INITRAMFS H-4）：dummy UDC 上 NCM+ACM 双 function 组装/拆解、主机侧双接口识别、ACM 读写、NCM ping/SSH。
- [ ] C-USB-1 `[采集]` 全量 `/proc/config.gz` 只读导出（或官方固件包离线提取 boot 镜像 ikconfig），逐项核对 §1 表 onyx 列全部 `未知`，含 `U_SERIAL_CONSOLE`、DWC3 模式 choice、`CONFIGFS_RNDIS` 实机值。注意 KSU/SUSFS 可能伪装 config 可见性，须与基线 defconfig 交叉，差异项单独记录不轻信。
- [ ] C-USB-2 `[采集]` vendor_dlkm/system_dlkm/vendor_boot ramdisk 的 USB 相关 `.ko` 清单与 `modules.load/dep/blocklist` 全文，只读枚举，确认 `dwc3_msm`/PHY 的确切文件名与闭包、140 个未匹配模块中是否有 USB 件。
- [ ] D-USB-a `[上机]` UDC 出现条件：无 ADSP / 有 ADSP 两条件分别记录，peripheral 强制节点路径与取值实测，D-USB-1 决策有据（承 INITRAMFS D-1）。
- [ ] D-USB-b `[上机]` NCM+ACM 枚举：主机侧 VID/PID/序列号/双 function 与设计一致，ACM getty 可登录、NCM 静态 IP 可 ping、SSH 密钥登录成功（承 INITRAMFS D-2）。
- [ ] D-USB-c `[上机]` GSI 不抢占：stage-1 不加载 `usb_f_gsi` 时 UDC 绑定稳定；若闭包连带加载，记录其绑定行为。
- [ ] D-USB-d `[混合]` Windows/macOS 主机识别实测，D-USB-2（RNDIS 是否新增）决策有据（承 INITRAMFS D-9）。

## 5. 未知项与核查路径

1. **最大未知：onyx 上 UDC 的注册条件与角色/ADSP 链。** config 层已基本闭环（基线内建 + vendor glue 模块存在），但「dwc3_msm 在 Linux userspace、无 Android USB HAL 时能否进入 peripheral 并注册 UDC」无 onyx 证据。核查路径只有上机探针 D-USB-a（RAM-only、逐项授权）；离线侧可先以 MiCode 树 `drivers/usb/dwc3/dwc3-msm-core.c` 文本核对 `mode` sysfs 节点与角色逻辑（本次未读该文件，列为后续离线项；注意其 include 未发布的 mca 头文件，文本可读、不可构建）。
2. onyx 实机全量 config 未采：function 级 `未知` 的关闭路径为 C-USB-1（设备 `/proc/config.gz` 只读导出或官方固件离线提取，均待用户授权；本文未执行、未下载固件）。
3. `onyx_perf.config` 与 yupei 世代 `sun_perf.config` 本次未取到：GitHub API 未登录限流（403 rate limit，2026-12-24），按纪律停止该 provider 的继续请求。核查路径：限流恢复后以同一 commit 重读 `arch/arm64/configs/vendor/onyx_perf.config`（MiCode `58e48d87…`）与 yupei-w-oss（`370782f6…`）对应文件，补 §1 表厂商 BSP 列的板级叠加项；预期不改变核心结论（function 在 GKI 层），但 RNDIS 是否被板级层打开须以此为准。
4. `U_SERIAL_CONSOLE` 状态与 `console=ttyGS0` 可用性 `未知`，路径同 C-USB-1 或 ACK 树 Kconfig 文本核对。
5. 主机侧 `CDCETHER/CDC_NCM=m` 的来源层未定位，与 gadget 无关，仅为防误读的完整性缺口；路径为 C-USB-2 的模块清单核对。

## 6. 来源清单（URL + commit/版本 + 访问日期 2026-12-24）

- 本项目：`docs/nixos/INITRAMFS_USB_DESIGN.md`、`docs/kernel/KERNEL_REUSE_FEASIBILITY.md`、`docs/kernel/ACK_FRAGMENT.md`、`kernel/onyx-systemd.fragment`；交接包 `~/workspace/user/files/ONYX_LINUX_PACKAGE.md`（USB 段行 712、1485、1600–1608）。
- ACK：https://android.googlesource.com/kernel/common @ `8d05d8f2439f6a6659b324db458b27fb2f53bb50`（`deprecated/android15-6.6-2025-03` HEAD）——`arch/arm64/configs/gki_defconfig`（785 行，USB/CONFIGFS 相关行全量 grep）、`drivers/usb/gadget/Kconfig`、`drivers/usb/dwc3/Kconfig`、`drivers/usb/gadget/Makefile`、`fs/configfs/Kconfig`，均以 `?format=TEXT` 只读文本取得。
- MiCode：https://github.com/MiCode/Xiaomi_Kernel_OpenSource @ `onyx-v-oss` `58e48d87fdc02f1e2978547f75ea524962217cc5`——`arch/arm64/configs/vendor/sun_perf.config`（GitHub API 只读文本）；同仓 `yupei-w-oss` `370782f6fadd2e9cd25d23dc96a325bcb98470a7` 本次因 API 限流未读到 config 文件（见 §5-3）。
- yupei 第三方：https://github.com/KoryoSony/arch-xiaomi-pad8 @ `master` `623f98275210b5e65109da1f2cb65686551eaf56`——README（USB-C host/device、USB networking for SSH、172.16.42.1）、`docs/PORTING.md`（NCM gadget 里程碑、dwc3-msm peripheral 强制与 ADSP 前置、fragment 构成）、`kernel/yupei-linux.fragment`（1322 B，无 USB/CONFIGFS 行）。

> 本文为离线核查，不含可刷写产物、不授权设备操作。结论一句话：NCM+ACM 在 ACK 基线层已内建、fragment 无需追加（`源码依据`+同 SoC `已验证（第三方）`）；onyx 实机 function 级确认与 UDC 角色链仍 `未知`，分别待只读采集授权与 RAM-only 探针授权。

---

## 追加（2026-12-24 并行 U）：r15 基线复核指针

本文以 `8d05d8f2…` 为基线的表述已被基线修正取代：样本原厂基线为 r15 `4a507830…`。以样本 IKCONFIG 文本复核的结论见 [../kernel/R15_BASELINE_RECHECK_2026-12-24.md](../kernel/R15_BASELINE_RECHECK_2026-12-24.md) §1：NCM+ACM 内建、RNDIS 缺失、DUAL_ROLE 均升级样本实测；`U_SERIAL_CONSOLE` 样本为关（未知关闭）；**`USB_DWC3_QCOM=y` 已内建于样本 final 并与 vendor `dwc3_msm` 并存**，本文 §1/§3.4 关于该项的推断不得再引用。UDC/角色链未知与探针门禁不变。
