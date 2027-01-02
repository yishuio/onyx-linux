# ONYX-LINUX CHANGELOG

## 2027-01-02
- USB gadget 枚举突破（V57，38.4 MHz 参考时钟档位）、RNDIS/串口 shell/SSH 自启（V58–V61）、EFI 内核回归（V62）、UKI 组装（V63，未上机）。
- 常驻引导载体真机安装并正常引导 Android；英文界面版异常已切回中文原版。
- 存储 256 版布局切分完成（在线收缩 + fastboot 写 GPT），三新区建立，格式化进行中。
- 新增 docs/boot-chain/UPDATE_2027-01-02.md；README 进度更新。

## 2026-12-24（云端自主研究+构建）
- UEFI/驱动/内核/NixOS 四份主报告、构建审计、验收脚本。
- 补丁移植清单、KMI 工具、风险登记、面板/触摸、音频/充电、USB/DT-ACPI/固件样本、恢复清单、桌面前置、一致性审计、探针手册、路线图、修正与风险补充。
- FD 构建成功，补丁镜像静态验收 14/14；产物 UNVERIFIED。
- 全套打包 onyx-linux-research-2026-12-24.tar.gz，SHA256 d6272ad08aa12288d50709c4c7e3f15c95c9eecfbeefc30927e48aa86a01e476（含 FD，构建后版；后续整合将重新打包并在此追加新哈希，不覆盖旧记录）。
- 多轮备份 backups/2026-12-24-0206…0326，SHA256 校验通过（同卷）。

## 2026-12-24（全面云端研发授权，Integration）
- 建立并行工作流：构建审计/SBOM/补丁、交接+KMI、主线+驱动矩阵、NixOS+双系统/恢复+CI。
- 新增整合文档：PROJECT_STATUS/TASK_BOARD/DECISION_LOG/EVIDENCE_INDEX/RISK_REGISTER/BUILD_MATRIX/DRIVER_MATRIX/MAINLINE_MIGRATION_ROADMAP/RECOVERY_STATUS/STAGE_REPORT_2026-12-24。
- 整合后重新打包：onyx-linux-research-2026-12-24.tar.gz 3.9M/81条目，SHA256 13b336fb6c7313889d15e6a8440145a86d4f7eeafcf44a6ba1850c26a610330b；备份 backups/2026-12-24-integration/ 71文件校验OK（同卷）。
- 静态回归整合复跑：51 pass/0 fail/2 skip，链接132条0断裂。

## 2026-12-24 下一批（批次4a/stub/0008）
- 新增 DT_PLATFORM_AUDIT.md、GKI_STUB_CONFIG.md、PATCH_0008_ALIGNMENT.md；TASK_BOARD/PROJECT_STATUS 追加更新。
- 静态回归复跑 51 pass/0 fail/2 skip，链接138条0断裂。
- 重新打包 onyx-linux-research-2026-12-24.tar.gz 3.9M/89条目，SHA256 a41f11bd0e15acee3af5d4fbd02e47e69dc580bc2878f372a7e00130e098af07；备份 backups/2026-12-24-batch4a/ 68文件校验OK（同卷）。

## 2026-12-24 实现准备批（驱动骨架/SEC管线/HANDOFF修正）
- 新增 edk2/OnyxDtPublishDxe/ 骨架（UNVERIFIED，未构建FD）、SEC_ARG0_PIPELINE.md、patches/0004/0005草案+说明；HOB GUID定版 ff0fe7a7-c766-4676-8a80-9b120b2c0316/48B。
- HANDOFF_DESIGN §12 三处修正回填（原文不变）。
- 静态回归 51 pass/0 fail/2 skip，链接145条0断裂；驱动gcc/clang语法检查PASS，SEC草案文本检查22/22。
- 重新打包 onyx-linux-research-2026-12-24.tar.gz 4.0M/100条目，SHA256 4e0f5b12080ff0de0b77d125fa36d3e9aad7caf7af9c9e48d8a8c8a596313883（打包时点版，含FD产物与edk2骨架）；备份 backups/2026-12-24-implprep/ 77文件校验OK（同卷）。

## 2026-12-24 构建树核对批（纯文本部分）
- 新增 BUILD_TREE_TEXT_CHECK_2026-12-24.md（sha256 6c4f8b5f…）、SEC_ARG0_A1A6_AUDIT.md（sha256 9cf66056…）。
- 核对全一致（0003 hunk头行号瑕疵除外）；A1/A2/A3/A5/A6 PASS，A4共享未知。
- 骨架接入/实际构建 BLOCKED：克隆树执行风险拦截待用户针对性 plain-words 确认；apt工具缺失实测。静态回归51/0/2。

## 2026-12-24 骨架接入构建批
- 用户确认后：真实 git/pip 核对、0003 diff 修正、apt 重装（日志10）、骨架移入 onyxPkg+DSC/FDF（patches/0006）。
- 首构建失败日志11（AllocatePages签名/CopyMem const 2错误）修正后构建成功日志12：51 images，FVMAIN free2424B。
- 新产物 artifacts/onyx-fd-skeleton-UNVERIFIED/ FD 54b148180882e7473a0582ef089c79cc9c3fbd3c823880ddecfffc8e3eba4843、img b919ad959a6539624c68972ec58b260f6a474b911fb625c542a360ad0b38dc35，验收14/14 UNVERIFIED。报告 BUILD_SKELETON_2026-12-24.md。

## 2026-12-24 SEC生产端HOB批
- 备份backups/2026-12-24-sec-hob-pre/后手工落位0004+0005，守卫本体edk2/SecOnyxHandoff/原创实现，真实diff导出patches/0007-sec-producer-hob-applied.patch（SHA256 412154cc…）。
- 构建日志13首成（M2被DEBUG消除）补标记后日志14 Success 51 images；新产物artifacts/onyx-fd-sec-hob-UNVERIFIED/ FD c3c51e90ac45e29a42d655ef57da8403963a7e7bf00f1ad63d7952f526fa7e3f、img 64ae5dd9e4b6534b102c2341e9fd39c931c194827670e9072d5d60fbaf931178，验收14/14 UNVERIFIED。

## 2026-12-24 SEC守卫测试/A4审计/探针清单批
- 新增 scripts/test-sec-guard-synthetic.py（53/53 PASS，负例为主）并接入 run-static-checks（52 pass/0 fail/2 skip，链接151条0断裂）。
- 新增 SEC_ARG0_A4_SHARED_AUDIT.md（A4树内文本PASS，38 PlatformSecLib不写x19，树外ABL未知）、PROBE_HOST_CHECKLIST_REVIEW_2026-12-24.md（NO-GO不变）。
- 备份 backups/2026-12-24-sec-guard-batch/ 90文件SHA256校验OK（同卷）；重新打包（哈希见本批汇报，打包后记录避免自引用）。

## 2026-12-24 并行批（第三方ROM/REC影响+备份手册，固件下载同时）
- 新增 docs/recovery/THIRD_PARTY_ROM_REC_IMPACT.md、docs/risk/BACKUP_COLLECTION_RUNBOOK.md；TASK_BOARD/PROJECT_STATUS 追加（未覆盖并行任务内容，未碰 firmware/）。

- 2026-12-24 CI增强：check-patches-hob-docs 27/27，静态回归 53/0/2。

## 2026-12-24 固件样本下载核验批
- 下载 onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz（10,781,814,919B，MD5 ee24015b1823b0e01f1c55cf4b82c2e8，SHA256 b3a4f529c5e14b4c8ef6dc4f7ca2a55ff4fbee57969a2bbe3f134542a95c7618），双索引+官方域名核验，溯源 firmware/PROVENANCE.md。
- 新增 scripts/sparse2raw.py、scripts/lp-unpack.py；提取 .ko 925 条记录/并集630，ko-manifest.tsv。firmware/ 不进打包。

## 2026-12-24 KMI真实分析批
- 新增 scripts/kmi-real-analysis.py、scripts/extract-stock-kernel-exports.py 与 docs/kernel/KMI_REAL_ANALYSIS_2026-12-24.md；产物 artifacts/kmi-2026-12-24/（符号名/CRC/哈希，无专有二进制）。
- 真实样本结论：925条.ko全解析，导入CRC冲突0、互引mismatch 0、module_layout CRC全同；原厂内核导出8692条，vendor必需3905/3905全等，kmi-check PASS。
- 基线修正：样本对应ACK r15 commit 4a507830d890，8d05为设备KSU内核分支HEAD；候选构建被执行风险拦截，待用户明确批准。

## 2026-12-24 并行线G（分区布局细化）
- 新增 docs/recovery/DUAL_BOOT_PARTITION_LAYOUT.md（DESIGN ONLY/UNVERIFIED）：ESP 1GiB+linux 64GiB推荐档与三档对照、尺寸推导、COW预留公式、FBE格式化重建假设、OTA/线刷/第三方相互作用、PL门禁清单；记录super离线证据与旧记录矛盾，不改既有否决结论。未碰设备/GPT。

## 2026-12-24 并行线 K–Y 批量补记（主机侧，未碰设备；历史正文未改）
- K 探针打包：新增 scripts/package-probe-image.py（802行，SHA256 fd8ad5cd…53fe）与 docs/boot-chain/PROBE_IMAGE_PACKAGING.md；确定性 initrd、UKI 组装/19项静态验收、systemd-boot entry 渲染，拒绝 .dtb 段/XZ/空 authorized_keys/已签名 stub；自测25/25，回归升至54 pass/0 fail/2 skip。真实 stub/kernel 组装当时未关闭。
- L 风险登记：RISK_REGISTER.md 追加更新段；R-035 KMI CRC 残余高→中（门禁不变），R-004 super 矛盾不关闭，新增 R-064 签名/protected 第二道门（残余高）、R-065 ACK 基线误认/文档漂移、R-066 super 余量误用；候选构建未记录 protected/unprotected 两表条数与交集即 KMI 验收不完整。
- M 证据索引：EVIDENCE_INDEX.md 追加 V2 新证据（16→82行，SHA256 05f90fd4…bdb5），UEFI/固件/KMI/硬件/设计/CI 分级入册，42条路径抽查全在；候选 symvers 未预称、探针/★备份/异地/U1 未关闭。
- N 决策日志：DECISION_LOG.md 追加3条（14→17行，SHA256 0ac1a3f2…f8f15）；L0 首发子集冻结生效、分区推荐档 ESP 1GiB+linux 64GiB（设计取值）、签名三选一待决（保留求交/清空明示/重签 system_dlkm，不得默认）。
- O SBOM：SBOM.md 追加 §7（100→175行，SHA256 9ab61b9b…e818）；固件样本来源链、提取工具与自写脚本哈希、ACK r15 与设备 KSU 对照基线登记；专有物料不分发，候选构建产物待回填。
- P 研究包重打包：onyx-linux-research-2026-12-24.tar.gz 10,073,982B/171条目，SHA256 81a6ff97fc870e70ed179323a93178d5ed7bb79e4bf48750493b1ab0619ed7c3（排除 firmware 大文件/research克隆树/backups）；备份 backups/2026-12-24-parallel-p/ 解包校验171/171 OK，同卷不满足异地门禁。
- Q stub 来源评估：新增 docs/boot-chain/SYSTEMD_STUB_SOURCE_EVAL_2026-12-24.md（189行）；首选 Debian trixie arm64 未签名 systemd-boot-efi（loader+stub 同源同版），签名 stub/shim 与第三方散装二进制否决；当时未下载。
- R 一致性审计 V2：新增 docs/CONSISTENCY_AUDIT_V2.md（55行，72份Markdown/9,920行）；核心路线无新冲突，登记12条冲突/滞后（ACK 基线、顶部状态、风险计数≥66、索引覆盖等）；回归54/0/2、链接168条0断裂（审计时点）。
- S 索引补收：RESEARCH_INDEX.md 追加补收段（114→196行，SHA256 7c3e8755…f1524）；73份Markdown覆盖缺漏0，相对链接227条0断裂，回归54/0/2。
- T 状态口径：PROJECT_STATUS.md（80→98行）与 TASK_BOARD.md（122→144行）各追加当前口径更新段，历史前缀哈希逐字一致；决策队列更新为候选定版→备份采集→探针授权→第三方与划区先后→GPT实施；链接234条0断裂。
- U r15 基线复核：新增 docs/kernel/R15_BASELINE_RECHECK_2026-12-24.md（81行），USB/GKI stub/fragment 三份旧文档追加指针；核心结论以样本 IKCONFIG 实测成立，两修正：TMPFS_XATTR/POSIX_ACL 样本为关（pin 前提作废）、USB_DWC3_QCOM 已内建样本 final。
- V stub 下载提取：Debian trixie systemd-boot-efi 257.13-1~deb13u1 arm64 未签名包提取至 artifacts/systemd-stub-debian-trixie-UNVERIFIED/（linuxaa64.efi.stub 97,280B SHA256 2ca0d2b4…dcf94、systemd-bootaa64.efi 同版，证书表为空，头部余量19,912B）；真实 stub+合成 kernel/initrd 组装19项全过、ACCEPT_STATIC_ONLY；SBOM 追加 §8。InRelease PGP 未验，不宣称签名链已验。
- W vendor/odm 离线清单：截至本补记时点无产出文件落盘，未完成，不预称（ACDB/mixer/ACF 清单仍缺）。
- X fragment 修正评估：docs/kernel/ACK_FRAGMENT.md 追加段（120→175行，SHA256 94d21133…d8ad4），构建输入未动；fragment 口径修正为7新增+1 pin，TMPFS 两项降级普通新增待 CRC 洗清，处置预登记（保留出 symvers，mismatch 二分归因）；check-fragment 自测15/15，回归54/0/2、链接242条0断裂。
- Y .cmdline 编码核对：SYSTEMD_STUB_SOURCE_EVAL 追加 §8、PROBE_IMAGE_PACKAGING 追加 §7；UAPI/systemd257 手册不规定编码，ukify 按8位文本、stub 逐字节拓宽不做 UTF-8 解码，故现脚本 UTF-8 存储仅在 ASCII 子集内一致，非 ASCII 禁用；validate_cmdline 加 ASCII-only 校验为遗留硬化项。
- 同期未关闭（不因本补记改变）：ACK 候选内核构建结果未落盘（artifacts/kmi-candidate-2026-12-24/ 为空）、J WiFi/蓝牙离线清单无产出文件、探针 NO-GO（★备份/异地/绑定哈希单独授权未满足）、一切产物 UNVERIFIED 禁止刷写。

## 2026-12-24 并行 CL（面板身份回填整合，主机侧，未碰设备；历史正文未改）
- 依据 docs/hardware/PANEL_IDENTITY_2026-12-24.md（SHA256 c5d0e477…4fcc）：本机面板节点身份定版 o10u_42_02_0a（采集包 panel_name + cell-id 长 13 + wp 长 8 B 三字段互证），tm/csot、触摸固件、strap 电平、DDIC 仍未知。
- append-only 追加：RESEARCH_INDEX.md、EVIDENCE_INDEX.md 各加面板身份回填节（证据行含全文哈希与取代关系）；PROJECT_STATUS.md 追加 CL 段取代 V2-08 面板分句的一部分；TASK_BOARD.md 追加 CL 状态表。DRIVER_MATRIX/DESKTOP_UPDATE/TOUCH_CALIBRATION 旧表述由追加段取代、未直接改写（DRIVER_MATRIX 哈希登记同步留待专门集成批）。
- 不变：Linux 面板/触摸零验证，L0 冻结、G1/G3 门禁、探针 NO-GO；换屏/换机后身份结论失效须重采。

## 2026-12-24 并行批 V3 批量补记（DA 索引补收，主机侧，未碰设备；历史正文未改）

> 依一致性审计 V3（docs/audit/CONSISTENCY_V3_2026-12-24.md）V3-01：RESEARCH_INDEX.md 追加补收 V3 段（当前口径取代段 + 专题/脚本/草案/补丁指针）、EVIDENCE_INDEX.md 追加 V3 入册段、本节批量补记同期并行产出。下方为批次汇总口径，各线细节以专门报告为准；静态/合成 PASS 非构建/启动/KMI/恢复/真机验证。

- 设备只读采集回填（CE/CL/CP）：用户上传 onyx-muse-collection-20261224.zip（SHA256 33b999da…8015，11:39 快照，证据 13/13 OK），整合 docs/evidence/DEVICE_COLLECTION_2026-12-24.md；槽 _a、同版本 OS3.0.303.0.WOLCNXM、面板定版 o10u_42_02_0a、电池 O10U_7550mah_90w 设计 7550 mAh（charge_full 不自洽不标定）、COW none（时变）、super 块设备 11.0 GiB 子项关闭而 metadata 7.5 GiB 为真实值、尾部 3.5 GiB 成因未知禁用（旧「1.46 GiB 未分配/疑误读」作废）；采集包≠备份，★备份/异地仍缺，探针 NO-GO 不变。
- 候选 ACK 内核构建：用户 11:07 确认后 r15+fragment 构建进行中，审计时点 artifacts/kmi-candidate-2026-12-24/ 为空，无 symvers/protected 两表，不得预称 KMI 通过；关闭标准与签名三选一待定不变（R-064 残余高）。
- 启动链新风险面：SecureBoot 字符串归因关闭（BU，非启用证据）；SiPolicy 删除回调 =0 仍注册（CA 评估 + CN 禁用补丁草案未构建 + CU 探针介质纪律清单）；EFI 变量面 V-1..V-9 后端持久性未知（BL）；ramoops/pstore 默认启用冲突（AW）；探针日志模板（AV）与证据包脚本（AZ，合成 13/13）。RAM-only 零写入前提弱化，探针前须定版登记。
- 硬件离线清单批：GPU 闭包 88 件（AA）、Turnip 裸 id 匹配（AY）+ check-turnip-id.py、Gallium 无 KGSL 后端（BP）、Zink 路线设计（CD）、UFS（AB）、ADSP 链（BB）、音频/充电离线（I）、传感器/haptics/NFC/指纹（AC）+ parse-dtbo-sensors.py、按键/振动/LED（AN）、IR/LED（BM）、热管理（AP）、电源/挂起（AL）、reserved-memory 全表（BF）、USB 角色/PD（AM）、相机/基带排除（AD）、super metadata/成因（CF/CO）。均为离线样本/源码证据，Linux 功能验证为零，L0 冻结不变。
- 固件闭包需求侧：369 token 需求清单（AS）、vendor/odm 供给求交契约（BO）、mdt 分段契约（BV）+ check-mdt-segments.py（BX，自测 22/22）；vendor-odm-manifest.tsv 未落盘，供给侧未闭包，不得宣称满足。专有固件不打包不分发。
- 恢复/OTA：恢复纸面演练 S1–S8（AH，文件级 PASS、骨干未成立）、vbmeta 哈希链 15 分区复算+hashtree 2/8 吻合（BK）、hashtree 剩余 6/8 复算设计（CJ）+ check-hashtree-super.py、OTA 风险评估（CW，备份—探针窗口冻结 OTA）。
- NixOS/触摸批：stage1 接线（BC）、公钥单点注入（BD）+ check-authorized-keys.py（43/43）、dropbear -D 语义与 ≥2025.87 版本门、flake 复检（AE）与显式化（AX）、桌面更新（AF）、电源策略草案（AR）、契约草案（BG）、Mesa overlay 草案（CI）；触摸校准（BA）/守护（BE）/帧回放（BR）设计 + thp-decoder（AT，34/34）、touch-events（BJ，43/43）、thp-frame-replay（BW，24/24）、校准拟合设计（BZ）+ calibration-fit.py。草案未求值未构建，真实帧/身份未定版。
- CI 回归接线：AU 批（证据哈希/battery-guard 47/47/L0 闭包接入，58/0/3）→ BT 二批（八自测接入，66/0/3）→ BY 禁止项扫描接入（68/0/3）→ CB 四批（mdt 22/22 + thp 回放 24/24 接入，70 pass/0 fail/4 skip、链接 336 条 0 断裂，11:47 CST 实跑）；SKIP 含固件包 SKIP-LARGE 与 mdt 真实供给未对账，不折入 PASS。
- 汇报/审计：阶段报告 V3（CT）、一页简报 V3（CX）、一致性审计 V3（V3-01..13，核心路线无新冲突）、上游协作草案（AJ，未发送）；风险实际至少 66 条，新风险面编号/挂父条待集成批（V3-12）。
- 研究包实测回填：onyx-linux-research-2026-12-24.tar.gz 本批实测 10,815,889 B，SHA256 876089cee4cab19e0d06c4030780b756f4203f55ce05235ca13cb5f7ac498a43（时点快照，并行新文件未必全含；同卷不满足异地门禁）。旧记录哈希为历史时点，不覆盖。
- 同期未关闭（不因本补记改变）：候选 symvers/protected 交集、W/J 供给清单、hashtree 6/8 执行、★备份+异地、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；一切产物 UNVERIFIED 禁止刷写，探针 NO-GO。

## 2026-12-24 并行 DO/DY（研究包重打包 V4 与哈希登记同步，主机侧，未碰设备；历史正文未改）
- DO 重打包：onyx-linux-research-2026-12-24.tar.gz 10,965,410 B/265 条目（CK 245 条目 +20/-0），SHA256 dced20bca5ed6c0df733b5bff0870443c476e6f0cb9f58c761f468cbcbaf3daa（快照 2026-12-24 11:56:31 Asia/Shanghai）；排除 firmware 专有内容/research 克隆与 ACK 构建树/backups，仅留 5 个 firmware 元数据文件；备份 backups/2026-12-24-parallel-do/ 解包校验 265/265 OK，同卷不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写。
- DY 登记同步：EVIDENCE_INDEX.md 两处研究包登记行按 DN 惯例更新至新哈希（旧 CK 哈希以 876089ce…8a43 前缀保留）并追加 DY 节，RESEARCH_INDEX.md 追加现行指针段取代 V3 段旧值，本节补记；DY 复算大小/哈希/条目数与 DO 登记一致。同期 check-evidence-hashes.py 另有 2 项并行接线漂移（CI_STATIC_CHECKS.md、run-static-checks.py）非本线范围、未竞写，待接线线收尾同步；探针 NO-GO 不变。

## 2026-12-24 并行 EJ（官改口径共享看板回填，主机侧，未碰设备；历史正文未改）
- 依据用户 2026-12-24 11:59 Asia/Shanghai 说明（当前为官改系统、改动很少、底层与官方通用，super 7.5 GiB 或源于此）及并行 EF 的 SUPER_CAUSE §8 / SUPER_METADATA §8，append-only 回填 PROJECT_STATUS.md、TASK_BOARD.md、RISK_REGISTER.md、DECISION_LOG.md、RECOVERY_STATUS.md、EVIDENCE_INDEX.md 与本节。
- 口径更新：super 成因最可信解释收窄为官改制作/刷入重建 LP metadata（形态+自述、具体环节未证），成因排查降为可选；官方同版本样本基线维持。R-004 不整体关闭（GPT/PL-02 仍缺），尾部禁用、OTA 单独评估、★备份/异地、U1 未证、探针 NO-GO 全部不变；「不必在意」不构成任何设备动作授权。

## 2026-12-24 并行批 V4 批量补记（EM 索引补收，主机侧，未碰设备；历史正文未改）

> RESEARCH_INDEX.md 追加 V4 补收段（约 12:04 Asia/Shanghai
> 盘点：排除 firmware/research/backups/artifacts/edk2 与
> `__pycache__` 后 215 个文件、42 个未提及，逐项补收并单列
> staging-login README；并行线仍在落盘，时点后新文件留下一轮）。
> 下方为 V3 补记与 DO/DY、EJ 节之后批次的汇总口径，各线细节
> 以专门报告为准；静态/合成 PASS 非构建/启动/KMI/恢复/真机验证。

- 官改口径（EF/EJ）：用户 11:59 说明当前为官改系统、改动很少、
  底层与官方通用，super 7.5 GiB 或源于此；SUPER_CAUSE/
  SUPER_METADATA 追加 §8、共享看板 append-only 回填（见上方 EJ
  节）。成因最可信解释收窄为官改制作/刷入重建 LP metadata
  （具体环节未证），官方同版本样本基线维持；R-004 不整体关闭，
  尾部禁用、OTA 单独评估、U1 未证、探针 NO-GO 不变，
  「不必在意」不构成设备动作授权。
- 状态/决策/风险 V3 集成（DB/DM/DG）：DECISION_LOG/RISK_REGISTER
  追加（风险至少 72 条 R-067..R-072，SiPolicy/pstore/签名/Mesa
  待决项明示不默认）、PROJECT_STATUS/TASK_BOARD V3 段、
  BUILD_MATRIX/RECOVERY_STATUS V3 段；三道门（候选 symvers+
  protected 交集、★备份+异地、绑哈希探针授权）未跨。
- Mesa 线（CM/DH/DP）：pin Mesa 26.3.3 默认含 KGSL/Zink 但无
  Adreno 825 条目，overlay 理由变为回移条目；patches-draft/
  mesa-825-backport.md 草案 /tmp 试打 checker 9/0（未应用未构建），
  MESA_OVERLAY_LANDING 落地契约定版（一补丁零选项差集，
  M0 路径 A/B 未定不物化）。
- staging 线（DE/DL/DS/DW/EE/EK）：登录段定版、模板三件套设计、
  T1 模板入仓 nixos/stage1/staging-login/、materializer
  scripts/materialize-staging-login.py 自测 26/26、T3 合成端到端、
  dropbear 冒烟准备 T5；真实钥注入仍为用户动作，空钥 fail-closed
  不变，SSH 不得宣称就绪。
- 启动链哈希线（CK 增量/DQ/DX/EN）：整分区哈希不等不能判改动；
  区段采集清单设计、样本区段/块图冻结表与 params JSON 落盘、
  VBMETA_CHAIN §7 盐归纳更正（boot 内嵌描述符盐与顶层不同，
  数值结论不变）；本机区段采集未授权未执行，U1 未证。
- 硬件补扫（CV/CY/EH）：dtbo 板级热区全表与 reserved-memory
  补扫关闭 AP/BF 对应缺口（离线样本，U1 未证）、battery-guard
  阈值登记（数值未改、标定待实测）；parse-dtbo-thermal.py、
  parse-dtbo-reserved.py 落盘。
- desktop/输入（DU/EA）：onyx-desktop host D0–D3 分档设计、
  中文输入与缩放决策材料（缩放 2 冻结、Fcitx5+Rime 推荐待实测、
  用户勾选待回）；未求值未构建，L0 冻结与 G 门序不变。
- 恢复/OTA（DI/DR/DZ）：scripts/parse-ota-payload.py 自测 22/22
  与 ota-reference 三份对照名单落盘（无真实 OTA 样本解析，
  L-006/PL-04 未关闭）；hashtree 执行准备定版执行门与禁降级
  开关，真实六分区以实际复算登记为准、未跑满不记 8/8，
  FEC 未验、G-D5 关闭口径不变。
- CI 接线与哈希同步（DF/DJ/DK/DN/DY 等）：hashtree/media-scan/
  calibration-fit/OTA 解析器等自测陆续接入回归；CI 文档记录的
  时点实跑为 77 pass / 1 fail / 8 skip（约 12:02，链接 686 条
  0 断裂），唯一 FAIL 为证据哈希登记并行漂移，预期转 PASS
  尚未以复跑实测登记、不得当作已实跑口径；SKIP-LARGE 固件包
  不折入 PASS。研究包 DO 重打包与 DY 登记同步见上方专节，
  本节不登记新包哈希。
- 汇报/审计 V4（EO/EP 与一致性 V4）：STAGE_REPORT_V4、
  BRIEFING_V4、CONSISTENCY_V4 落盘（12:01–12:03 口径），
  核心路线无新冲突，未跨之门与不可宣称清单重申。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected
  交集与签名三选一、vendor/odm 供给 manifest 与固件供给闭包、
  ★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平
  补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；
  一切产物 UNVERIFIED 禁止刷写，探针 NO-GO。
- EM 补收期间新落盘：决策队列一页版（ER）与 dropbear 源码
  自建评估（EQ，评估/设计 only）已同批补入 RESEARCH_INDEX
  V4 段；其后并行新文件留下一轮补收。

## 2026-12-24 并行 EL/ES（研究包重打包 V5 与哈希登记同步，主机侧，未碰设备；历史正文未改）
- EL 重打包：onyx-linux-research-2026-12-24.tar.gz 11,069,813 B/292 条目（DO/V4 265 条目 +27/-0），SHA256 e29ec4df674621f0fbae8d04302602780d1d38c59d93ddb67d1429a9cd833554（快照 2026-12-24 12:02:56 Asia/Shanghai）；排除 firmware 专有内容/research 克隆与 ACK 构建树/backups，仅留 5 个 firmware 元数据文件；备份 backups/2026-12-24-parallel-el/ 解包校验 292/292 OK，同卷不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写，候选目录快照时仍空不宣称 KMI。
- ES 登记同步：EVIDENCE_INDEX.md 两处研究包登记行按 DN/DY 惯例更新至新哈希（旧 DO 哈希以 dced20bc…3daa 前缀保留）并追加 ES 节，RESEARCH_INDEX.md 追加现行指针段取代 DY 段旧值，本节补记；ES 复算大小/哈希/条目数与 EL 登记一致。同期 check-evidence-hashes.py 若另有并行接线漂移非本线范围、未竞写，待接线线收尾同步；探针 NO-GO 不变。

## 2026-12-24 并行 EV（证据登记漂移收尾同步，主机侧，未碰设备；历史正文未改）
- EV 复核漂移链：开工 check-evidence-hashes.py 51 PASS / 2 FAIL / 1 SKIP（CI 文档 EH 追加与研究包 EL 重打包 V5 两处登记漂移），同期 EH/ES 同批同步后一度 55 PASS / 1 FAIL / 1 SKIP（DY 节旧研究包全文哈希），ES 改前缀保留后消除；EV 在 EVIDENCE_INDEX.md append-only 追加 EV 节登记收尾口径，未竞写同期登记行。
- 收尾实跑（2026-12-24 12:05 Asia/Shanghai 前后）：证据哈希 55 PASS / 0 FAIL / 1 SKIP（total 56，唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）；CI 文档 dd127c4c…、回归脚本 309ab39b…、研究包 e29ec4df… 登记与实算一致。哈希吻合非构建/KMI/恢复/真机验证，R-072 不因本时点 PASS 关闭，探针 NO-GO、UNVERIFIED 禁止刷写不变。
- EV 补记：同期 FB 追加 DRIVER_MATRIX.md §8 后证据登记一度 54 PASS / 1 FAIL / 1 SKIP，EV 已同步驱动矩阵登记行至 7c816ca2…（旧 8cf9aaa9… 前缀保留）并在 EVIDENCE_INDEX.md EV 节补记；同步后复跑以 EV 汇报实测为准，R-072 不关闭、探针 NO-GO 不变。

## 2026-12-24 并行 FF（证据登记漂移收尾同步 2，主机侧，未碰设备；历史正文未改）
- FF 复核漂移链：开工（12:06:39 Asia/Shanghai）check-evidence-hashes.py 54 PASS / 1 FAIL / 1 SKIP，唯一 FAIL 为 CI 文档 EU 追加后登记 dd127c4c… vs 实算 cbdd3216…，同期 EU 同批同步后 FF 复核 55 PASS / 0 FAIL / 1 SKIP 并在 EVIDENCE_INDEX.md append-only 追加 FF 节；其后 FG 重打包研究包 V6（11,138,127 B/299 条目，快照 12:07:03 Asia/Shanghai，SHA256 前缀 3658d883…8100，解包 299/299 OK）致登记再漂移 54/1/1，FF 已同步 EVIDENCE_INDEX.md 两处研究包登记行（旧 EL/V5 前缀 e29ec4df…3554 保留，ES/EV 节旧全文改前缀）并 append-only 同步 RESEARCH_INDEX.md 现行指针与本节。
- 同步后复跑结果以 FF 汇报实测为准（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）；哈希吻合非构建/KMI/恢复/真机验证，同卷快照不满足异地门禁，R-072 不关闭，探针 NO-GO、UNVERIFIED 禁止刷写不变。

## 2026-12-24 并行 FL（研究包 V6 登记同步复核，主机侧，未碰设备；历史正文未改）
- FL 复核 FG 研究包 V6：onyx-linux-research-2026-12-24.tar.gz 11,138,127 B/299 条目（EL/V5 292 条目 +7/-0），SHA256 前缀 3658d883…8100（快照 2026-12-24 12:07:03 Asia/Shanghai）；FL 复算大小/哈希/条目数与 FG 登记一致，根目录包与 backups/2026-12-24-parallel-fg/ 副本 cmp 逐字节一致，解包校验 299/299 OK（FG 记录）。
- 登记同步状态：同期 FF 已先行同步 EVIDENCE_INDEX.md 两处研究包登记行至 V6 全文哈希（旧 EL/V5 前缀 e29ec4df…3554 保留）并 append-only 同步 RESEARCH_INDEX.md 现行指针与本文件 FF 节；FL 仅 append-only 追加复核节，未竞写登记行。FL 复跑 check-evidence-hashes.py 55 PASS / 0 FAIL / 1 SKIP（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS），研究包登记行实测 PASS。
- 边界不变：同卷快照不满足异地门禁，专有 firmware/ 不进包，快照后并行新文件不在包内，候选目录快照时仍空不宣称 KMI、供给 manifest 仍缺，包内 artifacts UNVERIFIED 禁止刷写，哈希吻合非构建/KMI/恢复/真机验证，R-072 不关闭，探针 NO-GO 不变。

## 2026-12-24 并行批 V5 批量补记（FM 索引补收，主机侧，未碰设备；历史正文未改）

> RESEARCH_INDEX.md 追加 V5 补收段（约 12:10 Asia/Shanghai
> 盘点：排除 firmware/research/backups/artifacts/edk2 与
> `__pycache__` 后 223 个文件、6 个未提及，逐项补收并单列
> ota-reference README 路径行；补收期间新落盘简报 V6 同批
> 补入，其后并行新文件留下一轮）。下方为 EM/EL/ES/EV/FF/FL
> 专节之后批次的汇总口径，各线细节以专门报告为准；静态/合成
> PASS 非构建/启动/KMI/恢复/真机验证，计数均带时点。

- V4 口径全线对齐（ET/EY/EZ/FA/FB/FC/FD）：状态/任务/风险/
  决策/SBOM/构建/恢复/驱动/主线/路线图均 append-only 追加
  V4 段，官改口径、P-05M、Mesa pin 26.3.3 无 825 条目、
  staging T1–T3、dtbo 热区/reserved 依据全线一致；三道门
  （候选 symvers+protected 交集、★备份+异地、绑哈希探针
  授权）未跨，工具层完成度不折算门禁进度，风险至少 72 条。
- dtbo 判据机检化与回归（EG/EH/DV）：reserved 14 项判据、
  thermal 自测 11/11、battery-guard 阈值登记一致性接回归
  （真实专有样本记 SKIP、不进研究包）；DV 约 12:07 CST
  全套复跑 80 pass / 0 fail / 9 skip（相对链接 880 条
  0 断裂）、证据哈希 55 PASS / 0 FAIL / 1 SKIP
  （SKIP-LARGE 专有固件包未复算、不折入 PASS）；并行追加
  可使登记再漂移，R-072 不关闭。
- vendor/odm 音频清单（W）：docs/hardware/
  VENDOR_ODM_AUDIO_INVENTORY_2026-12-24.md 落盘，super
  选择性提取链自校验、vendor_a/odm_a 离线实测、音频
  370 行清单、odm Fluence 双套 ACDB、AW+SIA 双功放同
  路径协同；全量 vendor-odm-manifest.tsv 仍缺、供给闭包
  R-070 未满足，专有文件只记路径/大小/哈希、不打包不分发，
  U1 逐字节等同未证、Linux 音频验证为零。
- 决策材料（ER/EW/EQ）：决策队列一页版与用户回复模板
  落盘（②★备份+异地为当前唯一需用户拍板项，报选项不
  连带探针/刷写/分区授权）；dropbear 自建路线定版
  （≥2026.95 + bundled-libtom + 双验，x86_64 上限
  SMOKE_LOGIC_ONLY，T5 仍 BLOCKED、未下载未编译）。
- 汇报/审计 V5–V6（FI/FJ/FE/FW）：STAGE_REPORT_V5、
  BRIEFING_V5、CONSISTENCY_V5（V5-01..08，核心路线无新
  冲突、登记漂移结构性复发）、BRIEFING_V6 落盘
  （12:07–12:09 口径）；研究包 FG 重打包 V6 与 FF/FL
  登记同步见上方专节，本节不登记新包哈希。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected
  交集与签名三选一、vendor/odm 全量供给 manifest 与固件
  供给闭包、hashtree 真实六分区以实际复算登记为准
  （未跑满不记 8/8、FEC 未验）、★备份整镜像+userdata
  文件级+异地快照、GPT/ARB/strap 电平补采、探针单独
  授权（绑哈希）、第三方与划区先后、GPT 实施；一切产物
  UNVERIFIED 禁止刷写，探针 NO-GO。
- FM 补记：复核期间 STAGE_REPORT_V6（FV，12:10 口径）落盘，
  已同批补入 RESEARCH_INDEX V5 补收段；其后并行新文件
  留下一轮补收，探针 NO-GO 不变。
- FM 补记 2：dropbear EQ-1（EX）已关闭取源双验 + 路线 B
  首建，取代上方 V5 节「未下载未编译」时点口径；T5 待
  EQ-2/EQ-3 逻辑冒烟、上限 SMOKE_LOGIC_ONLY，真实钥仍为
  用户动作，探针 NO-GO 不变。

## 2026-12-24 并行 GA（证据登记漂移收尾同步 V6，主机侧，未碰设备；历史正文未改）
- GA 开工（约 12:10 Asia/Shanghai）check-evidence-hashes.py 53 PASS / 2 FAIL / 1 SKIP：FAIL 为 DRIVER_MATRIX.md 登记 7c816ca2… vs 实算 5e71e955…（FS §9 V5 追加）与研究包登记 3658d883… vs 实算 be2f9a7f…（FT 重打包 V7，11,166,359 B/304 条目，快照 12:10:04 Asia/Shanghai，FG/V6 +5/-0，解包 304/304 OK、与备份副本 cmp 一致）。GA 已按 DN 惯例同步 EVIDENCE_INDEX.md 驱动矩阵行/研究包行/哈希绑定行（旧前缀 7c816ca2…b58d、3658d883…8100 保留，EV 节旧全文改前缀）并 append-only 追加 EVIDENCE_INDEX GA 节、RESEARCH_INDEX 现行指针与本节。
- 同步后复跑结果以 GA 汇报实测为准（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）；候选目录仍空不宣称 KMI、供给 manifest 仍缺、hashtree 仍 2/8，同卷快照不满足异地门禁，哈希吻合非构建/KMI/恢复/真机验证，R-072 不关闭，探针 NO-GO、UNVERIFIED 禁止刷写不变。

## 2026-12-24 并行 GC（研究包 V7 登记同步复核，主机侧，未碰设备；历史正文未改）
- GC 复核 FT 研究包 V7：onyx-linux-research-2026-12-24.tar.gz 11,166,359 B/304 条目（FG/V6 299 条目 +5/-0），SHA256 前缀 be2f9a7f…2965（快照 2026-12-24 12:10:04 Asia/Shanghai）；GC 复算大小/哈希/条目数与 FT 登记一致，根目录包与 backups/2026-12-24-parallel-ft/ 副本 cmp 逐字节一致，解包校验 304/304 OK（FT 记录）。同期 GA 已先行同步 EVIDENCE_INDEX.md 研究包登记行/哈希绑定行至 V7 全文哈希并 append-only 同步 RESEARCH_INDEX 现行指针与 CHANGELOG GA 节，GC 未竞写登记行，仅 append-only 追加三处复核节；GC 复跑 check-evidence-hashes.py 55 PASS / 0 FAIL / 1 SKIP（SKIP-LARGE 专有固件包未复算、不折入 PASS），研究包登记行 PASS。同卷快照不满足异地门禁，候选目录仍空不宣称 KMI、供给 manifest 仍缺、hashtree 仍 2/8，包内 artifacts UNVERIFIED 禁止刷写，探针 NO-GO 不变。

## 2026-12-24 并行 FY（索引补收 V6，主机侧，未碰设备；历史正文未改）
- FY 盘点（约 12:12 Asia/Shanghai，口径同 DA/EM/FM：排除 firmware/research/backups/artifacts/edk2 与 __pycache__）范围内 227 个文件、2 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V6 索引补收」节：BRIEFING_V7（GG，12:12 口径）与 CONSISTENCY_V6（核心路线无新冲突、登记漂移量级放大）。BRIEFING_V6/STAGE_REPORT_V6/DROPBEAR_EQ1 已由 FM 同批补收，不重复登记；盘点中一度出现的 .ge-*-append.md 临时草稿已被属主删除，不入索引。研究包指针维持 GA/GC 登记的 FT/V7 口径，本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一、vendor/odm 全量供给 manifest 与固件供给闭包、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；一切产物 UNVERIFIED 禁止刷写，探针 NO-GO。
- FY 补记：复核期间 STAGE_REPORT_V7 落盘，已同批补入 RESEARCH_INDEX V6 补收段；其后并行新文件留下一轮补收，探针 NO-GO 不变。

## 2026-12-24 并行 GM（证据登记漂移收尾 V7，主机侧，未碰设备；历史正文未改）
- GM 开工（12:12:42 Asia/Shanghai）check-evidence-hashes.py 54 PASS / 1 FAIL / 1 SKIP：唯一 FAIL 为研究包登记 be2f9a7f… vs 实算 9c8e914f…（GH 重打包，11,184,943 B/308 条目，快照 2026-12-24 12:12:06 Asia/Shanghai，FT/V7 +4/-0，解包 308/308 OK、与备份副本 cmp 一致）。GM 已按 DN 惯例同步 EVIDENCE_INDEX.md 研究包行/哈希绑定行（旧前缀 be2f9a7f…2965 保留）并 append-only 追加 EVIDENCE_INDEX GM 节、RESEARCH_INDEX 现行指针与本节。
- 同步后复跑结果以 GM 汇报实测为准（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）；候选目录仍空不宣称 KMI、供给 manifest 仍缺、hashtree 仍 2/8，同卷快照不满足异地门禁，哈希吻合非构建/KMI/恢复/真机验证，R-072 不关闭，探针 NO-GO、UNVERIFIED 禁止刷写不变。


## 2026-12-24 并行 GN（研究包 V8 登记同步复核，主机侧，未碰设备；历史正文未改）
- GN 复核 GH 研究包 V8：onyx-linux-research-2026-12-24.tar.gz 11,184,943 B/308 条目（FT/V7 304 条目 +4/-0），SHA256 前缀 9c8e914f…98d3（快照 2026-12-24 12:12:06 Asia/Shanghai）；GN 复算大小/哈希/条目数一致，根目录包与 backups/2026-12-24-parallel-gh/ 副本 cmp 逐字节一致，解包校验 308/308 OK（GH 记录）。GN 开工 check-evidence-hashes.py 53 PASS / 2 FAIL / 1 SKIP（驱动矩阵 GJ §10 追加与研究包 GH 重打包两处登记漂移）；GN 已按 DN 惯例同步 EVIDENCE_INDEX.md 驱动矩阵行至 GJ §10 后全文哈希（旧前缀 5e71e955…a035 保留），同期 GM 已先行同步研究包登记行/哈希绑定行至 V8 全文哈希并 append-only 同步 RESEARCH_INDEX 现行指针与 CHANGELOG GM 节，GN 未竞写研究包登记行，仅 append-only 追加三处复核节；追加前复跑 check-evidence-hashes.py 55 PASS / 0 FAIL / 1 SKIP（SKIP-LARGE 专有固件包未复算、不折入 PASS），驱动矩阵与研究包登记行 PASS。同卷快照不满足异地门禁，候选目录仍空不宣称 KMI、供给 manifest 仍缺、hashtree 仍 2/8，包内 artifacts UNVERIFIED 禁止刷写，探针 NO-GO 不变。

## 2026-12-24 并行 GL（索引补收 V7，主机侧，未碰设备；历史正文未改）
- GL 盘点（约 12:13 Asia/Shanghai，口径同 DA/EM/FM/FY：排除 firmware/research/backups/artifacts/edk2 与 __pycache__）范围内 228 个文件、1 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V7 索引补收」节：CONSISTENCY_V7（约 12:12–12:13 口径，核心路线无新冲突、dropbear EQ-1 实质推进、登记漂移结构性复发）。BRIEFING_V7/CONSISTENCY_V6/STAGE_REPORT_V7 已由 FY 同批补收，不重复登记。研究包指针维持 GM/GN 登记的 GH/V8 口径，本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一、vendor/odm 全量供给 manifest 与固件供给闭包、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；一切产物 UNVERIFIED 禁止刷写，探针 NO-GO。

## 2026-12-24 并行 GY（证据漂移收尾 V8，主机侧，未碰设备；历史正文未改）
- GY 开工（12:14:32 Asia/Shanghai）check-evidence-hashes.py 53 PASS / 2 FAIL / 1 SKIP：FAIL 为 DRIVER_MATRIX.md 登记 493e08f5… vs 实算 418cd071…（GV §11 V7 追加，390→420 行）与研究包登记 9c8e914f… vs 实算 cb676176…（GS 重打包 V9，11,214,391 B/312 条目，快照 2026-12-24 12:13:57 Asia/Shanghai，GH/V8 +4/-0，解包 312/312 OK、与备份副本 cmp 一致）。GY 已按 DN 惯例同步 EVIDENCE_INDEX.md 驱动矩阵行/研究包行/哈希绑定行（旧前缀 493e08f5…b71、9c8e914f…98d3 保留）并 append-only 追加 EVIDENCE_INDEX GY 节、RESEARCH_INDEX 现行指针与本节。
- 同步后复跑结果以 GY 汇报实测为准（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）；候选目录仍空不宣称 KMI、供给 manifest 仍缺、hashtree 仍 2/8，同卷快照不满足异地门禁，哈希吻合非构建/KMI/恢复/真机验证，R-072 不关闭，探针 NO-GO、UNVERIFIED 禁止刷写不变。

## 2026-12-24 并行 GX（索引补收 V8，主机侧，未碰设备；历史正文未改）
- GX 盘点（约 12:15 Asia/Shanghai，口径同 DA/EM/FM/FY/GL：排除 firmware/research/backups/artifacts/edk2 与 __pycache__）范围内 232 个文件、3 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V8 索引补收」节：BRIEFING_V8（GU，12:13 口径）、STAGE_REPORT_V8（GT，汇总至 12:13）与 DROPBEAR_EQ23（GB，EQ-2/EQ-3 逻辑冒烟 SMOKE_LOGIC_ONLY、非 SMOKE_PASS_T5）。CONSISTENCY_V7 已由 GL 同批补收，不重复登记。研究包指针维持 GY 登记的 GS/V9 口径，本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一、vendor/odm 全量供给 manifest 与固件供给闭包、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；一切产物 UNVERIFIED 禁止刷写，探针 NO-GO。

## 2026-12-24 并行 HA（研究包 V9 登记同步复核，主机侧，未碰设备；历史正文未改）
- HA 复核 GS 研究包 V9：onyx-linux-research-2026-12-24.tar.gz 11,214,391 B/312 条目（GH/V8 308 条目 +4/-0，新增简报 V8、阶段报告 V7/V8、一致性 V7），SHA256 前缀 cb676176…4157（快照 2026-12-24 12:13:57 Asia/Shanghai）；HA 复算大小/哈希/条目数一致，根目录包与 backups/2026-12-24-parallel-gs/ 副本 cmp 逐字节一致，解包校验 312/312 OK（GS 记录）。同期 GY 已先行同步 EVIDENCE_INDEX.md 驱动矩阵行/研究包登记行/哈希绑定行至 V9 全文哈希（旧前缀 493e08f5…b71、9c8e914f…98d3 保留）并 append-only 同步 RESEARCH_INDEX 现行指针与 CHANGELOG GY 节，HA 未竞写登记行，仅 append-only 追加三处复核节；追加前复跑 check-evidence-hashes.py 55 PASS / 0 FAIL / 1 SKIP（SKIP-LARGE 专有固件包未复算、不折入 PASS），驱动矩阵与研究包登记行 PASS。同卷快照不满足异地门禁，候选目录仍空不宣称 KMI、供给 manifest 仍缺、hashtree 仍 2/8，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。

## 2026-12-24 并行 HI（索引补收 V9，主机侧，未碰设备；历史正文未改）
- HI 盘点（约 12:16 Asia/Shanghai，口径同 DA/EM/FM/FY/GL/GX：排除 firmware/research/backups/artifacts/edk2 与 __pycache__）范围内 235 个文件、3 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V9 索引补收」节：BRIEFING_V9（HF，78 行，12:15 口径）、STAGE_REPORT_V9（HE，160 行，汇总至 12:15）与 CONSISTENCY_V8（HC，65 行，约 12:14–12:15 口径，核心路线无新冲突）。BRIEFING_V8/STAGE_REPORT_V8/DROPBEAR_EQ23 已由 GX 同批补收，不重复登记。研究包指针维持 GY/HA 登记的 GS/V9 口径，本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一、vendor/odm 全量供给 manifest 与固件供给闭包、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；一切产物 UNVERIFIED 禁止刷写，探针 NO-GO。

## 2026-12-24 并行 HP（研究包 V10 登记同步，主机侧，未碰设备；历史正文未改）
- HP 同步 HG 研究包 V10：onyx-linux-research-2026-12-24.tar.gz 11,176,820 B/316 条目（GS/V9 312 条目 +4/-0，新增简报 V9、阶段报告 V9、一致性 V8、dropbear EQ23），SHA256 前缀 d59e4ca9…cd20（快照 2026-12-24 12:16:13 Asia/Shanghai）；HP 复算大小/哈希/条目数一致，根目录包与 backups/2026-12-24-parallel-hg/ 副本 cmp 逐字节一致，解包校验 316/316 OK（HG 记录）。HP 开工 check-evidence-hashes.py 53 PASS / 2 FAIL / 1 SKIP（驱动矩阵 HB/HJ 追加与研究包 HG 重打包两处登记漂移）；HP 已按 DN 惯例同步 EVIDENCE_INDEX.md 驱动矩阵行至 HJ §13 后全文哈希（旧前缀 418cd071…658 保留）、研究包登记行/哈希绑定行至 V10 全文哈希（旧前缀 cb676176…4157 保留）并 append-only 追加 EVIDENCE_INDEX HP 节、RESEARCH_INDEX 现行指针与本节。同步后收尾复跑结果以 HP 汇报实测为准（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）。同卷快照不满足异地门禁，候选目录仍空不宣称 KMI、供给 manifest 仍缺、hashtree 仍 2/8，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。

## 2026-12-24 并行 HK（证据漂移同步 V9 复核，主机侧，未碰设备；历史正文未改）
- HK 开工（约 12:16 Asia/Shanghai）check-evidence-hashes.py 54 PASS / 1 FAIL / 1 SKIP（驱动矩阵登记 418cd071… vs 实算 6d8550e4…，HB §12 回填）；作业期间 HJ §13/HG 研究包 V10 落盘后 53 PASS / 2 FAIL / 1 SKIP，拟同步时同期 HP 已先行同步 EVIDENCE_INDEX.md 驱动矩阵行/研究包行/哈希绑定行（旧前缀保留），HK 未竞写登记行，仅 append-only 追加三处复核节。HK 独立复算驱动矩阵 3e48f2e1… 与研究包 HG/V10（11,176,820 B/316 条目，d59e4ca9…cd20，快照 2026-12-24 12:16:13 Asia/Shanghai，解包 316/316 OK、与备份副本 cmp 一致）均与登记一致，12:17:26 Asia/Shanghai 复跑 55 PASS / 0 FAIL / 1 SKIP（SKIP-LARGE 未复算、不折入 PASS）。同卷快照不满足异地门禁，候选目录仍空不宣称 KMI、供给 manifest 仍缺、hashtree 执行中仍 2/8，哈希吻合非构建/KMI/恢复/真机验证，R-072 不关闭，探针 NO-GO、UNVERIFIED 禁止刷写不变。

## 2026-12-24 并行 HS（索引补收 V10，主机侧，未碰设备；历史正文未改）
- HS 盘点（约 12:18 Asia/Shanghai，口径同 DA/EM/FM/FY/GL/GX/HI：排除 firmware/research/backups/artifacts/edk2 与 __pycache__）范围内 239 个文件、4 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V10 索引补收」节：BRIEFING_V10（HQ，81 行，12:17 口径）、STAGE_REPORT_V10（HO，167 行，汇总至 12:17）、CONSISTENCY_V9（HM，65 行，约 12:16–12:17 口径，核心路线无新冲突）与 scripts/inventory-vendor-odm-full.py（108 行，全量供给清单生成脚本，落盘不等于 manifest 已生成）。BRIEFING_V9/STAGE_REPORT_V9/CONSISTENCY_V8 已由 HI 同批补收，不重复登记。研究包指针维持 HP/HK 登记的 HG/V10 口径，本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一、vendor/odm 全量供给 manifest 与固件供给闭包、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；一切产物 UNVERIFIED 禁止刷写，探针 NO-GO。

## 2026-12-24 并行 IB（索引补收 V11，主机侧，未碰设备；历史正文未改）
- IB 盘点（约 12:19 Asia/Shanghai，口径同 DA/EM/FM/FY/GL/GX/HI/HS：排除 firmware/research/backups/artifacts/edk2 与 __pycache__）范围内 243 个文件、4 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V11 索引补收」节：BRIEFING_V11（HZ，81 行，12:19 口径）、STAGE_REPORT_V11（HY，147 行，汇总至约 12:19）、CONSISTENCY_V10（HW，65 行，约 12:18–12:19 口径，核心路线无新冲突）与 docs/hardware/VENDOR_ODM_MANIFEST_2026-12-24.md（GI，80 行，全量 manifest 说明）。BRIEFING_V10/STAGE_REPORT_V10/CONSISTENCY_V9/inventory 脚本已由 HS 同批补收，不重复登记。研究包指针维持 HP/HK 登记的 HG/V10 口径，本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、vendor/odm 全量 manifest 已落盘但供给对账未做、固件供给闭包 R-070 不关闭、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；一切产物 UNVERIFIED 禁止刷写，探针 NO-GO。

## 2026-12-24 并行 IF（研究包 324 条目登记同步，主机侧，未碰设备；历史正文未改）
- IF 同步 HX 研究包：onyx-linux-research-2026-12-24.tar.gz 11,248,506 B/324 条目（HG/V10 316 条目 +8/-0，新增简报 V10/V11、阶段报告 V10/V11、一致性 V9/V10、vendor/odm manifest 文档、inventory 脚本），SHA256 前缀 468ad3e5…29e98（快照 2026-12-24 12:19:30 Asia/Shanghai，原子改名落盘）；IF 复算大小/哈希/条目数一致，根目录包与 backups/2026-12-24-parallel-hx/ 副本 cmp 逐字节一致，解包校验 324/324 OK（HX 记录）。IF 开工 check-evidence-hashes.py 52 PASS / 3 FAIL / 1 SKIP（驱动矩阵 HT/ID 追加、CI 文档 HN 追加与研究包 HX 重打包三处登记漂移）；IF 已按 DN 惯例同步 EVIDENCE_INDEX.md 驱动矩阵行/CI 文档行/研究包登记行/哈希绑定行（旧前缀 3e48f2e1…8270、eefb6ad2…3407、d59e4ca9…cd20 保留）并 append-only 追加 EVIDENCE_INDEX IF 节、RESEARCH_INDEX 现行指针与本节。同步后收尾复跑结果以 IF 汇报实测为准（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）。同卷快照不满足异地门禁，候选目录仍空不宣称 KMI、manifest 已落盘但对账未做 R-070 不关闭、hashtree 仍 2/8，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。

## 2026-12-24 并行 IK（索引补收 V12，主机侧，未碰设备；历史正文未改）
- IK 盘点（约 12:21 Asia/Shanghai，口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB：排除 firmware/research/backups/artifacts/edk2 与 __pycache__）范围内 246 个文件、3 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V12 索引补收」节：BRIEFING_V12（II，80 行，约 12:20 口径）、STAGE_REPORT_V12（IH，151 行，汇总至约 12:20）与 CONSISTENCY_V11（64 行，约 12:20–12:21 口径，核心路线无新冲突）。BRIEFING_V11/STAGE_REPORT_V11/CONSISTENCY_V10/vendor/odm manifest 文档已由 IB 同批补收，不重复登记。研究包指针维持 IF 登记的 HX 324 条目口径，本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、vendor/odm 全量 manifest 已落盘但 369 token 求交等供给对账未做、固件供给闭包 R-070 不关闭、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；一切产物 UNVERIFIED 禁止刷写，探针 NO-GO。

## 2026-12-24 并行 IY（研究包 329 条目登记同步，主机侧，未碰设备；历史正文未改）
- IY 同步 IO 研究包：onyx-linux-research-2026-12-24.tar.gz 11,280,999 B/329 条目（HX/V11 324 条目 +5/-0，新增简报 V12、阶段报告 V12/V13、一致性 V11、intersect-firmware-manifest 脚本），SHA256 前缀 2940ef89…35f85（快照 2026-12-24 12:22:30 Asia/Shanghai，原子改名落盘）；IY 复算大小/哈希/条目数一致，根目录包与 backups/2026-12-24-parallel-io/ 副本 cmp 逐字节一致，解包校验 329/329 OK（IO 记录）。IY 开工 check-evidence-hashes.py 54 PASS / 1 FAIL / 1 SKIP（唯一 FAIL 为研究包 IO 重打包登记漂移）；IY 已按 DN 惯例同步 EVIDENCE_INDEX.md 研究包登记行/哈希绑定行（旧前缀 468ad3e5…29e98 保留）并 append-only 追加 EVIDENCE_INDEX IY 节、RESEARCH_INDEX 现行指针与本节。同步后收尾复跑结果以 IY 汇报实测为准（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）。同卷快照不满足异地门禁，候选目录仍空不宣称 KMI、369 token 对账已完成但独立镜像清单等未关闭 R-070 不关闭、hashtree 仍 2/8，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。

## 2026-12-24 并行 IT（索引补收 V13，主机侧，未碰设备；历史正文未改）
- IT 盘点（约 12:23 Asia/Shanghai，口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK：排除 firmware/research/backups/artifacts/edk2 与 __pycache__）范围内 252 个文件、6 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V13 索引补收」节：BRIEFING_V13（IQ，80 行，约 12:22 口径）、STAGE_REPORT_V13（IP，150 行，汇总至约 12:22）、STAGE_REPORT_V14（IX，164 行，汇总至约 12:23）、CONSISTENCY_V12（64 行，约 12:22 口径，核心路线无新冲突）、docs/hardware/FIRMWARE_INTERSECTION_2026-12-24.md（IC，141 行，369 token 对账完成、判定供给未闭包）与 scripts/intersect-firmware-manifest.py（424 行，对账脚本）。BRIEFING_V12/STAGE_REPORT_V12/CONSISTENCY_V11 已由 IK 同批补收，不重复登记。研究包指针维持 IY 登记的 IO 329 条目口径，本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、369 token 对账已完成但独立镜像成员清单等未做、固件供给闭包 R-070 不关闭、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；一切产物 UNVERIFIED 禁止刷写，探针 NO-GO。

## 2026-12-24 并行 JD（索引补收 V14，主机侧，未碰设备；历史正文未改）
- JD 盘点（约 12:24 Asia/Shanghai，口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK/IT：排除 firmware/research/backups/artifacts/edk2 与 __pycache__）范围内 256 个文件、4 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V14 索引补收」节：BRIEFING_V14（JA，83 行，约 12:23 口径）、BRIEFING_V15（JG，77 行，约 12:24 口径）、STAGE_REPORT_V15（JF，146 行，汇总至约 12:24）与 CONSISTENCY_V13（JB，65 行，约 12:23–12:24 口径，核心路线无新冲突）。BRIEFING_V13/STAGE_REPORT_V13/V14/CONSISTENCY_V12/FIRMWARE_INTERSECTION/intersect 脚本已由 IT 同批补收，不重复登记。研究包指针维持 IY 登记的 IO 329 条目口径，本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、369 token 对账已完成但独立镜像成员清单等未做、固件供给闭包 R-070 不关闭、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；一切产物 UNVERIFIED 禁止刷写，探针 NO-GO。

## 2026-12-24 并行 JQ（研究包 337 条目登记同步，主机侧，未碰设备；历史正文未改）
- JQ 同步 JH 研究包：onyx-linux-research-2026-12-24.tar.gz 11,294,753 B/337 条目（IO/V12 329 条目 +8/-0，新增简报 V13/V14/V15、阶段报告 V14/V15、一致性 V12/V13、固件对账专文），SHA256 前缀 f0313338…ace9（快照 2026-12-24 12:25:03 Asia/Shanghai，原子改名落盘）；JQ 复算大小/哈希/条目数一致，根目录包与 backups/2026-12-24-parallel-jh/ 副本 cmp 逐字节一致，解包校验 337/337 OK（JH 记录）。JQ 开工 check-evidence-hashes.py 53 PASS / 2 FAIL / 1 SKIP（FAIL 为研究包 JH 重打包与驱动矩阵 JJ §18 追加两处登记漂移）；JQ 已按 DN 惯例同步 EVIDENCE_INDEX.md 研究包登记行/哈希绑定行/驱动矩阵登记行（旧前缀 2940ef89…35f85、e21d8c75…1991 保留）并 append-only 追加 EVIDENCE_INDEX JQ 节、RESEARCH_INDEX 现行指针与本节。同步后收尾复跑结果以 JQ 汇报实测为准（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）。同卷快照不满足异地门禁，候选目录仍空不宣称 KMI、369 token 对账已完成但独立镜像清单等未关闭 R-070 不关闭、hashtree 仍 2/8，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。

## 2026-12-24 并行 JP（索引补收 V15，主机侧，未碰设备；历史正文未改）
- JP 盘点（约 12:26 Asia/Shanghai，口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK/IT/JD：排除 firmware/research/backups/artifacts/edk2 与 __pycache__）范围内 262 个文件、6 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V15 索引补收」节：BRIEFING_V16（JM，79 行，约 12:25 口径）、BRIEFING_V17（JS，79 行，约 12:26 口径）、STAGE_REPORT_V16（JL，146 行，汇总至约 12:25）、STAGE_REPORT_V17（JR，147 行，汇总至约 12:26）、CONSISTENCY_V14（JI，64 行，约 12:24–12:25 口径，核心路线无新冲突）与 CONSISTENCY_V15（JO，64 行，约 12:25–12:26 口径，核心路线无新冲突）。BRIEFING_V14/V15、STAGE_REPORT_V15、CONSISTENCY_V13 已由 JD 同批补收，不重复登记。研究包指针维持 JQ 登记的 JH 337 条目口径，本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、369 token 对账已完成但独立镜像成员清单等未做、固件供给闭包 R-070 不关闭、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；一切产物 UNVERIFIED 禁止刷写，探针 NO-GO。

## 2026-12-24 并行 JX（索引补收 V16，主机侧，未碰设备；历史正文未改）
- JX 盘点（约 12:27 Asia/Shanghai，口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK/IT/JD/JP：排除 firmware/research/backups/artifacts/edk2 与 __pycache__）范围内 263 个文件、1 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V16 索引补收」节：CONSISTENCY_V16（JU，64 行，约 12:26–12:27 口径，核心路线无新冲突）。BRIEFING_V16/V17、STAGE_REPORT_V16/V17、CONSISTENCY_V14/V15 已由 JP 同批补收，不重复登记。研究包指针维持 JQ 登记的 JH 337 条目口径，本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、369 token 对账已完成但独立镜像成员清单等未做、固件供给闭包 R-070 不关闭、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；一切产物 UNVERIFIED 禁止刷写，探针 NO-GO。

## 2026-12-24 并行线J（WiFi/蓝牙固件清单）
- 新增 docs/hardware/WIFI_BT_FIRMWARE_2026-12-24.md、scripts/fat-manifest.py、artifacts/wifi-bt-2026-12-24/ 清单（仅文件名/大小/哈希）；super直抽vendor_a/odm_a、tgz流式抽BTFM/NON-HLOS/MODEM-FW只读核对，暂存大文件清理。未碰设备、不分发专有二进制。

## 2026-12-24 并行 KL（研究包 347 条目登记同步 + 索引补收 V17，主机侧，未碰设备；历史正文未改）
- KL 同步 JY 研究包：onyx-linux-research-2026-12-24.tar.gz 11,305,289 B/347 条目（JH/V13 337 条目 +10/-0，新增简报 V16/V17/V18、阶段报告 V16/V17/V18、一致性 V14/V15/V16/V17），SHA256 前缀 5ba4e0bf…ff09（快照 2026-12-24 12:28:10 Asia/Shanghai，原子改名落盘）；KL 复算大小/哈希/条目数一致，根目录包与 backups/2026-12-24-parallel-jy/ 副本 cmp 逐字节一致，解包校验 347/347 OK（JY 记录）。KL 开工 check-evidence-hashes.py 54 PASS / 1 FAIL / 1 SKIP（唯一 FAIL 为研究包 JY 重打包登记漂移）；KL 已按 DN 惯例同步 EVIDENCE_INDEX.md 研究包登记行/哈希绑定行（旧前缀 f0313338…ace9 保留）并 append-only 追加 EVIDENCE_INDEX KL 节、RESEARCH_INDEX 现行指针与本节。同步后收尾复跑结果以 KL 汇报实测为准（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）。
- KL 索引补收 V17（约 12:31 Asia/Shanghai，口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK/IT/JD/JP/JX：排除 firmware/research/backups/artifacts/edk2 与 __pycache__）范围内 275 个文件、12 个未被 RESEARCH_INDEX 提及，其中 6 个已 append-only 补入 RESEARCH_INDEX「V17 索引补收」节：BRIEFING_V18（JW，79 行）、BRIEFING_V19（KB，80 行）、STAGE_REPORT_V18（JV，144 行）、STAGE_REPORT_V19（KA，144 行）、CONSISTENCY_V17（JZ，64 行，核心路线无新冲突）与 CONSISTENCY_V18（KC，64 行，核心路线无新冲突）；另 6 个为盘点时并行实质线刚落盘的专题文档/脚本/数据表，留下一轮补收。BRIEFING_V16/V17、STAGE_REPORT_V16/V17、CONSISTENCY_V14/V15 已由 JP 同批补收、CONSISTENCY_V16 已由 JX 同批补收，不重复登记；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、369 token 对账已完成但独立镜像成员清单等未做、固件供给闭包 R-070 不关闭、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。
- KL 收尾补记：同步期间线 J 追加 DRIVER_MATRIX §7.5 WiFi/蓝牙固件清单致驱动矩阵登记漂移，KL 已一并同步 EVIDENCE_INDEX 驱动矩阵登记行（旧前缀 0ffc3009…a493 保留）；收尾证据哈希复跑结果以 KL 汇报实测为准。

## 2026-12-24 并行 KQ（索引补收 V18 专题文件，主机侧，未碰设备；历史正文未改）
- KQ 盘点（2026-12-24 12:33:07 Asia/Shanghai 前后，口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK/IT/JD/JP/JX/KL：排除 firmware/research/backups/artifacts/edk2 与 __pycache__）范围内 282 个文件、13 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V18 索引补收」节（1056→1096 行，原 88,088 B 前缀哈希逐字不变）：AW882XX_PID_MONITOR_SUPPLY（KE，99 行）、RTP_MAPPING 文档+TSV（KD，196/169 行）、WIFI_BT_FIRMWARE（线 J，39 行）、DTS_DRAFT_AUDIT_KK（KK，162 行）、DROPBEAR_PIN_A（KF，227 行）、BACKUP_SYNTHETIC_DRILL（KM，109 行），及脚本 check-dropbear-pin-manifest（527 行）、check-mainline-dts-draft（710 行）、check-sipolicy-callback-draft（KG，488 行）、fat-manifest（59 行）、map-rtp-waveforms（232 行）、test-backup-collection-synthetic（475 行）。新增 13 条相对链接实测全存在；补收后同口径复盘点 282 文件、0 未提及（时点后并行新文件留下一轮补收）。研究包指针维持 KL 登记的 JY 347 条目口径，本节不登记新包哈希、不登记未完成研究包。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、369 token 对账已完成但独立镜像成员清单/PID 供给/RTP 运行时拼前缀等未关闭、固件供给闭包 R-070 不关闭、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。
- KQ 收尾补记：复核期间并行 KR 新落盘 docs/kernel/mainline/DTS_DRAFT_FIX_KR_2026-12-24.md（142 行），已同批 append-only 补入 RESEARCH_INDEX V18 收尾补记；其后并行新文件留下一轮补收，探针 NO-GO 不变。

## 2026-12-24 并行 LI（索引补收 V19，主机侧，未碰设备；历史正文未改）
- LI 盘点（2026-12-24 约 12:40 Asia/Shanghai，口径同 DA/EM/FM/FY/GL/GX/HI/HS/IB/IK/IT/JD/JP/JX/KL/KQ 并另排除 tools/ 工具树：排除 firmware/research/backups/artifacts/edk2/tools 与 __pycache__）范围内 308 个文件、26 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V19 索引补收」节（1100→1164 行，原 92,651 B 前缀哈希 34f9e45a…6eb9 逐字不变）：BRIEFING_V20（LE，95 行）、STAGE_REPORT_V20（LD，172 行）、启动链专题 EFI_VARIABLE_BACKEND（KH，245 行）/EFI_VAR_BACKEND_CHECK_KY（84 行）/FAT_NAME_MATCHING_LC（156 行）/PROBE_MEDIA_NEGATIVE_KP（137 行）/PSTORE_EFI_VARS_DECISION（KI，201 行）/PSTORE_KX_IMPLEMENTATION（492 行）、硬件专题 AW882XX_ACF_TYPE_A（KO，99 行）/BD_BT_SELECTION_KU（85 行）/HAPTICS_MANIFEST_KW（118 行）/INDEPENDENT_IMAGES_MANIFEST（IW，79 行）/RTP_NAMING_MECHANISM（KN，172 行）、内核/NixOS/恢复专题 CPU_PSCI_GIC_AUDIT_KS（155 行）+草案片段（149 行）/OPP_CPUFREQ_AUDIT_LA（122 行）+草案片段（62 行）/CPUFREQ_EPSS_MAINLINE_LH（221 行）/STAGE1_APPLETS_LG（78 行）/HASHTREE_CHECKPOINT_AUDIT_LF（138 行），及脚本 check-btqca-wcn7750-draft（97 行）、check-efi-var-backend（388 行）、check-stage1-applets（171 行）、intersect-firmware-merged（314 行）、inventory-independent-images（206 行）、parse-aw882xx-acf（209 行）。新增 26 条相对链接实测全存在。研究包指针维持 KL 登记的 JY 347 条目口径，本节不登记新包哈希、不登记未完成研究包。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、固件供给闭包 R-070 以合并求交判定与集成登记为准、hashtree 真实六分区以实际复算登记为准（未跑满不记 8/8、FEC 未验）、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。
- LI 收尾补记：复核期间并行 LM 新落盘 docs/hardware/FIRMWARE_INTERSECTION_MERGED_LM_2026-12-24.md（173 行，369×合并供给重跑求交），已同批 append-only 补入 RESEARCH_INDEX V19 收尾补记；其后并行新文件留下一轮补收，探针 NO-GO 不变。

## 2026-12-24 并行 LT（hashtree 8/8 集成回填，主机侧，未碰设备；历史正文未改）
- LT append-only 回填 EC 真实六分区执行结果（`docs/recovery/HASHTREE_EXEC_RESULT_2026-12-24.md`，97 行）：mi_ext/system_ext/system/odm/vendor/product + 回归 vendor_dlkm/system_dlkm 全部 PASS，全量 `PASS_STATIC_ONLY`、exit 0，hashtree 记 8/8、G-D5 hashtree 部分关闭。回填落点：VBMETA_CHAIN §8（取代 §6 第 1 项 hashtree 部分）、RECOVERY_DRILL §7、RECOVERY_STATUS/PROJECT_STATUS/TASK_BOARD LT 段、EVIDENCE_INDEX LT 节（登记结果文档与 checkpoint-full.json 全哈希、sparse 前缀哈希）、CI_STATIC_CHECKS LT 节（real-six-partitions 回归记录维持 SKIP 口径说明）。LT 独立复算 checkpoint 哈希与 EC 登记逐字一致，开工证据哈希 55/0/1。
- FEC 边界保留：`fec_verified=false`，只登记哈希、未复算纠错，8/8 不得写成 FEC 有效；G-D5 另一半包内 CRC/MD5 清单仍未关闭。只证明同版本官方样本内部自洽，不证明信任根/U1/ARB/可刷；恢复骨干仍未成立。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、固件供给闭包 R-070、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，产物 UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。

## 2026-12-24 并行 MC（研究包 402 条目登记同步，主机侧，未碰设备；历史正文未改）
- MC 同步 LS 研究包：onyx-linux-research-2026-12-24.tar.gz 11,523,076 B/402 条目（JY/V14 347 条目 +55/-0，新增 V19/V20 简报与阶段报告、启动链/硬件/内核/NixOS/恢复专题、btqca 草案、wifi-bt 两件 manifest 及 14 个新脚本），SHA256 前缀 8aef23df…dd73（快照 2026-12-24 12:42:59 Asia/Shanghai，原子改名落盘）；MC 复算大小/哈希/条目数一致，根目录包与 backups/2026-12-24-parallel-ls/ 副本 cmp 逐字节一致，解包校验 402/402 OK（LS 记录）。MC 开工 check-evidence-hashes.py 55 PASS / 2 FAIL / 1 SKIP（FAIL 为研究包 LS 重打包与驱动矩阵 LZ §19 追加两处登记漂移）；MC 已按 DN 惯例同步 EVIDENCE_INDEX.md 研究包登记行/哈希绑定行/驱动矩阵登记行（旧前缀 5ba4e0bf…ff09、46614d13…02cd5 保留）并 append-only 追加 EVIDENCE_INDEX MC 节、RESEARCH_INDEX 现行指针与本节。同步后收尾复跑结果以 MC 汇报实测为准（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、固件供给闭包 R-070、hashtree 8/8 已登记但 FEC 未验/G-D5 另一半未关闭、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。

## 2026-12-24 并行 MI（索引补收 V20，主机侧，未碰设备；历史正文未改）
- MI 盘点（2026-12-24 约 12:47 Asia/Shanghai，口径同 LI：排除 firmware/research/backups/artifacts/edk2/tools 与 __pycache__）范围内 328 个文件、18 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V20 索引补收」节：BRIEFING_V21（MH，88 行）、STAGE_REPORT_V21（MB，190 行）、CONSISTENCY_V19（MG，66 行）、启动链专题 CLOSED_DXE_WRITE_SURFACE_LP（228 行）/FAT_SFN_SCAN_MA（82 行）/WRITE_SURFACES_F3_F7_LN（251 行）、内核/NixOS/恢复专题 CPUFREQ_DRAFT_FIX_LO（63 行）/MESA_825_BUILD_COST_KJ（205 行）/NIX_ACQUISITION_KV（105 行）/STAGE1_PATH_DEGRADE_LK（55 行）/nixos/flake.lock（27 行）/AVB_FEC_VERIFICATION_LJ（122 行）/HASHTREE_EXEC_RESULT（EC，97 行）/btqca-wcn7750-orn 草案（LL，301 行），及脚本 check-avb-fec-sampled-lx（128 行）、check-avb-fec-synthetic（617 行）、check-mdt-completeness-lq（461 行）、scan-fat-sfn（788 行）。研究包指针维持 MC 登记的 LS 402 条目口径，本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、固件供给闭包 R-070（6/7 仍未满足）、hashtree 8/8 已登记但 FEC 未验/G-D5 另一半未关闭、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。
- MI 收尾补记：复核期间并行 ME 新落盘 docs/nixos/FLAKE_LOCK_EVAL_ME_2026-12-24.md（85 行），已同批 append-only 补入 RESEARCH_INDEX V20 收尾补记；其后并行新文件留下一轮补收，探针 NO-GO 不变。

## 2026-12-24 并行 MS（证据登记同步 + 回归复跑，主机侧，未碰设备；历史正文未改）
- MS 开工 check-evidence-hashes.py 56 PASS / 1 FAIL / 1 SKIP（total 58），唯一 FAIL 为并行 MP 追加 DRIVER_MATRIX.md §20 V13 现行口径致登记漂移（登记 b9495a1b… vs 实算 23f80344…）；MS 已按 DN/MC 惯例同步 EVIDENCE_INDEX.md 驱动矩阵登记行（旧前缀保留）并 append-only 追加 EVIDENCE_INDEX MS 节与本节。唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS；收尾证据哈希与全套静态回归复跑结果以 MS 汇报实测为准。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、固件供给闭包 R-070（6/7 仍未满足）、hashtree 8/8 已登记但 FEC 未验/G-D5 另一半未关闭、dropbear pin aarch64/T5、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；哈希吻合非构建/KMI/恢复/真机验证，R-072 不关闭，产物 UNVERIFIED 禁止刷写，探针 NO-GO 不变。
## 2026-12-24 并行 NC（索引补收 V21 + MZ 研究包 429 条目登记同步，主机侧，未碰设备；历史正文未改）
- NC 盘点（2026-12-24 约 13:00 Asia/Shanghai，口径同 LI/MI：排除 firmware/research/backups/artifacts/edk2/tools 与 __pycache__）范围内 346 个文件、17 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V21 索引补收 + MZ 包指针」节：BRIEFING_V22（MY，96 行）、STAGE_REPORT_V22（MW，188 行）、CONSISTENCY_V20（NA，67 行）、硬件专题 BT_VREG_DT_LR（136 行）/MDT_COMPLETENESS_LQ（112 行）、NixOS 专题 BUSYBOX_STATIC_DRYRUN_MQ（89 行）/BUSYBOX_STATIC_FETCH_MU（92 行）/BUSYBOX_SYSTEMD_PIN_MF（131 行）/CMDLINE_DEFAULTS_MR（139 行）/DROPBEAR_A2_MO（100 行）/FLAKE_FIX_MM（81 行）/NIX_WRITABLE_STORE_MD（134 行）/PACKAGER_DEFAULT_REQUIRE_MV（82 行）/QEMU_AARCH64_SMOKE_MX（112 行）/STAGE1_STAGING_TRIAL_MT（109 行），及脚本 check-package-crc-md5（152 行）、parse-bt-vreg-dt（126 行）。
- NC 同步 MZ 研究包：onyx-linux-research-2026-12-24.tar.gz 11,576,456 B/429 条目（LS/V15 402 条目 +27/-0，新增 V21/V22 简报与阶段报告、一致性 V19/V20、LP/MA/LR/LQ 与 Nix 线文档、nixos/flake.lock 及脚本 LX/LU/parse-bt-vreg-dt/scan-fat-sfn），SHA256 前缀 272fd0cc…67d8（快照 2026-12-24 12:58:03 Asia/Shanghai，原子改名落盘）；NC 复算大小/哈希/条目数一致，根目录包与 backups/2026-12-24-parallel-mz/ 副本 cmp 逐字节一致，解包校验 429/429 OK（MZ 记录）。NC 开工 check-evidence-hashes.py 56 PASS / 1 FAIL / 1 SKIP（唯一 FAIL 为 MZ 重打包登记漂移）；NC 已按 DN/MC 惯例同步 EVIDENCE_INDEX.md 研究包登记行/哈希绑定行（旧前缀 8aef23df…dd73 保留）并 append-only 追加 EVIDENCE_INDEX NC 节、RESEARCH_INDEX V21 节与本节。同步后收尾复跑结果以 NC 汇报实测为准（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、固件供给闭包 R-070（6/7 仍未满足）、hashtree 8/8 已登记但 FEC 未验/G-D5 另一半以 LU 判定为准、dropbear T5（A2 身份就绪非 T5）、LSM/SiPolicy/pstore/Mesa 待拍板、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。

## 2026-12-24 并行 NJ（FEC 抽样回填，主机侧，未碰设备；历史正文未改）
- NJ append-only 回填 LX 真实样本抽样结果（docs/recovery/AVB_FEC_SAMPLED_LX_2026-12-24.md，64 行，SHA256 前缀 6719957f…610；脚本 check-avb-fec-sampled-lx.py 184 行，前缀 63f926e9…2a2；机器结果 JSON 前缀 84ef577d…164，NJ 复算哈希与 JSON 合计一致）：种子 20261224、每分区约 4,096 随机 + 确定性边界层，8 分区全部 PASS_SAMPLED_ONLY，32,836 / 40,001,536 码字 parity 逐字节一致、零 mismatch，每分区 FEC 哈希与 EC checkpoint 8/8 相等，exit 0、520.9 s。FEC 口径由「未验/只登记哈希」推进为抽样级实证。回填落点：VBMETA_CHAIN §9、RECOVERY_DRILL §8、RECOVERY_STATUS/PROJECT_STATUS/TASK_BOARD NJ 段、EVIDENCE_INDEX NJ 节。NJ 开工证据哈希 55/2/1，两 FAIL 为并行 NI/NG 登记漂移、非本线同步范围。
- 边界保留：fec_verified=false 不变，未抽 99.92% 码字未验证，不得写成全量 FEC 有效；纠错恢复未对真实字节演练，全量验证需向量化/C 实现属决策事项；G-D5 hashtree 部分已关闭、CRC/MD5 半以 LU 判定为准，G-D5 不整体关闭。只证明同版本官方样本 FEC 抽样自洽，不证明信任根/U1/ARB/可刷；恢复骨干仍未成立。LX 脚本读多 GB scratch，不进无输入静态回归，登记为真实样本项 SKIP 口径。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、固件供给闭包 R-070（6/7 仍未满足）、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。

## 2026-12-24 并行 NO（索引补收 V22，主机侧，未碰设备；历史正文未改）
- NO 盘点（2026-12-24 约 13:07 Asia/Shanghai，口径同 LI/MI/NC：排除 firmware/research/backups/artifacts/edk2/tools 与 __pycache__）范围内 355 个文件、8 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V22 索引补收」节：BRIEFING_V23（NF，84 行）/BRIEFING_V24（NP，79 行）、STAGE_REPORT_V23（NE，204 行）/STAGE_REPORT_V24（NN，212 行）、CONSISTENCY_V21（NK，65 行）、HAPTICS_XML_LB（94 行，XML 无文件名映射的阴性结果）、AVB_FEC_SAMPLED_LX 文档+JSON（64/146 行，抽样级、`fec_verified=false` 不变）。另登记已收录文件行数更正：btqca 草案 301→353 行、其 checker 97→117 行、check-avb-fec-sampled-lx 128→184 行。研究包指针维持 NC 登记的 MZ 429 条目口径（本线复算 11,576,456 B、SHA256 前缀 272fd0cc…67d8 一致），本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空）、固件供给闭包 R-070（6/7 仍未满足）、G-D5 不整体关闭（FEC 仅抽样级、CRC/MD5 半以 LU 判定为准）、T5≠stage1 SSH 就绪（真实钥源/T4/A5 未关闭）、LSM/SiPolicy/pstore/Mesa 待拍板、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。

## 2026-12-24 并行 NS（回归登记同步 + 复跑，主机侧，未碰设备；历史正文未改）
- NS 开工 check-evidence-hashes.py 59 PASS / 1 FAIL / 1 SKIP（total 61），唯一 FAIL 为并行 NI §21 V14 现行口径 + NM T5/FEC 口径回填追加 DRIVER_MATRIX.md（639 行）致登记漂移（登记 23f80344… vs 实算 63227fce…）；NS 已按 DN/MC/MS 惯例同步 EVIDENCE_INDEX.md 驱动矩阵登记行（旧前缀保留）并 append-only 追加 EVIDENCE_INDEX NS 节与本节。唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS；NG 复跑 102/1/16 唯一 FAIL 即此漂移，收尾证据哈希与全套静态回归复跑结果以 NS 汇报实测为准。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空 0 项）、固件供给闭包 R-070（6/7 仍未满足）、G-D5 不整体关闭（hashtree 8/8 样本内部、FEC 仅抽样级 fec_verified=false 不变、CRC/MD5 半以 LU 判定为准）、T5≠stage1 SSH 就绪（真实钥源/T4/A5 未关闭）、LSM/SiPolicy/pstore/Mesa 待拍板、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，哈希吻合非构建/KMI/恢复/真机验证，R-072 不关闭，产物 UNVERIFIED 禁止刷写，探针 NO-GO 不变。

## 2026-12-24 并行 NT（NQ 研究包 441 条目登记同步，主机侧，未碰设备；历史正文未改）
- NT 同步 NQ 研究包：onyx-linux-research-2026-12-24.tar.gz 11,687,061 B/441 条目（MZ/V16 429 条目 +12/-0，新增简报/阶段 V23+V24、一致性 V21、LB Haptics XML、ND T5 裁定、MX qemu 冒烟文档、LX FEC 抽样文档+JSON 及 qemu-smoke 的 mx-login.sh/SHA256SUMS），SHA256 前缀 201e4896…1276（快照 2026-12-24 13:08:36 Asia/Shanghai，原子改名落盘）；NT 复算大小/哈希/条目数一致，根目录包与 backups/2026-12-24-parallel-nq/ 副本 cmp 逐字节一致，解包校验 441/441 OK（NQ 记录）。NT 开工 check-evidence-hashes.py 59 PASS / 1 FAIL / 1 SKIP（唯一 FAIL 为 NQ 重打包登记漂移）；NT 已按 DN/MC/NC 惯例同步 EVIDENCE_INDEX.md 研究包登记行/哈希绑定行（旧前缀 272fd0cc…67d8 保留）并 append-only 追加 EVIDENCE_INDEX NT 节、RESEARCH_INDEX NQ 包指针与本节。同步后收尾复跑结果以 NT 汇报实测为准（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）。
- 同期未关闭（不因本补记改变）：ACK 候选 symvers/protected 交集与签名三选一（候选目录实查仍空 0 项）、固件供给闭包 R-070（6/7 仍未满足）、G-D5 不整体关闭（hashtree 8/8 样本内部、FEC 仅抽样级 fec_verified=false 不变、CRC/MD5 半以 LU 判定为准）、T5≠stage1 SSH 就绪（真实钥源/T4/A5 未关闭）、LSM/SiPolicy/pstore/Mesa 待拍板、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。

## 2026-12-24 并行 NX（索引补收 V23，主机侧，未碰设备；历史正文未改）
- NX 盘点（2026-12-24 约 13:52 Asia/Shanghai，口径同 LI/MI/NC/NO：排除 firmware/research/backups/artifacts/edk2/tools 与 __pycache__）范围内 357 个文件、2 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V23 索引补收」节：CONSISTENCY_V22（NR，65 行，约 13:10 口径，核心路线无新冲突、V22 最大口径差为蓝牙/振动增量回填不对称）与 PACKAGE_CRC_MD5_LU（LU，155 行，crclist 42/42、sparsecrclist 5/5 PASS，包内无 MD5 清单不得宣称 MD5 已验，G-D5 另一半判定以 LU 原文为准）。另登记已收录文件行数更正：check-package-crc-md5.py 152→374 行。研究包指针维持 NT 登记的 NQ/V17 441 条目口径（本线复算 11,687,061 B、SHA256 前缀 201e4896…1276 一致），本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：ACK 候选 KMI/protected 交集与签名三选一（候选目录本线实查已有 5 项含 stock-btfoff-INVALID 标记件，本索引不据此判定）、固件供给闭包 R-070（6/7 仍未满足）、FEC 仅抽样级 fec_verified=false 不变、T5≠stage1 SSH 就绪（真实钥源/T4/A5 未关闭）、LSM/SiPolicy/pstore/Mesa 待拍板、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。
- NX 收尾补记：复核期间并行 NW 新落盘 docs/STAGE_REPORT_V25_2026-12-24.md（216 行，约 13:52 口径），已同批 append-only 补入 RESEARCH_INDEX V23 收尾补记；其后并行新文件留下一轮补收，探针 NO-GO 不变。

## 2026-12-24 候选ACK构建/KMI对比批
- 用户批准后 checkout ACK r15（4a507830）并构建 stock 与 stock+fragment 两版（host clang23，-j2，BTF开，modules目标取symvers，均EXIT:0；两次runtime restart增量续建）。
- 结果：两版均3900/3905、kmi-check 6339/6344、missing 0，残余5个icc_* mismatch为counted_by工具链差异（clang23开/原厂clang18关）；fragment相对stock零CRC变化、+46导出。
- 修正：关BTF会因btf_type_tag改变声明导致2971 mismatch，首试作INVALID证据保留；白名单须6344全集（rfkill 3个）。
- 产物 artifacts/kmi-candidate-2026-12-24/，报告 docs/kernel/KMI_CANDIDATE_BUILD_2026-12-24.md。UNVERIFIED禁止刷写，未碰设备。

## 2026-12-24 并行 OB（登记同步 + 复跑，主机侧，未碰设备；历史正文未改）
- OB 开工 check-evidence-hashes.py 59 PASS / 1 FAIL / 1 SKIP（total 61），唯一 FAIL 为并行 NU 蓝牙八轨/振动阴性/回归口径回填追加 DRIVER_MATRIX.md（639→692 行）致登记漂移（登记 63227fce… vs 实算 c5c361f2…）；OB 已按 DN/MC/MS/NS 惯例同步 EVIDENCE_INDEX.md 驱动矩阵登记行（旧前缀保留）并 append-only 追加 EVIDENCE_INDEX OB 节与本节。唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS；收尾证据哈希与全套静态回归复跑结果以 OB 汇报实测为准。
- 同期未关闭（不因本补记改变）：候选 KMI/protected 交集与签名三选一（本线不判定、不得默认）、固件供给闭包 R-070（6/7 仍未满足）、FEC 仅抽样级 fec_verified=false 不变、T5≠stage1 SSH 就绪、LSM/SiPolicy/pstore/Mesa 待拍板、★备份整镜像+userdata 文件级+异地快照、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；哈希吻合非构建/KMI/恢复/真机验证，R-072 不关闭，产物 UNVERIFIED 禁止刷写，探针 NO-GO 不变。

## 2026-12-24 并行 OD（索引补收 V24，主机侧，未碰设备；历史正文未改）
- OD 盘点（2026-12-24 约 22:07 Asia/Shanghai，口径同 LI/MI/NC/NO/NX：排除 firmware/research/backups/artifacts/edk2/tools 与 __pycache__）范围内 364 个文件、6 个未被 RESEARCH_INDEX 提及，已 append-only 补入 RESEARCH_INDEX「V24 索引补收」节：STAGE_REPORT_V26（OA，223 行，约 20:16 口径）、KMI_CANDIDATE_BUILD（89 行，stock/fragment 均 3900/3905、残余 5 个 icc mismatch）、KMI_COUNTED_BY_ROUTE2_NY（NY，92 行，未执行重建待批准）、PROTECTED_INTERSECTION_NZ（NZ，139 行，protected 506/unprotected 8858、protected∩4189 unsigned=0），及 ack-counted-by-off-ny.patch 草案（29 行，未应用未构建）与 check-protected-intersection-nz.py（214 行，合成自测 4/4）。研究包指针维持 NT 登记的 NQ/V17 441 条目口径（本线复算 11,687,061 B、SHA256 前缀 201e4896…1276 一致），本节不登记新包哈希；时点后并行新文件留下一轮补收。
- 同期未关闭（不因本补记改变）：候选 KMI FAIL-5 清零与签名三选一（不得默认）、固件供给闭包 R-070（6/7 仍未满足）、FEC 仅抽样级 fec_verified=false 不变、T5≠stage1 SSH 就绪、LSM/SiPolicy/pstore/Mesa 待拍板、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写，R-072 不关闭，探针 NO-GO 不变。
- OD 收尾补记：复核期间并行新落盘 docs/BRIEFING_V26_2026-12-24.md，已同批 append-only 补入 RESEARCH_INDEX V24 收尾补记；其后并行新文件留下一轮补收，探针 NO-GO 不变。

## 2026-12-24 并行 OG（OF 研究包 468 条目登记同步，主机侧，未碰设备；历史正文未改）
- OG 同步 OF 研究包：onyx-linux-research-2026-12-24.tar.gz 12,509,121 B/468 条目（NQ/V17 441 条目 +27/-0，新增候选 KMI 产物 17 件、简报 V26/阶段 V25+V26、一致性 V22、KMI 候选/路线②/protected 三文档、LU CRC/MD5 文档、NY patch 草案与 NZ 检查脚本），SHA256 前缀 0de5e8e0…abf5b（快照 2026-12-24 22:07:30 Asia/Shanghai，原子改名落盘）；OG 复算大小/哈希/条目数一致，根目录包与 backups/2026-12-24-parallel-of/ 副本 cmp 逐字节一致，解包校验 468/468 OK（OF 记录）。OG 开工 check-evidence-hashes.py 59 PASS / 1 FAIL / 1 SKIP（唯一 FAIL 为 OF 重打包登记漂移）；OG 已按 DN/MC/NC/NT 惯例同步 EVIDENCE_INDEX.md 研究包登记行/哈希绑定行（旧前缀 201e4896…1276 保留）并 append-only 追加 EVIDENCE_INDEX OG 节、RESEARCH_INDEX OF 包指针与本节。同步后收尾复跑结果以 OG 汇报实测为准（唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS）。
- 同期未关闭（不因本补记改变）：候选 KMI FAIL-5 清零与签名三选一（本线不判定、不得默认）、固件供给闭包 R-070（6/7 仍未满足）、FEC 仅抽样级 fec_verified=false 不变、T5≠stage1 SSH 就绪（真实钥源/T4/A5 未关闭）、LSM/SiPolicy/pstore/Mesa 待拍板、★备份整镜像+userdata 文件级+异地快照、GPT/ARB/strap 电平补采、探针单独授权（绑哈希）、第三方与划区先后、GPT 实施；同卷快照不满足异地门禁，包内 artifacts UNVERIFIED 禁止刷写，哈希吻合非构建/KMI/恢复/真机验证，R-072 不关闭，探针 NO-GO 不变。

## 2026-12-25 晨批量记账（主机侧，未碰设备；append-only）

- **FAIL-5 清零（CRC 层）**：用户批准下载官方 Android clang r510928（clang 18.0.0，与原厂一致，`CONFIG_CC_HAS_COUNTED_BY` 消失）重建 ACK r15 stock/fragment 两版（BTF 开、6344 白名单）：两版均 **3905/3905 matched、0 mismatch、0 missing**，kmi-check **PASS 6344/6344**；5 个 icc_* CRC 恢复原厂值，`module_layout=0x4e276f37`；fragment 相对 stock 仍仅 +46 导出、layout-neutral 不变。symvers：stock-r510928 SHA256 `8e168b7f…19f2`、fragment-r510928 `1a51dd9c…8b10`（`artifacts/kmi-candidate-2026-12-24/`，旧 symvers 未覆盖）。只关闭工具链口径；签名三选一（工作假设 (a) 保留 protected 表、未改表、待定版）、CFI type-id、运行时可加载未关闭。
- **Image+CFI**：fragment 版 `make Image` EXIT:0，Image 36,125,184 B SHA256 `53299cab…87e7c9`，header text_offset=0、magic ARMd；CFI 相关 config 与 stock 全同（`CFI_CLANG=y`、CFI_PERMISSIVE 关、`LTO_NONE=y`、`SHADOW_CALL_STACK=y`、`MODULE_SIG_PROTECT=y`），System.map 有 cfi_handler。配置一致≠CFI 运行时兼容已证。
- **UKI v1**：stage1 busybox+dropbear 真件、真实公钥注入，initrd 2,313,248 B `3368d594…709df`，UKI 38,537,216 B `c28d78cd…d167d`，accept-uki **ACCEPT_STATIC_ONLY**（21 项全 PASS），cmdline 含 pstore 双 guard token。无 vendor 模块，仅登录骨架。
- **L0 闭包 63（v2）**：dwc3-msm/ufs_qcom+phy-niobe/充电遥测/按键根，闭包 63 件全 vendor_boot 未签名、OUT 零进入；3,703 条导入 CRC mismatch 0、缺提供方 0，protected 交集 0。initrd v2 4,102,875 B `5a310c5b…28522c`，UKI v2 40,326,656 B `c93bd33d…ebe6`，ACCEPT_STATIC_ONLY。依据 [L0_MODULE_SET_2026-12-25.md](docs/kernel/L0_MODULE_SET_2026-12-25.md)、[L0_RUNTIME_PREREQ_2026-12-25.md](docs/kernel/L0_RUNTIME_PREREQ_2026-12-25.md)。
- **v3 供应商 89**：补供应商根 19、闭包 89 件/9,534,904 B，4,870 条导入 CRC mismatch 0、protected 交集 0，`PASS_STATIC_ONLY`；initrd v3 4,580,722 B `a8881c8b…afea10`，UKI v3 40,804,352 B `bb7795d7…ab55d`，ACCEPT_STATIC_ONLY；init 含 deferred 重试与 binding.log 双快照。依据 [L0_SUPPLIER_CLOSURE_V3_2026-12-25.md](docs/kernel/L0_SUPPLIER_CLOSURE_V3_2026-12-25.md)。
- **phy 缺失已解释**：`phy-msm-snps-hs` 接受缺失、不补件不内建——样本全集无此 .ko、原厂/候选 config 均未内建、DT 无 femto 节点、本机 HS PHY 为 eUSB2 已在闭包内，softdep 仅排序提示且本项目 insmod 不消费。从未决残余降级为已解释缺失，不再阻塞 L0 探针准备。依据 [PHY_MSM_SNPS_HS_2026-12-25.md](docs/kernel/PHY_MSM_SNPS_HS_2026-12-25.md)。
- **三门状态**：①候选 KMI CRC 层已闭合，残余签名定版+CFI/运行时未验；②★整镜像/userdata 备份+异地快照未完成（同卷研究包不算异地）；③绑哈希 RAM-only 探针单独授权未给。探针 **NO-GO**，全部产物 UNVERIFIED 禁刷，未碰设备。专有 .ko/Image/UKI/initrd 不入研究包，仅文本/元数据入包。

- **研究包指针（2026-12-25 批量）**：`onyx-linux-research-2026-12-25.tar.gz` 13,087,082 B / **496 条目**（OF 468 +28/-0：L0/PHY/OE 文档 6、check-l0 脚本 1、r510928 symvers/config/compare/kmi-check 10、探针 v1/v2/v3 元数据 11），SHA256 `ca201a7d…de95b`，解包校验 496/496；排除专有 .ko/Image/UKI/initrd、firmware 本体（仅既有 5 元数据）、tools/research/backups。旧包 OF 468 原件保留。本指针为快照后登记，包内看板为快照时点版。同卷非异地，探针 NO-GO 不变。

## 2026-12-25 ★备份/异地/userdata 批量记账（append-only）

- **★A 集采集完成**：经用户打通的 Termux SSH 通道只读采集（未写设备，槽 `_a`，电量 71%），当前槽启动链 7/7 整镜像存 `backups/star-2026-12-25/`，字节数与分区容量逐件相等，`MANIFEST.sha256` 复算 10/10 OK；boot_a `b1bfa462…dd7`、vendor_boot_a `3e8ab871…e7a`、recovery_a `09f9aa5d…02f`、dtbo_a `f95ac015…668`、init_boot_a `c25e82da…4b3`、vbmeta_a `1ba85e86…9f2`、vbmeta_system_a `0c2c9cd8…b19`；boot/vbmeta 设备端二次哈希与 VM 副本一致。依据 [STAR_BACKUP_EXECUTION_PACKAGE_2026-12-25.md](docs/recovery/STAR_BACKUP_EXECUTION_PACKAGE_2026-12-25.md)。
- **B 集仅哈希登记**：persist `6753b29f…aaf`、modemst1 `e00a43a3…5e0`、modemst2 `f45d3631…bde`、fsg `e040d515…ef0`、fsc `30e14955…b58`；内容未进 VM，用户侧加密备份未勾选，★未齐。
- **异地 Drive 加密快照完成**：A 集+研究包 496 条目归档（未加密 112,902,960 B `0a0248b4…9822`）经 gpg AES256 对称加密为 112,903,075 B `c4810f07…854c`，上传用户 Google Drive 私有（shared=false），回读下载大小与 SHA256 逐字节一致，验证副本与未加密 tar 已删，本地 A 集原件保留。解密口令单独保管、未入 chat/记忆/包；口令单副本风险已提示用户抄存。依据 [OFFSITE_SNAPSHOT_PREUPLOAD_2026-12-25.md](docs/recovery/OFFSITE_SNAPSHOT_PREUPLOAD_2026-12-25.md)。
- **userdata 清单与采集停滞**：只读清单完成，核心不可替代集约 4.89 GiB/6,329 文件（DCIM 4.64 GiB、Pictures 259 MiB、Documents 3.3 MiB），Download 10.21 GiB 可选、Android 应用数据 42.1 GiB 默认排除；内容未采。经移动数据+VPN 中继采集耗流量，用户已批准核心集加密采集但执行停滞/待续（速率未实测，推断 4–17 分钟），不得记为已备份。依据 [USERDATA_INVENTORY_2026-12-25.md](docs/recovery/USERDATA_INVENTORY_2026-12-25.md)。
- **三门状态**：①候选 KMI CRC 层已闭合，残余签名定版（工作假设 (a)）+CFI/运行时未验；②★A 集+异地快照已完成，残余 B 集内容用户侧备份+userdata 内容未采，★门未齐；③绑哈希 RAM-only 探针单独授权未给。探针 **NO-GO**，全部产物 UNVERIFIED 禁刷。备份成立不等于恢复已证。

## 2026-12-25 L1 WiFi 三文档批量记账（append-only）

- **L1 闭包 77 件**：根 qca_cld3_wcn7750/cfg80211/mac80211/icnss2 等，闭包 77 件/40,315,306 B，与 L0 v3 重叠 49 件、增量 28 件；6,410 条导入 CRC mismatch 0、缺提供方 0，protected 交集仅 rfkill 15+libarc4 2（假设 (a) 下原厂签名件拒载，须候选替代件，cfg80211 导入 7/7、libarc4 2/2 覆盖且 CRC 相等，本体/precedence 未验）。固件已供给 bd_o10u/wpss.mdt+12 分段等，未决五件（athwlan/athsetup 等）六源无同名。依据 [L1_WIFI_CLOSURE_2026-12-25.md](docs/kernel/L1_WIFI_CLOSURE_2026-12-25.md)。
- **DT/WPSS 实证**：本机 WiFi 是 icnss2 集成路径非 cnss2/PCI（PCIe 基座 disabled、无 cnss 节点）；`qcom,wcn7750` 五轨供应商引用全解析（load 全 0、投票未知），WPSS remoteproc（`qcom,tuna-wpss-pas`，wpss.mdt）加载链结构已证、PAS/TZ 接受度与 glink/WLFW 运行时未证。依据 [L1_WIFI_DT_WPSS_2026-12-25.md](docs/kernel/L1_WIFI_DT_WPSS_2026-12-25.md)。
- **PAS 补入+cnss2 裁剪**：`qcom_q6v5_pas` 原不在 77 件内，补入 +4 件；裁 cnss2 根 -6 件；推荐 L1 组镜像基线 **75 件/38,573,538 B**，5,884 条导入 CRC mismatch 0、protected 交集不变。裁剪为按本机 DT 的推断，运行时按名请求 cnss2 则回滚。依据 [L1_WIFI_PAS_TRIM_2026-12-25.md](docs/kernel/L1_WIFI_PAS_TRIM_2026-12-25.md)。
- **晨间总结**：[MORNING_SUMMARY_2026-12-25.md](docs/MORNING_SUMMARY_2026-12-25.md) 一页汇总三门/残余/待拍板（签名定版、B 集、userdata WiFi 采、探针两段授权）。L0 未通过前不进 L1，探针 **NO-GO**，UNVERIFIED 禁刷不变。

## 2026-12-25 L2蓝牙/btqca构建/L1显示触控/音频预备批量记账（append-only）

- **L2 蓝牙预备**：候选 config BT/BT_QCA/BT_HCIUART+QCA/RFKILL/LIB_ARC4 全 =m，蓝牙栈可由候选自建模块提供，绕开假设 (a) 下原厂 bluetooth 54+btqca 5 protected 拒载面及 device_find_any_child 导入面，不依赖签名三选一定版；固件 ornbtfw10/ornnv10 已供给（TLV 路径用 .tlv 件勿混 .mbn），hmt20 禁用不变。八轨 load 推荐首版填下游值 0+TODO，不发明投票值。L2 未立项。依据 [L2_BLUETOOTH_PREP_2026-12-25.md](docs/hardware/L2_BLUETOOTH_PREP_2026-12-25.md)（SHA256 `4be2dd36…89ea`）。
- **btqca 草案编译验证**：独立 worktree 应用草案 diff（4 文件 +82/−1），r510928 构建 btqca.o/hci_qca.o W=1 rc=0 无警告，strings 实证 orn 模板/qcom,wcn7750-bt/八轨入目标文件；手动 modpost rc=0 零 undefined，btqca.ko 470,736 B `b82a71fa…88b7`、hci_uart.ko 2,112,952 B `6a8b648b…020`，__versions CRC 对 fragment symvers mismatch/缺失 0；dt_binding_check rc=0。只证编译/modpost/binding 静态通过，未签名、load_uA TODO 阻塞不变，草案未进主候选。依据 [BTQCA_WCN7750_BUILD_2026-12-25.md](docs/hardware/BTQCA_WCN7750_BUILD_2026-12-25.md)（SHA256 `8b3f5d89…0fff`）。
- **L1 显示/触控闭包**：符号闭包 93 件/14,497,912 B（91 vendor_boot+2 vendor_dlkm，全未签名），与 L0 v3 重叠 56、增量 37 件；5,545 条导入 CRC mismatch 0、protected 交集 0，假设 (a) 下无拒载件。本机面板 o10u_42_02_0a 身份已证、触控双供固件+THP ini 全 SUPPLIED；阻塞：触控选份 tm/csot 与 strap 电平未证（禁试错加载）、默认面板选择机制未证、msm_drm 四 token 未决、DT 供应商 dispcc_tuna/spi_msm_geni 真增量未补。L0 未通过前不进 L1。依据 [L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md](docs/kernel/L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md)（SHA256 `3c33b4b9…85fdb`）。
- **音频预备**：闭包并集 63 件，CRC/protected 继承全集零面结论，aw882xx_acf 内嵌 monitor 与 sipa.bin 供给实证、adsp mdt 分段完整；H-PD-2 仍 BLOCKED，主阻塞收窄为用户态 pd-mapper/adsprpcd 证据全缺，另 aw PID/ACDB 选套/hal_monitor 运行时未定。音频保持 L2 OUT，L0 静音不变。依据 [AUDIO_PREP_2026-12-25.md](docs/hardware/AUDIO_PREP_2026-12-25.md)（SHA256 `500e949d…cc21`）。
- **三门状态不变**：①KMI CRC 层闭合，残余签名定版+CFI/运行时未验；②★A 集+异地完成，残余 B 集内容+userdata 内容未采；③探针单独授权未给。探针 **NO-GO**，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 L2蓝牙/btqca构建/L1显示触控/音频预备批量记账（append-only）

- **L2 蓝牙预备**：候选 config BT/BT_QCA/BT_HCIUART+QCA/RFKILL/LIB_ARC4 全 =m，蓝牙栈可由候选自建模块提供，绕开假设 (a) 下原厂 bluetooth 54+btqca 5 protected 拒载面及 device_find_any_child 导入面，不依赖签名三选一定版；固件 ornbtfw10/ornnv10 已供给（TLV 路径用 .tlv 件勿混 .mbn），hmt20 禁用不变。八轨 load 推荐首版填下游值 0+TODO，不发明投票值。L2 未立项。依据 [L2_BLUETOOTH_PREP_2026-12-25.md](docs/hardware/L2_BLUETOOTH_PREP_2026-12-25.md)（SHA256 `4be2dd36…89ea`）。
- **btqca 草案编译验证**：独立 worktree 应用草案 diff（4 文件 +82/−1），r510928 构建 btqca.o/hci_qca.o W=1 rc=0 无警告，strings 实证 orn 模板/qcom,wcn7750-bt/八轨入目标文件；手动 modpost rc=0 零 undefined，btqca.ko 470,736 B `b82a71fa…88b7`、hci_uart.ko 2,112,952 B `6a8b648b…020`，__versions CRC 对 fragment symvers mismatch/缺失 0；dt_binding_check rc=0。只证编译/modpost/binding 静态通过，未签名、load_uA TODO 阻塞不变，草案未进主候选。依据 [BTQCA_WCN7750_BUILD_2026-12-25.md](docs/hardware/BTQCA_WCN7750_BUILD_2026-12-25.md)（SHA256 `8b3f5d89…0fff`）。
- **L1 显示/触控闭包**：符号闭包 93 件/14,497,912 B（91 vendor_boot+2 vendor_dlkm，全未签名），与 L0 v3 重叠 56、增量 37 件；5,545 条导入 CRC mismatch 0、protected 交集 0，假设 (a) 下无拒载件。本机面板 o10u_42_02_0a 身份已证、触控双供固件+THP ini 全 SUPPLIED；阻塞：触控选份 tm/csot 与 strap 电平未证（禁试错加载）、默认面板选择机制未证、msm_drm 四 token 未决、DT 供应商 dispcc_tuna/spi_msm_geni 真增量未补。L0 未通过前不进 L1。依据 [L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md](docs/kernel/L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md)（SHA256 `3c33b4b9…85fdb`）。
- **音频预备**：闭包并集 63 件，CRC/protected 继承全集零面结论，aw882xx_acf 内嵌 monitor 与 sipa.bin 供给实证、adsp mdt 分段完整；H-PD-2 仍 BLOCKED，主阻塞收窄为用户态 pd-mapper/adsprpcd 证据全缺，另 aw PID/ACDB 选套/hal_monitor 运行时未定。音频保持 L2 OUT，L0 静音不变。依据 [AUDIO_PREP_2026-12-25.md](docs/hardware/AUDIO_PREP_2026-12-25.md)（SHA256 `500e949d…cc21`）。
- **三门状态不变**：①KMI CRC 层闭合，残余签名定版+CFI/运行时未验；②★A 集+异地完成，残余 B 集内容+userdata 内容未采；③探针单独授权未给。探针 **NO-GO**，UNVERIFIED 禁刷，未碰设备。

## 2026-12-25 NixOS minimal/stage1接线批量记账（append-only）

- **NixOS minimal 断言清零**：公钥单源落地——新建真源 `nixos/hosts/onyx-minimal/authorized-keys.txt`（SHA256 `458d1e23…6892`，真实公钥 `muse-<termux-host>`，与探针 initrd 同钥，私钥未入仓），`authorized-keys.nix` 降为转发层；便携 Nix 2.36.1 求值 1534 条断言失败 **2→0**（余 2 条既有 UNVERIFIED 警告），toplevel drvPath 求值成功。可达子集 aarch64 dropbear 2026.95+busybox 1.37.0 substitute 构建 rc=0。依据 [NIXOS_MINIMAL_BUILD_2026-12-25.md](docs/nixos/NIXOS_MINIMAL_BUILD_2026-12-25.md)（SHA256 `8c3e6cc0…dcb6`）。
- **全构建不可达**：toplevel dry-run 244 derivations 待建+408 paths 待拉（428 MiB/解包 1.6 GiB）；本机无 aarch64 builder（platform mismatch 实测）、tmpfs/内存上限、且建成也只是 generic 内核+占位 rootfs 证明不了启动。推荐等 aarch64 原生/远程 builder，无 builder 前不强行全构建。
- **stage1 单源接线**：`package-probe-image.py` 三入口省略 `--authorized-keys` 时默认读仓内真源 txt，显式路径优先，真源缺失 fail-closed；自测 **79/79 PASS**，真源去注释与现用公钥逐字节相等。未重组 UKI，v3 哈希 `bb7795d7…55d` 不变；预期漂移：v3 内钥为纯钥行、真源含 2 行注释，现无 flag 对 v3 跑 accept-uki 仅 L3 字节项 FAIL（钥相同），下次重组注入真源全文转绿并重新登记哈希，探针按 v3 授权须知此项。单钥警告保留，是否加备用钥待用户定。依据 [STAGE1_KEY_WIRING_2026-12-25.md](docs/nixos/STAGE1_KEY_WIRING_2026-12-25.md)（SHA256 `e647567e…cd06a`）。
- **三门状态不变**：①KMI CRC 层闭合，残余签名定版+CFI/运行时未验；②★A 集+异地完成，残余 B 集内容+userdata 内容未采；③探针单独授权未给。探针 **NO-GO**，UNVERIFIED 禁刷，未碰设备。

- 2026-12-25：V23 漂移修复——4 关键文档入双索引、研究包 513 指针、7 根看板回填今晨口径、offsite sums 补加密件；append-only，三门/NO-GO 不变。

- 2026-12-25 传感器/指纹/NFC 预备清单（并集 42 件，传感器 L2 可预备/NFC 后置/指纹排除）+ V23 漂移修复确认，批量记账 append-only；三门/NO-GO 不变。依据 [SENSORS_FP_NFC_PREP_2026-12-25.md](docs/hardware/SENSORS_FP_NFC_PREP_2026-12-25.md)。

- 2026-12-25 签名 (a) 保留 protected 表定版（探针/L0，L1/L2 前再议 b/c）；三门①残余仅运行时验证。

- 2026-12-25 探针第一段 FD 用户授权（单次 RAM-only、接受 userdata 残余、待主机执行），执行包已备；第二段未授权。

- 2026-12-25 相机/基带/GPU 预备清单（相机 RAW 后置/可用排除、基带只读前置/语音排除、GPU M0 待拍板）+ B 集加密上云完成 + 签名 (a) 定版与探针第一段授权确认，批量记账 append-only；★残余仅 userdata，探针待执行 NO-GO/UNVERIFIED 不变。

- 2026-12-25 电源/suspend/充电预备清单（闭包 55 件，遥测+guard L0 IN 待标定、suspend L2/G6 默认禁用、快充 OUT、无线排除），批量记账 append-only；三门/NO-GO 不变。依据 [POWER_PREP_2026-12-25.md](docs/hardware/POWER_PREP_2026-12-25.md)。

- 2026-12-25 SBOM 脚本接 run-static-checks + SBOM.md 条目转 manifest 68 条（自测 13/13、回归 105/0/17、schema SKIP），批量记账 append-only；三门/NO-GO 不变。依据 [CI_SBOM_PREP_2026-12-25.md](docs/ci/CI_SBOM_PREP_2026-12-25.md) §6。

- 2026-12-25 上游贡献预备清单（U1 btqca/U2 配置/U3 BootShim/U4 DXE+SEC/U5 Mesa backport 就绪度与提交规范，预备 only 未提交、对外逐项批准），批量记账 append-only；三门/NO-GO 不变。依据 [UPSTREAM_PREP_2026-12-25.md](docs/UPSTREAM_PREP_2026-12-25.md)。

- 2026-12-25 LSM A/B/C（推荐 A bpf-only）与 SiPolicy A/B+pstore 双 guard（推荐 A+双 guard）决策一页纸，未定版、第二段授权前拍板，批量记账 append-only；三门/NO-GO 不变。依据 [LSM_ABC_DECISION_2026-12-25.md](docs/nixos/LSM_ABC_DECISION_2026-12-25.md)、[SIPOLICY_PSTORE_DECISION_2026-12-25.md](docs/boot-chain/SIPOLICY_PSTORE_DECISION_2026-12-25.md)。

- 2026-12-25 备用钥双钥方案（备用钥对已生成、注入设计与故障域警告，待用户定版启用/离线抄存），批量记账 append-only；三门/NO-GO 不变。依据 [SPARE_KEY_DUAL_2026-12-25.md](docs/nixos/SPARE_KEY_DUAL_2026-12-25.md)。

- 2026-12-25 aarch64 builder 免费方案调研（推荐 nixbuild.net 首验/GitHub Actions 公开仓长期/Oracle A1 备选，额度待核、未开通未上传），批量记账 append-only；三门/NO-GO 不变。依据 [AARCH64_BUILDER_OPTIONS_2026-12-25.md](docs/nixos/AARCH64_BUILDER_OPTIONS_2026-12-25.md)。

- 2026-12-25 LSM A/SiPolicy 探针期 A/pstore 双 guard 用户按推荐定版（不改现镜像哈希），记 DECISION_LOG append-only；三门/NO-GO 不变。

- 2026-12-25 按伊蕾娜审阅修登记漂移（顶层日期口径/重复记账标注/RISK 计数口径/V23 入包，研究包 529 条目），append-only；三门/NO-GO 不变。

- 2026-12-25 UKI v4 LSM 定版重组（lsm=bpf+公钥真源全文+marker-4，UKI `c4c84aed…83f1b` accept 17/17 静态 only，第二段绑新哈希）+伊蕾娜审阅漂移修正落地（mainline/Mu 两线待回），批量记账 append-only；三门/NO-GO 不变。依据 [PROBE_UKI_V4_LSM_2026-12-25.md](docs/kernel/PROBE_UKI_V4_LSM_2026-12-25.md)。

- 2026-12-25 stage2 lsm=bpf 落地求值复验（断言 1534/0、与 UKI v4 对齐）+正午总结落盘，批量记账 append-only；三门/NO-GO 不变。依据 [STAGE2_LSM_BPF_2026-12-25.md](docs/nixos/STAGE2_LSM_BPF_2026-12-25.md)、[NOON_SUMMARY_2026-12-25.md](docs/NOON_SUMMARY_2026-12-25.md)。

- 2026-12-25 Mesa 825 backport overlay 草案物化+求值（未接线、差集恰一件、M0 待拍板），批量记账 append-only；三门/NO-GO 不变。依据 [MESA825_OVERLAY_DRAFT_2026-12-25.md](docs/hardware/MESA825_OVERLAY_DRAFT_2026-12-25.md)。

- 2026-12-25 CI 本地 cron 化静态回归（ci-local-cron.py 自测 6/6、全量 107/0/17，crontab 示例未安装、未启用外部服务），批量记账 append-only；三门/NO-GO 不变。依据 [CI_LOCAL_CRON_2026-12-25.md](docs/ci/CI_LOCAL_CRON_2026-12-25.md)。

- 2026-12-25 一致性审计 V24 轻量全绿（证据哈希 60/0/1、回归 107/0/17、链接 2282/0、docs 284/284，V23-01/02 指针层与 V23-04/08 关闭、R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V24_2026-12-25.md](docs/audit/CONSISTENCY_V24_2026-12-25.md)。

- 2026-12-25 探针第一段主机侧预检合成演练（自测 23/23、10 类失败全拦、真载荷复算一致，未碰设备未调用 fastboot/adb），批量记账 append-only；三门/NO-GO 不变。依据 [PROBE_STAGE1_PREFLIGHT_SYNTH_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_PREFLIGHT_SYNTH_2026-12-25.md)。

- 2026-12-25 userdata WiFi/USB 采集脚本草案（dry-run 默认、--execute 拒绝、合成 16/16、relay 拒绝，未碰设备未采集），批量记账 append-only；三门/NO-GO 不变。依据 [USERDATA_COLLECT_WIFI_USB_DRAFT_2026-12-25.md](docs/recovery/USERDATA_COLLECT_WIFI_USB_DRAFT_2026-12-25.md)。

- 2026-12-25 下午总结一页纸（续正午总结，正午后增量+待拍板合并清单附推荐），批量记账 append-only；三门/NO-GO 不变。依据 [AFTERNOON_SUMMARY_2026-12-25.md](docs/AFTERNOON_SUMMARY_2026-12-25.md)。

- 2026-12-25 双钥 UKI v5 草案实际组装（仅双钥注入+marker，assemble 21/21、accept 17/17，真源未动、不替换 v4 授权绑定），批量记账 append-only；三门/NO-GO 不变。依据 [PROBE_UKI_V5_DUALKEY_DRAFT_2026-12-25.md](docs/kernel/PROBE_UKI_V5_DUALKEY_DRAFT_2026-12-25.md)。

- 2026-12-25 aarch64 builder 首验执行清单细化（nixbuild.net 免费额度/上传面实查/分级冒烟/回退，未注册未上传），批量记账 append-only；三门/NO-GO 不变。依据 [BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md](docs/nixos/BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md)。

- 2026-12-25 上游 U2 onyx.toml kernel_compression Issue 草稿细化（一事一帖四问、模板默认值标推断，未发送未联系上游），批量记账 append-only；三门/NO-GO 不变。依据 [UPSTREAM_U2_ONYX_TOML_ISSUE_DRAFT_2026-12-25.md](docs/UPSTREAM_U2_ONYX_TOML_ISSUE_DRAFT_2026-12-25.md)。

- 2026-12-25 L1 WiFi 固件五件供给清单复核（六源无同名、config.ini 降为日志文案残留、R-070 未满足，只清单未下载本体），批量记账 append-only；三门/NO-GO 不变。依据 [L1_WIFI_FIRMWARE_SUPPLY_RECHECK_2026-12-25.md](docs/kernel/L1_WIFI_FIRMWARE_SUPPLY_RECHECK_2026-12-25.md)。

- 2026-12-25 btqca load_uA 公开依据复核（模板沿袭、八轨先例不全、allow-set-load 门控，维持 0+TODO、阻塞降为 L2 功能定版，未改主候选），批量记账 append-only；三门/NO-GO 不变。依据 [BTQCA_LOAD_UA_RECHECK_2026-12-25.md](docs/hardware/BTQCA_LOAD_UA_RECHECK_2026-12-25.md)。

- 2026-12-25 触控固件选份复核（样本反汇编解明选名只看 GPIO27、阻塞降为电平一采即定，未试错、L0 触控 OUT 不变），批量记账 append-only；三门/NO-GO 不变。依据 [TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md](docs/hardware/TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md)。

- 2026-12-25 音频 H-PD-2 用户态复核（pd-mapper/adsprpcd 开源件已备、「全缺」口径修正、阻塞降为有件无 onyx 数据，H-PD-2 仍 BLOCKED、音频 L2 OUT 不变），批量记账 append-only；三门/NO-GO 不变。依据 [AUDIO_HPD2_USERSPACE_RECHECK_2026-12-25.md](docs/hardware/AUDIO_HPD2_USERSPACE_RECHECK_2026-12-25.md)。

- 2026-12-25 传感器 L2 预备清单复核（闭包复算一致、条数 74→64 更正、用户空间阻塞降级，L2 可预备、L0 OUT 不变），批量记账 append-only；三门/NO-GO 不变。依据 [SENSORS_L2_PREP_RECHECK_2026-12-25.md](docs/hardware/SENSORS_L2_PREP_RECHECK_2026-12-25.md)。

- 2026-12-25 基带只读枚举预备复核（闭包复算一致、config 前置、用户态阻塞降级、六门缺一不开，基带 L0/L1 OUT 不变、未启动 MPSS），批量记账 append-only；三门/NO-GO 不变。依据 [MODEM_READONLY_ENUM_RECHECK_2026-12-25.md](docs/hardware/MODEM_READONLY_ENUM_RECHECK_2026-12-25.md)。

- 2026-12-25 相机 RAW 后置清单复核（闭包复算一致、供给计数归属更正、无主线驱动命中，RAW 后置、可用相机排除不变），批量记账 append-only；三门/NO-GO 不变。依据 [CAMERA_RAW_DEFERRED_RECHECK_2026-12-25.md](docs/hardware/CAMERA_RAW_DEFERRED_RECHECK_2026-12-25.md)。

- 2026-12-25 电源遥测标定预备复核（闭包复算一致、guard 合成 47/47、落地缺口与 G-C2/G-C3 协议补齐，遥测+guard L0 IN 待标定、suspend/快充 OUT 不变），批量记账 append-only；三门/NO-GO 不变。依据 [POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md](docs/hardware/POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md)。

- 2026-12-25 battery-guard NixOS 服务单元物化草案（模块+守护未接线、双重防误武装、求值断言门实测，遥测+guard L0 IN 待标定、suspend/快充 OUT 不变），批量记账 append-only；三门/NO-GO 不变。依据 [BATTERY_GUARD_SERVICE_DRAFT_2026-12-25.md](docs/hardware/BATTERY_GUARD_SERVICE_DRAFT_2026-12-25.md)。

- 2026-12-25 NFC 后置清单复核（闭包复算一致、绑定不匹配新定性、双栈装配未知、用户空间有件不可用，单独立项后置、L0 OUT 不变），批量记账 append-only；三门/NO-GO 不变。依据 [NFC_DEFERRED_RECHECK_2026-12-25.md](docs/hardware/NFC_DEFERRED_RECHECK_2026-12-25.md)。

- 2026-12-25 显示面板选择机制复核（ABL cmdline 选供、default-panel 仅无参数回退、L1 参数待定版，L0 不受影响），批量记账 append-only；三门/NO-GO 不变。依据 [PANEL_SELECTION_RECHECK_2026-12-25.md](docs/hardware/PANEL_SELECTION_RECHECK_2026-12-25.md)。

- 2026-12-25 一致性审计 V25（哈希/回归/链接/指针全绿、索引并集口径观察、重复存量未增），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V25_2026-12-25.md](docs/audit/CONSISTENCY_V25_2026-12-25.md)。

- 2026-12-25 13 点阶段小结（12:31 后增量汇总、三门与待拍板清单、真机三步顺序），批量记账 append-only；三门/NO-GO 不变。依据 [SUMMARY_1300_2026-12-25.md](docs/SUMMARY_1300_2026-12-25.md)。

- 2026-12-25 GPU kgsl 闭包复核（五根并集 88 件复算一致、来源/vermagic 登记、签名/固件面收窄，M0 待拍板、运行时未验），批量记账 append-only；三门/NO-GO 不变。依据 [GPU_KGSL_CLOSURE_RECHECK_2026-12-25.md](docs/hardware/GPU_KGSL_CLOSURE_RECHECK_2026-12-25.md)。

- 2026-12-25 L0 89 件闭包复算复核（25 根闭包复算一致、CRC/protected 双向 0、v3/v4/v5 staging 一致，DT/运行时残余不变），批量记账 append-only；三门/NO-GO 不变。依据 [L0_CLOSURE_RECHECK_2026-12-25.md](docs/kernel/L0_CLOSURE_RECHECK_2026-12-25.md)。

- 2026-12-25 KMI 签名 (a) 残余清单复核（静态闭合面与残余六项、R-064 运行时/L1/L2 面仍开放），批量记账 append-only；三门/NO-GO 不变。依据 [KMI_SIGNING_A_RESIDUAL_RECHECK_2026-12-25.md](docs/kernel/KMI_SIGNING_A_RESIDUAL_RECHECK_2026-12-25.md)。

- 2026-12-25 恢复骨干清单复核（官方包/A 集/B 集与异地加密件文件级复算一致、缺口 G-D 口径与登记漂移观察，恢复骨干仍未成立），批量记账 append-only；三门/NO-GO 不变。依据 [RECOVERY_BACKBONE_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_BACKBONE_RECHECK_2026-12-25.md)。

- 2026-12-25 RECOVERY_STATUS 漂移回填（B 集加密上云取代「仅哈希」登记、★残余仅 userdata、异地时点/G-D/三门口径同步，恢复骨干仍未成立），批量记账 append-only；三门/NO-GO 不变。依据 [RECOVERY_BACKBONE_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_BACKBONE_RECHECK_2026-12-25.md)。

- 2026-12-25 UEFI FD 静态复核复跑（FD/img 复算一致、accept 14/14、FV/内嵌 FD/DTB 结构核查，运行时未验），批量记账 append-only；三门/NO-GO 不变。依据 [UEFI_FD_STATIC_RECHECK_2026-12-25.md](docs/boot-chain/UEFI_FD_STATIC_RECHECK_2026-12-25.md)。

- 2026-12-25 UKI v4 静态复核复跑（目录 6/6、accept 17/17、cmdline/marker/闭包核对，运行时未验、v5 未替换 v4），批量记账 append-only；三门/NO-GO 不变。依据 [UKI_V4_STATIC_RECHECK_2026-12-25.md](docs/kernel/UKI_V4_STATIC_RECHECK_2026-12-25.md)。

- 2026-12-25 NixOS minimal 求值复跑复核（断言 1534/0、lsm=bpf 对齐未漂移、toplevel drvPath 仍被 xattr 挡住、构建等 builder），批量记账 append-only；三门/NO-GO 不变。依据 [NIXOS_MINIMAL_EVAL_RECHECK_2026-12-25.md](docs/nixos/NIXOS_MINIMAL_EVAL_RECHECK_2026-12-25.md)。

- 2026-12-25 R-064 至 R-072 风险复核（九条无一整体关闭、定版降残余与子项关闭口径、编号计数更正），批量记账 append-only；三门/NO-GO 不变。依据 [RISK_R064_R072_RECHECK_2026-12-25.md](docs/risk/RISK_R064_R072_RECHECK_2026-12-25.md)。

- 2026-12-25 R-070 固件供给清单复核（清单复算一致、口径漂移只报不改、子集 MISSING 11/BO §6 6/7、R-070 未满足不预关），批量记账 append-only；三门/NO-GO 不变。依据 [FIRMWARE_SUPPLY_R070_RECHECK_2026-12-25.md](docs/risk/FIRMWARE_SUPPLY_R070_RECHECK_2026-12-25.md)。

- 2026-12-25 分区 PL 门清单复核（PL-01..09 无一整体满足、子项推进三门、不变五门、划区评审不可开），批量记账 append-only；三门/NO-GO 不变。依据 [PARTITION_PL_GATES_RECHECK_2026-12-25.md](docs/recovery/PARTITION_PL_GATES_RECHECK_2026-12-25.md)。

- 2026-12-25 决策日志定版项复核（拍板三项与产物一致、设计定版未漂移、未定版清单与分享规则漂移观察），批量记账 append-only；三门/NO-GO 不变。依据 [DECISION_LOG_FINALIZED_RECHECK_2026-12-25.md](docs/audit/DECISION_LOG_FINALIZED_RECHECK_2026-12-25.md)。

- 2026-12-25 13 点半阶段小结（13:01 后复核复跑增量汇总、真机三步与待拍板清单），批量记账 append-only；三门/NO-GO 不变。依据 [SUMMARY_1330_2026-12-25.md](docs/SUMMARY_1330_2026-12-25.md)。

- 2026-12-25 一致性审计 V26（哈希/回归/链接全绿、docs 316/316 入包与 RESEARCH_INDEX、索引并集口径与重复存量观察），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V26_2026-12-25.md](docs/audit/CONSISTENCY_V26_2026-12-25.md)。

- 2026-12-25 SBOM 清单复核（manifest/生成器/CycloneDX 确定性复跑一致、覆盖增量与尾节漂移观察、完备性未证），批量记账 append-only；三门/NO-GO 不变。依据 [SBOM_MANIFEST_RECHECK_2026-12-25.md](docs/ci/SBOM_MANIFEST_RECHECK_2026-12-25.md)。

- 2026-12-25 SBOM.md 漂移回填（尾节与 §20 过时口径 append-only 取代、三门与定版同步、manifest 覆盖未完备），批量记账 append-only；三门/NO-GO 不变。依据 [SBOM_MANIFEST_RECHECK_2026-12-25.md](docs/ci/SBOM_MANIFEST_RECHECK_2026-12-25.md)。

- 2026-12-25 路线图 S 阶段复核（关键路径仍成立、ROADMAP 口径滞后观察、S0–S8 现行位置与 M2–M5 未达成），批量记账 append-only；三门/NO-GO 不变。依据 [ROADMAP_S_STAGES_RECHECK_2026-12-25.md](docs/audit/ROADMAP_S_STAGES_RECHECK_2026-12-25.md)。

- 2026-12-25 ROADMAP 现行口径补节（docs/ROADMAP.md §19 append-only 取代 §9–§18 时点口径、S0–S8 现行位置与计数同步），批量记账 append-only；三门/NO-GO 不变。依据 [ROADMAP_S_STAGES_RECHECK_2026-12-25.md](docs/audit/ROADMAP_S_STAGES_RECHECK_2026-12-25.md)。

- 2026-12-25 伊蕾娜 builder/Mesa 结论落盘（builder 额度口径修正、Mesa A825 backport 推荐最小适配；转达未本地复核，待拍板未注册未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_BUILDER_MESA_2026-12-25.md](docs/ELAINA_BUILDER_MESA_2026-12-25.md)。

- 2026-12-25 builder 首验清单 nixbuild 口径回填（「25 小时/月」措辞 append-only 取代为不绑卡一次性额度、首验额度纪律同步；转达未本地复核，待拍板未注册），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_BUILDER_MESA_2026-12-25.md](docs/ELAINA_BUILDER_MESA_2026-12-25.md)。

- 2026-12-25 伊蕾娜 Mu-Silicium 结论落盘（onyx 状态/先例与贡献规范核查；转达未本地复核，U2 待逐项批准未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_MU_SILICIUM_2026-12-25.md](docs/ELAINA_MU_SILICIUM_2026-12-25.md)。

- 2026-12-25 伊蕾娜 postmarketOS 结论落盘（onyx 无公开支持、SM8750 先例仅模板价值、前置为上游化+固件再分发；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_POSTMARKETOS_2026-12-25.md](docs/ELAINA_POSTMARKETOS_2026-12-25.md)。

- 2026-12-25 伊蕾娜 firmware 结论落盘（A825 无公开可再分发来源、A830 禁止替代、路径仅厂商提交/自有提取；转达未本地复核，未下载未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_FIRMWARE_2026-12-25.md](docs/ELAINA_FIRMWARE_2026-12-25.md)。

- 2026-12-25 伊蕾娜 mobile-nixos 结论落盘（无 onyx 条目、aarch64 cache full set、瓶颈在内核/DT/firmware、UEFI 路线不变；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_MOBILE_NIXOS_2026-12-25.md](docs/ELAINA_MOBILE_NIXOS_2026-12-25.md)。

- 2026-12-25 伊蕾娜 ABL/UKI 结论落盘（ABL 卡点定位与 header/ARB 先例、UKI .dtb/Type 1 建议与显示判据；转达未本地复核，未实施未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_ABL_UKI_2026-12-25.md](docs/ELAINA_ABL_UKI_2026-12-25.md)。

- 2026-12-25 伊蕾娜上游化结论落盘（子系统拆分并行、bindings 先行与 compatible 纪律、硬件依据门槛；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_UPSTREAMING_2026-12-25.md](docs/ELAINA_UPSTREAMING_2026-12-25.md)。

- 2026-12-25 伊蕾娜音频/WiFi/蓝牙结论落盘（无线主线基础与 WCN7750 口径修正、音频逐设备工程与 H-PD-2 不变；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_AUDIO_WIRELESS_2026-12-25.md](docs/ELAINA_AUDIO_WIRELESS_2026-12-25.md)。

- 2026-12-25 伊蕾娜显示/触控+电源结论落盘（panel/DSC/触控瓶颈与本地口径修正、电源骨架与快充/suspend 推断；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DISPLAY_POWER_2026-12-25.md](docs/ELAINA_DISPLAY_POWER_2026-12-25.md)。

- 2026-12-25 伊蕾娜 UFS/USB 结论落盘（参考板 vs 零售先例、PHY 表最高风险与不得套用、DP/PD 后置；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_UFS_USB_2026-12-25.md](docs/ELAINA_UFS_USB_2026-12-25.md)。

- 2026-12-25 伊蕾娜相机/传感器结论落盘（CAMSS 主线节奏与 raw+soft ISP 路径、sensor 型号口径修正、SSC 链与指纹/NFC 本地对照；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CAMERA_SENSORS_2026-12-25.md](docs/ELAINA_CAMERA_SENSORS_2026-12-25.md)。

- 2026-12-25 伊蕾娜 modem/GNSS 结论落盘（IPA/固件断点、GNSS 先行排序与本地六门对照；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_MODEM_GNSS_2026-12-25.md](docs/ELAINA_MODEM_GNSS_2026-12-25.md)。

- 2026-12-25 伊蕾娜指纹/NFC/震动结论落盘（难度排序、本地芯片样本口径修正、指纹排除/NFC 后置/震动型号不混同；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_FINGERPRINT_NFC_HAPTICS_2026-12-25.md](docs/ELAINA_FINGERPRINT_NFC_HAPTICS_2026-12-25.md)。

- 2026-12-25 伊蕾娜调频/热管理结论落盘（固件策略与 LMH 闭环、本地 EPSS 口径修正、A830 devfreq 不套 A825 与固定频率预期；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CPUFREQ_THERMAL_2026-12-25.md](docs/ELAINA_CPUFREQ_THERMAL_2026-12-25.md)。

- 2026-12-25 伊蕾娜结论汇总落盘（14 份结论阶段小结、路线一致性总览与本地口径修正清单；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 TEE/NPU/虚拟化三结论落盘（QTEE 保留与 EL1 客户端、NPU 固件再分发断点、Gunyah EL2 与虚拟化不列近期目标；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_TEE_NPU_VIRT_2026-12-25.md](docs/ELAINA_TEE_NPU_VIRT_2026-12-25.md)。

- 2026-12-25 一致性审计 V27（哈希/回归/链接全绿、docs 335/335 入包与 RESEARCH_INDEX、索引并集口径与重复存量观察），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V27_2026-12-25.md](docs/audit/CONSISTENCY_V27_2026-12-25.md)。

- 2026-12-25 伊蕾娜视频编解码结论落盘（iris 主线覆盖与本地无 SM8735 资源一致、固件签名门槛与 staging 规划、VPU 参数不得套 SM8750；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_VIDEO_CODEC_2026-12-25.md](docs/ELAINA_VIDEO_CODEC_2026-12-25.md)。

- 2026-12-25 伊蕾娜 PCIe/SMMU 结论落盘（PCIe 控制器成熟与无线链路定位、本地 WCN7750/icnss2 口径修正、MMU-500 形态与 SM8735 数据不得套 SM8750；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PCIE_SMMU_2026-12-25.md](docs/ELAINA_PCIE_SMMU_2026-12-25.md)。

- 2026-12-25 伊蕾娜时钟结论落盘（mainline 时钟框架与每代数据表成本、本地 tuna 供应商样本对照、顺序与 corner/clk_ignore_unused 口径；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CLOCK_2026-12-25.md](docs/ELAINA_CLOCK_2026-12-25.md)。

- 2026-12-25 待拍板合并清单落盘（已定版单列、13 项待决五组与推荐/延后影响，推荐不等于定版，未实施），批量记账 append-only；三门/NO-GO 不变。依据 [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md)。

- 2026-12-25 伊蕾娜 pinctrl/TLMM 结论落盘（pinctrl-msm 框架与第一批上游定位、本地 tuna 供应商样本对照、保留 pin 与远程所有权共存风险；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PINCTRL_TLMM_2026-12-25.md](docs/ELAINA_PINCTRL_TLMM_2026-12-25.md)。

- 2026-12-25 伊蕾娜结论汇总更新（新增 5 份结论并入，合计 19 份/720 行，取代 14 份/543 行口径；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜电源域/中断结论落盘（rpmhpd/RPMh 投票与数据表不可跨代复制、本地 pmk8550 形态口径修正、中断数据表阻塞与 PDC 唤醒；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_POWERDOMAIN_IRQ_2026-12-25.md](docs/ELAINA_POWERDOMAIN_IRQ_2026-12-25.md)。

- 2026-12-25 伊蕾娜 DMA 结论落盘（GPI DMA 驱动与三条路径、本地 SE4 GPI-only 对照修正、SE 固件所有权与 eSE 避让未采集；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DMA_2026-12-25.md](docs/ELAINA_DMA_2026-12-25.md)。

- 2026-12-25 伊蕾娜 interconnect/QUP 结论落盘（icc-rpmh 框架与拓扑表不可抄、本地 qnoc-tuna 样本对照、QUP SE 所有权阻塞与本地样本点同向；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_INTERCONNECT_QUP_2026-12-25.md](docs/ELAINA_INTERCONNECT_QUP_2026-12-25.md)。

- 2026-12-25 14 点阶段小结（13:30 后伊蕾娜各线增量与结论汇总 19 份/720 行、V27 全绿、待拍板 13 项五组；转达未本地复核，未实施），批量记账 append-only；三门/NO-GO 不变。依据 [SUMMARY_1400_2026-12-25.md](docs/SUMMARY_1400_2026-12-25.md)。

- 2026-12-25 伊蕾娜结论汇总再更新（新增 3 份结论并入，合计 22 份/815 行，取代 19 份/720 行口径；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性审计 V28（哈希/回归/链接全绿、docs 345/345 入包与 RESEARCH_INDEX、索引并集口径与重复存量观察），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V28_2026-12-25.md](docs/audit/CONSISTENCY_V28_2026-12-25.md)。

- 2026-12-25 伊蕾娜 remoteproc/SCM 结论落盘（框架成熟与平台数据/Gunyah 状态阻塞、本地 vendor 加载链样本对照、SCM 权限边界与保留 QTEE 口径；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_REMOTEPROC_SCM_2026-12-25.md](docs/ELAINA_REMOTEPROC_SCM_2026-12-25.md)。

- 2026-12-25 伊蕾娜 RPMh 结论落盘（RPMh 投票地基与 DTS 描述、本地供应商样本对照、cmd-db 保留/TCS/readback 风险；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_RPMH_2026-12-25.md](docs/ELAINA_RPMH_2026-12-25.md)。

- 2026-12-25 伊蕾娜结论汇总再更新（新增 2 份结论并入，合计 24 份/878 行，取代 22 份/815 行口径；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 cpuidle 结论落盘（cpuidle-psci/OSI/genpd 框架与启用分级、本地样本 suspend-param 登记口径修正、PSCI 固件契约未验；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CPUIDLE_2026-12-25.md](docs/ELAINA_CPUIDLE_2026-12-25.md)。

- 2026-12-25 伊蕾娜 AOSS/QMP 结论落盘（`qcom_aoss` 驱动与平台数据缺口、本地样本节点对照与 QMP 命名区分、深睡职责划分与 residency 验收；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_AOSS_QMP_2026-12-25.md](docs/ELAINA_AOSS_QMP_2026-12-25.md)。

- 2026-12-25 伊蕾娜 SMEM/IPCC/SMP2P 结论落盘（三驱动成熟与数值/EL1 映射/单写者门槛、本地样本节点对照、SMP2P v2 与内存图对齐；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SMEM_IPCC_SMP2P_2026-12-25.md](docs/ELAINA_SMEM_IPCC_SMP2P_2026-12-25.md)。

- 2026-12-25 伊蕾娜 watchdog 结论落盘（所有权/接口模式与 SMC-only、SM8735 归属未知、DTS reserved 姿势与判定顺序；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_WATCHDOG_2026-12-25.md](docs/ELAINA_WATCHDOG_2026-12-25.md)。

- 2026-12-25 伊蕾娜 hwspinlock 结论落盘（驱动与 SMEM 3 号锁协议常量、SSR/bust 前提、双 OS 同身份所有权风险；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_HWSPINLOCK_2026-12-25.md](docs/ELAINA_HWSPINLOCK_2026-12-25.md)。

- 2026-12-25 伊蕾娜 SPMI 结论落盘（框架成熟与 PMIC/SID/EL1/APID 门槛、本地 pmk8550 样本对照、APID 整机崩风险与三通道分工；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SPMI_2026-12-25.md](docs/ELAINA_SPMI_2026-12-25.md)。

- 2026-12-25 伊蕾娜 RTC 结论落盘（驱动成熟与 offset 策略、本地 RTC 未知对照、suspend alarm 与关机闹钟缺口、alarm 所有权须实测；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_RTC_2026-12-25.md](docs/ELAINA_RTC_2026-12-25.md)。

- 2026-12-25 伊蕾娜 TCSR 结论落盘（四角色与 clkref 归属逐代翻转、本地 tcsrcc-tuna 样本对照、syscon 后置与 clkref 内建要求、dload 位共享与 download mode 禁用；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_TCSR_2026-12-25.md](docs/ELAINA_TCSR_2026-12-25.md)。

- 2026-12-25 伊蕾娜 ADC 结论落盘（Gen3 SDAM+PBS 模型与 Gen4 评审不确定项、本地 spmi-adc5-gen3 样本对照、SDAM 不可跨 SoC 抄与 DTS 逐通道清洗、即时读验证与 ADC_TM 最后启用及双系统阈值覆盖；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_ADC_2026-12-25.md](docs/ELAINA_ADC_2026-12-25.md)。

- 2026-12-25 伊蕾娜 temp-alarm 结论落盘（报告型 zone 兜底与阶段估计、本地 spmi-temp-alarm 14+2 区样本对照、父节点 disabled 静默缺失与逐颗核对、GEN2 stage2 硬件关机与只报告不改阈值；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_TEMP_ALARM_2026-12-25.md](docs/ELAINA_TEMP_ALARM_2026-12-25.md)。

- 2026-12-25 伊蕾娜 PON 结论落盘（框架三件套与 PON/SDAM 分工、本地 pon_hlos/pwrkey 样本对照、reboot reason 单一权威写入者与通道未知、按键混合接线逐键确认与实际落点验收；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PON_2026-12-25.md](docs/ELAINA_PON_2026-12-25.md)。

- 2026-12-25 伊蕾娜 PMIC GPIO 结论落盘（驱动统一与 SID 写错中断静默失效、本地 pinctrl-spmi-gpio/mpp 样本对照、egpio 属 TLMM 与远程归属引脚留空、func 语义逐引脚不可抄与只初始化实际使用引脚；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PMIC_GPIO_2026-12-25.md](docs/ELAINA_PMIC_GPIO_2026-12-25.md)。

- 2026-12-25 伊蕾娜 SDAM 结论落盘（驱动/binding/PMK8550 先例成熟与实例分配/固件协议风险、本地 pmk8550 与 pon-log/LPG nvmem 样本对照、跨 OS 共享状态不可当私有 scratch 与只读诊断先行、lemans PSCRR 配置同步与静默普通重启；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SDAM_2026-12-25.md](docs/ELAINA_SDAM_2026-12-25.md)。

- 2026-12-25 伊蕾娜 LPG 结论落盘（驱动成熟与 compatible fallback、本地 pm8350c-pwm 基底节点样本对照与装配未证、pattern 跨交接存活与按通道划分所有权及 PPG/SDAM/PBS 静默失效、RGB 颜色缩放修复合入未确认与基线未核；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_LPG_2026-12-25.md](docs/ELAINA_LPG_2026-12-25.md)。

- 2026-12-25 伊蕾娜 LED/闪光灯结论落盘（flash 驱动成熟与 PM8550 compatible、本地 pm8350c-flash-led 节点样本对照、flash/LPG/WLED 勿混与背光 DCS 非 WLED、电流上限须本机规格/downstream DT 与 dtbo 300 mA/丢 overlay 禁止点亮口径、SPMI ownership/charger/热联动/双系统残留风险与只读识别→保守 torch→短 strobe→V4L2 同步顺序；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_LED_FLASH_2026-12-25.md](docs/ELAINA_LED_FLASH_2026-12-25.md)。

- 2026-12-25 一致性 V29 轻量复核（证据哈希 60/0/1、回归 109/0/17、链接 2769/0、研究包 621 条目指针一致、docs 双索引覆盖口径、重复记账存量 25 条、UKI v4/FD 授权绑定复算一致；只报不改），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V29_2026-12-25.md](docs/audit/CONSISTENCY_V29_2026-12-25.md)。

- 2026-12-25 伊蕾娜结论汇总再更新（204→260 行，新增 15 份结论并入、合计 39 份/1318 行取代 24 份/878 行口径，框架成熟与每代数据/TZ/Gunyah/PMIC 所有权阻塞总览、本地样本级口径修正；转达未本地复核，未提交），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 14 点半小结（续 14 点小结，14:00 后伊蕾娜 15 份结论并入汇总合计 39 份/1318 行、remoteproc/SCM/RPMh 至 LPG/LED 各线要点、一致性 V29 全绿、研究包当时 622 条目与回归/链接口径、三门与待拍板不变），批量记账 append-only；三门/NO-GO 不变。依据 [SUMMARY_1430_2026-12-25.md](docs/SUMMARY_1430_2026-12-25.md)。

- 2026-12-25 待拍板清单复核更新（13:51 后无新增拍板、A–E 共 13 项与推荐不变且无一项被实施/接线/发送/注册，研究包指针更新为当时 623 条目、回归 109/0/17 与链接 2785/0、V29 全绿，伊蕾娜 39 份结论不新增即时拍板项），批量记账 append-only；三门/NO-GO 不变。依据 [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md)。

- 2026-12-25 风险登记复核（登记本体 523 行/编号至 R-072 唯一 22 个计数口径、正文尾部滞后半天与下午定版现行口径、R-064..R-072 无一整体关闭与 R-072 结构未关闭、所有权类/单副本/builder 上传面登记缺口只报未编号；只读未改登记正文），批量记账 append-only；三门/NO-GO 不变。依据 [RISK_REGISTER_RECHECK_2026-12-25.md](docs/risk/RISK_REGISTER_RECHECK_2026-12-25.md)。

- 2026-12-25 风险登记下午定版回填（`RISK_REGISTER.md` 523→599 行 append-only、历史正文未改，签名 (a)/B 集上云/探针第一段授权第二段绑 v4 未授权/LSM·SiPolicy·pstore 定版与 v4 accept 17/17 现行口径入登记，所有权类/单副本/builder 上传面缺口只报未编号，R-064..R-072 无一整体关闭），批量记账 append-only；三门/NO-GO 不变。依据 [RISK_REGISTER.md](RISK_REGISTER.md)。

- 2026-12-25 决策日志漂移回填（`DECISION_LOG.md` 296→327 行 append-only、历史正文未改，补登记用户 12:22 研究包分享规则 standing rule 与整包不公开转发边界，历史决策队列取代口径与风险计数唯一编号 22 个口径，11:59 后无新增技术定版、下午草案未接线/发送/注册、待拍板 13 项不变），批量记账 append-only；三门/NO-GO 不变。依据 [DECISION_LOG.md](DECISION_LOG.md)。

- 2026-12-25 路线图漂移复核（只报不改：路线图本体 583 行未再追加与 §19 现行/§9–§18 时点口径、§19 后登记/公开研究增量不改关键路径不折算门禁、§19.3 计数滞后与 R-072 结构未关闭、阶段 M1 静态达成 M2–M5 未达成无漂移），批量记账 append-only；三门/NO-GO 不变。依据 [ROADMAP_DRIFT_RECHECK_2026-12-25.md](docs/audit/ROADMAP_DRIFT_RECHECK_2026-12-25.md)。

- 2026-12-25 SBOM 漂移复核（只报不改：manifest/生成器本体无漂移与自测 13/13、两跑 CycloneDX 确定性、尾节三门/定版口径一致，尾节研究包计数指针滞后、覆盖未完备无 Mesa/btqca 条目不得称物料完备、schema 未官方校验与 CI/公开边界/builder 待拍板不变），批量记账 append-only；三门/NO-GO 不变。依据 [SBOM_DRIFT_RECHECK_2026-12-25.md](docs/ci/SBOM_DRIFT_RECHECK_2026-12-25.md)。

- 2026-12-25 恢复状态漂移复核（只报不改：恢复状态本体无实质漂移与末节现行口径、★A 集 manifest 10/10 与 B 集/异地加密件文件级复算一致、官方包在位未重哈希，时点计数指针滞后与异地不含增量、G-D 缺口无变化、通道零验证实刷零次恢复骨干仍未成立），批量记账 append-only；三门/NO-GO 不变。依据 [RECOVERY_DRIFT_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_DRIFT_RECHECK_2026-12-25.md)。

- 2026-12-25 一致性 V30 轻量复核（只报不改：证据哈希/回归/链接全绿、研究包指针与五看板入包一致、docs 双索引并集覆盖口径、重复记账存量未增、UKI v4/FD 授权绑定复算一致与 R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V30_2026-12-25.md](docs/audit/CONSISTENCY_V30_2026-12-25.md)。

- 2026-12-25 构建矩阵漂移复核（只报不改：矩阵本体 358 行与尾节 V23 时点口径、变体表旧口径已被尾节取代，尾节后 UKI v4/v5/FD/stage2/草案/CI/定版授权增量未登记且未改变已授权载荷哈希，未构建变体与 builder/NixOS 全构建不可达无漂移，计数指针滞后与 R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [BUILD_MATRIX_DRIFT_RECHECK_2026-12-25.md](docs/ci/BUILD_MATRIX_DRIFT_RECHECK_2026-12-25.md)。

- 2026-12-25 驱动矩阵漂移复核（只报不改：矩阵本体 696 行与尾节 V23 时点口径、总矩阵 PMIC/相机/显示/触控滞后行已被样本/静态实证取代，尾节后闭包复算/Mesa·btqca 状态/所有权类风险/定版授权增量未登记，L0 冻结与 L1/L2 分级不变、运行时验证仍为零、R-070 6/7 未满足，计数指针滞后与 R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [DRIVER_MATRIX_DRIFT_RECHECK_2026-12-25.md](docs/hardware/DRIVER_MATRIX_DRIFT_RECHECK_2026-12-25.md)。

- 2026-12-25 主线迁移路线漂移复核（只报不改：路线图本体 507 行与尾节 V23 时点口径、尾节 B 集/签名/探针/UKI v3 表述已滞后不得再引，正文 PMIC/相机/显示/触控/WiFi/SMMU 滞后行已被样本/静态实证或转达修正方向取代，尾节后伊蕾娜 39 份结论/上游化与所有权类风险增量未登记，双轨/门禁/L0 冻结不变、运行时验证仍为零、R-070 6/7 未满足，计数指针滞后与 R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [MAINLINE_MIGRATION_DRIFT_RECHECK_2026-12-25.md](docs/kernel/MAINLINE_MIGRATION_DRIFT_RECHECK_2026-12-25.md)。

- 2026-12-25 项目状态看板漂移复核（只报不改：五看板与研究包内副本逐字节一致与双索引并集覆盖口径、文首 12-24 里程碑/任务表已被尾节取代且旧哈希不得当授权载荷，尾节三门与现行一致、计数指针滞后一批与 R-072 结构未关闭、重复长行只报不删，三门/分级/运行时零验证无漂移），批量记账 append-only；三门/NO-GO 不变。依据 [PROJECT_STATUS_BOARD_DRIFT_RECHECK_2026-12-25.md](docs/audit/PROJECT_STATUS_BOARD_DRIFT_RECHECK_2026-12-25.md)。

- 2026-12-25 15 点阶段小结（14:30 后登记漂移复核与回填汇总：待拍板 13 项不变、风险/决策日志下午定版回填、各漂移复核指针层滞后无实质漂移、V30 全绿、研究包 632 条目时点计数），批量记账 append-only；三门/NO-GO 不变。依据 [SUMMARY_1500_2026-12-25.md](docs/SUMMARY_1500_2026-12-25.md)。

- 2026-12-25 证据索引漂移复核（只报不改：索引本体与研究包内副本逐字节一致、索引内链接全通、尾部指针不滞后，docs 双索引并集覆盖口径与伊蕾娜结论转达限定，根文档现行哈希登记不齐、文首 12-24 口径已被尾节取代、重复存量只报不删，三门/分级/运行时零验证无漂移与 R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [EVIDENCE_INDEX_DRIFT_RECHECK_2026-12-25.md](docs/audit/EVIDENCE_INDEX_DRIFT_RECHECK_2026-12-25.md)。

- 2026-12-25 研究索引漂移复核（只报不改：索引本体与研究包内副本逐字节一致、索引内链接全通、尾部指针不滞后，docs 双索引并集覆盖口径与伊蕾娜结论转达限定，根文档现行哈希登记不齐、文首 12-24 口径已被尾节取代、重复存量只报不删，三门/分级/运行时零验证无漂移与 R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [RESEARCH_INDEX_DRIFT_RECHECK_2026-12-25.md](docs/audit/RESEARCH_INDEX_DRIFT_RECHECK_2026-12-25.md)。

- 2026-12-25 变更日志漂移复核（只报不改：日志本体与研究包内副本逐字节一致、日志内链接全通、尾条与上批记账一致，本日志不载现行计数且计数以双索引指针为准，旧包名/无日期标题/重复存量只报不删，历史口径已被尾部定版条目取代、docs 链接非全量索引与伊蕾娜结论转达限定，三门/分级/运行时零验证无漂移与 R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [CHANGELOG_DRIFT_RECHECK_2026-12-25.md](docs/audit/CHANGELOG_DRIFT_RECHECK_2026-12-25.md)。

- 2026-12-25 任务板漂移复核（只报不改：任务板本体与研究包内副本逐字节一致、板内链接全通、尾节与上批记账一致，本板不载现行计数且计数以双索引指针为准，重复节标题/重复长行只报不删且风险计数历史口径已更正，历史口径已被尾部定版条目取代、docs 链接非全量索引与伊蕾娜结论转达限定，三门/分级/运行时零验证无漂移与 R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [TASK_BOARD_DRIFT_RECHECK_2026-12-25.md](docs/audit/TASK_BOARD_DRIFT_RECHECK_2026-12-25.md)。

- 2026-12-25 项目状态漂移复核（只报不改：项目状态本体与研究包内副本逐字节一致、文件内链接全通、尾节与上批记账一致，本文件不载现行计数且计数以双索引指针为准，重复节标题/重复长行只报不删且风险计数历史口径已更正，历史口径已被尾部定版条目取代、旧哈希不得当授权载荷、docs 链接非全量索引与伊蕾娜结论转达限定，三门/分级/运行时零验证无漂移与 R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [PROJECT_STATUS_DRIFT_RECHECK_2026-12-25.md](docs/audit/PROJECT_STATUS_DRIFT_RECHECK_2026-12-25.md)。

- 2026-12-25 一致性 V31 轻量复核（只报不改：证据哈希/回归/链接全绿、研究包指针与五看板入包一致、docs 双索引并集覆盖口径、重复记账存量未增、UKI v4/FD 授权绑定复算一致与 R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V31_2026-12-25.md](docs/audit/CONSISTENCY_V31_2026-12-25.md)。

- 2026-12-25 15 点半阶段小结（15 点后双索引与三看板漂移复核本体一致、历史口径已被尾节取代、重复存量只报不删，一致性 V31 全绿，小结时点研究包/回归/链接计数与伊蕾娜三线未回，三门/分级/运行时零验证无漂移与 R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [SUMMARY_1530_2026-12-25.md](docs/SUMMARY_1530_2026-12-25.md)。

- 2026-12-25 待拍板清单复核更新（14:27 后无新增拍板、A–E 共 13 项与推荐不变且无一项被实施/接线/发送/注册，研究包指针更新与 V31 全绿，其间增量均为登记/复核层不新增即时拍板项，伊蕾娜结论转达限定与所有权类风险只报未编号，三门/NO-GO 不变），批量记账 append-only；三门/NO-GO 不变。依据 [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md)。

- 2026-12-25 风险登记复核更新（下午定版 append 回填已落地且与研究包内副本逐字节一致、登记内链接全通、风险计数口径更正，尾部口径现行化与无新增拍板，R-064..R-072 无一整体关闭与 R-072 结构未关闭，所有权类风险只报未编号及伊蕾娜结论转达限定，口令单副本/builder 上传面待拍板，三门/NO-GO 不变），批量记账 append-only；三门/NO-GO 不变。依据 [RISK_REGISTER_RECHECK_2026-12-25.md](docs/risk/RISK_REGISTER_RECHECK_2026-12-25.md)。

- 2026-12-25 16 点阶段小结（15 点半后待拍板与风险登记复核更新、13 项不变无一项实施、风险九条无一整体关闭与所有权类只报未编号，小结时点研究包/回归/链接计数与伊蕾娜三线未回，三门/分级/运行时零验证无漂移与 R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [SUMMARY_1600_2026-12-25.md](docs/SUMMARY_1600_2026-12-25.md)。

- 2026-12-25 伊蕾娜 MPP/AMUX、WLED、charger/FG 三结论（她已核对 640 条目版为基准，结论 39→42 份汇总增补；MPP 近代无节点替代 ADC AMUX/onyx 不预留、WLED 停老代 AMOLED 走 DDIC 默认不 bring-up、charger/FG 走 pmic-glink+battmgr/ADSP 且 90W 非目标先 PD，本地口径修正与分级不变，均为转达未本地复核原文，16 点小结上批已记账不重复，新三线已在跑），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_MPP_AMUX_2026-12-25.md](docs/ELAINA_MPP_AMUX_2026-12-25.md)、[ELAINA_WLED_2026-12-25.md](docs/ELAINA_WLED_2026-12-25.md)、[ELAINA_CHARGER_FG_2026-12-25.md](docs/ELAINA_CHARGER_FG_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V32 轻量复核（只报不改：证据哈希/回归/链接全绿、研究包指针与五看板入包一致、docs 双索引并集覆盖口径、重复记账存量未增、UKI v4/FD 授权绑定复算一致与 R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V32_2026-12-25.md](docs/audit/CONSISTENCY_V32_2026-12-25.md)。

- 2026-12-25 伊蕾娜 TSENS、USB Type-C/PD 两结论（她已核对 644 条目版为基准，结论 42→44 份汇总增补；TSENS 成熟/v2 fallback/DCVS 闭环在 LMH+EPSS、onyx critical-only 不抄下游降频表，Type-C/PD 非 AP tcpm 直驱走 PMIC GLINK+UCSI、状态机在固件/aDSP、ishtar 他机先例与 suspend 插拔坑，本地口径对照与分级不变，均为转达未本地复核原文，DDR 线在跑另补两线维持三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_TSENS_2026-12-25.md](docs/ELAINA_TSENS_2026-12-25.md)、[ELAINA_USB_TYPEC_PD_2026-12-25.md](docs/ELAINA_USB_TYPEC_PD_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 DDR devfreq/bwmon 结论（结论 44→45 份汇总增补；主线无 DDR 控制器驱动/XBL 初始化投票定频、OPP 静态聚合与 icc-bwmon 动态投票两路径下游数值勿搬、投票不回落与 INT_MAX 满速等坑，SM8735 需数据、门槛在 EL1 接受度与所有权划分，本地样本级在册与分级不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DDR_DEVFREQ_BWMON_2026-12-25.md](docs/ELAINA_DDR_DEVFREQ_BWMON_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 CPU 拓扑与能效模型结论（她已核对 645 条目版为基准，结论 45→46 份汇总增补；框架成熟数值是难点/capacity 归一全有全无、厂商初始值不可信与功率计修正先例、SM8735 推断无小核四档域划分先于数值勿抄相邻表，本地样本级在册只作锚点与分级不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CPU_TOPOLOGY_EM_2026-12-25.md](docs/ELAINA_CPU_TOPOLOGY_EM_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 DSI PHY/MDSS/DPU、perf PMU/CoreSight 两结论（DSI 线核对 647 条目版、perf 线核对 648 条目版为基准，结论 46→48 份汇总增补；DSI 同框架但 PHY 代际差异不能只改 compatible/零售验证薄弱 catalog 合入≠点亮/DSC 与 TE 修复须在基线/先固定刷新率 GOP 保底，perf 通用 PMU 只中断/私有事件与 SPE 不预设/L2-LLCC 无专用 PMU/CoreSight 缺拓扑与电源域后置不描述，本地面板与 config 样本级在册、节点与 EL1 未验、分级不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DSI_MDSS_DPU_2026-12-25.md](docs/ELAINA_DSI_MDSS_DPU_2026-12-25.md)、[ELAINA_PERF_PMU_CORESIGHT_2026-12-25.md](docs/ELAINA_PERF_PMU_CORESIGHT_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V33 轻量复核与伊蕾娜 thermal cooling 结论（V33 只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3002/0、当时 651 条目双索引指针一致、重复存量 25 条未增、载荷复算与授权绑定一致；thermal 她已核对 651 条目版为基准，结论 48→49 份汇总增补，CPU 交 LMH/GPU 交 Linux devfreq cooling/其余 hot/critical、cpufreq cooling 框架在但 DTSI 未声明/GPU 唯一限频对象、power_allocator 无前提不上不抄多级表、skin 策略无人管需单独测，本地 vendor 骨架样本级在册与 mainline 不同层、L0 不改 trip、skin 丢 overlay fail-closed，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V33_2026-12-25.md](docs/audit/CONSISTENCY_V33_2026-12-25.md)、[ELAINA_THERMAL_COOLING_2026-12-25.md](docs/ELAINA_THERMAL_COOLING_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 USB PHY（QMP/eUSB2/HS）结论（结论 49→50 份汇总增补；8550/8650 SNPS eUSB2+repeater+QMP 与 8750 M31 形态、init/tuning 表逐代不可复制、现代 HS 非经典 PHY 枚举≠眼图裕量、warm reboot/OTG/suspend 四坑，onyx 标称 USB2 不能证明无 QMP/DP 布线、SM8735 数据全查不到，本地 dtbo repeater 节点与 vendor SNPS 模块名样本级在册、表数值未采集、L0 供应商缺口已登记、四坑未实施未验，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_USB_PHY_2026-12-25.md](docs/ELAINA_USB_PHY_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 Adreno GMU/GPU devfreq 结论（结论 50→51 份汇总增补；三代共框架 a6xx GMU 复用、SQE/GMU/AQE/zap 分工与 zap MDT+PAS、A830 OPP/ACD clamp 坑，A825 门槛在 catalog/OPP/ACD/固件命名/zap PAS/Gunyah 放行、SM8735 数据查不到 Mesa ≠ 内核支持，本地 kgsl 闭包与 mainline 不同层、仅 gen80600_gmu.bin 一名在表、SQE/AQE 形态未知、Mesa 草案未接线 M0 待拍板，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_ADRENO_GMU_DEVFREQ_2026-12-25.md](docs/ELAINA_ADRENO_GMU_DEVFREQ_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜音频 codec WCD/WSA、WiFi ath12k/WCN 两结论（音频线核对 653 条目版、WiFi 线核对 654 条目版为基准，结论 51→53 份汇总增补；音频框架成熟零售卡板级、扬声器保护能出声≠有保护、onyx 不预设 WCD9395+WSA8845 且 ACDB≠.tplg，WiFi 7850 先例/7880 不支持、board 与 SAR 坑、断电无 WoWLAN，本地口径修正：音频拓扑 WCD9378+2×AW882xx+2×SIA91xx 已定版/WSA 疑超集、WiFi WCN7750+icnss2 已定/786x 推断不采信/固件五件未决，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_AUDIO_CODEC_WCD_WSA_2026-12-25.md](docs/ELAINA_AUDIO_CODEC_WCD_WSA_2026-12-25.md)、[ELAINA_WIFI_ATH12K_WCN_2026-12-25.md](docs/ELAINA_WIFI_ATH12K_WCN_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 UFS PHY/host 结论（结论 53→54 份汇总增补；qmp-ufs 表+ufs-qcom host+core/ICE 框架成熟、8750 新寄存器布局表非改 compatible、QMP 表逐 SoC 错表 timeout、MCQ 未默认启用/ICE 与 HWKM 先例、无 retention 全下电全 reinit，onyx 保守 Gear legacy 先行、ICE 三阶段不复用 HyperOS 密钥、SM8735 数据全查不到，本地 vendor 闭包与 dtbo 启用样本级在册运行时零验证、表数值未采集不得抄相邻代、PL-05 未实测，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_UFS_PHY_HOST_2026-12-25.md](docs/ELAINA_UFS_PHY_HOST_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜蓝牙 hci_qca/WCN、触控两结论（蓝牙线核对 655 条目版、触控线核对 657 条目版为基准，结论 54→56 份汇总增补；蓝牙 7850 hci_qca 先例/786x 推断与 brh 固件/IBS 与波特率坑/coex 与 LHDC 通道缺口，触控零售先例薄/Berlin 与 NT36xxx 两家/no-flash 原厂提取/先恢复后双击，本地口径修正：WCN7750 已定 786x 不采信 orn*10 已闭、NT38771+THP 已定双供选名只看 GPIO27，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_BLUETOOTH_HCI_QCA_WCN_2026-12-25.md](docs/ELAINA_BLUETOOTH_HCI_QCA_WCN_2026-12-25.md)、[ELAINA_TOUCH_2026-12-25.md](docs/ELAINA_TOUCH_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 modem IPA 数据面结论（她已核对 658 条目版为基准，结论 56→57 份汇总增补；8550 IPA v5.5/8650 fallback+QRD 细化此前口径仍非零售整链、8750 节点与零售查不到、MHI 外置错位与 QRTR≠WDS≠IPA 分层、GSI/守护进程/单卡单 APN 与 suspend 缺口，本地闭包在册供给≠可打包、config 未设、rmtfs 命中 0 不构成引入授权、X75 未证实、B 集已加密上云，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_MODEM_IPA_2026-12-25.md](docs/ELAINA_MODEM_IPA_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V34 轻量复核与伊蕾娜 GNSS/定位 LOC 结论（V34 只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3088/0、当时 661 条目双索引指针一致、docs 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致；GNSS 她已核对 660 条目版为基准，结论 57→58 份汇总增补，GNSS 在 modem 固件 AP 无驱动、QRTR LOC 链不依赖 IPA、零售实测查不到先例不得推断、XTRA/SUPL 竞态与 Start≠可用，本地 MM/libqmi 在 pin、通路未裁决六门未满足不提前立项、频段只作待核线索，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V34_2026-12-25.md](docs/audit/CONSISTENCY_V34_2026-12-25.md)、[ELAINA_GNSS_LOC_2026-12-25.md](docs/ELAINA_GNSS_LOC_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜相机 CAMSS 结论（她已核对 661 条目版为基准，结论 58→59 份汇总增补；8550 CAMSS Gen2 stable/8650 match+v3/TPG/8750 官方 v8 与 Y700 v2 两路线合入未确认、IFE/OPE/ICP 全 RFC、CAMX CHI 专有、onyx 推断 RDI Bayer+Soft ISP sensor 第一关，本地口径修正：IMX882/OV08F/OV20B40 双供以本地为准、LYT-600 未证实不得立项、三颗无主线驱动、RAW 后置可用相机排除，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CAMERA_CAMSS_2026-12-25.md](docs/ELAINA_CAMERA_CAMSS_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜指纹结论（回传未注明基准版，结论 59→60 份汇总增补；主线屏下光学可用先例查不到、QSEE 独占与无 TA ABI 阻塞，onyx 光学非超声厂商型号公开查不到、QTEE 签名 TA 全包采集模板匹配、qcomtee 不兼容 OP-TEE 不替代、社区参照不可用、独立子项目短期不可，本地口径修正：Goodix/jiiov 双 HAL 本机装配未知、不得称供应商完全未知也不得认定本机 Goodix、排除不立项不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_FINGERPRINT_2026-12-25.md](docs/ELAINA_FINGERPRINT_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 NFC 结论（她已核对 663 条目版为基准，结论 60→61 份汇总增补；料号前提与他机料号不可推 onyx、mainline 驱动家族在但 SN2xx/ST54 无 binding、读卡 NDEF/LLCP 为第一目标支付/eSE 不可达、签名固件私有，本地口径修正：双栈并存装配未知、ST21NFC 与 `qcom,sn-nci` 不匹配、qsn 选份未知、neard 有件不可用、后置 L0 OUT 不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_NFC_2026-12-25.md](docs/ELAINA_NFC_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜震动马达结论（她已核对 664 条目版为基准，结论 61→62 份汇总增补；仅 8750 PMIH0108 有 haptics binding 且驱动未合、8550 后零售震动实测查不到、onyx 0809 X 轴线性公开参数/IC 查不到、PMIH 模式与过压风险、FF 顺序推断，本地口径修正：AW8697/SIH6887 双供已登记装配与通路判别未知、NV 与升压编码未知、AW86927≠AW8697 不得混同、L2/后置不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_HAPTICS_2026-12-25.md](docs/ELAINA_HAPTICS_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V35 轻量复核与伊蕾娜视频 Iris 深查、传感器 SSC 两结论（V35 只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3144/0、当时 667 条目双索引指针一致、docs 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致；Iris/SSC 均已核对 667 条目版为基准，结论 62→64 份汇总增补，Iris 三代主线解四编二/零售签名固件门槛/通用文件≠TZ 接受/SM8735 查不到不预选，SSC sensor PD+libssc/proxy 链/proxy 四类 gyro 缺口/8550 实机先例/onyx 预期四类，本地 iris 无 SM8735 资源与 R-070 未满足、视频未立项，stock 传感器链在册、H-PD-2 BLOCKED、L2 可预备 L0 OUT 不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V35_2026-12-25.md](docs/audit/CONSISTENCY_V35_2026-12-25.md)、[ELAINA_VIDEO_IRIS_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_IRIS_DEEP_2026-12-25.md)、[ELAINA_SENSORS_SSC_2026-12-25.md](docs/ELAINA_SENSORS_SSC_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 PCIe 深查结论（她已核对 667 条目版为基准，结论 64→65 份汇总增补；8550/8650 双 RC、8750 单 pcie0、共用 binding 与 PHY 表逐 SoC、WCN7850 参考与 786x/7880 缺口、上电/PERST 板级不可抄、SAR/coex 无通道、suspend 冷恢复，本地口径修正：WCN7750+icnss2、PCIe disabled、ath12k 无条目、单 RC 推断不采信、L1 预备不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PCIE_DEEP_2026-12-25.md](docs/ELAINA_PCIE_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V36 轻量复核与伊蕾娜 VoLTE/IMS 结论（V36 只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3175/0、当时 671 条目双索引指针一致、docs 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致；VoLTE 她已核对 670 条目版为基准，结论 65→66 份汇总增补，两条路 imsd/81voltd、同代 VoLTE 实测查不到、imsd 链与自打包缺口、onyx 双卡规格与 mbn/EFS 本机绑定，本地语音/IMS/紧急呼叫排除不变、imsd 只登记远期候选、前置链全未证、eSIM 待核对，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V36_2026-12-25.md](docs/audit/CONSISTENCY_V36_2026-12-25.md)、[ELAINA_VOLTE_IMS_2026-12-25.md](docs/ELAINA_VOLTE_IMS_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 panel/DDIC 结论（她已核对 671 条目版为基准，结论 66→67 份汇总增补；无通用 panel 驱动 DDIC 逐屏识别、同代先例与零售 framebuffer、DSC slice/TE bug、LTPO 固定档现实、FOD/HBM 无通用 UAPI、onyx 规格转达与先固定刷新率推断，本地面板已闭合按 DSC 核实、选供 ABL cmdline 找不到不回退、DDIC/slice/TE/LTPO 未定版、L0/L1 分级与显示不作探针判据不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PANEL_DDIC_2026-12-25.md](docs/ELAINA_PANEL_DDIC_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 eSIM/UIM 结论（她已核对 671 条目版为基准，结论 67→68 份汇总增补；lpac SGP.22/QMI QRTR 与 lpa-gtk、MM 无 profile 管理 lpac 绕 MM、Multi SIM 非 DSDS/DSDA、同代 eUICC 实测查不到、onyx 双版本双 Nano 无 eSIM 与双实体卡验收推断，本地 pin 求值级、lpac 在 pin 未核、profile 写面未定版不接入、口径更新为转达已核查无 eSIM、基带分级不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_ESIM_UIM_2026-12-25.md](docs/ELAINA_ESIM_UIM_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V37 轻量复核与伊蕾娜时钟深查结论（V37 只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3211/0、当时 675 条目双索引指针一致、docs 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致；时钟她已核对 674 条目版为基准，结论 68→69 份汇总增补，三代 compatible 与 dispcc PLL 代际、corner 坑、splash parking、tuna 下游入口与提取推断、SM8735 数据查不到，本地 tuna 供应商在册但 PLL/corner 未采集、clk_ignore_unused 未定版不改 v4、L0 vendor 闭包不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V37_2026-12-25.md](docs/audit/CONSISTENCY_V37_2026-12-25.md)、[ELAINA_CLOCK_DEEP_2026-12-25.md](docs/ELAINA_CLOCK_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 SMMU 深查结论（她已核对 675 条目版为基准，结论 69→70 份汇总增补；三代 apps/Adreno 均 MMU-500 SMMUv2 写 SMMUv3 为错、compute-cb/LLCC 实例查不到、SID/LLCC 写错 fatal/reset 级后果、llcc 表逐 SoC 不可抄、Gunyah EL1 所有权与 skip-init 查不到、onyx 提取推断与 sm8735 数据查不到，本地草案同向未定版、compute-cb/SID/slice 未采集、suspend/视频分级不变、EL1 推断非实测，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SMMU_DEEP_2026-12-25.md](docs/ELAINA_SMMU_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 pinctrl 深查结论（她已核对 677 条目版为基准，结论 70→71 份汇总增补；三代表版本/pin 数与 LPASS 形态、功能表逐代变与位定义、egpio remote enable 与 remote-owned 提案未合入、reserved pin XPU 级后果、sleep state 写法、sm8735/tuna-tlmm driver/binding 与 s2idle pin 实测查不到，本地 vendor 供应商样本级在册但 pin 数/功能表/PDC/保留清单未采集、三代数值不套 SM8735、remote-owned 不得当已支持、suspend 默认禁用只登记不实施，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PINCTRL_DEEP_2026-12-25.md](docs/ELAINA_PINCTRL_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。
- 2026-12-25 伊蕾娜电源域/regulator 深查结论（她已核对 677 条目版为基准，结论 71→72 份汇总增补；rpmhpd 三代落地与分域差异、corner 三坑实证与 disable_acd 绕行、GDSC 标志语义、板级 rail RPMh VRM 与 SPMI 分工、onyx-v-oss pm7550/pmiv 线索与 8750 PMIC 不可类推、SM8735 corner/GDSC/SID/regulator 表查不到，本地 pmk8550 形态样本级在册但 domain/corner/GDSC/SID/APID/regulator 表未采集、三代分域不套 SM8735、disable_acd 未定版不实施、suspend/快充/H-PD-2 分级不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_POWERDOMAIN_DEEP_2026-12-25.md](docs/ELAINA_POWERDOMAIN_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜中断深查结论（她已核对 679 条目版为基准，结论 72→73 份汇总增补；GICv3/ITS/PDC/TLMM 三代框架与基址/ranges、PDC 版本与 ranges 缺口、MSI DeviceID/SID 与 swapped 坑、wake/PMIC latched/hibernation 系列、SM8735/tuna 数据与 Gunyah 归属查不到，本地 GIC/PDC/ranges/wakeirq 未采集、三代数值不套 SM8735、PCIe disabled 故 MSI 只登记、suspend/H-PD-2 分级不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_IRQ_DEEP_2026-12-25.md](docs/ELAINA_IRQ_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。


- 2026-12-25 伊蕾娜 DMA 深查结论（她已核对 680 条目版为基准，结论 73→74 份汇总增补；GPI 驱动 compatible/fallback/ee_offset 与 SE 节点形态、TZ QUPAC 定 SE 所有权 DT 不能改、FIFO 兜底与 GPI channel 分离、三代 QUPAC SE 表/owner API 与 sm8735/tuna 数据查不到、onyx-v-oss 目录线索，本地 SE4 GPI-only 与「SE 默认 FIFO」推断冲突不采信、FIFO 须逐 SE 核 bAllowFifo、eSE 占用未判明、L0/L1 分级不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DMA_DEEP_2026-12-25.md](docs/ELAINA_DMA_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 interconnect/NoC 深查结论（她已核对 681 条目版为基准，结论 74→75 份汇总增补；三代 RPMh NoC+BCM voter 共用与 dynamic node IDs、BCM tag/TCS sleep 语义、sync_state boot floor 与零投票坑、拓扑规模与 LLCC/EBI 路径、SM8735/tuna 拓扑全表查不到、onyx-v-oss 提取推断，本地 `qnoc-tuna`/`icc-rpmh` 样本级在 L0 闭包内但 ID/links/BCM/slice/consumer 未采集、三代数值不套 SM8735、suspend 默认禁用只登记、TAG_ALWAYS/v5 未核不得写进草案，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_INTERCONNECT_DEEP_2026-12-25.md](docs/ELAINA_INTERCONNECT_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 QUP I2C/SPI/UART 深查结论（她已核对 682 条目版为基准，结论 75→76 份汇总增补；QUPv3 wrapper/SE 驱动形态与 SE firmware 定协议、TZ QUPAC 定 SE 所有权 DT 不能改、FIFO/DMA 分界与 ICC/UART/偏置细节、转达 kera 非 tuna 更正与 kera SE/UART 数值、onyx SE 表/QUPAC/归属查不到，本地 tuna 命名登记优先 kera 关系未判别不改名不套写、仅 SE4/SE11 样本点、vendor 与主线 SPI 驱动不得混同、L0/L1 分级不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_QUP_DEEP_2026-12-25.md](docs/ELAINA_QUP_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 SCM/secure monitor 深查结论（她已核对 683 条目版为基准，结论 76→77 份汇总增补；SCM binding 三代齐、2026 generic PAS 分层与 assign_mem VMID 转移、secure IO allowlist、SM8735/tuna compatible 与 PAS ID/VMID 查不到、转达 sun 平台线索、DT 顺序与逐个探 PAS 推断，本地 vendor `qcom-scm` 在 L0 闭包内形态样本级在册但 SM8735 数据未采集、三代数值不套、vendor 与主线 PAS 不得混同、PAS 探测未授权、tuna/kera/sun 关系未判别不改登记、dload/指纹/H-PD-2/音频/基带分级不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SCM_DEEP_2026-12-25.md](docs/ELAINA_SCM_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 remoteproc 深查结论（她已核对 684 条目版为基准，结论 77→78 份汇总增补；PAS ID 通用表与 DTB co-firmware、三代差异面与 assign EINVAL、SMP2P 状态机与 late-attach、零售 ADSP 先例与 CDSP/MPSS 整链缺口、SM8735 数据查不到、ADSP→CDSP→MPSS 推断顺序，本地 vendor 加载链样本级在册但 PAS ID/carveout 等未采集、通用表不套写、UEFI 交接 ADSP 状态未知、基带六门/rmtfs/H-PD-2/音频/R-070 分级不变、推断只登记非实施授权，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_REMOTEPROC_DEEP_2026-12-25.md](docs/ELAINA_REMOTEPROC_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V38 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3317/0、当时 686 条目双索引指针一致、docs 428/428 入包且入 RESEARCH_INDEX 与 EVIDENCE 258/428 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V38_2026-12-25.md](docs/audit/CONSISTENCY_V38_2026-12-25.md)。


- 2026-12-25 伊蕾娜 RPMh/cpuidle/SMEM 三深查结论（她已核对 686 条目版为基准，结论 78→81 份汇总增补；tuna base + onyx overlay 更正、kera vendor 侧参考，RPMh RSC/TCS/cmd-db 与 kera 数值只登记，cpuidle/AOSS 框架与本地样本登记对照，SMEM/IPCC/SMP2P 机制与本地样本一致性，8735/tuna 数据查不到，suspend/L0 分级与所有权未定版不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_RPMH_DEEP_2026-12-25.md](docs/ELAINA_RPMH_DEEP_2026-12-25.md)、[ELAINA_CPUIDLE_AOSS_DEEP_2026-12-25.md](docs/ELAINA_CPUIDLE_AOSS_DEEP_2026-12-25.md)、[ELAINA_SMEM_DEEP_2026-12-25.md](docs/ELAINA_SMEM_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V39 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3343/0、当时 690 条目双索引指针一致、docs 432/432 入包且入 RESEARCH_INDEX 与 EVIDENCE 262/432 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V39_2026-12-25.md](docs/audit/CONSISTENCY_V39_2026-12-25.md)。

- 2026-12-25 伊蕾娜 RTC/TCSR 深查结论（她已核对 690 条目版为基准，结论 81→82 份汇总增补；8550/8650 PMK8550 RTC/alarm 形态与 8750 查不到、alarm 所有权分化、offset 三路、clkref 逐代翻转与 dload offset 差异、tuna PMIC 线索与 tuna/onyx RTC/TCSR 数据查不到，本地 pmk8550 形态样本级在册但 RTC 节点/SID/IRQ/offset 未登记可读性未知、alarm/offset 未定版、DXE 写面未排除、suspend/关机闹钟/download mode 分级不变、pm7550/pmiv 关系未判别，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_RTC_TCSR_DEEP_2026-12-25.md](docs/ELAINA_RTC_TCSR_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 SPMI/PMIC arbiter 深查结论（她已核对 690 条目版为基准，结论 82→83 份汇总增补；arbiter 版本与 APID/PPID 固件表映射、写非 APPS 外设整机崩与 IRQ owner ENODEV、EL1 零售先例与 SID 逐板不同不可照抄、onyx PMIC 线索与 SID/EE/版本/Gunyah assignment 查不到，本地 pmk8550 形态与子节点样本级在册但 SID/APID/EL1 未采集未验、数值不套写、DTS 分级未实施未试写、PMIC 关系未判别、EL1 推断非实测，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SPMI_DEEP_2026-12-25.md](docs/ELAINA_SPMI_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V40 轻量复核与伊蕾娜 watchdog/hwspinlock 深查结论（V40 只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3369/0、当时 693 条目双索引指针一致、docs 435/436 入包且入 RESEARCH_INDEX 与 EVIDENCE 265/436 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；watchdog 她已核对 692 条目版为基准，结论 83→84 份汇总增补，三代 Gunyah SMC-only 与 usable 节点 MMIO 风险、v7.2/UID/reserved 姿势、hwspinlock lock3/TCSR/bust/owner 风险、onyx 顺序推断与数据查不到，本地 QCOM_WDT 未设状态未知 reserved 未实施、vendor hwspinlock 在 L0 闭包内 TCSR 不套写、所有权未定版，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V40_2026-12-25.md](docs/audit/CONSISTENCY_V40_2026-12-25.md)、[ELAINA_WATCHDOG_HWSPINLOCK_DEEP_2026-12-25.md](docs/ELAINA_WATCHDOG_HWSPINLOCK_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 PMIC ADC/temp-alarm 深查结论（她已核对 693 条目版为基准，结论 84→85 份汇总增补；Gen3 ADC+ADC_TM 主线与 Gen4 v2 未合入、temp-alarm stage2 强制保留与 disabled 静默缺席、io-channels deferred probe 与 report-only 95/115、tuna PMIC 全表 SID/vadc 与 trip 95/115/145、compatible/SDAM 数/thermistor 表查不到，本地 vadc Gen3/temp-alarm 区/trip/名称面样本级同向但 SID 未采集不套写、装配未逐颗核、zone 对账未完成、revision 未登记、io-channels 未核清洗未实施、标定未做，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PMIC_ADC_TEMP_DEEP_2026-12-25.md](docs/ELAINA_PMIC_ADC_TEMP_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 PMIC PON/GPIO/SDAM 深查结论（她已核对 695 条目版为基准，结论 85→86 份汇总增补；reboot reason SDAM nvmem cell 现代路径与 PON spare 别双写、mode-* 写错探针失败与 PSCRR/CONFIG 同步、PMIC GPIO6 音量键与 egpio/reserved-ranges、SDAM 跨 OS 共享只读先行、tuna cell/onyx 落点查不到，本地 pon/pon-log 样本级在册但 cell 落点未登记数值不套写、权威写入者未定版、按键未逐键登记、所有权未定版未实施写入，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PON_GPIO_SDAM_DEEP_2026-12-25.md](docs/ELAINA_PON_GPIO_SDAM_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V41 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3405/0、当时 697 条目双索引指针一致、docs 439/439 入包且入 RESEARCH_INDEX 与 EVIDENCE 269/439 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V41_2026-12-25.md](docs/audit/CONSISTENCY_V41_2026-12-25.md)。

- 2026-12-25 伊蕾娜 LPG/LED/flash 与 PMIC MPP/WLED/charger 深查结论（均已核对 697 条目版为基准，结论 86→88 份汇总增补；LPG flash 在 PMXR2230 与 PMK8550 PWM 入口、pattern 自治与交接残留、电流三层取最小、零售滞后与板级数据查不到，本地 flash 节点同向 SID 不套写、LPG 入口两说并存、dtbo 电流已登记丢 overlay 禁止点亮；MPP 否定不预留与 AMUX Gen3、WLED 非目标、charger/battmgr 固件状态机与 property 漂移、onyx MCA 双路不用 battmgr 与 PM8010_M 修正，本地 SMB1500 未登记不套写、H-PD-2 BLOCKED、快充 OUT 不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_LPG_LED_FLASH_DEEP_2026-12-25.md](docs/ELAINA_LPG_LED_FLASH_DEEP_2026-12-25.md)、[ELAINA_MPP_WLED_CHARGER_DEEP_2026-12-25.md](docs/ELAINA_MPP_WLED_CHARGER_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V42 轻量复核与伊蕾娜 reserved-memory/carveout 深查结论（V42 只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3427/0、当时 700 条目双索引指针一致、打包时点 docs 442/442 入包与并发落盘后 RESEARCH 442/443、EVIDENCE 272/443 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；reserved-memory 她已核对 698 条目版为基准，结论 88→89 份汇总增补，UEFI/DT 两层叠加、Conventional+漏节点最危险、reusable+assign_mem 冲突、tuna 清单与 PIL 地址、缺项与 UEFI map 查不到，本地样本同向但运行时 FDT/内存图标记未验、splash dtbo 注入口径修正，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V42_2026-12-25.md](docs/audit/CONSISTENCY_V42_2026-12-25.md)、[ELAINA_RESERVED_MEMORY_DEEP_2026-12-25.md](docs/ELAINA_RESERVED_MEMORY_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 pinctrl sleep-state/wakeup 深查结论（她已核对 700 条目版为基准，结论 89→90 份汇总增补；mainline 单 default 为主、定义 sleep ≠ 切换须驱动调 pinctrl_pm_select_sleep_state()、TLMM PM ops/hog 不自动切为推断、wake 经 dedicated SPI+PDC 与 PDC 版本/egpio 状态、tuna TLMM/PDC 数值与 gpios-reserved 不可直译 ranges、vendor 双态与 NFC 无 wakeup-source，本地 suspend 默认禁用只登记不实施、tuna-pdc 形态在册版本/mode 不套写、TLMM 数值未逐项转录复核保留清单未明、NFC 样本一致但 ST21NFC 不匹配后置不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PINCTRL_SLEEP_WAKEUP_DEEP_2026-12-25.md](docs/ELAINA_PINCTRL_SLEEP_WAKEUP_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 CMA/ION/dmabuf heap 深查结论（她已核对 702 条目版为基准，结论 90→91 份汇总增补；mainline heap 极简与 ION 已移除、SMMU 后不需 CMA/secure heap 与 Widevine L1 无整链、mainline 无 gunyah driver 与 RM parcel/SCM assign 两路勿混、tuna system_cma 36 MiB 与八动态池全 reusable、reusable remote 整区 assign 硬锁改 no-map 或先 claim，本地动态池数值与样本表逐项一致样本≠本机、mainline heap 清单未定版 vendor 池不照搬、assign/claim 未定版未实施、H-PD-2 BLOCKED 不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CMA_ION_HEAP_DEEP_2026-12-25.md](docs/ELAINA_CMA_ION_HEAP_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V43 轻量复核与伊蕾娜 timer/clocksource、USB gadget/configfs 深查结论（V43 只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3463/0、当时 704 条目双索引指针一致、docs 446/446 入包与 RESEARCH 446/446、EVIDENCE 276/446 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；timer/gadget 均已核对 703 条目版为基准，结论 91→93 份汇总增补，timer tuna PPI 第 4 位 12 语义异常与 CNTFRQ/CNTVOFF/suspend 冻结查不到，本地样本逐项一致草案写 12 标注、未采集项不默认 0、suspend 默认禁用；gadget 分水岭 role/glue/VBUS 与 peripheral/HS 先行、configfs/MTP ffs、onyx HS 非 SS/DP 与门序，本地 L0 同向运行时零验证、实机 FDT HS 形态一致、H-PD-2 BLOCKED 不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V43_2026-12-25.md](docs/audit/CONSISTENCY_V43_2026-12-25.md)、[ELAINA_TIMER_CLOCKSOURCE_DEEP_2026-12-25.md](docs/ELAINA_TIMER_CLOCKSOURCE_DEEP_2026-12-25.md)、[ELAINA_USB_GADGET_CONFIGFS_DEEP_2026-12-25.md](docs/ELAINA_USB_GADGET_CONFIGFS_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 SDC/microSD 深查结论（她已核对 704 条目版为基准，结论 93→94 份汇总增补；onyx 双版本无 microSD、SDC2 disabled 非目标，三代 SDCC v5 驱动成熟与 caps/level/CD 坑，onyx 原文 sdhc2 全貌与 CMD gpio51 被占，本地 fstab 残留条目不作有槽证据、OPP 样本同向、SdccDxe 绑定未知、L0 UFS IN 不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SDC_MICROSD_DEEP_2026-12-25.md](docs/ELAINA_SDC_MICROSD_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V44 轻量复核与伊蕾娜 I3C 深查结论（V44 只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3495/0、当时 708 条目双索引指针一致、docs 450/450 入包与 RESEARCH 450/450、EVIDENCE 280/450 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；I3C 她随后确认 708 条目版为准，结论 94→95 份汇总增补，驱动 v8 未合入/SDR-only PIO、QUPAC 所有权、onyx AP 无 I3C 节点，本地 NT38771 SE4/SE11 样本同向、NFC 不匹配后置不变、H-PD-2 BLOCKED、I3C 非 bring-up 前置未立项，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V44_2026-12-25.md](docs/audit/CONSISTENCY_V44_2026-12-25.md)、[ELAINA_I3C_DEEP_2026-12-25.md](docs/ELAINA_I3C_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V45 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3511/0、当时 710 条目双索引指针一致、docs 452/452 入包与 RESEARCH 452/452、EVIDENCE 282/452 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V45_2026-12-25.md](docs/audit/CONSISTENCY_V45_2026-12-25.md)。

- 2026-12-25 伊蕾娜 ramoops/pstore、QRTR/QMI 深查结论（均以 710 条目版为基准，结论 95→97 份汇总增补；ramoops tuna 静态同址 2+2/mtdoops 别名、mainline 裸 ramoops、warm 存活冷不保与 UEFI 分类、推断改名 no-map A/B 门序，本地样本同址一致、pstore 双 guard 定版、内存图未验未实施；QRTR 核心成熟集成走 GLINK/SMD 非 MHI、retail 全链缺、pd 8735 查不到与 rmtfs EFS 不直写、modem 最后验收，本地 `CONFIG_QRTR` 未设、pd-mapper 不在 pin、`rmtfs` 命中 0、H-PD-2 BLOCKED、六门未满足，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_RAMOOPS_PSTORE_DEEP_2026-12-25.md](docs/ELAINA_RAMOOPS_PSTORE_DEEP_2026-12-25.md)、[ELAINA_QRTR_QMI_DEEP_2026-12-25.md](docs/ELAINA_QRTR_QMI_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 kdump/crash 深查结论（她交付前已确认 711 条目版为准，结论 97→98 份汇总增补；arm64 kexec/kdump 机制成熟 FILE 优先、墙在 ITS/LPI/SMMU adopt/子系统 DMA/Gunyah 所有权，retail 实测查不到与 8750 LPI 坏、EnableLPIs 正道，onyx 无 crashkernel 新增、256M,high 预算与 P0–P3/G0–G6 推断，本地零登记零实施、pstore 双 guard 先行、dload 未登记 download 禁用、MMU-500 v2 不默认 adopt、内存图未验、256M 不写 cmdline UKI v4 绑定不变、P1–P3 未立项，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_KDUMP_CRASH_DEEP_2026-12-25.md](docs/ELAINA_KDUMP_CRASH_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V46 轻量复核与伊蕾娜 earlycon/debug UART、GLINK/RPMsg 深查结论（V46 只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3543/0、当时 714 条目双索引指针一致、docs 456/456 入包与 RESEARCH 456/456、EVIDENCE 286/456 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；earlycon/GLINK 均以 713 条目版为基准，结论 98→100 份汇总增补，earlycon SE7 stdout/裸 earlycon/SPCR 无 GENI/交接四条件/QUPAC 前级/引出最大未知，本地未登记数值不套写、UKI v4 绑定不变、ttyGS0 不可用、不拆机；GLINK glink-edge 非 smd、pmic_glink 多路、intent 表达、retail 查不到、suspend 不唤醒，本地 MCA 互斥只读、H-PD-2 BLOCKED、pid/intents 未转录、六门不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V46_2026-12-25.md](docs/audit/CONSISTENCY_V46_2026-12-25.md)、[ELAINA_EARLYCON_UART_DEEP_2026-12-25.md](docs/ELAINA_EARLYCON_UART_DEEP_2026-12-25.md)、[ELAINA_GLINK_RPMSG_DEEP_2026-12-25.md](docs/ELAINA_GLINK_RPMSG_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 simpledrm/framebuffer 深查结论（她以 714 条目版为基准，结论 100→101 份汇总增补；ishtar ABL simple-fb/Pad 8 下游 simpledrm、8650/8735 查不到，mainline 无 cont-splash 与 msm reset 黑闪，Mu GOP stub sysfb、DT 节点盖 GOP，onyx splash FC 区继承 b800 禁抄，park/sweep/SMMU 坑与 sysfb 不写址 G0–G4 推断，本地 dtbo 同址登记但直写非 scanout、GOP 几何/交接未知、UKI v4 绑定不变、`clk_ignore_unused` 未定版、面板闭合 DSC、DDIC/供应商未定版、显示不作探针判据、G0–G4 未立项，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SIMPLEDRM_FRAMEBUFFER_DEEP_2026-12-25.md](docs/ELAINA_SIMPLEDRM_FRAMEBUFFER_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V47 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3575/0、当时 718 条目双索引指针一致、docs 460/460 入包与 RESEARCH 460/460、EVIDENCE 290/460 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 101 份、汇总 3052 行已入 718 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V47_2026-12-25.md](docs/audit/CONSISTENCY_V47_2026-12-25.md)。

- 2026-12-25 一致性 V48 轻量复核与伊蕾娜 ACPI/DT 双轨深查结论（V48 只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3581/0、当时 719 条目双索引指针一致、docs 461/461 入包与 RESEARCH 461/461、EVIDENCE 291/461 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；ACPI 她交付前最近明确核对 718 条目版、结论未明示基准版，结论 101→102 份汇总增补，DT 优先 ACPI 兜底墙在 DT 供给、Mu 不供给 mainline DT、SPCR 不识 GENI、必需八表+IORT、UKI .dtb 收口为推断，本地定版只发布 DT 不发布 ACPI、运行时 FDT fail-closed、探针禁 .dtb 段，转达路线与定版冲突不采信不实施、UKI v4 绑定不变、RSDP 未知须探针枚举，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V48_2026-12-25.md](docs/audit/CONSISTENCY_V48_2026-12-25.md)、[ELAINA_ACPI_DT_DEEP_2026-12-25.md](docs/ELAINA_ACPI_DT_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 EFI runtime 深查结论（结论未明示基准版、caveat 未独立复核 tuna 原文，结论 102→103 份汇总增补；原厂 RPMB/QTEE 与 Mu 自建 runtime 两套分开、Mu 易失/持久未证不依赖 BootOrder 等、ESP 文件权威，capsule 非目标不能更新 abl/xbl/tz，onyx Mu Inactive 无 SB，G0–G7 推断，本地 uefivarstore 只读永不写、整机零写未证、pstore 双 guard 入 UKI v4、ESP 分区仅设计、capsule 禁止未立项、F-4 永不选、UKI v4 绑定不变，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_EFI_RUNTIME_DEEP_2026-12-25.md](docs/ELAINA_EFI_RUNTIME_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 IOMMU/SMMU fault 深查结论（她以 719 条目版为基准，结论 103→104 份汇总增补；推断 onyx arm-smmu+MMU-500/v2 非 v3，context/global 无 SMR 打印与 secure TZ fatal 不可见，Adreno stall 关冷却防 GMU wedge，三代 CB 表与 tuna 数值查不到，优先级 SID 完整>global/secure>stall 为推断，本地草案/样本同向但形态推断非实测、CB/SID/slice 未采集不照抄、fault 日志未采集探针判读不变、不试写 SID/secure、GPU L0 OUT、stall 数值未采集不套写，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_IOMMU_FAULT_DEEP_2026-12-25.md](docs/ELAINA_IOMMU_FAULT_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 伊蕾娜 Secure Boot 深查结论（她以 721 条目版为基准、722 已分享待核对，结论 104→105 份汇总增补；Mu v4.2 No SB Builds 与 onyx 未验收，零售完整 PK/shim/MOK 查不到，UKI 单 PE 覆盖 dtb 与 SB 忽略外部 cmdline，纠偏 SB⇒lockdown 非主线、NixOS 显式，AVB/Mu SB/UKI 三层与 orange 不恢复 green 为推断，本地 Mu Inactive/FD 静态级、SiPolicy 探针期 A、不假设 SB、无 shim/MOK、ESP 文件权威、模块签名 (a) 与 SB PK/db 不混同、探针禁 .dtb 段、DT 唯一固件来源、转达内嵌 dtb 不采信不实施、cmdline 内嵌同向、UKI v4 绑定不变、lockdown 未设、LSM bpf-only、R-001 已解锁绝不为 green 重锁，均为转达未本地复核原文，三线并行），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SECUREBOOT_DEEP_2026-12-25.md](docs/ELAINA_SECUREBOOT_DEEP_2026-12-25.md)、[ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md)。

- 2026-12-25 一致性 V49 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3627/0、当时 724 条目双索引指针一致、docs 466/466 入包与 RESEARCH 466/466、EVIDENCE 296/466 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 724 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V49_2026-12-25.md](docs/audit/CONSISTENCY_V49_2026-12-25.md)。

- 2026-12-25 一致性 V50 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3633/0、当时 725 条目双索引指针一致、docs 467/467 入包与 RESEARCH 467/467、EVIDENCE 297/467 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 725 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V50_2026-12-25.md](docs/audit/CONSISTENCY_V50_2026-12-25.md)。

- 2026-12-25 一致性 V51 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3639/0、当时 726 条目双索引指针一致、docs 468/468 入包与 RESEARCH 468/468、EVIDENCE 298/468 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 726 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V51_2026-12-25.md](docs/audit/CONSISTENCY_V51_2026-12-25.md)。

- 2026-12-25 一致性 V52 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3645/0、当时 727 条目双索引指针一致、docs 469/469 入包与 RESEARCH 469/469、EVIDENCE 299/469 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 727 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V52_2026-12-25.md](docs/audit/CONSISTENCY_V52_2026-12-25.md)。

- 2026-12-25 一致性 V53 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3651/0、当时 728 条目双索引指针一致、docs 470/470 入包与 RESEARCH 470/470、EVIDENCE 300/470 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 728 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V53_2026-12-25.md](docs/audit/CONSISTENCY_V53_2026-12-25.md)。

- 2026-12-25 一致性 V54 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3657/0、当时 729 条目双索引指针一致、docs 471/471 入包与 RESEARCH 471/471、EVIDENCE 301/471 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 729 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V54_2026-12-25.md](docs/audit/CONSISTENCY_V54_2026-12-25.md)。

- 2026-12-25 一致性 V55 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3663/0、当时 730 条目双索引指针一致、docs 472/472 入包与 RESEARCH 472/472、EVIDENCE 302/472 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 730 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V55_2026-12-25.md](docs/audit/CONSISTENCY_V55_2026-12-25.md)。

- 2026-12-25 一致性 V56 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3669/0、当时 731 条目双索引指针一致、docs 473/473 入包与 RESEARCH 473/473、EVIDENCE 303/473 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 731 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V56_2026-12-25.md](docs/audit/CONSISTENCY_V56_2026-12-25.md)。

- 2026-12-25 一致性 V57 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3675/0、当时 732 条目双索引指针一致、docs 474/474 入包与 RESEARCH 474/474、EVIDENCE 304/474 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 732 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V57_2026-12-25.md](docs/audit/CONSISTENCY_V57_2026-12-25.md)。

- 2026-12-25 一致性 V58 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3681/0、当时 733 条目双索引指针一致、docs 475/475 入包与 RESEARCH 475/475、EVIDENCE 305/475 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 733 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V58_2026-12-25.md](docs/audit/CONSISTENCY_V58_2026-12-25.md)。

- 2026-12-25 一致性 V59 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3687/0、当时 734 条目双索引指针一致、docs 476/476 入包与 RESEARCH 476/476、EVIDENCE 306/476 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 734 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V59_2026-12-25.md](docs/audit/CONSISTENCY_V59_2026-12-25.md)。

- 2026-12-25 一致性 V60 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3693/0、当时 735 条目双索引指针一致、docs 477/477 入包与 RESEARCH 477/477、EVIDENCE 307/477 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 735 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V60_2026-12-25.md](docs/audit/CONSISTENCY_V60_2026-12-25.md)。

- 2026-12-25 一致性 V61 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3699/0、当时 736 条目双索引指针一致、docs 478/478 入包与 RESEARCH 478/478、EVIDENCE 308/478 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 736 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V61_2026-12-25.md](docs/audit/CONSISTENCY_V61_2026-12-25.md)。

- 2026-12-25 一致性 V62 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3705/0、当时 737 条目双索引指针一致、docs 479/479 入包与 RESEARCH 479/479、EVIDENCE 309/479 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 737 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V62_2026-12-25.md](docs/audit/CONSISTENCY_V62_2026-12-25.md)。

- 2026-12-25 一致性 V63 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3711/0、当时 738 条目双索引指针一致、docs 480/480 入包与 RESEARCH 480/480、EVIDENCE 310/480 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 738 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V63_2026-12-25.md](docs/audit/CONSISTENCY_V63_2026-12-25.md)。

- 2026-12-25 一致性 V64 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3717/0、当时 739 条目双索引指针一致、docs 481/481 入包与 RESEARCH 481/481、EVIDENCE 311/481 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 739 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V64_2026-12-25.md](docs/audit/CONSISTENCY_V64_2026-12-25.md)。

- 2026-12-25 一致性 V65 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3723/0、当时 740 条目双索引指针一致、docs 482/482 入包与 RESEARCH 482/482、EVIDENCE 312/482 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 740 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V65_2026-12-25.md](docs/audit/CONSISTENCY_V65_2026-12-25.md)。

- 2026-12-25 一致性 V66 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3729/0、当时 741 条目双索引指针一致、docs 483/483 入包与 RESEARCH 483/483、EVIDENCE 313/483 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 741 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V66_2026-12-25.md](docs/audit/CONSISTENCY_V66_2026-12-25.md)。

- 2026-12-25 一致性 V67 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3735/0、当时 742 条目双索引指针一致、docs 484/484 入包与 RESEARCH 484/484、EVIDENCE 314/484 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 742 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V67_2026-12-25.md](docs/audit/CONSISTENCY_V67_2026-12-25.md)。

- 2026-12-25 一致性 V68 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3741/0、当时 743 条目双索引指针一致、docs 485/485 入包与 RESEARCH 485/485、EVIDENCE 315/485 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 743 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V68_2026-12-25.md](docs/audit/CONSISTENCY_V68_2026-12-25.md)。

- 2026-12-25 一致性 V69 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3747/0、当时 744 条目双索引指针一致、docs 486/486 入包与 RESEARCH 486/486、EVIDENCE 316/486 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 744 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V69_2026-12-25.md](docs/audit/CONSISTENCY_V69_2026-12-25.md)。

- 2026-12-25 一致性 V70 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3753/0、当时 745 条目双索引指针一致、docs 487/487 入包与 RESEARCH 487/487、EVIDENCE 317/487 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 745 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V70_2026-12-25.md](docs/audit/CONSISTENCY_V70_2026-12-25.md)。

- 2026-12-25 一致性 V71 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3759/0、当时 746 条目双索引指针一致、docs 488/488 入包与 RESEARCH 488/488、EVIDENCE 318/488 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 746 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V71_2026-12-25.md](docs/audit/CONSISTENCY_V71_2026-12-25.md)。

- 2026-12-25 一致性 V72 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3765/0、当时 747 条目双索引指针一致、docs 489/489 入包与 RESEARCH 489/489、EVIDENCE 319/489 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 747 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V72_2026-12-25.md](docs/audit/CONSISTENCY_V72_2026-12-25.md)。

- 2026-12-25 一致性 V73 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3771/0、当时 748 条目双索引指针一致、docs 490/490 入包与 RESEARCH 490/490、EVIDENCE 320/490 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 748 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V73_2026-12-25.md](docs/audit/CONSISTENCY_V73_2026-12-25.md)。

- 2026-12-25 一致性 V74 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3777/0、当时 749 条目双索引指针一致、docs 491/491 入包与 RESEARCH 491/491、EVIDENCE 321/491 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 749 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V74_2026-12-25.md](docs/audit/CONSISTENCY_V74_2026-12-25.md)。

- 2026-12-25 一致性 V75 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3783/0、当时 750 条目双索引指针一致、docs 492/492 入包与 RESEARCH 492/492、EVIDENCE 322/492 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 750 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V75_2026-12-25.md](docs/audit/CONSISTENCY_V75_2026-12-25.md)。

- 2026-12-25 一致性 V76 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3789/0、当时 751 条目双索引指针一致、docs 493/493 入包与 RESEARCH 493/493、EVIDENCE 323/493 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 751 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V76_2026-12-25.md](docs/audit/CONSISTENCY_V76_2026-12-25.md)。

- 2026-12-25 一致性 V77 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3795/0、当时 752 条目双索引指针一致、docs 494/494 入包与 RESEARCH 494/494、EVIDENCE 324/494 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 752 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V77_2026-12-25.md](docs/audit/CONSISTENCY_V77_2026-12-25.md)。

- 2026-12-25 一致性 V78 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3801/0、当时 753 条目双索引指针一致、docs 495/495 入包与 RESEARCH 495/495、EVIDENCE 325/495 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 753 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V78_2026-12-25.md](docs/audit/CONSISTENCY_V78_2026-12-25.md)。

- 2026-12-25 一致性 V79 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3807/0、当时 754 条目双索引指针一致、docs 496/496 入包与 RESEARCH 496/496、EVIDENCE 326/496 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 754 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V79_2026-12-25.md](docs/audit/CONSISTENCY_V79_2026-12-25.md)。

- 2026-12-25 一致性 V80 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3813/0、当时 755 条目双索引指针一致、docs 497/497 入包与 RESEARCH 497/497、EVIDENCE 327/497 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 755 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V80_2026-12-25.md](docs/audit/CONSISTENCY_V80_2026-12-25.md)。

- 2026-12-25 一致性 V81 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3819/0、当时 756 条目双索引指针一致、docs 498/498 入包与 RESEARCH 498/498、EVIDENCE 328/498 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 756 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V81_2026-12-25.md](docs/audit/CONSISTENCY_V81_2026-12-25.md)。

- 2026-12-25 一致性 V82 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3825/0、当时 757 条目双索引指针一致、docs 499/499 入包与 RESEARCH 499/499、EVIDENCE 329/499 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 757 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V82_2026-12-25.md](docs/audit/CONSISTENCY_V82_2026-12-25.md)。

- 2026-12-25 一致性 V83 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3831/0、当时 758 条目双索引指针一致、docs 500/500 入包与 RESEARCH 500/500、EVIDENCE 330/500 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 758 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V83_2026-12-25.md](docs/audit/CONSISTENCY_V83_2026-12-25.md)。

- 2026-12-25 一致性 V84 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3837/0、当时 759 条目双索引指针一致、docs 501/501 入包与 RESEARCH 501/501、EVIDENCE 331/501 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 759 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V84_2026-12-25.md](docs/audit/CONSISTENCY_V84_2026-12-25.md)。

- 2026-12-25 一致性 V85 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3843/0、当时 760 条目双索引指针一致、docs 502/502 入包与 RESEARCH 502/502、EVIDENCE 332/502 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 760 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V85_2026-12-25.md](docs/audit/CONSISTENCY_V85_2026-12-25.md)。

- 2026-12-25 一致性 V86 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3849/0、当时 761 条目双索引指针一致、docs 503/503 入包与 RESEARCH 503/503、EVIDENCE 333/503 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 761 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V86_2026-12-25.md](docs/audit/CONSISTENCY_V86_2026-12-25.md)。

- 2026-12-25 一致性 V87 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3855/0、当时 762 条目双索引指针一致、docs 504/504 入包与 RESEARCH 504/504、EVIDENCE 334/504 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 762 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V87_2026-12-25.md](docs/audit/CONSISTENCY_V87_2026-12-25.md)。

- 2026-12-25 一致性 V88 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3861/0、当时 763 条目双索引指针一致、docs 505/505 入包与 RESEARCH 505/505、EVIDENCE 335/505 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 763 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V88_2026-12-25.md](docs/audit/CONSISTENCY_V88_2026-12-25.md)。

- 2026-12-25 一致性 V89 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3867/0、当时 764 条目双索引指针一致、docs 506/506 入包与 RESEARCH 506/506、EVIDENCE 336/506 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 764 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V89_2026-12-25.md](docs/audit/CONSISTENCY_V89_2026-12-25.md)。

- 2026-12-25 一致性 V90 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3873/0、当时 765 条目双索引指针一致、docs 507/507 入包与 RESEARCH 507/507、EVIDENCE 337/507 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 765 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V90_2026-12-25.md](docs/audit/CONSISTENCY_V90_2026-12-25.md)。

- 2026-12-25 一致性 V91 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3879/0、当时 766 条目双索引指针一致、docs 508/508 入包与 RESEARCH 508/508、EVIDENCE 338/508 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 766 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V91_2026-12-25.md](docs/audit/CONSISTENCY_V91_2026-12-25.md)。

- 2026-12-25 一致性 V92 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3885/0、当时 767 条目双索引指针一致、docs 509/509 入包与 RESEARCH 509/509、EVIDENCE 339/509 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 767 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V92_2026-12-25.md](docs/audit/CONSISTENCY_V92_2026-12-25.md)。

- 2026-12-25 一致性 V93 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3891/0、当时 768 条目双索引指针一致、docs 510/510 入包与 RESEARCH 510/510、EVIDENCE 340/510 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 768 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V93_2026-12-25.md](docs/audit/CONSISTENCY_V93_2026-12-25.md)。

- 2026-12-25 一致性 V94 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3897/0、当时 769 条目双索引指针一致、docs 511/511 入包与 RESEARCH 511/511、EVIDENCE 341/511 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 769 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V94_2026-12-25.md](docs/audit/CONSISTENCY_V94_2026-12-25.md)。

- 2026-12-25 一致性 V95 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3903/0、当时 770 条目双索引指针一致、docs 512/512 入包与 RESEARCH 512/512、EVIDENCE 342/512 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 770 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V95_2026-12-25.md](docs/audit/CONSISTENCY_V95_2026-12-25.md)。

- 2026-12-25 一致性 V96 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3909/0、当时 771 条目双索引指针一致、docs 513/513 入包与 RESEARCH 513/513、EVIDENCE 343/513 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 771 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V96_2026-12-25.md](docs/audit/CONSISTENCY_V96_2026-12-25.md)。

- 2026-12-25 一致性 V97 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3915/0、当时 772 条目双索引指针一致、docs 514/514 入包与 RESEARCH 514/514、EVIDENCE 344/514 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 772 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V97_2026-12-25.md](docs/audit/CONSISTENCY_V97_2026-12-25.md)。

- 2026-12-25 一致性 V98 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3921/0、当时 773 条目双索引指针一致、docs 515/515 入包与 RESEARCH 515/515、EVIDENCE 345/515 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 773 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V98_2026-12-25.md](docs/audit/CONSISTENCY_V98_2026-12-25.md)。

- 2026-12-25 一致性 V99 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3927/0、当时 774 条目双索引指针一致、docs 516/516 入包与 RESEARCH 516/516、EVIDENCE 346/516 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 774 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V99_2026-12-25.md](docs/audit/CONSISTENCY_V99_2026-12-25.md)。

- 2026-12-25 一致性 V100 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3933/0、当时 775 条目双索引指针一致、docs 517/517 入包与 RESEARCH 517/517、EVIDENCE 347/517 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 775 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V100_2026-12-25.md](docs/audit/CONSISTENCY_V100_2026-12-25.md)。

- 2026-12-25 一致性 V101 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3939/0、当时 776 条目双索引指针一致、docs 518/518 入包与 RESEARCH 518/518、EVIDENCE 348/518 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 776 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V101_2026-12-25.md](docs/audit/CONSISTENCY_V101_2026-12-25.md)。

- 2026-12-25 一致性 V102 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3945/0、当时 777 条目双索引指针一致、docs 519/519 入包与 RESEARCH 519/519、EVIDENCE 349/519 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 777 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V102_2026-12-25.md](docs/audit/CONSISTENCY_V102_2026-12-25.md)。

- 2026-12-25 一致性 V103 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3951/0、当时 778 条目双索引指针一致、docs 520/520 入包与 RESEARCH 520/520、EVIDENCE 350/520 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 778 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V103_2026-12-25.md](docs/audit/CONSISTENCY_V103_2026-12-25.md)。

- 2026-12-25 一致性 V104 轻量复核（只报不改全绿：证据哈希 60/0/1、回归 109/0/17、链接 3957/0、当时 779 条目双索引指针一致、docs 521/521 入包与 RESEARCH 521/521、EVIDENCE 351/521 双索引并集覆盖、重复存量 25 条未增、载荷复算与授权绑定一致、R-072 结构未关闭；伊蕾娜结论 105 份、汇总 3164 行已入 779 包，均为转达未本地复核原文），批量记账 append-only；三门/NO-GO 不变。依据 [CONSISTENCY_V104_2026-12-25.md](docs/audit/CONSISTENCY_V104_2026-12-25.md)。

- 2026-12-25 备份恢复演练（主机侧实测：B 集/异地 A 集加密件 VM 副本解密流校验，B 集 5/5、A 集 7/7 与登记一致，明文未落盘；Drive 未回读、真机恢复零演练、口令单副本、userdata 仍缺）+ FD/UKI 内存布局 dry-run（静态实读+样本依据：候选区间与 reserved 44+2 项无冲突性重叠、容量非约束、运行时落位未知、FD 无余量），批量记账 append-only；三门/NO-GO 不变。依据 [RESTORE_DRILL_2026-12-25.md](docs/recovery/RESTORE_DRILL_2026-12-25.md)、[MEMORY_LAYOUT_DRYRUN_2026-12-25.md](docs/boot-chain/MEMORY_LAYOUT_DRYRUN_2026-12-25.md)。

- 2026-12-25 Drive 回读校验补节（主机侧实测：异地 A 集/B 集两件 Drive 私有加密件实际回读流式哈希与 Drive 元数据 `sha256Checksum`、登记哈希三方一致，大小一致 2/2，`shared=false`、未入回收站，未落盘副本、未解密；关闭「Drive 未回读」残余，真机恢复零演练、口令单副本、userdata 仍缺、手机 B 集明文待删不变），批量记账 append-only；三门/NO-GO 不变。依据 [RESTORE_DRILL_2026-12-25.md](docs/recovery/RESTORE_DRILL_2026-12-25.md) §4。

- 2026-12-25 探针第一段主机接入包（文档预备未执行：主机要求、官方 platform-tools 哈希核对、驱动/udev、Tailscale+SSH 只认密钥陪跑、载荷传输现场复核、预检与执行包 §2 同口径、判读回退摘要；不新增授权），批量记账 append-only；三门/NO-GO 不变。依据 [PROBE_STAGE1_HOST_SETUP_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_HOST_SETUP_2026-12-25.md)。

- 2026-12-25 18 点晚间小结（卡点只剩真机：探针第一段已授权待电脑执行、第二段 UKI v4 未授权；DSH 独立审查后本地线转向实质项，恢复演练+Drive 回读通过、内存布局 dry-run 无冲突、主机接入包就绪；研究包当时 783 条目、回归 109/0/17，伊蕾娜三线结论未回；待用户事项与待拍板 13 项在册），批量记账 append-only；三门/NO-GO 不变。依据 [SUMMARY_1800_2026-12-25.md](docs/SUMMARY_1800_2026-12-25.md)。

- 2026-12-25 主机接入包 DSH 审查补节（手机 DSH 只读审查适用项 append §7：借机确认、Tailscale 临时授权 ACL 与事后清理、本地中止权断链自动停、命令白名单禁 flash 先 dry-run、getvar 只读基线、USB 直连非 hub、证据链留存；Knox/FRP 不采，不新增授权），批量记账 append-only；三门/NO-GO 不变。依据 [PROBE_STAGE1_HOST_SETUP_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_HOST_SETUP_2026-12-25.md) §7。

- 2026-12-25 伊蕾娜 RAS/SError 深查（转达未本地复核原文，结论 105→106 份、汇总 3195 行；推断同步 SEA 主敌 EL1 不可恢复、kernel-first 不造空表、SM8735 record/FHI 查不到、QEMU soft 验收不真机注入；本地 pstore 双 guard 已定版、探针判读不变、watchdog reserved 未实施），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_RAS_SERROR_DEEP_2026-12-25.md](docs/ELAINA_RAS_SERROR_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜 TPM/measured boot 深查（转达未本地复核原文，结论 106→107 份；推断无可用 TPM 不 PCR sealing、QTEE TA 前置 dTPM/fTPM、tpm_qcom v6 未合、AVB≠PCR、替代 LUKS 口令；本地 SiPolicy 探针期 A、签名 (a) 与 SB/TPM 不混、ESP 文件权威、LUKS 未立项）+ 探针第二段 USB 介质预备清单（文档预备未制备未执行，授权绑 v4 哈希+`panic=` 秒数），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_TPM_MEASURED_BOOT_DEEP_2026-12-25.md](docs/ELAINA_TPM_MEASURED_BOOT_DEEP_2026-12-25.md)、[PROBE_STAGE2_USB_PREP_2026-12-25.md](docs/boot-chain/PROBE_STAGE2_USB_PREP_2026-12-25.md)。

- 2026-12-25 伊蕾娜 initramfs/UKI 构建深查（转达未本地复核原文，结论 107→108 份；NixOS 26.11 只 systemd-initrd、推断裁剪+zstd+真 UKI 自研重打包、onyx 闭环先例查不到、includeDefault=false 最小；本地 UKI v4 无 `.dtb` 段 DT 唯一固件来源、转达单 dtb 冲突不采、L0 89 件闭包不变）+ 固件加载深查（转达未本地复核原文，结论 108→109 份、汇总 3265 行；loader 不验签 PAS 验、fallback 须关、GPU 三件套、零分发 Tier1、sm8735/A825 查不到；本地 R-070 未满足、固件零分发），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_INITRAMFS_UKI_DEEP_2026-12-25.md](docs/ELAINA_INITRAMFS_UKI_DEEP_2026-12-25.md)、[ELAINA_FIRMWARE_LOADING_DEEP_2026-12-25.md](docs/ELAINA_FIRMWARE_LOADING_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜根文件系统深查（转达未本地复核原文，结论 109→110 份、汇总 3297 行；推断落点整块 userdata/切尾部新 GPT/外置不借 super、首阶段 ext4 f2fs 第二阶段、不复用 HyperOS 加密、dm-verity 只读完整性、SM8735 UFS/LUN 查不到；本地 super 尾部 3.5 GiB 禁用、分区仅设计 PL-01..09 无一满足、userdata 核心集未采），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_ROOTFS_DEEP_2026-12-25.md](docs/ELAINA_ROOTFS_DEEP_2026-12-25.md)。

- 2026-12-25 探针证据归档合成演练（主机侧合成自测 23/23 PASS，未碰设备；当日七类子目录+manifest 哈希复验、判读字段与执行包 §4 同口径、弱/失败证据 retention=keep 删除门 fail-closed；与 probe-evidence-pack.py 分工，不证明 UEFI 执行），批量记账 append-only；三门/NO-GO 不变。依据 [PROBE_EVIDENCE_ARCHIVE_2026-12-25.md](docs/boot-chain/PROBE_EVIDENCE_ARCHIVE_2026-12-25.md)。

- 2026-12-25 伊蕾娜图形用户态深查（转达未本地复核原文，结论 110→111 份、汇总 3326 行；Mesa 26.3.3 无 A825 推断首正式 27.0 约 2027-02、NixOS stock 无 A825、推断 phoc 首选、LTPS 不按 LTPO、DDIC/DSC/TE 查不到；本地 overlay 草案未接线 M0 未定、面板已闭合不采天马说、触控 NT38771 已定、GPU L0 OUT），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_GRAPHICS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GRAPHICS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜音频用户态深查（转达未本地复核原文，结论 111→112 份、汇总 3353 行；PipeWire+UCM 三件套一致、不消费 ACDB、蓝牙非 A2DP 阻塞、LE Audio 实验、验收 G0→G7；本地 WCD9378 拓扑已定版、H-PD-2 BLOCKED 音频 L2 OUT、WCN7750 已定），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_AUDIO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_AUDIO_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜网络用户态深查（转达未本地复核原文，结论 112→113 份；推断用户态非瓶颈墙在芯片/board/QRTR/IPA/EFS/IMS、NM+wpa 生态、MM MSSS 单活跃非 DSDS、芯片转达侧查不到；本地 WCN7750 已定 786x 不采、基带六门语音排除、B 集已备份）+ 输入用户态深查（转达未本地复核原文，结论 113→114 份、汇总 3386 行；libinput 掌拒靠固件、推断 Phosh 基线中文 Plasma、480 采样≠报点；本地 NT38771 已定、触控 L0 OUT/L1 预备），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_NETWORK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NETWORK_USERSPACE_DEEP_2026-12-25.md)、[ELAINA_INPUT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_INPUT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜相机用户态深查（转达未本地复核原文，结论 114→115 份、汇总 3409 行；libcamera simple+Soft ISP 可用 camss 专用未合入、Soft AE/AWB 有 AF 缺无 tuning 偏绿、三摄驱动/tuning 查不到、推断首期单摄 720/1080；本地 IMX882/OV08F/OV20B40 双供、闭包 67 件、RAW 后置可用相机排除），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CAMERA_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CAMERA_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜传感器用户态深查（转达未本地复核原文，结论 115→116 份；SSC→libssc→proxy 3.9 四类陀螺无 D-Bus、GeoClue 2.8、芯片/registry 查不到；本地 H-PD-2 BLOCKED 传感器 L2）+ 电源用户态深查（转达未本地复核原文，结论 116→117 份；UPower 可用 ppd ARM placeholder、推断 schedutil+EAS 封顶、停充阈值查不到；本地 battery-guard 未武装快充 OUT）+ 视频用户态深查（转达未本地复核原文，结论 117→118 份、汇总 3442 行；venus/iris stateful GStreamer 先验、AV1 只解、VPU/PAS 查不到；本地 iris 未立项），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SENSORS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SENSORS_USERSPACE_DEEP_2026-12-25.md)、[ELAINA_POWER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_POWER_USERSPACE_DEEP_2026-12-25.md)、[ELAINA_VIDEO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜生物识别用户态深查（转达未本地复核原文，结论 118→119 份、汇总 3461 行；libfprint/fprintd/PAM 成熟 NixOS 一等、无屏下光学支持屏下无成功先例、模板不出 TEE、howdy 不适用；本地 Goodix FOD+jiiov 双 HAL、指纹排除不立项），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_BIOMETRICS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BIOMETRICS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜固件更新用户态深查（转达未本地复核原文，结论 119→120 份、汇总 3482 行；推断双 OS 单权威 HyperOS 唯一管 vendor 固件 fwupd 只盘点、fwupd 不创造可更新性需 ESRT/capsule/LVFS、Mu v4.2 无 SB、capsule/ESRT 查不到；本地 ESP 文件权威、capsule 非目标 F-4 永不选、SiPolicy 探针期 A），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_FWUPD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FWUPD_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜蓝牙用户态深查（转达未本地复核原文，结论 120→121 份、汇总 3502 行；BlueZ/PipeWire 成熟墙在 hci/固件/BD/IBS/coex、LE Audio experimental 首期 A2DP/HFP、宣称版本不一致不反推芯片；本地 WCN7750 已定、orn*10 供给已闭、btqca load_uA=0 TODO），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_BLUETOOTH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BLUETOOTH_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜存储用户态深查（转达未本地复核原文，结论 121→122 份、汇总 3519 行；周 fstrim 不同步 discard、ext4 基线 btrfs 实验 f2fs 对照、udisks 不决策 automount 内部 UFS 需防线、料号/discard 粒度查不到；本地 ext4 首阶段、分区仅设计 PL-01..09 无一满足、super 尾部约 3.5 GiB 禁用），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_STORAGE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_STORAGE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜时间同步用户态深查（转达未本地复核原文，结论 122→123 份、汇总 3535 行；chrony 优于 timesyncd 离线回退须补、RTC 存 UTC 时区各存、首启时间下限证书先爆、offset/alarm 查不到；本地 RTC 可读性未知、offset 未定版），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_TIME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TIME_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜备份用户态深查（转达未本地复核原文，结论 123→124 份、汇总 3551 行；世代/快照/OTA 三层互不替代、云 restic/borg 1.4 SSH、不备 store 备 flake/persist/ESP、密钥丢失作废 escrow 分离；本地 ★A/B 集已加密上云回读、userdata 核心集未采、口令 VM 单副本），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_BACKUP_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BACKUP_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜日志用户态深查（转达未本地复核原文，结论 124→125 份、汇总 3568 行；用户态成熟墙在保留/reset/内存图、journald persistent 双上限转发关脱敏、动态 ramoops 合入查不到、禁写 HyperOS 先取证；本地 pstore 双 guard 定版、ramoops 同址样本、探针证据归档演练），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_LOG_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LOG_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜安全用户态深查（转达未本地复核原文，结论 125→126 份、汇总 3584 行；AppArmor/Landlock 优先 SELinux 远期、NixOS MAC 非开箱、沙箱默认关覆盖低、补不了启动/LUKS/root；本地 LSM bpf-only 定版、SiPolicy 探针期 A、签名 (a) 保留表），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SECURITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SECURITY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜应用生态用户态深查（转达未本地复核原文，结论 126→127 份、汇总 3601 行；应用非主阻塞离线优先、nixpkgs/Flatpak/Waydroid 分工、aarch64 非障碍、中文高风险 Waydroid 内核查不到、推送非 Android 等价；本地用户态非瓶颈、中文输入风险登记），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_APPS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_APPS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜通知用户态深查（转达未本地复核原文，结论 127→128 份、汇总 3618 行；成熟拼图门槛硬件/suspend、suspend 推送不可达、勿扰三套默认放行、PMIC/马达/AOD 查不到；本地 suspend 默认禁用、震动 AW8697/SIH6887 双供、flash 电流 dtbo 登记），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_NOTIFICATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NOTIFICATION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜远程访问用户态深查（转达未本地复核原文，结论 128→129 份；console→USB→受限 LAN→WG/Tailscale 二选一不开放公网、CGNAT 入站不可达、无 TPM/SB 时 LUKS 为根私钥不进 store/ESP；本地 SSH 只走 tailnet、suspend 禁用、LUKS 未立项），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_REMOTE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_REMOTE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜无障碍用户态深查（转达未本地复核原文，结论 129→130 份、汇总 3652 行；AT-SPI2/Orca 成熟缺 TalkBack 式手势层、中文语音 sherpa-onnx+Fcitx5；本地 phoc/Phosh 登记、触控 L1 预备、无障碍未立项），批量记账 append-only；三门/NO-GO 不变。依据 [ELAINA_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜剪贴板共享用户态深查（转达未本地复核原文，结论 130→131 份、汇总 3670 行；与 SM8735 解耦、历史需 data-control、无 Share portal/Sheet、局域网 SFTP/SSHFS、HyperOS FBE 不可直挂；本地 FBE 不复用、独立交换区未立项），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CLIPBOARD_SHARE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CLIPBOARD_SHARE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜国际化用户态深查（转达未本地复核原文，结论 131→132 份、汇总 3687 行；Noto CJK SC+emoji 基线 MiSans 不进镜像、Fcitx5/IBus 成熟竖屏 OSK 中文短板、locale zh_CN+英文回退、initramfs/TTY 中文不可行；本地中文输入高风险、RTC 约定未知），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_I18N_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_I18N_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜容器用户态深查（转达未本地复核原文，结论 132→133 份、汇总 3706 行；Podman/nspawn/Waydroid 分工、瓶颈内核 USER_NS/cgroups/binder、隔离补不了 ESP/无 SB、Waydroid 硬依赖 Wayland 后段；本地 6.6.77 GKI、USER_NS/PID_NS 黑名单不补、Waydroid 未立项），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CONTAINER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CONTAINER_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜游戏用户态深查（转达未本地复核原文，结论 133→134 份、汇总 3724 行；四道门 MSM/A825 固件/Turnip/Steam 4K 页、Proton 需 FEX、模拟器三档、反作弊逐游戏 opt-in 内核级无解；本地 Mesa M0 未定、GPU L0 OUT），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_GAMING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GAMING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜办公用户态深查（转达未本地复核原文，结论 134→135 份、汇总 3742 行；LibreOffice/ONLYOFFICE aarch64 可用、摩擦竖屏中文 OSK CJK WiFi 相机、打印 driverless IPP/eSCL、默认 LibreOffice+Noto+Fcitx5；本地中文高风险、办公未立项），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_OFFICE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_OFFICE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜开发用户态深查（转达未本地复核原文，结论 135→136 份、汇总 3759 行；aarch64 非障碍、Remote-SSH/终端+外接键盘、缓存为主远程 builder 为辅、OSK terminal layout 关键；本地 builder 待拍板、开发未立项），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DEV_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DEV_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜媒体用户态深查（转达未本地复核原文，结论 136→137 份、汇总 3777 行；软件栈齐墙在 A825 MSM 与视频 IP、Firefox 成本最低、V4L2 stateful/VA 靠桥/FFmpeg 无 AV1、Widevine L3 封顶；本地 Mesa M0 未定、iris 未立项、L1 不支持），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_MEDIA_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MEDIA_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜导航用户态深查（转达未本地复核原文，结论 137→138 份、汇总 3794 行；GeoClue 假 NMEA 先行解耦 modem、Pure Maps+OSM Scout 离线栈、短板中国数据路况中文 TTS、BeaconDB 实验 MLS 停服；本地 GNSS 六门未满足），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_NAVIGATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NAVIGATION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜通信用户态深查（转达未本地复核原文，结论 138→139 份、汇总 3812 行；墙在推送保活/中文输入/通话路由、IM 开放协议基线、邮件 Geary+Thunderbird、VoIP 先行 VoLTE 后置；本地语音/IMS 排除、六门未满足），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_COMMS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_COMMS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜健康与穿戴用户态深查（转达未本地复核原文，结论 139→140 份、汇总 3829 行；数据层可先行、BLE 依赖控制器与 suspend、Gadgetbridge Android-only、Amazfish 窄路、SSC 无步数；本地传感器 L2 可预备、proxy 四类、H-PD-2 BLOCKED），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_HEALTH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HEALTH_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜支付与金融用户态深查（转达未本地复核原文，结论 140→141 份、汇总 3845 行；瓶颈授权与信任链、Waydroid 未认证银行不可用、NFC 只读卡、金融留 HyperOS；本地 NFC 后置、指纹排除），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PAYMENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PAYMENT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜阅读与教育用户态深查（转达未本地复核原文，结论 141→142 份、汇总 3861 行；应用不缺缺移动形态、Foliate/KOReader/Anki 基线候选、DRM 无原生路径；本地触控 L0 OUT/L1 预备、中文输入高风险），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_READING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_READING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜创作用户态深查（转达未本地复核原文，结论 142→143 份、汇总 3878 行；图像绘画先行、视频/DAW 排后、Blender 无 Adreno Cycles、REAPER aarch64、压感不押注；本地 GPU L0 OUT、Mesa M0 未定、H-PD-2 BLOCKED），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CREATIVE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CREATIVE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜生活服务与出行用户态深查（转达未本地复核原文，结论 143→144 份、汇总 3894 行；查询可达闭环靠容器、微信 Linux ARM 扫码受限、支付宝无原生、闭环留 HyperOS；本地 Waydroid 未立项、NFC 只读卡），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_LIFESTYLE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LIFESTYLE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 技术交接文档落盘（553 行，`a678ed3b…6c9a`；六部分整理既有资料、未知标 UNKNOWN、不含探针执行步骤），记账 append-only；三门/NO-GO 不变。依据 [HANDOVER_ONYX_LINUX_2026-12-25.md](docs/HANDOVER_ONYX_LINUX_2026-12-25.md)。

- 2026-12-25 伊蕾娜 AI 助手用户态深查（转达未本地复核原文，结论 144→145 份、汇总 3911 行；llama.cpp Qwen3-4B/sherpa-onnx/Piper 本地栈、NPU 查不到、息屏常听无路径；本地 NPU 未立项、H-PD-2 BLOCKED），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_AIASSISTANT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_AIASSISTANT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜日历任务与联系人用户态深查（转达未本地复核原文，结论 145→146 份、汇总 3927 行；Nextcloud 中枢、闹钟坎 RTC/suspend、拼音/农历/关机闹钟不承诺；本地 RTC 未知、alarm 未验），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PIM_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PIM_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜摄影与相册用户态深查（转达未本地复核原文，结论 146→147 份、汇总 3943 行；相册+云中枢先行、拍照等 CAMSS、libcamera Soft ISP、Immich/Ente/Syncthing 三候选；本地相机后置、可用相机排除），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PHOTO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PHOTO_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜笔记与文档用户态深查（转达未本地复核原文，结论 147→148 份、汇总 3959 行；Markdown 文件夹迁移、云端真相源、Papers/Okular、Joplin 不支持坚果云、小米云无 API；本地 FBE 不可直挂、userdata 未采），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_NOTES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NOTES_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜文件管理用户态深查（转达未本地复核原文，结论 148→149 份、汇总 3977 行；Nautilus/Portfolio 或 Dolphin/Index、userdata 不直挂、NCM+SSH 先行 LocalSend/Syncthing 次之 MTP 后置；本地 FBE 不可直挂、userdata 未采），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_FILES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FILES_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜视频播放用户态深查（转达未本地复核原文，结论 149→150 份、汇总 3993 行；Clapper/Showtime+GStreamer V4L2、Widevine L3 上限、坎 iris/A825；本地 iris 未立项、Mesa M0 未定），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_VIDEO_PLAYBACK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_PLAYBACK_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜浏览器用户态深查（转达未本地复核原文，结论 150→151 份、汇总 4008 行；Firefox 扩展隐私+Chromium PWA 硬解双策略；本地 Mesa M0 未定、iris 未立项），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_BROWSER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BROWSER_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜音乐与音频用户态深查（转达未本地复核原文，结论 151→152 份、汇总 4024 行；用户态齐备播客 gpodder、门槛声卡/蓝牙/suspend 息屏续播、通话录音不承诺；本地音频 L2 OUT、H-PD-2 BLOCKED），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_MUSIC_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MUSIC_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜主屏启动器用户态深查（转达未本地复核原文，结论 152→153 份、汇总 4040 行；Phosh 概览求稳、Plasma Folio 求习惯、缺边缘返回、坎显示/触摸；本地触控 L0 OUT/L1 预备、shell 未定版），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_LAUNCHER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LAUNCHER_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜系统设置与个性化用户态深查（转达未本地复核原文，结论 153→154 份、汇总 4056 行；选壳即选设置栈、PIN+PAM+faillock、AOD/指纹不承诺；本地 shell 未定版、指纹排除），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SETTINGS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SETTINGS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜应用商店与软件更新用户态深查（转达未本地复核原文，结论 154→155 份、汇总 4071 行；Nix 管系统商店只管 Flatpak、OTA 独占固件 fwupd 只读盘点；本地 builder 未定、R-070 未满足），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_APPSTORE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_APPSTORE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜输入法与键盘用户态深查（转达未本地复核原文，结论 155→156 份、汇总 4087 行；选 shell 即选框架无成熟中文+OSK、Rime 同步现成语音可落地手写不现成；本地 shell 未定版、触控 L0 OUT/L1 预备），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_IME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_IME_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜密码与密钥管理用户态深查（转达未本地复核原文，结论 156→157 份、汇总 4103 行；无 autofill/passkey TEE 不可导出、KeePassXC/Bitwarden 扩展基线、长期密钥不提前上机；本地指纹排除），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PASSWORD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PASSWORD_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜电话与短信用户态深查（转达未本地复核原文，结论 157→158 份、汇总 4119 行；UI 收敛 ModemManager、门槛 MPSS/AudioReach 语音与来电唤醒、双卡/紧急不承诺；本地基带只读枚举前置语音/IMS 排除），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_TELEPHONY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TELEPHONY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜智能家居与物联网用户态深查（转达未本地复核原文，结论 158→159 份、汇总 4135 行；HA 客户端+Matter controller 服务器外置、Thread 按 dongle 规划、蓝牙等 bring-up；本地蓝牙 L2 预备 load_uA TODO），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SMARTHOME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SMARTHOME_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜天气、时钟与小组件用户态深查（转达未本地复核原文，结论 159→160 份、汇总 4151 行；手动城市天气/世界时钟现成、闹钟卡 RTC/suspend、AOD 未成熟关键闹钟归 HyperOS；本地 suspend 默认禁用），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_WEATHER_CLOCK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WEATHER_CLOCK_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜终端与 Shell 用户态深查（转达未本地复核原文，结论 160→161 份、汇总 4167 行；最易迁移层 Phosh+Stevia 证据闭合、ProxyJump+mosh+tmux 基线；本地 shell 未定版），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_TERMINAL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TERMINAL_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜扫码与二维码用户态深查（转达未本地复核原文，结论 161→162 份、汇总 4185 行；不阻塞 UEFI、生成与图片解码先行，相机扫码卡相机栈、NFC 卡控制器，支付归 HyperOS；本地可用相机排除、ST21NFC 不匹配），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_QR_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_QR_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜运动与健身记录用户态深查（转达未本地复核原文，结论 162→163 份、汇总 4202 行；不阻塞 UEFI、自动步数断 SSC、GPS 瓶颈 modem 功耗保活、BLE 心率可拼无 Health Connect 等价；本地传感器 L2 预备等 H-PD-2），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_FITNESS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FITNESS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜计算器与小工具用户态深查（转达未本地复核原文，结论 163→164 份、汇总 4219 行；不阻塞 UEFI 分层、录音卡麦克风手电筒卡 flash 指南针卡 SSC、转写通话录音归 HyperOS；本地音频 L2 OUT），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_UTILITIES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_UTILITIES_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜桌面模式与外接显示用户态深查（转达未本地复核原文，结论 164→165 份、汇总 4236 行；不阻塞 UEFI、瓶颈 USB2.0/无 DP 原生外屏不成立、内屏横屏+蓝牙键鼠+无线镜像绕行；本地显示触控 L1 预备），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DESKTOP_MODE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DESKTOP_MODE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜语音备忘录音用户态深查（转达未本地复核原文，结论 165→166 份、汇总 4252 行；不阻塞 UEFI、录音卡采集链中文转写可拼、蜂窝通话录音结构缺口 VoIP 先行 HyperOS 承担；本地音频 L2 OUT），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_VOICE_MEMO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VOICE_MEMO_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜壁纸与锁屏个性化用户态深查（转达未本地复核原文，结论 166→167 份、汇总 4268 行；不阻塞 UEFI、静态现成动态卡硬解、AOD 结构性缺失 HyperOS 承担；本地显示触控 L1 预备），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_WALLPAPER_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WALLPAPER_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜游戏模式与性能调度用户态深查（转达未本地复核原文，结论 167→168 份、汇总 4284 行；不阻塞 UEFI、无一体化靠拼装卡 OPP/EM/thermal 数据、HyperOS 重度游戏闭环；本地 GPU L0 OUT），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_GAMING_MODE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GAMING_MODE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜多用户与访客模式用户态深查（转达未本地复核原文，结论 168→169 份、汇总 4300 行；不阻塞 UEFI、仅登出换用户、访客儿童拼装弱于 HyperOS 双系统扩绕过面；本地 NixOS minimal 单用户口径），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_MULTIUSER_GUEST_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MULTIUSER_GUEST_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜截图与录屏用户态深查（转达未本地复核原文，结论 169→170 份、汇总 4317 行；不阻塞 UEFI、用户态成熟门槛 GPU/编码器/音频/P2P、无长截图软编兜底硬编卡 iris 权限弱于 Android；本地 GPU L0 OUT），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SCREENSHOT_RECORD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SCREENSHOT_RECORD_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜分屏与多窗口用户态深查（转达未本地复核原文，结论 170→171 份、汇总 4334 行；不阻塞 UEFI、合成器策略无一键分屏、KWin 最接近 HyperOS 成熟分屏梯度推进；本地显示触控 L1 预备），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SPLITSCREEN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SPLITSCREEN_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜查找设备与防丢失用户态深查（转达未本地复核原文，结论 171→172 份、汇总 4350 行；不阻塞 UEFI、拼图缺 daemon 通路、无激活锁无系统级唤醒 HyperOS 查找激活锁；本地基带只读枚举前置），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_FINDMY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FINDMY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜快捷方式与自动化用户态深查（转达未本地复核原文，结论 172→173 份、汇总 4367 行；无统一 Shortcuts 引擎靠拼装、Phosh 锁屏最强 Folio 最接近 Android、HyperOS 成熟模式 NixOS 梯度自建；本地 HA 客户端口径），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SHORTCUTS_AUTOMATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SHORTCUTS_AUTOMATION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜应用双开与工作资料用户态深查（转达未本地复核原文，结论 173→174 份、汇总 4383 行；无一键双开、浏览器可真双开 GTK 单实例无解、隔离拼装 HyperOS 双账号；本地 NixOS minimal 单用户口径），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DUAL_APPS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DUAL_APPS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜显示色彩与护眼用户态深查（转达未本地复核原文，结论 174→175 份、汇总 4400 行；协议成熟、门槛 DPU LUT/面板表征/DDIC 调光未确认，phoc gamma+sRGB KWin/Mutter P3/HDR HyperOS 色彩护眼；本地面板已闭合 DDIC 未知），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DISPLAY_COLOR_EYECARE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DISPLAY_COLOR_EYECARE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜手势与按键用户态深查（转达未本地复核原文，结论 175→176 份、汇总 4416 行；基础手势有边缘返回等无原生、libinput 不解释手势拼装无跟手、HyperOS 全套手势；本地按键 L0 IN suspend 默认禁用），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_GESTURES_BUTTONS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GESTURES_BUTTONS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜字体与排版用户态深查（转达未本地复核原文，结论 176→177 份、汇总 4432 行；Noto 可再分发 MiSans 不可打包、scale 3 逻辑宽约 427 分数缩放重采样；本地面板宽 1280 算术一致），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_FONTS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FONTS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜铃声与震动反馈用户态深查（转达未本地复核原文，结论 177→178 份、汇总 4448 行；feedbackd 骨架成熟、门槛音频/震动/suspend 未确认，勿扰缺定时/联系人例外策略层；本地音频 L2 OUT H-PD-2 BLOCKED），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_RINGTONE_VIBRATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_RINGTONE_VIBRATION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜全局搜索用户态深查（转达未本地复核原文，结论 178→179 份、汇总 4464 行；Folio 最接近 HyperOS GNOME provider 最完整、拼音首字母需自补中文全文 Recoll 最强；本地 shell 未定版），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_GLOBAL_SEARCH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GLOBAL_SEARCH_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜主题与图标用户态深查（转达未本地复核原文，结论 179→180 份、汇总 4480 行；手动深色默认图标取色现成、定时 per-app 统一形状完整 Material You 结构缺口；本地 shell 未定版），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_THEME_ICONS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_THEME_ICONS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜状态栏与通知中心用户态深查（转达未本地复核原文，结论 180→181 份、汇总 4496 行；Phosh 贴挖孔 Plasma 通知最全、无 Channels/snooze 分组历史 shell 私有、HyperOS 基线；本地 shell 未定版），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_STATUSBAR_NOTIFICATIONS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_STATUSBAR_NOTIFICATIONS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜电池与充电管理用户态深查（转达未本地复核原文，结论 181→182 份、汇总 4512 行；UPower 正门押 ADSP 在线、阈值接口有 90W 不承诺、无 per-app 排行无 Doze；本地遥测 guard 待标定），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_BATTERY_CHARGING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BATTERY_CHARGING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜应用权限与隐私指示器用户态深查（转达未本地复核原文，结论 182→183 份、汇总 4528 行；无统一运行时权限 native 不受门控、隐私指示 GNOME 最全、撤销双层无仅本次；本地 LSM bpf-only），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PERMISSIONS_PRIVACY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PERMISSIONS_PRIVACY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜存储管理与清理用户态深查（转达未本地复核原文，结论 183→184 份、汇总 4544 行；无分类一键清理拼装口径不可加、Nix GC 保守、userdata FBE 不能挂载清理；本地分区仅设计），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_STORAGE_CLEANUP_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_STORAGE_CLEANUP_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜亮度与自动亮度用户态深查（转达未本地复核原文，结论 184→185 份、汇总 4559 行；手动链现成押 backlight 语义、自动算法前提 ALS、HBM 无通用接口；本地面板已闭合 DDIC 未知），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_BRIGHTNESS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BRIGHTNESS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜屏幕旋转与方向锁定用户态深查（转达未本地复核原文，结论 185→186 份、汇总 4574 行；四对齐成败 SSC 默认禁用、横屏逻辑 924×427 极矮、HyperOS 横屏全套；本地传感器 L2 显示触控 L1 预备），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_ROTATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ROTATION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜飞行模式与网络切换用户态深查（转达未本地复核原文，结论 186→187 份、汇总 4589 行；无单一飞行开关自有状态机、Wi-Fi 优先 metric 双卡 MSSS、热点卡 AP 并发；本地 WiFi L1 基带只读枚举），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_AIRPLANE_NETWORK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_AIRPLANE_NETWORK_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜音量与音频输出切换用户态深查（转达未本地复核原文，结论 187→188 份、汇总 4604 行；PipeWire 切换成形卡 topology/UCM/功放、分轨初步 LHDC 缺席、focus 无强制仲裁；本地音频 L2 OUT H-PD-2 BLOCKED），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_VOLUME_AUDIO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VOLUME_AUDIO_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜锁屏与解锁用户态深查（转达未本地复核原文，结论 188→189 份、汇总 4619 行；无 LSKF PIN 走 PAM 短 PIN 不等同 HyperOS、指纹 TA ABI 缺失长期阻塞、先 PIN+faillock+LUKS；本地指纹排除分区仅设计），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜 VPN 与代理用户态深查（转达未本地复核原文，结论 189→190 份、汇总 4634 行；NM WireGuard 骨架缺移动语义、分应用无 per-UID 无 kill switch、DNS 泄漏风险先全隧道；本地 WiFi L1 基带只读枚举），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_VPN_PROXY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VPN_PROXY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜勿扰与专注模式用户态深查（转达未本地复核原文，结论 190→191 份、汇总 4649 行；手动勿扰现成定时需协调器、联系人例外无 CBM 强制发声缺口、先手动定时闹钟放行；本地 shell 未定版 suspend 禁用），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DND_FOCUS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DND_FOCUS_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜蓝牙配对与连接管理用户态深查（转达未本地复核原文，结论 191→192 份、汇总 4664 行；BlueZ 骨架门槛控制器固件 BD_ADDR、双系统 bond 互顶、LE Audio 缺 UI 先经典+HID；本地 WCN7750 load_uA TODO），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_BLUETOOTH_PAIRING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BLUETOOTH_PAIRING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜 Wi-Fi 连接管理用户态深查（转达未本地复核原文，结论 192→193 份、汇总 4679 行；NM 成熟墙芯片驱动固件、随机 MAC 默认差扫码缺、autoconnect 不抢占 EAP-SIM 差距；本地 WCN7750 WiFi L1 预备），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_WIFI_CONNECTION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WIFI_CONNECTION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜移动数据与 SIM 管理用户态深查（转达未本地复核原文，结论 193→194 份、汇总 4694 行；胜负 modem 固件 QMI、MM 仅 MSSS 切卡重探测、漫游默认放行须改 true 流量自建账本；本地基带只读枚举移动数据后置），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_MOBILE_DATA_SIM_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MOBILE_DATA_SIM_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜热点与共享网络用户态深查（转达未本地复核原文，结论 194→195 份、汇总 4709 行；零件齐墙并发 UDC modem、NM 无 WPA3 并发 hostapd 自备、设备管理落差先 NM+USB；本地 WiFi L1 预备移动数据后置），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_HOTSPOT_SHARING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HOTSPOT_SHARING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜 USB 连接模式用户态深查（转达未本地复核原文，结论 195→196 份、汇总 4724 行；墙 DWC3/PHY 充电固件、不复刻 MTP+ADB 用 NCM/ACM/SSH 互斥、OTG 固件门后先充电 MTP NCM ACM 基线；本地 L0 gadget+SSH 充电遥测），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_USB_MODE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_USB_MODE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜账号与同步用户态深查（转达未本地复核原文，结论 196→197 份、汇总 4739 行；无小米账号自托管拼装、备份五件套离线根密钥、接力文件现成妙享封闭；本地 ★加密上云口令单副本），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_ACCOUNT_SYNC_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ACCOUNT_SYNC_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜位置定位权限用户态深查（转达未本地复核原文，结论 197→198 份、汇总 4754 行；墙 modem LOC 暴露无精确模糊分档、MLS 退役 BeaconDB 实验、GeoClue 收紧单源关网络源；本地基带只读枚举移动数据后置），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_LOCATION_PERMISSION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LOCATION_PERMISSION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜设备管理与企业管控用户态深查（转达未本地复核原文，结论 198→199 份、汇总 4769 行；墙注册命令通道证明、attestation 缺口合规自报、HyperOS 企业面 NixOS 研究机；本地多用户访客拼装弱权限无统一运行时），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DEVICE_MANAGEMENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DEVICE_MANAGEMENT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜屏幕使用时间与数字健康用户态深查（转达未本地复核原文，结论 199→200 份、汇总 4782 行；数字健康零件分三家 ActivityWatch、无单一套件等价闭环；本地运动自动步数断 SSC、suspend 默认禁用、勿扰定时需协调器），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SCREEN_TIME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SCREEN_TIME_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜键鼠与外设用户态深查（转达未本地复核原文，结论 200→201 份、汇总 4795 行；键鼠三路现成、墙在枚举与 host；本地桌面 USB2.0/无 DP、USB 墙 DWC3/PHY/role、蓝牙先经典+HID），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_KEYBOARD_MOUSE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_KEYBOARD_MOUSE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜家长控制用户态深查（转达未本地复核原文，结论 201→202 份、汇总 4808 行；家长本地齐远程自建、双系统可绕；本地多用户访客拼装弱、设备管理 attestation 自报、权限无统一运行时），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PARENTAL_CONTROL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PARENTAL_CONTROL_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜系统监控诊断用户态深查（转达未本地复核原文，结论 202→203 份、汇总 4821 行；墙传感器注册 GPU 分叉限容、journal coredump 限容硬崩丢日志、基线 htop 枚举限容；本地传感器等 H-PD-2 GPU Mesa 缺表 pstore 双 guard），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SYSTEM_MONITORING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SYSTEM_MONITORING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜文件压缩归档校验用户态深查（转达未本地复核原文，结论 203→204 份、汇总 4834 行；CLI 齐 7z 加密分卷墙中文编码、RAR 只解 ZipCrypto 不保密、基线 CLI 单 GUI；本地文件管理浏览整理、★gpg AES256），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_ARCHIVE_COMPRESSION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ARCHIVE_COMPRESSION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜远程桌面远程协助用户态深查（转达未本地复核原文，结论 204→205 份、汇总 4847 行；被控随 shell GRD 唯一登录屏、主控 Remmina 投屏 AirPlay、portal 授权分离 uinput 门控；本地 shell 未定版、桌面无 DP、权限无统一运行时），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_REMOTE_DESKTOP_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_REMOTE_DESKTOP_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜打印扫描用户态深查（转达未本地复核原文，结论 205→206 份、汇总 4860 行；网络 driverless eSCL 现成、墙多播发现 USB host；本地 WiFi L1 WCN7750、USB 墙 DWC3/PHY/role），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PRINT_SCAN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PRINT_SCAN_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜任务管理习惯用户态深查（转达未本地复核原文，结论 206→207 份、汇总 4873 行；CalDAV VTODO 现成、习惯格式锁定、墙提醒唤醒；本地账号自托管、suspend 默认禁用闹钟卡 RTC），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_TASK_HABIT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TASK_HABIT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜会议视频通话用户态深查（转达未本地复核原文，结论 207→208 份、汇总 4886 行；浏览器 WebRTC 主线原生无 aarch64、硬编 Iris 实验软编先行摄像头最大不确定、RNNoise 常开；本地相机可用排除、音频 H-PD-2 BLOCKED），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_MEETING_VIDEO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MEETING_VIDEO_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜思维导图白板用户态深查（转达未本地复核原文，结论 208→209 份、汇总 4899 行；墙竖屏打包协作无主动笔、Minder 互通 Excalidraw 竖屏、tldraw 非开源排除；本地显示触控 L1、NT38771 THP），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_MINDMAP_WHITEBOARD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MINDMAP_WHITEBOARD_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜个人记账发票管理用户态深查（转达未本地复核原文，结论 209→210 份、汇总 4912 行；墙竖屏多币种发票解析、Actual 单币种 Firefly 多币种、结构化优先 OCR 兜底；本地账号自托管、支付留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_ACCOUNTING_INVOICE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ACCOUNTING_INVOICE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜翻译词典用户态深查（转达未本地复核原文，结论 210→211 份、汇总 4925 行；离线可拼墙拍照划词、Argos 中英首选、GoldenDict 格式全移动缺；本地相机排除、中文 OSK 无成熟组合），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_TRANSLATION_DICTIONARY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TRANSLATION_DICTIONARY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜日记手账用户态深查（转达未本地复核原文，结论 211→212 份、汇总 4938 行；墙竖屏打包 ML E2EE、Simple Diary Markdown 首选、Immich 与 Ente 二选一；本地显示触控 L1、中文 OSK 无成熟组合），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DIARY_JOURNAL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DIARY_JOURNAL_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜播客制作音频编辑用户态深查（转达未本地复核原文，结论 212→213 份、汇总 4951 行；墙麦克风 Codec USB 竖屏、USB 麦 PipeWire Audacity ffmpeg 链、蓝牙麦不作主麦；本地音频 L2 OUT、H-PD-2 BLOCKED），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PODCAST_AUDIO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PODCAST_AUDIO_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜电子证件票夹用户态深查（转达未本地复核原文，结论 213→214 份、汇总 4964 行；条码票券可拼墙验签锁屏、电子证件不可迁移、NFC 读卡可行模拟受限；本地扫码先行、锁屏无 LSKF、NFC 后置），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DIGITAL_ID_WALLET_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DIGITAL_ID_WALLET_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜宠物植物养护用户态深查（转达未本地复核原文，结论 214→215 份、汇总 4977 行；墙提醒唤醒竖屏许可、EinVault Grocy Immich、HortusFox Pl@ntNet；本地 suspend 默认禁用、账号自托管），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PET_PLANT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PET_PLANT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜菜谱烹饪用户态深查（转达未本地复核原文，结论 215→216 份、汇总 4990 行；Mealie Grocy 首选、简体中文缺导入须校对、KClock 多计时常亮；本地账号自托管、中文 OSK 无成熟组合），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_RECIPE_COOKING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_RECIPE_COOKING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜家庭共享亲情关怀用户态深查（转达未本地复核原文，结论 216→217 份、汇总 5003 行；家庭三选、位置自写守护远程协助受阻、长辈不可一键等价；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_FAMILY_SHARING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FAMILY_SHARING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜车辆出行记录用户态深查（转达未本地复核原文，结论 217→218 份、汇总 5016 行；账本解耦墙 GNSS 功耗、LubeLogger May、轨迹三选采集端自写；本地定位权限、suspend 默认禁用），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_VEHICLE_TRAVEL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VEHICLE_TRAVEL_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜儿童育儿用户态深查（转达未本地复核原文，结论 218→219 份、汇总 5029 行；墙提醒唤醒儿童模式双系统绕过、Baby Buddy CalDAV Ente、疫苗三元组曲线双标准；本地 suspend 默认禁用、账号自托管），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CHILD_PARENTING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CHILD_PARENTING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜健身运动训练用户态深查（转达未本地复核原文，结论 219→220 份、汇总 5042 行；墙蓝牙 SSC GNSS 采集、Liftosaur wger、FIT 母本 BLE RR 前提；本地传感器 L2 可预备、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_FITNESS_TRAINING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FITNESS_TRAINING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜医疗健康记录用户态深查（转达未本地复核原文，结论 220→221 份、汇总 5055 行；墙提醒唤醒 BLE 私有协议、Paperless ntfy 三态、手动 CSV BLE 逐台；本地 suspend 默认禁用、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_MEDICAL_HEALTH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MEDICAL_HEALTH_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜睡眠作息用户态深查（转达未本地复核原文，结论 221→222 份、汇总 5068 行；墙闹钟唤醒整夜功耗、作息长表 Gadgetbridge、打鼾非诊断；本地 suspend 默认禁用、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SLEEP_SCHEDULE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SLEEP_SCHEDULE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜饮食营养记录用户态深查（转达未本地复核原文，结论 222→223 份、汇总 5081 行；墙中文食物数据竖屏 BLE 秤、wger NutriTrace USDA OFF、体重平滑原始不覆盖；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_NUTRITION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NUTRITION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜经期生殖健康记录用户态深查（转达未本地复核原文，结论 223→224 份、汇总 5094 行；墙原生应用缺位中文算法深度、drip 英文深中文基础、排卵预测不作避孕孕期开源缺位；本地 suspend 默认禁用、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PERIOD_REPRODUCTIVE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PERIOD_REPRODUCTIVE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜情绪心理健康用户态深查（转达未本地复核原文，结论 224→225 份、汇总 5107 行；拼装无单一应用全满足、筛查非诊断、危机入口常驻；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_MOOD_MENTAL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MOOD_MENTAL_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜习惯打卡戒断用户态深查（转达未本地复核原文，结论 225→226 份、汇总 5120 行；mhabit 双系统、戒断日志非诊断戒酒就医提示、原生 nixpkgs 查不到；本地 suspend 默认禁用、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_HABIT_QUIT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HABIT_QUIT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜老年与无障碍关怀用户态深查（转达未本地复核原文，结论 226→227 份、汇总 5133 行；无一键简易跌倒疑似、Phosh 紧急拨号实验 SOS 留 HyperOS；本地显示触控 L1、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_ELDERLY_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ELDERLY_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜求职与简历用户态深查（转达未本地复核原文，结论 227→228 份、汇总 5146 行；Reactive Resume Typst 双轨、投递手动自动违规、国内 ATS 未知；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_JOB_RESUME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_JOB_RESUME_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜工作协作与项目管理用户态深查（转达未本地复核原文，结论 228→229 份、汇总 5159 行；Nextcloud/Vikunja 真源、Vikunja CalDAV alpha、闭源不可迁移；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_WORK_COLLABORATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WORK_COLLABORATION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜租房与搬家用户态深查（转达未本地复核原文，结论 229→230 份、汇总 5172 行；找房手动不爬取、Paperless Actual Homebox 记录层、租赁条例 2025-09-15；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_RENTAL_MOVING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_RENTAL_MOVING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜二手闲置与回收用户态深查（转达未本地复核原文，结论 230→231 份、汇总 5185 行；成交闭源 Linux 准备层、闲鱼网页转转关停 C2C、自擦除 NIST 锚；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SECOND_HAND_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SECOND_HAND_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜婚礼与活动策划用户态深查（转达未本地复核原文，结论 231→232 份、汇总 5198 行；通用件拼装专用低熟、红包分离加密、触达留 HyperOS；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_WEDDING_EVENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WEDDING_EVENT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜装修与家居改造用户态深查（转达未本地复核原文，结论 232→233 份、汇总 5211 行；Vikunja Actual 拼装、保修年限转达、签约付款本人确认；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_HOME_RENOVATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HOME_RENOVATION_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜园艺与阳台种植用户态深查（转达未本地复核原文，结论 233→234 份、汇总 5224 行；HortusFox Pl@ntNet 拼装、传感器校准、自动浇水四安全；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_GARDENING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GARDENING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜宠物医疗与保险用户态深查（转达未本地复核原文，结论 234→235 份、汇总 5237 行；EinVault Paperless 档案、理赔三对应、投保留 HyperOS；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_PET_MEDICAL_INSURANCE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PET_MEDICAL_INSURANCE_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜露营与户外活动用户态深查（转达未本地复核原文，结论 235→236 份、汇总 5250 行；Homebox GPX 离线图、坐标系不可混用、卫星消息不假设；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CAMPING_OUTDOOR_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CAMPING_OUTDOOR_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜收藏品与贵重物品管理用户态深查（转达未本地复核原文，结论 236→237 份、汇总 5263 行；Homebox/Koillection 拼装，特别约定逐件列明，清单加密分离；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_COLLECTIBLES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_COLLECTIBLES_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜家庭应急与防灾用户态深查（转达未本地复核原文，结论 237→238 份、汇总 5276 行；Grocy/Homebox 应急台账，小区广播待核，地震预警留 HyperOS；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_HOME_EMERGENCY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HOME_EMERGENCY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜钓鱼与水上活动用户态深查（转达未本地复核原文，结论 238→239 份、汇总 5289 行；台账 GPX 拼装、潮汐常数许可、长江禁渔口径与坐标 EXIF 纪律；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_FISHING_WATER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FISHING_WATER_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜观鸟与自然观察用户态深查（转达未本地复核原文，结论 239→240 份、汇总 5302 行；台账 GPX/BirdNET 批处理，Merlin 中国鸟鸣不能押，敏感位置不公开；本地账号自托管、定位/suspend、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_BIRDWATCHING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BIRDWATCHING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜天文与观星用户态深查（转达未本地复核原文，结论 240→241 份、汇总 5315 行；Stellarium 离线拼装，传感器指向与相机长曝光 RAW 为硬件墙，现场留 HyperOS；本地账号自托管、相机可用排除、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_ASTRONOMY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ASTRONOMY_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜骑行与自行车维护用户态深查（转达未本地复核原文，结论 241→242 份、汇总 5328 行；FIT 主档+GPX 派生、BRouter 离线算路，实时导航不押 NixOS；本地账号自托管、定位/suspend、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_CYCLING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CYCLING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜登山徒步与越野跑用户态深查（转达未本地复核原文，结论 242→243 份、汇总 5341 行；FIT 主档+GPX 派生、BRouter 算路，爬升滤波敏感，保护区核心区穿越违法；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_HIKING_TRAIL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HIKING_TRAIL_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜棋牌与桌游用户态深查（转达未本地复核原文，结论 243→244 份、汇总 5354 行；引擎外挂棋谱归档，象棋 GUI 薄、麻将闭源，商业桌游须授权；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_BOARD_GAMES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BOARD_GAMES_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜滑雪与冬季活动用户态深查（转达未本地复核原文，结论 244→245 份、汇总 5367 行；轨迹归档离线雪道图装备台账，寒冷电池手套触控，购票救援留 HyperOS；本地账号自托管、定位/suspend、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_SKIING_WINTER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SKIING_WINTER_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜手工与 DIY 制作用户态深查（转达未本地复核原文，结论 245→246 份、汇总 5380 行；离线库台账日志，图纸授权不可再分发，找图纸买材料留 HyperOS；本地账号自托管、中文 OSK、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_DIY_CRAFT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DIY_CRAFT_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜电影剧集与影音收藏用户态深查（转达未本地复核原文，结论 246→247 份、汇总 5393 行；Jellyfin 台账自托管，Widevine L3 限分辨率，豆瓣无官方导出；本地账号自托管、视频硬解未验、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_FILM_TV_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FILM_TV_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 伊蕾娜电影剧集、摄影后期、音乐乐器、写作出版、视频剪辑五份用户态深查批量落盘（转达未本地复核原文，结论 246→251 份、汇总 5445 行；Jellyfin 台账 Widevine L3 豆瓣无导出；Immich 非备份原图 XMP restic；低延迟墙离线曲谱节拍调音；Markdown Git Pandoc Typst 投稿墙；Iris 硬编 Kdenlive Shotcut Olive alpha；本地账号自托管、闭环留 HyperOS），记账 append-only；三门/NO-GO 不变。依据 [ELAINA_FILM_TV_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FILM_TV_USERSPACE_DEEP_2026-12-25.md)、[ELAINA_PHOTO_POST_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PHOTO_POST_USERSPACE_DEEP_2026-12-25.md)、[ELAINA_MUSIC_INSTRUMENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MUSIC_INSTRUMENT_USERSPACE_DEEP_2026-12-25.md)、[ELAINA_WRITING_PUBLISHING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WRITING_PUBLISHING_USERSPACE_DEEP_2026-12-25.md)、[ELAINA_VIDEO_EDITING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_EDITING_USERSPACE_DEEP_2026-12-25.md)。

- 2026-12-25 nixbuild.net aarch64 builder 首验：onyx-minimal toplevel 远端全构建成功（outPath vnavaik0…，闭包 581 paths），setns/xattr shim 换路，未绑卡额度显示 25.0；UNVERIFIED 禁刷，三门/NO-GO 不变。依据 [BUILDER_FIRST_TRIAL_RESULT_2026-12-25.md](docs/nixos/BUILDER_FIRST_TRIAL_RESULT_2026-12-25.md)。

- 2026-12-26 Mesa M0 选 A 定版（用户批准）：独立 graphics 模块/host 接线，mesa-onyx 26.3.3 nixbuild 构建 EXIT 0（outPath 1dad559w…，额度 25.0→21.7）；不证 GPU 可用，UNVERIFIED 禁刷，三门/NO-GO 不变。依据 [MESA825_BUILD_RESULT_2026-12-26.md](docs/hardware/MESA825_BUILD_RESULT_2026-12-26.md)。

- 2026-12-26 U-Boot 双轨主机侧推进（HakiOS 研究、路线评估、payload 窗 dry-run、x0 FDT 转交核查、booti 静态验收 14/14；payload 窗与 trust_ui 重叠口径修正）；真机自述级，UNVERIFIED 禁刷，三门/NO-GO 不变。依据 [UBOOT_HOST_PREP_2026-12-26.md](docs/boot-chain/UBOOT_HOST_PREP_2026-12-26.md)。

- 2026-12-26 U-Boot 升首启主线定版（用户确认 HakiOS 复现，公开自述级）：booti 打包草案+验收 14/14，构建待批准；UNVERIFIED 禁刷，三门/NO-GO 不变。依据 [UBOOT_MAINLINE_PREP_2026-12-26.md](docs/boot-chain/UBOOT_MAINLINE_PREP_2026-12-26.md)。
