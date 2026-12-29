# battery-guard NixOS 服务单元物化草案 + 求值（2026-12-25）

- 性质：主机侧。未碰设备、未接线、UNVERIFIED 禁刷、探针 NO-GO 不变。
- 承 [POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md](POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md)
  落地缺口（guard 只有合成模型+登记+草案、未进 NixOS 模块）与
  `nixos/power-policy-draft.md` §6 契约。

## 物化件（未接线）

| 件 | SHA256 |
|---|---|
| `nixos/modules/battery-guard.nix` | `ec7c2b8f…4de` |
| `nixos/modules/battery-guard.py` | `41308027…88b` |

- 未接线实证：`flake.nix`/`hosts/`/既有两模块内 `battery-guard`
  零命中（grep rc=1），`onyx-minimal` 不受影响；接线须 L0 定版时
  在 host 配置显式 import + enable。
- 模块形态：`services.onyx-battery-guard` 选项（阈值/去抖/轮询），
  `enable` 默认 false；阈值经生成的 JSON 配置文件传入守护，
  不硬编码进脚本。无 capacity-only 选项（fake_soc 纪律）。
- 守护本体：轮询 `/sys/class/power_supply`（首个 Battery，
  uV/uA/deci-°C 换算，USB online 作 VBUS），决策顺序与合成参考
  模型一致（锁存→无效 fail-closed→温度→3350 锚点→低压去抖→
  预警带）；动作词表封闭，只 log/alert/prompt_unplug/
  prohibit_unattended/orderly_shutdown，永不写充电/JEITA/电量计/
  快充状态。关机前快照落 `StateDirectory`（发起者/原因/样本）。
- 双重防误武装：①启用断言要求 `currentSignCalibrated = true`
  显式声明（G-C2 未标定拒绝武装）；②`dryRun` 默认 true，
  首次启用只记录不执行 poweroff。断言另守 shutdownMv>3350、
  warn>shutdown、tempShutdown<55（125 °C 禁混用）。
- 服务单元：`Type=simple`、`Restart=on-failure`（崩溃不静默解除）、
  `wantedBy=multi-user.target`、after udev-settle；沙箱只取
  NoNewPrivileges/PrivateTmp/ProtectSystem=strict 最小集，
  不在安全路径叠未证限制（命名空间黑名单降级面见 configuration.nix）。

## 求值实测（便携 Nix 2.36.1，tmpfs 会话 store，pin nixpkgs）

临时表达式在 onyx-minimal 之上叠加本模块三形态求值：

| 形态 | 断言总数 | 失败 | 服务单元 |
|---|---|---|---|
| 导入未启用 | 1534（与基线一致） | 0 | 不存在 |
| enable + 已标定声明 | 1539（+5 本模块断言） | 0 | ExecStart=python3+守护+JSON 配置，Restart=on-failure，wantedBy=multi-user.target |
| enable 未标定 | — | **1**（G-C2 门拦截，预期） | — |

- 守护 `--self-test` 主机实跑 PASS（4 例：健康/高温关机/缺失
  fail-closed/fake_soc 不掩盖低压）；合成模型复跑 47/47 不变。
- 静态回归 ci-local 全量 rc=0：109 pass / 0 fail / 17 skip。

## 边界 / 残余

- 只证模块合并、断言门与脚本逻辑形态；不证构建（aarch64 builder
  仍缺）、不证 sysfs 节点在 onyx 上的存在性/单位/符号（G-C2）、
  不证 poweroff 路径与沙箱在 vendor 内核上的行为。
- 阈值仍为策略占位（3450/3600 mV、45/50 °C），G-C3 定版须同批改
  阈值登记、合成模型默认值与本模块默认值并复跑。
- 守护与合成模型为两份实现，决策顺序已对齐但无机械同步检查；
  接线前应评估单源化（模型抽取）或加一致性静态检查。
- stage-1 期不跑守护（探针有人值守+限流，power-policy-draft §6.6
  不变）。遥测+guard L0 IN 待标定、suspend/快充 OUT 口径不变。
