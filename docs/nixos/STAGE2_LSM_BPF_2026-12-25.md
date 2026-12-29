# stage2 lsm=bpf 落地 + 求值复验（2026-12-25）

- 性质：主机侧。未碰设备，UNVERIFIED 禁刷、探针 NO-GO 不变。
- 依据：用户 2026-12-25 11:59 定版 LSM A 显式 bpf-only
  （[LSM_ABC_DECISION_2026-12-25.md](LSM_ABC_DECISION_2026-12-25.md)、
  DECISION_LOG 定版节）；探针 UKI v4 已同步 `lsm=bpf`。

## 改动

- `nixos/modules/onyx-hardware.nix`：模块参数加 `lib`，新增
  `security.lsm = lib.mkForce [ "bpf" ];` 及定版注释。
  SHA256 `879beed8…9cc` → `74e99c6b…07c`。
- 改前快照：`backups/stage2-lsm-2026-12-25/onyx-hardware.nix`
  （与改前逐字节一致，哈希复算同上）。
- 未改：kernelParams 列表本体、公钥真源、UKI v4 产物哈希。

## 求值复验（便携 Nix 2.36.1，tmpfs 会话 store）

| 项 | 结果 |
|---|---|
| 合并 kernelParams | `console=tty0 printk.time=1 root=fstab loglevel=7 lsm=bpf`（原 `lsm=landlock,yama,bpf`） |
| security.lsm | `["bpf"]` |
| 断言总数 / 失败 | 1534 / **0**（与改前一致） |
| 警告 | 2（既有 UNVERIFIED，不变） |
| 静态回归 | 105 pass / 0 fail / 17 skip，相对链接 2260/0 |

stage2 合并 cmdline 的 lsm token 现与探针 UKI v4 一致，
两套形态并存问题在配置层关闭。

## 边界 / 未知

- toplevel drvPath 本次求值被 workspace store xattr 写失败
  （`write … Operation not permitted`，与既有 MD xattr 阻塞同族）
  挡住，未取得；断言/kernelParams 求值不受影响。全构建仍等
  aarch64 builder，不在本线范围。
- vendor 模块对 SELinux 缺席的反应、systemd 沙箱降级逐项、
  dmesg `initializing lsm=` 实机核对——均待真机，配置层不预判。
- root=fstab 等合并默认与探针打包口径的对齐仍是既有余项，
  本线只关 lsm 一项。
