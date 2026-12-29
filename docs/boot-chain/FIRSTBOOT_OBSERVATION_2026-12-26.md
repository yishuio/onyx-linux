# 首启观察记录（2026-12-26 17:17-17:23）

用户签字 go 后执行。镜像 firstboot boot.img 5,089,280 B，
SHA256 196154530769726631499c7f1657635fb1e526920511da16ac48427fc02cf6fd，
电脑侧 certutil 复核一致，槽位 a，电量约 68%。

## 观察

- fastboot boot 发送 OKAY（0.294s），屏幕黑屏，无 ONYX-BOOTI/
  内核横幅/INIT/诊断分页。
- 约 1 分钟后电脑侧 fastboot 重新枚举，current-slot a、
  slot-retry-count:a 4、slot-successful:a yes、电压 4055mV。
  判定：发送成功、执行未成立，五阶段第一阶段未过。
- continue 一次 FAILED Load Error；reboot 回 fastboot 亮屏；
  set_active a + reboot 后闪屏循环；再进 fastboot 后
  continue OKAY，成功进 Android 桌面。数据无损。
- 全程未写分区（set_active a 刷新启动控制记录除外）、
  未切 B 槽、未清数据。

## 背景与推断（区分证据等级）

- 实测：B 槽用户确认损坏无法进系统；fastbootd 与 recovery
  均闪屏循环；continue 成功/Load Error 交替；
  slot-retry-count 不变；unlocked/critical unlocked=true
  与 Android 属性 locked/green 并存。
- 推断：当前 ROM 启动链/槽位管理存在缺陷，可能是首启
  镜像未执行与恢复链异常的共同背景；镜像格式/落点/ABL
  交接问题不能排除，需主机侧单变量分析后改版再测。
- 禁止盲目重试同一镜像；禁止切 B 槽；禁止进 fastbootd。

## 恢复后界面黑屏（17:24-17:26）

进桌面后界面一度纯黑：手电筒快捷键可用、全面屏侧滑返回
提示在。ADB 抓状态：launcher 为 ResumedActivity，logcat
持续流动，mWakefulness 先 Asleep 后 Awake，display state ON、
60Hz、亮度约 0.159，screencap 有内容（645,667 B）。
SystemUI 侧有 mask_swap.xml binder 异常刷屏。
约 2 分钟后自行恢复正常页面。判定为 ROM/SystemUI 瞬态，
非系统死亡、非显示硬件故障。

用户补充（17:27）：界面纯黑此前已有，多发于系统刚重启后，
正常使用时偶尔也发生。属 ROM 既有缺陷，非本次测试引入。

用户更正（17:29）：界面黑屏不是 ROM 包原因，刷包初期没有；
怀疑 LSPosed 或 KernelSU 模块。排查方向转模块清单与
SystemUI ANR/mask_swap 异常关联。

## 修复结果（17:33-17:39）

- 用户确认重启闪屏始于尝试进 fastbootd 之前从未有过；
  fastboot erase misc 清 BCB 残留后正常重启不闪，修复成立。
- 界面黑屏用户确认系 FrozenX（此前已有）。禁用 FrozenX 后
  黑屏消失；用户需要该模块，摘除其 LSPosed SystemUI
  作用域、保留系统框架作用域后问题消失。
