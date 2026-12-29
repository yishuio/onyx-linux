# 伊蕾娜补线结论落盘：容器用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）容器用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。

## 1. 结论先行

- 【推断（转达）】分工：Podman 面向 OCI 应用容器、systemd-nspawn 面向轻量系统容器/测试根、Waydroid 面向 Android 应用兼容，三者不互相替代，按用途分工而非三选一。
- 【推断（转达）】瓶颈不在用户态工具成熟度，而在内核条件：USER_NS（无特权容器/用户映射）、cgroups（资源隔离与 systemd 委托）、binder（Waydroid 的 Android IPC）三项决定可用形态。
- 【推断（转达）】容器隔离补不了启动链缺口：ESP 文件权威、无 Secure Boot 的现状不因容器存在而改变，容器内隔离不构成可信启动或密钥保护。
- 【推断（转达）】Waydroid 硬依赖 Wayland 会话（图形合成与输入经 Wayland 协议），且需 binder/ashmem 内核支持，排在图形栈通路之后、属后段事项。
- 本地对照：本地内核为 6.6.77 Android GKI 候选路线，实机 config 摘录 USER_NS/PID_NS 未启用且列入 fragment 黑名单（改布局/内联辅助、破 vendor 模块 KMI CRC，明确不补），无特权容器/bubblewrap/Flatpak 不可用为已登记代价；binder/ashmem 仅 defconfig `ANDROID_BINDER_IPC=y`/`ASHMEM=y` 源码依据、运行时未验。Waydroid 未立项，与转达「后段」同向。

## 2. Podman / nspawn 分工

- 【推断（转达）】Podman 无守护进程、rootless 依赖 USER_NS 与 cgroup 委托；无 USER_NS 时只能 rootful 运行，隔离强度与便利性同步降级。nspawn 与 systemd 集成深（cgroup、日志、服务管理），适合跑第二套用户态做测试，但同样受 namespace 条件约束。
- 本地对照：本地 fragment 只补 DEVTMPFS/FHANDLE 等 systemd 硬性项，USER_NS/PID_NS/NF_TABLES/VT 明确不补（KMI CRC 已闭合口径不回退）；容器形态若将来评估，默认按 rootful/受限隔离登记，不得假设 rootless 可用。NixOS minimal 求值级、toplevel 未构建，容器包未实际入镜像验证。

## 3. 内核条件（USER_NS / cgroups / binder）

- 【推断（转达）】USER_NS 决定 rootless 与用户映射；cgroups v2 决定资源限额与 systemd 委托边界；binder 决定 Waydroid 能否跑 Android 系统服务。三项缺一，对应形态即降级或不可用，用户态选型绕不过。
- 本地对照：USER_NS/PID_NS 本地已证未启用且黑名单不补（样本/实机摘录口径）；cgroups 为 systemd 硬性要求、本地状态以 fragment 与求值登记为准，运行时未验；binder 仅 defconfig 源码依据，设备节点与 Waydroid 兼容性未验，不得称已支持。签名 (a) 保留 protected 表定版，容器不改变模块签名面。

## 4. 隔离边界与 ESP/SB

- 【推断（转达）】容器隔离的是进程与文件系统视图，补不了 ESP 上 UKI/启动文件无 Secure Boot 校验的缺口，也不能替代 LUKS/密钥保护；把敏感服务放进容器不等于启动链可信。
- 本地对照：本地定版 ESP 文件权威、SiPolicy 探针期 A、Mu 无 SB 登记不变；LUKS 未立项。容器只登记为用户态组织手段，不作安全边界承诺，不改 UKI v4 绑定与探针判读。

## 5. Waydroid 与顺序

- 【推断（转达）】Waydroid 需 Wayland 会话 + binder/ashmem + 图形加速通路，任一未通即不可用；排在 L1 显示/触控与图形用户态之后，不进首版里程碑。
- 本地对照：Waydroid 未立项；本地图形口径 Mesa A825 overlay 草案未接线、M0 未定版，GPU 硬件渲染 L0 OUT；应用生态深查已登记 Waydroid 内核条件查不到、中文高风险。顺序维持：探针/L0 → L1 显示触控与图形 → 再评估容器/Waydroid。来源（转达，未本地复核原文）：Podman/systemd-nspawn/Waydroid 公开文档。
