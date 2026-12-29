# 伊蕾娜补线结论落盘：远程访问用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）远程访问用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。

## 1. 结论先行

- 【推断（转达）】远程接入顺序：本地 console → USB gadget → 受限 LAN → WireGuard/Tailscale 二选一；不开放公网入站，SSH 不直接暴露公网。
- 【已验证（转达）】CGNAT 环境下公网入站不可达，不能假设端口转发/公网 IP 可用；远程通道须走出站建立的 overlay/隧道。
- 【推断（转达）】无 TPM/Secure Boot 时 LUKS 为根：磁盘加密的信任锚只能是口令/恢复密钥，私钥不进 Nix store、不进 ESP（store 世界可读、ESP 为 FAT 明文）。
- 本地对照：本地 SSH 只走 tailnet、只认密钥、不暴露公网的既有通道口径与转达顺序一致；探针强标记为 USB gadget 枚举+SSH 登录，console 显示不作判据。suspend 默认禁用不变，远程唤醒不立项；LUKS 未立项，本文不构成启用 LUKS/开放入站授权。

## 2. 接入顺序与 CGNAT

- 【推断（转达）】console 为最后兜底但依赖显示/输入通路；USB gadget 不依赖网络栈与射频，是早期 bring-up 最稳的远程面；受限 LAN 只在可信网段、限源地址；overlay（WG/Tailscale 二选一）解决 CGNAT 与漫游，不双开避免路由冲突。
- 【已验证（转达）】CGNAT 入站不可达：运营商级 NAT 后无公网监听面，DDNS/端口转发不成立；只能出站拨号到中继/对端。
- 本地对照：用户网络有 DNS 污染/IP 封锁/DPI，通道必须走用户现有 VPN/代理路线、不占安卓唯一 VPN 位——本地约束严于转达通用顺序，overlay 选型须服从该约束，不得直连。手机 Termux 通道已实证，NixOS 侧通道未建。

## 3. LUKS 与密钥存放

- 【推断（转达）】无 TPM/SB 时 LUKS 口令即根信任：无 PCR sealing、无签名启动链兜底，口令强度与恢复密钥保管决定安全性；私钥/密钥文件不进 store（构建产物世界可读且进缓存）与 ESP（明文 FAT、双系统可读）。
- 本地对照：本地 LUKS 未立项、分区仅设计（ESP 1 GiB+linux 64 GiB，PL-01..09 无一满足）；口令 VM 单副本残余（异地/B 集）未解，先抄存再谈新密钥面。ESP 文件权威口径不变，密钥不进 ESP 与之同向。

## 4. onyx 迁移与验收

- 【推断（转达）】顺序：USB gadget SSH 只读 → 受限 LAN 限源 → overlay 二选一出站 → LUKS 口令+恢复密钥演练（若立项）→ 断网/CGNAT/重启后通道自愈验收。
- 本地对照：L0 冻结含 USB gadget+SSH、OUT 含 WiFi/蓝牙/suspend，远程面验收不得以 LAN/overlay 通代替 gadget 强标记；suspend 禁用下远程唤醒不验收。来源（转达，未本地复核原文）：WireGuard/Tailscale、OpenSSH、LUKS/cryptsetup 公开文档。
