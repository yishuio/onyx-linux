# 探针第一段主机接入包（2026-12-25，待有电脑时用）

> 状态：**文档预备，未执行、未碰设备**。探针第一段 FD 已授权单次
> （2026-12-25 11:41），执行细节以
> [PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md](PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md)
> 为准；本文件只解决「借到/买到一台电脑后，怎么把主机准备到
> Muse 能远程陪跑」。载荷 UNVERIFIED 禁刷，只允许执行包 §3
> 的三条指令。

## 0. 主机要求

- Windows 10/11 或 Linux（Ubuntu/Debian 系即可），x86_64，
  有空闲 USB 口，能装 Tailscale 并联网。
- 一根能传数据的 USB 线（原装线优先），直连主机，
  不经扩展坞/转接头（P-05M 介质清场的一部分）。
- 主机上不要预装来路不明的「刷机工具箱」；只用官方
  platform-tools（见 §1）。

## 1. platform-tools（官方来源+哈希核对）

只从 Google 官方下载页取，下载后核对页面公布的 SHA-1/SHA-256
（页面随版本更新，**以执行当日页面值为准，不抄旧哈希**）：

- 下载页：https://developer.android.com/tools/releases/platform-tools
- Windows 直链：https://dl.google.com/android/repository/platform-tools-latest-windows.zip
- Linux 直链：https://dl.google.com/android/repository/platform-tools-latest-linux.zip

核对法（哈希对不上即删包重下，不解压使用）：

```powershell
# Windows PowerShell
Get-FileHash .\platform-tools-latest-windows.zip -Algorithm SHA256
```
```bash
# Linux
sha256sum platform-tools-latest-linux.zip
```

与下载页该版本公布值逐字比对一致后解压，记录版本：

```bash
fastboot --version   # 输出记入探针日志
adb --version
```

## 2. USB 驱动

- **Windows**：装 Google 官方 USB 驱动
  （https://developer.android.com/studio/run/win-usb ，
  或 Android Studio SDK Manager 的 Google USB Driver）。
  手机进 fastboot 后设备管理器应出现 Android Bootloader
  Interface；若是未知设备，手动指定驱动目录
  `usb_driver` 再试。小米助手/第三方驱动包不装。
- **Linux**：免驱动，但要 udev 权限。把用户加进 `plugdev`
  组，并放一条规则（vendor id 以 `lsusb` 实读为准，
  小米常见 2717，执行当日实读登记，不预设）：

```bash
sudo usermod -aG plugdev $USER   # 重新登录生效
echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="2717", MODE="0660", GROUP="plugdev"' \
  | sudo tee /etc/udev/rules.d/51-android.rules
sudo udevadm control --reload-rules
```

验证（只读）：手机正常开机 USB 调试或 fastboot 界面下
`fastboot devices` 能列出单设备序列号；列不出先换线/换口，
不进探针。

## 3. Tailscale + SSH 远程接入（Muse 陪跑通道）

目的：Muse 经 tailnet SSH 到主机，陪跑预检、看日志、
逐条确认指令；**设备动作仍由现场操作者确认后执行**，
Muse 不绕过现场。

1. 主机装 Tailscale 官方客户端（https://tailscale.com/download），
   用用户自己的账号登录，加入与 `<termux-host>` 同一 tailnet；
   把主机节点名告诉 Muse 核对在线。
2. 主机开 SSH 服务：
   - Windows：设置→应用→可选功能→OpenSSH 服务器，
     服务设为自动启动；
   - Linux：`sudo apt install openssh-server`。
3. **只认密钥，关密码登录**。把 Muse 公钥写入主机用户
   `~/.ssh/authorized_keys`（Windows 为
   `C:\Users\<用户>\.ssh\authorized_keys`；管理员账户另有
   `C:\ProgramData\ssh\administrators_authorized_keys`，
   按微软文档二选一登记清楚）：

```text
ssh-ed25519 <公钥本体执行当日由 Muse 现场给出> muse-<termux-host>
```

   登记指纹（核对用，逐字一致才接受）：
   `SHA256:<redacted>`
   （ED25519，Muse VM `~/.ssh/muse_onyx_termux.pub`，
   2026-12-25 实读。）
4. sshd 配置关密码：`PasswordAuthentication no`、
   `PubkeyAuthentication yes`，重启服务。
5. Muse 侧验证：经 tailnet IP SSH 登录成功、
   `fastboot --version` 可读、日志目录可写，
   三项全过才算通道就绪。SSH 不暴露公网，
   只走 tailnet；探针结束后可停 sshd、删 authorized_keys 行。

## 4. 载荷传输与哈希复核

载荷：`Mu-onyx-sec-hob-UNVERIFIED.img`，
**3,645,440 B**，
SHA256 `64ae5dd9e4b6534b102c2341e9fd39c931c194827670e9072d5d60fbaf931178`
（`64ae5dd9…31178`）。

传输路径（任一，传完必复核）：

- 经 tailnet SSH `scp` 从 Muse VM 直传主机（首选，
  不经第三方）；
- 或用户 Drive 私有中转（下载后同样复核）。

主机上复核（不符即停，删件重传，不执行）：

```powershell
Get-FileHash .\Mu-onyx-sec-hob-UNVERIFIED.img -Algorithm SHA256
(Get-Item .\Mu-onyx-sec-hob-UNVERIFIED.img).Length   # 须 3645440
```
```bash
sha256sum Mu-onyx-sec-hob-UNVERIFIED.img   # 须等于上表
stat -c%s Mu-onyx-sec-hob-UNVERIFIED.img   # 须 3645440
```

## 5. 执行前预检清单（与执行包 §2 同口径，任一未勾不执行）

- [ ] P-05M 介质清场：零外接存储介质，仅登记数据线直连；
      窗口内不热插拔、不按键试探。
- [ ] P-06 电量 ≥50% 当日只读确认 + 稳定电源，线缆记录在案。
- [ ] P-07 设备基线：温度正常，Android 正常启动，
      触摸/显示/网络/USB 枚举身份复核记录（探针后对照）。
- [ ] P-08 操作者+记录者（或全程录像+主机日志降级明示），
      时段不受打扰，异常即停规则确认。
- [ ] 主机：platform-tools 版本已记录、驱动/udev 就绪、
      `fastboot devices` 单设备、SSH 通道验证通过、
      日志目录就绪。
- [ ] 载荷哈希/字节现场复算一致（§4）。

预检合成演练脚本 `scripts/probe-stage1-preflight-synth.py`
（自测 23/23）可先在主机上跑一遍流程，
真载荷只读复演不发设备指令。

## 6. 判读与回退摘要（详见执行包 §3–§5）

唯一设备动作三条：`fastboot devices`、
`fastboot getvar current-slot`（只读基线）、
`fastboot boot Mu-onyx-sec-hob-UNVERIFIED.img`（单次 RAM-only）。
不写分区、不切槽、不改 vbmeta/AVB、不重锁；
除此不发其他指令。观测窗口至自行回 Android/fastboot
或 180 s 上限先到者，检查点逐行记录（执行包 §4 表）。

判据：屏幕可辨认 DEBUG/BDS 文案=强信号；
USB 时间线+自行返回=中；`Booting OKAY`/纯色屏/时长=弱，
弱信号判 INCONCLUSIVE 不进第二段；Error/秒回判 FAIL
不重试；未登记启动项硬停。PASS 只允许申请第二段授权，
且须回 Android 只读复核无矛盾变化。

回退五步：等待观察（不延长、不重试）→正常重启回 Android
（人工长按在预案内）→fastboot 只读核对槽位/retry/基线
→停手上报→保电+官方售后。硬停：异常发热、重启循环、
EDL 类识别、槽位异常、哈希不符、Error 回执、
未登记启动项。永不选 `FFU Mode`/`Mass Storage Mode`。

残余风险不变：userdata 核心集未备份（用户已明示接受）、
整机零写未证、恢复骨干未成立，不承诺可恢复。
授权绑载荷哈希与设备状态，重大变化作废须重确认。

## 7. 补节：手机 DSH 只读审查适用项（2026-12-25 append，原文保留）

来源：手机 DSH 只读档独立审查本接入包摘要后提出的遗漏项；
以下只采与 onyx 适用的部分，Knox/FRP 与本机无关，不采。
本节为流程加固，不新增授权；与执行包冲突时以执行包为准，
现场不得临场扩权。

### 7.1 借机前置确认

- [ ] 电脑主人明确同意安装 platform-tools、USB 驱动、
      Tailscale 与 OpenSSH；确认非公司/学校受管设备，
      无策略禁止装驱动或开 SSH。
- [ ] 操作者有管理员权限（Windows 装驱动/OpenSSH 需要）；
      无管理员权限则换机，不绕过系统策略、不装来路不明的
      「免驱/一键」工具。
- [ ] Tailscale 用临时（ephemeral）授权入网，节点打专用
      tag，ACL 只放行 Muse 节点到该主机的 SSH 端口，
      不开放 tailnet 内其他互访；SSH 只认密钥、关密码
      （§3），登录前核对主机指纹。
- [ ] 事后清理清单（探针结束当天执行并记录）：删
      `authorized_keys` 中 Muse 公钥行、停 sshd、
      Tailscale 登出并在管理台删除该临时节点、删除载荷
      镜像与本地日志副本（证据原件按 §7.5 先归档再删）、
      卸载或保留 platform-tools/驱动由机主决定并记录。

### 7.2 本地中止权与断链规则

- 现场操作者保留无条件本地中止权：任何一步觉得不对，
  先停手，不等 Muse 回复；Muse 远程陪跑只是陪跑，
  不替代现场判断。
- SSH/Tailscale 在发出 `fastboot boot` 之前断链：
  自动中止本次执行，不凭记忆续跑；恢复连接后从预检
  清单（§5）重新逐项确认再议。
- 断链发生在 boot 已发出之后：现场按执行包观测窗口与
  回退五步独立处置（等待观察→正常重启→只读核对→
  停手上报），不重试、不补发指令；事后把本地日志与
  时间线补传 Muse 对账。

### 7.3 命令白名单与 dry-run

- 白名单外一律禁发，尤其 `flash`、`erase`、`format`、
  `set_active`、`flashing unlock/lock`、`oem` 类写命令
  与任何改 vbmeta/AVB/槽位的指令；主机终端只粘贴
  白名单内指令，逐条经现场确认后回车。
- 执行前 dry-run：先跑预检合成演练
  `scripts/probe-stage1-preflight-synth.py` 走通流程，
  再只读 `fastboot devices` 确认单设备；dry-run 不发
  `boot`、不进观测窗口。
- 只读基线建议补记 `fastboot getvar unlocked` 与
  `fastboot getvar anti`（连同既有 `current-slot`）：
  仅作现场记录与登记对照，不单独据此判锁状态或防回滚
  结论；若与执行包 §3「唯一三条指令」口径冲突，
  以执行包为准，未经授权记录修订不得现场加发。

### 7.4 USB 连接细节

- 数据线直连主机原生 USB 口，不经 hub/扩展坞/转接头
  （与 §0、P-05M 同口径）；用已知能传数据的线，
  充电线不算。
- 执行窗口内主机只连这一台手机：拔掉其他手机、U 盘、
  移动硬盘等 USB 存储与调试设备，避免 `fastboot devices`
  多设备误选；列出不止一个序列号即停。

### 7.5 证据链与留存

- P-08 记录者负责证据链：主机终端全程日志（含每条指令
  与回执、platform-tools 版本、载荷哈希复算输出）、
  屏幕录像或逐检查点照片、关键时刻时间戳
  （进 fastboot、发 boot、首个画面、回 Android）。
- 证据原件探针后当日传回 Muse VM 归档并算 SHA256
  登记；借机上的副本按 §7.1 清理，不在借机长期留存
  载荷与日志。留存期限随项目证据一并保留，
  不因「结果弱/失败」删证据。
- 判读只依据归档证据复核；证据缺失的检查点按未观测
  处理，不凭记忆补记为已见。

残余与授权口径不变：探针第一段已授权单次待主机执行、
第二段未授权（绑 UKI v4 哈希），NO-GO，UNVERIFIED 禁刷。
