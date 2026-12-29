# 伊蕾娜补线结论落盘：办公用户态深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）办公用户态深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。

## 1. 结论先行

- 【已验证（转达）】LibreOffice 与 ONLYOFFICE 均有 aarch64 可用构建，办公套件本体不是 aarch64 障碍；文档编辑/查看在用户态层面成立，前提是图形栈（Wayland 合成器+触控）先通。
- 【推断（转达）】真正摩擦不在套件而在整机形态：竖屏窄幅下桌面办公 UI 拥挤、中文输入依赖屏幕键盘（OSK）与 CJK 字体/输入法链、WiFi 与相机（扫码/拍照插图）等外设通路未通时办公闭环不完整。
- 【已验证（转达）】打印走 driverless 路线：IPP Everywhere / AirPrint 类无驱动打印与 eSCL 无驱动扫描在 Linux 侧（CUPS + ipp-usb/sane-airscan）成熟，不依赖厂商 aarch64 驱动；前提是网络（WiFi/LAN）通路与 mDNS 发现可用。
- 【推断（转达）】默认组合推荐：LibreOffice + Noto CJK 字体 + Fcitx5 输入法；ONLYOFFICE 作 OOXML 兼容对照备选，不作默认（体积与竖屏适配更差）。
- 本地对照：中文输入高风险已登记（Fcitx5/IBus 成熟但竖屏 OSK 中文短板，见国际化用户态深查）；WiFi 基线 75 件、固件五件未决 R-070 未满足，相机 RAW 后置/可用相机排除，触控 L0 OUT/L1 预备。办公不进任何分级承诺，排在 L1/L2 图形与输入通路之后。

## 2. 套件与格式

- 【已验证（转达）】LibreOffice aarch64 官方构建与主流发行版打包齐全，ODF 原生、OOXML 读写兼容为其强项；ONLYOFFICE aarch64 亦可用，OOXML 保真取向更强但资源占用与启动成本更高。
- 【推断（转达）】竖屏 1280 宽下 Writer/Calc 工具栏与侧边栏挤占正文，现实用法是查看/轻编辑+外接键鼠或横屏，外接显示（DP alt mode）通路本身未证，不得假设。
- 本地对照：pin 内办公套件未核、未立项；面板已闭合（含 dsc_vid 按 DSC 核实）、DDIC 未定版，显示不作探针判据，办公验收不得提前于图形通路。

## 3. 中文、打印与外设摩擦

- 【推断（转达）】中文办公三件套缺一不可：Noto CJK SC 字体（MiSans 等厂商字体不进镜像）、Fcitx5 输入法、OSK 触摸输入；任一缺失表现为方框字、无法录入或只能外接键盘。
- 【已验证（转达）】driverless 打印/扫描（IPP/eSCL）不挑架构，瓶颈在网络发现与 WiFi 通路，而非打印机驱动供给。
- 本地对照：国际化线已登记 Noto CJK SC+emoji 基线、locale zh_CN+英文回退；WiFi L1 预备未通、USB gadget 为 L0 强标记通路，打印/扫描未立项，不得称可用。

## 4. onyx 迁移顺序

- 【推断（转达）】顺序：图形+触控（L1）→ 中文三件套 → LibreOffice 默认装配 → WiFi 通后 driverless 打印/扫描 → ONLYOFFICE 对照评估。
- 本地对照：前置为探针三步与 L1/L2 定版；默认组合仅登记为候选，不构成装配定版，未通前不验收任何办公项。来源（转达，未本地复核原文）：LibreOffice/ONLYOFFICE aarch64 发布、CUPS IPP Everywhere 与 sane-airscan eSCL 公开文档。
