# PABL-FB 主机侧改进清单（2026-12-29）

状态：主机侧清单，未改代码、未刷写、未动真机。产物仍 UNVERIFIED 禁刷。
依据：本地只读克隆 `~/workspace/pabl-fb-eval/repo` 结构核查（2026-12-29）+
ESP/UKI 设计（伊蕾娜判读：先单 UKI 直占 BOOTAA64 验 LoadImage，再 systemd-boot 多代）。
许可：PABL-FB 非商业个人使用许可（仓库 `LICENSE` 中文正文为准）——改完自用，
原创代码与增量修改不得并入发行物、不得商用分发；上游 EDK2/Project Mu/QcomModulePkg
等仍按各自开源许可，保留 `THIRD_PARTY_NOTICES.md` 义务；原厂闭源 DXE 等排除项
不授予任何权利，只从自有固件提取自用。

分级：【已有】上游已实现，只需验证/调参；【待改】有地基需改；【新增】需新写。
工作量为单人主机侧估时（不含真机验证轮次）。

## 一、菜单与切换

| # | 项 | 分级 | 改动位置 | 工作量 | 风险 | 验证方式 |
|---|---|---|---|---|---|---|
| 1.1 | 菜单中文化 | 已有 | `scripts/gen_pabl_i18n.py`（en/zh 双语表，格式符一致性校验）、`Library/PablI18nLib/`、`PostAblMiscCfg.c:SetUiLanguage`（misc 持久化） | 0.5 天核对译文 | 低：译文缺项回退英文；字体子集缺字显示方框 | 主机侧跑 i18n 生成脚本看校验输出；`tools/fastboot_ui_sim` 模拟器切中文逐页截图核对 |
| 1.2 | 默认启动项记忆 | 已有 | `PostAblMiscCfg.c:SetPrimaryBootTarget`（misc 分区 PABL/PABU/PABR/PABV 持久化）、`docs/misc-partition-layout.md` | 0.5 天 | 中：misc 布局与安卓 BCB 共存，写错偏移污染 BCB | 只读核 misc 布局文档与代码偏移一致；模拟器设默认项后重启模拟核对；真机阶段先只读 dump misc 对照 |
| 1.3 | 一次性下次启动请求 | 待改 | `PostAblMiscCfg.c` 新增 one-shot 字段（借 elish 先例形态）、`FastbootMenu.c` 消费后清零 | 1–2 天 | 中：清零失败导致循环进同一目标；须 fail-safe 回默认项 | 模拟器两轮启动核对清零；代码审 fail-safe 分支 |
| 1.4 | 按键切换优化 | 待改 | `Library/BootLib/MenuKeysDetection.c`、`FastbootMenu.c`、`DrawUI.c` | 1 天 | 低–中：按键时序与 ABL 遗留状态相关，调过头漏检/误检 | 模拟器注入按键序列；参数做成 misc 配置项而非写死，真机可调不重编 |
| 1.5 | 菜单超时与直达 | 待改 | `FastbootMenu.c` 超时逻辑 + misc 配置项 | 0.5 天 | 低：超时太短来不及选、太长拖慢日常开机 | 模拟器核对；默认 3 秒、按键打断停表 |

## 二、ESP / UKI（Linux 侧）

| # | 项 | 分级 | 改动位置 | 工作量 | 风险 | 验证方式 |
|---|---|---|---|---|---|---|
| 2.1 | ESP 自动发现 UKI | 新增 | `Library/BootLib/` 新增 EspDiscovery（枚举 FAT 卷、扫 `\EFI\Linux\*.efi` 与 `\EFI\BOOT\BOOTAA64.EFI`）、`PablUiModel.c` 菜单项注入 | 3–5 天 | 中：FAT 驱动面、卷识别误判；只读扫描不写 ESP 可控 | 主机侧造 ESP 镜像文件做单元式核对；模拟器挂镜像看菜单；真机阶段先只读列目录 |
| 2.2 | 单 UKI 直占 BOOTAA64 验 LoadImage | 新增（设计已定） | 不改 PABL 代码，ESP 侧放 UKI；PABL 侧只需 2.1 的发现或固定路径项 | 1 天（UKI 侧已有 v4 草案） | 中：LoadImage 失败回退路径必须回菜单不黑屏 | 模拟器/主机侧 PE 校验；真机 RAM-only 阶段先行验证（等 V42 USB 通后） |
| 2.3 | 多代 UKI 回滚 | 新增 | ESP 侧 systemd-boot + UKI 多代命名；PABL 只提供 ESP 入口项，不管理代次 | 2–3 天 | 中：FAT 更新须新文件→校验→改默认，永不原地覆盖（伊蕾娜设计） | 主机侧脚本演练更新/回滚流程于 ESP 镜像文件，断电模拟（截断写入）核对可回滚 |
| 2.4 | DTB 单权威校验 | 新增 | UKI 内嵌 DTB 为唯一权威；PABL 侧 `LocateDeviceTree.c` 现有 DTB 路径与 UKI 交接时 fail-closed：哈希不符拒绝启动回菜单 | 2 天 | 中–高：DTB 错配可致硬件误初始化；fail-closed 是硬要求 | 主机侧造错配 DTB 镜像核对拒绝分支；校验值随 UKI 构建记录 SHA256 |
| 2.5 | ESP 容量与分区纪律 | 设计 | 分区仅设计 ESP 1 GiB + linux 64 GiB（既有口径）；零改 GPT 形态借平板 8 先例评估 | 1 天设计 | 高（执行期）：改分区不可逆，须逐步授权；设计期零风险 | 设计文档评审；执行前完整备份 + 回滚演练 |

## 三、尾随内核与安卓侧

| # | 项 | 分级 | 改动位置 | 工作量 | 风险 | 验证方式 |
|---|---|---|---|---|---|---|
| 3.2 | OTA 后载体自检 | 新增 | `android_ota/` 桥 + 开机自检：载体被 OTA 覆盖时菜单提示重装路径 | 2–3 天 | 中：误报吓人、漏报变砖前兆；只提示不自动写 | 主机侧模拟 OTA 覆盖后的分区镜像核对检出 |
| 3.4 | orange 模式保留开关 | 已有 | `PostAblMiscCfg.c:SetNoAvbOrangeModeEnabled`、`SetAvb2PassthroughEnabled` | 0 | 低 | 模拟器核对开关状态显示 |

## 四、工程纪律（贯穿）

- 改动全部走本地补丁层（`src_overlay` 对应位置），不直接改上游克隆基线；
  每项独立补丁、独立构建、记录产物 SHA256，UNVERIFIED 禁刷。
- 构建沿用已打通路径（PakalaPkg DEBUG nosb，产物
  `uefi_onyx_nosb_v4.img` SHA256 `a9224a5c…64fe` 为当前基线）。
- 验证阶梯：模拟器（`tools/fastboot_ui_sim`）→ 主机侧镜像干跑 →
  真机 RAM-only（等 12-31 V42–V46 USB 判读后）→ 刷写逐步授权。
- 许可红线：自用不分发；不把 PABL 原创代码并入任何发行物；
  对外只发自有设计文档与结论。

## 推荐顺序

1. 1.1/1.2/3.3 只读核对（1 天内，零风险，先确认已有地基真能用）
2. 1.3/1.4/1.5 菜单体验（2–3 天，模拟器验证）
3. 3.1 尾随更新干跑脚本（2 天，主机侧）
4. 2.1/2.2 ESP 发现 + 单 UKI（等 V42 结果，Linux 侧调试通道通后再上真机）
5. 2.3/2.4/3.2 多代回滚、DTB 校验、OTA 自检（常驻化阶段）
