# Termux 通道持久化方案评估（2026-12-26）

只写方案与脚本草案，**未实际改手机**：未装 Termux:Boot、未改电池/自启设置、未写任何 boot 脚本、未重启。实施每一步都等用户针对那一步确认。研究包攒批，本次未重打包。

## 现状与故障模式（本机实测）

- 通道构成：Termux `sshd`（8022，`<termux-user>`，密钥登录）+ 用户态 `tailscaled`（`--tun=userspace-networking`，经 `su` 拉起，不占安卓唯一 VPN 位）+ 云端经 tailnet 代理 `onyx-ssh.sh` 接入。通道不自启（交接文档 2026-12-25 已记）。
- 2026-12-26 实测故障：`onyx-ssh.sh` 报 `Broken pipe`，但手机上 magpie 经 tailnet 回 200——**死的是 Termux 里的 sshd，不是整机、不是 tailnet**。用户手动 `termux-wake-lock; sshd` 后通道恢复，补采完成。
- 推断（未实测坐实）：HyperOS 后台清理/冻结杀掉了 Termux 子进程。Android 12+ 的 phantom process killer（子进程超 32 个或后台 CPU 过高时 SIGKILL）也是候选，onyx 为 Android 16。两者处置不同，下面分开列。
- 约束不变：通道走用户现有代理路线、sshd 不暴露公网、只认密钥；不追问代理提供方。

## 分层方案（推荐全做，顺序即实施顺序）

### 第 1 层：HyperOS 白名单（用户在手机上点，约 2 分钟）

对 **Termux** 和 **Termux:Boot** 两个 app 各做一遍（菜单名随 HyperOS 版本略有差异）：

1. 自启动开：设置 → 应用 → 应用管理 → Termux → 自启动 ON（或 设置 → 应用 → 权限 → 后台自启动）。
2. 电池无限制：同一 app 页 → 省电策略/电池 → 无限制。
3. 关「暂停未使用的应用活动」。
4. 最近任务里锁定 Termux 卡片（长按 → 锁），防一键清理误杀。
5. 电池模式保持均衡，不用超级省电；安全中心清理/加速时排除 Termux（有锁定列表则加入）。

依据：HyperOS 对后台 app 的三层处置（自启拦截、息屏冻结、清理强停）公开资料一致，自启+无限制是主要手段；系统大版本更新后可能被重置，更新后需复查。证据等级：公开文档，未在本机验证。

### 第 2 层：Termux:Boot 自启（装一个小 app + 一个脚本）

- 从与 Termux 相同来源（F-Droid）装 Termux:Boot，签名须与 Termux 一致才能执行脚本；装完打开一次注册开机接收。
- 脚本放 `~/.termux/boot/`，按文件名排序执行，shebang 必须写 Termux 全路径。草案见下「脚本草案 A」。
- 注意：`BOOT_COMPLETED` 在用户首次解锁后才投递，重启后不解锁通道起不来——这是 Android 凭据加密存储的固有限制，方案内无解，列为已知边界。

### 第 3 层：sshd 守护（进程死了自动拉起）

两个选项：

- **A. termux-services（runit）**：`pkg install termux-services`，`sv-enable sshd`，boot 脚本里 source `start-services.sh`。成熟方案，自动重启、日志管理齐全。代价：多装一个包，服务目录约定要学。
- **B. 自写看门狗循环**：boot 脚本里起一个 `while` 循环，每 60 秒查 `pgrep -x sshd`，死了就重拉，带退避与日志上限。零依赖，但自己维护。

推荐 A；若不想装包，B 的草案见「脚本草案 B」。两者都只解决「sshd 进程死」，解决不了「整个 Termux app 被强停」——那靠第 1 层+第 2 层（强停后自启权限决定能否被 boot/广播拉回）。

### 第 4 层：tailscaled 自启（当前最脆的一环）

现状是 `su -c nohup tailscaled --tun=userspace-networking ...`。问题：boot 脚本以 Termux uid 运行，`su` 在开机后可能弹授权、或在未解锁时直接失败。评估三条路：

1. **先试非 root 运行**：userspace-networking 本身不需要 TUN 设备，理论上 Termux uid 可跑；此前用 su 的原因未记录（可能是 state 目录权限或代理环境）。实施时第一步只读验证：手动以普通 uid 起一份测试实例看能否连上 tailnet。能跑则 boot 脚本直接拉，绕开 su。
2. **KSU 授权预置**：若必须 root，给 Termux 的 su 授权设为自动允许（用户在 KSU 管理器里点）。风险面：Termux 内任何进程都能拿 root，扩大攻击面，需用户明确接受。
3. **维持现状**：tailscaled 靠 magpie 侧 tailnet 存活时手动拉。2026-12-26 实测 magpie 活着时 tailscaled 实际也活着（死的是 sshd），所以这一层优先级最低。

推荐先验证 1，不行再由用户决定 2 或 3。

### 第 5 层：phantom process killer（开发者选项一个开关）

Android 14+：开发者选项 → 「停用子进程限制」（Disable child process restrictions）打开，重启后保持；关开发者选项会连带关掉它。本机 Android 16 适用。是否正是本次 sshd 被杀的原因未坐实，但 Termux 长驻子进程场景下打开无已知副作用，列为可选一步，用户决定。

### 第 6 层：云端健康检查（只报不修）

云端定时探活分三态，避免误报：

- `onyx-ssh.sh 'echo ok'` 通 → 通道活，安静。
- SSH 不通但 magpie 接口 200 → sshd/Termux 死，手机在线，提示用户跑两行 `termux-wake-lock; sshd`。
- 两者都不通 → 手机离线或 tailnet 断，只记录不催。

探活本身不写手机。是否建定时任务等用户确认，本方案不预建。

## 脚本草案（未部署）

### A. `~/.termux/boot/10-onyx-channel`（Termux:Boot）

```sh
#!/data/data/com.termux/files/usr/bin/sh
termux-wake-lock
. /data/data/com.termux/files/usr/etc/profile
sleep 15   # 等网络就绪
# sshd：用 termux-services 时换成下一行 source，删掉 pgrep 块
# . /data/data/com.termux/files/usr/etc/profile.d/start-services.sh
pgrep -x sshd >/dev/null || sshd
# tailscaled：非 root 验证通过后启用；路径与现行拉起块一致
# pgrep -x tailscaled >/dev/null || nohup ~/bin/tailscaled \
#   --tun=userspace-networking \
#   --state=~/.ts/tailscaled.state \
#   --socket=~/.ts/tailscaled.sock >> ~/.ts/tailscaled.log 2>&1 &
echo "$(date '+%F %T') boot channel up" >> ~/.ts/channel-boot.log
```

### B. sshd 看门狗（不用 termux-services 时，二选一）

```sh
#!/data/data/com.termux/files/usr/bin/sh
# 放 ~/.termux/boot/20-sshd-watchdog，或手动 nohup 运行
LOG=~/.ts/sshd-watchdog.log
while true; do
  if ! pgrep -x sshd >/dev/null; then
    echo "$(date '+%F %T') sshd down, restarting" >> "$LOG"
    sshd >> "$LOG" 2>&1
    sleep 10
  fi
  # 日志上限约 256 KiB，超了截断
  [ "$(stat -c %s "$LOG" 2>/dev/null || echo 0)" -gt 262144 ] && : > "$LOG"
  sleep 60
done
```

注：看门狗自身也是 Termux 子进程，app 被强停时一起死——它防的是 sshd 单进程崩溃，不是系统清理。

## 实施清单（每步等用户确认）

| 步 | 谁做 | 内容 | 回滚 |
|---|---|---|---|
| 1 | 用户 | HyperOS 白名单（Termux，装 Boot 后补 Boot） | 设置里关回 |
| 2 | 用户 | 装 Termux:Boot 并打开一次 | 卸载 |
| 3 | Muse 经 SSH | 写 boot 脚本 A（先只 sshd 段），`chmod +x` | 删脚本 |
| 4 | 用户+Muse | 重启验证：解锁后云端探活 | — |
| 5 | Muse 经 SSH | 非 root tailscaled 只读验证，通则启用脚本内段 | 注释掉 |
| 6 | 用户 | （可选）开发者选项停用子进程限制 | 关开关 |
| 7 | Muse | （可选）云端探活定时任务 | 删任务 |

## 验证矩阵（实施后逐项测）

- 重启+解锁 → 2 分钟内 SSH 通。
- 息屏 30 分钟 → SSH 通（wake-lock 电量代价顺带观察）。
- 最近任务一键清理（Termux 已锁定）→ SSH 通。
- 手动 `pkill sshd` → 守护在 70 秒内拉回（第 3 层）。
- 安全中心清理一遍 → 记录结果，不保证通（已知边界）。

## 安全口径（不变）

sshd 只认密钥（`muse_onyx_termux`）、8022 只经 tailnet 到达、不开密码登录、不暴露公网；boot 脚本不含任何凭据；KSU 自动授权（第 4 层选项 2）默认不做。

## 来源

- Termux:Boot 官方 README：安装、打开一次、`~/.termux/boot/` 排序执行、wake-lock+sshd 示例。https://github.com/termux/termux-boot/blob/master/README.md
- HyperOS 后台处置与白名单步骤（多源一致，菜单名随版本变）：https://llcloud.app/guides/stop-xiaomi-killing-apps/
- Phantom process killer 与 Android 14+ 开发者选项开关：https://docs.andronix.app/troubleshooting/signal-9
- 本机实测：2026-12-26 sshd 死、magpie 活、手动两行恢复（见上「现状」）。
