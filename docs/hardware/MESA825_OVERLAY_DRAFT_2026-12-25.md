# Mesa 825 backport overlay 草案物化+求值（2026-12-25）

- 范围：主机侧。**M0 未定版**（A backport vs B 等 release 仍待用户拍板，见 GPU_PREP_2026-12-25 §4）；本文只把 A 路径草案物化到可求值形态，不接线、不构建、不碰设备。探针 NO-GO、UNVERIFIED 禁刷不变。

## 物化件

| 文件 | SHA256 |
|---|---|
| `nixos/overlays/patches/mesa-825-backport.patch`（1,339 B，单文件 +28 行） | `4231f677b5536137d92ce817158cbabe2bfc21404edeed2fb3d4912809a455f0`（与 DH 草案登记逐字一致） |
| `nixos/overlays/mesa-onyx.nix`（729 B） | `df04bfd98807bc7efe5270c3cf7d8f6e5d4508b2109b7d835c35f93c5e32588a` |

- overlay 形态：新属性名 `mesa-onyx = prev.mesa.overrideAttrs` 追加一件补丁，不覆盖 `mesa` 本身（差集可审计，mesa-onyx-draft §3）。
- 未接线实证：`flake.nix`/`hosts/`/`modules/` 内 `mesa-onyx` 零命中（grep rc=1），`onyx-minimal` 不受影响。

## 求值实测（便携 Nix 2.36.1 tmpfs 会话，aarch64-linux）

对 flake pin nixpkgs `b0447f79…` 手工套 overlay 求值，结果：

- `mesa-onyx.version` = 基线 `mesa.version` = **26.3.3**；
- patches：基线 2 件（opencl.patch + 一件 .diff），overlay 后恰多一件 `mesa-825-backport.patch`，无其他差集；
- `mesonFlagsEqual = true`（与基线逐字相等，零选项改动）；
- drvPath 不同（`14c71gm1…-mesa-26.3.3.drv` vs 基线 `p9yr9q2y…`），符合预期 cache miss 形态；
- `scripts/check-turnip-id.py --self-test` 10/10 PASS（工具自检；补丁后源码 checker 已于 DH/KJ 实跑 PASS_STATIC_ONLY 9/0 + codegen/C 实测，本文不重复）。

边界：求值只证差集形态，不证 Mesa 能构建（aarch64 builder 缺位）、不证 Turnip 枚举/渲染；属性组等价性残余（DH §4）不变，G2 像素校验判定。

## M0 定版后的接线（未执行）

- 选 A：DECISION_LOG 明示后，桌面 host 配置引用 overlay 并显式指向 `mesa-onyx`，走 L-build-proof/full 与 DP §7 验收；pin 含条目后删补丁。
- 选 B：删除/归档本草案两件，等含 825 的 release 整 pin 升级。
