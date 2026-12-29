# ONYX-LINUX stage1 PATH/降级标记修复（LK）

2026-12-24 并行线 LK，主机侧脚本修复 + 合成测试。关闭
[LG 审计](STAGE1_APPLETS_LG_2026-12-24.md) §2/§3 三项缺口。
未碰设备、未改共享看板、未构建、未上机；探针 NO-GO、
UNVERIFIED 禁刷、dropbear T5 未关闭、L0 冻结均不变。

## 1. 修复内容

| LG 缺口 | 修复 | 落点 |
|---|---|---|
| 两脚本从不设置 PATH，裸命令押 ash 编译期默认 | 顶部显式 `PATH=/bin:/usr/bin:/sbin:/usr/sbin` + `export PATH`，位于首个外部命令之前 | [`onyx-stage1-init.sh`](../../nixos/stage1/onyx-stage1-init.sh)、[`onyx-usb-gadget.sh`](../../nixos/stage1/onyx-usb-gadget.sh) |
| dropbear 在 `/usr/sbin`、裸名调用，默认 PATH 不含则静默失败 | 显式 PATH 含 `/usr/sbin`；另加缺失/启动失败标记（下行） | 同上 + [接线 §4.1](STAGE1_WIRING_2026-12-24.md) 落点对齐 |
| `ip` 不在 staging 表，按表组装 T6b 必静默无地址 | staging 表新增 `/bin/ip` 行：busybox `ip` applet 首选定版，构建期断言 ADDRESS/LINK 特性 + `addr add/show`、`link set` 语法冒烟，失败才换 iproute2 精简集（二选一、manifest 登记来源/哈希） | [接线 §4.1](STAGE1_WIRING_2026-12-24.md) |
| 无 `od` 时 DT hex 空串，与空属性不可区分 | `_kx_hex` 三分：文件缺失 `MISSING`、零长文件 `EMPTY`、`od`/`tr` 缺失或读失败 `UNAVAILABLE`（同 sha256sum 口径） | init KX 函数块 |
| 无 dropbear 静默降级（枚举可见、无 SSH、无标记） | `start_dropbear` 先查两二进制存在、host key 生成且非空、dropbear 启动 rc；失败 `log` + `mark S1-NOSSH` 后继续 gadget（ACM 诊断），不停车、不开无认证通道 | init LK 函数块 |
| 无 `ip` 静默降级（S2 照常标记） | `configure_ncm_address` 配址后以 `ip addr show` 输出回读校验 `172.16.42.1/24`（子串匹配，不依赖 `grep -F`）；`ip` 缺失/无 usb 接口/未验得地址均判失败。最终标记按通道状态分级：`S2` / `S2-NOIP` / `S2-NOSSH` / `S2-NOSSH-NOIP`，RAM-only 停留标记保留降级后缀（全通才 plain `S2-RAMONLY`），`$STATE/channel-status.txt` 记录 `ssh_ok/ip_ok` | init LK 函数块 + T6b |

回读校验语义细节：`ip addr add` 因地址已存在失败（EEXIST）但
回读验得地址时判成功；`add` 返回 0 但回读无地址（静默未配）
判失败。判定只认回读结果，不认 add/link 退出码。

## 2. 合成测试（实跑）

- [`scripts/check-stage1-applets.py`](../../scripts/check-stage1-applets.py)
  由 LG 36 项扩至 **47 项全 PASS**：PATH 断言反转为已修复态
  （含位于首个外部命令之前）、wiring 表含 `/bin/ip` 行、
  无 `od` → `hex=UNAVAILABLE`、空/缺失文件 → `EMPTY`/`MISSING`、
  抽取 LK 函数块以受限 PATH + 假 dropbear/ip 桩实跑：
  无 dropbear → rc1 + `mark S1-NOSSH` 且流程继续；dropbear
  正常 → rc0 无标记；dropbear 启动失败 → rc1 + `S1-NOSSH`；
  无 `ip` → 配址失败；`ip` 正常 → 回读成功；`ip` 静默未配
  → 回读失败；EEXIST 但地址在 → 成功；无 usb 接口 → 失败；
  `channel_marker` 四组合精确。init 本体从不执行。
- [`scripts/test-stage1-synthetic.py`](../../scripts/test-stage1-synthetic.py)
  **50 项全 PASS**（新增 6 项 LK 静态不变量；顺序不变量改为
  gadget 先于最终 `channel_marker` 标记）。该脚本已在静态
  回归内，LK 不变量随回归守卫；检查器本身仍未接入回归/
  索引，留集成线（KT 正在接线新自测，避免同文件并发）。

## 3. 边界与未关闭

- 合成证据只证明脚本逻辑（假 PATH/桩工具/假 net 树），不证明
  真机行为；pin 内 busybox 实际 applet 集、ash 行为、`ip`
  语法子集、dropbear aarch64 件仍未求值/未构建（LG §4 不变）。
  有 nix 后第一批断言仍须含 `busybox --list` 求交与
  `od -An -tx1`/`grep -E`/`ip addr` 语法冒烟——只查 applet
  名不够；`ip` 冒烟失败则按接线 §4.1 换 iproute2 精简集。
- `S1-NOSSH` 在 gadget 绑定前打出，经 `mark` 同步写
  `/dev/pmsg0` 阶段序列；最终降级 S2 标记与
  `channel-status.txt` 为停留态可判读面。gadget 组装失败
  仍为既有 `S1-GADGET-FAIL`（通常伴随无 usb 接口 →
  `S2-NOIP`），未扩面。
- staging 真实树仍不存在；`/bin/ip` 行是组装契约，不是已
  组装证据。索引/研究包登记待集成线。
