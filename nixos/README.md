# onyx NixOS 配置草案 — UNVERIFIED / NOT BUILT / NOT FLASHABLE

设计稿配套草案，见 `../docs/nixos/NIXOS_MINIMAL_DESIGN.md`（2026-12-24）。
2026-12-24 工作流 4 按 `../docs/nixos/FLAKE_STATIC_CHECK.md` 修订 P1 项；
历史版本在 `../backups/`，本文件不覆盖历史报告。

## 状态（诚实边界）

- **未求值、未构建、未上机。** 本机无 nix（2026-12-24 实测
  `which nix` 无结果），一切选项名/类型判断为记忆核对，须在有 nix
  的主机首次求值时复核。静态核对由 `../scripts/run-static-checks.py`
  执行（括号配平、引用存在、死锁不变量、文档链接），日志在
  `../artifacts/build-logs/static-checks-2026-12-24.log`；静态通过
  不等于 `nix flake check` 通过，更不等于可启动。
- 即使求值/构建成功，产出仍是**通用 aarch64 内核 + 占位 rootfs +
  无 bootloader**，不可在 onyx 启动（模块内 `warnings` 明示）。
- 任何设备写入需用户单独授权；本目录不含刷写/分区命令。

## P1 修复对照（FLAKE_STATIC_CHECK §5）

| 项 | 处置 | 残余 |
|---|---|---|
| P1-1 登录死锁 | `hosts/onyx-minimal/authorized-keys.nix` 空列表 + `assertions` fail-closed（空/占位公钥求值即失败）；sudo 改 key-only 模型 `wheelNeedsPassword=false`；用户/root 密码锁定、`mutableUsers=false` | 须注入真实公钥后才可求值到 toplevel；公钥指纹入构建 manifest 待实现 |
| P1-2 通用内核顶替 | `onyx-hardware.nix` `warnings` 明示 + stage-1 形态显式 `boot.initrd.systemd.enable=false` | 内核/DT/模块闭包仍全 TODO，待 KMI 定版 |
| P1-3 USB gadget 未实现 | `usb-gadget.nix` 落 configfs NCM+ACM 服务草案（VID/PID 不冒充、MAC 本地管理、ACM 在前、绑定最后、已绑定则接管不重建、无 UDC 可见失败）；networkd 改 `usb*` 模式 + `ConfigureWithoutCarrier`、删冗余 DHCPServer | stage-1 组装、ACM getty、UDC/角色/ADSP（D-USB-1）、序列号持久化均未实现/未验证 |
| P1-4 无启动/落盘路径 | 占位 rootfs + 双 bootloader 关保留并以 `warnings` 明示为有意状态 | 存储布局定版建议见 `../RECOVERY_STATUS.md`，实施需 GPT 单独授权 |
| P1-5 inputs 不可复现 | nixpkgs pin 到设计稿记录的 HEAD rev；删除 mobile-nixos 死 input（无 onyx device 定义） | 无 `flake.lock`（生成需 nix）；cache 命中与选项名待首次求值核 |
| P1-6 stateVersion 注释误导 | 注释改为「首次安装版本、勿随 pin 更新」 | 取值与 pin 版本关系（P0-C2）待求值核 |
| P0-C1/P2-2 `system` 双写 | flake 删 `system` 参数，只留 `nixpkgs.hostPlatform` | — |
| P2-1/7 未用参数/缺省项 | 模块参数精简；加时区/locale/timesyncd | NTP 经 gadget 链路仅尽力，时间戳仍存疑 |

## 有 nix 后第一步（未执行清单）

```sh
nix --version
nix-instantiate --parse nixos/flake.nix
# 注入真实公钥到 authorized-keys.nix 后再求值；空钥应断言失败（负向测试）
nix flake metadata ./nixos        # 会 fetch pin 的 nixpkgs
nix eval ./nixos#nixosConfigurations.onyx-minimal.config.networking.hostName
nix flake check ./nixos --no-build
nix build ./nixos#nixosConfigurations.onyx-minimal.config.system.build.toplevel --dry-run
```

判读：dry-run 若拖入通用内核即实证 P1-2 残余；任何产物在
Phase 1/2 门禁与恢复门禁（`../RECOVERY_STATUS.md`）通过前不得上机。

## 2026-12-24 并行线 A 追加：stage-1 草案

新增 `stage1/`（init + gadget 脚本草案 + README）与
`../docs/nixos/STAGE1_CHECKLIST.md`；静态检查
`../scripts/test-stage1-synthetic.py` 20/20 PASS，回归 52/0/2。
仍 UNVERIFIED/未构建/未上机，持久 rootfs 路径未实现。

## 现行口径追加（ME/MM，2026-12-24）

上文「未求值、本机无 nix、无 flake.lock」已被取代：便携 Nix 2.36.1
已落地（`../tools/nix-kv/`，研究包须排除），`flake.lock` 已审查
落仓，只读求值已做（ME）。MM 修复三项：删失效
`boot.initrd.systemd.enable=false`（pin 已移除 scripted initrd，
probe initramfs 独立 derivation 分离不变）、journald 改新名
`services.journald.settings.Journal.Storage`、loglevel 经
`boot.consoleLogLevel=7` 去重（合并 kernelParams 单个
`loglevel=7`，UKI .cmdline 单源为合并求值表）。复验：失败断言
3→2（均为空钥同根）、警告 3→2。详见
`../docs/nixos/FLAKE_LOCK_EVAL_ME_2026-12-24.md` 与
`../docs/nixos/FLAKE_FIX_MM_2026-12-24.md`。求值不等于构建/启动，
UNVERIFIED 禁刷、探针 NO-GO 不变。
