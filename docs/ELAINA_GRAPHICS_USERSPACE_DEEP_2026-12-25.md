# 伊蕾娜补线结论落盘：图形用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。图形用户态不进探针/L0 分级变更（GPU 硬件渲染 L0 OUT），不改 UKI v4 绑定、不阻塞真机三步。本文与既有 GPU/Mesa、显示/触控、simpledrm 等深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）图形用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 790 条目版为基准核对；只核查、未提交任何东西。已补输入用户态深查一线，与网络用户态、音频用户态维持三线并行。

## 1. 结论先行

- 【已验证（转达）】Mesa 26.3.3 为纯 bugfix 版，Adreno 825 不在 26.3（26.3.0 早于 A825 条目落地）。
- 【推断（转达）】A825 首个正式版为 Mesa 27.0，约 2027-02；回移植（backport）状态【查不到】，commit diff 直读【查不到】。
- 【已验证（转达）】A830 已在 26.3 维护线，gen8 核心稳定；【推断（转达）】A825 风险在条目参数本身。
- 【已验证（转达）】NixOS 26.11 的 Mesa 26.3.3 stock 无 A825；【推断（转达）】须 override/main，或等 27。
- 【推断（转达）】合成器首选 phoc/Phosh，KWin 二合一，mutter 作对照；瓶颈在 DPU/DSI/panel，不在合成器。
- 【已验证（转达）】onyx 2772×1280、120 Hz、LTPS；【推断（转达）】不按 LTPO 设计，固定 60/120。
- 【查不到（转达）】drm/msm Wayland 实机、DDIC、DSC、TE、mode、触控 IC 公开记录。
- 本地对照：本地 Mesa pin 26.3.3 无 825，overlay 草案已物化未接线（`nixos/overlays/mesa-onyx.nix` + 单文件 +28 行 backport patch，求值级验证），M0（选 A 最小适配赶 26.3.5 / 选 B 等 27）未定版、2027-02 前推进选 A；转达「首正式 27.0 约 2027-02、回移植查不到」与本地登记同向，不改变 M0 待拍板状态。面板本地已闭合（`mdss_dsi_o10u_42_02_0a_dsc_vid`、`panel_id=1`），DDIC/strap 未定版，转达「天马」说不采信、不作供应商认定；42 变体不得全型号硬编码。触控本地已定 NT38771 SPI + Xiaomi THP（SE4 GPI-only），不得称 IC 未知。GPU 硬件渲染 L0 OUT、kgsl 闭包完整、A825 firmware 无公开可再分发来源不变；显示不作探针判据。

## 2. Mesa / Freedreno / Turnip

- 【已验证（转达）】2026-04 时 A825 不在 Mesa devices，issue 点名；【源码依据（转达）】社区 a825_entry 现称用 Mesa MR 46716。
- 【已验证（转达）】社区 KGSL 路线宣称可用 ≠ msm 原生支持；disable_gmem 是否适用【查不到】，勿照搬。
- 【已验证（转达）】A830 properties/UBWC/KGSL 进 main，GMEM 花屏以 sysmem 绕；mainline 实测【查不到】。
- 【已验证（转达）】官方文档滞后，devices 表 + release notes 为权威；gen8 核心支持 ≠ 每型号支持。
- 【已验证（转达）】发行版 stock 含 A830、不含 A825。
- 【查不到（转达）】nixpkgs vulkanDrivers 默认是否含 freedreno（须核对）、A825/A830 msm 实测、GMEM 行为。
- 本地对照：本地 checker 实查 pin 内 86 条设备表无 825（FAIL 6/3），825 只在 mainline、无 27.x tag；overlay 草案 patches 基线 2→3、`mesonFlags` 逐字相等、drvPath 不同（预期 cache miss），未接线（flake/hosts/modules 零命中）。转达 MR 46716 与本地登记的 A825 条目 commit（955dffdd67，2026-11-27 落地 main、MR 46827，转达未本地复核）编号不同，不合并认定，M0 定版前以本地草案为准。KGSL 路线与本地 vendor kgsl 闭包（88 件）是两条路，不混同；`gen80600_gmu.bin` 本体在 vendor、供给未满足（R-070）不变。

## 3. 合成器与帧同步

- 【已验证（转达）】phoc（wlroots）移动向：scale/rotate、adaptive-sync 默认关、挖孔避让；SM8 实测【查不到】。
- 【已验证（转达）】KWin 共栈：scanout/overlay、分数缩放；simpledrm 黑屏是边界。
- 【已验证（转达）】GNOME Mobile 实验性，mutter scanout 成熟、分数缩放实验性。
- 【已验证（转达）】wlroots atomic + VRR；不解 shell/键盘问题；msm UBWC/TE/DSC 优化【查不到】。
- 【查不到（转达）】SM8735 MDSS/DPU/DSI catalog、UBWC；DCP 合入与适用性【查不到】；【推断（转达）】simpledrm 亮 ≠ modeset 通。
- 【推断（转达）】顺序：simpledrm 冒烟 → msm KMS → 再评合成器。
- 【已验证（转达）】libinput 校准矩阵；【推断（转达）】成败在 IC/DT/朝向，onyx IC 转达侧【查不到】。
- 【已验证（转达）】旋转分 panel/transform/触控三层；SSC 非 IIO 链断，【推断（转达）】传感器暴露【查不到】。
- 【推断（转达）】scale 2、逻辑宽 640 先整数缩放，分数缩放功耗对比【查不到】。
- 【已验证（转达）】atomic TEST_ONLY + vblank；direct scanout 触发、overlay 实际占用【推断（转达）】，功耗对比【查不到】。
- 本地对照：本地 framebuffer L0 IN（不带 msm_drm）、触控 L0 OUT/L1 预备（93 件闭包、运行时零验证，触控固件 tm/csot 选份只看 GPIO27 电平、未采）；合成器选型未立项，phoc 首选只登记。simpledrm/GOP 几何与交接条件本地未知，显示不作探针判据不变。传感器 SSC 链本地登记（sscrpcd/pd-mapper/adsprpcd、odm config 64 件，H-PD-2 BLOCKED），与转达同向。

## 4. 面板迁移与验收

- 【已验证（转达）】6.83 英寸 2772×1280、120 Hz、3840 Hz PWM、480 采样；【推断（转达）】2800 为旧口径。供应商「天马」为转达说法，本地不采信（见 §1）。
- 【源码依据（转达）】MiCode 入口不能确认 DDIC；【推断（转达）】双变体独立记录。
- 【推断（转达）】120 Hz 约 10.22 Gbit/s、DSC 8bpp 约 3.41，很可能 DSC/高 lane/双 DSI，但不能反推认定。
- 【已验证（转达）】LTPS、未宣称 LTPO，SoC 上限 ≠ 面板能力；刷新档/AOD【查不到】。
- 【已验证（转达）】command 模式 GRAM+TE、video 模式持续流，DDIC 决定；onyx mode/TE【查不到】。
- 【已验证（转达）】480/2560 为采样率非报点率；MT 语义正确可迁移，风险在 IC。
- 【推断（转达）】验收门：G0 GOP → G1 simpledrm 软件渲染 → G2 单面板 60 Hz → G3 DSC/TE/120 Hz → G4 双面板 → G5 触控 → G6 Mesa 钉 commit/GBM → G7 suspend/AOD/HDR 分开验收。
- 明确查不到（转达）：A825 diff/回移植、nixpkgs 默认、27 时间、实测、catalog、DCP、双面板、DDIC、mode、DSC、TE、触控、GOP、功耗。不宣称 LTPO、DSC 已掌握、双面板兼容、26.3 完整 A825。
- 本地对照：本地面板名含 `dsc_vid` 须按 DSC 路径核实、选供机制已明（ABL cmdline `msm_drm.dsi_display0=<节点名>:<configX>`，找不到不回退），DDIC/lane/TE/LTPO 未定版，先例不推断本机；splash 区直写已被本地证伪为非 scanout。验收门只登记不定版，suspend 默认禁用、AOD/HDR 未立项不变。
- 来源（转达，未本地复核原文）：docs.mesa3d.org（26.3.3/26.3.0 release notes、freedreno driver 页）、github.com/NixOS/nixpkgs PR 605889、mi.com POCO F7 specs 与 FAQ、pkgs.alpinelinux.org mesa-vulkan-freedreno、man.archlinux.org phoc.ini、en.wikipedia.org Plasma Mobile、wayland.freedesktop.org libinput、lore.kernel.org（触控帧同步、DPU DSC single-slice）、github.com/micode vendor_qcom_proprietary_display-devicetree、qualcomm.com Snapdragon 8s Gen 4 产品简报。
