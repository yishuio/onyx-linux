# allMagicNB「Coming soon」WoA 配图核查（2026-12-29）

来源：酷安帖 https://www.coolapk1s.com/feed/75830017（正文仅 "Coming soon..."，配图为手机横屏 Windows 11 桌面、设置账户页、右下角 Windows 11 专业版 Build 水印，账户名 ALLMAGIC）。

## 结论

单图自述级证据，无仓库、无后续帖、无视频佐证；机型无法确认是 onyx；不构成「已有人远超我们进度」的可核结论。WoA 桌面点亮与 NixOS 共存是不同目标，即使为真也不直接改变 ONYX-LINUX 路线与 2026-12-31 直发 V42 计划。

## 真实性判读（单列）

支持为真机实拍的点：
- 照片为实拍场景（手持手机、背景笔记本、USB 线与透明外设入镜），屏幕内容透视与反光自然，非简单贴图。
- 账户名 ALLMAGIC 与发帖人 allMagicNB 对应，水印为未激活 Windows 11 专业版形态，与 WoA 移植常见状态一致。

不能证明的点：
- 机型：图无机型标识，横屏长宽比与多款小米/红米机型相容，无法确认 onyx（SM8735）。
- 运行方式：无法区分原生 WoA（UEFI+ACPI）、虚拟机/串流投屏、远程桌面；背景笔记本在场，串流解释不能排除。
- 驱动状态：设置账户页只证明桌面合成与显示输出，触控/USB/UFS/GPU/电源均无信息；鼠标指针可见，输入可能来自外设。

证据等级：C 级（单图自述）。升级条件：仓库或构建产物、连续视频（冷启动到桌面）、设备管理器/系统信息页显示 SoC 与驱动、第三方复现。任一出现再重判。

## allMagicNB 身份与项目归属

- 公开可核活动：GitHub 同名账号为 PCL（Minecraft 启动器）贡献者、卡面复刻提交者；未检索到其 PABL-FB/Mu-Silicium/WoA 仓库或帖子。
- 与 PABL-FB 的关系：无公开证据。PABL-FB 提供 UEFI ESP 引导形态，理论上是 WoA 的载体之一，但该帖未提项目名。
- 判断：可能是个人 WoA 尝试的预告帖（Coming soon 即未发布），归属未知，不假设。

## WoA 在 SM8735/onyx 上的公开状态

- 无公开的 SM8735 WoA 驱动包或 onyx WoA 仓库检索命中；同族 SM8750（piano）有 WOA-Driver 项目（触控/WiFi 自研驱动），说明新 SoC WoA 驱动需逐件自研，桌面点亮不等于可用。
- Mu-Silicium onyx 档案为 Inactive、无可用 UEFI release（本地既有结论）；PABL-FB onyx 档案存在但基线锁定 HyperOS 4、UKI/ESP 未实测（见 PABL_FB_REFERENCE_2026-12-29.md）。
- 显示：UEFI GOP 借原厂 DXE 点亮桌面在技术上可行；触控（NT38771 THP）、USB、UFS、GPU、电源的 Windows 驱动均无公开件。

## 对 ONYX-LINUX 的影响

- 不改变路线：目标是 NixOS 与 HyperOS 共存，WoA 进度不替代内核 USB 枚举、rootfs、generation 等关键路径。
- 唯一可借信号：若后续证实为 onyx 原生 WoA 且走 PABL-FB ESP 引导，则常驻载体候选 A 的 ESP 引导能力得到第三方实证，届时更新 PABL-FB 前置清单。
- 行动：不追帖、不私信；等其发布仓库/视频再评估。31 日直发 V42 不变。
