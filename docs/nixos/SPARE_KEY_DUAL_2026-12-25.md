# 双钥备用公钥方案（2026-12-25）

主机侧材料，未改现 UKI（v3 `bb7795d7…55d` 哈希不变），未碰设备。

## 备用钥对（已生成）

- 私钥：`~/.ssh/muse_onyx_spare`（VM，600，不入仓/镜像/设备/chat）
- 公钥指纹：`SHA256:<redacted>`
- comment：`muse-onyx-spare`，ed25519
- 日常钥指纹：`SHA256:<redacted>`（`muse-<termux-host>`，现真源唯一钥）

⚠️ 故障域警告：备用私钥目前与日常钥同在 VM，VM 丢失则双钥同失，
只防「单钥文件损坏/误删」，不防 VM 丢失。真备用须用户把备用私钥
抄存离线介质（或反过来：日常钥留 VM、备用钥用户离线保管）。
与异地/B 集口令单副本同批待用户抄存。

## 双钥注入设计（下次重组时执行）

1. 真源 `nixos/hosts/onyx-minimal/authorized-keys.txt` 追加备用公钥一行
   （一行一钥，KEY_INJECTION 格式不变，禁 options 前缀）。
2. 三消费者自动跟随：flake 拆行→OpenSSH 列表、stage1
   `/etc/onyx/authorized_keys` 原样复制、探针打包默认读真源
   （STAGE1_KEY_WIRING 已接线）。校验器单钥警告随之消失。
3. 重组 UKI 后哈希必变：重新登记哈希、accept-uki L3 字节复核转绿
   （顺带消除 v3 注释行预期 FAIL），探针第二段授权绑定新哈希，
   不得沿用 v3 授权。
4. 换钥演练（L0 通过后）：只用备用钥登录 stage1 一次再切回，
   证双钥运行时均有效；未演练前备用钥只算静态材料。

## 待用户定版

- 是否启用双钥（启用=下次重组注入；不启用=备用钥仅 VM 存档）。
- 备用私钥离线抄存方式（与两个口令一并）。
