# ONYX 音频 H-PD-2 用户态复核（pd-mapper / adsprpcd，2026-12-25）

主机侧公开依据复核，未碰设备、未下载专有本体、未改看板。前置：[AUDIO_PREP_2026-12-25.md](AUDIO_PREP_2026-12-25.md) §4、[ADSP_CHAIN_2026-12-24.md](ADSP_CHAIN_2026-12-24.md) §3–§5。证据分级：公开源码/手册依据 ≠ onyx 实测；同 SoC/他机实证不迁移。

## 0. 结论

**H-PD-2 仍 BLOCKED，但「用户态件全缺」口径过时，须修正。** 两件本体均有公开开源实现可自建，真正缺的是 onyx 专属数据：servreg 域注册表内容、rfsa/adsp 文件服务根、ACDB 路径映射、stock 启动参数。阻塞由「无件可用」降为「有件、无 onyx 数据、未定版时序」。

## 1. pd-mapper

- 角色（公开依据）：QMI servreg 服务，提供 protection domain ↔ 服务映射；UCSI/altmode/电量、WiFi 固件加载均依赖它。用户态实现读固件目录下 JSON 注册表，已知缺陷：固件目录后挂载时不重读 JSON、与 `CONFIG_EXTRA_FIRMWARE` 不合（LWN 971021，2024-04）。
- 内核内实现已进主线：`CONFIG_QCOM_PD_MAPPER`（`drivers/soc/qcom/qcom_pd_mapper.c`，2024-06 v9 系列），按根节点 compatible 匹配静态 per-platform 域表，remoteproc 驱动经符号依赖自动加载。**对 onyx 不直接可用**：SM8735/tuna 无主线平台数据（伊蕾娜 2026-12-25 复核），且候选内核是 ACK 6.6 + vendor 模块形态，stock IKCONFIG 中传输层全走 vendor（ADSP_CHAIN §1 注）；回移植 + 自写域表等于把注册表缺口换个位置，未消解。
- 因此 L2 路线仍是用户态 pd-mapper（linux-msm 开源实现）+ onyx JSON 注册表。注册表来源未定：stock vendor/dsp 固件目录内 servreg JSON 是首选候选（只记清单与哈希，不转录专有内容），尚未离线清单化——这是 H-PD-2 第一残余。

## 2. adsprpcd

- 本体已开源：Qualcomm `fastrpc` 仓（原 quic/fastrpc）含 `adsprpcd/cdsprpcd/sdsprpcd/gdsprpcd` 与 `lib*_default_listener.so`；Debian `fastrpc-support` 已打包，手册 `dsprpcd(8)` 明示用法：`adsprpcd audiopd adsp`、`adsprpcd sensorspd`、无参为 rootpd；前台运行、systemd 托管、经 `/dev/fastrpc-*` 与 DSP 通信，做反向 RPC（文件操作、动态加载、内存分配）。
- **口径修正**：charger_pd 不是 adsprpcd 实例——它是 ADSP 固件内 PDR 服务，消费方是 pmic_glink/UCSI（ADSP_CHAIN §3）；adsprpcd 只覆盖 audiopd/sensorspd/rootpd。三 PD 共存问题应拆为「PDR 服务 UP 时序」与「FastRPC listener 进程」两层，不得再按「adsprpcd ×3」计账。
- 备选实现 hexagonrpc（linux-msm，GPL-3+）：`hexagonrpcd -f DEVICE [-s] [-R DIR]`，默认服务根 `/usr/share/qcom/`，手册给出 Android 路径映射表（acdb→`/vendor/etc/acdbdata`、dsp→`/vendor/dsp`、sensors/registry→persist 等）——可作文件服务根布局的公开模板，onyx 实际路径仍须 stock 清单核对，persist 注册表只读 overlay 纪律不变。
- nixpkgs：`fastrpc: init at 1.0.10` PR 2026-11-29 提出（aarch64-linux、systemd units、udev/sysusers），是否已合并、是否在项目 pin `b0447f79…` 内未核——L2 前核 pin，缺则自写 derivation（源码公开，无专有依赖）。
- 必要性边界（他机依据）：SM8750 音频 daemon 讨论称 audiopd attach 主要为压缩音频播放的动态加载/内存需求；基础 PCM 是否可免 audiopd 未在 onyx 证，标推断，不得据此删 L2 清单项。

## 3. 残余清单（H-PD-2 销账项更新）

1. onyx servreg JSON 注册表：stock 清单定位 + 哈希（只记清单），或域表等价证据。
2. rfsa/adsp 与 ACDB 文件服务根：stock 路径清单 vs hexagonrpc 映射表逐项对账。
3. stock init/rc 中 pd-mapper/adsprpcd 实际启动参数与顺序（文本证据，离线可采）。
4. DT 侧 fastrpc 节点 reserved-memory 绑定核对（他机有缺绑定致 FastRPC 全失效先例，onyx 未核）。
5. 加载顺序与每级判据定版（remoteproc → pd-mapper → PDR UP → adsprpcd audiopd → q6_pdr），含 R-044 共享单点处置；三 PD 独立启停在进程层成立、ADSP 层不成立，实验重启纪律不变。

## 4. 边界

- 本复核只更新公开依据与缺口定性，不构成拉起 ADSP/PD 的授权；音频 L2 OUT、探针 NO-GO、UNVERIFIED 禁刷不变。
- 开源件可自建 ≠ 与 onyx 固件版本匹配；FastRPC ABI/监听库版本对齐须 L2 实测。
- 来源：LWN https://lwn.net/Articles/971021/ ；LKML pd-mapper v9 https://lkml.indiana.edu/2406.2/09265.html ；Debian dsprpcd(8) https://manpages.debian.org/testing/fastrpc-support/dsprpcd.8 ；hexagonrpcd 手册 https://manpages.ubuntu.com/manpages/tenacious/man1/hexagonrpcd.1.txt ；nixpkgs fastrpc PR 记录 https://nixlore.dev/lore/nixpkgs/20261212045201.qKD6ytBr-OzjEGERONOfOh9dFwfS5NHTKaeQMkg7I1M@z/T/
