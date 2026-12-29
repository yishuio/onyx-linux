# Mesa 825 最小适配（M0 选 A）接线与构建结果（2026-12-26）

用户 2026-12-26 00:23 Asia/Shanghai 批准按推荐执行。定版见
DECISION_LOG「2026-12-26 Mesa M0 选 A 定版」。证据等级：远端构建
实测，非真机验证；产物 UNVERIFIED、禁刷，探针 NO-GO 不变。
构建成功只证 Mesa 26.3.3 + 825 backport 补丁可在 aarch64 编译，
不证 Turnip 枚举/渲染，GPU 真机验证仍为后续门。

## 接线（不污染 minimal 基线）

- 新建 `nixos/modules/mesa-onyx-graphics.nix`（overlay +
  `hardware.graphics.enable=true` + `package=pkgs.mesa-onyx`）与
  独立 host `nixos/hosts/onyx-graphics/configuration.nix`
  （import onyx-minimal + graphics 模块，hostname 改
  onyx-graphics）；`flake.nix` 新增
  `nixosConfigurations.onyx-graphics`。onyx-minimal 配置零改动。
- 回滚：删 graphics host 对模块的 import 一行。
- 求值实测（便携 Nix 2.36.1，shim 环境）：onyx-graphics 断言
  1536/0，onyx-minimal 断言 1534/0（基线不变）；
  graphics.package drvPath
  `/nix/store/14c71gm1xdk0w8kb6xsklx1zjl9vshsw-mesa-26.3.3.drv`，
  与草案登记一致。

## 构建（nixbuild.net，未绑卡）

- 首试 `--builders` 路径失败：本地 tmpfs store 需先拉 257 paths /
  5.5 GiB unpacked 依赖，2 GiB tmpfs 写满（No space left），
  远端未真正开建，额度未耗。换路 `--store ssh-ng://eu.nixbuild.net
  --eval-store auto` 远程 store 直建，本地只送 .drv。
- 第一轮远程构建中途被 runtime 重启打断（日志
  `backups/mesa825-build-2026-12-26/run-remote-store.log` 前段），
  额度 25.0→23.5；核实中断后重跑同一构建，远端无部分缓存、
  从头重建，**EXIT 0**（2026-12-26 01:23–01:53 Asia/Shanghai，
  约 30 分钟）。
- outPath（主输出）
  `/nix/store/1dad559wk8gaxi9bdglc2g8ppja3acsl-mesa-26.3.3`，
  另有 cross_tools/debug/opencl/spirv2dxil 四输出。
- 额度：构建前 Free CPU hours left 25.0，中途查两次
  （23.5、23.5），构建后 **21.7**（两轮合计耗约 3.3 CPU 小时，
  含被打断一轮；Used last 30 days 显示 1.5 为结算口径差异，
  以 Free left 为准）。未过半、未绑卡。远端 Storage used
  9.31 GiB。
- 复现：`backups/mesa825-build-2026-12-26/run-remote-store.sh`
  （单挂载命名空间内种子 /nix tmpfs + shim + ssh config；
  HOME 与 flake 副本须放 tmpfs，workspace 写 xattr 会 EPERM）。

## 边界与残余

- pin 含 825 条目后删 backport 补丁（M0 A 路线约定）。
- Turnip 枚举、像素校验、kgsl/firmware 供给均为真机/后续门，
  本结果不折算任何门禁。三门不变，探针 NO-GO，UNVERIFIED 禁刷。
