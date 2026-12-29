# NixOS minimal 构建推进：断言清零 + 可达子集构建（2026-12-25）

- 性质：主机侧。未碰设备，未刷写，UNVERIFIED 禁刷、探针 NO-GO 不变。
- 结论：**断言余项（空钥同根 2 条）已处置，1534 条断言失败 0，
  toplevel 可求值；toplevel 全构建在本机不可达（见 §3），
  可达子集（aarch64 dropbear/busybox substitute）构建成功。**

## 1. 断言余项处置：公钥单源注入

承 ME/MM：失败断言余 2 条（自有空钥断言 + NixOS 内建无钥锁定），
同根于 `authorized-keys.nix` 为空。按 KEY_INJECTION 设计落地：

- 新建真源 `nixos/hosts/onyx-minimal/authorized-keys.txt`
  （SHA256 `458d1e23…6892`）：一行真实公钥 `muse-<termux-host>`，
  指纹 `SHA256:<redacted>`，
  与探针 initrd 注入钥同一把。公钥非秘密，私钥未入仓。
- `authorized-keys.nix` 降为转发层（SHA256 `b7f8ff01…840c`）：
  读 txt、滤空行/注释行，不得在此加钥（防双真源）。
- 改前快照：`backups/nixos-pre-keyinject-2026-12-25/`。
- stage1/探针打包脚本改读 txt 的接线未做（仍人工注入），
  单源只在 stage2 侧闭合，余项登记 §4。

## 2. 求值复验（便携 Nix 2.36.1，tmpfs 会话 store）

注：workspace 后备 store 求值因新文件 xattr 报
`Numerical result out of range`，改用 `run-nix-tmpfs.sh` 成功，
与 MD xattr 阻塞同族。

| 项 | 结果 |
|---|---|
| 断言总数 / 失败 | 1534 / **0**（原 2） |
| 警告 | 2（既有 UNVERIFIED：无 vendor 内核/DT、rootfs 占位无 bootloader） |
| users.onyx authorizedKeys | 1 把 |
| toplevel drvPath | 求值成功（`…-nixos-system-onyx-minimal-27.05.20261223.b0447f7.drv`），原 exit 1 |
| 合并 kernelParams | `console=tty0 printk.time=1 root=fstab loglevel=7 lsm=landlock,yama,bpf`（不变） |

## 3. 构建可达性

`toplevel` dry-run：**244 derivations 将 built + 408 paths 将
fetched（428.0 MiB 下载 / 1.6 GiB 解包）**。全构建本机不可达，
三重阻塞：

1. **无 aarch64 builder**：244 个待建多为自定义文本/unit
   derivation，其 system = hostPlatform `aarch64-linux`，
   不在官方 cache；实测构建
   `etc."ssh/authorized_keys.d/onyx".source` 报
   `platform mismatch: Required aarch64-linux, Current x86_64-linux`。
   本机无 binfmt_misc（未挂载），qemu-aarch64 仅 user-mode
   手动冒烟形态（MX），不能直接作 Nix builder。
2. **内存**：解包 1.6 GiB > tmpfs 会话 store 默认 1.5 GiB 上限；
   本机 available 实查约 0.6 GiB，放大 tmpfs 有 OOM 风险。
3. **形态未定**：即便建成也是 generic aarch64 内核
   （linux-6.18.70）+ 占位 rootfs + 无 bootloader，
   证明不了 onyx 可启动（P1-2/P1-4 警告不变）。

可达子集实测构建成功（substitute，零本地编译）：
`pkgs.dropbear` 2026.95、`pkgs.busybox` 1.37.0（aarch64，
cache.nixos.org 拉取，rc=0）。etc 子集 dry-run 仍
198 built / 397 fetched（295.6 MiB / 1.3 GiB），同受阻塞 1/2。

## 4. 残余与推荐

- 全构建解锁路径（三选一，待集成批定版）：(a) aarch64 原生/
  远程 builder（设计首选，cache 命中最高）；(b) binfmt
  qemu-aarch64-static + `extra-platforms`（慢，文本 derivation
  可行、内核模块组装存疑）；(c) `nixpkgs.buildPlatform =
  x86_64-linux` cross（文本件本地建，但包级 cache 大面积失效）。
  推荐 (a)，无 builder 前不强行全构建。
- stage1/探针打包改读 `authorized-keys.txt` 单源接线未做。
- vendor 内核包、rootfs 分区、bootloader/UKI 输出仍为占位/缺失；
  cmdline 中 `root=fstab`、`lsm=` 审查与 pstore 双 token 待拍板。
- 求值/子集构建只证配置合并与 cache 可达，不证启动。
  探针 NO-GO、UNVERIFIED 禁刷不变。
