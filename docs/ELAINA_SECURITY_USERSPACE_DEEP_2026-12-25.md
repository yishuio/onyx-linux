# 伊蕾娜补线结论落盘：安全用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。本文与既有 LSM/SiPolicy 定版、签名三选一、Secure Boot/TPM 深查互补，不覆盖原件，不构成 MAC 策略启用或真机操作授权。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）安全用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。本地口径优先（见本地对照）。

## 1. 结论先行

- 【推断（转达）】MAC 路线：AppArmor / Landlock 优先，SELinux 远期。理由是策略编写与维护成本：AppArmor 按路径、Landlock 非特权自沙箱，上手与审计成本低；SELinux 全策略在单人维护的 NixOS 移动系统上成本过高，留作远期。
- 【已验证（转达）】NixOS 的 MAC 非开箱即用：AppArmor/SELinux 模块存在但默认不带覆盖全系统的现成策略，启用后要自己写/调策略，服务沙箱（systemd 沙箱选项）也须逐服务显式开启。
- 【已验证（转达）】沙箱默认关、覆盖低：多数服务默认无沙箱或弱沙箱，覆盖面靠逐个服务补，整体防护不能假设「装了就全覆盖」。
- 【推断（转达）】用户态 MAC/沙箱补不了启动链、LUKS 与 root：启动完整性靠 AVB/签名链，磁盘加密靠 LUKS+密钥管理，root 被攻陷后 MAC 只能限损不能兜底；三层不能互相替代。
- 本地对照：LSM 已定版 A 显式 bpf-only（探针 UKI v4 cmdline `lsm=bpf`、stage2 `security.lsm = [ "bpf" ]`，绑定不变）；SiPolicy 探针期 A 介质纪律定版（B 补丁留 FD 下次重建）；模块签名 (a) 保留 protected 表定版，L1/L2 前再议清表/重签。转达的 AppArmor/Landlock 优先与本地 bpf-only 定版是不同阶段口径：探针期不引入新 LSM，MAC 选型留 L1/L2 后评审，不改 UKI v4 绑定。

## 2. MAC 选型

- 【推断（转达）】AppArmor：按路径的 profile，桌面/服务生态有现成 profile 可借，调试成本低；缺点是路径别名与 Nix store 路径形态需适配。
- 【推断（转达）】Landlock：非特权进程自限文件系统/网络访问，适合给单个应用加沙箱，不依赖系统级策略分发；覆盖面限于主动接入的应用。
- 【推断（转达）】SELinux 远期：标签体系最完整但策略工程量最大，无现成 NixOS 移动端全策略，单人维护不现实，列远期不立项。
- 本地对照：本地 lockdown 未设、LSM bpf-only；AppArmor/Landlock 均未启用未立项，转达排序只登记，启用须另行评审+策略来源核实。

## 3. NixOS 现状与沙箱覆盖

- 【已验证（转达）】NixOS MAC 模块非开箱：开模块≠有策略，默认策略覆盖有限，enforce 前须 complain 模式跑通再收紧。
- 【已验证（转达）】systemd 服务沙箱默认关/弱：ProtectSystem、PrivateTmp、NoNewPrivileges 等逐服务显式开，存量服务覆盖低，补齐是逐个服务的工程。
- 本地对照：本地 NixOS minimal 尚在求值级未上机，服务沙箱配置未实施；battery-guard 服务草案物化未接线、双重防误武装，与「沙箱逐服务补」同向，只登记不实施。

## 4. 补不了的三层

- 【推断（转达）】启动链：MAC 在内核起来之后才生效，补不了 ABL/AVB/UEFI 阶段的完整性；orange 状态不恢复 green。
- 【推断（转达）】LUKS：磁盘加密与密钥托管是独立层，MAC 不提供静态数据保护；无 TPM 时口令/恢复密钥是锚，禁伪密封（与 TPM 深查同向）。
- 【推断（转达）】root：root 被攻陷后 MAC 限损有限，真正的防线是最小权限、服务沙箱与不给日常账户 sudo 全权。
- 本地对照：签名 (a) 与 Secure Boot PK/db、TPM/PCR 是三套不同机制不混同；LUKS 未立项、ESP 文件权威；R-001 已解锁、绝不为 green 重锁。转达分层与本地定版同向。

## 5. 对 onyx 的含义

- 安全用户态非当前瓶颈；探针/L0 期维持 LSM bpf-only+SiPolicy A+签名 (a) 定版，MAC（AppArmor/Landlock 优先、SELinux 远期）与服务沙箱覆盖留 L1/L2 后逐项评审。
- 不改变分级与门禁：三门不变，探针 NO-GO，UNVERIFIED 禁刷；本文不授权启用任何 MAC 策略或真机操作。
