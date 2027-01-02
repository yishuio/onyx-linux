# ONYX-LINUX

本项目为 Redmi Turbo 4 Pro（设备代号 `onyx`，SoC 为 SM8735）开发与 Android 系统共存的 NixOS ARM64 移植。

> **项目状态：未经完整验证，禁止刷写。** 本仓库的全部产物尚未完成真机完整验证。启动链调试实验主要采用 RAM-only 方式；常驻载体与存储布局的写面实验已在单台设备上逐步授权执行，未形成可复现的完整验证。请勿将本仓库中的任何镜像刷入设备分区，亦请勿依据实验记录在个人设备上复现相关操作；由此产生的设备损坏风险由操作者自行承担。仓库文档包含已被后续结论更正的历史记录，引用时应以日期较新的文档为准。

## 项目目标与技术路线

- **调试阶段：** 以 U-Boot 为启动入口，加载本项目自有的 Linux 内核、initrd 与设备树（DTB），通过 RAM-only 方式迭代，优先打通 USB gadget 枚举与 SSH 调试通道。
- **常驻阶段：** 采用 UEFI 形态的引导载体与 ESP/UKI 布局，实现 Android 与 NixOS 双系统菜单切换，并支持 NixOS generation 回滚。
- **证据规范：** 严格区分真机实测、静态检查、源码依据、理论推断与未知事项；同 SoC 设备的实证结论不作为本设备的验证结论。

## 当前进度（截至 2027 年 1 月 2 日）

- USB DWC3 gadget 枚举已打通（V57）：根因是高速 PHY 参考时钟档位，设备树改为 38.4 MHz 后主机成功枚举，并经零变量复现。
- RNDIS 网络、串口 shell、SSH 开箱自启相继验证（V58–V61）；EFI 内核回归通过（V62）；UKI 主机侧组装完成、未上机（V63）。
- Post-ABL EDK2 常驻引导载体已安装并正常引导 Android；改动代码与镜像不随本仓库分发。
- 存储布局 256 版已切分：userdata 在线收缩至约 256 GiB，新 GPT 经 fastboot 写入，ESP/Linux/Shared 三新区已建立，格式化与 UKI 首验进行中。
- NixOS minimal 系统、内核配置 fragment 以及 Mesa Adreno 825 最小适配补丁均已完成主机侧构建验证。
- 详细记录见 `docs/boot-chain/UPDATE_2027-01-02.md` 及仓库根目录的状态文档。

## 仓库结构

- `docs/`：启动链、硬件、内核、NixOS 与恢复方案的评估与记录
- `scripts/`：镜像打包、静态验收与设备树工具等自有脚本
- `nixos/`：NixOS flake 与模块配置（SSH 公钥为占位符，真实密钥在本地注入）
- `edk2/`、`patches/`、`patches-draft/`：自有 EDK2 代码与上游补丁（草案未经验证）
- `kernel/`：内核 config fragment

本仓库不包含以下内容：设备镜像、专有固件、分区备份、密钥，以及第三方项目的改动代码。

## 致谢与参考项目

本项目的开发参考了以下公开项目与资料，在此致谢。各项目的权利归其原作者所有，引用与使用应遵循其各自的许可条款。

| 项目 | 来源 | 参考内容 | 许可与注意事项 |
|---|---|---|---|
| HakiOS / HackiOS（onyx、K90） | https://github.com/CPAht/onyx-ios26 ； https://github.com/iola1999/hackios-redmi-k90-annibale | U-Boot 启动入口形态、解包命令命名与容器格式、boot header v1 与 gzip 压缩的启动链形态；同设备 DWC3 gadget 枚举实证作为旁证。本项目目标并非复现该系统，容器内装载的是自有 NixOS | U-Boot 采用 GPL-2.0；onyx DTS 采用 BSD-3；设备仓库采用 MIT；不取用其预编译二进制文件 |
| PABL-FB（post-abl-fastboot） | https://github.com/WASDDestroy/post-abl-fastboot | Post-ABL EDK2 常驻引导载体的评估、锁定状态上报机制的理解、ESP/UKI 布局形态的参考；本地构建验证与自用改进 | 限非商业个人使用，原创代码不可并入发行物；本仓库不分发其改动代码与镜像，仅致谢并提供链接 |
| 小米平板 8（yupei）主线项目（Denverzzq） | https://github.com/Denverzzq/xiaomi-pad8-ubuntu | 同 SoC（SM8735P）主线 USB gadget 枚举实证、时钟控制器寄存器映射的交叉印证、不修改 GPT 的三分区轮换布局形态 | 以该仓库 LICENSE 为准 |
| 小米平板 8 Arch 项目（KoryoSony） | https://github.com/KoryoSony/arch-xiaomi-pad8 | GKI 内核加原厂模块与设备树路线的对照、KMI 白名单门禁、vbmeta 与槽位管理纪律 | 以该仓库 LICENSE 为准 |
| 魅族 22 主线移植（SM8735） | https://github.com/MEIZU-22-SM8735-Development | USB gadget 枚举打通的对照、IOMMU 与事件缓冲区问题的候选分析、寄存器映射的三方印证、硬件 quirks 清单 | 为作者自述级证据；以原仓库 LICENSE 为准 |
| Mu-Silicium | https://github.com/Mu-Silicium | EDK2/UEFI 引导框架与 onyx 设备档案的参考 | 以该仓库 LICENSE 为准；不分发闭源 DXE 组件 |
| android-mainline-port 操作手册（yzddmr6） | https://github.com/yzddmr6/android-mainline-port | 主线内核移植操作流程与方法的提炼 | MIT |
| Project SunUEFI（小米平板 8 Pro） | https://github.com/slwyts/Project-SunUEFI | 合并式 BOOT 分区保留 Android 与 OTA 能力的常驻布局蓝图 | 仅借鉴形态，实现为自研；引用须署名并附链接 |
| elish 等双系统先例 | 评估记录见 `docs/boot-chain/` | ESP/rootfs 布局、下次启动请求机制与安装校验纪律 | 仅借鉴形态，实现为自研 |
| 上游基础项目 | U-Boot、Linux/ACK 6.6、Mesa、NixOS/nixpkgs、EDK2/Project Mu、Qualcomm MiCode gcc-tuna 源码原文 | 内核、initrd 与设备树，图形栈，系统构建，以及时钟寄存器定义的原文依据 | 遵循各上游许可（GPL-2.0、MIT、BSD 等）；补丁保留 SPDX 标识与出处 |

## 许可

本项目的自有代码与文档以 GPL-3.0 许可发布，详见 `LICENSE`。第三方项目的权利归各自作者所有，详见上文致谢与参考项目一节。
