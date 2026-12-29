# ONYX-LINUX NixOS flake 静态复检（结合 r15 / stage1 / stub）

- 日期：2026-12-24（Asia/Shanghai）；并行线 AE。
- 性质：**主机侧静态复检。** 未碰设备，未 adb/fastboot，未刷写，
  未碰共享看板（PROJECT_STATUS/TASK_BOARD 等），**未改任何构建输入**
  （`nixos/*.nix`、`nixos/stage1/*`、fragment、脚本均未改；本文件为
  唯一新增）。修复只给建议清单（§6），不落改动。
- 前置：`FLAKE_STATIC_CHECK.md`（首检 P0/P1/P2 与工作流 4 的 P1 修复）、
  `R15_BASELINE_RECHECK_2026-12-24.md`（线 U）、stage1 草案（线 A）、
  `SYSTEMD_STUB_SOURCE_EVAL_2026-12-24.md` §7/§8（线 V/Y：Debian trixie
  arm64 未签名 `systemd-boot-efi 257.13-1~deb13u1` 已获取提取、
  `.cmdline` ASCII 约束关闭）。
- **核心声明不变：未求值、未构建、未上机。** 本机仍无 nix（见 §1），
  静态通过不等于 `nix flake check` 通过，更不等于可启动/可刷写。
  证据分级沿用：样本实测（离线 IKCONFIG）/ 文本实测（本机 grep/脚本）/
  记忆未验证（NixOS 选项语义）/ 未知。

## 0. 结论先行

1. **flake 本体无新硬伤，P1 修复保持成立**：nixpkgs 已 pin 40 位 rev、
   mobile-nixos 死 input 已删、`system` 参数已删且 `hostPlatform` 只写
   一处、空钥 fail-closed 断言、key-only 登录、双 bootloader 关 +
   `warnings` 明示、通用内核顶替警告——本线 32 项交叉核对全过（§1）。
2. **但 flake 与三条新证据线之间有四处未接线**（本复检主要发现）：
   - **stage1 未接入 flake**：`nixos/stage1/` 脚本在全部 `.nix` 中零引用
     （仅一条注释提及 busybox）；busybox/dropbear 包、initramfs 组装、
     `/etc/onyx/authorized_keys` 注入均不在 flake 内。stage1 与 stage2
     是两套平行草案，靠人工契约（IP/MAC/VID:PID/顺序）对齐，构建系统
     不保证一致（§3）。
   - **stub/UKI 未接入 flake**：真实 stub 已到手，但 flake 内无
     `linuxaa64.efi.stub`/ukify/UKI 输出、无 ESP 文件系统、
     `boot.loader.systemd-boot.enable=false` 注释仍写「启动路径未决」。
     stub 来源关闭 ≠ flake 能产出 UKI；且 Debian stub 257.13 与
     pin 的 nixpkgs 内 systemd 版本关系未核（§4）。
   - **r15 结论未回填注释**：`usb-gadget.nix`/`onyx-hardware.nix` 多处
     注释停留在 KMI 前口径（vermagic 之谜、U_SERIAL_CONSOLE 未知、
     「ACK baseline 源码依据」），与样本实测结论不一致，误导风险
     大于功能风险（§2 表）。
   - **initrd 压缩与 kernelParams 未显式钉死**：flake 无
     `boot.initrd.compressor`、无 `boot.kernelParams`。r15 样本
     `RD_XZ` 关、内建 cmdline `console=ttynull ... bootconfig` +
     `CMDLINE_EXTEND`、无 simpledrm——默认值若漂移（如压缩选 XZ）
     是静默不可启动面，必须显式化（§2/§4）。
3. 计数：新发现 **P1 级未接线 4 项**（上）/ P2 级注释滞后与显式化
   建议 7 项（§5）；首检 P0-C1 已由删 `system` 关闭（文本级），
   P0-C2（stateVersion 25.11 与 pin rev 的版本关系）仍未知，
   `flake.lock` 仍缺失。

## 1. 实际运行的静态检查（2026-12-24 本线实测）

| 检查 | 结果 | 口径 |
|---|---|---|
| `command -v nix nix-instantiate nixfmt statix deadnix qemu-system-aarch64` | 全部无结果 | 环境事实：flake 未求值、lint 未跑，不伪造 |
| 本线交叉核对脚本（/tmp 一次性，未入库）：5 个 `.nix` 括号配平（剥离 `''` 多行串/双引号串/注释后栈检）、pin 形态、死 input、`hostPlatform` 单写、imports 存在、空钥 fail-closed、key-only、双 bootloader 关、stage1↔stage2 契约（IP/MAC/VID:PID/ACM 先行/绑定最后/接管不重建）、无私钥/密码哈希、无 RNDIS 活跃引用、注释滞后标记 | **32/32 PASS** | 文本级；配平≠语法正确（同首检 §1 局限） |
| `scripts/test-stage1-synthetic.py` | **20/20 PASS**（sh -n、顺序不变量、禁词缺席） | 合成/文本级，非真机 |
| `scripts/check-fragment.py --self-test` | **15/15 PASS** | 合成样本 |
| stub 产物 `sha256sum -c SHA256SUMS.txt`（artifacts/systemd-stub-debian-trixie-UNVERIFIED） | **12/12 OK** | 只读复算，未执行 EFI 二进制 |
| `scripts/run-static-checks.py` 全套 | **未完成**：env:nix/qemu 两项 SKIP、accept 4 项 PASS、kmi/fragment 自测 PASS、handoff 8 项 PASS、sec-guard 53 PASS 后，在 `check-patches-hob-docs.py` 子进程 120 s 超时中断（rc=1，TimeoutExpired） | 当时多线并行、主机负载高；**不得引用为全套通过**。此前各线记录的 54 pass/0 fail/2 skip 为彼时快照，本线未复现全套，待负载回落后由整合线复跑确认 |

对象哈希（复检时点，构建输入未改实证）：

| 文件 | SHA256（前 8） | 行数 |
|---|---|---|
| `nixos/flake.nix` | `66746e05…` | 30 |
| `nixos/hosts/onyx-minimal/configuration.nix` | `621704b6…` | 101 |
| `nixos/hosts/onyx-minimal/authorized-keys.nix` | `3fbf9aa7…` | 15 |
| `nixos/modules/onyx-hardware.nix` | `e1cd857e…` | 46 |
| `nixos/modules/usb-gadget.nix` | `cec762a1…` | 93 |
| `nixos/stage1/onyx-stage1-init.sh` | `64d78883…` | — |
| `nixos/stage1/onyx-usb-gadget.sh` | `505cf76c…` | — |

TODO 计数：全部 `.nix` 共 17 处（与首检时点同量级；内核/DT/模块闭包/
固件/rootfs/序列号/getty 等，均为明示占位）。

## 2. 结合 r15 复核（线 U）：flake 注释与结论对齐情况

样本口径 = 同版本官方样本 IKCONFIG（r15 `4a507830…`，含构建叠加层；
≠ r15 裸 defconfig，≠ 本机 config，U1 未证）。候选 final 仍待构建线。

| r15 样本实测结论 | flake 现状 | 判定 |
|---|---|---|
| `USB_CONFIGFS_ACM/NCM=y`、`F_ACM/F_NCM/LIBCOMPOSITE/U_SERIAL/U_ETHER` 全内建 | `usb-gadget.nix` 头注释仍写「ACK baseline 源码依据；onyx function 级 config 未知」 | 结论方向对、证据等级滞后：应升为「样本实测内建，本机未知（U1）」；stage1/2 均不列 gadget `.ko` 正确 |
| `USB_CONFIGFS_RNDIS` 关 | 草案无 RNDIS，注释明示缺席待 D-USB-2 | ✅ 一致 |
| `U_SERIAL_CONSOLE` 关 → `console=ttyGS0` 不可用 | `usb-gadget.nix` TODO 仍写「console=ttyGS0 支持未验证，U_SERIAL_CONSOLE 未知」 | **滞后**：样本口径已关闭；ACM getty 本身（ttyGS0 节点上跑 getty）不依赖该项，节点编号/认证仍未知，两件事须拆开写 |
| `USB_DWC3_QCOM=y` 内建与 vendor `dwc3_msm` 并存；`USB_DWC3_DUAL_ROLE=y` | `usb-gadget.nix` TODO 只写「dwc3_msm 模块加载/ADSP 顺序未知」 | 部分滞后：排序未知仍成立，但 glue 构成已非「只有 vendor 模块」；候选若缺 `USB_DWC3_QCOM` 是 config delta，flake 注释应指向构建线 diff 归因，不得在 flake 里顺手补模块 |
| fragment 五项新增前提属实（DEVTMPFS/FHANDLE/AUTOFS/AF_ALG×2 原厂缺失）；TMPFS 两项 pin 前提不成立（重分类 7 新增+1 pin，线 X） | `onyx-hardware.nix` 注释只列 fragment 名与四项，未提 TMPFS 重分类 | 滞后：stage2 systemd 对 tmpfs xattr/ACL 的依赖在 CRC 洗清前是降级面，注释应登记；fragment 本体冻结中，本线不改 |
| `SECCOMP/IPV6/NET_NS/UTS_NS/TIME_NS/AUDIT=y`（样本） | flake 无对应注释；`networking.useNetworkd`、openssh 默认沙箱面未登记 | 降级清单缩小是好消息，但属样本口径；候选 final 复实前不得写成已保证 |
| `USER_NS/PID_NS/NF_TABLES/VT` 关（黑名单复实） | flake 未显式关任何依赖它们的服务 | ⚠️ 隐含面：systemd 服务沙箱选项（`PrivateUsers=` 等）与 nftables 防火墙后端若被 nixpkgs 默认拉起，将静默降级/报错（记忆未验证）；首次求值时须查 `networking.firewall` 后端与服务沙箱实际渲染，注释先登记 |
| `RD_GZIP/LZ4/ZSTD=y`，`RD_XZ` 关 | flake 无 `boot.initrd.compressor` | **P1 显式化缺口**：压缩格式由 nixpkgs 默认决定（记忆未验证其当前默认），一旦默认或日后改动选 XZ，initrd 在样本内核上不可解。建议显式钉 `gzip`（与探针打包脚本白名单一致）或 zstd 并登记理由 |
| 内建 cmdline `console=ttynull … bootconfig` + `CMDLINE_EXTEND=y`；`EFI_ARMSTUB_DTB_LOADER` 关；无 simpledrm/simplefb | flake 无 `boot.kernelParams`；`hardware.deviceTree` 仅注释 TODO | **P1 显式化缺口**：loader/UKI `.cmdline` 只能追加、删不掉 `console=ttynull`；DT 只能经配置表，`hardware.deviceTree` 的 NixOS 常规路径（ESP 放 dtb / loader 传 dtb）与 DT 单发布禁令冲突，注释须明示禁用该路径而非留 TODO 形态；`console=tty0` 在无 simpledrm 时消费者未知，不得假设 GOP 直达 |
| `DEVTMPFS` 原厂缺失（fragment 新增） | stage2 默认假设 devtmpfs；stage1 脚本手工建伪文件系统 | 一致但须登记：fragment 未定版前 stage2 的 `/dev` 前提不成立，是 KMI 门的一部分而非 flake 可单独修复 |

另：`onyx-hardware.nix:22` 注释「vermagic 6.6.57 vs running 6.6.77」
为 KMI 前口径——样本侧已实证 vermagic 差异是伪矛盾（CRC 全等、
module_layout 三源一致），注释应改为指向 KMI 真实分析与候选 symvers
待证，避免后续读者重开已关闭问题。

## 3. 结合 stage1（线 A）：两套草案的契约与断点

已对齐（文本实测）：静态 IP `172.16.42.1/24`、MAC
`02:00:00:42:00:01/02`、VID:PID `0x1d6b:0x0104`、ACM 先于 NCM
链接、UDC 绑定最后、已绑定接管不重建、无 UDC 可见失败、空钥
fail-closed（stage1 查 `/etc/onyx/authorized_keys` 非空且 `ssh-/sk-`
前缀；stage2 断言同前缀规则）、stage1 dropbear :2222 与 stage2
OpenSSH :22 分端口不冲突。

断点（P1/P2）：

1. **构建接线缺失（P1）**：stage1 脚本、busybox、dropbear、
   initramfs 组装（内容/体积 ≤32 MiB 预算，H-5）均不在 flake 内；
   `boot.initrd.systemd.enable=false` 只表达了「不用 systemd-initrd」，
   不等于 stage1 已成为 initrd。探针 initrd 现由
   `scripts/package-probe-image.py` 在 flake 外组装——两条组装路径
   （探针脚本 vs 未来 NixOS initrd）须在定版时合并为一条并登记，
   否则契约靠人工同步必然漂移。
2. **公钥双来源（P1）**：stage2 公钥来自 `authorized-keys.nix`
   （当前故意为空、求值即断言失败）；stage1 公钥来自 initrd 内
   `/etc/onyx/authorized_keys` 文件。同一把钥须注入两处且指纹一致，
   现无任何机制保证；且空钥状态下 flake 连求值都过不了，探针
   initrd 无法由本 flake 产出（探针路径本就不经 flake，须明示）。
   建议：定版时单点注入（同一文件生成两处）+ 指纹入构建 manifest
   （README 已登记待实现）。
3. **switch_root 接管未实现**：stage1 持久 rootfs 路径落 emergency
   明示；stage2 gadget 服务的「接管不重建」已写好，但 stage1→stage2
   的交接（rootfs 挂载、`/dev`、journal 持久化、主机密钥持久化）
   无 flake 侧对应配置。`services.journald.storage="persistent"` 与
   sshd 主机密钥都依赖占位 rootfs（P1-4 残余不变）。
4. **序列号/MAC 持久化**：stage1 与 stage2 均为占位
   `ONYX-UNVERIFIED-0000` + 固定 MAC，TODO 一致；定版须同一持久化
   来源，否则 stage1/stage2 枚举身份不一致、主机侧识别漂移。
5. H 项状态不变：H-1 已由 r15 复核部分关闭（USB_F_*/U_SERIAL_CONSOLE
   样本口径；PSTORE/看门狗仍待）、H-2 模块闭包待 KMI 定版、
   H-3 构建断言负向测试待 nix 主机、H-4/H-5/H-6/H-7 未做。
   STAGE1_CHECKLIST 的 H-1 行应随 r15 结论更新口径（本线不改该文件，
   登记于 §6）。

## 4. 结合 stub（线 V/Y）：UKI 路径与 flake 的关系

已关闭（主机侧）：未签名 stub+loader 同包同版 257.13-1~deb13u1
到手、PE 静态核验、合成 UKI 19 项验收、`.cmdline` ASCII 约束
（脚本现 UTF-8 存储在 ASCII 子集内与 257 链一致；非 ASCII 未拒，
硬化待办在打包脚本侧）。

flake 侧未接线（P1/P2）：

1. **无 UKI/ESP 输出（P1）**：flake outputs 只有
   `nixosConfigurations.onyx-minimal`；无 UKI 组装、无 ESP
   `fileSystems`、无 loader 条目。`configuration.nix` 注释
   「Android boot image vs UEFI+ESP systemd-boot 未决」已滞后于
   stub 到手与分区设计（ESP 1 GiB + linux 64 GiB 仅设计、实施
   门禁 PL-01..09 未满足）——注释应更新为「路径已选、实施门禁
   未满足」，但 `boot.loader.systemd-boot.enable=false` 在门禁
   前保持关是正确的，不得因 stub 到手就打开冒充可启动。
2. **版本双轨（P2）**：Debian stub 257.13 与 pin 的 nixpkgs
   （`b0447f79…`）内 systemd 版本关系未核（无 nix 无法求值；
   SBOM §7/§8 已登记 stub 来源，nixpkgs 钉版来源复核仍待 nix
   环境）。UKI stub 与 stage2 systemd 不同版本身不必然冲突
   （stub 只做段加载与变量），但 companion 收集、Loader* 变量、
   addon 规则按 257 手册登记，若日后改走 nixpkgs 自带 stub，
   须整套重核；长期归宿（Nixpkgs 钉版）与当前 Debian 包的
   切换条件应登记决策日志（本线不碰共享看板，登记于 §6）。
3. **cmdline 责任划分（P2）**：UKI `.cmdline`（探针打包脚本、
   ASCII-only、禁 `dtb=`/`root=`/引号走私等验收规则）与 NixOS
   `boot.kernelParams`（当前未设）是同一命令行的两个潜在来源。
   定版须单点：或 flake 生成 cmdline 喂打包脚本，或打包脚本为
   唯一来源且 flake 明示不设 kernelParams。内建串
   `console=ttynull` 删不掉（§2）须写入 cmdline 设计前提。
4. **DT 路径禁令（P2）**：UKI 无 `.dtb` 段（打包脚本拒绝）、
   DT 只经 `EFI_DTB_TABLE_GUID` 配置表——flake 的
   `hardware.deviceTree` TODO 注释须与此对齐（§2），防止日后
   按 NixOS 常规把 dtb 放进 ESP/UKI。
5. SecureBoot/签名整链、ESP 交付介质、EFI 变量与 Mu-Silicium
   变量存储交互：状态不变，探针/存储门禁（stub 评估 §6）。

## 5. 问题清单（本复检新增/更新分级）

- **P1-A stage1 未接入 flake**（§3.1）：构建系统不保证 stage1/stage2
  契约；探针 initrd 与 NixOS initrd 双路径未合并。
- **P1-B 公钥双来源无一致性机制**（§3.2）：空钥 fail-closed 保持，
  但注入流程未定版。
- **P1-C UKI/ESP 未接入 flake**（§4.1）：stub 到手后 flake 仍无
  产出路径；注释口径滞后。
- **P1-D initrd 压缩与 kernelParams 未显式钉死**（§2）：默认值漂移
  = 静默不可启动面（XZ/ttynull 前提）。
- P2-1 注释滞后五处：vermagic、USB 证据等级、U_SERIAL_CONSOLE、
  DWC3_QCOM 构成、boot 路径未决（§2/§4.1）。
- P2-2 `hardware.deviceTree` TODO 形态与 DT 单发布禁令冲突（§2/§4.4）。
- P2-3 黑名单 config（USER_NS/PID_NS/NF_TABLES/VT 关）对 nixpkgs
  默认服务沙箱/防火墙后端的隐含面未登记（§2）。
- P2-4 Debian stub 257.13 与 nixpkgs systemd 版本双轨未登记
  切换条件（§4.2）。
- P2-5 cmdline 双来源责任未划分（§4.3）。
- P2-6 序列号/MAC 持久化单点来源未定（§3.4）。
- P2-7 首检残余不变：`flake.lock` 缺失、P0-C2 stateVersion 与 pin
  版本关系未知、选项名全部记忆未验证、rootfs 占位
  `by-partlabel/linux` 与分区设计（linux 64 GiB）仅标签巧合一致、
  标签/UUID 未定版。

首检关闭确认（文本级）：P0-C1（`system` 双写）已删；P1-1 登录死锁
已 fail-closed；P1-3 gadget 服务已落草案；P1-5 pin+删死 input；
P1-6 stateVersion 注释已改。P1-2（通用内核）与 P1-4（无启动/落盘）
仍为明示占位，性质不变。

## 6. 建议清单（未执行；改构建输入须另行授权/定版批次）

1. 注释回填批次（低风险、纯注释）：§2 表五处 + boot 路径口径 +
   `hardware.deviceTree` 禁令明示 + STAGE1_CHECKLIST H-1 口径。
2. 显式化批次（改 `.nix` 语义，须 nix 主机求值验证）：
   `boot.initrd.compressor` 钉 gzip（或 zstd+理由）、
   `boot.kernelParams` 单点决策、防火墙后端/沙箱降级登记。
3. 接线批次（依赖 KMI 定版 + 存储门禁）：stage1 进 flake
   （initramfs 组装单路径）、公钥单点注入+指纹 manifest、
   UKI 输出（stub 来源二选一并记决策日志）、ESP/rootfs 定版。
4. 有 nix 后第一步清单沿用 `nixos/README.md`，另加：
   空钥断言负向测试（H-3）、`config.boot.kernelPackages` 干跑
   确认通用内核拖入（P1-2 实证）、systemd 版本与 stub 257.13
   对照、防火墙/沙箱渲染检查。

## 7. 红线复述

- 本稿为静态文本复检：未求值、未构建、未上机、未改构建输入、
  未碰共享看板；不能替代 `nix flake check`，不能作为可启动/
  可刷写依据。样本实测 ≠ 本机等同（U1），stub 合成验收 ≠ 启动证据。
- 全套静态回归本线未复现完成（超时中断，§1），引用回归数字须带
  时点与来源线。
- 设备写入、分区、刷写、切槽、重锁等仍需用户逐项单独授权；
  探针门禁（★备份 + 绑定镜像哈希单独授权）不变。
