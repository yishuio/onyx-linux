# UKI v4 静态复核复跑 — 2026-12-25

UNVERIFIED，禁刷。主机侧只读复跑，未碰设备、未重组产物。
依据登记：`docs/kernel/PROBE_UKI_V4_LSM_2026-12-25.md`。

## 复算一致

目录 `artifacts/probe-image-fragment-r510928-v4-lsm-UNVERIFIED/`，
`sha256sum -c SHA256SUMS` **6/6 OK**：

| 文件 | 大小 B | SHA256 |
|---|---|---|
| Image-fragment-r510928-UNVERIFIED | 36,125,184 | `53299cab…87e7c9` |
| initrd-probe-v4-lsm-UNVERIFIED.cpio.gz | 4,580,758 | `4c6dd6b6…f548` |
| onyx-probe-UKI-v4-lsm-UNVERIFIED.efi | 40,804,352 | `c4c84aed…83f1b` |
| l0-module-check.json / accept-uki.json / README | — | 与 SHA256SUMS 一致 |

公钥真源 `nixos/hosts/onyx-minimal/authorized-keys.txt` 复算
`458d1e23…892e`，与登记一致（仍单钥，备用钥未启用）。

## accept-uki 复跑

`scripts/package-probe-image.py accept-uki <v4 UKI> --authorized-keys
nixos/hosts/onyx-minimal/authorized-keys.txt`，rc=0，verdict
**ACCEPT_STATIC_ONLY**，17 项检查全 PASS，与既有 `accept-uki.json`
逐项一致（唯一差异为本次传入的相对路径字符串，非产物差异）：
machine AA64、EFI application、无签名证书表、无禁用节、
`.linux/.osrel/.cmdline/.initrd` 各单例且顺序规范、节范围合理、
`.linux` 为 ARM64 EFI Image、cmdline 自包含、initrd gzip 140 条目
含可执行 init、authorized_keys L3 byte-equal、登录前置齐备。

- cmdline（96 B）：`console=tty0 printk.time=1 loglevel=7
  efi_pstore.pstore_disable=1 pstore.backend=ramoops lsm=bpf`，
  与 LSM/pstore 定版一致。
- 节哈希：`.linux` `53299cab…87e7c9`、`.initrd` `4c6dd6b6…f548`
  与独立文件逐字一致；`.osrel` 51 B、`.cmdline` 96 B。
- initrd 解压 14,772,224 B，marker `onyx-probe-4` 恰 1 处、
  `onyx-probe-3` 0 处。
- `l0-module-check.json`：PASS_STATIC_ONLY，闭包 89 件 /
  9,534,904 B，protected 表 506 / unprotected 8,858。

## 边界

只证打包形态与登记自洽，不证 ABL 加载、UEFI 执行、内核启动、
模块运行时加载/CFI、gadget/SSH。v3（`bb7795d7…ab55d`）保留、
v5 双钥草案（`8195d082…59ab`）未替换 v4；第二段授权仍须绑定
v4 哈希 `c4c84aed…83f1b` 且尚未授权。探针 NO-GO、全部产物
UNVERIFIED 禁刷不变。
