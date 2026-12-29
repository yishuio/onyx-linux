# ONYX-LINUX 最小 initramfs / USB gadget 设计细化

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735，Adreno 825，16 GB RAM，HyperOS 3 / Android 16，内核 6.6.77 Android GKI）
- 日期：2026-12-24（Asia/Shanghai）
- 性质：**UNVERIFIED 设计稿。** 云端只读设计：未接触设备，未执行 adb/fastboot，未刷写、未写分区、未构建 initramfs、未在任何主机或虚拟机上实测本文的 configfs 步骤。本文只新增本文件，不修改 `nixos/` 草案；文中配置片段与步骤均为草案，不得据此打包或上机。
- 前置阅读：`NIXOS_MINIMAL_DESIGN.md`（最小系统、存储与回滚边界）、`FLAKE_STATIC_CHECK.md`（尤其 P1-1 登录死锁、P1-3 USB gadget 未实现）、`../hardware/PANEL_TOUCH_DEEPDIVE.md` §3（无显示/无触摸降级：USB NCM+ACM+SSH 先行、ramoops、盲操作规避）、`../boot-chain/UEFI_FEASIBILITY_PHASE1.md`（FDT/initrd 所有权、ramdisk 保留、DT 发布均未解）。
- 证据等级：`已验证（本项目）`（交接资料只读采集）/ `已验证（第三方）`（公开项目真机记录，本项目未复现）/ `源码依据` / `理论兼容` / `未知`。
- 红线：RAM-only 先行；不写关键分区、不改槽位、不重锁、不禁用 AVB/verity；一切上机与破坏性操作需用户单独授权。公开免费路线，不依赖付费服务或闭源主机工具。

## 0. 核心结论（先读）

1. **stage-1 的第一职责不是挂 rootfs，而是先建立可观测通道。** 顺序定为：早期日志 → USB gadget（NCM 网络 + ACM 串口）拉起 → 再尝试 UFS/rootfs → switch_root 或落入 emergency shell。理由：onyx 无真串口、显示未证（`已验证（本项目）`+`未知`，见 PANEL_TOUCH_DEEPDIVE §3）；若先挂 rootfs 再拉 gadget，挂载阶段挂死将完全不可观测。gadget 在主机侧枚举成功本身就是「内核活着且已过 stage-1 中段」的外部信号（`已验证（第三方）`：yupei 第一里程碑即 USB NCM gadget 出现）。
2. **登录死锁必须在构建期 fail-closed，而不是上机后补救。** 现草案 `authorizedKeys.keys = [ ]` + 禁密码 + root 锁定 + `wheelNeedsPassword=true` 且用户无密码 = SSH、控制台、sudo 三路全断（FLAKE_STATIC_CHECK P1-1，`已验证（本项目）`文本事实）。本文 §3.5 给出注入路径与构建断言：**空 authorizedKeys 的镜像禁止产出**，更禁止上线；sudo 路径必须与 SSH 路径同时闭环。
3. **NCM+ACM 复合 gadget 是 L0 既定形态，但 onyx 上的 function 可用性仍是 `未知`。** 已知仅为 `dwc3_msm`、`CONFIG_USB_GADGET/CONFIGFS/TYPEC=y`、`CDCETHER/NCM/EEM=m`（`已验证（本项目）`枚举）。注意命名空间陷阱：`CONFIG_USB_NET_CDC_NCM`/`CDCETHER` 是**主机侧**驱动，gadget 侧是 `CONFIG_USB_F_NCM`/`CONFIG_USB_F_ECM`/`CONFIG_USB_F_ACM` 与 `CONFIG_USB_CONFIGFS_NCM`/`CONFIG_USB_CONFIGFS_ACM`——现有枚举未区分两者，**不得据此认定 gadget function 可用**（§2.1 核查清单）。
4. **ramoops 是早期挂死的唯一事后证据，但保留区位置 `未知`。** 须离线解包原厂 DT 确认 reserved-memory 中的 ramoops/splash 区域后才能定版；DT 未解期间，降级为「initramfs 内日志 + ACM/SSH 实时回传 + 主机侧 USB 枚举时间线」（§4.3），并接受「USB 拉起前挂死 = 无日志」这一已知盲区。
5. **失败自动回 HyperOS 的前提是「什么都没写」。** RAM-only 形态下，重启即回默认 HyperOS（不改槽位、不写 bootctl 成功标记、不写 uefivarstore）；自动回退的触发条件与看门狗策略见 §5。注意 UEFI 阶段已实测 `ResetSystem(EfiResetCold)` 为 no-op（`已验证（第三方）`），Linux 侧 PSCI `SYSTEM_RESET` 是否有效 `未知`，回退路径必须预留人工长按关机/进 fastboot 的预案。

## 1. stage-1 initramfs 内容清单

### 1.1 形态选择

| 选项 | 说明 | 取舍 |
|---|---|---|
| (a) mobile-nixos stage-1 骨架 | 自带 USB gadget 救援网络与 framebuffer generation 菜单；sheng 已验证（`已验证（第三方）`） | 借「stage-1 即带救援网络」思想；菜单依赖显示，onyx 上 `未知`，降级为可选；onyx device 定义不存在，需新写 |
| (b) NixOS systemd-initrd（`boot.initrd.systemd.enable`） | 标准 systemd stage-1，服务化拉起 gadget/emergency shell | 与 stage-2 同构、日志与 unit 语义统一；但原厂内核缺 `DEVTMPFS`/`FHANDLE` 等 systemd 硬需求（`已验证（本项目）`，NIXOS_MINIMAL_DESIGN §3.1），补齐依赖 KMI 中性 config fragment，onyx 上 `未知` |
| (c) 极简 busybox init（RAM-only 探针专用） | 手写 init 脚本：挂伪文件系统 → 加载模块闭包 → configfs gadget → ACM shell + dropbear → 挂 rootfs 或停留 | 依赖最少、对内核配置缺口最宽容，适合第一次 RAM-only 探针；不可维护为长期形态，探针通过后迁移到 (b) 或 (a) |

倾向：**探针期 (c)，定版期 (b)**（若 config fragment 证明可行），(a) 的救援网络思想贯穿两者。无论哪种，下文清单（模块/固件/顺序/降级条件）不变，只换 init 实现。

### 1.2 模块清单（按加载层分组）

原则：stage-1 只带「建通道 + 挂 rootfs」必需闭包；按 `modules.dep` 依赖闭包加载，**不用 `modules.load` 顺序**（yupei 教训：`modules.load` 非依赖顺序，UFS 不 probe 卡 logo，`已验证（第三方）`）。模块来源倾向拷贝冻结进镜像并附版本清单（NIXOS_MINIMAL_DESIGN §4.1），与内核 KMI/CRC 定版绑定；KMI 未定版前本清单只是**类别清单**，具体 `.ko` 文件名须离线解包 stock `vendor_boot`/`vendor_dlkm` 后填实（`未知`项，见 §7）。

**第 0 层：平台基础（多为内置或 first-stage 模块）**

- 时钟：`gcc-tuna` 及相关 clock 驱动（源码在公开树中，`源码依据`）；互连 `qcom,tuna` interconnect；pinctrl `pinctrl-tuna`。
- 电源/总线：SPMI PMIC arbiter、RPMh regulator/clock、cmd-db、AOSS/QMP、SMMU（`arm-smmu` 及 qcom 实现）、IOMMU。
- 远程处理器通信基础：SMEM、GLINK、QRTR、PDR（`qcom_pd_mapper` 用户态配合）——ADSP 链与 pmic_glink 的前置。
- 伪文件系统与内核配置前提：`DEVTMPFS`、`FHANDLE`（systemd 路线硬需求）；busybox 路线可由 mdev/手动节点替代，但仍建议补齐。

**第 1 层：USB gadget 通道（最先加载，见 §1.4 顺序）**

- 控制器：`dwc3` 核心（`CONFIG_USB_DWC3=y`，`已验证（本项目）`）+ `dwc3_msm`（vendor 模块）；HS PHY（`qcom,usb-snps-eusb2-phy`，FDT `hsphy@88e3000`）、SS PHY（`qcom,usb-ssphy-qmp-dp-combo`，FDT 中 disabled，`已验证（本项目）`）——NCM 跑 USB2 高速即可，不依赖 SS PHY 先行。
- gadget 框架：`libcomposite`、configfs（`CONFIG_USB_CONFIGFS`）、`u_ether`（NCM/ECM 共用）、`u_serial`（ACM 共用）。
- function：`usb_f_ncm`（CDC-NCM）、`usb_f_acm`（CDC-ACM）；可选后备 `usb_f_ecm`、`usb_f_rndis`（Windows 主机场景，§3.4）。**以上 `.ko` 是否存在于 vendor_dlkm、或对应 `CONFIG_USB_F_*` 是否启用，全部 `未知`**，是主机侧离线核查第一项（§7 H-2）。
- Type-C/角色：`typec` 框架（`=y`）、`ucsi_glink`、`pmic_glink`、usb role switch；强制 peripheral 的 sysfs 入口（yupei 为 `/sys/devices/platform/soc/*.ssusb/mode=peripheral`，`已验证（第三方）`；onyx 节点路径 `未知`，不得照抄）。
- ADSP 依赖（条件层）：remoteproc（qcom PAS）、`pd-mapper` + `adsprpcd` 用户态、ADSP 固件——仅当「无 ADSP 时 UDC 不出现」被实测确认后才纳入 stage-1（§3.1 决策点 D-USB-1）。yupei/sheng 均证明 Type-C/角色链依赖 ADSP `charger_pd` PDR（`已验证（第三方）`），onyx 是否同样 `未知`。

**第 2 层：存储与文件系统（gadget 拉起后再加载/挂载）**

- UFS：`ufshcd` 核心、`ufs-qcom`（`qcom,ufshc`，FDT `ufshc@1d84000`）、QMP UFS PHY（`qcom,ufs-phy-qmp-v4-niobe`，主线无 niobe 初始化表，`源码依据`；厂商路线用 vendor 模块）。UFS 为 first-stage 模块（`已验证（第三方）` yupei 同形态）。
- 块层与文件系统：`ext4`（linux 分区候选）、`f2fs`（userdata/metadata，只读探查用途）、`vfat`（ESP/payload 卷）、`loop`（文件镜像候选，已被 FBE 阻断分析降级，见 NIXOS_MINIMAL_DESIGN §5 选项 B）、`dm` 基础（仅只读识别，不尝试解密 userdata）。
- 分区识别：GPT 解析（内核内置）、by-partlabel/by-uuid udev 规则或 busybox 等价物；**rootfs 定位用 UUID 而非分区号**，防 GPT 变动错挂。

**第 3 层：观测与恢复**

- pstore/ramoops：`pstore` 核心、`ramoops` 后端（`CONFIG_PSTORE_RAM`/`PSTORE_CONSOLE`/`PSTORE_PMSG` 启用状态 `未知`，待核查）、pstore 文件系统挂载。
- 看门狗：`qcom-wdt`（KPSS watchdog，启用状态与超时参数 `未知`）。
- 输入兜底：`gpio-keys`、pmic power key（长按关机/组合键回 fastboot 的硬件路径，语义须上机前以文档固定，PANEL_TOUCH_DEEPDIVE §3.3）。
- 显示兜底（可选）：`simpledrm` + simple-framebuffer（依赖 GOP 交接，`未知`）；仅作日志输出，不作交互前提。

**明确不进 stage-1**：GPU/KGSL、显示 SDE `msm_drm`、触摸 THP、WLAN/蓝牙、音频、相机、modem——全部 stage-2 按需。理由：体积（boot 分区 96 MiB 约束，`已验证（本项目）`）、加载失败面、以及「通道先行」原则。

### 1.3 固件清单

| 固件 | stage-1 是否需要 | 说明 |
|---|---|---|
| UFS PHY / USB PHY | 否（`理论兼容`） | 初始化表在驱动内，无独立固件文件预期；若 vendor 模块以 `request_firmware` 索取，离线清单核对时发现再补 |
| ADSP（`adsp.mbn` 类） | 条件需要 | 仅 D-USB-1 判定需要 ADSP 链时纳入；连带 `pd-mapper` 注册表文件与 `adsprpcd`；体积与加载顺序（须在 ADSP 启动前就绪）是主要成本 |
| CDSP / modem / WPSS | 否 | stage-2；最小系统不依赖 |
| 触摸 `novatek_nt38771_o10u_fw_{tm,csot}.bin` | 否 | 桌面阶段；stage-1 无触摸 |
| WLAN/蓝牙（WCN7750、Orne `orn*10`/`hmt*20` 未定） | 否 | stage-2；`persist` 只读原则不变（NIXOS_MINIMAL_DESIGN §4.1） |

固件来源二选一（与模块策略一致）：拷贝冻结进镜像（版本可控、占体积）或只读挂载 stock 分区（随 OTA 漂移）。stage-1 倾向拷贝冻结——通道建立不应依赖先挂载 Android 分区。固件文件清单与哈希须入构建 manifest（§6）。

### 1.4 用户空间内容与体积预算（草案量级，未构建）

- init（busybox 或 systemd-initrd）、模块闭包 + `modules.dep` 元数据、configfs gadget 拉起脚本/服务、ACM getty、dropbear（stage-1 SSH，§3.5）或等价小体积 sshd、iproute2 精简集（或 busybox `ip`/`ifconfig`）、`fsck.ext4`（只读检查模式优先）、pstore 读取工具、阶段标记与日志轮转脚本。
- 体积预算（`理论兼容`估算，须构建实测）：若走 Android boot 镜像路径，kernel + initrd ≤ 96 MiB（`已验证（本项目）` boot 分区大小）；initramfs 目标 ≤ 32 MiB（压缩后），为内核与 DTB 留余量；ADSP 固件链若纳入须单独计账并可能突破预算——这是 D-USB-1 的决策权重之一。若走 UEFI+ESP 路径，约束变为 ESP 容量（布局未决，`未知`）。
- initramfs 内**不放**：私钥、密码明文、用户数据；只放公钥（§3.5）与公开配置。镜像可公开复现构建（Nix 侧），manifest 记录每项哈希。

### 1.5 挂载与启动顺序（时序设计）

```text
T0  内核启动，cmdline 解析（console=、loglevel、onyx.stage1.* 调试开关）
T1  init 启动：挂 proc/sys/dev（devtmpfs 或手动节点）、run（tmpfs）、configfs
T2  读 pstore 残留日志并暂存到 tmpfs（供 SSH/ACM 取回，§4）；写阶段标记 S1
T3  加载第 0 层平台模块闭包（失败 → 记录，继续尝试 USB；平台层全崩则只能等看门狗/人工）
T4  加载第 1 层 USB 模块；强制 peripheral 角色（如需）；等待 UDC 出现（超时见 §1.6）
T5  configfs 组装 NCM+ACM gadget（§3.2），绑定 UDC —— 主机侧枚举 = 外部就绪信号
T6  ACM getty 与 dropbear 启动；NCM 接口配静态 IP（§3.4）；写阶段标记 S2
T7  加载第 2 层 UFS/文件系统模块；等待 rootfs 设备（按 UUID，超时见 §1.6）
T8  rootfs 只读 fsck 检查 → 挂载（首探针可全程只读或 tmpfs rootfs，见下）
T9  switch_root 到 stage-2；gadget 保持绑定不拆（§3.3 所有权）；写阶段标记 S3（stage-2 侧）
```

设计要点：

- **RAM-only 探针形态**：T7/T8 可跳过真实 rootfs，rootfs = initramfs 自身（tmpfs），验收标准降为「gadget 枚举 + ACM 登录 + SSH 登录 + UFS 只读枚举可见 + 充电状态可读」。这是 Phase 1/2 门禁未过前的唯一允许形态（NIXOS_MINIMAL_DESIGN §5）。
- **gadget 先于存储**：T5 必须在 T7 之前完成；UFS 挂载挂死时 ACM/SSH 仍可诊断、取日志、受控重启。
- **每步有超时与日志**：模块加载、UDC 等待、设备等待均设上限（量级建议：UDC 15 s、rootfs 设备 30 s，均为待实测调整的草案值）；超时不等于 panic，转 §1.6 降级。
- **阶段标记**：S1/S2/S3 写入 tmpfs 状态文件并经 ACM/SSH 可读；主机侧以 USB 枚举时刻对齐，构成粗粒度启动日志（PANEL_TOUCH_DEEPDIVE §3.1）。

### 1.6 失败降级到 emergency shell 的条件

emergency shell = stage-1 内经 ACM 串口与（若网络通）SSH 可达的 root shell，带诊断工具集与日志。它是**设计内的正常落点**，不是异常路径。

| 触发条件 | 判定方式 | 降级动作 |
|---|---|---|
| rootfs 设备超时未出现 | T7 等待超时 | 进 emergency shell；保留 gadget；日志注明等待的 UUID 与已见块设备清单 |
| rootfs fsck 严重错误 / 挂载失败 | fsck 退出码 / mount 失败 | 不强行 rw 挂载；进 emergency shell，rootfs 保持未挂或只读挂载供检查 |
| switch_root 目标无效（无 `/init`、架构不符） | T9 前校验 | 进 emergency shell，不 exec 未知二进制 |
| 第 2 层模块加载失败（UFS 闭包） | insmod 失败记录 | 进 emergency shell；USB 通道不受影响 |
| 第 1 层部分失败：NCM 失败但 ACM 成功（或反之） | function 创建/绑定结果 | 单通道降级运行并明确日志；不因单 function 失败拆掉另一通道 |
| UDC 超时未出现 | T4 等待超时 | 无 USB 通道：写 pstore 阶段标记（如可用），按 §5 策略等待看门狗或人工干预；**不盲目反复重启循环** |
| cmdline 显式要求（`onyx.stage1.emergency=1` 类开关） | T0 解析 | 直接进 emergency shell（调试/取证入口）；开关名待定版，默认关 |
| stage-2 启动后早期崩溃回退 | stage-2 健康标记超时（§5） | 下次启动由主机侧决策是否带 emergency 开关；设备侧不自作主张改启动参数（无写分区前提） |

emergency shell 的认证策略（与 §3.5 统一）：SSH 路径必须密钥认证；ACM 串口路径的物理信任边界须显式决策——探针期可接受「物理 USB 连接即信任、root shell 无密码、仅在 emergency 或显式开关时开启、banner 明示、超时自动退出并按 §5 回退」，定版期应收紧为登录认证或一次性配对码。**禁止**的形态：正常启动路径上常开无认证 shell、telnet 明文 shell（yupei 早期用 telnet 是其探针选择，本项目不沿用为定版形态）。

## 2. USB gadget 组合设计（NCM + ACM）

### 2.1 前置核查（主机侧离线，先于一切实现）

在 stock 内核配置与 vendor_dlkm/system_dlkm 清单中逐项确认（`未知` → 须变为有据）：

1. `CONFIG_USB_F_NCM`、`CONFIG_USB_F_ACM`、`CONFIG_USB_F_ECM`、`CONFIG_USB_F_RNDIS`、`CONFIG_USB_CONFIGFS_NCM`、`CONFIG_USB_CONFIGFS_ACM`、`CONFIG_USB_LIBCOMPOSITE`、`CONFIG_USB_U_SERIAL`、`CONFIG_USB_U_ETHER` 的启用形态（`=y`/`=m`/未启用）与对应 `.ko` 文件名。现有 `CDCETHER/NCM/EEM=m` 枚举不足以判定（§0 结论 3）。
2. `dwc3_msm` 的角色控制接口：sysfs `mode` 节点路径与取值、与 `usb_role` switch 的关系、ADSP 未启动时 UDC 是否注册。
3. `usb_f_gsi`（已枚举存在）与 gadget 网络的冲突：GSI 是 modem 数据面 function，stage-1 不使用，确认其不自动绑定 UDC 抢占。
4. 内核配置缺口对 gadget 的影响：`DEVTMPFS` 缺失时 `/dev/ttyGS0` 节点创建方式（手动 mknod 的 major/minor 须实测或查源码）。

### 2.2 configfs 组装步骤草案

以下为**结构草案**（目录/属性/顺序），不是可直接执行的脚本；具体路径与属性名以目标内核 configfs 实现为准（主线 `drivers/usb/gadget/configfs.c`，`源码依据`），上机前须在主机侧虚拟环境演练（§7 H-4）。

```text
1. 挂载 configfs（/sys/kernel/config），确认 usb_gadget 子目录存在
   —— 不存在即 CONFIG_USB_CONFIGFS 未启用，转 §1.6 单通道/无通道降级并记录
2. 创建 gadget 实例目录（如 onyx0），写 idVendor/idProduct/bcdDevice（§2.3）
3. 写字符串描述符 strings/0x409：manufacturer / product / serialnumber（§2.3）
4. 创建 function：functions/ncm.usb0、functions/acm.usb0
   - ncm：写 dev_addr / host_addr（§2.4 MAC 策略）
   - acm：默认参数；确认生成的 ttyGS* 节点编号
5. 创建配置 configs/c.1，写配置字符串与 bmAttributes/MaxPower
   （供电声明须与实际充电协商一致，不得虚报，见 §5 电池安全）
6. 将两个 function 链接进 configs/c.1（顺序决定接口编号：建议 ACM 在前、
   NCM 在后，或反之——一旦定版不得随意变更，主机侧驱动绑定与接口命名
   依赖它；变更须同步更新主机侧识别文档）
7. （可选）os_desc 写入以辅助 Windows 主机识别；NCM 在 Windows 的
   开箱驱动支持 `未知`，此步不保证 Windows 可用（§2.5）
8. 最后一步：写 UDC 名称到 gadget 的 UDC 属性完成绑定
   —— 绑定即枚举，枚举即对外就绪信号；绑定前 ACM getty 与
      dropbear 必须已就绪监听，避免主机连上却无人应答的窗口
9. 绑定后等待 NCM netdev 出现（名称由内核命名策略决定，草案
   usb-gadget.nix 假设 usb0，`未知`，见 FLAKE_STATIC_CHECK P2-3），
   按接口出现事件（而非写死名字）配 IP（§2.4）
```

拆解顺序与组装相反（先解绑 UDC 再删链接/目录）；switch_root 时**不拆解**（§2.3 所有权）。

### 2.3 VID/PID 与序列号策略

- **不冒充** Xiaomi、Google 或其他厂商的 VID/PID。开发期使用 Linux 基金会 gadget 通用 ID（如 `1d6b:0104` Multifunction Composite Gadget，configfs 示例惯例，`理论兼容`）并在字符串描述符中明确写 `ONYX-LINUX`；若未来对外分发，须申请自有 VID/PID 或使用 pid.codes 等开放注册的 PID 后再发布。此为合规与主机驱动误绑定双重考虑：冒充 ID 会让主机加载错误驱动且掩盖真实设备身份。
- `bcdDevice` 随 gadget 组合版本递增（function 增减、接口顺序变更必须递增），主机侧据此判断是否需重新识别。
- 序列号：**不用** IMEI、真实设备序列号等敏感标识。策略为每安装实例随机生成 16 位十六进制串并持久化到 rootfs 状态区；RAM-only 探针用「探针构建 ID + 随机后缀」的临时序列号，并在 manifest 中记录，主机侧以此区分探针轮次。序列号稳定是主机侧 udev 规则、串口设备别名、SSH known_hosts 关联的前提。
- manufacturer/product 字符串：`ONYX-LINUX` / `onyx minimal (NCM+ACM)` 类明确文案，不写 HyperOS/Android 字样，避免与正常 Android USB 模式混淆。

### 2.4 MAC 与 IP 规划

**MAC**：本地管理单播地址（首字节 bit1=1、bit0=0），由序列号哈希派生，device/host 两端成对（仅末位或固定偏移区分），跨重启稳定。不得复用 WLAN/蓝牙真实 MAC（隐私与冲突）。稳定 MAC 使主机侧可按 MAC 写 udev/网络配置，不依赖接口名猜测（修 FLAKE_STATIC_CHECK P2-3/P2-5 的一部分）。

**IP（静态为主、链路本地为兜底）**：

| 项 | 设计值 | 说明 |
|---|---|---|
| 设备侧 IPv4 | `172.16.42.1/24` | 沿用草案与 mobile-nixos 量级惯例（`理论兼容`）；私网段避开常见家用 `192.168.0/1.x` 与公司网段 |
| 主机侧 IPv4 | `172.16.42.2/24` 手工配置 | 探针期手工；定版期可选 DHCP server 发放（见下） |
| 网关/DNS | **不宣告** | gadget 链路不是主机上行；宣告默认路由会劫持主机流量，禁止 |
| IPv6 | 链路本地 `fe80::/64`（EUI-64 由 MAC 派生） | 静态 IPv4 配置失误时的第二入口：`ssh user@fe80::xxxx%<iface>`；不宣告 RA、不做全局地址 |
| DHCP server | stage-1 关，stage-2 可选开 | 草案现状 `DHCPServer=false`（FLAKE_STATIC_CHECK P2-4）；开启时池段避开 `.1/.2`（如 `.10–.20`），且不发网关/DNS。开启与否取决于主机操作系统便利性，非功能必需 |
| MTU | 1500 | NCM 理论可更大，但主机侧兼容优先；吞吐优化后置实测 |
| carrier 处理 | 接口无 carrier 时 IP 仍预配 | 主机未连接/未枚举完成时地址应已就位，连接即通；networkd 侧 carrier 相关选项名 `记忆未验证`（FLAKE_STATIC_CHECK P2-5），实现时查文档核对 |

冲突预案：若主机已有 `172.16.42.0/24` 网段（VPN/虚拟化），允许 cmdline 或构建参数改第三段（如 `172.16.<n>.1`），改动须同步主机侧文档与 known_hosts；不做自动冲突探测（复杂度不值）。

### 2.5 主机侧识别

| 主机系统 | NCM | ACM | 证据 |
|---|---|---|---|
| Linux | 内核 `cdc_ncm` 驱动开箱 | `cdc_acm`，`/dev/ttyACM*` | `源码依据`（主线驱动存在）；onyx 枚举实测 `未知` |
| macOS | 系统 CDC-NCM 支持预期可用 | `/dev/tty.usbmodem*` 类节点 | `理论兼容`，未实测 |
| Windows | 开箱 NCM 驱动支持 `未知`；可能需 RNDIS function 或厂商 INF | 串口类驱动预期可用 | `未知`；若主机为 Windows，决策点 D-USB-2：加第三 function RNDIS（体积/复杂度上升）或换 Linux 主机探针 |

主机侧识别纪律：以 VID/PID + 序列号 + MAC 三元组确认「这是 onyx 的 Linux gadget」而非 Android 模式或 fastboot；记录枚举时刻与消失时刻进探针日志时间线（§5.1）。串口参数：ACM 为虚拟串口，波特率设置无实际速率含义，终端工具任意常用值即可；流控关闭。

### 2.6 gadget 所有权与 switch_root

- gadget 是内核对象，绑定状态不随 userspace 切换自动消失（`理论兼容`）。设计：stage-1 组装并绑定，switch_root 后 stage-2 **接管而非重建**——configfs 挂载点随 rootfs 切换重新挂载到同一内核 configfs 即可见原 gadget；stage-2 的 gadget 服务须先探测已绑定实例并采纳，禁止无条件拆解重建（会造成主机侧断连、接口重枚举、SSH 会话中断）。
- ACM getty 与 dropbear 在 switch_root 时重启是可接受的（会话断开但通道在）；NCM 的 IP 配置须由 stage-2 networkd 无缝接续同一地址（草案 `10-usb-gadget` network 单元即此角色，但接口名匹配须改 MAC 匹配，§2.4）。
- 若实测证明接管不可行（驱动 quirk），降级为 stage-2 重建同参数 gadget，接受数秒断连，主机侧以相同 MAC/IP/序列号自动重连；此降级须在探针记录中明示，不得静默发生。

## 3. SSH 入口与密钥注入（修登录死锁）

### 3.1 死锁复述与修复原则

死锁组合（FLAKE_STATIC_CHECK P1-1）：`authorizedKeys.keys = [ ]` + `PasswordAuthentication=false` + root 锁定 + 用户无密码 + `wheelNeedsPassword=true`。修复原则三条：

1. **构建期 fail-closed**：authorizedKeys 为空、或全部条目解析失败、或 sudo 路径不闭环时，构建必须失败并给出明确报错；产出「能构建但登不进」的镜像视为构建系统缺陷。
2. **公钥不是秘密**：SSH 公钥可进仓库、可进镜像、可公开；私钥永不进仓库/镜像/设备。原草案 TODO「注入公钥、勿提交秘密」混淆了公私钥——公钥注入恰恰应该显式、可审计地完成。
3. **双路径闭环**：SSH 登录路径与提权路径（sudo）同时设计、同时验收；只修 SSH 不修 sudo 仍是半死锁。

### 3.2 密钥注入路径（按优先级）

| 路径 | 做法 | 适用 | 风险/备注 |
|---|---|---|---|
| A. 构建期写入（首选） | 公钥写入 host 配置或独立 `authorized-keys` 文件入仓；构建 manifest 记录公钥指纹（SHA256） | 全部形态 | 公钥公开无风险；换钥 = 重新构建/新 generation，符合 NixOS 语义 |
| B. 镜像组装期注入 | 组装脚本从仓库外文件读取公钥写入 initramfs/rootfs，manifest 记录指纹与来源路径（不记录私钥） | 不愿公钥入仓时 | 组装环境成为信任点；须防「读到空文件仍继续」的静默失败（同 fail-closed） |
| C. 首次启动 ACM 配对 | 仅当 A/B 均未注入时，stage-1 在 ACM 串口限时窗口内接受粘贴公钥，写入持久状态区后关闭窗口 | 救急/转交他人设备 | 物理接触者即可注入 = 信任窗口；必须限时（如首启 5 分钟）、一次性、banner 明示、注入后指纹回显供核对；RAM-only 形态无持久区，此路径不适用 |
| D. ESP/payload 卷投放文件 | 从 FAT 卷读 `authorized_keys` 文件 | UEFI+ESP 路径定版后 | FAT 无权限语义，任何能写该卷者可注入；仅作 C 的变体，同样须一次性语义 |

明确禁止：空 authorizedKeys 上线后「到时再想办法」；预置共享默认密码/默认私钥；把私钥放进镜像方便登录；开启密码认证作为兜底（无显示盲输 + 弱口令风险）。

### 3.3 sudo 闭环二选一（构建期必须选定并记录）

- 选项 1：`wheelNeedsPassword=false`（key-only 模型）。理由：登录已由私钥把关，物理 USB + 私钥双重前提下 sudo 密码的增量防护有限，而无密码用户 + 需密码 sudo 是确定死锁。须在配置注释与文档中明示此取舍。
- 选项 2：注入用户密码哈希（`hashedPassword`，哈希可入仓但仍属敏感度中等的材料，优先路径 B 注入），保持 `wheelNeedsPassword=true`。适用于定版/多用户场景。
- 禁止第三种状态：无密码 + `wheelNeedsPassword=true`（现状死锁）。

### 3.4 SSH 服务形态

- stage-1：dropbear（体积小）监听 NCM 地址与 IPv6 链路本地，**只认同一份 authorized_keys**；主机密钥：RAM-only 探针每次生成临时主机密钥，指纹经 ACM 串口输出供主机侧核对（防中间人误连）；持久形态主机密钥生成后存 rootfs 状态区，跨 generation 稳定（NIXOS_MINIMAL_DESIGN §3.2）。
- stage-2：OpenSSH（草案现状）接续同一地址/端口；stage-1 dropbear 在 switch_root 时退出，避免双 sshd 抢端口。主机密钥在 stage-1/stage-2 间是否共用须定版：共用则 known_hosts 一条记录通吃，但 dropbear/OpenSSH 密钥格式转换需处理；不共用则主机侧维护两条记录并以端口或别名区分（如 stage-1 用 2222、stage-2 用 22）——倾向**分端口**，阶段可辨识本身就是诊断信息。
- 限速与日志：失败尝试记日志；不暴露于 gadget 链路之外（Wi-Fi/蜂窝起来后 sshd 监听范围须重新评审，默认只绑 USB 链路地址）。

### 3.5 构建断言清单（实现时落入 flake 检查，本文只设计不落码）

1. `authorizedKeys.keys` 非空且每条可被 `ssh-keygen -l` 类解析（构建期校验）。
2. sudo 闭环：`wheelNeedsPassword=false` 或用户 `hashedPassword` 非空，二者居其一。
3. `PasswordAuthentication=false` 与 `PermitRootLogin="no"` 保持（除非显式评审变更）。
4. manifest 输出：公钥指纹、sudo 模式、gadget VID/PID/序列号策略、IP 规划，构建日志可查。

## 4. ramoops / pstore 设计

### 4.1 需求与原理

无真串口、USB 通道建立前的挂死（内核早期 panic、平台模块崩溃、UDC 永不出现）只能靠跨复位的保留内存日志事后取证。ramoops 在保留内存区维护 console/record/pmsg 环形缓冲，复位后由 pstore 文件系统读出（主线 `fs/pstore/ram.c`，`源码依据`；yupei/taoyao 无串口定位挂死先例，`已验证（第三方）`）。已知 catch-22：读 pstore 需要一次成功启动到能挂载 pstore 的系统（`已验证（第三方）`记录）——本设计中 stage-1 T2 步即读 pstore 暂存，RAM-only 探针只要能进 stage-1 中段即可取回上次日志。

### 4.2 保留内存区需求

- 来源优先级：① **复用原厂 DT 已声明的 ramoops 保留区**（若存在）：地址/大小以离线解包 DT 为准（`未知`，待解包）；复用意味着与 Android 共享同一日志区——Linux 写入可能覆盖 Android 崩溃日志，Android 启动也可能消费/清零该区，取证时序须设计为「探针失败 → 直接再进 Linux stage-1 读 pstore」，中间不经 HyperOS 完整启动。② 新划保留区：须改 DT reserved-memory 并确保 ABL/UEFI 分配器不踩踏（与 §6 所有权假设强耦合），成本与风险显著更高，非首选。
- 容量设计（草案量级）：总 2 MiB 级——console 1 MiB（完整启动日志）、record 512 KiB（panic 记录）、pmsg 256 KiB（用户态阶段标记）、ftrace 0（首发不开）。各区大小须为 2 的幂次对齐约束以驱动实现为准；ECC 开关与原厂配置一致优先，避免与 Android 侧格式不兼容。
- DT 衔接：`reserved-memory` 子节点 `compatible = "ramoops"`，属性 `reg`、`console-size`、`record-size`、`pmsg-size`、`ecc-size`（binding 为主线标准，`源码依据`）；节点须带 `no-map` 语义防止内核普通映射踩踏。**重叠红线**：不得与 splash/Display_Reserved（UEFI 静态表 `0xFC800000+0x2B00000`，`源码依据`）、UEFI FD 区、kernel/initrd 加载区、XBL_DT、modem/ADSP 保留区重叠——重叠检查做成主机侧脚本对解包 DT 自动校验（§7 H-6）。
- 内核配置前提：`CONFIG_PSTORE`、`CONFIG_PSTORE_RAM`、`CONFIG_PSTORE_CONSOLE`、`CONFIG_PSTORE_PMSG` 启用状态 `未知`，与 §2.1 同批离线核查；若未启用且无法 KMI 中性补齐，ramoops 路线整体降级（§4.3）。

### 4.3 DT 未解 / pstore 不可用时的降级

按证据强度排序的降级链，全部不依赖保留区：

1. **ACM 串口实时日志**：内核 console 指向 gadget 串口（`console=ttyGS0` 类，gadget serial console 支持状态 `未知`，待核查 `CONFIG_U_SERIAL_CONSOLE`）+ ACM getty；主机侧全程录制串口输出到文件。覆盖 T5 之后的一切；风险：主机未及时打开串口则早期输出丢失（环形缓冲溢出），且 console 输出可能因主机不读而阻塞——须实测阻塞行为，必要时只开 getty 不开 console，日志经 SSH `dmesg` 取。
2. **initramfs 内日志回传**：stage-1/stage-2 日志落 tmpfs，SSH/ACM 随时取回；关机/重启前由操作者主动拉取。覆盖「系统活着但功能异常」类问题；挂死即丢失。
3. **主机侧外部信号时间线**：USB 枚举/消失、fastboot 枚举、LED/振动阶段码（如驱动可用）、面板最后一帧——零设备侧日志时的粗粒度定位（PANEL_TOUCH_DEEPDIVE §3.3）。探针纪律：每次启动前预置成功标记与超时判定，失败先读已有证据再改参数，禁止无日志盲改。
4. **simpledrm 帧缓冲日志**（条件可用）：GOP 交接成立时 `console=tty0` 输出到屏幕并拍照记录；GOP 本身未证（`未知`），只作加分项不作依赖。

## 5. 观测与恢复

### 5.1 启动日志分级

| 级别 | 通道 | 覆盖时段 | 依赖 |
|---|---|---|---|
| L0 | 主机侧 USB 枚举/消失时间戳 | gadget 绑定起 | 主机日志纪律 |
| L1 | ACM 串口（console 和/或 getty） | T5 起 | `usb_f_acm` 可用 |
| L2 | SSH（dmesg、journal、阶段标记） | T6 起 | NCM + 密钥注入闭环 |
| L3 | pstore/ramoops 事后读回 | 复位后下一次 stage-1 | 保留区 + 内核配置（§4） |
| L4 | simpledrm 帧缓冲 | GOP 交接成立时 | 显示 GDSC 不 collapse（`未知`） |

内核 cmdline 草案：`loglevel` 探针期调高、定版调回；`printk.time=1` 时间戳；`log_buf_len` 加大防早期日志溢出；console 多路输出（ttyGS0 + tty0）时注意慢速 console 拖慢启动的副作用，实测后定版。

### 5.2 看门狗策略

- 硬件看门狗（qcom KPSS wdt）启用状态、bark/bite 超时、`nowayout` 语义均 `未知`，离线核查 + 上机实测前**不盲目启用**：无法正确喂狗的看门狗 = 定时重启循环，比没有更糟。
- 启用后的喂狗纪律：stage-1 仅在「阶段标记持续推进」时喂狗（T1→T6 各步打点）；进入 emergency shell 后改为长超时人工喂狗或停狗（操作者已接管）；stage-2 由 systemd `RuntimeWatchdogSec` 接管（systemd 路线）或等价机制。
- 看门狗 bite 的预期结果是整机复位回默认启动路径（HyperOS，RAM-only 前提下）；bite 前最后一刻的日志靠 ramoops 保存——看门狗与 ramoops 必须成对设计，单独启用看门狗会销毁取证机会。

### 5.3 失败自动回 HyperOS 的条件（不写分区前提）

前提条件（缺一不可）：启动载荷仅存在于 RAM（`fastboot boot` 类 RAM-only 路径或 UEFI RAM 载荷）；未改槽位、未写 boot/init_boot/vendor_boot/dtbo/vbmeta、未写 uefivarstore、未调用 bootctl 成功/失败标记。满足前提时，「回 HyperOS」=「复位后 ABL 按默认路径启动」，设备侧无需任何恢复动作。

| 触发 | 动作 | 说明 |
|---|---|---|
| stage-1 关键超时且无通道（UDC 未出现等） | 等待看门狗 bite 或预设总超时后主动复位 | 总超时量级草案 120 s，须与第三方终端行为模型对照（SError 约 57 s 复位，`已验证（第三方）`）后定版；禁止无限挂死耗电 |
| 内核 panic | `panic=` cmdline 设复位延时（如 10 s 留 ramoops 落盘） | panic 日志靠 ramoops；无 ramoops 时延时无意义但无害 |
| emergency shell 空闲超时 | 提示后复位回 HyperOS | 防探针设备被遗忘在 shell 状态耗电/发热；超时量级草案 30 分钟，操作者活动重置计时 |
| 电池/温度异常 | 受控关机优先于复位 | 充电状态可读是 L0 验收项；电池安全门槛见 NIXOS_MINIMAL_DESIGN §7。阈值 `未知`，定版前保守取值并明示 |
| 操作者指令 | SSH/ACM 内 `reboot` / 长按电源键 / Power+VolDown 进 fastboot | 按键语义上机前文档固定（PANEL_TOUCH_DEEPDIVE §3.3）；Linux 侧 PSCI 复位有效性 `未知`，人工路径永远保留 |

明确不做：自动切槽重试、自动写启动计数到分区、失败后自动刷写任何镜像、「智能恢复」脚本写 GPT/super。持久化布局（独立 linux 分区 + ESP）定版后，默认启动项仍保持 HyperOS、Linux 每次显式选择，直到连续成功记录足够才评审改默认——此为后续阶段决策，不在本文授权范围。

## 6. 与 UEFI 交接的接口假设表

Phase 1 结论：DT/ACPI 发布、FDT/initrd 所有权、GOP 显示均未解（UEFI_FEASIBILITY_PHASE1）。下表把 initramfs/USB 设计对交接层的每项假设显式化：假设不成立时设计如何降级，而不是默认成立。

| # | 假设 | 证据等级 | 若不成立的降级 |
|---|---|---|---|
| A1 | ABL/UEFI 交给 Linux 的 FDT 是运行时板级 FDT（含 memory、reserved-memory、`/chosen`），非 Mu-Silicium 静态 SoC 级 DTB（memory 全零） | 运行时 FDT 已采集 846,401 B（`已验证（本项目）`）；交接路径 `未知` | 无有效 DT 则 vendor 模块路线整体不成立；退回 Phase 1 先解 DT 发布（`EFI_DTB_TABLE_GUID` 或 loader 传 DTB），initramfs 设计冻结 |
| A2 | FDT 与 initrd 所在内存被保留、分配器不踩踏（所有权） | SEC 守卫为 host-tested 设计，保留实现未完成（`源码依据`+`未知`） | 早期随机崩溃且不可复现；降级为「复制 FDT/initrd 到声明保留区」成为 Phase 1 前置任务，探针只做极短时验证 |
| A3 | 传入 ramdisk 被原样采用为 initrd（内容是我们打的 initramfs） | onyx `/chosen` initrd 范围有记录，但内容级保留 `未知`；多机型旁证为忽略/合并分区 ramdisk（`已验证（第三方）`旁证） | initramfs 设计无从落地；改走 ESP/payload 卷由 loader 加载 initrd，或先以内容标记探针（initrd 内放唯一标识、stage-1 回报）证伪/证实 |
| A4 | cmdline 可控（console、loglevel、emergency 开关、IP 段参数） | `未知`（取决于 loader/ABL 拼接规则） | 调试开关改走构建期常量 + ACM 交互选择；每改一参数重打镜像，探针效率下降但可继续 |
| A5 | `ExitBootServices` 成功且固件驱动（USB/UFS）退出时 quiesce 硬件 | 未验证；UsbConfigDxe 有 IOMMU Detach 补丁暗示退出行为有坑（`源码依据`） | Linux 驱动 probe 需做控制器复位兜底；USB/UFS 初始化失败时先怀疑固件残留状态，记录为 Phase 1 反馈项 |
| A6 | GOP/simple-framebuffer 交接可用且显示时钟/GDSC 不被关 | GOP 未证、MDSS GDSC collapse 已观察（`已验证（第三方）`） | L4 日志通道放弃，L0–L3 不受影响（本设计本就不依赖显示） |
| A7 | ADSP 等远程处理器在交接时处于已知状态（未启动或可复位） | `未知` | D-USB-1 决策复杂化：ADSP 已被固件启动时 Linux remoteproc 需接管/复位策略；先实测状态再定加载顺序 |
| A8 | ramoops 保留区在 EFI 内存图中标为 Reserved/Runtime，不被分配 | `未知`（依赖 A1/A2） | §4.3 降级链；ramoops 验收推迟到 DT/内存图定版后 |
| A9 | Linux 侧复位（PSCI `SYSTEM_RESET` / reboot syscall）有效 | UEFI `ResetSystem` no-op 已实测（`已验证（第三方）`）；Linux 路径 `未知` | §5.3 自动回退降级为看门狗 bite + 人工长按；探针预案必须含人工在场 |
| A10 | 熵源可用（硬件 RNG/固件种子），主机密钥生成不阻塞 | `未知` | dropbear 主机密钥改构建期生成注入（私钥进镜像的例外须评审）或 ACM 输出指纹后人工确认的临时密钥方案（§3.4） |
| A11 | RTC/时间可读或可由主机侧校时 | `未知` | 日志时间戳以单调时钟 + 主机侧对齐为准；journal 时间可信度标注（FLAKE_STATIC_CHECK P2-7） |
| A12 | 未签名/自签内核载荷不被 AVB 在 RAM-only 路径拦截 | Bootloader 已解锁（用户确认 R-001）；RAM-only 载荷校验细节 `未知` | 若被拦截，停在 Phase 1 评估，禁止以禁用 AVB/verity 为绕过手段（红线） |

## 7. 验收清单

标注：`[主机]` = 主机侧可验（离线/虚拟环境，不碰设备）；`[上机]` = 必须真机（每项均需用户单独授权后执行，本文不授权）；`[混合]` = 主机侧先行、上机确认。

### 7.1 主机侧可验

- [ ] H-1 `[主机]` 内核配置核查表完成：§2.1 全部 `CONFIG_USB_F_*`/`CONFIGFS_*`、§4.2 `CONFIG_PSTORE_*`、看门狗、gadget serial console 逐项有据（配置原文或 `.ko` 清单），`未知` 项清零或显式保留。
- [ ] H-2 `[主机]` stage-1 模块闭包清单定版：按 `modules.dep` 计算第 0–3 层闭包，文件逐个存在、vermagic/KMI 与目标内核一致（KMI 定版为前置），总体积入 manifest。
- [ ] H-3 `[主机]` 登录死锁构建断言生效：空 authorizedKeys 构建失败、无 sudo 闭环构建失败、正常公钥注入构建成功且 manifest 指纹与 `ssh-keygen -lf` 一致（负向测试各至少一例）。
- [ ] H-4 `[主机]` configfs 组装逻辑在虚拟环境演练：Linux 虚拟机内以 dummy UDC 或等价手段跑通 NCM+ACM 组装/拆解，主机侧（另一虚拟机或宿主）识别双 function、ACM 可读写、NCM 可 ping/SSH；接口顺序与 MAC/IP 与设计一致。
- [ ] H-5 `[主机]` initramfs 内容审计：清单与 §1.2–1.4 一致、无私钥/秘密、压缩后体积在预算内、init 脚本静态检查（shellcheck 类）通过、emergency 触发条件逐条有对应代码路径（代码审查级）。
- [ ] H-6 `[主机]` DT 离线解包完成：ramoops/splash/reserved-memory 区域表产出，重叠检查脚本对 §4.2 红线逐项校验通过；panel timing 等参数顺带归档（PANEL_TOUCH_DEEPDIVE §5）。
- [ ] H-7 `[主机]` 主机侧工具就绪：串口录制、USB 枚举时间线记录、SSH 配置（分端口、链路本地兜底）、静态 IP 配置脚本或文档，全部在非 onyx 设备（如另一 Linux gadget）上演练过。

### 7.2 必须上机（RAM-only 探针，逐项授权）

- [ ] D-1 `[上机]` UDC 出现：无 ADSP / 有 ADSP 两种条件分别记录，D-USB-1 决策有据；强制 peripheral 的实际节点与取值记录。
- [ ] D-2 `[上机]` gadget 枚举：主机侧 VID/PID/序列号/双 function 与设计一致，枚举时刻入时间线；ACM getty 可登录，NCM 静态 IP 可 ping，SSH 密钥登录成功（stage-1 端口），sudo 闭环实测。
- [ ] D-3 `[上机]` 顺序验证：gadget 就绪（T5/T6）确实先于 UFS 挂载尝试；人为制造 rootfs 缺失（探针参数）时落入 emergency shell 且通道保持。
- [ ] D-4 `[上机]` UFS 只读枚举：块设备与分区表只读可见、与交接资料一致；不写任何分区的前提下完成。
- [ ] D-5 `[上机]` switch_root 接管：gadget 不拆解、IP/MAC/序列号不变、stage-2 SSH（22 端口）接续；或降级重建的断连时长实测记录（§2.6）。
- [ ] D-6 `[上机]` ramoops 跨复位：故意触发 panic/看门狗后，下一次 stage-1 能读回 console 日志；与 HyperOS 共享保留区时的消费/清零行为记录。
- [ ] D-7 `[上机]` 回退验证：§5.3 各触发（超时、panic、空闲、人工指令）均能回到 HyperOS 且槽位/分区零变化（只读核对）；PSCI 复位有效性结论（A9）。
- [ ] D-8 `[上机]` 供电与热：gadget 连接期间充电状态可读、无异常发热、长时间（数小时）emergency/SSH 会话稳定；MaxPower 声明与实际协商一致。
- [ ] D-9 `[混合]` Windows/macOS 主机识别（如适用）：NCM/ACM 驱动行为实测，D-USB-2（是否加 RNDIS）决策有据。

### 7.3 验收通过的定义

L0 通过 = H-1 至 H-7 全过 + D-1 至 D-4、D-7 过（RAM-only 形态）。D-5/D-6/D-8 为持久化形态与定版前置。任一 `[上机]` 项失败，先读 L0–L3 证据再改设计，禁止无日志盲改参数重试。

## 8. 未知项与下一步（主机侧优先）

1. 离线核查批（H-1/H-2/H-6）：内核配置、`.ko` 清单、DT 解包——一份材料同时解锁 §2.1、§4.2、§1.2 填实，是当前最高杠杆的主机侧工作。
2. D-USB-1（ADSP 是否 stage-1 必需）与 D-USB-2（是否加 RNDIS）两个决策点，分别依赖 D-1 实测与主机操作系统确认；决策前设计保持双分支。
3. flake 草案按 §3.5 断言与 §2.4 MAC 匹配修订——属草案变更，须另行标注与授权，本文未落任何改动。
4. Phase 1 交接假设 A1–A3、A9 的证伪/证实探针设计（内容标记 initrd、复位路径），与本文 §7 D 项合并排期，避免重复上机。

## 9. 红线复述

- 本文为 UNVERIFIED 设计：未构建、未演练、未上机；configfs 步骤、超时量级、体积预算均为草案值。
- 不提供刷写/分区命令序列；不写关键分区、不改槽位、不重锁、不禁用 AVB/verity；上机探针逐项单独授权。
- 空 authorizedKeys 镜像禁止产出与上线；私钥不进仓库/镜像/设备；emergency shell 无认证形态仅限探针期显式决策，不得静默带入定版。
