# ONYX NixOS 电源策略草案 — UNVERIFIED / DESIGN ONLY / NOT EVALUATED

- 日期：2026-12-24（并行 AR）。范围：主机侧设计 only。未碰设备、未改共享看板、
  未改 `flake.nix` / `hosts/onyx-minimal/configuration.nix` / 既有模块，
  未求值、未构建、未上机（本机无 nix，选项名均为记忆核对，首次求值须逐项复核）。
- 输入：[POWER_SUSPEND_2026-12-24.md](../docs/hardware/POWER_SUSPEND_2026-12-24.md)
  （P0–P3 分级、唤醒源矩阵、battery-guard、G6 门禁）、
  [DRIVER_MATRIX.md](../DRIVER_MATRIX.md)（L0 冻结：挂起 OUT、充电遥测/守护 IN）、
  [DESKTOP_PREREQUISITES.md](../docs/nixos/DESKTOP_PREREQUISITES.md)（G5/G6）、
  [README.md](README.md)（未求值边界、登录死锁 fail-closed 模型）。
- 一句话：**默认策略 = 不挂起、不自动关屏外动作、电源键只熄/亮屏、
  安全关机只归独立 battery-guard**。桌面电源设置只能做 DPMS 与锁屏，
  不得成为第二套关机/挂起决策者。

## 1. 策略分层与优先级

| 层 | 形态 | 电源策略要点 |
|---|---|---|
| L0 minimal（SSH + gadget + 帧缓冲） | 无桌面、无 UPower | logind 全 ignore；无自动挂起/关机；battery-guard 独立守护；熄屏仅 DPMS/console blank |
| L1 桌面（GNOME 先行，G1–G5 后） | UPower 只读展示 + 桌面 DPMS/锁屏 | 桌面 idle 只熄屏+锁屏；自动挂起在 AC/电池两档都关；UPower 临界动作只作后备且只许 PowerOff |
| L2 / G6 后 | suspend-to-RAM 实验 | 手动触发单独评审；自动挂起不随 G6 自动解禁（沿用 POWER_SUSPEND §6） |

决策优先级（冲突时高者胜，低者不得绕过）：

```text
battery-guard 热/低压有序关机（忽略 inhibitor）
  > 人工 SSH poweroff / 长按硬件关机（恢复语义）
  > logind 电源键/合盖/idle 动作（本草案全部 ignore）
  > 桌面 idle（只 DPMS off + 锁屏）
  > UPower 百分比动作（后备，默认不依赖）
```

理由：`capacity` 可能为 fake_soc、温度来源与电流符号未标定（G-C2），
百分比驱动的桌面策略不可信；电压触发的独立守护是唯一安全关机路径。

## 2. logind 策略（L0 起生效，桌面期不变）

设计取值（草案片段，未求值；选项路径以首次求值时的 nixpkgs 为准，
新版为 `services.logind.settings.Login.*`，旧版 `extraConfig` 已弃用勿混写）：

```nix
# DRAFT — proposed modules/power-policy.nix, not yet created/imported.
services.logind.settings.Login = {
  HandlePowerKey = "ignore";          # 短按不关机、不挂起；熄/亮屏归 compositor/console 层
  HandlePowerKeyLongPress = "ignore"; # 长按强制关机是硬件语义，不经 logind 放大
  HandleSuspendKey = "ignore";
  HandleHibernateKey = "ignore";
  HandleLidSwitch = "ignore";         # 无合盖传感器语义，防误判事件
  HandleLidSwitchExternalPower = "ignore";
  HandleLidSwitchDocked = "ignore";
  IdleAction = "ignore";              # 禁 logind idle 自动挂起/关机
  IdleActionSec = "infinity";
  InhibitDelayMaxSec = 5;             # 关机 inhibitor 只许短暂延迟，守护关机不等待
};
```

配套封堵（G6 前）：掩码挂起类 target，使任何桌面/脚本的 suspend 请求
可见地失败，而不是静默进入未验证路径：

```nix
systemd.targets.suspend.enable = false;
systemd.targets.hibernate.enable = false;
systemd.targets.hybrid-sleep.enable = false;
systemd.targets.suspend-then-hibernate.enable = false;
# sleep.conf 侧（选项名求值时核对）：AllowSuspend=no / AllowHibernation=no /
# AllowSuspendThenHibernate=no / AllowHybridSleep=no
```

注意：掩码 target 后，桌面菜单里的「挂起」应一并隐藏或明示不支持；
不得保留一个点了报错的入口冒充功能（交付说明写「不支持挂起」）。

电源键语义定版（与 POWER_SUSPEND §3 对齐）：

- P1 熄屏 idle → 短按 = 亮屏（唯一预设唤醒路径，事件实测待上机）；
- P0 亮屏 → 短按 = DPMS off（桌面期 compositor 处理；L0 期可无动作，
  不得映射为 poweroff/suspend）；
- 长按 = 硬件强制关机、Power+VolDown = fastboot，属人工恢复路径，
  文档固定、永不被软件策略改写或拦截。

## 3. 桌面 idle / DPMS / 锁屏（L1，GNOME 先行）

只允许两件事：熄屏、锁屏。禁止：自动挂起、自动关机、idle 后注销。

| 设置 | 草案取值 | 说明 |
|---|---|---|
| `org/gnome/desktop/session idle-delay` | 300 s（uint32） | 5 分钟熄屏；调试期可经 dconf 临时改 0，改动不进镜像默认 |
| `org/gnome/settings-daemon/plugins/power sleep-inactive-ac-type` | `'nothing'` | AC 档自动挂起关 |
| 同上 `sleep-inactive-battery-type` | `'nothing'` | 电池档自动挂起关（续航靠 P1 idle 实测，不靠挂起） |
| 同上 `power-button-action` | `'nothing'` 或 `'interactive'` 二选一待定 | 与 logind ignore 二选一防双处理；倾向 `'nothing'`，熄屏走 idle/快捷键 |
| 同上 `idle-dim` | `false`（首发） | 亮度/HBM 与 hl7603 联动未定版，禁止自动调光实验混入首发 |
| `org/gnome/desktop/screensaver lock-enabled` | `true` | 熄屏即锁；`lock-delay` 0 |
| 自动亮度 / 夜灯 | 关 / 不预设 | 传感器 SSC 无 IIO 节点，不为体验保留常开电源域 |

落点草案：`programs.dconf.profiles.user.databases` 系统级默认
（用户可改、镜像默认安全），或 home-manager dconf（若引入）。
KDE/KWin 后置时对应 PowerDevil：AC/Battery 两档
`AutoSuspendAction=0`（Do nothing）、`DimDisplay` 首发关、
电源键动作与 logind 二选一，原则不变、键名届时核对。

L0 无桌面期：帧缓冲 console blanking 若需启用，走
`consoleblank=` 内核参数须先过 cmdline 白名单评审（交接设计约束），
不得在电源策略里顺手加参数；默认不熄屏也可接受，SSH 通道优先。

## 4. UPower / TLP / power-profiles-daemon / thermald 取舍

| 组件 | 态度 | 理由 |
|---|---|---|
| UPower | L0 不装；L1 只读展示 | 百分比受 fake_soc 污染，只作 UI；临界动作后备且只许关机 |
| TLP | 不装 | 面向 x86 笔记本的 charge threshold/CPU 策略与 vendor 充电栈冲突面未知；写电量计/充电参数在禁止清单 |
| power-profiles-daemon | 首发不装 | profile 切换牵动 cpufreq/平台 profile，vendor 驱动行为未知；与 TLP 互斥，二者都不上最干净 |
| thermald | 不装 | Intel 平台工具，对 SM8735 无意义；热守护走 battery-guard 温度分层 + 原厂 JEITA 硬件后备 |
| vendor thermal 守护 | 未知，不预设 | 若 vendor 模块自带热管理，须先摸清其动作（降频/停充/关机）再决定与 battery-guard 的分工，禁止双守护抢关机 |

UPower 若在 L1 启用，草案约束：

```nix
services.upower = {
  enable = true;                      # L1 only; L0 keep disabled
  criticalPowerAction = "PowerOff";   # never HybridSleep/Suspend (G6 gate)
  percentageLow = 20;
  percentageCritical = 10;
  percentageAction = 5;               # backstop only; battery-guard is primary
};
```

百分比阈值是占位后备值，不是安全参数；标定（G-C2/G-C3）后与
battery-guard 电压阈值对照修订，且 UPower 动作不得早于守护预警造成
无记录关机——采样落盘须能区分关机发起者。

## 5. CPU 频率与 runtime PM

- governor：不设 `performance`。草案 `schedutil`（若 vendor cpufreq
  驱动提供），缺失时退回驱动默认并记录，不强行写 sysfs。
  NixOS 落点 `powerManagement.cpuFreqGovernor` 是否依赖
  `powerManagement.enable`（后者牵动 suspend 支持面）须求值时核对；
  若耦合，宁可自写 oneshot 服务只设 governor，也不为它打开挂起面。
- cpuidle：不改默认；深 idle 状态与 RPMh/电源域行为未知，
  P1 电流实测前不调 idle 参数、不宣称续航。
- runtime PM（P2）：逐子系统单独开启+回归；USB gadget、UFS rootfs、
  电量计 I2C 通路默认禁止 autosuspend（POWER_SUSPEND §5 禁区不变）。
  NixOS 侧不写全局 `power/control=auto` 的 udev 规则；
  任何 autosuspend 规则按 VID/PID/路径逐条评审、逐条可回滚。
- zram：沿用分区设计（无 swap 分区、hibernate 排除）；
  zram 大小与 swappiness 属内存策略，不在本草案定版，
  但禁止为 hibernate 预留 swapfile 语义。

## 6. battery-guard 的 NixOS 落点（设计接口，非实现）

守护本体实现另行排期（状态机合成测试见 POWER_SUSPEND §7.3），
本草案只定 NixOS 侧契约：

```nix
# DRAFT interface only — service implementation does not exist yet.
systemd.services.onyx-battery-guard = {
  description = "ONYX battery/thermal guard (voltage-triggered, fail-closed)";
  wantedBy = [ "multi-user.target" ];
  after = [ "systemd-udev-settle.service" ];  # telemetry nodes must exist first
  serviceConfig = {
    Type = "simple";
    Restart = "on-failure";        # guard crash must not silently disarm
    RestartSec = 5;
    # ExecStart = placeholder; thresholds come from calibrated config file,
    # never hard-coded from the 3350 mV stock anchor or third-party values.
  };
};
```

契约要点：

1. 独立于 UPower/logind/桌面；桌面崩溃、用户注销不影响守护；
2. 遥测缺失/冻结/越界 = fail-closed（告警 + 禁无人值守），
   不得因读不到数而默认「电量充足」；
3. 阈值走配置文件并记录标定来源（G-C3 放电曲线），
   镜像内默认值只能是保守占位且启动日志明示「未标定」；
4. 有序关机走 `systemctl poweroff` 且忽略 inhibitor 延迟上限外等待；
   关机前落盘最后遥测快照（发起者、电压、温度、VBUS）；
5. 采样日志与 journal 持久化（`storage="persistent"` 已在 minimal 草案），
   采样周期草案 30 s、预警段加密到 5 s，具体值实现时定；
6. stage-1（initramfs）期守护：RAM-only 探针有人值守 + 5 V 限流，
   stage-1 不跑完整守护，但须有电量/温度只读显示或日志，
   探针时长与电量下限由探针手册门禁管，不靠软件兜底。

## 7. 充电相关策略（只读与纪律，不写参数）

- 首发只用 5 V 外部限流源、有人值守、可立即拔线；
  PD PPS/QC 快充、电荷泵使能、JEITA 改写、电量计写操作全部未解禁。
- 充电上限（如 80%）不做：`charge_control_end_threshold` 类 sysfs
  节点存在性与语义未知，写操作在禁止面；需要限充时靠人工拔线。
- USB 单口同时 gadget SSH + 充电：策略文档与验收清单必须含
  充电遥测记录；「插着调试不充电」不成立，不作此承诺。
- 无线充/反向充电：离线实证未装配，不进任何阶段策略。
- hl7603 电压/使能禁止改写；亮度/HBM 实验与电源验收解耦。

## 8. inhibitor 与长任务

- NixOS rebuild switch、备份、OTA 类长任务可用 `systemd-inhibit`
  防人工误关机，但 inhibitor 不得阻止 battery-guard 安全关机；
  `InhibitDelayMaxSec` 压到 5 s 即为此。
- SSH 会话本身不设 idle 断开去「省电」；gadget 通道是主诊断面，
  熄屏不影响 SSH 是 P1 验收项。
- 定时任务（timer）不得以唤醒为前提设计；RTC 唤醒未证，
  需要定时执行的任务按「设备醒着才跑」降级（`Persistent=true`
  补跑语义可保留，但不承诺准时）。

## 9. 验收清单（草案，求值/上机时逐项勾）

主机侧（有 nix 后）：

- [ ] 上述选项名在 pin 的 nixpkgs 下求值通过，弃用警告清零；
- [ ] `systemd-analyze verify` / 单元掩码不拖入挂起依赖链；
- [ ] dconf 默认值经 `dconf dump` 对照本草案 §3；
- [ ] 守护状态机合成测试（缺失/冻结/符号反转/越界 → fail-closed）入静态回归。

上机侧（单独授权 + 备份门禁后，属 G5 判据输入）：

- [ ] 电源键短按只熄/亮屏，logind 无 poweroff/suspend 记录；
- [ ] idle 5 分钟只熄屏锁屏，SSH 会话与 gadget 不断；
- [ ] 桌面菜单无挂起入口或明示不支持，suspend 请求可见失败；
- [ ] 遥测采样落盘完整，关机发起者可区分（守护/人工/UPower）；
- [ ] P1 熄屏电流 onyx 本机实测（不与 yupei 数值比较宣称）。

## 10. 未决与边界

- 未决：`power-button-action` 与 logind 二选一、governor 实际可用集、
  UPower 百分比后备值、采样周期、vendor thermal 守护存在性、
  RTC/watchdog——全部待求值或上机实测，不在本草案假装定版。
- 本草案不改变 L0 冻结、G-C/G5/G6 门禁与全部禁止项；
  不授权探针、刷写、分区、充电/挂起实验。
- 落地顺序建议：先 `modules/power-policy.nix`（logind + target 掩码，
  L0 可用）→ 守护服务实现与合成测试 → L1 桌面 dconf/UPower 段。
  每步独立提交、独立静态检查，不与内核/DT 变更混批。
