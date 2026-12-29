# Probe UKI v4 (LSM 定版重组) — 2026-12-25

UNVERIFIED，禁刷。主机侧静态重组，未上机。

## 依据

- 用户 2026-12-25 定版：LSM 选 A 显式 bpf-only、SiPolicy 探针期选 A 介质纪律、pstore 双 guard（材料：`docs/nixos/LSM_ABC_DECISION_2026-12-25.md`、`docs/boot-chain/SIPOLICY_PSTORE_DECISION_2026-12-25.md`）。
- 签名 (a) 保留 protected 表已于 2026-12-25 定版。
- 公钥单源接线（`docs/nixos/STAGE1_KEY_WIRING_2026-12-25.md`）：默认注入真源 `nixos/hosts/onyx-minimal/authorized-keys.txt` 全文，消除 v3 的 L3 注释行字节差异。

## 相对 v3 的变更（仅三项）

1. cmdline 追加 `lsm=bpf`：`console=tty0 printk.time=1 loglevel=7 efi_pstore.pstore_disable=1 pstore.backend=ramoops lsm=bpf`（96 B，ASCII；pstore 双 token v3 已含，定版不改）。
2. `/etc/onyx/authorized_keys` 改为真源 txt 全文 byte-equal 注入（含 2 行注释；钥本身与 v3 同一把，指纹 `SHA256:<redacted>`，单钥警告保留，备用钥未启用）。
3. marker `onyx-probe-3` → `onyx-probe-4`。

不变项：内核 Image 同件（`53299cab…87e7c9`）、89 件供应商闭包 .ko 与 v3 逐件哈希一致（diff 零差异）、staging 其余内容、stub 同件（`2ca0d2b4…dcf94`）、osrel 同件。

## 产物与哈希登记

目录：`artifacts/probe-image-fragment-r510928-v4-lsm-UNVERIFIED/`（专有 .ko/Image/UKI/initrd 本地 only，不入研究包、不分发）。

| 文件 | 大小 B | SHA256 |
|---|---|---|
| Image-fragment-r510928-UNVERIFIED | 36,125,184 | `53299cab251e9827184a0fc480e9f3b3b8842c10e43d967098f6cefc7387e7c9` |
| initrd-probe-v4-lsm-UNVERIFIED.cpio.gz | 4,580,758 | `4c6dd6b634a0fb16989fe9b971004e61c34e67b03c91d30fcb9a3da5ccc9f548` |
| onyx-probe-UKI-v4-lsm-UNVERIFIED.efi | 40,804,352 | `c4c84aedbc79f8d76666b8252cbbdf80c228750195904330ebc563a026783f1b` |
| accept-uki.json | 4,813 | 见目录 SHA256SUMS（6/6 复算 OK） |

公钥真源 SHA256：`458d1e23148c328e6e37c4d161abb2b32ecbb0d8f52e7099df1875c7c216892e`。

## 静态验收

`scripts/package-probe-image.py` 三入口默认读真源：assemble-initrd（140 条目）→ assemble-uki → accept-uki，verdict **ACCEPT_STATIC_ONLY**，17 项检查全 PASS，含 `authorized_keys_l3_byte_equal`（v3 对真源的预期 FAIL 已转绿）、`cmdline_self_contained`。只证打包结构，不证启动/加载/运行时。

## 状态与边界

- 旧 v3 保留未动（UKI `bb7795d7…ab55d` 复算一致）；第二段 UKI 授权须绑定 v4 新哈希 `c4c84aed…83f1b`，v3 哈希授权不再适用。
- 探针第一段 FD 已授权待有电脑执行（载荷哈希不变，不受本次重组影响）；第二段未授权。
- 探针 NO-GO（未执行前）、全部产物 UNVERIFIED 禁刷不变；CFI/运行时可加载、vendor 模块对 SELinux hook 缺席反应仍未知。
