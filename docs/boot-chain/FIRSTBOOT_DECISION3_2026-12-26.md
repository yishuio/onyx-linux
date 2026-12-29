# 首启决策包一页（第三版，2026-12-26）

> supersede `FIRSTBOOT_DECISION2_2026-12-26.md`
> （旧版不改不删）。主机侧材料，未上机执行；全部产物
> UNVERIFIED 禁刷。首启执行仍等用户针对那一步明确确认，
> 未签不执行；本文不构成授权。用户 2026-12-26 15:24
> 决定首启先放着、继续主机侧，本版不改变该决定。

## 结论一句

组装就绪、证据再厚一层（解锁/回滚索引定版、QEMU
OpenSSH 登录通），**执行仍 no-go**；新增硬约束：
**B 槽损坏、禁止切槽、只走 A 槽，禁止再进 fastbootd**。
首启观察内仍只剩 ABL 落点 prevbl 回读单点复核；
framebuffer 借用值仍是已知放行。

## 自第二版以来的增量（证据等级）

- **深度模式复查定版**（2026-12-26 17:02，用户插线，
  fastboot 只读，见 `FULL_COLLECT_2026-12-26.md`）：
  getvar all 与上午包逐项一致；`oem device-info`
  Device unlocked=true、critical unlocked=true、
  Verity mode=true，A6 解锁状态关闭（Android 侧
  locked/green 为属性伪装口径）；current-slot a，
  anti=1，max-download-size 805,306,368 B。
- **回滚索引定版，A5 关闭**：fastboot 变量不暴露、
  fetch 不支持，回 Android 后 root 只读 vbmeta 头
  解析：vbmeta_a/b rollback_index=0、flags=1；
  vbmeta_system_a/b rollback_index=1769904000
  （对应安全补丁级别 2026-02-01）、flags=0。
  overlayfs 22 条挂载尾巴一并关闭。
- **B 槽损坏（用户确认）**：B 槽本身无法进系统。
  后续任何切槽动作禁止（不 set_active、不切槽
  测试、不以 B 槽作回滚落点），首启与全部测试
  只走 A 槽。A/B 双槽回滚假设作废，恢复只靠
  RAM-only 不写分区 + 官方包骨干（仍未成立，
  不得承诺刷官方包即可恢复）。
- **fastbootd 教训**：`fastboot reboot fastboot`
  后闪屏循环，normal reboot 与 reboot recovery
  均未恢复，`fastboot continue` 成功进桌面；
  当前槽始终 a，slot-retry-count:a 未变。
  后续禁止再进 fastbootd；若再现闪屏循环，
  优先 `fastboot continue`，不要反复 reboot
  试错、不要切槽。恢复后 magpie/Termux 通道
  需手动拉起（tailscaled+sshd），已验证恢复。
- **QEMU OpenSSH 登录 PASS**（主机 QEMU，
  `ROOTFS_SSH2_QEMU_2026-12-26.md`）：toplevel
  sshd 公钥登录两次成功（uid=1000 wheel，
  sudo 得 root），主因是冒烟内核缺
  FILE_LOCKING/POSIX_TIMERS/HIGH_RES_TIMERS/
  POSIX_MQUEUE/FANOTIFY 五项，补后 881 =y 通；
  shadow `!` 锁定账号必须 UsePAM yes。
  只证明主机 QEMU，不证明真机；五项回填真机
  变体 config 由并行线处理中，回填验收完成前
  首启镜像不得宣称含 SSH 修复。
- 二版增量不变：live tree 实测组装 5,089,280 B
  验收 19/19、补采二装配判别关闭、QEMU systemd
  Multi-User、合并内核不进首启、configfs gadget
  属第二阶段。

## go/no-go 勾选（执行前逐项打勾）

- [ ] 用户针对首启执行那一步明确确认（签字栏 go）
- [ ] 整镜像哈希与清单一致（首启镜像 SHA256 见签字栏）
- [ ] 静态验收 19/19、布局验算 SAFE 复核过
- [ ] 当前槽确认为 a；全程不切槽、不进 fastbootd
- [ ] 观察分工：操作者/记录者/拍照者、窗口时段
- [ ] 回滚路径确认（见下）、硬件强制重启方式确认
- [ ] 已知放行知情：framebuffer 借用、ITS 省略、
      maxcpus=1、USB 未开、watchdog 未知、fbcon/字体校准
- [ ] UFS 步不在本次范围（时钟链签字未签，不执行）

任一未勾 = no-go，停在组装就绪，不上机。

## 观察判据与回滚

- 五阶段看：ONYX-BOOTI 回读（prevbl 基址单点复核布局，
  对不上立即停）→ 内核横幅 → INIT-START → 诊断分页 →
  INIT-DONE 循环。黑屏不等于死机，纯色不作 PASS；
  simpledrm 非判据，以 init 串口/分页为准。
- 全程 RAM-only 不写分区、不切槽、不进 fastbootd；
  出现写分区提示、回 Android 异常、数据完整性
  疑问立即停。
- 回滚：优先等 U-Boot 兜底 sleep 60 reset 回 Android
  （A 槽）；闪屏循环优先 `fastboot continue`；
  失败单变量回滚上一成功哈希；同类连败 3 次
  止损换策略。B 槽不作任何回滚落点。
- 超时口径：60/60/120 与 5 分钟观察窗（既有设计）。

## 签字栏

go / no-go（圈一）　签字人＿＿＿＿　日期＿＿＿＿
首启整镜像 SHA256＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿
备注（放行项/窗口）＿＿＿＿＿＿＿＿＿＿＿＿＿＿

## 未关闭

- ABL 落点 prevbl 回读（首启观察内关闭）、framebuffer
  借用、fbcon/watchdog/字体校准、恢复骨干未成立、
  SSH 五项回填真机变体验收（并行线）。
- 已关闭（本版）：A5 回滚索引、A6 解锁状态、
  overlayfs 尾巴、QEMU OpenSSH 登录。
- 全部产物 UNVERIFIED 禁刷；研究包攒批，本次未重打包。
