# 探针第一段主机侧预检合成演练（2026-12-25）

性质：主机侧合成演练，**未碰设备、未调用 fastboot/adb**；设备侧输入
全为合成字典。依据
[PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md](PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md)
（`c222df53…15e5f`）§1/§2/§4。探针第一段已授权待主机执行，
本演练不改变授权范围、不构成执行。

## 演练件

`scripts/probe-stage1-preflight-synth.py`（`e1a675c9…f0ea`）：
预检门 `preflight()` + 观测判读 `verdict()` + 自测，23/23 PASS。

预检门（任一失败即 NO-GO）：载荷 SHA256/字节与登记一致
（3,645,440 B，`64ae5dd9…31178`）、P-05M 零外接、P-06 电量 ≥50%、
P-07 基线、P-08 操作者+记录者、fastboot 单设备、槽位可读、
指令清单恰为授权三条（多一条 `flash` 即拦）、设备状态无重大变化
（变化则授权作废须重确认）。

判读（执行包 §4）：强信号（屏幕 BDS/DEBUG 文案）+自行返回+回
Android 基线复核无矛盾 → PASS（只允许申请第二段授权）；中信号
（USB 时间线+自行返回+复核）→ 交评审；弱信号（`Booting OKAY`/
纯色屏/时长）或强信号缺复核 → INCONCLUSIVE 不进第二段；
Error/秒回 → FAIL 不重试（覆盖强信号）；未登记启动项/硬停条件
→ HARD_STOP，永不选 FFU/Mass Storage。

## 实跑证据（文件级）

- 合成场景 19/19：全绿 GO、电量 50 边界 GO、10 类单项失败全拦、
  额外刷写指令拦、强/中/弱/Error/硬停判读与执行包一致。
- 真载荷只读复演 4/4：img 字节与 SHA256 复算与登记一致，
  acceptance `ACCEPT_STATIC_ONLY` 14/14。

## 边界与残余

只证预检/判读逻辑与登记口径自洽；不证 ABL 接受、UEFI 执行、
GOP 观测或返回路径。现场仍须在执行主机复算哈希并逐项勾
P-05M/06/07/08；用户暂无电脑/U盘，执行待有主机。NO-GO（未执行）、
UNVERIFIED 禁刷不变；第二段 UKI 未授权，须绑 v4 哈希另行申请。
