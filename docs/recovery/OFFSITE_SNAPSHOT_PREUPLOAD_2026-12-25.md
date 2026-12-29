# 异地快照上传前一页确认（2026-12-25，未上传）

## 包内容（本地已生成，未加密）
- 归档：`backups/offsite-2026-12-25/onyx-offsite-2026-12-25-UNENCRYPTED.tar.gz`
  - 112,902,960 B（约 108 MiB），SHA256 `0a0248b45c859bfbd69e699bd1d959e130f670bcf29a76ed0b604940ba9d9822`
  - 哈希清单：同目录 `SHA256SUMS`
- 内含：
  1. ★A 集 `backups/star-2026-12-25/`：boot/init_boot/vendor_boot/dtbo/recovery/vbmeta/vbmeta_system 七件整镜像 + metadata 三件；入包前 `MANIFEST.sha256` 复验 10/10 OK。
  2. 研究包 `onyx-linux-research-2026-12-25.tar.gz`（496 条目，SHA256 `ca201a7d…95b`）。
- 不含：B 集敏感件内容（persist/modemst 等，只在 A 集 metadata 中有哈希登记）、userdata 内容、专有 firmware 本体、密钥/凭据。

## 加密容器方案（密钥留用户，未执行）
- 推荐：上传前用 age 或 gpg 对称加密（强口令由用户自设、自存，不进聊天/VM 文档），产物改名 `…tar.gz.age`；解密后先验 SHA256 再解包。
- 备选：7z AES-256 加密归档（兼容性好，元数据隐藏弱于 age）。
- 未加密归档不得直接上传公有云；本机同卷副本不算异地。

## Google Drive 状态（只读核查，2026-12-25 07:34 Asia/Shanghai）
- 连接：已连接（单账号）。
- 额度：总 15 GiB，已用约 820 MB（Drive 内约 3 KB，其余为其他 Google 服务），可用约 14.2 GiB；本包约 108 MiB，加密后体积近似不变，额度充足。
- 上传将触发分享审批卡（新文件默认可能共享），须用户确认私有放置；不共享给任何人。

## 上传前待用户确认
1. 加密方式与口令保管（age 推荐 / 7z / 其他自有介质）。
2. 目的地：Google Drive 私有文件夹，或自有电脑/移动硬盘（全集推荐后者，Drive 作第二份）。
3. 确认后才上传；上传后回读哈希对账，异地门才算跨越（B 集自存与 userdata 文件级备份仍另行）。
