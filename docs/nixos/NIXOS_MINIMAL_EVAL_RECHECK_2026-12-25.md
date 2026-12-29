# NixOS minimal 求值复跑复核（2026-12-25）

- 性质：主机侧只读求值，未碰设备、未构建、未改配置。
  UNVERIFIED 禁刷、探针 NO-GO 不变。
- 工具：便携 Nix 2.36.1，`tools/nix-kv/run-nix-tmpfs.sh`
  （tmpfs 会话 store），`--no-write-lock-file`，flake
  `./nixos#nixosConfigurations.onyx-minimal`，pin nixpkgs
  `b0447f79…` 不变。

## 复跑结果（与登记一致）

| 项 | 本次实测 | 登记 |
|---|---|---|
| 断言总数 / 失败 | 1534 / **0** | 1534 / 0（stage2 lsm 复验） |
| 合并 kernelParams | `console=tty0 printk.time=1 root=fstab loglevel=7 lsm=bpf` | 同左 |
| security.lsm | `["bpf"]` | 同左 |
| 警告 | 2 | 2（既有 UNVERIFIED） |
| hostPlatform / stateVersion | `aarch64-linux` / `25.11` | — |
| onyx-hardware.nix SHA256 | `74e99c6b…` | `74e99c6b…07c` |
| authorized-keys.txt SHA256 | `458d1e23…`（仍单钥） | `458d1e23…892e` |

stage2 lsm=bpf 落地后配置层口径稳定，UKI v4 cmdline
对齐关系未漂移；双钥 v5 草案未接线、真源未动，与本
复跑一致。

## 残余 / 边界

- toplevel drvPath 仍未取得：求值在 `options.json` /
  `lazy-options.json` derivation 处 `write … Operation
  not permitted`（workspace xattr 写失败同族，tmpfs
  store 未绕开 flake 源码侧写入）。断言/kernelParams
  求值不受影响。
- 只证配置合并与断言门；不证构建（等 aarch64
  builder）、不证启动/模块加载/vendor 反应。root=fstab
  等与探针打包口径对齐仍是既有余项。
- 本文档待下批批量记账入研究包。
