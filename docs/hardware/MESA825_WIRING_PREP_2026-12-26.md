# Mesa 825 最小适配（A 路线）接线准备（2026-12-26）

- 范围：主机侧准备。**未接线、未构建、未改 flake.lock、未碰设备。**
  依据 `MESA825_OVERLAY_DRAFT_2026-12-25.md` 与
  `nixos/overlays/mesa-onyx.nix` 草案。M0（A backport vs B 等
  release）仍未定版；本文只评估 A 路线接线影响面并备可逆草案，
  不构成选 A。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变。
- 与 builder 首验的关系：首验基线 toplevel drvPath
  `/nix/store/0kbljdxgsyxpccj6xkv2x213ngmx17yr-nixos-system-onyx-minimal-27.05.20261223.b0447f7.drv`
  对应**未接线**的 onyx-minimal。任何接线后的 drvPath 都不得与
  该基线混淆、不得冒充首验对象；接线若在首验完成前落地，
  首验对账即失效。故接线时点必须在首验对账完成之后。

## 现状实测（2026-12-26，便携 Nix 2.36.1 tmpfs 会话）

方法：`extendModules` 在内存里叠加模块求值，工作树零改动
（flake 副本在 /tmp 求值，`--no-write-lock-file`）。flake.lock
SHA256 `4495f180…65f`、overlay `df04bfd9…88a`、补丁
`4231f677…5f0` 均与草案登记一致；`flake.nix`/`hosts/`/
`modules/` 内 `mesa-onyx` 零命中，未接线属实。

| 变体 | 断言总数/失败 | 警告 | hardware.graphics.enable | kernelParams |
|---|---|---|---|---|
| 基线 onyx-minimal | 1534 / 0 | 2 | false | `console=tty0 printk.time=1 root=fstab loglevel=7 lsm=bpf` |
| 仅叠 overlay（无消费者） | 1534 / 0 | 2 | false | 同左 |
| overlay + graphics 接线 | 1536 / 0 | 2 | true | 同左 |

- overlay 差集复验：`mesa-onyx.version` = 26.3.3，patches
  2→3 件，`mesonFlags` 与基线逐字相等；mesa drvPath
  `p9yr9q2y…-mesa-26.3.3.drv` vs mesa-onyx
  `14c71gm1…-mesa-26.3.3.drv`，与草案登记一致（cache miss
  形态，构建须走 aarch64 builder）。
- toplevel drvPath 本会话未取得：求值在写 .drv 处
  `Operation not permitted`（既有 xattr 写失败同族，见
  NIXOS_MINIMAL_EVAL_RECHECK_2026-12-25）。下文对 drvPath 的
  判断是构造推理，不是实测，落地时须在 builder 上前后对账。

## 影响面评估

onyx-minimal 是 console 系统（systemd+SSH+USB gadget，无桌面），
`hardware.graphics.enable=false`，mesa 不在其闭包内。两种接法
影响完全不同：

1. **仅叠 overlay、无消费者**：断言/警告/kernelParams 实测
   零变化。构造上未被引用的 `mesa-onyx` 属性不进入 toplevel
   闭包，toplevel drvPath 应不变——但未实测，不得据此宣称
   与首验基线等价。此接法对 minimal 无任何功能收益，只是把
   草案挂进配置，徒增「已接线」误读风险。
2. **graphics 真接线**（`hardware.graphics.enable=true` +
   `package=pkgs.mesa-onyx`）：断言 1534→1536（graphics 模块
   新增 2 条，失败 0），mesa-onyx 进入系统闭包，toplevel
   drvPath **必然改变**，与首验基线不再可比；构建量新增
   Mesa 全量 aarch64 编译（cache miss），吃 builder 额度；
   且 GPU 硬件渲染在 L0 冻结为 OUT，minimal 阶段无消费者
   验证 Turnip 枚举/渲染，接了也证不了什么。

## 可逆接线草案（未执行，M0 选 A 且首验对账后才可用）

不接进 onyx-minimal；新建独立模块，由未来的桌面/graphics
host 显式 import，minimal 永不引用：

```nix
# nixos/modules/mesa-onyx-graphics.nix（草案，未创建）
{ pkgs, ... }:
{
  nixpkgs.overlays = [ (import ../overlays/mesa-onyx.nix) ];
  hardware.graphics.enable = true;
  hardware.graphics.package = pkgs.mesa-onyx;
}
```

- 回滚：host 配置删掉该模块的 import 一行即完全回退；
  overlay 草案两件（`mesa-onyx.nix` + 补丁）保留待 pin
  含 825 后删除。回滚后须复跑断言（应回 1534/0 若 host
  其余不变）并对账 drvPath 回到接线前登记值。
- 接线验收（届时）：断言失败 0、graphics.package drvPath
  = `14c71gm1…`、构建走 builder 且额度单独登记、产物仍
  UNVERIFIED；Turnip 枚举/像素校验等真机门，不以构建
  成功冒充 GPU 可用。

## 建议

**现在不接。** 理由：M0 未定版（草案文件头明示定版前不得
接线）；builder 首验基线对账未完成，接线会污染基线；
minimal 无 graphics 消费者，接线零收益且真接法必然改
toplevel drvPath 并消耗构建额度。时点：首验对账完成 +
M0 选 A 落 DECISION_LOG 后，按上文独立模块草案接进
graphics host，不进 onyx-minimal。
