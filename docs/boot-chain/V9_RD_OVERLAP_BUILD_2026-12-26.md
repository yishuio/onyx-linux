# V9 RD/OS 重叠修复构建（2026-12-26）

> 主机侧构建，零真机操作。产物 UNVERIFIED 禁刷；
> 上机须用户针对 RAM-only 一次明确确认，由主会话协调。
> 三禁不变：原镜像/V0–V8 不重试、不切 B 槽、不进
> fastbootd；vbmeta flags=3 禁区不变。目标始终
> NixOS，hakios 仅借启动入口解包命令名。
> 输入：`V8_OBSERVATION_2026-12-26.md` 与用户
> 19:33 照片（屏幕文字部分）：logo、scsi scan
> SKhynix HN8T271EJKX152 六 LUN、hakios
> kernel/initrd/dtb skipped、environment 253 bytes、
> V8-LOAD-OK、绿色 `===ONYX-V8-BOOTI===`×3、
> Moving Image 一行、ERROR: RD image overlaps
> OS image、红色标记模糊。

## V8 结果定案

v1+gzip 下 ABL 写了 /chosen initrd 地址：
hakios load 成功、offsets+prevbl 四重检查全过、
booti 已执行。唯一卡点是 booti 的 RD/OS
重叠检查拒绝（真机实测+照片）。卡点从加载段
推进到布局段；header/gzip/DTB 组合不再动。

## 重叠复算（主机实测+源码依据）

HKUB（V8 ramdisk，主机解析，CRC 四条目全对）：

| 条目 | offset | 大小 | 终点 |
|---|---|---|---|
| kernel | 0x1000 | 0x334808（3,360,776） | 0x335808 |
| initrd | 0x381000 | 0xd001b（851,995） | 0x45101b |
| dtb | 0x452000 | 0xe86（3,718） | 0x452e86 |
| env | 0x453000 | 253 | 0x4530fd |

kernel ARM64 头：text_offset=0、
image_size=0x380000、flags=0xa（bit3 置位，
2MiB 对齐基址可任意放置）、magic ARMd。
关键恒等式：initrd offset 0x381000 =
kernel offset 0x1000 + image_size 0x380000，
即 initrd 紧贴 kernel 展开终点、零余量
（hkub-pack 布局规则只预留 image_size）。

bootcmd 地址公式：`a=p+k, b=p+n, c=p+d`
（p=prevbl_initrd_start_addr，k/n/d 为 env
offsets），`booti ${a} ${b}:${linux_initrd_size} ${c}`。

U-Boot v2026.07 源码（本地隔离构建树
`backups/uboot-mainline-2026-12-26/build/u-boot-src`）：

- `arch/arm/lib/image.c booti_setup`：flags
  bit3 置位且非 force_reloc 时
  `dst = image - text_offset`，
  `relocated_addr = ALIGN(dst, SZ_2M) + text_offset`。
  本例 text_offset=0，故搬移目标 =
  kernel 源地址 2MiB **向上**对齐。
- `cmd/booti.c booti_start`：relocated≠源时打印
  `Moving Image from … to …, end=relocated+image_size`，
  memmove image_size 字节；OS 区间 =
  [relocated, relocated+image_size)。
- `boot/bootm.c check_overlap`：RD 起点落在
  OS 区间内即打印
  `ERROR: RD image overlaps OS image (OS=%lx..%lx)`
  并返回 -EXDEV，booti 随之返回（走
  BOOTI-RETURNED 红标记 sleep 115，与照片
  红色标记位置吻合）。

代入：RD 起点 = prevbl+0x381000 =
kernel 源+0x380000；OS 终点 =
ALIGN(源,2MiB)+0x380000。故
**重叠量 = ALIGN(源,2MiB) − 源 ∈ [0, 2MiB)**，
与 ABL 把 ramdisk 放哪无关；源恰 2MiB 对齐
时才为 0。V8 布局零余量，此重叠结构性必现
（除非源恰对齐）。

照片地址读数（存疑位标注）：Moving from
0xb7bac000(?) to 0xb7c00000。按公式目标
0xb7c00000 恰为 2MiB 对齐、源在其下方
2MiB 窗内，自洽。end 应为
0xb7c00000+0x380000=0xb7f80000；主会话
初读 0xb7f60000(?) 与 image_size 不符，
判为照片误读（6/8 形近），以公式为准。
若源=0xb7bac000，则 prevbl=0xb7bab000、
V8 RD 起点=0xb7f2c000、OS 终点=0xb7f80000、
重叠 0x54000（344,064 B）。源地址末位
不确定不影响结论：重叠量只取决于对齐间隙，
上界 <2MiB。

附带源码观察：FDT 重叠检查
`check_overlap("FDT", ft_addr, ft_len, …)`
把长度当终点传入，实际不触发；且 DTB 在
initrd 之后、本就不在 OS 区间。非本轮变量。

## 单变量修复

对照基线 **V8**。唯一变量：HKUB 内部布局
kernel 槽与 initrd 之间 **+0x300000 padding**
（initrd/dtb/env offset 同步 +0x300000，
条目本体逐字节不变，env 由新 offset 重新
生成、CRC 重算）。header v1/page2048、地址
字段、os_version/cmdline、gzip(U-Boot)+原厂
DTB 拼接不变；bootcmd 逻辑与时长编码不变
（sleep 40/55/70/85/100/115、标记×3、红/绿
ANSI），标记 V8→V9。

余量证明：RD−OS终点 =
padding − 对齐间隙 > 0x300000−0x200000 =
0x100000，即任何 ABL 放置下 RD 起点至少
高出 OS 终点 1MiB（不含等号边界）。ramdisk
变大可能使 prevbl 移位，公式对任意源地址
成立，不依赖照片读数。

新布局：kernel 0x1000、initrd 0x681000、
dtb 0x752000、env 0x753000（env 仍 253 B，
offset 十六进制位数不变）；ramdisk
4,538,368 → 7,684,096 B；整镜像
6,045,696 → 9,191,424 B（kernel 段 gzip
因标记改名 539,006 → 539,007 B，布局派生）。

## 产物

| 件 | 大小 | SHA256 |
|---|---|---|
| boot-v9-rd-overlap-UNVERIFIED.img | 9,191,424 B | `bffc91d1f746ec358bc4a77edcea258b87acb2c8aa3bc8cfbad5d40ebfb4b6e3` |
| kernel 段（gzip+原厂 DTB） | 1,505,269 B | `35ee8e059850e72cded9ee4afe4c9a2762aba2491845c6bac529f0e3cda8af4e` |
| ramdisk HKUB（+3MiB pad） | 7,684,096 B | `63da3d6755836e0d7e4fd5a076ab0721a159559228d05adb2ebecfbeb25be190` |
| u-boot-v9.bin（解压后） | 1,407,936 B | `83598c4e05c08d1383d88c9af1e4b6d6fcd5ca14732164ca40d7f6c2cab637cd` |

路径 `artifacts/v9-rd-overlap-20261226-UNVERIFIED/`
（镜像、build-v9.py、build.log、manifest.json、
kernel/ramdisk 段、u-boot-v9.bin(.gz)、
hkub-env-v9.txt）。静态验收 19/19，含
hkub-crc32-all、hkub-bodies-identical-v8
（initrd 解压含 ONYX-FIRSTBOOT-INIT-START）、
rd-os-margin-floor-1MiB；另以
`scripts/hkub-pack.py --verify` 独立验容器
全 PASS。静态验收只证组装自洽与余量算术，
不证内核能跑。

## 上机判读表（RAM-only 一次，不需读小字）

用户只报：总时长、末尾标记颜色、有无
横幅/持续滚动。时长档沿 V8。

| 现象 | 判读 | 说明 |
|---|---|---|
| 横幅 ONYX-FIRSTBOOT-INIT-START 或持续滚动、>150 s 不 reset | **内核已跳** | booti 交接成立，转内核/init 阶段；手动重启恢复 |
| 绿 BOOTI 后红标记，约 115–125 s | BOOTI-RETURNED | booti 仍返回：若仍 overlaps 字样=padding 不足或地址公式另有问题（与算术矛盾，先核照片地址）；其他错误见下 |
| 约 40–50 s 红 | LOAD-FAIL | 与 V8 矛盾的新现象（ramdisk 变大影响 ABL 放置/上限？），记录时序不重试 |
| 约 55–95 s 红 | offset 为 0 | 同上，新现象 |
| 约 100–110 s 红 | PREVBL 缺失 | 同上，新现象 |
| 黑屏无 logo | 新现象 | V8 同组合已证 logo+日志，黑屏说明 ramdisk 尺寸改变了 ABL 路径，记录不重试 |

其他 booti 错误分类（源码依据，照片若能
辨认关键词）：`Bad Linux ARM64 Image magic!`
=kernel 本体损坏/地址错；`Failed to allocate
memory for the image` =LMB 分配失败（保留区
冲突）；`Ramdisk image is corrupt or invalid`
=initrd 地址/大小解析问题；`Could not find a
valid device tree` =DTB 地址问题；无错误行
直接黑屏/重启=已跳内核后早期挂死（查
earlycon/DTB/bootargs，非布局问题）。

研究包攒批带本篇（镜像本体不入包，沿既有
排除口径；照片只记屏幕文字结论）。
