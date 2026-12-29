# stage1/探针脚本改读 authorized-keys.txt 单源接线（2026-12-25）

主机侧，未碰设备，**未重组 UKI**（避免哈希漂移，见 §3）。

## 1. 改动

- 唯一真源（上一线已落地）：`nixos/hosts/onyx-minimal/authorized-keys.txt`
  235 B，SHA256 `458d1e23…92e`，1 把 ed25519 钥
  `SHA256:<redacted>`；
  `authorized-keys.nix` 为转发层（flake 侧已接）。
- 本线：`scripts/package-probe-image.py` 三入口
  （assemble-initrd / assemble-uki / accept-uki）省略
  `--authorized-keys` 时默认解析到仓内真源 txt（相对脚本路径，
  symlink 拒绝）；显式路径仍优先（合成测试/换钥 staging），
  manifest 记录实际 source。真源缺失时保持原 fail-closed 拒绝，
  无 no-key 出口。改前快照 `backups/stage1-keywire-2026-12-25/`，
  脚本新 SHA256 `aa5c5b69…077`。
- 自测 MV 负例同步新语义：无 flag 不再「拒绝」而是读真源；
  staging 手工预置 authorized_keys 仍拒绝（第二来源）。

stage1 init 脚本本身不读真源：它运行时只查 initrd 内
`/etc/onyx/authorized_keys` 非空且 `ssh-`/`sk-` 前缀
（`onyx-stage1-init.sh:210`），注入由打包脚本字节级完成，
与 KEY_INJECTION §3 派生路径一致，无需改 init。

## 2. 合成测试（实测）

- `check-authorized-keys.py` 对真源：PASS，1 钥；警告单钥
  （BD §2 建议双钥，是否加备用钥待用户定）。
- `package-probe-image.py --self-test`：**79/79 PASS**，含新例
  `cli-assemble-initrd-no-flags-canonical-txt`（无 flag 组装，
  manifest source 指向真源 txt，L3 字节复核过）。
- 真源去注释行后与 `~/.ssh/muse_onyx_termux.pub` 逐字节相等
  （SHA256 `7f5fbfbf…c8`）：同一把钥。

## 3. 现有 v3 UKI 与真源的字节漂移（预期，未重组）

v3 UKI（`bb7795d7…55d`，本线前后哈希不变）内
authorized_keys 是纯钥行（98 B，`7f5fbfbf…c8`），真源含
2 行注释（235 B，`458d1e23…92e`）。故现在无 flag 跑
`accept-uki` 对 v3：其余项 PASS，仅
`authorized_keys_l3_byte_equal` FAIL（字节差=注释行，钥本身
相同，dropbear/OpenSSH 均忽略注释行）。

处置：**本线不重组 UKI**，v3 绑定哈希与探针授权包不变；
下次因其他原因重组 initrd/UKI 时默认即注入真源全文，
届时 L3 转绿、哈希按新产物重新登记。探针若按 v3 授权，
验收须显式 `--authorized-keys ~/.ssh/muse_onyx_termux.pub`
或接受此项已知 FAIL 说明，不得误读为钥不符。

## 4. 边界

只证主机侧接线与合成组装；dropbear 实际读路径、登录成功、
运行时均未证。探针 NO-GO、UNVERIFIED 禁刷不变。
