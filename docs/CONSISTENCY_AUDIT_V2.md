# ONYX-LINUX 一致性审计 V2（新文档冲突检查）

- 日期：2026-12-24（Asia/Shanghai）
- 性质：主机侧只读审计；未碰设备、未刷写、未改历史正文。本文件为追加审计，判定以最新专门报告为准。
- 范围：V1 后新增/追加的集成与并行文档，重点为固件核验、KMI 真实分析、protected/签名、dtbo 面板触摸、双系统布局、第三方 ROM/REC、备份手册、stage1、主线骨架、CI、探针打包及根目录状态文档。审计时全项目（排除 backups/research/firmware）72 份 Markdown、9,920 行；实际复跑静态回归 **54 pass / 0 fail / 2 skip，相对链接 168 条 0 断裂**。

## 1. 总体结论

核心路线仍一致：R-001、vendor ACK/GKI+原厂模块、DT 单发布禁 ACPI 双发布、RAM-only 优先、super/整槽禁区、官方包为恢复骨干、第三方 REC 仅辅助、探针 NO-GO。**未发现推翻路线的新冲突。**

主要问题是“顶部状态滞后于追加流水”与“基线修正未回填旧专门文档”：新结论已在新报告/风险登记中定版，但若干入口文档顶部仍写样本未落实、T1 未下载、候选构建被拦截、回归 51–53 等旧时点状态。读者只看顶部会误判当前门禁。

## 2. 冲突/滞后清单

| 编号 | 主题 | 旧/冲突表述 | 新定版 | 判定与建议 |
|---|---|---|---|---|
| V2-01 | ACK 基线 | USB gadget、GKI stub、fragment、KMI 计划、docs/ROADMAP 等多处以 `8d05d8f2…` 为“精确基线” | 样本内核为 r15 `4a507830d890…`；8d05 是设备 KSU 内核对应 deprecated 分支 HEAD（KMI 真实分析、R-065、SBOM） | **最重要修正。** 旧文档的 defconfig/fragment/USB 结论只能作同世代推断，须在 r15 复核后升级；候选构建只认 r15。入口文档应加基线修正指针，勿继续裸引 8d05 为原厂基线 |
| V2-02 | KMI 状态 | PROJECT_STATUS 顶部、TASK_BOARD 首表、RESEARCH_INDEX 仍写“真实样本未落实/合成 10/10” | 925 条真实 .ko 全解析；3905/3905 对原厂 CRC 全等；kmi-check 6344/6344 PASS；候选 symvers 待证 | 样本侧已关闭，候选侧未关闭。顶部应改“样本侧 PASS、候选两版 symvers+protected 两表待证”，避免把原厂对照 PASS 误读为自建内核已兼容 |
| V2-03 | 固件/恢复骨干 | PROJECT_STATUS 关键结论、RESEARCH_INDEX、旧固件/恢复文档写 T1 线索、未下载、恢复骨干未成立 | 同版本国行 Fastboot 包已六步核验并下载，10,781,814,919 B，SHA256 `b3a4f529…`；文件级就绪 | “文件级就绪”≠恢复已成立：ARB 设备侧、★备份、异地、恢复演练仍缺。旧 11.6 GB 为索引单位误标，实测 10.78 GB；引用大小以字节数为准 |
| V2-04 | 候选构建授权状态 | TASK_BOARD/KMI 报告写 BLOCKED 执行风险拦截、待批准；STAGE_REPORT/BRIEFING_UPDATE 写已批准进行中 | 用户已于 11:07 CST 明确确认 checkout/构建，结果未出 | 以“已批准、进行中、不得预称通过”为准。TASK_BOARD 该行已滞后，构建结果出来后须同步 stock/fragment 两版与 protected 两表 |
| V2-05 | 回归/链接计数 | 多文档分别记 51/52/53 pass、链接 132–161 条 | 本审计实际复跑 54/0/2、168 条 0 断裂（含探针打包新增项） | 属时点快照不冲突，但摘要引用必须带时点；当前口径以 54/168 为准。PROBE_IMAGE_PACKAGING 已记录 54/168，STAGE_REPORT 的 53/157 已滞后 |
| V2-06 | 风险条数 | STAGE_REPORT 写风险 63 条整合；RISK_REGISTER 顶部仍“共 63 条” | 已新增 R-064/R-065/R-066，实际至少 66 条；R-035 残余降中、R-064 残余高 | 计数与最高残余均须更新：不能再称 63 条全集；当前残余高至少含 R-064，KMI 门关闭标准已追加 protected 两表 |
| V2-07 | super 尺寸/余量 | 旧文档 A 槽 7612.91/7680 MiB、余 67 MiB 与 lpdump 7.5 GiB | 离线包 super raw 11.0 GiB、LP maximum 约 10.99 GiB、A 槽求和约 9.53 GiB，与 sda33 一致；旧两值不可能同时成立（R-004/R-066） | 离线证据偏向 11.0 GiB，但设备 GPT 未实测，R-004 不关闭；约 1.46 GiB 未分配量不得计入 Linux 空间，super 禁区不变 |
| V2-08 | 面板模式/触摸几何 | 旧文档称 DSC video/cmd 口径冲突、18×39 仅 hakios 线索须复核 | dtbo 双供均为 video mode DSC、无 o10u cmd 变体；MP criteria 证实 18×39、19.2 MHz | 时序/DSC/几何以 DTBO 报告为准；DDIC、本机双供身份、ABL 默认面板选择、THP 解码阈值仍未知。DRIVER_MATRIX/PANEL 旧限定应加指针 |
| V2-09 | 存储定版层级 | 早期“独立分区+ESP 倾向、未定版” | 布局细化推荐 ESP 1 GiB+linux 64 GiB；RECOVERY_STATUS 称长期定版、条件实施 | 尺寸为设计取值非实测，闭包/COW/GPT 均未实测；“定版”只指形态与推荐尺寸，不等于可实施。PL-01..09 与 ☆备份/GPT 单独授权不变 |
| V2-10 | 索引覆盖 | RESEARCH_INDEX 未收多份新专门报告（如 KMI 真实、protected、dtbo、双系统布局、第三方、stage1、CI、探针打包）；EVIDENCE_INDEX 覆盖较全但亦缺探针打包等最新件 | 新报告已落盘且链接有效 | 入口索引滞后是当前最大可发现性风险。建议只在索引追加新文档指针与当前状态摘要，不改历史正文 |
| V2-11 | 任务板状态 | TASK_BOARD 首表及多批 TODO/BLOCKED 与后续 DONE 追加并存（如批次2/4b、SEC HOB、候选构建） | 后续批次已完成骨架接入、SEC HOB、守卫测试、固件/KMI 样本侧 | 任务板为流水账而非当前状态表；引用时须看最后追加段。建议顶部加“当前状态以 PROJECT_STATUS/STAGE_REPORT 最新段为准” |
| V2-12 | 模块计数口径 | 旧文档 605 已加载、140 未匹配、394+96 | 样本 925 条记录、630 名并集、632 canonical（zram/zsmalloc 双变体）；vendor_boot 435 | 三组集合不同不可相加。140 来源嫌疑大半被 vendor_boot 覆盖，但本机逐字节等同 U1 未证，不能称 140 已逐一对上本机名单 |

## 3. 数字复核（新文档间一致）

- .ko：394+96+435=925 条记录；630 名、632 canonical 的差为双变体，口径自洽。
- KMI：导入唯一 6344、导出唯一 4529、互引 4959 边 mismatch 0、必需集 3905、原厂导出 8692（3328+5364），各新文档一致。
- protected：signed 导出 351、unsigned 4189；96/96 system_dlkm 签名、vendor 829 未签名，各处一致。
- FD 三代哈希与 14/14 静态验收在 BUILD_MATRIX/STAGE_REPORT 一致；均为 UNVERIFIED、禁止刷写。
- stage1 dropbear :2222、NCM 172.16.42.1/24 与 INITRAMFS 设计的分端口倾向一致；stage2 OpenSSH 22 未冲突。

## 4. 证据等级提醒

1. 原厂对照 CRC 全等证明样本自洽，不证明候选自建内核兼容；fragment 仍须两版 symvers 洗清。
2. dtbo 参数为同版本官方样本离线实测，不等于本机双供身份或 Linux modeset/触摸解码已验证。
3. 官方包六步核验为文件级证据；逐分区 verify、ARB 设备侧、恢复演练未做。
4. 静态回归 54 pass 为静态/合成检查，不是启动、KMI、恢复验证（脚本输出亦明示）。
5. 主线 DTS 骨架全 disabled/TODO，未编译未启动；不得称主线支持已落地。

## 5. 建议的最小同步动作（不改历史正文）

1. RESEARCH_INDEX 追加新文档指针与“当前状态”段：基线 r15、KMI 样本侧 PASS/候选待证、固件文件级就绪、探针 NO-GO、回归 54/168。
2. PROJECT_STATUS/TASK_BOARD 顶部加时点指针，明确顶部为历史时点、最新段为准。
3. RISK_REGISTER 顶部计数改 66 条并同步最高残余；STAGE_REPORT 后续版同步。
4. 旧 8d05 文档引用处在索引层统一标注 R-065 修正，关键结论待 r15 复核清单化。

## 6. 未发现冲突的核心结论

R-001、vendor 路线、DT 单发布、RAM-only、super/整槽禁区、generation 回滚边界、官方包唯一恢复骨干、第三方 REC 辅助、CN/Global 不混用、UNVERIFIED 产物禁止刷写、探针须 ★备份+单独授权——新旧文档一致。
