# Probe UKI v5 双钥草案（2026-12-25）

UNVERIFIED 草案，禁刷。主机侧静态组装，未上机。
**不替换 v4 授权绑定**：第二段 UKI 授权仍绑 v4 `c4c84aed…83f1b`；
v5 仅在用户定版启用双钥、且重新登记哈希后才可成为新绑定候选，
不得沿用 v4 授权执行 v5。

## 设计

依据 `docs/nixos/SPARE_KEY_DUAL_2026-12-25.md`。相对 v4 仅两项变更：

1. 双钥注入：草案真源 `authorized-keys-dual-DRAFT.txt`（397 B，
   SHA256 `9e7c19f8…74382`）= 日常钥 `muse-<termux-host>`
   （`SHA256:<redacted>`）+
   备用钥 `muse-onyx-spare`
   （`SHA256:<redacted>`），
   一行一钥、无 options 前缀，byte-equal 注入
   `/etc/onyx/authorized_keys`。
2. marker `onyx-probe-4` → `onyx-probe-5`。

不变项：内核 Image 同件（`53299cab…87e7c9`）、89 件供应商闭包
（staging 复制自 v4）、stub 同件（`2ca0d2b4…dcf94`）、cmdline
与 v4 逐字相同（含 `lsm=bpf` 与 pstore 双 guard）、osrel 同件。

**真源未动**：`nixos/hosts/onyx-minimal/authorized-keys.txt` 仍单钥
（SHA256 `458d1e23…892e` 复算一致），启用双钥待用户定版；
定版后把草案内容落真源、三消费者（flake/stage1/探针打包）自动跟随，
再正式重组登记。备用私钥仍 VM 单副本（600），离线抄存未做，
双钥目前只防单钥文件损坏、不防 VM 丢失（同 SPARE_KEY_DUAL 警告）。

## 产物与哈希登记

目录：`artifacts/probe-image-fragment-r510928-v5-dualkey-draft-UNVERIFIED/`
（专有 .ko/Image/UKI/initrd 本地 only，不入研究包、不分发）。

| 文件 | 大小 B | SHA256 |
|---|---|---|
| authorized-keys-dual-DRAFT.txt | 397 | `9e7c19f859232d4e48ab7016b70621fb28d031dad5857df984d89cf8c8b74382` |
| initrd-probe-v5-dualkey-draft-UNVERIFIED.cpio.gz | 4,580,815 | `6ae66453fde91f6720626cab1a482912288b60f205625c394d03f725c8e4e8ac` |
| onyx-probe-UKI-v5-dualkey-draft-UNVERIFIED.efi | 40,804,352 | `8195d08255078a91894e4b73ab590c0e8fb694961917343dc63fc364ad7e59ab` |

initrd 较 v4 +57 B（双钥文件 +162 B，gzip 后净增）；UKI 总长与 v4
相同（PE 段对齐吸收）。目录 SHA256SUMS 5/5 复算 OK。

## 静态校验（本线实跑）

- assemble-initrd：140 条目口径同 v4；marker 不匹配时校验器
  正确 REJECT（先以旧 marker 试组被拦，更新后通过）。
- assemble-uki：`ASSEMBLED_UNVERIFIED`，21 项检查全 PASS，
  `key_count=2`、双指纹与登记一致、**单钥警告消失**
  （`l1_warnings=[]`）。
- 独立 accept-uki 复核：`ACCEPT_STATIC_ONLY`，17/17 PASS，
  含 `authorized_keys_l3_byte_equal`（对草案真源）。
- v4 未被触碰：UKI 复算 `c4c84aed…83f1b` 与登记/授权绑定一致。

只证打包结构与双钥注入形态，不证启动/加载/dropbear 运行时双钥登录；
换钥演练仍须 L0 通过后真机做。

## 状态与边界

- 启用双钥、备用私钥离线抄存：待用户定版（推荐启用，见下午总结）。
- 探针第一段 FD 已授权待有电脑执行；第二段未授权、绑 v4。
- 探针 NO-GO、全部产物 UNVERIFIED 禁刷不变。
