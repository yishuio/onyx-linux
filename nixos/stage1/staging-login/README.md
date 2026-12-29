# stage1 staging 登录模板（T1）

- 日期：2026-12-24（Asia/Shanghai）；并行线 DS，落地批次 T1。
- 设计真源：
  [STAGING_TEMPLATE_2026-12-24.md](../../../docs/nixos/STAGING_TEMPLATE_2026-12-24.md)
  （线 DL）§2 落位与清单定版、§5 变更控制、§6 落地批次；
  内容定版源
  [STAGING_LOGIN_2026-12-24.md](../../../docs/nixos/STAGING_LOGIN_2026-12-24.md)
  （线 DE）§2 登录段清单。本目录文件与两文不一致时以
  哈希门暴露，不许只改一处「先行」。

## 本目录是什么 / 不是什么

- 是：登录段内容真源（`etc/passwd`、`etc/shells`、
  `etc/group` 三文件）+ `MANIFEST.tsv` 契约（路径/类型/
  模式/大小/SHA256/source，含 `etc`、`etc/onyx` 0755 与
  `root` 0700 三目录行）。`README.md`、`MANIFEST.tsv`、
  `.gitattributes` 不安装进 staging。
- 不是：完整 staging 树。`etc/onyx/authorized_keys`
  （唯一钥源经打包脚本 `--authorized-keys` 注入）、
  `bin/sh`、`/init`、gadget 脚本、dropbear、模块/固件
  均不在模板内（DL §2.3）；不得在此预置钥、shadow、
  host key、私钥或非 root 条目。
- 仓内 checkout 模式不是契约（git 不保存 0644/0755/0700
  区分与空目录）；契约模式只在 MANIFEST，由 materializer
  （DL §3，批次 T2 未实现）在目标 staging 上实现。
  `.gitattributes` 钉 `eol=lf` 只是防 CRLF 纵深，
  完整性依据是 MANIFEST 哈希。

## 改内容流程（DL §5）

1. 改任一模板文件 = 同批改 `MANIFEST.tsv` 哈希/大小 +
   DE §2 定版表 + DL §2.2 表，三处同步。
2. passwd 的 home/shell、shells 内容、目录模式任一变更，
   触发 dropbear 登录前提复核（CH §5），不是纯文本改动；
   非 root 用户引入须整体复核。
3. MANIFEST 新增行须先有设计登记说明来源与模式理由。
4. 禁止放私钥、真实钥、设备标识、主机摘抄的
   passwd/group 片段；三文件为公开定版字节。

## 状态

- T1 已落地：三文件 + MANIFEST + README + .gitattributes。
- 未落地：materializer（T2）、合成端到端（T3）、
  derivation 消费（T4，待 nix）、dropbear 冒烟（T5）。
- 探针 NO-GO、产物 UNVERIFIED 禁刷、空钥 fail-closed
  不变；本模板不产生任何设备动作授权。
