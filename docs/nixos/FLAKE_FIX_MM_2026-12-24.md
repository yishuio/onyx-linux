# flake 修复批：initrd.systemd / journald 新名 / loglevel 去重（线 MM，2026-12-24）

- 性质：主机侧配置修复 + 只读求值复验。未碰设备，未改共享看板，
  未构建，未注入真实密钥。承接 ME
  [FLAKE_LOCK_EVAL_ME_2026-12-24.md](FLAKE_LOCK_EVAL_ME_2026-12-24.md)
  §3/§4 集成批待办三项。
- 结论：**三项全部修复并求值复验通过。失败断言 3→2（余两条均为空钥
  同根 fail-closed），警告 3→2（journald 改名警告消除），合并
  kernelParams 只剩单个 `loglevel=7`。** 求值通过不等于可构建/
  可启动，UNVERIFIED 禁刷、探针 NO-GO 不变。

## 1. 改动（两文件）

### `nixos/modules/onyx-hardware.nix`（91 行，SHA256 `879beed8…99cc`）

1. 删除 `boot.initrd.systemd.enable = false;`。pin nixpkgs 已移除
   scripted initrd，该行只触发「已无效果」断言失败。原处改为注释
   定版：busybox probe initramfs 是独立 derivation、永不用 NixOS
   生成 initrd（BC 接线分离）；删行不等于为探针通道采用 systemd
   initrd，不得回加。
2. loglevel 去重：`boot.kernelParams` 删除 `"loglevel=7"`，改设
   `boot.consoleLogLevel = 7;`。ME 实测合并列表为
   `console=tty0 loglevel=7 printk.time=1 root=fstab loglevel=4
   lsm=landlock,yama,bpf`——第二个 `loglevel=4` 来自
   `boot.consoleLogLevel` 默认值 4 且在后、覆盖语义下胜出，即原
   意图 7 实际未生效。经选项设定后合并列表只生成一个
   `loglevel=7`。
3. kernelParams 注释改口径：UKI `.cmdline` 单源是**合并求值后**的
   `config.boot.kernelParams`（含 NixOS 默认 `root=fstab`、
   `lsm=...`），不是模块内列表，更不是第二份手写副本；打包须由
   求值值生成/与之核等。
4. compressor 注释由「选项名记忆未验（无 nix）」改为 ME/MM 求值
   已验。

### `nixos/hosts/onyx-minimal/configuration.nix`（119 行，SHA256 `d85866d7…62b5`）

5. `services.journald.storage = "persistent";` 改为新名
   `services.journald.settings.Journal.Storage = "persistent";`，
   消除改名警告（旧名仅映射+警告）。
6. 文件头「未求值」旧注改为 ME/MM 只读求值已做、仅证选项/模块
   合并。

`nixos/README.md` 追加 MM 现行口径节（历史正文未改写，其「未求值/
无 flake.lock/initrd.systemd=false」表述已被 ME/MM 取代，以追加节
为准）。`nixos/flake.lock` 未动，哈希仍
`4495f1807a6fdc6505ef04b501f2b1f5b6ee5eca79713e48dcef69dd5c9b965f`。

## 2. 求值复验（便携 Nix 2.36.1，`tools/nix-kv/run-nix.sh`）

命令形态：`nix eval --read-only --no-write-lock-file --json
'path:./nixos#nixosConfigurations.onyx-minimal' --apply ...`
（约 35 s）。实测：

| 项 | ME（修复前） | MM（修复后） |
|---|---|---|
| 断言总数 / 失败 | 1534 / 3 | 1534 / **2** |
| 失败断言 | 空钥、initrd.systemd 无效果、内建无钥锁定 | 空钥、内建无钥锁定（同根） |
| 警告 | 3（含 journald 改名） | **2**（仅两条既有 UNVERIFIED） |
| 合并 kernelParams | `console=tty0 loglevel=7 printk.time=1 root=fstab loglevel=4 lsm=landlock,yama,bpf` | `console=tty0 printk.time=1 root=fstab loglevel=7 lsm=landlock,yama,bpf` |
| boot.consoleLogLevel | 4（默认，未显式） | **7** |
| journald Storage | persistent（旧名映射） | `persistent`（新名直达） |
| boot.initrd.compressor | gzip | gzip（不变） |

`toplevel.drvPath` 求值仍 exit 1，错误恰为余下两条空钥断言——
fail-closed 链保持完整，未用 `users.allowNoPasswordLogin` 等绕过。

## 3. 边界与残余

- 只读求值未写 store 新路径，未构建、未下载闭包；KV 登记的可写
  store xattr 阻塞与 A2/S-C/T5 不受本线影响、不关闭。
- 合并 kernelParams 仍含 `root=fstab` 与 `lsm=landlock,yama,bpf`
  两个 NixOS 默认项：UKI `.cmdline` 生成时须整表取用并逐项审查
  （尤其 `lsm=` 与样本内核 LSM 形态、pstore 双 token 仍待用户
  拍板未入表），不得只抄模块三项——本线只登记口径，未定版
  cmdline 内容。
- 真实公钥注入后须复跑 toplevel 求值（预期两条断言同消）；
  stage1 接线、UKI/ESP 输出、候选内核/KMI 仍未闭合。
- 历史文档（FLAKE_STATIC_CHECK/FLAKE_RECHECK 等）中旧选项名与
  `initrd.systemd=false` 表述为当时口径，未回改；现行口径以本文件
  与 ME 为准。索引/证据登记待集成线。探针 NO-GO、L0 冻结、空钥
  fail-closed、UNVERIFIED 禁刷不变。
