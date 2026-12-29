# 路线图 S 阶段复核（2026-12-25）

- 性质：主机侧只读复核，只报不改。未碰设备、未改
  [ROADMAP.md](../ROADMAP.md)（552 行，SHA256
  `0ea3d8bd…cbe3`，append-only 追加至 §18 V12、
  2026-12-24 约 12:25 CST）。
- 结论：**S 编号、依赖与关键路径仍成立，无须改线**；
  但 ROADMAP 当前口径已整体滞后约一天——§18 仍记
  KMI 候选未出、★整镜像缺、探针未授权、flake 未求值，
  均已被 2026-12-25 现行口径取代（见
  [PROJECT_STATUS.md](../../PROJECT_STATUS.md) 尾节与
  [SUMMARY_1330_2026-12-25.md](../SUMMARY_1330_2026-12-25.md)）。
  引用阶段位置时不得单独引用 §9–§18，须以本复核+
  看板现行口径为准；建议下批记账时给 ROADMAP
  append-only 补一节现行口径（历史正文不回改）。

## S0–S8 现行位置（对照 §3 退出判据）

| 阶段 | 现行位置 | 与退出判据的距离 |
|---|---|---|
| S0 主机基线与构建放行 | **DONE** | D1 已放行并实际构建；基线 ACK r15 `4a507830d890…` |
| S1 FD 构建+静态验收 | **DONE（静态级，M1 达成）** | FD 3,145,728 B `c3c51e90…e3f`、img 3,645,440 B `64ae5dd9…31178`，accept 14/14 `ACCEPT_STATIC_ONLY`（FD 复跑复核）；只证打包形态，ABL/SEC/HOB/GOP/返回全未验 |
| S2 KMI+候选内核 | **CRC 层闭合，运行时未验** | 官方 clang r510928 下 stock/fragment 均 3905/3905、kmi-check 6344/6344，fragment layout-neutral；protected 506/unprotected 8,858 两表入档，签名 (a) 保留表已定版、L0 89 件交集双向 0。残余：运行时拒载/CFI、30 模块降级清单、rfkill/libarc4 本体、(b)/(c) 留 L1/L2 前（KMI 残余复核）；不得称签名门全关闭 |
| S3 备份门禁+RAM 探针 | **门禁大部齐、探针未执行（M2 未达成）** | ★A 集 7/7 整镜像+异地 Drive 加密快照、B 集加密上云完成；残余仅 userdata 核心集（等 WiFi/USB）、口令/备用私钥单副本、双槽仅 `_a`、GPT 快照缺。探针第一段 FD 已授权单次（接受 userdata 残余）待有电脑执行；第二段 UKI v4（40,804,352 B `c4c84aed…83f1b`，accept 17/17）未授权、须绑哈希+`panic=` 秒数，v5 双钥草案不得沿用 v4 授权。恢复骨干仍未成立（通道零验证、实刷零次） |
| S4 hand-off+DT/FDT | **设计/静态闭合，运行时待探针** | DT 单发布、chosen 净化、OnyxDtPublishDxe 静态闭合；x0/FDT 同一性、RamManager 保留、运行时 FDT 须含 dtbo 合并、GOP 可见性仍只能由探针证伪（R-034 残余） |
| S5 内核+USB/SSH 最小系统 | **主机侧物料齐、未上机（M3 未达成）** | fragment Image+UKI v4 组装、L0 闭包 89 件/9,534,904 B 复算一致（CRC/protected 双向 0）、initrd 含真实公钥（仍单钥）、`lsm=bpf`+pstore 双 guard 已入 cmdline；符号闭包≠DT 供应商闭包，模块加载/绑定/gadget/SSH 全未验。L1/L2（WiFi/显示触控/蓝牙/音频/传感器/GPU/相机/基带/NFC）仅闭包与复核层，L0 通过前不进 |
| S6 NixOS 定版 | **求值通、未构建** | pin `b0447f79…`，断言 1534/失败 0，kernelParams 含 `lsm=bpf` 与 UKI v4 对齐（求值复跑复核）；toplevel drvPath 被 xattr 写失败挡住，全构建等 aarch64 builder（推荐 nixbuild.net 首验，注册须用户本人）；Mesa 825 overlay/battery-guard/双钥均为未接线草案，M0 未定版 |
| S7 存储+双系统 | **设计定版，未实施（M4 未达成）** | ESP 1 GiB + linux 64 GiB 仍设计取值；PL-01..09 无一整体满足（PL 复核），GPT 快照缺、super 尾部禁用、OTA 无真实样本、FBE 未实测；探针第一段授权不覆盖 GPT，实施须逐项单独授权 |
| S8 桌面 G1–G6 | **设计级（M5 未达成）** | G1→G2→G3 串行、G6 默认禁用不变；面板选供机制已明（ABL cmdline 决定，L1 参数待定版）、触控选固件阻塞降为 GPIO27 电平一采、GPU kgsl 闭包 88 件复算一致；Linux 桌面验证仍为零 |

## 里程碑与关键路径

- M1（静态 FD）达成；M2–M5 均未达成，静态/合成
  PASS 不得冒充。工时估算不因主机侧并行下调，
  实际校准仍待 M2（首个上机里程碑）后回写。
- 关键路径不变：`S1 → S3 → S4 → S5 → S7 → S8(G1→G2→G3)`，
  次关键 `S2 → S5`（S2 CRC 层已闭合，残余为运行时）。
  当前瓶颈已从主机侧物料转到真机三步，顺序不跳步：
  ①有电脑执行探针第一段 FD（已授权）→ ②WiFi/USB
  采 userdata 核心集 → ③探针第二段 UKI v4 绑哈希授权。
- 决策点 D1/D2/D5/D6/D7 已决策执行；D3 大部完成
  （残余 userdata+口令抄存）；D4 第一段已授权、第二段
  待授权；D9 签名 (a) 已定版、(b)/(c) 留 L1/L2 前；
  D10 builder、D11 存储实施、D12 OTA、D13 桌面、
  D14 快充边界仍待各自时机逐项拍板，不得默认。

## 漂移观察（只报不改）

- ROADMAP §10–§18 的时点计数（回归 80/0/9、研究包
  292–329 条目、风险「至少 72 条」）均为 2026-12-24
  时点口径，现行回归 109/0/17、研究包 576 条目、
  风险唯一编号 22 个；引用须带时点。
- §18「②★备份+异地为当前唯一需拍板项」已被取代：
  现待拍板为真机三步执行条件、口令抄存/双钥、
  builder、Mesa M0、CI 公开边界、上游 U2 等
  （见 13 点半小结附推荐）。
- 三门不变：①KMI CRC 闭合+签名 (a) 定版残余运行时；
  ②★残余 userdata 核心集；③探针第一段已授权待主机、
  第二段未授权绑 v4。NO-GO，UNVERIFIED 禁刷。
