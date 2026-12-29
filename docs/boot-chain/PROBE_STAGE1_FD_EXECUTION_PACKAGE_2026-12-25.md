# 探针第一段 FD 执行包（2026-12-25，用户已授权，待主机）

> 状态：**已授权（仅第一段单次）、未执行、UNVERIFIED 禁刷**。
> 用户 2026-12-25 11:41 Asia/Shanghai 点选「接受 userdata 残余授权
> 探针第一段」：明示接受 userdata 核心集未备份残余，仅第一段单次，
> 第二段 UKI 另行授权。B 集已于同日加密上 Drive 私有（回读一致），
> 不再是残余。依据
> [PROBE_STAGE1_FD_AUTHORIZATION_2026-12-25.md](PROBE_STAGE1_FD_AUTHORIZATION_2026-12-25.md)、
> [PROBE_DAY_RUNBOOK.md](PROBE_DAY_RUNBOOK.md) §3/§5。
> **用户暂无电脑/U盘，执行待有主机时**；授权不因等待自动扩围，
> 载荷哈希变化或设备状态重大变化（刷第三方/改 GPT/建 ESP）授权作废须重确认。

## 1. 载荷校验（执行主机上先跑，不符即停）

文件：`artifacts/onyx-fd-sec-hob-UNVERIFIED/Mu-onyx-sec-hob-UNVERIFIED.img`
字节：3,645,440
SHA256：`64ae5dd9e4b6534b102c2341e9fd39c931c194827670e9072d5d60fbaf931178`
（2026-12-25 VM 侧复算一致；静态验收 ACCEPT_STATIC_ONLY 14/14，
只证打包结构，不证 ABL 接受或 UEFI 执行。）

```bash
sha256sum Mu-onyx-sec-hob-UNVERIFIED.img   # 须等于上表
stat -c%s Mu-onyx-sec-hob-UNVERIFIED.img   # 须 3645440
```

## 2. 现场勾选（任一未勾不执行）

- [ ] P-05M 介质清场：零外接存储介质，仅登记数据线直连主机；
      窗口内不热插拔、不按键试探；内部卷无 ESP/无 `\EFI\Microsoft\`
      登记假设仍成立。
- [ ] P-06 电量 ≥50% 当日只读确认 + 稳定电源，线缆记录在案。
- [ ] P-07 设备基线：温度正常，Android 正常启动，触摸/显示/网络/
      通话类/USB 枚举身份复核记录（探针后对照）。
- [ ] P-08 操作者+记录者（或全程录像+主机日志降级明示），
      时段不受打扰，异常即停规则确认。
- [ ] 主机 fastboot 工具版本、USB 枚举时间线与日志落盘就绪。
- [ ] 载荷哈希/字节现场复算一致（§1）。

## 3. 唯一设备动作

```bash
fastboot devices          # 只读确认单设备
fastboot getvar current-slot   # 只读基线记录
fastboot boot Mu-onyx-sec-hob-UNVERIFIED.img   # 单次 RAM-only
```

不写分区、不切槽、不改 vbmeta/AVB、不重锁；除上外不发其他指令。
观测窗口自启动起至自行回 Android/fastboot 或 180 s 上限先到者。

## 4. 观测记录表（检查点逐行，无变化也记）

| 时刻 | 屏幕原文/照片 | USB 枚举身份 | 主机日志 | 备注 |
|---|---|---|---|---|
| T0 启动 | | | | |
| +10 s | | | | |
| +30 s | | | | |
| +60 s | | | | |
| +90 s | | | | |
| +130 s | | | | |
| +180 s/返回 | | | | |
| 回 Android 后基线复核 | | | | |

判据（授权一页纸 §3）：屏幕可辨认 DEBUG/BDS 文案=强信号；
USB 时间线+自行返回组合=中；`Booting OKAY`/纯色屏/时长=弱，
弱信号判 INCONCLUSIVE 不进第二段；Error/秒回判 FAIL 不重试；
未登记启动项硬停。PASS 另须回 Android 只读复核无矛盾变化，
且 PASS 只允许申请第二段授权。

## 5. 回退五步与硬停

等待观察（不延长、不重试）→正常重启回 Android（人工长按在预案内）
→fastboot 只读核对槽位/retry/基线→停手上报→保电+官方售后。
硬停：异常发热、重启循环、EDL 类识别、槽位异常、哈希不符、
Error 回执、未登记启动项。永不选 `FFU Mode`/`Mass Storage Mode`。
任何写操作不在本授权内，另行逐项授权。

## 6. 残余风险（用户已明示接受）

userdata 核心集约 4.89 GiB 未备份（等 WiFi/USB）；R-033 retry 未知；
ramdisk/FDT 交接未知；观测/返回未知（GOP 未证、ResetSystem 可能
no-op、dead loop 靠长按）；整机零写未证（闭源 DXE/logfs 旁路未排除）；
恢复骨干未成立，不承诺可恢复。A 集 7/7+异地 Drive 加密快照+B 集
加密上云已备。
