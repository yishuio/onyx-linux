# flake.lock 审查落仓 + nixosConfigurations 求值冒烟（线 ME，2026-12-24）

- 性质：主机侧只读求值。未碰设备，未改共享看板，未构建，未注入真实密钥。
- 结论：**`nixos/flake.lock` 已审查并落仓；`onyx-minimal` 配置在 pin
  nixpkgs 下只读求值成功，toplevel 按预期被空钥等断言 fail-closed 拦截。**
  求值成功不等于可构建/可启动，UNVERIFIED 禁刷不变。

## 1. flake.lock 审查与落仓

审查对象为 KV 在副本生成的 `tools/nix-kv/a0/flake.lock`：

- `a0/flake.nix` 与仓库 `nixos/flake.nix` 逐字节相同（`cmp` 通过），
  故副本 lock 对仓库 flake 有效。
- lock `version=7`，节点仅 `root` + `nixpkgs`，无额外/未声明输入。
- `locked` 与 `original` 一致：`github:NixOS/nixpkgs`
  rev `b0447f79471269529c92a48bdf402ffc87ed515c`，与 `flake.nix`
  内 pin rev 逐字相同；`narHash`
  `sha256-v8F1byfZA/H5LGWNoQkK5aGYiI6pWx7QeNB4qnnPx1s=` 在位。
- 落仓：复制为 `nixos/flake.lock`（593 B，SHA256
  `4495f1807a6fdc6505ef04b501f2b1f5b6ee5eca79713e48dcef69dd5c9b965f`，
  与 a0 原件哈希相同）。此前仓库无 `flake.lock`，未覆盖任何文件。
- `nix flake metadata --no-write-lock-file path:./nixos` 复核 locks
  内容与上一致；求值全程 `--read-only --no-write-lock-file`，
  lock 哈希求值前后不变。

## 2. 求值冒烟（便携 Nix 2.36.1，`tools/nix-kv/run-nix.sh`）

命令形态：`nix eval --read-only --no-write-lock-file --json
'path:./nixos#nixosConfigurations.onyx-minimal' --apply ...`
（约 24 s）。实测值：

| 项 | 求值结果 |
|---|---|
| networking.hostName | `onyx-minimal` |
| nixpkgs.hostPlatform.system | `aarch64-linux` |
| system.stateVersion | `25.11`（配置值；系统版本串为 27.05.20261223.b0447f7，stateVersion 不随 pin 升，符合原注释） |
| boot.initrd.compressor | `gzip` |
| networking.firewall.enable | `false` |
| services.openssh.enable | `true` |
| pkgs.dropbear.version | `2026.95`（与 KV A0 一致） |
| pkgs.busybox.version | `1.37.0` |
| pkgs.systemd.version | `262.2`（Debian stub 257.13 双轨差登记不变） |
| pkgs.mesa.version | `26.3.3`（与 KJ/CM 口径一致，无 825 条目问题不变） |
| boot.kernelParams（合并后） | `console=tty0 loglevel=7 printk.time=1 root=fstab loglevel=4 lsm=landlock,yama,bpf` |

注意 kernelParams 合并后含 NixOS 默认追加的 `root=fstab`、
第二个 `loglevel=4`（后者覆盖语义待 UKI .cmdline 单源生成时处理，
不得只抄模块内三项）与 `lsm=...`。

## 3. 断言与警告（1534 条断言，3 条失败）

失败断言恰为以下三条，无其它配置错误：

1. `authorized-keys.nix is empty`——本仓自有 fail-closed 断言，
   空钥预期失败，真实公钥注入前不得绕过。
2. `boot.initrd.systemd.enable` **已无效果**：pin nixpkgs 已移除
   scripted initrd（"Scripted initrd has been removed"），
   `modules/onyx-hardware.nix` 中该行须删除，且 stage1 形态
   "systemd-initrd only if fragment proves out" 的前提已变化——
   NixOS 生成 initrd 在此 pin 下只有 systemd 形态，与 BC 接线
   "probe initramfs 独立 derivation" 的分离更须坚持。**本线只读，
   未改该行，留集成批修复。**
3. NixOS 内建"root/wheel 无密码且无 SSH 钥"锁定断言——与第 1 条
   同根，注入真实公钥后应同时消失，不得用
   `users.allowNoPasswordLogin` 绕过。

警告三条：两条为既有 UNVERIFIED 警告（无 vendor 内核/DT、
rootfs 占位+无 bootloader）；新增一条选项改名：
`services.journald.storage` 已改名为
`services.journald.settings.Journal.Storage`（旧名仍被接受并
映射，集成批应改新名消警告）。

`toplevel.drvPath` 求值实测 exit 1，错误即上述三条断言——
fail-closed 链在真实求值器下成立，不是仅文本断言。

## 4. 边界

- 只读求值未写 store 新路径，未触发 KV 登记的 xattr 可写 store
  阻塞；未构建任何 derivation，未下载 substitute 闭包。
- 求值通过只证明选项名/模块合并在 pin 下成立（除 §3 两处漂移），
  不证明内核、initrd、UKI、gadget、SSH 登录或真机行为。
- 后续集成批待办：删 `boot.initrd.systemd.enable` 行、journald
  选项改名、kernelParams 合并口径登记、真实公钥注入后复跑
  toplevel 求值。探针 NO-GO、L0 冻结、空钥 fail-closed、
  UNVERIFIED 禁刷不变。
