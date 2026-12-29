# ONYX-LINUX stage1 busybox applet 清单审计（LG）

2026-12-24 并行线 LG，主机侧静态 + 合成。未碰设备、未改共享看板、
未改 stage1 脚本本体。检查器
[`scripts/check-stage1-applets.py`](../../scripts/check-stage1-applets.py)
（36 项全 PASS，SHA256 `2906e345…c27`）解析
[`onyx-stage1-init.sh`](../../nixos/stage1/onyx-stage1-init.sh) 与
[`onyx-usb-gadget.sh`](../../nixos/stage1/onyx-usb-gadget.sh)，
并在受限 PATH 下合成实跑 KX 函数块与 T6a/T6b 片段（init 本体
从不执行）。本机无 `nix`、无 `busybox`、无 `dropbear`（实测），
pin 内 busybox 实际 applet 集未求值、未构建，本文不宣称其包含
下表任何一项。

## 1. 实际调用清单（脚本实测）

init 外部命令 17 个，gadget 4 个（与 init 重叠 3 个）：

| 类 | 命令 | 用法要点 / busybox 配置面 |
|---|---|---|
| busybox applet 候选（init） | `mkdir`（含 `-p`）、`mount -t <fs>`、`cat`、`ls`、`grep -qE/-E`、`head -n`、`tr -d`、`cut -d`、`wc -c`、`cp`、`sleep`、`dmesg` | `grep -E` 需 EGREP 特性；`mount -t` 需 mount 特性集（proc/sysfs/devtmpfs/devpts/tmpfs/pstore/configfs 六种 fs 类型全靠内核，applet 只传类型串） |
| busybox applet 候选（KX 证据） | `sha256sum`、`od -An -tx1` | stage1 README 已登记「须含此二 applet」；`od` 的 `-A/-t` 组合须构建期实测，不能只查 applet 名存在 |
| busybox applet 候选（gadget） | `mount`、`mkdir -p`、`ln -sf`、`cat` | `ln -sf` 覆盖既有链接语义（接管路径不走此路） |
| 非 busybox | `dropbearkey`、`dropbear` | `pkgs.dropbear`，版本门 ≥2026.95（KF/EK 口径不变）；busybox 无此 applet |
| 非 busybox（或 busybox `ip`） | `ip addr add … dev`、`ip link set … up` | 设计稿二选一未定版：iproute2 精简集或 busybox `ip`（INITRAMFS_USB_DESIGN §1.4）；busybox `ip` 须 ADDRESS/LINK 特性，语法子集须实测 |
| ash 内建 | `echo`、`printf`、`test`/`[ ]`、`command -v`、`set`、`read`、`true`、`exec sh` | `echo/printf/test` 在 busybox 中同时是 applet，但 ash 内建优先，不依赖链接存在；`exec sh` 依赖 PATH 或 `/bin/sh` 可解析（见 §2） |

检查器以命令位 token 扫描兜底：脚本新增未登记命令时
`inventory:no-unlisted-command-tokens` 失败，迫使清单同步更新。

## 2. PATH 缺口（新发现，三项）

1. **两脚本从不设置 PATH。** 内核以 initramfs `/init` 启动时
   环境通常只有 `HOME`/`TERM`，PATH 取决于 busybox ash 编译期
   默认值——该默认值随构建配置而变，本项目未定版、未实测。
   全部 17+4 个裸命令名都押在这个未定版默认值上。
2. **dropbear 落点与调用形态不一致。** 接线设计
   （STAGE1_WIRING §4.1）把 dropbear/dropbearkey 放
   `/usr/sbin/`，init 以裸名调用；若 ash 默认 PATH 不含
   `/usr/sbin`，T6a 静默失败（见 §3）。KF 已登记「staging 须
   保证两者在 PATH 可解析并登记相对路径形态」，本线补实测面：
   当前脚本侧无任何保证。
3. **`ip` 不在接线 staging 表内。** §4.1 表有 busybox、dropbear、
   模块、固件，无 `ip`/iproute2 行；按表组装的镜像 T6b 必失败
   （软失败，见 §3），NCM 无地址、SSH 通道不存在但 S2 照常
   标记——主机侧会看到枚举成功却连不上，误诊风险高。

建议（集成线定版，本线不改脚本）：init 顶部显式
`PATH=/bin:/usr/bin:/sbin:/usr/sbin; export PATH`；staging 表补
`ip` 行并定版 busybox-ip vs iproute2；构建期断言
`busybox --list` ⊇ 上表 applet 集且 `od -An -tx1`/`grep -E`
冒烟通过（只查名不够）。

## 3. 缺失降级合成实测（受限 PATH）

| 缺失 | 实测行为 | 判定 |
|---|---|---|
| `sha256sum` | 清单哈希记 `UNAVAILABLE`，复制照常、`copy_ok=yes`、rc=0 | 显式降级，合格（KX 设计意图） |
| `od` | `dt_reg_hex=` **空串**，非 `MISSING`，无任何标记 | **弱降级**：与「属性存在但为空」不可区分，证据判读会误读；建议 `_kx_hex` 无 od 时输出 `UNAVAILABLE`（同 sha256sum 口径） |
| `dropbear`/`dropbearkey` | `|| true`/`|| log` 后继续，gadget 照常绑定枚举，无阶段标记 | **静默降级**：主机见枚举、无 SSH、无 S1-NOSSH 类标记可判读；建议失败时 `mark S1-NOSSH`（类比 S1-NOKEY/S1-NOUDC） |
| `ip` | 两行 `|| true` 后继续，`mark S2` 照常 | **静默降级**：同上，建议 S2 前校验地址已配或标记降级态 |

四项均为合成证据（假 PATH + 抽取片段），不证明真机行为；
但降级形态是脚本逻辑决定的，与硬件无关。

## 4. nixpkgs 配置线索与未关闭

- flake pin `b0447f79471269529c92a48bdf402ffc87ed515c`，无
  `flake.lock`；接线设计取 `pkgs.busybox` + applet 链接，
  静态/musl 变体未定版，aarch64 可用性/体积未实测（WIRING §7
  口径不变）。
- 本机无 nix，pin 内 busybox 版本、默认配置、applet 集、
  ash 默认 PATH 全部**未求值**；有 nix 后第一批断言应含：
  `busybox --list` 与 §1 表求交、`od/grep/ip` 语法冒烟、
  ELF machine=aarch64、静态/动态与 loader 闭包登记。
- 检查器未接入静态回归、未登记索引，留集成线；接入时
  36 项计数以实跑为准。
- 探针 NO-GO、UNVERIFIED 禁刷、dropbear T5 未关闭、
  L0 冻结均不变。本文不构成构建或上机授权。
