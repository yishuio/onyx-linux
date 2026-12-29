# ONYX-LINUX 第三阶段预研：NixOS 最小系统与双系统/恢复架构设计

- 设备：Redmi Turbo 4 Pro（`onyx`，国行 `25053RT47C`，Qualcomm SM8735，Adreno 825，16 GB RAM / 512 GB，HyperOS 3 / Android 16，内核 6.6.77 Android GKI）
- 日期：2026-12-24（Asia/Shanghai）；公开项目访问日期同日
- 性质：**设计稿，非实现承诺。** 云端只读研究：未接触设备，未执行 fastboot/adb，未刷写、未写分区、未实际 `nix build`（本机无 nix），不声称已构建成功。文中不给出可直接执行的分区/刷写命令序列；一切破坏性操作（GPT 修改、格式化、刷写、切槽、重锁）均需用户单独授权。
- 证据等级：`已验证（本项目）`（交接资料只读采集）/ `已验证（第三方）`（公开项目真机记录，本项目未复现）/ `源码依据` / `理论兼容` / `未知`。
- 前置结论：Bootloader 已解锁（用户确认，R-001，见 `../boot-chain/UEFI_FEASIBILITY_PHASE1.md` §0；KSU/SUSFS 可能伪装 `ro.boot.*`/AVB 属性，不得以属性判锁、不得重锁验证）。第一阶段：有条件 GO 主机侧、NO-GO 直接上机；DT/ACPI 发布、FDT/initrd 所有权、GOP 显示均未解。本稿所有启动路径都以「Phase 1/2 先证明 RAM-only 内核启动」为前提，未满足前不得进入存储布局实施。
- 交接资料：`~/workspace/user/files/ONYX_LINUX_PACKAGE.md`（multiboot/recovery、风险、硬件相关节）。

## 0. 核心结论（先读）

1. NixOS 最小系统本身（flake + stage-1/initramfs + systemd + SSH + USB gadget 网络）在 aarch64 上是成熟拼装问题（`源码依据`，mobile-nixos/nixos-sheng 已证明同类形态）；onyx 的真正门槛不在 NixOS，而在**内核/KMI 与启动交接**：原厂 GKI 6.6.77 + vendor 模块 vermagic 6.6.57 的 CRC 兼容性 `未知`，且无可用 UEFI/Linux 启动成品（Linux Boot ❌，`已验证（第三方）`+`源码依据`）。
2. 存储上只有一条硬约束链：A/B 仅两槽、OTA 写非活动槽、`super` A 槽已用 7612.91/7680 MiB（余约 67 MiB，`已验证（本项目）`）且物理尺寸记录矛盾（lpdump 8,053,063,680 B vs `sda33` 11,534,336 KiB，`未知`）。因此 Linux rootfs **不得放 `super`、不得占一整槽**；候选只剩「userdata 缩容划独立分区+ESP」与「userdata 内文件镜像」两类，前者动 GPT 且挤压 Virtual A/B COW，后者受 FBE 加密阻断——两者都需先解前置未知项（§5）。
3. NixOS generation 回滚只回滚 stage-2 用户空间，**不恢复 Android 分区、Bootloader、内核、DTB、stage-1**（§4）；恢复骨干只能是官方国行 Fastboot ROM + fastboot + 完整备份，第三方 recovery 仅辅助（§6）。

## 1. 参考项目核对（2026-12-24 只读）

| 项目 | URL | HEAD（ls-remote 核对） | 与 onyx 的关系 | 证据 |
|---|---|---|---|---|
| NixOS-sheng（DotRedstone） | https://github.com/DotRedstone/nixos-sheng | `aa082a774b258997f7a8e2ca80be10e26ea19556` | SM8550 平板 sheng 的 Mobile NixOS 移植：Android boot 镜像（非活动槽）+ 独立 ext4 `linux` 分区为维护路径；实验 U-Boot/EFI 从 B 槽专用 `linux-boot` ESP 经 systemd-boot 选 generation；内核为上游风格 7.3.0（pin `125eb0c`）+ mainline DTB。**内核路线与 onyx 的 vendor GKI 路线不同，只借集成形态** | `源码依据`（README/docs 检索）+ `已验证（第三方）`（其真机记录） |
| mobile-nixos | https://github.com/mobile-nixos/mobile-nixos | `820abae034cf834319f04cc45a76ee3577a64aa5` | 设备框架：stage-1 initramfs、Android boot image 构建、rootfs 生成、USB gadget 约定。onyx 无现成 device 定义，需新写 | `源码依据` |
| postmarketOS pmaports | https://gitlab.com/postmarketOS/pmaports | `817ed870e92a64963d926354fb74c75090811fcc` | 检索到 sheng 为 testing 类设备（`xiaomi-sheng`，SM8550 主线内核路线）；**本次检索未发现 onyx / yupei 的 pmOS 设备页或 pmaports 设备包**（检索未果 ≠ 断言不存在）。pmOS 的价值在主线化硬件状态表与 UCM/固件打包约定，非 onyx 现成支持 | `源码依据`（检索）+ `未知`（onyx/yupei 是否有未索引移植） |
| NixOS aarch64 官方文档 | https://wiki.nixos.org/wiki/NixOS_on_ARM （及 Building_Images 页） | —（wiki，无 commit） | aarch64 有官方 binary cache；镜像可原生/远程 builder/binformat QEMU/cross 构建；`nixpkgs.lib.nixosSystem` + flake 为标准入口。通用 SD/UEFI 镜像路径不适用于 onyx 的 ABL 启动链，仅借构建方法 | `源码依据` |
| arch-xiaomi-pad8（yupei，同 SM8735） | 交接资料 REF-01/02（`623f9827…`，2026-12-22/23 记录） | 本次未复核 | 同 SoC 的 vendor GKI + vendor 模块复用经验：KMI CRC 必须匹配、header v4、vendor_boot/dtbo/vbmeta 保持 stock、触摸 THP 需用户态解码、Turnip 需 KGSL backend、音频 AudioReach 无 ALSA UCM。平板外围与 onyx 不同 | `源码依据`（交接资料） |

GitHub API 本次因未认证限流不可用，HEAD 均以 `git ls-remote` 只读核对；nixpkgs HEAD 同日核对为 `b0447f79471269529c92a48bdf402ffc87ed515c`（https://github.com/NixOS/nixpkgs ），但 flake 草案中 nixpkgs 仍以分支名占位、未 pin、未求值。

## 2. NixOS ARM64 Flake 结构草案（未验证）

设计原则：把「设备无关的最小系统」「onyx 硬件接口」「启动镜像打包」三层分开，使内核路线（vendor GKI vs 未来主线）可替换而不动用户空间；stage-1 与 stage-2 分开求值，复刻 nixos-sheng 已验证的边界（`已验证（第三方）`）：boot 镜像固定 kernel+DTB+stage-1+cmdline，generation 只更新 stage-2。

```text
onyx-linux/nixos/                  # 草案目录（本次产出，全部 UNVERIFIED）
├── flake.nix                      # inputs: nixpkgs / mobile-nixos（占位，未 pin）
├── hosts/onyx-minimal/
│   └── configuration.nix          # 最小系统：systemd/SSH/USB 网络，无桌面
├── modules/
│   ├── onyx-hardware.nix          # 内核接口占位：模块/固件/DT 路径（TODO 填实）
│   └── usb-gadget.nix             # configfs gadget RNDIS/ECM 设计占位
└── README.md                      # 未验证声明与前置门禁
```

关键配置片段（完整草案见 `../../nixos/`，以下仅示意结构，**未求值、未构建**）：

```nix
# flake.nix（节选，UNVERIFIED / NOT BUILT / NOT FLASHABLE）
{
  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable"; # TODO: pin rev
    mobile-nixos.url = "github:mobile-nixos/mobile-nixos"; # TODO: pin rev；onyx device 定义尚不存在
  };
  outputs = { self, nixpkgs, ... }: {
    nixosConfigurations.onyx-minimal = nixpkgs.lib.nixosSystem {
      system = "aarch64-linux";
      modules = [ ./hosts/onyx-minimal/configuration.nix ];
    };
    # stage-2-only 求值（不重建 kernel/stage-1）与 boot 镜像打包输出：待内核路线定版后补
  };
}
```

构建方式选项（`源码依据`，官方 ARM 文档）：aarch64 原生/远程 builder 优先（可命中官方 cache）；binfmt QEMU 次之（慢）；cross 编译最易踩包级问题。最小系统包集刻意压小，正是为了让首次构建尽量吃 cache、把变量留给内核/驱动。**本机无 nix，本次未做任何求值检查**；草案语法正确性 `未知`，首次主机侧工作应先在有 nix 的环境做纯求值（`nix flake check` 级别）再谈构建。

## 3. 最小 rootfs 设计：initramfs / systemd / SSH / USB 网络

目标形态：无桌面、无 Wi-Fi 依赖的「可 SSH 登录的最小系统」，作为一切硬件验证的载体。分两段：

### 3.1 stage-1（initramfs）

- 职责：挂载 rootfs（独立分区或文件镜像，见 §5）、加载早期模块（UFS/phy、ext4/f2fs、USB gadget 相关）、失败时落入可诊断状态（串口无、显示未证 ⇒ 诊断通道本身是设计项，见下）。
- 形态选项：(a) mobile-nixos stage-1（自带 framebuffer generation 菜单、USB gadget 救援网络，sheng 已验证 `已验证（第三方）`）；(b) NixOS 标准 systemd-initrd（`boot.initrd.systemd.enable`）。onyx 显示/GOP 未解 ⇒ (a) 的菜单在 onyx 上 `未知`，但其「stage-1 即带 USB 网络救援」思想应保留；倾向 (a) 为骨架、菜单降级为可选。
- 体积约束：若走 Android boot 镜像路径，kernel+initrd 须塞进 boot 分区 96 MiB（98,304 KiB，`已验证（本项目）`）；固件大包只能放 stage-2（sheng 同样受此限，`已验证（第三方）`）。若走 UEFI+ESP 路径，约束变为 ESP 容量与 FD 交接（Phase 1 未解）。
- 内核配置缺口（`已验证（本项目）`，交接资料 #3）：原厂配置缺 `DEVTMPFS`、`FHANDLE`、`AUTOFS_FS`、`CRYPTO_USER_API_*`、`USER_NS`/`PID_NS`、`NF_TABLES`、`VT`。systemd 最小运行需要其中数项（DEVTMPFS/FHANDLE 为硬需求）；补齐必须走 onyx 专属 config fragment 且不破坏 KMI（yupei 已证明 fragment 路线可行，`源码依据`；onyx 上 `未知`）。

### 3.2 stage-2（systemd 用户空间）

- systemd 为 PID 1；最小服务集：`sshd`（仅密钥登录）、USB gadget 网络（下）、`systemd-networkd` 或静态地址、时间同步可选。无 NetworkManager（sheng 记录其 Wi-Fi 路径有 issue，`已验证（第三方）`；最小系统不引入）。
- 用户：单普通用户 + sudo；root 密码锁定、SSH 禁密码。主机密钥在首次启动生成并持久化到 rootfs（避免每次重刷变指纹）；凭据不进 flake、不进仓库。
- 日志持久化到 rootfs（`Storage=persistent`），因为无串口时事后日志是主要诊断手段；同时保留 stage-1 失败时把日志写回 ESP/镜像文件的设计位（`理论兼容`，未实现）。

### 3.3 USB gadget 网络（RNDIS/ECM）

- 硬件/配置现状（`已验证（本项目）`）：`dwc3_msm`、`USB_GADGET/CONFIGFS/TYPEC=y`、`CDCETHER/NCM/EEM=m`、`RNDIS_HOST` 未启用（注意：这是 host 侧 RNDIS，gadget 侧 function 需另核 `CONFIG_USB_F_RNDIS/ECM` 是否在 vendor 模块中，`未知`）；Type-C `data_role=host [device]`、PD 3.0。
- 设计：configfs 组复合 gadget，优先 ECM（Linux/macOS 主机免驱）+ RNDIS（Windows 主机）双 function，或 NCM（若模块齐备）；静态私网地址（如 172.16.42.1/24，mobile-nixos 惯例量级，`理论兼容`）+ DHCP 可选。gadget 起来即 SSH 可达，是最小系统的第一验收标准。
- 风险：yupei 经验显示 dwc3-msm 需强制 peripheral 模式且依赖 ADSP 固件链（`源码依据`）；onyx 上 USB 角色切换、PD 协商、ADSP 依赖均 `未知`。USB 网络不通时最小系统无任何交互通道——这是 stage-1 必须自带 gadget 救援、且首次上机必须 RAM-only 的原因。

## 4. 与原厂内核的接口 + 独立更新/回滚边界

### 4.1 内核接口（路线：vendor GKI 优先，ADR-0005）

- 内核：原厂 GKI 6.6 系列。运行内核 `/proc/version` 为 6.6.77、vendor 模块 vermagic 多为 6.6.57 且带 `modversions`（`已验证（本项目）`）；候选源码 6.6.144（xiaomi-onyx-dev lineage-24.0）/6.6.143（konoha-kernel-gki）均未验证 KMI/CRC 兼容。**同 6.6 系列 ≠ 同 KMI**；必须以 stock 模块 `__versions` CRC 与候选内核 `Module.symvers` 比对定版（yupei `check-kmi.py` 模式，`源码依据`）。
- 模块加载：`/vendor_dlkm` 394 个 `.ko` + `/system_dlkm` 96 个，605 已加载、140 个未匹配可见清单（`已验证（本项目）`）；`modules.load` 非依赖顺序，须按 `modules.dep` 闭包加载（yupei 经验）。设计上 stage-1 只加载启动必需闭包（UFS、文件系统、USB、显示早期），其余 stage-2 按需；模块文件来源二选一：只读挂载 stock `vendor_dlkm`/`system_dlkm`（随 OTA 变化、与内核版本耦合）或拷贝进 rootfs（版本冻结、占空间、需同步策略）。倾向拷贝冻结 + 版本清单入 flake，与 generation 一起回滚。
- 签名：`MODULE_SIG_PROTECT=y`、`SIG_FORCE` 未启用（`已验证（本项目）`）；实际签名链 `未知`。设计不依赖自签模块；若未来需自建模块，先核签名策略。
- 固件路径：stock 布局含 `/vendor/firmware_mnt`（vfat ro）、`modem_firmware`、`dsp`、`bt_firmware`、`persist` 等（`已验证（本项目）`）。Linux 侧设计：remoteproc 固件（modem/ADSP/CDSP/WPSS）走只读挂载 stock 分区或提取注入 `/lib/firmware`（sheng/yupei 两种已验证形态）；`persist` 只读（WLAN MAC、蓝牙地址等，绝不写）。固件文件清单与加载顺序须 Phase 4 离线整理，`未知`项多（WCN7750、Orne 蓝牙 `orn*10` vs `hmt*20` 选择等）。
- DT：运行时 FDT 已取得（846,401 B，`已验证（本项目）`）；Mu-Silicium 静态 DTB 为 Tuna SoC 级、memory 全零，不可直接用（Phase 1 §2.2）。设计取向：以 stock FDT/dtbo 为硬件描述真源，Linux 侧只做最小 overlay/修正；DT 由 ABL 交接（x0）还是随 boot 镜像追加、dtbo 是否被应用，均 `未知`，属 Phase 1/2 门禁。

### 4.2 独立更新与 generation 回滚边界（硬边界）

| 变更 | generation 回滚可覆盖 | 说明 |
|---|---|---|
| stage-2 包/服务/用户配置 | ✅ | NixOS 标准机制（`源码依据`）；sheng 已验证 stage-2 独立更新（`已验证（第三方）`） |
| rootfs 内拷贝的 vendor 模块/固件 | ✅（若随 generation 打包） | 设计选择，见 §4.1；只读挂载 stock 分区则不受 generation 控制 |
| 内核 / DTB / stage-1 / cmdline | ❌ | 在 boot 镜像或 ESP 中，须单独重打/重刷（破坏性，需单独授权）；sheng 同边界 |
| Android 分区（super/boot/dtbo/vbmeta…） | ❌ | generation 不触碰、也不能恢复 |
| Bootloader / AVB / 槽位元数据 | ❌ | 同上；误改只能靠 §6 恢复骨干 |
| GPT / 分区布局 | ❌ | 同上 |

更新策略设计：NixOS 侧更新与 HyperOS OTA **完全解耦、互不触发**；HyperOS OTA 前须有检测清单（OTA 将写非活动槽、可能重建 super、可能更新 boot/dtbo/vbmeta——覆盖范围 `未知`，L-006），OTA 后先验证 Android 正常、再验证 Linux 启动路径未被覆盖，才允许下一次 NixOS 更新。禁止把 NixOS 更新做成「顺手刷 boot 镜像」的自动化。

## 5. HyperOS 共存存储布局选项对比

共同前提（`已验证（本项目）`）：A/B 两槽、当前 `_a`；Virtual A/B + userspace snapshots + compression 开启；`super`（sda33）A 槽 8 个动态分区 7612.91/7680 MiB、B 槽 extents 为空、物理尺寸两记录矛盾；`userdata`（sda34，约 479 GiB）f2fs、`/data` 经 dm 映射（FBE 加密形态细节 `未知`，但 Android 16 默认 FBE + metadata 加密为 `理论兼容` 级常识，须实测确认）；6 GiB `dm-swapfile` 存在；`metadata`（sda17）f2fs。

| 选项 | 形态 | 优点 | 致命/主要问题 | 证据 |
|---|---|---|---|---|
| A. 独立分区 + ESP | 缩小 userdata，划 `linux`（ext4）+ `linux-boot` ESP（FAT32）；sheng 维护路径即此形态 | 与 Android 动态分区彻底隔离；UEFI/systemd-boot 与 Android boot 两条启动路都可承载；generation/rootfs 语义干净 | 改 GPT = 破坏性操作，需单独授权 + 全备份；缩容挤压 VAB COW 快照与 swapfile 空间，OTA 可能因空间不足失败，阈值 `未知`（L-009）；userdata f2fs 缩容本身需离线操作、清数据风险 | 形态 `已验证（第三方）`（sheng）；onyx 可行性 `未知` |
| B. userdata 内文件镜像 | rootfs 做成镜像文件存于 userdata，stage-1 loop 挂载 | 不动 GPT；删除即卸载；理论上 OTA 不触碰 | **FBE 阻断**：userdata 文件级加密，Linux 侧无 Android 密钥体系（keymaster/TEE）则读不到镜像文件；除非镜像放未加密区或预先解密导出，均为未证路径。另：Android 运行时文件系统一致性、镜像文件被 OTA/清理误删风险 | 阻断分析 `理论兼容`；onyx FBE 细节 `未知` |
| C. super 内逻辑分区 | 在 super 动态分区中加 Linux 分区 | 不动 GPT 物理布局 | **否决**：A 槽仅余约 67 MiB；super 同一时刻只承载一个槽、OTA 重建即覆盖；物理尺寸本身矛盾未解。交接资料已明确禁止 | `已验证（本项目）`（余量） |
| D. 占用非活动槽 | Linux boot 镜像放 B 槽 boot 等分区（sheng 维护路径的一部分） | 不动 userdata/GPT | **单独使用否决、仅作启动镜像载体时有条件**：HyperOS OTA 写非活动槽会覆盖之；两槽被 Android A/B 语义占用，Linux 无独立槽。且切槽/槽位重试行为 onyx 未验证 | OTA 行为 `理论兼容`+交接资料；onyx `未知` |

分析要点：

- **Virtual A/B COW**：OTA 期间快照 COW 设备建在 userdata 空间上（userspace snapshots 开启，`已验证（本项目）`）；选项 A 缩小 userdata 直接减少 COW 可用空间，叠加 6 GiB swapfile 与用户数据增长，OTA 失败模式是「更新中途空间不足」而非启动失败——必须在设计期预留并实测阈值（当前 `未知`），不能靠经验值。
- **OTA 写非活动槽冲突**：任何放在 B 槽 Android 分区（boot/init_boot/vendor_boot/dtbo/vbmeta/recovery）里的 Linux 载荷，都会在下一次 HyperOS OTA 时被覆盖或使 OTA 校验失败（二选一，均为坏结果）；选项 A 的独立分区不在 OTA 写入集内（`理论兼容`，须以官方 OTA 包离线解析确认写入清单，L-006）。
- **FBE 影响**：选项 B 的阻断是结构性的——不是「挂载参数」问题，而是密钥在 TEE/keymaster 内、Linux 用户空间无合法取钥路径（且不应尝试绕过）。若未来证明存在未加密的可用区域或官方支持的导出路径，再重估 B；在此之前 B 只适合「Android 侧预置、Linux 侧只读消费非敏感数据」的辅助用途，不作 rootfs。
- **super 矛盾**：lpdump 7.5 GiB vs sda33 11.0 GiB vs 设备树 11.0/8.5 GiB 三套值（`已验证（本项目）`记录矛盾）。在独立核实物理分区与元数据前（R-004），任何涉及 super 边界的布局计算都不可信；选项 A 的 userdata 起止同样须以实测 GPT 为准，本稿不给分区号/偏移/命令。
- **倾向（非决定）**：长期形态倾向 A（独立 `linux` + ESP），但其前置门禁最重（GPT 授权、全备份、COW 阈值、super/GPT 实测、恢复演练）；在门禁满足前，唯一允许的形态是 RAM-only 探针（rootfs 在 initramfs/内存中），不落盘。最终选择须用户在门禁清单齐备后单独决策。

## 6. 恢复架构

骨干（唯一主干）：**官方国行 onyx Fastboot ROM + fastboot + 完整备份**（交接资料既定，`源码依据`）。已知可用完整包量级：OS4.0.4.0.XOLCNXM（Fastboot 约 11.0 GB）、OS3.0.305.0.WOLCNXM / OS3.0.306.0.WOLCNXM（约 10.8 GB）（交接资料记录，`已验证（本项目）`为资料核对、非实刷）。原则：只用与本机区域（CN）匹配的官方包；Clean all 类恢复不运行带 lock 的脚本；禁止重锁、禁止绕 ARB、禁止用第三方 recovery 降级刷旧固件；ARB 索引 `未知`（新-1），恢复前必须核对目标包与当前 ARB 的关系——降级恢复可能被拒或变砖。

备份清单（任何破坏性操作前的前置门禁，缺一不可）：

1. 官方国行 Fastboot ROM 离线包 + 校验和，版本与当前系统/ARB 关系已核对；恢复主机（fastboot 工具、驱动、线材）已验证能识别设备（只读识别，不刷写）。
2. 用户数据完整备份（应用数据、照片、文件、账号恢复信息），并验证可读；明确接受 Clean all 会清 userdata。
3. 当前系统状态记录：槽位、构建指纹、内核版本、分区表只读快照、super/lpdump 元数据（只读采集，不读块设备内容冒充备份）。
4. NixOS 侧：flake 仓库（含 lock）、rootfs 镜像或可重建路径、SSH 主机密钥与用户凭据的离线保管；generation 回滚不替代此备份（§4.2）。
5. 恢复演练记录：至少在纸面走通「进 fastboot → 官方包恢复 → 回 HyperOS → 数据还原」全流程与失败分支（进不了 fastboot、包校验失败、ARB 拒绝）；EDL/9008 仅作最后手段且需官方工具，未验证、高风险，不列入常规路径。

第三方 recovery（TWRP/OrangeFox 类，onyx 社区有构建记录，交接资料 #12）定位：**仅辅助**——可用于文件级抢救、镜像备份/还原的便利工具；不得作为唯一恢复路径，不得用其刷旧固件降级，其本身刷入即属破坏性操作需单独授权，且国行兼容性 `未知`。

失败分级与对应恢复：stage-2 坏 → generation 回滚；内核/stage-1 坏 → 重打 boot 镜像/ESP（单独授权）或 RAM-only 探针验证；Android 分区被覆盖/GPT 损坏 → 官方 Fastboot ROM 骨干；进不了 fastboot → 停手评估 EDL，不自行尝试未验证工具链。

## 7. 桌面 GNOME/KDE 前置条件清单

桌面是最后阶段；以下每项都是独立门槛，未过不承诺桌面可用。GNOME 与 KDE Plasma 共同依赖 Wayland 合成器栈（mutter/KWin）对 DRM/KMS + GBM/EGL 的要求；任一门槛只到「帧缓冲能亮」都不够。

| 子系统 | 现状 | 门槛（全部满足才算过） | 证据 |
|---|---|---|---|
| GPU / Adreno 825 | `msm_kgsl`/`msm_drm` 为 vendor 模块，`CONFIG_DRM_MSM` 未设；yupei 同 GPU（KGSL chip id 0x4403 系）需 Mesa Turnip + KGSL backend 自建 | KGSL 设备节点在 Linux 侧可用；Turnip（freedreno-kgsl）对 825 的支持建成并跑通 Vulkan/EGL；或 mainline msm DRM 路线成立（二选一，未定） | 现状 `已验证（本项目）`；路线 `源码依据`（yupei）+ onyx `未知` |
| 显示 / DSI 面板 | OLED 1280×2772、panel `<panel-cell-id>`、`qcom,sde-kms`、DSC vid 模式；UEFI 侧 GOP/菜单未证（Phase 1） | SDE/KMS 在 Linux 侧点亮面板并可控刷新/亮度；合成器能做 modeset 而非仅继承 ABL 最后一帧；旋转/刘海/圆角几何正确 | 现状 `已验证（本项目）`（Android 侧）；Linux 侧 `未知` |
| 触摸 | Novatek NT38771 SPI + Xiaomi THP，10 点 MT；yupei 同类 THP 需用户态守护进程解码电容帧 | NT38771 驱动或 THP 用户态解码在 onyx 几何/固件（`o10u` tm/csot）上产出标准 evdev MT 事件；libinput 识别；手势/边缘误触可接受 | 现状 `已验证（本项目）`；驱动 `未知`（L-012） |
| 音频 | WCD9378 okay、WCD939X/WSA disabled、2× AW882xx + 2× SIA91xx；yupei 为 AudioReach PAL/AGM 闭源用户态、无 ALSA UCM | ADSP 音频 PD + ACDB/mixer（onyx stock）链路打通，PipeWire 能枚举扬声器/耳机/麦克风并出声；或 ALSA UCM 路线被证明存在 | 现状 `已验证（本项目）`；Linux 侧 `未知` |
| 电源 / 充电 / 热 | bq27z561 电量计、sc8581/hl7603 充电、MCA 策略 okay；cpufreq 4 policy；USB-C PD 依赖 ADSP 链（sheng/yupei 经验） | 电量/充电状态可读且充电策略安全（不过充、温控有效）；suspend/resume 或至少 idle 功耗可接受；桌面负载下热节流不失控。**电池安全是桌面长时运行的硬门槛** | 现状 `已验证（本项目）`；Linux 侧 `未知` |
| 输入/其他 | gpio-keys、pmic_pwrkey、音量键、触觉、指纹节点存在 | 电源/音量键事件、屏幕键盘或外接键鼠路径、亮度/音量 OSD 闭环；指纹非桌面必需，可后置 | 现状 `已验证（本项目）`；Linux 侧 `未知` |
| 无线（桌面体验项） | WCN7750 WLAN（icnss2/cnss2）、Orne 蓝牙 | Wi-Fi 关联 + 蓝牙 HID；非桌面启动门槛，但是「可用桌面」的体验门槛 | 现状 `已验证（本项目）`；Linux 侧 `未知` |

顺序建议：最小系统 SSH 验收 → 显示 KMS 点亮 → GPU/EGL → 触摸 evdev → 电源安全 → 音频/无线 → 才选 GNOME 或 KDE 做集成（两者在 NixOS 均有现成模块，`源码依据`；选择取决于合成器对上述栈的实际表现，非先验决定）。

## 8. 未知项与下一步（主机侧优先）

1. 内核/KMI 定版：模块 `__versions` CRC vs 候选内核 `Module.symvers` 离线比对（Phase 4 核心，决定一切）。
2. super 物理尺寸与 GPT 实测只读核实（R-004）；HyperOS OTA 写入清单离线解析（L-006）；VAB COW 空间阈值（L-009）。
3. FBE 形态实测确认（决定选项 B 是否彻底关闭）；userdata 缩容可行性仅做纸面评估，不操作。
4. flake 草案在有 nix 的主机上纯求值检查 → 最小系统构建（主机侧）→ 镜像体积核对（96 MiB 约束）。
5. Phase 1 门禁推进：RAM-only 内核探针设计（单独授权），验证 FDT/initrd 交接与 USB gadget 救援通道；未过此关，§5 布局不进入实施讨论。

## 9. 红线复述

- 本稿未构建、未测试、未上机；所有配置片段未验证。
- 不提供分区/刷写命令序列；GPT 修改、格式化、刷写、切槽、重锁、禁用 AVB/verity 均需用户逐项单独授权。
- generation 回滚 ≠ 系统恢复；第三方 recovery ≠ 恢复骨干；UEFI 能识别硬件 ≠ Linux 驱动可用。
