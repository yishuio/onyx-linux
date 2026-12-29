# ONYX-LINUX 桌面阶段前置条件：GNOME 与 KDE Plasma 对比

- 设备：Redmi Turbo 4 Pro（`onyx`，Qualcomm SM8735，Adreno 825，16 GB RAM，OLED 1280×2772 `<panel-cell-id>`，Novatek NT38771 SPI + Xiaomi THP）
- 日期：2026-12-24（Asia/Shanghai）；本文全部外部来源访问日期均为 2026-12-24
- 范围：公开免费、只读文本研究。**未接触设备，未运行克隆代码，未构建，未下载大固件，未分享私人信息。** 本文只新增本文件，不修改既有报告。
- 前置阅读：`../hardware/PANEL_TOUCH_DEEPDIVE.md`、`NIXOS_MINIMAL_DESIGN.md`（尤其 §7）、`../hardware/DRIVER_FEASIBILITY_PHASE2.md` §2.1/§2.2/§2.3/§2.7/§2.9/§2.11/§3、`../../RESEARCH_INDEX.md`。
- 证据分级（与既有报告统一）：`已验证（本项目）`（交接包只读枚举，枚举 ≠ 功能验证）/ `已验证（第三方）`（公开记录的真机结果，本项目未复现）/ `源码依据`（公开源码/文档核对）/ `理论兼容`（同核/同协议/同框架推导）/ `未知`（无足够证据）。内存数字另标 `估算`，不是 onyx 实测。

## 0. 核心结论（先读）

1. **先试 GNOME（Mutter），KDE Plasma（KWin）作第二候选。** 理由不是桌面偏好，而是证据链：同 SoC 的 yupei 已在厂商 `msm_drm` + Turnip(KGSL) + Zink 上实证 GNOME/Mutter 硬件渲染，并已踩过 GBM 10 bpc plane、背光 gamma 等坑（`已验证（第三方）`，第二阶段报告 §2.1/§2.2）；KWin 在 SM8735 厂商栈上无同等公开实证。GNOME 内置屏幕键盘与触摸手势也少一个外部组件。KDE 的优势在分数缩放粒度、可配置性与 Plasma Mobile/plasma-keyboard 生态，适合在 KMS/GPU/触摸三门通过后做对照，而不是首个探针。
2. **桌面选择不是当前瓶颈。** 两者共同卡在同一组前置条件：厂商 `msm_drm` 在 onyx 上 modeset、GBM/EGL buffer 格式与 Turnip(KGSL) 配合、NT38771 THP 解码产出标准 evdev 多点事件。三者任一未过，换桌面解决不了问题。
3. **门禁顺序固定为：KMS modeset → GPU 加速 → 触摸 → 音频 → 电源（桌面整合）→ 挂起。** 例外只有一条安全底线：电量/电压可读 + battery-guard 低电保护属于 L0 最小系统前置（第二阶段报告 §3），不随桌面电源门后置；后置的是 upower 展示、亮度滑杆、充电状态整合等桌面层功能。
4. **挂起默认关闭，熄屏 idle 是既定策略。** yupei 挂起为 ❌、以 DPMS off idle 代替（`已验证（第三方）`）；onyx 的 vendor 模块 resume、THP 固件重载、KMS 恢复全部 `未知`。在挂起门通过前，GNOME/KDE 的自动挂起都必须显式禁用，只允许熄屏。
5. **16 GB RAM 下内存不是选型因素**（`估算`：空闲会话约 0.5–0.9 GiB GNOME、0.7–1.2 GiB KDE，见 §3）；真正的资源风险是软件渲染时的 CPU/发热与 1280×2772 全屏合成带宽，不是容量。
6. **两者都是桌面外壳，不是手机外壳。** 1280×2772 竖屏窄幅下，GNOME Shell 与 Plasma 桌面版都只是「能用的桌面」；Phosh/Plasma Mobile 形态不在本任务范围，不得以桌面阶段之名提前投入（见 §6）。

## 1. 共同底座（两者无差别的部分）

以下要求 GNOME 与 KDE 完全一致，先讲清可避免把共同瓶颈误记为桌面差异：

- **Wayland-only 前提**：两者都以 Wayland 会话为目标（Mutter / KWin 均为 Wayland 合成器，X11 应用经 XWayland）。onyx 不应为 X11 会话做任何投入：厂商 `msm_drm` 的 Xorg DDX 路径无证据、也不在路线内（`未知`，且无必要）。
- **DRM/KMS + GBM/EGL**：Wayland 合成器普遍要求 KMS，且 GPU 驱动与合成器须支持同一 buffer API，Mesa 栈即 GBM（`源码依据`，ArchWiki Wayland 页，见 §7）。合成器经 `EGL_PLATFORM_GBM_KHR` 渲染到 GBM buffer，再以 `drmModeAddFB2WithModifiers` 成为 KMS framebuffer 页翻转；客户端 buffer 经 linux-dmabuf 导入。因此 **GBM 分配、EGL 上下文、dmabuf 格式/modifier 协商、AddFB 成功** 是两者的共同硬门槛，缺一即黑屏或回退。
- **会话/seat**：systemd-logind 提供 seat、DRM master 与输入设备 ACL（udev `uaccess`）；合成器经 logind 取 DRM/input fd。onyx 最小系统已是 systemd 形态（`源码依据`，NIXOS_MINIMAL_DESIGN §3.2），此层无 onyx 专用缺口，但内核 fragment 缺项（`VT` 等，`已验证（本项目）`枚举）须先补齐——无 VT 时 logind seat 行为 `未知`，属 L0 核查项而非桌面选型项。
- **输入**：两者都经 libinput 读 evdev。触摸设备须是标准 MT 协议（`ABS_MT_SLOT/TRACKING_ID/POSITION_X/Y`、`BTN_TOUCH`、input 属性），坐标经 `LIBINPUT_CALIBRATION_MATRIX`（udev 属性）或合成器映射校准（`源码依据`，libinput 文档体系，见 §7）。手势识别在合成器层，不在 libinput 层交付动作。
- **音频**：两者都消费 PipeWire + WirePlumber（GNOME 经 gnome-settings-daemon/plasma-pa 等前端，底层同为 PipeWire/Pulse API），另需 rtkit 实时优先级。PipeWire 只解决路由/混音，**不解决** onyx 的 ALSA 声卡拓扑（AudioReach/ACDB，见 §2 音频行）。
- **电源展示**：两者都经 UPower D-Bus 读 `/sys/class/power_supply`，亮度经 `/sys/class/backlight`（logind/gsd/KWin 代理写入），挂起经 logind。UPower 只读展示，**不控制**充电策略；onyx 充电由 MCA 栈决定（`已验证（本项目）`枚举，第二阶段报告 §2.9）。
- **传感器**：两者自动旋转都经 iio-sensor-proxy 的 `net.hadess.SensorProxy` D-Bus 接口（`HasAccelerometer`/`AccelerometerOrientation`，`源码依据`，见 §7）。onyx 传感器在 ADSP SSC 侧、无内核 IIO 节点（`已验证（本项目）`枚举），须 libssc 桥接出 iio-sensor-proxy 可消费的形态，sheng/yupei 有先例（`已验证（第三方）`）。
- **NixOS aarch64 打包**：两者在 NixOS 均有现成模块——GNOME 为 `services.desktopManager.gnome.enable` + GDM，KDE 为 `services.desktopManager.plasma6.enable` + SDDM/Plasma Login Manager（`源码依据`，NixOS Wiki，见 §7）；aarch64 有官方 binary cache（NIXOS_MINIMAL_DESIGN §1）。**但** onyx 的 Mesa 须自建（Turnip KGSL backend + 可能的 825 chip-id 补丁），该包不在 cache 内、须自维护 overlay——这是两者共同的构建成本，且是桌面闭包里唯一必须自建的图形组件（`理论兼容`推导自 yupei 构建方式）。nixpkgs 版本 pin 与求值尚未完成（NIXOS_MINIMAL_DESIGN §2），桌面模块在目标 pin 上的确切选项名须求值时复核。

## 2. 逐项对比与 onyx 映射

判定列用语：`已证`＝本项目或第三方真机证据 / `源码依据` / `未知` / `缺口`（已知缺失、需工作）。onyx 本机 Linux 功能验证为零，下表「已证」凡涉及运行行为均为第三方（yupei）证据，已逐项标注。

| 子系统 | GNOME / Mutter 要求 | KDE Plasma / KWin 要求 | onyx 现状与证据 | 缺口判定 |
|---|---|---|---|---|
| 合成器与会话 | Mutter 即合成器+窗口管理，gnome-shell 同进程；GDM 登录（GDM 自身也跑一个 Mutter 实例）；可裁剪 core-apps 只留 shell（`源码依据`，NixOS Wiki GNOME 页） | KWin 合成器与 plasmashell 分离；SDDM Wayland 模式在 NixOS Wiki 标注为实验性、unstable 分支已转向 Plasma Login Manager（`源码依据`，NixOS Wiki KDE 页） | yupei 实证的是 Mutter 路径（含分屏扫描、背光 gamma 补丁，`已验证（第三方）`）；KWin 在 SM8735 厂商栈无公开实证（`未知`） | GNOME 路径有先例可循；KDE 需从零验证 KWin 对下游 `msm_drm` 的 plane/format 行为。首试免登录（autologin）以剔除登录管理器变量，两者皆然 |
| DRM/KMS modeset | atomic modeset 为主路径，legacy 回退；单 plane 全屏 direct scanout 为主（`源码依据`，§7 合成器内幕综述） | atomic 为主路径；硬件 plane 叠加（overlay）利用更积极，效果管线可关 | 厂商 `msm_drm`（`qcom,sde-kms`）+ DSC video 面板节点为原厂枚举（`已验证（本项目）`）；onyx 上 probe/modeset/背光/刷新率切换零实测；双供识别、cmd/video 模式口径冲突未解（PANEL_TOUCH_DEEPDIVE §1） | `缺口`（共同）：门 G1。onyx 单面板无 yupei 双 DSI 分屏问题（`理论兼容`：更简单），但 DSC/underrun/DPMS 行为须实测 |
| GBM/EGL/dmabuf | Cogl/EGL 渲染到 GBM swapchain；dmabuf feedback 协商格式/modifier | OpenGL 后端渲染到 GBM buffer；同上协商 | yupei 踩过 GBM 10 bpc plane AddFB 失败、须强制 8 bpc（`已验证（第三方）`）；onyx 面板不同，该坑是否重现 `未知`；下游内核 6.6 的 explicit sync（linux-drm-syncobj）支持程度 `未知` | `缺口`（共同）：门 G2 的一半。判据须含 AddFB 成功格式清单落盘，而非「画面出来了」 |
| GPU 加速 | 经 Mesa EGL/GLES 或 Zink(OpenGL over Vulkan)；Mutter 本身不直接用 Vulkan 合成（`源码依据`） | KWin OpenGL 后端同经 Mesa EGL；Qt Quick 场景图同理 | 路线为 Turnip(KGSL)+Zink，yupei 同 GPU 实证 Vulkan 1.4 + OpenGL 4.6 硬件渲染（`已验证（第三方）`）；Mesa 主线已有 825 定义但只有 `0xffff44030000` 形式、KGSL 裸 id 覆盖未确认（`源码依据`，第二阶段报告 §2.1）；主线 drm/msm 无 825 catalog、无 tuna 平台层（`源码依据`） | `缺口`（共同）：门 G2。**KGSL 兼容层是唯一近期路线**；主线 Freedreno/msm 路径（`0xffff…` id 即为其预留）属长期上游化，禁止在桌面阶段并行投入 |
| 软件渲染降级 | llvmpipe 经 EGL/GBM 仍可跑 shell（`理论兼容`）；但 GBM 本身失败时无 pixman 类纯软件后端可退 | Qt Quick 有 software 渲染后端可降 plasmashell 占用（`已验证（第三方）`测量，§3）；KWin 合成仍需 EGL/GBM | onyx 1280×2772 全屏软件合成带宽/发热未测（`未知`）；yupei 全屏 shader llvmpipe 61 fps vs 硬件 575 fps 为其平板口径（`已验证（第三方）`），不可迁移为 onyx 数字 | 降级成立但只作诊断/过渡；GBM 层失败时真正的降级是 simpledrm/fbcon + SSH，不是完整桌面（PANEL_TOUCH_DEEPDIVE §1.5） |
| 触摸输入 | libinput 读 evdev MT；shell 内置触摸手势（上滑概览等）；单内屏触摸映射自动 | libinput 同；KWin 边缘手势/概览可配置；系统设置有触摸映射页（`源码依据`，§7） | NT38771 只出 THP 原始帧，坐标须自写解码守护进程产出 uinput MT 设备（框架有 yupei/sheng 先例，几何/阈值须 onyx 标定；`已验证（第三方）`+`未知`，PANEL_TOUCH_DEEPDIVE §2） | `缺口`（共同）：门 G3。桌面差异只在手势层，解码器工作量与选型无关 |
| 键鼠/外接输入 | USB/BT HID 经 libinput 即插即用 | 同左 | USB host 角色链依赖 ADSP pmic_glink/UCSI，onyx 未实测；`ssphy`（DP combo PHY）原厂 disabled，DP altmode 可用性 `未知`（`已验证（本项目）`枚举，第二阶段报告 §2.10）；蓝牙 orne 有 yupei 方法先例（`已验证（第三方）`） | `未知`：USB 键鼠与外接显示都**不能**预设为可靠降级通道，须各自实测后才可写入降级预案（见 §4） |
| 虚拟键盘 | shell 内置屏幕键盘（OSK），随文本焦点自动弹出，登录屏亦有（`源码依据`，§7） | 依赖外部组件：Plasma Mobile 用 Maliit（`已验证（第三方）`记录，plasma-mobile.org），新一代为 plasma-keyboard（input-method-v1 + KWin fake-input，`源码依据`，§7）；桌面版 Plasma 须单独启用/配置，且与 Fcitx 等输入法框架互斥的记录存在（第三方记录） | onyx 无物理键盘，OSK 是登录与日常输入的硬需求；中文输入（拼音）需求未在交接资料中定版（`未知`，须用户确认，见 §6） | GNOME 少一个组件与一层版本耦合；KDE 须先确认目标 nixpkgs pin 中 plasma-keyboard/Maliit 的打包状态（`未知`，求值时核） |
| 缩放/HiDPI | 整数缩放成熟；分数缩放（125%/150% 等）经 wp-fractional-scale 演进中，成熟度随版本变化（`源码依据`，§7）；设置粒度较粗 | 分数缩放为一等公民、粒度细（`源码依据`，NixOS Wiki KDE 页及 §7）；Qt 应用原生适配 | 1280×2772：缩放 2→逻辑 640×1386，2.5→512×1109，3→427×924（算术，`估算`）；物理尺寸口径冲突（交接包 520 dpi vs 公开规格 6.83″ 推得约 447 ppi，PANEL_TOUCH_DEEPDIVE §1.1），合成器拿到的 mm 尺寸来自 `msm_drm` mode，`未知` | `未知`：目标缩放值须在 G1 后按实测 mm 尺寸与目视定版。KDE 在此项占优，但不构成首试理由——先以整数 2 或 3 跑通，分数缩放后调 |
| 音频 | PipeWire+WirePlumber；gsd 媒体键/OSD | PipeWire+WirePlumber；plasma-pa 前端 | onyx 为 WCD9378 + 2×AW882xx + 2×SIA91xx，AudioReach 全栈（ADSP PD + ACDB + mixer overlay），拓扑/配置 `未知`；yupei 框架实证但功放组合不同、配置不可复用（`已验证（第三方）`+`未知`，第二阶段报告 §2.7） | `缺口`（共同）：门 G4，难度高。无声是可接受的阶段状态（见 §4 降级） |
| 电源/充电/亮度 | UPower 展示 + gsd 电源设置 + power-profiles-daemon（可选） | UPower 展示 + PowerDevil/系统设置电源页，AC/电池/低电量分档更细 | 电量计 bq27z561、充电 sc8581/hl7603、MCA 策略为原厂枚举（`已验证（本项目）`）；yupei 暴露 MCA 临界电量无人处理、须 battery-guard 的坑（`已验证（第三方）`）；onyx 背光接口类型/级数/曲线 `未知`（PANEL_TOUCH_DEEPDIVE §1.3） | `缺口`（共同）：门 G5。安全底线（可读+guard）在 L0，桌面整合在此门；快充/PD-PPS 不在桌面阶段范围 |
| 挂起/熄屏 | logind 挂起；gsd 自动挂起设置；熄屏（DPMS off）与锁屏联动 | logind 挂起；PowerDevil 自动挂起分档；熄屏联动同理 | yupei 挂起 ❌、DPMS off idle 40 mA 为其平板口径（`已验证（第三方）`，不可迁移数值）；onyx DPMS off 后触摸被 panel notifier 挂起的联动 `未知`（PANEL_TOUCH_DEEPDIVE §2.3）；vendor 模块 resume 行为全 `未知` | `缺口`（共同）：门 G6，最后。两桌面自动挂起默认禁用；电源键唤醒为首发唯一唤醒路径，双击唤醒后置 |
| 传感器/旋转 | iio-sensor-proxy → shell 自动旋转开关、自动亮度 | iio-sensor-proxy → KWin/系统设置旋转 | onyx 传感器清单/型号 `未知`，FDT 无节点、推定 ADSP SSC（`已验证（本项目）`枚举）；yupei/sheng 以 libssc+iio-sensor-proxy 实证（`已验证（第三方）`）；mount matrix 须按 onyx 标定 | `缺口`（共同，非阻塞）：固定竖屏可先行，自动旋转在 G3 后并行；不得阻塞桌面首试 |
| 无线（体验项） | NetworkManager 前端（gnome-control-center） | NetworkManager 前端（plasma-nm） | WCN7750 qca_cld3 路线同 yupei 方法、手机侧 MAC/DMS 差异 `未知`（第二阶段报告 §2.5）；最小系统以 USB 网络为准 | 非桌面启动门槛；Wi-Fi 未通时桌面仍可验收，联网体验后置 |

## 3. 内存占用粗估（估算，非 onyx 实测）

16 GB RAM 下此项只作闭包/构建规划参考，不作选型依据。以下均为第三方测量、口径互不相同，引用时必须带口径：

| 来源（访问 2026-12-24） | 口径 | GNOME | KDE Plasma |
|---|---|---|---|
| free-linux.com / systemadministration.net（§7） | arm64 Fedora 45 容器、无 GPU（llvmpipe）、会话+文件管理器+终端、空闲 60 s 后用户进程 PSS 中位数 | 508 MiB（GNOME 51） | 861 MiB（Plasma 6.8），其中 plasmashell 617 MiB；Qt Quick software 后端时会话降至 738 MiB |
| computingforgeeks.com（§7） | Ubuntu 26.04 同基座、整机空闲 `free` 口径 | 894 MiB（会话约 533 MiB） | 1,209 MiB（桌面增量约 782 MiB） |
| aizome.computer（§7） | NixOS VM、2 CPU/4 GiB、无 3D、登录 190 s 后整机增量 | +567 MiB | +875 MiB（含 Akonadi+Baloo 约 230 MiB，裁剪后差距缩小） |

推导（`估算`）：onyx 上裁剪后的空闲会话 PSS 约 **GNOME 0.5–0.9 GiB、KDE 0.7–1.2 GiB**（KDE 裁掉 Akonadi/Baloo 后靠近下限）；另加合成 swapchain——1280×2772×4 B ≈ 13.5 MiB/帧，2–3 帧约 27–41 MiB（算术），缩放渲染与纹理缓存另计。两者合计均远低于 16 GB。**真正的约束是磁盘闭包与构建**：桌面闭包为 GiB 量级（上表来源的磁盘增量口径：GNOME 约 1.2–1.8 GiB、Plasma 约 2.2–2.6 GiB，`已验证（第三方）`测量），叠加自建 Mesa，须在存储布局定版时预留（NIXOS_MINIMAL_DESIGN §5），且首试只构建一个桌面闭包。

## 4. 门禁顺序、PASS 判据与降级

前置（不属桌面门，但桌面门全部以其为前提）：L0 最小系统验收通过——冷启动进 systemd、USB gadget 网络 + SSH 登录、UFS 读写、电量/电压可读 + battery-guard 就绪（第二阶段报告 §3、PANEL_TOUCH_DEEPDIVE §3）。**任一桌面门失败时，SSH/USB 通道必须保持可用**；桌面服务不得成为唯一登录路径。

| 门 | 内容 | PASS 判据（全部满足，留实测记录） | 失败降级 |
|---|---|---|---|
| G1 KMS modeset | 厂商 `msm_drm` probe、单面板 DSC video mode、背光、DPMS | ① connector/CRTC/plane 枚举与单面板一致；② modeset 到 1280×2772 静态图+滚动图无 underrun（目视+像素校验）；③ 背光可调（接口/级数/最低亮度记录）；④ DPMS off→on 循环 ≥10 次显示恢复；⑤ simpledrm→`msm_drm` 接管行为记录（黑屏时长/是否需禁用 simpledrm）；⑥ 可用 mode/刷新率清单落盘（只用单 mode 亦可 PASS，须明示） | simpledrm/fbcon 日志屏 + SSH（GOP 交接参数未解前此降级本身亦为 `未知`，PANEL_TOUCH_DEEPDIVE §1.5）；无显示黑屏 + USB/SSH + ramoops。**外接显示不列为预设降级**（DP altmode `未知`，实测通过后才可加入） |
| G2 GPU 加速 | GBM/EGL + Turnip(KGSL) + Zink，合成器硬件合成 | ① 合成器以 GBM/EGL 后端启动且日志无回退 llvmpipe；② AddFB 成功格式清单落盘（8/10 bpc 结论明示）；③ Vulkan 设备枚举为 Adreno 825 且像素校验通过；④ 全屏动画帧率与 llvmpipe 对照记录（数值只作 onyx 本机记录，不与 yupei 比）；⑤ 连续运行 ≥1 h 无 GPU hang/整机复位 | llvmpipe 软件渲染桌面（限诊断与轻量使用，监控温度/电量）；或退回 G1 帧缓冲 + SSH。GBM 层失败时不强行上桌面 |
| G3 触摸 | NT38771 固件加载、THP 解码、uinput MT、libinput/合成器识别 | ① tm/csot 固件选对、帧流稳定（帧率/序号连续性记录）；② 单指轨迹、双指独立、边缘/角落坐标误差实测记录；③ 录制回放可复现标定；④ 合成器内点击/滚动/手势可用，坐标与显示方向一致；⑤ DPMS off→on 后帧流恢复 | USB 键鼠（host 角色链实测通过为前提，未测前只算候选）；SSH 远程操作；无触摸的只读展示桌面。触摸未过时桌面只作显示/GPU 验收载体，不宣称「可用桌面」 |
| G4 音频 | AudioReach 链路 + PipeWire 枚举扬声器/麦克风 | ① PipeWire/WirePlumber 枚举出 sink/source 且与物理器件对应；② 扬声器播放、麦克风录音实测；③ 音量控制闭环；④ 插拔/熄屏后音频恢复。耳机/通话路径不在本门 | 无声桌面（明确标注）；USB/BT 音频仅在其实测通过后作临时替代。音频失败不阻塞 G5 |
| G5 电源（桌面整合） | UPower 展示、亮度滑杆、充电状态、熄屏策略 | ① UPower 百分比/状态与 battery-guard 读数一致；② 亮度滑杆全程可调且最低亮度可用；③ 插拔充电状态变化正确上报；④ 熄屏 idle 电流实测记录（onyx 本机数值）；⑤ 低电量告警/自动关机链路演练通过 | 固定亮度 + SSH 读电量；桌面限时运行、有人值守。**battery-guard 本身不降级**——其失效即停桌面长时运行 |
| G6 挂起 | suspend-to-RAM 全链路 resume | ① 挂起后唤醒（电源键）显示/触摸/GPU/网络全部恢复；② 连续 ≥20 次循环无失败；③ 挂起电流实测；④ THP 固件重载与帧流恢复确认；⑤ 失败时有 ramoops 日志可查 | **默认状态即降级**：禁用自动挂起，DPMS off idle + 电源键唤醒。G6 未过不影响桌面可用性宣称，但必须明示「不支持挂起」 |

门间关系：G1→G2→G3 严格串行（后门判据依赖前门）；G4 与 G5 可并行；G6 最后且可长期不做。传感器自动旋转、Wi-Fi、蓝牙为并行体验项，不设门、不阻塞。

## 5. 推荐顺序与理由

1. **首试 GNOME**（autologin、裁剪 core-apps、整数缩放、禁用自动挂起）：yupei 的 Mutter 补丁与 GBM/背光经验可直接对照排查；内置 OSK 与手势减少组件数；GDM 变量以 autologin 剔除。首试目标是过 G1–G3，不是日常可用。
2. **G3 通过后对照 KDE Plasma**（裁剪 Akonadi/Baloo、确认 plasma-keyboard/Maliit 打包、分数缩放调优）：以同一组 G1–G3 判据复测 KWin，比较帧率、缩放观感、OSK 与手势，再定长期桌面。KDE 的分数缩放与可配置性在竖屏窄幅上可能最终胜出，但须以实测而非先验决定（延续 NIXOS_MINIMAL_DESIGN §7 的顺序建议）。
3. 两者共用同一 Mesa overlay、THP 解码守护进程、battery-guard 与传感器桥接——这些是设备层资产，与桌面选择解耦，切换桌面不重做。

## 6. 边界与禁止提前投入项

**与首发最小系统的边界：**

- L0 最小系统（USB/SSH 先行）不含任何桌面包；桌面为独立 generation/host 配置，桌面闭包构建失败或服务崩溃不得影响 L0 的 SSH/USB 登录与 generation 回滚。
- 桌面阶段不改变存储布局决策、不触发分区操作；闭包体积只作为布局定版时的输入（§3）。
- 桌面验收（G1–G6）全部在「已授权的上机探针」框架内进行；本文不授权任何上机、刷写或分区操作，门禁与授权沿用 RESEARCH_INDEX 的 A 阶段规则。

**禁止提前投入（G3 通过前一律不做）：**

- 双桌面并行构建/调优、主题/扩展/插件生态、应用选型与中文输入法深度整合（先确认需求与 OSK 基础可用）；
- Phosh/Plasma Mobile 移植、手机形态外壳改造；
- HDR/VRR/刷新率精细调校、分数缩放完美主义（整数缩放先行）；
- 挂起、双击唤醒、屏下指纹、相机、调制解调器、NFC（第二阶段报告已排除首发/L1）；
- 主线 drm/msm + Freedreno 替代 KGSL 路线的并行开发（长期上游化另行立项）；
- 为桌面预装 Akonadi/Baloo/Tracker 等索引与同步服务（内存与 IO 成本无收益）。

## 7. 来源清单（访问日期均为 2026-12-24）

**本项目与交接**

1. `../hardware/PANEL_TOUCH_DEEPDIVE.md`——面板/触摸现状、GOP 与 DRM 区分、桌面阶段显示+触摸清单（§3.4，本文 G1/G3 判据与其对齐）。
2. `NIXOS_MINIMAL_DESIGN.md` §7——桌面子系统门槛表（本文在其上细化 GNOME/KDE 差异与判据）；§1 参考项目与 nixpkgs HEAD `b0447f79471269529c92a48bdf402ffc87ed515c`（https://github.com/NixOS/nixpkgs ，未 pin 未求值）。
3. `../hardware/DRIVER_FEASIBILITY_PHASE2.md` §2.1（GPU/Turnip/KGSL）、§2.2（显示）、§2.3（触摸）、§2.7（音频）、§2.9（充电/battery-guard）、§2.11（传感器）、§3（L0/L1/L2 分层）；其来源含 yupei 仓库 https://github.com/KoryoSony/arch-xiaomi-pad8 HEAD `623f98275210b5e65109da1f2cb65686551eaf56`、Mesa https://gitlab.freedesktop.org/mesa/mesa HEAD `01ab6fbb3dc1a23cc10868b960edb4bbb7e9111a`、主线 https://github.com/torvalds/linux HEAD `204d9a62039b78714199e4e77b03d07618af1f3e`。
4. `../../RESEARCH_INDEX.md`——红线、A 阶段门禁、证据分级。

**NixOS 与桌面上游（网页只读核对）**

5. NixOS Wiki GNOME 页：https://wiki.nixos.org/wiki/GNOME （`services.desktopManager.gnome.enable` + GDM、core-apps 裁剪；无 commit，wiki 页）。
6. NixOS Wiki KDE 页：https://wiki.nixos.org/w/index.php?title=KDE&oldid=30877 （`services.desktopManager.plasma6.enable`、SDDM Wayland 实验性标注、Plasma Login Manager 在 unstable）。
7. ArchWiki Wayland 页：https://wiki.archlinux.org/index.php?diff=886662 （KMS 要求、GBM/EGLStreams buffer API、Mutter/KWin 默认 GBM）。
8. Mutter/KWin 合成器内幕综述：https://vectree.io/c/internals-of-wayland-compositors-mutter-and-kwin-scene-graphs-kms-direct-scanout-frame-scheduling-and-window-management-policy （GBM swapchain、AddFB2WithModifiers、dmabuf feedback、atomic TEST_ONLY；二手综述，仅作机制说明，`源码依据`等级从低）。
9. Plasma Mobile 虚拟键盘记录：https://plasma-mobile.org/2020/10/09/plasma-mobile-update-september/ （Maliit 成为 Plasma Mobile 默认键盘、input-method/text-input 协议接入；2020 年记录，版本已旧，仅作形态证据）。
10. plasma-keyboard 仓库：https://github.com/KDE/plasma-keyboard （input-method-v1 + KWin fake-input、依赖 Qt6/KF6；未核 commit，`未知`其在目标 nixpkgs pin 的打包状态）。
11. iio-sensor-proxy 机制记录：https://cver.net/devlog/matched-the-chip-not-the-machine/ 与 https://github.com/denialwm/denial/issues/391 （`net.hadess.SensorProxy` 接口、HasAccelerometer、mount matrix 标定坑；第三方记录）。
12. libinput 触摸校准/手势：https://linuxjunkies.org/guides/touchscreen-configuration （`LIBINPUT_CALIBRATION_MATRIX`、GNOME/KDE 触摸映射、手势在合成器层；二手指南，机制与 libinput 文档一致）。

**内存测量（第三方，口径见 §3）**

13. https://free-linux.com/articles/entornos-escritorio-linux-2027-comparativa 与 https://systemadministration.net/linux-desktops-2027-memory-disk-measured/ （arm64 Fedora 45、GNOME 51 / Plasma 6.8、PSS 口径、无 GPU）。
14. https://computingforgeeks.com/desktop-environment-ram-usage/ （Ubuntu 26.04、整机空闲口径）。
15. https://aizome.computer/performance/ （NixOS VM、Akonadi/Baloo 占比、裁剪后差距）。

## 8. 未知项汇总（桌面相关）

1. onyx `msm_drm` modeset/背光/刷新率/DPMS 行为与双供识别（G1 全部判据的前提）。
2. GBM 格式（8/10 bpc）、dmabuf modifier、explicit sync 在下游栈上的实际协商结果（G2）。
3. Mesa 主线 825 条目对 KGSL 裸 id `0x44030000` 的覆盖（决定是否仍需 yupei 一行补丁）。
4. THP 帧几何/接口形态/ini 语义与解码标定（G3，见 PANEL_TOUCH_DEEPDIVE §5）。
5. AudioReach 的 onyx ACDB/mixer 配置与功放分工（G4）。
6. 背光接口与曲线、熄屏 idle 电流、挂起电流（G5/G6 本机数值）。
7. 传感器清单与 SSC 桥接形态、mount matrix（自动旋转）。
8. 目标 nixpkgs pin 上 GNOME/KDE 模块选项、plasma-keyboard/Maliit 打包、Mesa overlay 构建方式（主机侧求值时核）。
9. 中文输入需求与目标缩放值（用户决策项，G3 后定版）。

> 本报告为云端只读预研，未接触设备、未构建、未运行任何代码。onyx 本机 Linux 桌面功能验证为零；文中「实证/可用」均带证据等级且为第三方记录，G1–G6 逐门实测前不得声称 GNOME 或 KDE 已在 onyx 上可用。
