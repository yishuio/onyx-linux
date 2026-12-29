# 首启失败单变量分析（2026-12-26）

> 主机侧只读分析，未上机、未改镜像。观察原文
> FIRSTBOOT_OBSERVATION_2026-12-26.md。原镜像
> SHA256 `19615453…cf6fd`（5,089,280 B）禁止重试；
> 禁切 B 槽、禁进 fastbootd。改版候选均为 UNVERIFIED，
> 执行须用户针对那一步重新签字。

## 1. 事实（实测）

- `fastboot boot` 发送 OKAY（0.294s），黑屏，无
  ONYX-BOOTI/内核横幅/INIT/诊断分页。
- 约 1 分钟后重新枚举 fastboot，current-slot a、
  slot-retry-count:a 4 不变、slot-successful:a yes。
- continue 交替 Load Error/成功，最终进桌面数据无损；
  B 槽损坏、fastbootd/recovery 闪屏循环为既有背景。
- 判定边界：只能定「发送成功、五阶段第一阶段未过」，
  不能定「ABL 拒绝」或「U-Boot 未运行」——控制台
  可见性本身从未在本机证明（见 §3 H4）。

## 2. 原镜像主机侧复核（本线实测解析）

| 字段 | 值 |
|---|---|
| magic / header_version / page_size | ANDROID! / 1 / 2048 |
| kernel_size / kernel_addr | 547,485 / 0x10008000 |
| ramdisk_size / ramdisk_addr | 4,538,368 / 0x11000000 |
| second_size / tags_addr / os_version | 0 / 0x10000100 / 0 |
| cmdline / extra_cmdline / name | 全空 |
| recovery_dtbo_size / header_size | 0 / 1648 |
| kernel 段 | gzip 流（解出 u-boot.bin 1,407,936 B，哈希与构建产物一致）+ 拼接 DTB 8,544 B（U-Boot 自有 DTB，非原厂 Android DTB） |
| ramdisk 段 | HKUB 容器（kernel/initrd/dtb/env 四条目，env 为偏移式） |

静态 19/19 只证组装自洽，不证 ABL 接受任一字段。

## 3. 假设排序（伊蕾娜优先序 + 本线时序证据）

### H1 header 世代与原厂链不匹配【优先怀疑】
原厂 Android 16 链为 boot v3/v4（kernel）+ init_boot
（ramdisk）+ vendor_boot v4（DTB）分体；Mu-Silicium
onyx.toml 亦为 header_version=4。v1 是 HakiOS 自述
口径（用户称有人复现，但本机无自有证据）。ABL 对
v1 可能：静默拒绝回 fastboot、或接受 kernel 而忽略
ramdisk 段（现代 ABL 从 init_boot 取 ramdisk 的
旁证见 UEFI_FEASIBILITY_PHASE1）、或按 v3+ 语义
误读字段。os_version=0/cmdline 空亦可能触发校验
分支。三种子情形外观相同（黑屏回 fastboot）。

### H2 kernel 载荷识别不匹配【优先怀疑】
gzip(U-Boot)+拼接 DTB 时，ARM64 Image header
（ARM\x64 magic/text_offset/image_size）在压缩流内，
ABL 若按未压缩 Image 校验段首即失败；若 ABL 做
gzip 解压，拼接 DTB 尾巴的处置（剥离/校验/合并
dtbo）未知。旁证冲突：HakiOS 声称此形态可跑；
UniXNU onyx 实测约束为 none（非 gzip）。本机
证据为零，不能裁决。

### H3 DTB 链不匹配【其次】
拼接的是 U-Boot 自有小 DTB（8,544 B），非原厂
Android DTB（运行时 FDT 846,401 B）。ABL 若校验
msm-id/board-id 或做 dtbo 合并，小 DTB 可能被拒
或合并失败；U-Boot 侧 x0 FDT 来源亦未证。

### H4 U-Boot 已运行但盲跑【本线新增，不可排除】
约 1 分钟回 fastboot 与 env 设计的兜底
`sleep 60; reset` 时序吻合：若 ABL 执行了 U-Boot、
但 ramdisk 被忽略（H1 子情形）或 prevbl 未填充，
四重非 0 检查失败 → echo ONYX-FAIL（无控制台
可见）→ sleep 60 → reset 回 fastboot。外观与
「ABL 直接拒绝」完全一致。ONYX-BOOTI/ONYX-FAIL
的输出通道（fb/串口）在本机从未证明可见，
故第一阶段判据本身有盲区。

### H5 落点地址被忽略/冲突
kernel_addr/ramdisk_addr/tags_addr 为 mkbootimg
旧式默认值（base 0x10000000）；现代 ABL 多自选
落点并经 chosen/prevbl 告知。地址字段本身大概率
不是主因，但 ramdisk 实际落点仍未回读关闭。

### H6 ROM 启动链缺陷（背景，非镜像主因）
continue 对原厂链亦交替 Load Error、B 槽损坏、
fastbootd 循环，说明槽位管理已有缺陷；它抬高
恢复成本，但不解释镜像为何未达第一阶段。

## 4. 改版单变量候选（一次只动一个，RAM-only，A 槽）

顺序按「信息量/风险」排，每步执行前用户签字，
失败即停并记录，不连试、不叠加变量。

| # | 单变量 | 保持不变 | 判据（过/不过说明什么） |
|---|---|---|---|
| V0 | U-Boot 默认 env bootcmd 改为仅 echo 标记 + sleep 60 + reset（烘进 kernel 段，不依赖 ramdisk/env 条目） | header v1、gzip+拼接 DTB、ramdisk 原样 | 见标记=ABL 执行 U-Boot 且控制台可见，问题在 ramdisk/prevbl/booti 段；仍黑屏约 1 分钟回 fastboot=H1/H2/H3 在 ABL 段（或控制台不可见，须 V0b 串口/USB 枚举旁证） |
| V1 | header v1→v4（mkbootimg v4 布局，payload 字节不变） | kernel/ramdisk 内容 | 过第一阶段=v1 世代为主因；同外观=H1 降级，转 V2 |
| V2 | kernel 段 gzip→none（U-Boot 原样+拼接 DTB） | header（取 V1 结果世代）、ramdisk | 过=H2 为主因；同外观=H2 降级，转 V3 |
| V3 | 拼接 DTB→原厂 Android DTB（vendor_boot 样本基底，只读提取） | 其余取前步结果 | 过=H3 为主因；同外观=回 H4/H5 深查 prevbl 与落点 |
| V4 | os_version/cmdline 填原厂值（仅当 V1–V3 全同外观时） | 其余不变 | 排除校验分支子情形 |

- V0 先行理由：不先分清「ABL 没跑」与「U-Boot
  盲跑」，V1–V3 的同外观结果无法归因，等于盲试。
- 每候选新哈希、静态验收重跑、观察模板同首启；
  同类连败 3 次止损换策略（既有口径）。
- 任一候选见 ONYX-BOOTI 后立即核 prevbl 基址，
  对不上停，不进 booti 后段。

## 5. 主机侧先行（不上机可做）

1. 原厂 boot/init_boot/vendor_boot 样本 header
   世代与字段离线审计（官方包样本，只读），与
   §2 表逐项 diff，定 V1 的 v4 字段取值依据。
2. V0 镜像组装 + 静态验收（UNVERIFIED），备好
   等签字，不预发电脑、不重试原哈希。
3. 控制台可见性旁证设计：USB 枚举变化/串口
   gadget 出现时刻与 sleep 60 时序对表。

## 6. 边界

零真机写入、未上机、未改记忆；避开 SSH 回填线。
研究包攒批带本篇。首启执行仍逐歩签字，
B 槽/fastbootd/原镜像重试三禁不变。
