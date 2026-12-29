# 探针第一段 FD 授权一页纸（2026-12-25，待用户逐字授权）

> 状态：**未授权、NO-GO、UNVERIFIED 禁刷**。本文是授权前的拍板件，
> 不构成授权。依据 [PROBE_TWO_STAGE_P04_2026-12-25.md](PROBE_TWO_STAGE_P04_2026-12-25.md)
> §1/§3/§4、[PROBE_AUTHORIZATION_PACKAGE_2026-12-25.md](PROBE_AUTHORIZATION_PACKAGE_2026-12-25.md)
> §1/§5、[PROBE_DAY_RUNBOOK.md](PROBE_DAY_RUNBOOK.md) §3/§5。零上机验证。

## 1. 绑定载荷（现场复算，不符即停）

| 件 | 字节 | SHA256 |
|---|---|---|
| `artifacts/onyx-fd-sec-hob-UNVERIFIED/Mu-onyx-sec-hob-UNVERIFIED.img` | 3,645,440 | `64ae5dd9e4b6534b102c2341e9fd39c931c194827670e9072d5d60fbaf931178` |

2026-12-25 主机侧复算与登记一致。静态验收 `ACCEPT_STATIC_ONLY`
（14/14），只证打包结构，不证 ABL 接受或 UEFI 执行。
签名已于 2026-12-25 09:49 定版 (a) 保留 protected 表，本段不受影响。

## 2. 方式：RAM-only，单次

- 唯一设备动作：`fastboot boot` 类别单次临时启动上表 img，
  **不写任何分区、不切槽、不改 vbmeta/AVB、不重锁**；除此之外
  不发送任何其他设备指令。前后只读核对（基线/槽位/retry 对照）。
- **零外接存储介质**：仅登记数据线直连主机，窗口内不热插拔、
  不按键试探。内部卷无 ESP/无 `\EFI\Microsoft\` 为登记假设
  （M-P5），失效条款触发（刷第三方/改 GPT/建 ESP）本段作废。
- 现场前置（探针日只读确认）：电量 ≥50% + 稳定电源、设备基线
  功能正常、操作者+记录者（或录像降级明示）、主机日志与
  USB 枚举时间线全程记录。
- 观测窗口：自启动时刻起，至设备自行回 Android/fastboot 或
  **180 s** 上限先到者结束（runbook 草案值，未经本机验证）；
  检查点 T0/+10/+30/+60/+90/+130/+180 s 逐行记录，无变化也记。

## 3. 观测通道与判据

多通道互证，单一弱信号不算：

| 信号 | 强度 | 判读 |
|---|---|---|
| 屏幕出现本构建特有 DEBUG/checkpoint 文案或 BDS 菜单（照片/视频可辨认原文） | **强** | 执行到对应层级，PASS 候选 |
| USB 枚举消失/重现身份+时间戳、自行回 Android/fastboot 的时刻与路径，与预期模型一致且无硬停项 | 中（须组合） | PASS 候选 |
| 主机日志 `Booting OKAY` | 弱 | 只证 ABL 接受下载，**不证执行** |
| 均匀浅蓝/灰/黑屏、枚举时长、no-return | 弱 | INCONCLUSIVE（自刷新假象 R-040），**不进第二段** |
| Error 类回执，或 `Booting OKAY` 后秒回 fastboot 无执行信号 | — | FAIL（只否定本镜像本次），停，不重试 |
| 出现未登记启动项/卷标 | — | M-P5 假设存疑，硬停记录，不选不试探 |

SEC 标记走串口，onyx 真串口可用性未知，无串口输出不作负证据。
PASS 另须：回 Android 后只读复核与基线无矛盾变化。
第一段 PASS 只允许**申请**第二段授权，不自动进入。

## 4. 回退五步（runbook §5，不自创刷写步骤）

①等待观察（窗口/观察期预定版，不延长、不重试启动）→
②正常重启回 Android（人工长按在预案内）→
③fastboot 只读核对（槽位/retry/基线对照）→
④停手上报 → ⑤保电记录+官方售后。

硬停（任一即停，只允许回退与记录）：异常发热、重启循环、
EDL 类识别、槽位异常、哈希不符、Error 回执、未登记启动项。
任何写操作（线刷/切槽/刷回/改 vbmeta）不在本授权内，
须另行逐项授权。永不选 `FFU Mode` / `Mass Storage Mode`。

## 5. 残余风险（须用户明示接受，缺一不执行）

1. **★未齐**：B 集（persist/modemst1/2/fsg/fsc）仅哈希登记、
   内容用户侧加密备份未做；userdata 核心集约 4.89 GiB 内容未采
   （等 WiFi/USB）。A 集 7/7 整镜像+异地 Drive 加密快照已备，
   但若本段造成不可恢复损坏，B 集与 userdata 无备份可回。
   ——须明示接受，或先补齐再授权。
2. **P-16 / R-033**：`fastboot boot` 是否消耗槽位 retry、消耗
   几次、回 Android 后是否标记 successful，本机无证据，
   单次也可能不可逆消耗；禁止以切槽规避。
3. **P-17**：ramdisk/FDT 交接行为未知（本段不带 UKI，
   影响限于 FD 自身 DT 发布面）。
4. **P-18**：观测/返回未知——菜单/GOP 可见性未证、
   `ResetSystem` 可能 no-op、dead loop 可能长时间不返回，
   靠人工长按回退。
5. **整机零写未证**：BDS 变量预期只进 64 KiB RAM 仿真库
   （源码依据），闭源 DXE/logfs 旁路写面未排除；
   探针前后基线 diff 照常做。恢复骨干未成立、ARB 未知，
   不承诺可恢复。

## 6. 授权句式（用户逐字给出才生效，改一字须重确认）

> 我授权单次 RAM-only 探针第一段：对 Redmi Turbo 4 Pro（onyx）
> 以 `fastboot boot` 临时启动 `Mu-onyx-sec-hob-UNVERIFIED.img`
> （3,645,440 B，SHA256
> `64ae5dd9e4b6534b102c2341e9fd39c931c194827670e9072d5d60fbaf931178`），
> 零外接介质，观测窗口上限 180 s；不写分区、不切槽、不改
> vbmeta/AVB、不重锁。我明示接受残余风险：B 集内容与
> userdata 核心集尚未备份、R-033 retry 未知、ramdisk/FDT 与
> 观测/返回未知、整机零写未证。触发硬停条件即按回退五步停手，
> 任何写操作另行授权。本授权仅限本段单次，不含第二段 UKI。

授权前还须现场勾选：P-05M 介质清场（零外接核对）、P-06 电量、
P-07 基线、P-08 记录者。任一不满足，授权不执行。
