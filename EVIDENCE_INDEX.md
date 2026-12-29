# ONYX-LINUX 证据索引（2026-12-24）

证据等级：真实测试 / 源码验证 / 静态检查 / 合成测试 / 理论推断 / 第三方实证（非 onyx 本机）。

| 证据 | 位置 | 等级 |
|---|---|---|
| 交接包（只读采集、历史） | ~/workspace/user/files/ONYX_LINUX_PACKAGE.md | 历史证据，不覆盖 |
| FD/镜像产物+验收 JSON+哈希 | artifacts/onyx-fd-UNVERIFIED/ | 真实构建+静态检查 |
| 构建日志 | artifacts/build-logs/07/08/09*.log 等 | 真实执行记录 |
| accept/kmi/fragment 自测 | artifacts/build-logs/*selftest*.txt | 合成测试 |
| 上游源码克隆 | research/Mu-Silicium* HEAD 96d84def… | 源码验证 |
| UniXNU-onyx 第三方结果 | PATCH_PORTING_PLAN 引用 e7962aa6… | 第三方，非本机复现 |
| yupei 同 SoC 结果 | 驱动报告引用 | 第三方，同SoC≠onyx |
| 报告集（27+份） | docs/、RESEARCH_INDEX.md | 源码依据/理论分级标注 |
| 备份快照 | backups/2026-12-24-*/ SHA256SUMS | 同卷非异地 |
| 全套打包 | onyx-linux-research-2026-12-24.tar.gz | SHA256 见 CHANGELOG |

## 追加 V2（2026-12-24 并行 M：新证据入册）

> 本节仅追加，不改写上表历史行。入册时点：固件核验、KMI 真实分析、protected/签名、dtbo 面板/触摸、并行 A–H 已完成；候选 ACK 内核构建进行中，**其 symvers/CRC 结果尚未入册、不得预称通过**。onyx 本机 Linux/UEFI 运行验证仍为零；下表「离线实测」指对同版本官方样本文件的主机侧解析，不等于本机逐字节等同（U1 未证）。

### UEFI / EDK2（骨架与 SEC HOB 代）

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| OnyxDtPublishDxe 骨架源码 | `edk2/OnyxDtPublishDxe/`（.inf/.c/.h/README/STATIC_CHECK） | 源码+静态检查；无变量/HII/ACPI、fail-closed 发布 `EFI_DTB_TABLE_GUID` |
| SEC 交接守卫源码副本 | `edk2/SecOnyxHandoff/OnyxHandoff.c`、`.h` | 源码；所有权先于解引用、48 B HOB |
| 骨架代 FD/img | `artifacts/onyx-fd-skeleton-UNVERIFIED/` | 真实构建+静态验收 14/14；FD SHA256 `54b148180882e7473a0582ef089c79cc9c3fbd3c823880ddecfffc8e3eba4843`，img `b919ad959a6539624c68972ec58b260f6a474b911fb625c542a360ad0b38dc35`；UNVERIFIED 禁止刷写 |
| SEC HOB 代 FD/img（当前候选） | `artifacts/onyx-fd-sec-hob-UNVERIFIED/` + `acceptance-sec-hob.json` | 真实构建+静态验收 14/14；FD SHA256 `c3c51e90ac45e29a42d655ef57da8403963a7e7bf00f1ad63d7952f526fa7e3f`，img `64ae5dd9e4b6534b102c2341e9fd39c931c194827670e9072d5d60fbaf931178`；M1–M5 标记在 FD 内；运行时零验证 |
| 骨架/SEC HOB 构建日志 | `artifacts/build-logs/10-apt-reinstall.log`、`11/12-build-skeleton*.log`、`13/14-build-sec-hob*.log` | 真实执行记录（RELEASE 成功、51 images） |
| 补丁 0001–0007 | `patches/`（含 README、SEC_ARG0_PATCH_NOTES） | 独立保存；0004/0005 为锚点草案（DRAFT/DO NOT APPLY），0007 为真实 diff 导出 |
| DtPlatform 审计 / GKI stub / 0008 对齐 | `docs/boot-chain/DT_PLATFORM_AUDIT.md`、`docs/kernel/GKI_STUB_CONFIG.md`、`docs/boot-chain/PATCH_0008_ALIGNMENT.md` | 源码验证；原厂 DtPlatformDxe 否决、DT 仅经配置表 |
| SEC Arg0 设计与 A1–A6/A4 审计 | `docs/boot-chain/SEC_ARG0_PIPELINE.md`、`SEC_ARG0_A1A6_AUDIT.md`、`SEC_ARG0_A4_SHARED_AUDIT.md` | 源码文本级审计 PASS；ABL 本体在树外未知 |
| SEC 守卫合成负例 | `scripts/test-sec-guard-synthetic.py` | 合成测试 53/53 PASS（逻辑模型，非真机） |
| 构建树文本核对 / 探针主机清单复核 | `docs/boot-chain/BUILD_TREE_TEXT_CHECK_2026-12-24.md`、`PROBE_HOST_CHECKLIST_REVIEW_2026-12-24.md` | 静态检查；P-01..P-05 主机就绪、P-06..P-22 待门禁，探针 NO-GO 不变 |

### 固件样本与 KMI（真实样本）

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| 官方国行 Fastboot 包溯源 | `firmware/PROVENANCE.md`（SHA256 `73a484d9452cf1e5140ea66890b23945f09d098d890667e5b39e1f93700338e1`） | 六步核验记录；包 `onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz`，10,781,814,919 B，SHA256 `b3a4f529c5e14b4c8ef6dc4f7ca2a55ff4fbee57969a2bbe3f134542a95c7618`，anti_version=1，vbmeta flags=0；**专有包不打包不分发**，逐分区 verify 未做、ARB 设备侧未核 |
| .ko 全集清单 | `firmware/ko-manifest.tsv`（926 行含表头，SHA256 `749bdcaaa06bed42d33f4c3be044bbb0c1e23e0e7a94111510ef57c7e9e11100`）、`firmware/ko-stats.json`、`firmware/lp-metadata.json` | 离线提取实测；vendor_dlkm 394 + system_dlkm 96 + vendor_boot 435 = 925 条 |
| KMI 真实分析报告 | `docs/kernel/KMI_REAL_ANALYSIS_2026-12-24.md`（SHA256 `5e6df1f308484e2caa3bbab0b92dbbc728547d7daa3b48213eed10f8d9fd3cd9`） | 离线实测；925/925 解析、必需集 3905 与原厂导出 3905/3905 CRC 全等、基线修正为 ACK r15 `4a507830d8909940399dbc711cc4d0bf54f4069b` |
| KMI 机器可读产物 | `artifacts/kmi-2026-12-24/`（summary/exports/required symvers、stock-ikconfig、depends-edges.tsv 等） | 离线实测产物；`kmi-check-vs-stock.json` SHA256 `d0432ddb282104320a2d7afcf1ef534ecc74cb285b8c088a6860fdc89b6fc062`（PASS 6344/6344），`kmi-real-summary.json` SHA256 `9bf9e6dd5b5824e55968b26584ac9f5fffcc53a294870605a426485c94028cce` |
| KMI 工具 | `scripts/kmi-real-analysis.py`、`scripts/extract-stock-kernel-exports.py`、`scripts/sparse2raw.py`、`scripts/lp-unpack.py` | 主机侧只读解析工具；既有 `vendor-deps.py` 对真实样本计数错误已在报告记录 |
| protected/签名核对 | `docs/kernel/PROTECTED_SIGNING_2026-12-24.md`（SHA256 `caa408a520c1676954e50e178f37a863e8c288200ff26e30e7f7b838ab86ea4f`）、`scripts/check-protected-signing.py`、`artifacts/kmi-2026-12-24/protected-signing-summary.json`（SHA256 `04e5ddcf7b9785695fdcc2f1f4b0d2267ee4b10e579029ce40104abb5c9768c0`） | 离线实测；system_dlkm 96/96 一次性密钥签名、vendor 全未签名，签名为独立于 CRC 的第二道门；protected 表交集待候选构建 |

### 硬件离线解析

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| dtbo 面板/触摸解析 | `docs/hardware/DTBO_PANEL_TOUCH_2026-12-24.md`（SHA256 `024a83b6eb0030b2f5180489fafb0c187d5c4f2fbca1ae826ea752c65f86838e`）、`scripts/parse-dtbo-panel-touch.py` | 同版本样本离线实测；双供 video mode DSC 1280×2772@120、NT38771 18×39 矩阵证实、lcd_id strap 引脚实证；DDIC/本机双供身份未知，专有命令流仅记长度+哈希 |

### NixOS / 主线 / 驱动（设计与草案）

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| stage1 init + USB gadget 草案 | `nixos/stage1/onyx-stage1-init.sh`、`onyx-usb-gadget.sh`、`nixos/stage1/README.md`、`docs/nixos/STAGE1_CHECKLIST.md`（SHA256 `ec62ce4c7243497a20c86a2c56790a8e51c2930087c68d6928acdf099ccf6ff7`）、`scripts/test-stage1-synthetic.py` | 草案+合成测试 20/20；UNVERIFIED 未构建未上机，空钥 fail-closed |
| 主线 DTS 骨架 | `docs/kernel/mainline/sm8735.dtsi`（SHA256 `68dfb0259512f73f88144857e2c0465b4bdafb3618f240749092ebb8f2cf17b0`，KT 同步：KR 删 dtsi 内 `/dts-v1/` 修正后更新登记，旧哈希 `bb919a8a…1ce7` 为 KR 修正前版本）、`xiaomi-onyx.dts`（SHA256 `6a13754ed6208ce7117c3c076b0d307c35bfb34be28a3d42efd4ccfda4ad30b9`）、`docs/kernel/MAINLINE_PATCH_SERIES_DETAIL.md` | 理论/草案；全 disabled、TODO 占位，未编译零验证 |
| 驱动矩阵细化 §7/§8/§9/§10/§11/§12/§13/§14/§15/§16/§17/§18/§19/§20/§21/NM段/NU段/§7.5 | `DRIVER_MATRIX.md`（SHA256 `651ab661f1fae9aa17e934ece9f94a5cd2910cf199a3943ebe9091504e4f369c`，2026-12-25 V23 根看板回填追加后更新登记，旧哈希 `c5c361f26983…8c69d5` 为回填前时点；OB 同步：NU 蓝牙八轨/振动阴性/回归口径回填追加（692 行）后更新登记，旧哈希 `63227fce…4264` 为 NS 同步 NI §21+NM 时点；NS 同步：NI §21 V14 现行口径 + NM T5/FEC 口径回填追加后更新登记，旧哈希 `23f80344…3b1a` 为 MS 同步 MP §20 时点；MS 同步：MP §20 V13 现行口径追加后更新登记，旧哈希 `b9495a1b…c9a4` 为 MC 同步 LZ §19 时点；MC 同步：LZ §19 aw882xx monitor 改判回填追加后更新登记，旧哈希 `46614d13…02cd5` 为 KL 同步线 J §7.5 时点、再旧 `0ffc3009…a493` 为 JJ §18 V12 现行口径时点、再旧 `e21d8c75…1991` 为 §17 对账回填时点、再旧 `dea2fa95…5b81` 为 §16 时点、再旧 `6ca971f6…acea` 为 §15 时点、再旧 `3e48f2e1…8270` 为 §13 时点、再旧 `418cd071…658` 为 §11 时点、再旧 `493e08f5…b71` 为 §10 时点、再旧 `5e71e955…a035` 为 §9 时点、再旧 `7c816ca2…b58d` 为 §8 时点、再旧 `8cf9aaa9…` 为 §7 时点） | 源码/枚举/第三方推导分级；L0 首发子集冻结，本机功能验证为零 |

### 恢复 / 双系统 / 第三方

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| 第三方 ROM/REC 影响 | `docs/recovery/THIRD_PARTY_ROM_REC_IMPACT.md`（SHA256 `d49726926b7d795eedea59d0c36f31c8cafa7004d0aaab5b63609d9eec911809`） | 公开状态 T1 线索（2026-12-24 核）；官方包唯一恢复骨干、LineageOS 无官方 onyx |
| 备份采集手册 | `docs/risk/BACKUP_COLLECTION_RUNBOOK.md`（SHA256 `576e57fee99016647bc19f502b974c551302242d2c7bd25db464f784d09cf768`） | 可执行版设计；★ 最小集未采集，设备采集须单独授权 |
| 双系统分区布局 | `docs/recovery/DUAL_BOOT_PARTITION_LAYOUT.md`（SHA256 `4407f11535fc2eda4660debf283167555da4d3f2c6dba44f4a0c38dafa7702a8`） | DESIGN ONLY；推荐 ESP 1 GiB + linux 64 GiB，super 尺寸矛盾 R-004 未关闭 |

### CI / 报告

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| 补丁/HOB/文档检查 | `scripts/check-patches-hob-docs.py`、`docs/ci/CI_STATIC_CHECKS.md`（SHA256 `d1606a2437f5d78cbb46bd26114053bc4288f2961cae4ed7f7f78a692f18b8c7`，NG 同步：NG 回归接线八批节追加后更新登记，旧哈希 `fa1e052d…c84` 为 NG 首节追加时点、再旧 `42376002…a04` 为 LV 复跑补记同步时点；LV 复跑补记同步：LV 复跑补记追加后更新登记，旧哈希 `be8a0188…6f0` 为 MK 同步时点；MK 同步：MK fat-sfn-scan 回归接线节追加后更新登记，旧哈希 `38ca2784…73bf` 为 LV 同步时点；LV 同步：LV 回归接线七批节追加后更新登记，旧哈希 `cef4fe63…3a23` 为 LT 同步时点；LT 同步：LT hashtree SKIP 口径补记追加后更新登记，旧哈希 `89b12699…95b8` 为 KT 同步时点；KT 同步：KT 接线六批节追加后更新登记，旧哈希 `599811b5…8c58` 为 IF 同步时点；IF 同步：HN 回归确认追加后更新登记，旧哈希 `eefb6ad2…3407` 为 GR 时点、再旧 `a81343b8…` 为 EU 补记追加后版本、旧哈希 `73578319…` 为 FU 追加后版本、旧哈希 `b674a8fb…` 为 FH 追加后版本、旧哈希 `f98ccb30…` 为 DT 补记后版本、旧哈希 `0120040d…` 为 DT 首节追加后版本、旧哈希 `cbdd3216…` 为 EU 追加后版本、旧哈希 `dd127c4c…` 为 EH 追加后版本、旧哈希 `3dd254d2…` 为 EG/DV 时点、旧哈希 `15a75852…` 为 EB 追加后版本、`b9fcf539…` 为 ED 追加后版本、`6356af3d…` 为 DR 追加后版本、`ce6c3289…` 为 DJ 追加后版本、`c355a7c4…` 为 DN 追加后版本、`4da8fec7…` 为 DF 追加后版本、`b6324c63…` 为 CB 追加后版本、`c7ad10d9…` 为 BY 追加后版本） | 静态检查+合成负例 27/27；当时全套回归 53 pass / 0 fail / 2 skip |
| AU 回归接线集成 | `scripts/run-static-checks.py`、`docs/ci/EVIDENCE_HASH_CHECK.md` | 证据哈希/battery-guard/L0 闭包三检查器接入；回归 58 pass / 0 fail / 3 skip（SKIP 含固件包 SKIP-LARGE 未复算）；rglob 全树遍历超时修复；静态/合成证据，非真机/KMI/恢复验证 |
| BT 回归接线二批 | `scripts/run-static-checks.py`（SHA256 `c195cf22dd6dc17a68f01a57f83f68521ae5f7ba8703c4e577e9c37f42ee5fc9`，2026-12-26 rootfs closure 链接扫描窄排除同步，旧哈希 `62a4190f…a727` 为 SBOM 接线时点；2026-12-25 SBOM 接线同步：check_sbom 接入后更新登记，旧哈希 `1fbe0016…2f0` 为 NG 同步时点；NG 同步：batch8 接线 + dropbear 真实 manifest 实跑升级后更新登记，旧哈希 `5c3d10cf…489` 为 LV 窄排除同步时点；LV 窄排除同步：dropbear src-tree 链接扫描窄排除后更新登记，旧哈希 `84908fea…899` 为 LV batch7 同步时点；LV 同步：LV batch7 + 同期 MK fat-sfn 接线后更新登记，旧哈希 `580800a0…6bf` 为 MC 同步时点；MC 同步：并行 LV 回归接线 batch7 改动后更新登记，旧哈希 `192962bc…f7eb` 为 KT 登记哈希同步时点；KT 登记哈希同步：KT batch6 接线（备份合成/DTS 审计/RTP 映射/SiPolicy 草案/dropbear pin）+ tools/nix-kv 链接扫描窄排除后更新登记，旧哈希 `309ab39b…65be` 为 EG 同步时点；EG 登记哈希同步：EG reserved-dtbo + 并行 thermal-dtbo 接线后漂移，旧登记 `9807139a…` 为 ED 同步时点、`f0cc2986…` 为 DR 同步时点、`3e7b9a30…` 为 DR 接线时点、`d1c8724d…` 为 DF 收尾同步时点、`e16fb646…` 为 DN 同步时点、`296e3f3e…` 为 DA 同步时点、`da785297…` 为 CB 版本、`9a147b24…` 为 BY 版本） | touch-events 43/43、authorized-keys 43/43、turnip-id 10/10、thp-decoder 34/34、probe-evidence-pack 13/13、stage1 文本检查、handoff-model 36/36、vendor-deps 12/12 接入；当时回归 66 pass / 0 fail / 3 skip；静态/合成证据，非真机/KMI/恢复验证 |
| BY 禁止项扫描接线 | `scripts/run-static-checks.py`、`scripts/scan-image-prohibited.py` | prohibited-scan 自测 11/11 + sec-hob UNVERIFIED img/fd 实扫 PASS_STATIC_ONLY fail=0 warn=0 接入（产物缺失记 SKIP；压缩 FD 标记缺席非模块缺席证明）；回归 68 pass / 0 fail / 3 skip；静态/合成证据，非真机/KMI/恢复验证，探针 NO-GO 不变 |
| CB 回归接线四批 | `scripts/run-static-checks.py`、`scripts/check-mdt-segments.py`、`scripts/thp-frame-replay.py` | mdt-segments 自测 22/22 + thp-frame-replay 自测 24/24 接入（部分通过谓词负例实测能真失败）；mdt 真实供给对账因 W 线 manifest/root 映射未定版记 SKIP、不宣称分段闭包；回归 70 pass / 0 fail / 4 skip；静态/合成证据，非真机/KMI/恢复验证，探针 NO-GO 不变 |
| DF hashtree 接线五批 | `scripts/run-static-checks.py`、`scripts/check-hashtree-super.py`、`docs/ci/CI_STATIC_CHECKS.md` | hashtree-super 自测 24/24 接入（CJ §4 只接 --self-test，部分通过谓词逐 case ok）；真实六分区复算执行线未跑记 SKIP、hashtree 仍 2/8、G-D5 未关闭，FEC/签名未验；回归 71 pass / 0 fail / 5 skip；静态/合成证据，非真机/KMI/恢复验证，探针 NO-GO 不变 |
| 阶段报告 V2 / 更新汇报稿 | `STAGE_REPORT_2026-12-24.md`（SHA256 `4dba5bdac9e96d7b65a05f761d7a668ba7f5ed47b082b977fb81079c27e5f53d`）、`docs/BRIEFING_2026-12-24_UPDATE.md`、`docs/BRIEFING_2026-12-24_MORNING.md` | 汇总口径（含不可宣称清单）；非独立证据 |
| 一致性审计/更正/路线图 | `docs/CONSISTENCY_AUDIT.md`、`docs/CORRECTIONS.md`、`docs/ROADMAP.md` | 静态审计；S0–S8 命名统一 |

### 入册边界（未入册/未关闭）

- 候选 ACK 内核（stock + fragment）symvers 与真实 CRC 对比：构建进行中，结果出来后另行追加，不在本节预称。
- RAM-only 探针、★ 备份采集、异地快照、ARB 设备侧、U1 本机等同、DDIC/本机双供身份：均未完成，相关结论不得升级。
- `firmware/` 专有原件与提取物仅本地留存索引，不进打包、不分发；备份仍同卷非异地。

### 面板身份回填（并行 CL 追加，2026-12-24）

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| 本机面板身份核对 | `docs/hardware/PANEL_IDENTITY_2026-12-24.md`（SHA256 `c5d0e477d9e832fa086f285cd072ecfbccb706be427732c25a6c48f08e254fcc`） | 已验证（本项目，本机只读采集 + 离线样本对照）：采集包 `../user/files/onyx-muse-collection-20261224.zip` SHA256 `33b999da3f7cddfeb0ed10bc5579e0f1739db50062074085d2e013e839dd8015`、包内证据 13/13 OK；`panel_name=mdss_dsi_o10u_42_02_0a_dsc_vid` + cell-id 长 13 + wp 长 8 B 三项同指 42 供；身份绑定建议 `panel_supplier=o10u_42_02_0a`、`panel_id=1`、`cell_id=<panel-cell-id>`，`touch_firmware=null`、`strap=null` |

- 取代关系：上方「入册边界」中「DDIC/本机双供身份：均未完成」拆分更新——**面板节点身份已完成**（42 供），DDIC、tm/csot 对应、触摸固件选择、strap 电平映射仍未完成；其余未关闭项（探针、★备份、异地、ARB 设备侧、U1）不变。
- 上限：`fps144` 计数不得宣称 144 Hz 模式；整分区 dtbo 哈希与样本文件哈希不可直接比对，U1 仍未证；Linux 面板/触摸功能验证仍为零，L0 冻结与探针 NO-GO 不变。换屏/换机/面板维修后本结论失效，须重采三字段。

### 追加 V3（2026-12-24 并行 DA：采集回填与专题证据入册，依审计 V3 V3-01）

> 本节 append-only，不改写上方历史行。哈希以 `前缀…` 登记为入册时点快照（并行线后续追加会使全文哈希漂移，引用时以文件当前 `sha256sum` 为准，勿把前缀当全文登记）；采集包与研究包为稳定文件，登记全文哈希。证据等级上限不变：离线样本/源码/合成证据不升级为本机功能验证，Linux/UEFI 本机运行验证仍为零，产物 UNVERIFIED 禁止刷写，探针 NO-GO。

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| 本机只读采集包整合 | `docs/evidence/DEVICE_COLLECTION_2026-12-24.md`（SHA256 前缀 `73f0eb18…`）；源包 `../user/files/onyx-muse-collection-20261224.zip` SHA256 `33b999da3f7cddfeb0ed10bc5579e0f1739db50062074085d2e013e839dd8015` | 用户设备实测（2026-12-24 11:39 快照，包内证据 13/13 哈希 OK）：槽 `_a`、同版本 `OS3.0.303.0.WOLCNXM`、补丁 `2026-03-01`、电量 74%（时变）、COW `none`（时变）、userdata 可用约 246.51 GiB（报告值）；启动链/敏感分区仅哈希，**哈希≠整镜像备份**，★备份/异地仍未满足 |
| super 块设备/metadata 实测 | 同上采集整合 §3 + `docs/hardware/SUPER_METADATA_2026-12-24.md`（前缀 `e2100ae4…`）、`docs/hardware/SUPER_CAUSE_2026-12-24.md`（前缀 `dac63960…`） | 本机实测+离线分析：块设备 11,811,160,064 B = 11.0 GiB 子项关闭；metadata 8,053,063,680 B = 7.5 GiB 为真实值，尾部 3.5 GiB 成因未知、禁用计入 Linux 空间；R-004 不整体关闭，旧「1.46 GiB 未分配/疑误读」作废 |
| vbmeta 哈希链 | `docs/recovery/VBMETA_CHAIN_2026-12-24.md`（前缀 `acdab89a…`） | 离线样本内部一致性：15 分区结构/RSA-4096/hash 描述符复算通过，hashtree super 外 2/8 根哈希+存储树逐字节吻合；≠ 设备信任根/ARB 已验，G-D5 部分关闭 |
| hashtree 剩余复算设计+检查器 | `docs/recovery/HASHTREE_REST_2026-12-24.md`（前缀 `9f1ded86…`）、`scripts/check-hashtree-super.py`（前缀 `f8418ed9…`） | 设计+主机侧工具：剩余 6/8（super 内）复算路径与 sparse 流式读实现落盘；未执行结果入册前不得宣称 hashtree 全过，FEC 不复算、PASS 不宣称 FEC 有效 |
| 固件需求侧闭包 | `docs/hardware/FIRMWARE_CLOSURE_2026-12-24.md`（前缀 `e16a691c…`）、`docs/hardware/VENDOR_SUPPLY_2026-12-24.md`（前缀 `88470ecb…`）、`docs/hardware/MDT_SEGMENTS_2026-12-24.md`（前缀 `347411f0…`） | 离线实测+契约设计：632 canonical .ko、369 文件名 token、已解包树 0 固件文件；`firmware/vendor-odm-manifest.tsv` 未落盘，供给侧未满足，不得宣称固件/分段闭包 |
| 硬件离线清单批 | `docs/hardware/GPU_OFFLINE_2026-12-24.md`（`d445e2c7…`）、`UFS_OFFLINE_2026-12-24.md`（`1edf6bcc…`）、`ADSP_CHAIN_2026-12-24.md`（`78081ffb…`）、`AUDIO_CHARGING_OFFLINE_2026-12-24.md`（`58425290…`）、`SENSORS_OFFLINE_2026-12-24.md`（`ac0ba0e4…`）、`INPUT_MISC_2026-12-24.md`（`7642896d…`）、`IR_LED_2026-12-24.md`（`00ade358…`）、`THERMAL_2026-12-24.md`（`f933ab07…`）、`RESERVED_MEM_2026-12-24.md`（`d486e063…`）、`USB_ROLE_PD_2026-12-24.md`（`bce36817…`）、`CAMERA_MODEM_EXCLUSION_2026-12-24.md`（`17bec44f…`）、`POWER_SUSPEND_2026-12-24.md`（`f4f10173…`） | 同版本样本离线解析/源码依据（U1 逐分区等同未证）：闭包/节点/参数登记，Linux 功能验证为零，L0 冻结不变，OUT 项不因专题完成自动入选 |
| Turnip/Gallium/Zink 源码核对 | `docs/hardware/TURNIP_ID_2026-12-24.md`（`9f34137a…`）、`GALLIUM_ID_2026-12-24.md`（`39a4f7e2…`）、`ZINK_ROUTE_2026-12-24.md`（`c2a29745…`）、`scripts/check-turnip-id.py`（自测 10/10） | Mesa 主线源码依据：裸 chip-id `0x44030000` 通配匹配 825、上游 Gallium 无 KGSL 后端、GL 维持 Zink→Turnip；pin 版须复核，运行时 chip_id/渲染零验证 |
| SecureBoot/SiPolicy/EFI 变量面 | `docs/boot-chain/SECUREBOOT_STRINGS_2026-12-24.md`（`2ea99aa7…`）、`SIPOLICY_CALLBACK_2026-12-24.md`（`7a3b8106…`）、`EFI_VARS_SURFACE_2026-12-24.md`（`ad67f3de…`）、`RAMOOPS_2026-12-24.md`（`b68f68f8…`）、`PROBE_MEDIA_2026-12-24.md`（`1c69688f…`）、`patches-draft/sipolicy-callback.md`（`a8c4df36…`，草案未构建） | 源码/二进制上下文依据：SecureBoot 字符串非启用证据；SiPolicy 删除回调 `=0` 仍注册、变量后端持久性未知、pstore 默认启用——RAM-only 零写入前提弱化，探针前须定版登记，NO-GO 不变 |
| 恢复演练/OTA 风险 | `docs/recovery/RECOVERY_DRILL_2026-12-24.md`（`e5e3fc86…`）、`docs/recovery/OTA_RISK_2026-12-24.md`（`2845eaa1…`） | 纸面演练+公开机制推导：官方包文件级 PASS、S1–S8 分支自洽，恢复骨干仍未成立；备份—探针窗口冻结 OTA，ARB/基线漂移登记 |
| NixOS/触摸设计与草案批 | `docs/nixos/STAGE1_WIRING_2026-12-24.md`、`KEY_INJECTION_2026-12-24.md`、`DROPBEAR_KEYS_2026-12-24.md`（dropbear ≥2025.87 版本门）、`FLAKE_RECHECK_2026-12-24.md`、`DESKTOP_UPDATE_2026-12-24.md`、`TOUCH_CALIBRATION_2026-12-24.md`、`TOUCH_DAEMON_2026-12-24.md`、`FRAME_REPLAY_2026-12-24.md`、`CALIBRATION_FIT_2026-12-24.md`、`nixos/` 草案本体与 `nixos/lib/onyx-contract-draft.md`、`nixos/power-policy-draft.md`、`nixos/overlays/mesa-onyx-draft.md` | 设计/草案：未求值未构建未上机，UNVERIFIED；公钥源文件未创建，真实帧格式/身份未定版 |
| 合成/静态工具批 | `scripts/check-evidence-hashes.py`、`l0-module-closure.py`（真实样本 L0 闭包 63 件）、`test-battery-guard-synthetic.py`（47/47）、`thp-decoder-synthetic.py`（34/34）、`test-touch-events-synthetic.py`（43/43）、`check-authorized-keys.py`（43/43）、`probe-evidence-pack.py`（13/13）、`calibration-fit.py`、`parse-dtbo-sensors.py`、`parse-dtbo-audio-charging.py`、`inventory-vendor-odm-audio.py`、`sparse-lp-extract.py` | 合成测试/主机侧只读工具（负例/变异实测能失败者已在各专题登记）；非真机/KMI/恢复证据，阈值/帧格式等待实测标定 |
| 汇报/审计 V3 | `docs/STAGE_REPORT_V3_2026-12-24.md`（`3a831b7f…`）、`docs/BRIEFING_V3_2026-12-24.md`（`ec77a017…`）、`docs/audit/CONSISTENCY_V3_2026-12-24.md`（`cd5badee…`）、`docs/UPSTREAM_DRAFT_2026-12-24.md`（`75e6f9e2…`，未发送） | 汇总/审计口径（含不可宣称清单与 V3-01..13）；非独立证据，引用带时点 |
| 研究包实测（修正上方指针） | `onyx-linux-research-2026-12-24.tar.gz` | OG 同步实测 12,509,121 B / 468 条目（OF/V18 快照 2026-12-24 22:07:30 Asia/Shanghai，NQ/V17 +27/-0，新增候选 KMI 产物 17 件、简报 V26/阶段 V25+V26、一致性 V22、KMI 候选/路线②/protected 三文档、LU CRC/MD5 文档、NY patch 草案与 NZ 检查脚本，解包校验 468/468 OK 见 `backups/2026-12-24-parallel-of/`，原子改名落盘），`onyx-linux-research-2026-12-24.tar.gz` SHA256 `0de5e8e04ac949e5868d49be4900e80406985d0a9fe0beafec9d5fe2f4cabf5b`；上一包 NQ/V17 11,687,061 B / 441 条目 SHA256 前缀 `201e4896…1276` 原件保留于 `backups/2026-12-24-parallel-nq/`，再上一包 MZ/V16 11,576,456 B / 429 条目 SHA256 前缀 `272fd0cc…67d8` 原件保留于 `backups/2026-12-24-parallel-mz/`，再上一包 LS/V15 11,523,076 B / 402 条目 SHA256 前缀 `8aef23df…dd73` 原件保留于 `backups/2026-12-24-parallel-ls/`，再上一包 JY/V14 11,305,289 B / 347 条目 SHA256 前缀 `5ba4e0bf…ff09` 原件保留于 `backups/2026-12-24-parallel-jy/`，再上一包 JH/V13 11,294,753 B / 337 条目 SHA256 前缀 `f0313338…ace9` 原件保留于 `backups/2026-12-24-parallel-jh/`，再上一包 IO/V12 11,280,999 B / 329 条目 SHA256 前缀 `2940ef89…35f85` 原件保留于 `backups/2026-12-24-parallel-io/`，再上一包 HX/V11 11,248,506 B / 324 条目 SHA256 前缀 `468ad3e5…29e98` 原件保留于 `backups/2026-12-24-parallel-hx/`，再上一包 HG/V10 11,176,820 B / 316 条目 SHA256 前缀 `d59e4ca9…cd20` 原件保留于 `backups/2026-12-24-parallel-hg/`，再上一包 GS/V9 11,214,391 B / 312 条目 SHA256 前缀 `cb676176…4157` 原件保留于 `backups/2026-12-24-parallel-gs/`，再上一包 GH/V8 11,184,943 B / 308 条目 SHA256 前缀 `9c8e914f…98d3` 原件保留于 `backups/2026-12-24-parallel-gh/`，再上一包 FT/V7 11,166,359 B / 304 条目 SHA256 前缀 `be2f9a7f…2965` 原件保留于 `backups/2026-12-24-parallel-ft/`，再上一包 FG/V6 11,138,127 B / 299 条目 SHA256 前缀 `3658d883…8100` 原件保留于 `backups/2026-12-24-parallel-fg/`，再上一包 EL/V5 11,069,813 B / 292 条目 SHA256 前缀 `e29ec4df…3554` 原件保留于 `backups/2026-12-24-parallel-el/`，再上一包 DO/V4 10,965,410 B / 265 条目 SHA256 前缀 `dced20bc…3daa` 原件保留于 `backups/2026-12-24-parallel-do/`，上方旧指针为历史时点，以本行实测+时点为准；同卷快照不满足异地门禁，专有 `firmware/` 不进包 |

- 取代关系：上方「入册边界」中「DDIC/本机双供身份未完成」已由 CL 段拆分更新（面板节点定版，其余未知）；本节再补：super 块设备子项关闭而 R-004 不整体关闭、vbmeta 链 G-D5 部分关闭、采集包静态项获基线值而时变项须探针当天复测。
- 仍未入册/未关闭：候选 ACK stock/fragment symvers 与 protected 两表交集（构建进行中，`artifacts/kmi-candidate-2026-12-24/` 审计时点为空，不得预称）；vendor/odm 与 WiFi/蓝牙供给 manifest；hashtree 剩余 6/8 执行结果；★备份整镜像/userdata 文件级/异地快照；ARB 设备侧、U1 逐分区字节等同、GPT 原始表项；SiPolicy/pstore/dropbear 版本门决策登记。探针 NO-GO、L0 冻结、UNVERIFIED 禁止刷写不变。
- 哈希绑定更正（DA，OG 同步）：`onyx-linux-research-2026-12-24.tar.gz` SHA256 `0de5e8e04ac949e5868d49be4900e80406985d0a9fe0beafec9d5fe2f4cabf5b`（与上表研究包行同一实测值，旧登记前缀 `201e4896…1276` 为 NQ/V17 包、再旧前缀 `272fd0cc…67d8` 为 MZ/V16 包、再旧前缀 `8aef23df…dd73` 为 LS/V15 包、再旧前缀 `5ba4e0bf…ff09` 为 JY/V14 包、再旧前缀 `f0313338…ace9` 为 JH/V13 包、再旧前缀 `2940ef89…35f85` 为 IO/V12 包、再旧前缀 `468ad3e5…29e98` 为 HX/V11 包、再旧前缀 `d59e4ca9…cd20` 为 HG/V10 包、再旧前缀 `cb676176…4157` 为 GS/V9 包、再旧前缀 `9c8e914f…98d3` 为 GH/V8 包、再旧前缀 `be2f9a7f…2965` 为 FT/V7 包、再旧前缀 `3658d883…8100` 为 FG/V6 包、再旧前缀 `e29ec4df…3554` 为 EL/V5 包、再旧前缀 `dced20bc…3daa` 为 DO/V4 包；本行使登记哈希可被 check-evidence-hashes.py 绑定复算；重打包后须同批更新本行）。

### 追加 DN（2026-12-24 并行 DN：证据哈希漂移同步）

> 本节 append-only；上方两处登记哈希按既有登记同步惯例更新
> （旧前缀行内保留），历史正文其余未改写。时点
> 2026-12-24 11:55 Asia/Shanghai。

- 漂移链：DA 实跑 47 PASS / 1 FAIL / 1 SKIP，FAIL 为
  `docs/ci/CI_STATIC_CHECKS.md` 登记 `b6324c63…` vs 实算
  `4da8fec7…`（DF 追加）；DF 已同步该登记。DN 开工复跑
  同为 47/1/1，FAIL 转移为 `scripts/run-static-checks.py`
  登记 `296e3f3e…`（DA 同步时点）vs 实算 `e16fb646…`
  （DF hashtree 五批 + DK media-scan 接线续改）。两项均为
  并行接线正常漂移，非篡改证据。
- DN 同步：`docs/ci/CI_STATIC_CHECKS.md` 追加 DN 节后
  SHA256 `c355a7c4…`，`scripts/run-static-checks.py`
  SHA256 `e16fb646…`，两处登记已更新（全文见上方 CI 节
  两行）；同步后复跑结果以 DN 汇报实测为准，SKIP-LARGE
  专有固件包未复算、不折入 PASS。
- 纪律：检查器逐条绑定全文哈希引用，末尾追加新登记不能
  消除旧登记 FAIL；后续并行接线再改脚本/CI 文档须收尾
  同批同步登记并复跑。哈希吻合只证登记与当前字节一致，
  非构建/启动/KMI/恢复/真机验证；候选 symvers/protected、
  供给 manifest、hashtree 6/8、★备份/异地、ARB/U1 未
  关闭项不变，探针 NO-GO、UNVERIFIED 禁止刷写不变。

### DJ calibration-fit 接线（2026-12-24 追加）

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| DJ calibration-fit 回归接线 | `scripts/run-static-checks.py`、`scripts/calibration-fit.py`（前缀 `baf6594a…`）、`docs/ci/CI_STATIC_CHECKS.md` | calibration-fit 自测 11/11 接入（只接 `--self-test`，谓词逐 case ok + `synthetic_only` 等级，部分通过/等级升级负例实测真 FAIL；超时放宽 300 s）；真实录制帧拟合未跑记 SKIP、不宣称标定参数/G3；接线首跑 72 pass / 1 fail / 6 skip（唯一 FAIL 为登记哈希漂移，已同批同步）；静态/合成证据，非真机/KMI/恢复验证，L0 触摸 OUT、探针 NO-GO 不变 |

### 追加 DY（2026-12-24 并行 DY：研究包哈希登记同步）

> 本节 append-only；上方两处研究包登记行按 DN 登记同步惯例更新
> （旧哈希以 `876089ce…8a43` 前缀行内保留，检查器逐条绑定全文
> 哈希、仅追加不能消除旧登记 FAIL），历史正文其余未改写。

- DO 重打包 V4：`onyx-linux-research-2026-12-24.tar.gz`
  10,965,410 B、265 条目（CK 245 条目 +20/-0），快照时点
  2026-12-24 11:56:31 Asia/Shanghai，SHA256 前缀 `dced20bc…3daa`（ES 同步时全文改前缀，避免旧登记绑定 FAIL；全文见 CHANGELOG DO 节）；
  DY 主机侧复算大小/哈希/条目数与 DO 登记逐字一致，
  同字节副本与 FILELIST/SHA256SUMS/VERIFY（解包 265/265 OK）
  在 `backups/2026-12-24-parallel-do/`。
- 口径不变：`firmware/` 专有内容整体排除（仅 5 个元数据文件）、
  research clone/ACK 构建树/backups 不入包；同卷快照不满足
  异地门禁，快照后并行新文件不在包内，包内 artifacts 仍
  UNVERIFIED 禁止刷写。哈希吻合只证登记与当前字节一致，
  非构建/KMI/恢复/真机验证；探针 NO-GO 不变。
- 同期漂移（非 DY 范围、未竞写）：DY 开工复跑
  check-evidence-hashes.py 为 45 PASS / 3 FAIL / 1 SKIP，
  其中研究包旧登记 1 项由本线同步，另 2 项为并行接线续改
  `docs/ci/CI_STATIC_CHECKS.md` 与 `scripts/run-static-checks.py`
  的登记漂移，待相应接线线收尾同批同步；SKIP-LARGE 专有
  固件包未复算、不折入 PASS。
- DY 收尾复跑：研究包登记同步后 check-evidence-hashes.py
  实跑 48 PASS / 0 FAIL / 1 SKIP（SKIP-LARGE 专有固件包未
  复算、不折入 PASS）；开工时另 2 项并行接线漂移已由同期
  并行线同步，不再待办。后续重打包/接线仍须同批同步登记。

### 追加 DR（2026-12-24 并行 DR：OTA 解析器接回归 + 参考名单）

> 本节 append-only；上方 CI 文档登记哈希按既有登记同步
> 惯例更新（旧前缀行内保留），历史正文其余未改写。
> 时点 2026-12-24 11:59 Asia/Shanghai。

- DI `scripts/parse-ota-payload.py` SHA256 `db98641b03dd9010e1660b0e787727c5261a4ed0bf155d0da5a16f9a621a6b3b`，
  `--self-test` 22/22 已接入 `run-static-checks.py`
  （`check_ota_payload()`，DR 接线时点脚本 SHA256
  `3e7b9a30…`；其后并行接线续改的登记漂移由相应线
  收尾同步）。合成夹具证据：manifest 解码/样本资格/
  W1–W4 分类/reference diff 逻辑；无真实 OTA 样本
  解析，签名恒不验，L-006/PL-04 未关闭。
- DC §4 参考名单备齐于 `docs/recovery/ota-reference/`
  （README SHA256 `8c708e7d…`）：Fastboot images stem
  98 项（`22aa6b69…`，stem 非分区名）、vbmeta 链
  15 分区（`e4e92f59…`，不含容器本身）、super 逻辑
  去槽 8 名（`e25d6327…`）；源自同版本官方样本
  `OS3.0.303.0.WOLCNXM`，名单完整性（条数/排序唯一/
  交集/负对照）已接入回归，缺失/漂移记 FAIL。
  样本 ≠ 本机等同（U1 未证），真实样本解析记 SKIP。
- 接线首跑 74 pass / 1 fail / 7 skip（唯一 FAIL 为
  当时证据哈希登记漂移，同期同步后证据哈希
  48 PASS / 0 FAIL / 1 SKIP）；本节与 CI DR 节追加后
  复跑结果以 DR 汇报实测为准，SKIP-LARGE 专有固件包
  未复算、不折入 PASS。哈希吻合只证登记与当前字节
  一致，非 OTA 写入集/构建/启动/KMI/恢复/真机验证；
  探针 NO-GO、UNVERIFIED 禁止刷写不变。

### 追加 EJ（2026-12-24 并行 EJ：官改系统口径证据登记）

> 本节 append-only；上方历史正文未改写。主机侧登记
> only，未碰设备。时点 2026-12-24 11:59 Asia/Shanghai
> 用户补充，EJ 回填共享看板。

- 证据等级：**用户自述（用户事实）**。用户说明当前
  为官改系统、只修改很少、底层与官方通用，并推测
  super 7.5 GiB 声明域源于此；成因句带「可能」，
  不确认具体打包者、工具或刷入环节，不是设备实测。
- 专题登记：`docs/hardware/SUPER_CAUSE_2026-12-24.md` §8 SHA256 `7e1ff98b423edc81b9beab55a5a8713aa7684cbd80bf4df9236622fa20d247d3`；
  `docs/hardware/SUPER_METADATA_2026-12-24.md` §8 SHA256 `1bde04880c723fc14c3f24ec89059846d05a84b534e3f89c2010dfbbb6a1602c`。
- 判读：super 成因最可信解释为官改制作/刷入重建
  LP metadata（形态 + 自述双支撑），成因排查降为
  可选；官方同版本样本基线维持。不证明 U1 逐字节
  等同，不解除尾部禁用（R-066）、OTA 单独评估、
  ★备份/异地门禁；R-004 不整体关闭（GPT/PL-02
  仍缺），探针 NO-GO、UNVERIFIED 禁刷不变。

### ED materializer 接线（2026-12-24 追加）

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| ED materializer 回归接线 | `scripts/run-static-checks.py`、`scripts/materialize-staging-login.py`（前缀 `f5c3a994…`）、`docs/ci/CI_STATIC_CHECKS.md` | materializer 自测 26/26 + 仓内 T1 模板 `--check-only` CHECK_PASS（六条契约条目/模式谓词）接入（DL §3.3 只接自测与 check-only，真实组装不进回归；部分通过/摘要造假/verdict 降级/模式漂移/红线条目负例实测真 FAIL）；接线首跑 76 pass / 1 fail / 7 skip（唯一 FAIL 为登记哈希漂移，已同批同步）；静态/合成证据，非 dropbear 登录/真机/KMI/恢复验证，空钥 fail-closed、探针 NO-GO 不变 |

### 追加 EB（2026-12-24 并行 EB：全套回归复跑确认）

> 本节 append-only；上方 CI 文档登记哈希按 DN 登记同步
> 惯例更新（旧前缀行内保留），历史正文其余未改写。
> 时点 2026-12-24 11:59 Asia/Shanghai（EB 复跑启动）。

- EB 全套复跑 `scripts/run-static-checks.py`（脚本
  SHA256 前缀 `3e7b9a30…`，约 112 s，rc=0）：
  **75 pass / 0 fail / 7 skip**（total 82），相对链接
  647 条 0 断裂，证据哈希 48 PASS / 0 FAIL / 1 SKIP
  （SKIP-LARGE 专有固件包未复算、不折入 PASS）。
- 71 口径结论：DF 时点 71/0/5 成立但已被 DK/DJ/DR
  接线合法推进，EB 时点现行口径 75/0/7，与 DR 节
  预期吻合；71 不得再作现行总数引用。EB 后并行
  接线继续增减 record，以其收尾复跑为准。7 项 SKIP
  为 nix/qemu 环境缺失、固件包未复算、mdt 真实供给、
  hashtree 真实六分区、calibration 真实帧、OTA
  真实样本未备，明细见 CI 文档 EB 节。
- 哈希吻合/静态 PASS 只证登记与当前字节一致及合成
  逻辑自洽，非构建/启动/KMI/恢复/真机验证；
  hashtree 2/8、供给/OTA 真实样本、候选
  symvers/protected、★备份/异地未关闭，探针 NO-GO、
  UNVERIFIED 禁止刷写不变。

### 追加 EG（2026-12-24 并行 EG：reserved dtbo 接回归/判据登记）

> 本节 append-only；上方 CI 文档与回归脚本登记哈希按 DN
> 登记同步惯例更新（旧前缀行内保留），历史正文其余未改写。

- CY 判据机检化：`scripts/parse-dtbo-reserved.py`（SHA256 `22c273b0ee99cf6a751f5fe38b9ff2c825cb7d2749828d89a96c583794e59e0e`，
  CY 时点 `717dd118…`）新增 `--check-criteria`
  （14 项：样本同一性 2 + 覆盖/目标 3 + 三处修正 4 +
  负对照/缺席 3 + 引用/布局 2，登记于
  `docs/hardware/RESERVED_DTBO_2026-12-24.md`（SHA256 `8209fc50b74c7b6a3d6e2e73e2aa996ef0a7c33bbfd23ea22e7ccbe73def27ab`）§6
  与 `--self-test` 9/9（合成 142-fragment dtbo，
  变异负例实测真 FAIL）；默认扫描输出与扩展前逐字节
  一致（合成夹具）。
- 回归接线：`reserved-dtbo:self-test` PASS +
  `reserved-dtbo:real-sample-criteria` SKIP（专有
  dtbo.img 不进研究包，真实判据未复跑、不宣称 CY
  布局已复验）；接线首跑 77 pass / 1 fail / 8 skip
  （唯一 FAIL 为登记哈希漂移，同批同步后复跑以 EG
  汇报实测为准）。合成/静态证据，非运行时
  FDT/overlay 合并/KMI/真机验证，探针 NO-GO、
  UNVERIFIED 禁止刷写不变。

### 追加 DV（2026-12-24 并行 DV：回归漂移收尾同步）

> 本节 append-only；上方两处登记哈希按 DN 登记同步
> 惯例更新（旧前缀行内保留），历史正文其余未改写。
> 时点 2026-12-24 12:03 Asia/Shanghai。

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| DK media-scan 回归接线（补记） | `scripts/run-static-checks.py`、`scripts/scan-probe-media.py`（前缀 `3165de85…`）、`docs/ci/CI_STATIC_CHECKS.md` DV 节 | media-scan 自测 38/38 接入（只接合成介质 self-test，谓词摘要/PASS 行数/零 FAIL，部分通过/摘要造假负例实测真 FAIL）；真实探针日 manifest 不进回归；名称/路径规则不做内容嗅探、不替代 M-X6/M-P1/M-P2/M-P5 门禁、不产生探针授权；静态/合成证据，P-05M/探针 NO-GO 不变 |

- 漂移链：DV 开工证据哈希 46 PASS / 2 FAIL / 1 SKIP
  （DJ 接线脚本漂移 + DO 研究包 V4 tar 漂移），同期
  DJ/DY/DR/ED/EB 已逐项同步；DV 复核时点 50 PASS /
  1 FAIL / 1 SKIP，唯一 FAIL 为同期新接线续改
  `scripts/run-static-checks.py`（登记 `9807139a…`
  vs 实算 `309ab39b…`）。DV 同步：CI 文档 DV 节
  追加后 SHA256 `38685bd4…`、脚本 SHA256
  `309ab39b…`，两处登记已更新（全文见上方 CI 节
  两行）；同步后复跑结果以 DV 汇报实测为准，
  SKIP-LARGE 专有固件包未复算、不折入 PASS。
- 口径：EB 时点全套 75 pass / 0 fail / 7 skip 为
  已实跑确认口径，其后接线增减 record 以收尾复跑
  时点为准。哈希吻合只证登记与当前字节一致，非
  构建/启动/KMI/恢复/真机验证；候选
  symvers/protected、供给 manifest、hashtree 6/8、
  ★备份/异地、ARB/U1 未关闭，探针 NO-GO、
  UNVERIFIED 禁止刷写不变。

### 追加 EH（2026-12-24 并行 EH：thermal dtbo 接回归 + battery-guard 阈值登记）

> 本节 append-only；上方 CI 文档登记哈希按 DN 登记同步
> 惯例更新（旧前缀行内保留），历史正文其余未改写。
> 时点 2026-12-24 12:04 Asia/Shanghai 前后。

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| EH thermal-dtbo 回归接线 | `scripts/parse-dtbo-thermal.py`（SHA256 `a2459d765bcc6323cbbc15df35ec6a242bf81fd1f67ffc4b3a524cfece59615f`）、`scripts/run-static-checks.py`、`docs/ci/CI_STATIC_CHECKS.md` EH 节 | 新增 `--self-test` 11/11 合成夹具（batt_therm 1860/charger_therm 1865 分离、125000 占位 trip 无 cooling、fixup/本地 phandle 解析、skin 负搜索；变异副本 10/11 真 FAIL）接入回归，真实专有样本记 SKIP、CV 离线 23 新区口径不变；合成证据，非区可读/标定/cooling/真机验证 |
| EH battery-guard 阈值登记 | `docs/hardware/BATTERY_GUARD_THRESHOLDS_2026-12-24.md`（SHA256 `dec753d14529c3bceb5aeba979201df818ba1105164f9e1d3cc2f0e4f9a34f4a`）、`scripts/test-battery-guard-synthetic.py` | 锚点 3350 mV/JEITA 48/55 °C、占位 45/50 °C 与 3450/3600 mV、125 °C 禁止混用、charge_full 禁止标定收成一表，回归校验登记与模型常量一致；登记非标定，G-C2/G-C3 未关闭、合成 47/47 不变 |

- 接线首跑 79 pass / 1 fail / 9 skip（相对链接 701 条
  0 断裂，含同期 EG reserved-dtbo 接线；唯一 FAIL 为
  证据哈希登记漂移）。本节与 CI EH 节追加、登记同步
  后复跑结果以 EH 汇报实测为准；研究包 tar 与他线
  登记漂移非 EH 范围、未竞写。哈希吻合只证登记与
  当前字节一致，非构建/启动/KMI/恢复/真机验证；
  探针 NO-GO、UNVERIFIED 禁止刷写不变。

### 追加 ES（2026-12-24 并行 ES：研究包 V5 登记同步）

> 本节 append-only；上方两处研究包登记行按 DN/DY 登记同步惯例更新
> （旧哈希以 `dced20bc…3daa` 前缀行内保留，检查器逐条绑定全文
> 哈希、仅追加不能消除旧登记 FAIL），历史正文其余未改写（DY 节旧全文哈希同批改前缀保留）。

- EL 重打包 V5：`onyx-linux-research-2026-12-24.tar.gz`
  11,069,813 B、292 条目（DO/V4 265 条目 +27/-0），快照时点
  2026-12-24 12:02:56 Asia/Shanghai，`onyx-linux-research-2026-12-24.tar.gz` SHA256 `e29ec4df…3554`；
  ES 主机侧复算大小/哈希/条目数与 EL 登记逐字一致，根目录包与
  `backups/2026-12-24-parallel-el/` 同字节副本 `cmp` 一致，
  该目录含 FILELIST/SHA256SUMS/VERIFY（解包 292/292 OK）。
- 口径不变：`firmware/` 专有内容整体排除（仅 5 个元数据文件）、
  research clone/ACK 构建树/backups 不入包，候选目录快照时仍空、
  无 symvers 入包不宣称 KMI；同卷快照不满足异地门禁，快照后
  并行新文件不在包内，包内 artifacts 仍 UNVERIFIED 禁止刷写。
  哈希吻合只证登记与当前字节一致，非构建/KMI/恢复/真机验证；
  探针 NO-GO 不变。ES 收尾复跑结果以 ES 汇报实测为准。

### 追加 EV（2026-12-24 并行 EV：证据登记漂移收尾同步）

> 本节 append-only；EV 未改写历史正文、未竞写同期
> EH/ES 的登记行。主机侧，未碰设备。时点
> 2026-12-24 12:05 Asia/Shanghai 前后。

- 漂移链实测：EV 开工复跑 `scripts/check-evidence-hashes.py`
  为 51 PASS / 2 FAIL / 1 SKIP，两 FAIL 分别为
  `docs/ci/CI_STATIC_CHECKS.md` 登记 `3dd254d2…` vs
  实算 `dd127c4c…`（EH 追加后）与研究包登记
  `dced20bc…` vs 实算 `e29ec4df…`（EL 重打包 V5 后）；
  同期 EH/ES 同批同步两处登记后，EV 复核一度为
  55 PASS / 1 FAIL / 1 SKIP，唯一 FAIL 为 DY 节旧研究包
  全文哈希仍绑定当前包，ES 同批改前缀保留后消除。
- 收尾复跑（2026-12-24 12:05:23 Asia/Shanghai）：
  **55 PASS / 0 FAIL / 1 SKIP**（total 56，rc=0）；
  唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入
  PASS。现行登记与实算逐字一致：
  `docs/ci/CI_STATIC_CHECKS.md` SHA256 `dd127c4c…`（EV 时点，EU 追加后登记见上方 CI 行）、
  `scripts/run-static-checks.py` SHA256 `192962bc…f7eb`（KT 接线后更新，MC 改前缀保留解绑历史全文哈希），旧登记 `309ab39b…65be` 为 EG 同步时点）、
  `onyx-linux-research-2026-12-24.tar.gz` SHA256 `e29ec4df…3554`
  （11,069,813 B / 292 条目，EL 快照
  2026-12-24 12:02:56 Asia/Shanghai）。
- 口径不变：哈希吻合只证登记与当前字节一致，非
  构建/启动/KMI/恢复/真机验证；后续接线、重打包或
  文档追加仍须同批同步登记（R-072 不因本时点
  PASS 关闭）；候选 symvers/protected、供给 manifest、
  hashtree 6/8、★备份/异地、ARB/U1 未关闭，探针
  NO-GO、UNVERIFIED 禁止刷写不变。

- EV 补记（2026-12-24 12:06 Asia/Shanghai 前后）：
  上节收尾后同期 FB 追加 `DRIVER_MATRIX.md` §8，
  登记一度漂移为 54 PASS / 1 FAIL / 1 SKIP
  （登记 `8cf9aaa9…` vs 实算 `7c816ca2…`）；EV 已按
  DN 登记同步惯例更新上方驱动矩阵登记行（旧前缀
  行内保留），`DRIVER_MATRIX.md` SHA256 前缀 `7c816ca2…b58d`（EV 时点全文，GA 同步改前缀保留，现行登记见上方驱动矩阵行）。
  同步后复跑结果以 EV 汇报实测为准；并行续改仍可
  再次漂移，R-072 不关闭，探针 NO-GO 不变。

### 追加 EU（2026-12-24 并行 EU：全套回归复跑确认）

> 本节 append-only；上方 CI 文档登记哈希按 DN 登记同步
> 惯例更新（旧前缀行内保留，EV 节旧全文哈希同批改
> 前缀保留），历史正文其余未改写。主机侧，未碰设备。
> 时点 2026-12-24 12:04–12:06 Asia/Shanghai。

- EU 首跑 `scripts/run-static-checks.py`（脚本 SHA256
  前缀 `309ab39b…`，约 112 s，rc=1）：**79 pass /
  1 fail / 9 skip**（total 89），相对链接 843 条
  0 断裂；唯一 FAIL 为证据哈希登记漂移（当时
  51 PASS / 2 FAIL / 1 SKIP），同期 EH/ES/EV 同步后
  证据哈希单跑 55 PASS / 0 FAIL / 1 SKIP
  （SKIP-LARGE 专有固件包未复算、不折入 PASS）。
- 77 口径结论：ED 时点预期 77/0/7 成立但已被 EG
  reserved-dtbo（+1 PASS +1 SKIP）与 EH thermal-dtbo
  + threshold-registry（+2 PASS +1 SKIP）合法推进，
  77 不得再作现行总数引用；现行预期
  **80 pass / 0 fail / 9 skip**（total 89），本节与
  CI EU 节追加、登记同步后复跑结果以 EU 汇报
  实测为准。9 项 SKIP 明细见 CI 文档 EU 节。
- 哈希吻合/静态 PASS 只证登记与当前字节一致及合成
  逻辑自洽，非构建/启动/KMI/恢复/真机验证；
  hashtree 2/8、供给/OTA 真实样本、候选
  symvers/protected、★备份/异地未关闭，探针 NO-GO、
  UNVERIFIED 禁止刷写不变。

### 追加 FF（2026-12-24 并行 FF：证据登记漂移收尾同步 2）

> 本节 append-only；FF 未改写历史正文、未竞写同期
> EU 的登记行。主机侧，未碰设备。时点
> 2026-12-24 12:07 Asia/Shanghai 前后。

- 漂移链实测：FF 开工复跑（2026-12-24 12:06:39
  Asia/Shanghai）`scripts/check-evidence-hashes.py`
  为 54 PASS / 1 FAIL / 1 SKIP，唯一 FAIL 为
  `docs/ci/CI_STATIC_CHECKS.md` 登记 `dd127c4c…` vs
  实算 `cbdd3216…`（EU 全套回归复跑节追加后）；
  同期 EU 已按 DN 登记同步惯例同批更新上方 CI
  登记行（旧前缀行内保留）并将 EV 节旧全文哈希
  改前缀保留，FF 复核时漂移已消除、无需再改登记行。
- FF 复核（2026-12-24 12:07 Asia/Shanghai 前后）：
  **55 PASS / 0 FAIL / 1 SKIP**（total 56，rc=0）；
  唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入
  PASS。现行登记与实算一致（前缀）：CI 文档
  `cbdd3216…`、回归脚本 `309ab39b…`、驱动矩阵
  `7c816ca2…`、研究包 V5 `e29ec4df…`
  （11,069,813 B / 292 条目）。本节追加后复跑结果
  以 FF 汇报实测为准。
- 口径不变：哈希吻合只证登记与当前字节一致，非
  构建/启动/KMI/恢复/真机验证；后续接线、重打包或
  文档追加仍须同批同步登记（R-072 不因本时点
  PASS 关闭）；候选 symvers/protected、供给 manifest、
  hashtree 仍 2/8、★备份/异地、ARB/U1 未关闭，探针
  NO-GO、UNVERIFIED 禁止刷写不变。

- FF 补记（2026-12-24 12:07 Asia/Shanghai 前后）：
  上节追加后同期 FG 重打包研究包 V6（快照
  2026-12-24 12:07:03 Asia/Shanghai，11,138,127 B /
  299 条目，EL/V5 +7/-0，解包校验 299/299 OK 见
  `backups/2026-12-24-parallel-fg/`），登记一度漂移为
  54 PASS / 1 FAIL / 1 SKIP（登记 `e29ec4df…` vs
  实算 `3658d883…`）；FF 已按 DN 登记同步惯例更新
  上方两处研究包登记行（旧 EL/V5 前缀行内保留，
  ES/EV 节旧全文哈希改前缀保留），并 append-only
  同步 RESEARCH_INDEX 现行指针与 CHANGELOG 补记。
  同步后复跑结果以 FF 汇报实测为准；同卷快照不
  满足异地门禁，专有 `firmware/` 不进包，候选目录
  快照时仍空不宣称 KMI，并行续改仍可再次漂移，
  R-072 不关闭，探针 NO-GO 不变。

### DT 全套静态回归复跑（2026-12-24 追加）

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| DT 全套回归复跑 | `scripts/run-static-checks.py`（SHA256 `309ab39b…65be`）、`docs/ci/CI_STATIC_CHECKS.md`（DT 节，追加后 SHA256 前缀 `0120040d…`，全文登记见上方 CI 行） | 主机侧静态/合成回归两跑（2026-12-24 12:03:52 与 12:05:51 Asia/Shanghai 启动，约 105 s / 110 s，rc=1）：均为 79 pass / 1 fail / 9 skip（total 89），相对链接 815 / 882 条 0 断裂；唯一 FAIL 为证据哈希登记漂移（首跑 50/3/1、二跑 54/1/1，SKIP-LARGE 专有固件包未复算），同期线同步后单跑复核两次均为 55 PASS / 0 FAIL / 1 SKIP。EU 预期 80/0/9 与 record 构成吻合但 DT 全套内未实跑达成，不引作实跑结果；静态/合成证据，非真机/KMI/恢复验证，探针 NO-GO 不变 |

- FF 补记 2（2026-12-24 12:08 Asia/Shanghai 前后）：
  FG 同步后同期 DT 追加 CI 文档，登记一度漂移为
  54 PASS / 1 FAIL / 1 SKIP（登记 `cbdd3216…` vs
  实算 `0120040d…`）；同期 DT 已同批同步上方 CI
  登记行（旧前缀保留），FF 复核（12:08:31
  Asia/Shanghai）**55 PASS / 0 FAIL / 1 SKIP**
  （total 56，唯一 SKIP 为 SKIP-LARGE 未复算）。
  FF 未竞写 DT 登记行；并行续改仍可再次漂移，
  R-072 不关闭，探针 NO-GO 不变。

### 追加 FL（2026-12-24 并行 FL：研究包 V6 登记同步复核）

> 本节 append-only；FL 未改写历史正文。主机侧，未碰设备。
> 时点 2026-12-24 12:08 Asia/Shanghai 前后。

- 同步对象 FG 研究包 V6：`onyx-linux-research-2026-12-24.tar.gz`
  11,138,127 B / 299 条目，SHA256 前缀 `3658d883…8100`
  （FG 快照 2026-12-24 12:07:03 Asia/Shanghai，EL/V5
  292 条目 +7/-0，解包校验 299/299 OK 见
  `backups/2026-12-24-parallel-fg/`）。FL 复算大小/条目/
  哈希与 FG 登记一致，根目录包与备份副本 `cmp`
  逐字节一致。
- 登记状态：同期 FF 已先行同步上方两处研究包登记行
  至 V6 全文哈希（旧 EL/V5 前缀 `e29ec4df…3554` 行内
  保留），并 append-only 同步 RESEARCH_INDEX 现行指针
  与 CHANGELOG；FL 复核无须再改登记行，未竞写。
  FL 复跑 `scripts/check-evidence-hashes.py`：
  **55 PASS / 0 FAIL / 1 SKIP**（total 56，rc=0；唯一
  SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS），
  其中研究包登记行实测 PASS。复跑期间一度出现的
  CI 文档登记漂移已由同期 DT 同批同步消除。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件）；快照后并行新文件不在
  包内；候选目录快照时仍空、无 symvers 不宣称 KMI，
  `firmware/vendor-odm-manifest.tsv` 仍不存在供给未
  闭包；包内 artifacts UNVERIFIED 禁止刷写；哈希吻合
  非构建/KMI/恢复/真机验证，R-072 不关闭，探针
  NO-GO 不变。

### 追加 GA（2026-12-24 并行 GA：证据登记漂移收尾同步 V6）

> 本节 append-only；上方驱动矩阵与研究包两处登记行按 DN
> 登记同步惯例更新（旧前缀行内保留，EV 节旧全文哈希同批
> 改前缀保留），历史正文其余未改写。主机侧，未碰设备。
> 时点 2026-12-24 12:10 Asia/Shanghai 前后。

- GA 开工实跑 `scripts/check-evidence-hashes.py`：
  **53 PASS / 2 FAIL / 1 SKIP**（total 56，rc=1）。
  FAIL 一：`DRIVER_MATRIX.md` 登记 `7c816ca2…` vs
  实算 `5e71e955…`（FS §9 V5 现行口径追加，330→360 行）；
  FAIL 二：`onyx-linux-research-2026-12-24.tar.gz` 登记
  `3658d883…` vs 实算 `be2f9a7f…`（FT 重打包 V7，
  快照 2026-12-24 12:10:04 Asia/Shanghai，11,166,359 B /
  304 条目，FG/V6 +5/-0，解包校验 304/304 OK，
  根目录包与 `backups/2026-12-24-parallel-ft/` 副本
  `cmp` 逐字节一致，GA 复算大小/条目/哈希一致）。
- GA 已同步上方三处登记（驱动矩阵行、研究包行、哈希
  绑定行；旧 FG/V6 前缀 `3658d883…8100` 与 §8 前缀
  `7c816ca2…b58d` 行内保留），并 append-only 同步
  RESEARCH_INDEX 现行指针与 CHANGELOG GA 节。同步后
  复跑结果以 GA 汇报实测为准；唯一 SKIP 为专有固件包
  SKIP-LARGE 未复算、不折入 PASS。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件）；快照后并行新文件不在
  包内；`artifacts/kmi-candidate-2026-12-24/` GA 实查
  仍为空、无 symvers 不宣称 KMI，
  `firmware/vendor-odm-manifest.tsv` 仍不存在供给未
  闭包，hashtree 仍 2/8（执行中未预称）；包内 artifacts
  UNVERIFIED 禁止刷写；哈希吻合非构建/KMI/恢复/真机
  验证，R-072 不因本时点 PASS 关闭（并行续改仍可再
  漂移，引用须带时点），探针 NO-GO 不变。

### 追加 GC（2026-12-24 并行 GC：研究包 V7 登记同步复核）

> 本节 append-only；GC 未改写历史正文、未竞写登记行。
> 主机侧，未碰设备。时点 2026-12-24 12:11 Asia/Shanghai 前后。

- 同步对象 FT 研究包 V7：`onyx-linux-research-2026-12-24.tar.gz`
  11,166,359 B / 304 条目，SHA256 前缀 `be2f9a7f…2965`
  （FT 快照 2026-12-24 12:10:04 Asia/Shanghai，FG/V6
  299 条目 +5/-0，新增简报 V5/V6、阶段报告 V5、一致性
  V5、vendor/odm 音频清单，删除 0，解包校验 304/304 OK
  见 `backups/2026-12-24-parallel-ft/`）。GC 独立复算
  大小/条目/哈希与 FT 登记一致，根目录包与备份副本
  `cmp` 逐字节一致。
- 登记状态：同期 GA 已先行同步上方研究包行与哈希绑定行
  至 V7 全文哈希（旧 FG/V6 前缀 `3658d883…8100` 行内
  保留），并 append-only 同步 RESEARCH_INDEX 现行指针与
  CHANGELOG GA 节；GC 复核无须再改登记行，未竞写。
  GC 复跑 `scripts/check-evidence-hashes.py`：
  **55 PASS / 0 FAIL / 1 SKIP**（total 56，rc=0；唯一
  SKIP 为专有固件包 SKIP-LARGE 未复算、不折入 PASS），
  其中研究包登记行实测 PASS。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件）；快照后并行新文件不在
  包内；`artifacts/kmi-candidate-2026-12-24/` GC 实查
  仍为空、无 symvers 不宣称 KMI，
  `firmware/vendor-odm-manifest.tsv` 仍不存在供给未
  闭包，hashtree 仍 2/8（执行中未预称）；包内 artifacts
  UNVERIFIED 禁止刷写；哈希吻合非构建/KMI/恢复/真机
  验证，R-072 不因本时点 PASS 关闭（并行续改仍可再
  漂移，引用须带时点），探针 NO-GO 不变。

### 追加 FH（2026-12-24 并行 FH：全套回归复跑确认 80 口径）

> 本节 append-only；上方 CI 文档登记哈希按 DN 登记同步
> 惯例更新（旧前缀行内保留），历史正文其余未改写。
> 主机侧，未碰设备。时点 2026-12-24 12:08–12:11
> Asia/Shanghai。

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| FH 全套回归复跑 | `scripts/run-static-checks.py`（SHA256 `309ab39b…65be`）、`docs/ci/CI_STATIC_CHECKS.md`（FH 节，追加后 SHA256 前缀 `b674a8fb…`，全文登记见上方 CI 行） | 主机侧静态/合成回归（2026-12-24 12:08:30 Asia/Shanghai 启动，约 127 s，rc=0）：**80 pass / 0 fail / 9 skip**（total 89），相对链接 962 条 0 断裂，`evidence-hashes` 在该跑内 PASS（55 PASS / 0 FAIL / 1 SKIP，SKIP-LARGE 专有固件包未复算）；EU 预期 80/0/9 全套内实跑达成，与同期 DT 三跑互相印证；静态/合成证据，非真机/KMI/恢复验证，探针 NO-GO 不变 |

- FH 开工时证据哈希 54 PASS / 1 FAIL / 1 SKIP
  （FG 重打包 V6 后研究包登记漂移），同期 FF 同步
  后转 55/0/1，FH 未竞写该登记行；9 项 SKIP 明细
  见 CI 文档 FH 节，均为环境缺失或真实样本/供给
  未备，不记 PASS。
- 本节与 CI FH 节追加、CI 登记同步后证据哈希复跑
  结果以 FH 汇报实测为准；并行接线/文档/重打包
  续改仍可再次漂移，引用总数须带时点，R-072
  不关闭。哈希吻合/静态 PASS 只证登记与当前字节
  一致及合成逻辑自洽，非构建/启动/KMI/恢复/真机
  验证；hashtree 2/8、供给/OTA 真实样本、候选
  symvers/protected、★备份/异地未关闭，探针 NO-GO、
  UNVERIFIED 禁止刷写不变。

### 追加 FU（2026-12-24 并行 FU：全套回归复跑 V5）

> 本节 append-only；上方 CI 文档登记哈希按 DN 登记同步
> 惯例更新（旧前缀行内保留），历史正文其余未改写。
> 主机侧，未碰设备。时点 2026-12-24 12:09–12:12
> Asia/Shanghai。

| 证据 | 位置 | 等级 / 关键值 |
|---|---|---|
| FU 全套回归复跑 V5 | `scripts/run-static-checks.py`（SHA256 `309ab39b…65be`）、`docs/ci/CI_STATIC_CHECKS.md`（FU 节，追加后 SHA256 前缀 `73578319…`，全文登记见上方 CI 行） | 主机侧静态/合成回归（2026-12-24 12:09:41 Asia/Shanghai 启动，约 109 s，rc=0）：**80 pass / 0 fail / 9 skip**（total 89），相对链接 970 条 0 断裂，`evidence-hashes` 在该跑内 PASS（55 PASS / 0 FAIL / 1 SKIP，SKIP-LARGE 专有固件包未复算）；与 DT 三跑、FH 独立跑互相印证，链接条数差为并行文档追加时点差；静态/合成证据，非真机/KMI/恢复验证，探针 NO-GO 不变 |

- 9 项 SKIP 明细见 CI 文档 FU 节，均为环境缺失或
  真实样本/供给未备，不记 PASS；FU 实查候选目录
  仍为空、供给 manifest 仍不存在，不预称 KMI/
  供给闭包。
- 本节与 CI FU 节追加、CI 登记同步后证据哈希
  复跑结果以 FU 汇报实测为准；并行接线/文档/
  重打包续改仍可再次漂移，引用总数须带时点，
  R-072 不关闭。哈希吻合/静态 PASS 只证登记与
  当前字节一致及合成逻辑自洽，非构建/启动/KMI/
  恢复/真机验证；hashtree 2/8、供给/OTA 真实
  样本、候选 symvers/protected、★备份/异地
  未关闭，探针 NO-GO、UNVERIFIED 禁止刷写不变。

- EU 补记（2026-12-24 12:09–12:12 Asia/Shanghai）：
  EU 二跑（12:07:16 启动，rc=1）79 pass / 1 fail /
  9 skip，唯一 FAIL 为证据哈希登记漂移（54/1/1，
  链接 925 条 0 断裂）；三跑（12:09:36 启动，
  约 128 s，rc=0）**80 pass / 0 fail / 9 skip**
  （total 89），相对链接 970 条 0 断裂，
  `evidence-hashes` 在该跑内 PASS（55 PASS /
  0 FAIL / 1 SKIP，SKIP-LARGE 未复算）。77 口径
  确认已被 EG/EH 合法推进取代，现行时点口径
  80/0/9 实跑达成，与 DT 三跑、FH、FU 互相印证。
  本补记与 CI EU 补记追加、CI 登记同步后证据
  哈希复跑以 EU 汇报实测为准；并行续改仍可再次
  漂移，R-072 不关闭，探针 NO-GO、UNVERIFIED
  禁止刷写不变。

### 追加 GM（2026-12-24 并行 GM：证据登记漂移收尾 V7）

> 本节 append-only；上方研究包登记行与哈希绑定行按 DN
> 登记同步惯例更新（旧前缀行内保留），历史正文其余
> 未改写。主机侧，未碰设备。时点 2026-12-24 约
> 12:12 Asia/Shanghai。

- GM 开工（12:12:42 Asia/Shanghai）
  `scripts/check-evidence-hashes.py`：
  **54 PASS / 1 FAIL / 1 SKIP**（total 56，rc=1），
  唯一 FAIL 为研究包登记漂移：登记 `be2f9a7f…`
  vs 实算 `9c8e914f…`（GH 重打包，快照
  2026-12-24 12:12:06 Asia/Shanghai，
  11,184,943 B / 308 条目，FT/V7 +4/-0，新增
  简报 V7、阶段报告 V6、一致性 V6、dropbear
  EQ-1，解包校验 308/308 OK；GM 复算大小/条目/
  哈希一致，与 `backups/2026-12-24-parallel-gh/`
  副本 `cmp` 逐字节一致）。唯一 SKIP 为专有固件包
  SKIP-LARGE 未复算、不折入 PASS。
- GM 已同步上方研究包行与哈希绑定行至 GH 全文
  哈希（旧 FT/V7 前缀 `be2f9a7f…2965` 行内保留），
  并 append-only 同步 RESEARCH_INDEX 现行指针与
  CHANGELOG GM 节；同步后复跑结果以 GM 汇报
  实测为准。
- 边界不变：同卷快照不满足异地门禁；专有
  `firmware/` 不进包（仅 5 个元数据文件）；快照后
  并行新文件不在包内；`artifacts/kmi-candidate-2026-12-24/`
  GM 实查仍为空、无 symvers 不宣称 KMI，
  `firmware/vendor-odm-manifest.tsv` 仍不存在供给
  未闭包，hashtree 仍 2/8（执行中未预称）；包内
  artifacts UNVERIFIED 禁止刷写；哈希吻合非构建/
  KMI/恢复/真机验证，R-072 不因本时点 PASS 关闭
  （并行续改仍可再漂移，引用须带时点），探针
  NO-GO 不变。


### 追加 GN（2026-12-24 并行 GN：研究包 V8 登记同步复核）

> 本节 append-only；GN 同步上方驱动矩阵登记行（旧前缀
> 行内保留），研究包登记行由同期 GM 先行同步、GN 未
> 竞写，历史正文其余未改写。主机侧，未碰设备。
> 时点 2026-12-24 约 12:12–12:13 Asia/Shanghai。

- GN 开工 `scripts/check-evidence-hashes.py`：
  **53 PASS / 2 FAIL / 1 SKIP**（total 56，rc=1）：
  FAIL 一为 `DRIVER_MATRIX.md` 登记 `5e71e955…` vs
  实算 `493e08f5…`（GJ §10 V6 现行口径追加，
  360→390 行）；FAIL 二为研究包登记 `be2f9a7f…`
  vs 实算 `9c8e914f…`（GH 重打包 V8）。
- 同步对象 GH 研究包 V8：`onyx-linux-research-2026-12-24.tar.gz`
  11,184,943 B / 308 条目，SHA256 前缀 `9c8e914f…98d3`
  （GH 快照 2026-12-24 12:12:06 Asia/Shanghai，FT/V7
  304 条目 +4/-0，新增简报 V7、阶段报告 V6、一致性
  V6、dropbear EQ-1，删除 0，解包校验 308/308 OK
  见 `backups/2026-12-24-parallel-gh/`）。GN 独立复算
  大小/条目/哈希一致，根目录包与备份副本 `cmp`
  逐字节一致。
- 登记状态：GN 已按 DN 惯例同步上方驱动矩阵行至
  GJ §10 追加后全文哈希（旧 §9 前缀 `5e71e955…a035`
  行内保留）；同期 GM 已先行同步上方研究包行与哈希
  绑定行至 V8 全文哈希（旧 FT/V7 前缀 `be2f9a7f…2965`
  行内保留），并 append-only 同步 RESEARCH_INDEX
  现行指针与 CHANGELOG GM 节；GN 复核无须再改研究包
  登记行，仅 append-only 追加三处复核节。追加前复跑
  `scripts/check-evidence-hashes.py`：
  **55 PASS / 0 FAIL / 1 SKIP**（total 56，rc=0；
  唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入
  PASS），驱动矩阵与研究包登记行均实测 PASS。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件）；快照后并行新文件不在
  包内；`artifacts/kmi-candidate-2026-12-24/` GN 实查
  仍为空、无 symvers 不宣称 KMI，
  `firmware/vendor-odm-manifest.tsv` 仍不存在供给未
  闭包，hashtree 仍 2/8（执行中未预称）；包内 artifacts
  UNVERIFIED 禁止刷写；哈希吻合非构建/KMI/恢复/真机
  验证，R-072 不因本时点 PASS 关闭（并行续改仍可再
  漂移，引用须带时点），探针 NO-GO 不变。

### 追加 GY（2026-12-24 并行 GY：证据漂移收尾 V8）

> 本节 append-only；GY 同步上方驱动矩阵行、研究包行与
> 哈希绑定行（旧前缀行内保留），历史正文其余未改写。
> 主机侧，未碰设备。时点 2026-12-24 约 12:14
> Asia/Shanghai。

- GY 开工 `scripts/check-evidence-hashes.py`（12:14:32
  Asia/Shanghai）：**53 PASS / 2 FAIL / 1 SKIP**
  （total 56，rc=1）：FAIL 一为 `DRIVER_MATRIX.md`
  登记 `493e08f5…` vs 实算 `418cd071…`（GV §11 V7
  现行口径追加，390→420 行）；FAIL 二为研究包登记
  `9c8e914f…` vs 实算 `cb676176…`（GS 重打包 V9）。
  唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、不折入
  PASS。
- 同步对象 GS 研究包 V9：
  `onyx-linux-research-2026-12-24.tar.gz`
  11,214,391 B / 312 条目，SHA256 前缀
  `cb676176…4157`（GS 快照 2026-12-24 12:13:57
  Asia/Shanghai，GH/V8 308 条目 +4/-0，新增简报 V8、
  阶段报告 V7/V8、一致性 V7，删除 0，解包校验
  312/312 OK 见 `backups/2026-12-24-parallel-gs/`）。
  GY 独立复算大小/条目/哈希一致，根目录包与备份副本
  `cmp` 逐字节一致。
- 登记状态：GY 已按 DN 惯例同步上方驱动矩阵行至
  GV §11 追加后全文哈希（旧 §10 前缀 `493e08f5…b71`
  行内保留）、研究包行与哈希绑定行至 V9 全文哈希
  （旧 GH/V8 前缀 `9c8e914f…98d3` 行内保留），并
  append-only 追加本节、RESEARCH_INDEX 现行指针与
  CHANGELOG GY 节；同步后复跑结果以 GY 汇报实测为准。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件）；快照后并行新文件不在
  包内；`artifacts/kmi-candidate-2026-12-24/` GY 实查
  仍为空、无 symvers 不宣称 KMI，
  `firmware/vendor-odm-manifest.tsv` 仍不存在供给未
  闭包，hashtree 仍 2/8（执行中未预称）；包内 artifacts
  UNVERIFIED 禁止刷写；哈希吻合非构建/KMI/恢复/真机
  验证，R-072 不因本时点 PASS 关闭（并行续改仍可再
  漂移，引用须带时点），探针 NO-GO 不变。

### 追加 GR（2026-12-24 并行 GR：全套回归复跑 V6）

> 本节 append-only；GR 同步上方 CI 登记行至 GR 追加后
> 全文哈希（旧 EU 补记前缀 `a81343b8…` 行内保留），
> 历史正文其余未改写。主机侧，未碰设备。

- GR 全套复跑 `scripts/run-static-checks.py`（SHA256 `309ab39b…65be`；
  2026-12-24 12:13:32 Asia/Shanghai 启动，12:14:57
  结束，约 85 s，rc=0）：**80 pass / 0 fail / 9 skip**
  （total 89），相对链接 1070 条 0 断裂，
  `evidence-hashes:index-and-sums` 在该跑内 PASS
  （55 PASS / 0 FAIL / 1 SKIP，SKIP-LARGE 专有固件包
  未复算、不折入 PASS）。`docs/ci/CI_STATIC_CHECKS.md`
  GR 节追加后 SHA256 前缀 `eefb6ad2…`，全文登记
  见上方 CI 行。
- 9 项 SKIP 为环境缺失或真实样本/供给未备，不记 PASS；
  GR 实查 `artifacts/kmi-candidate-2026-12-24/` 仍为空、
  `firmware/vendor-odm-manifest.tsv` 仍不存在，不预称
  KMI/供给闭包。静态/合成 PASS 不是构建/启动/KMI/
  恢复/真机验证；hashtree 仍 2/8、候选 symvers/
  protected 交集与 ★备份/异地未关闭，R-072 不因时点
  PASS 关闭，探针 NO-GO、UNVERIFIED 禁止刷写不变。
  本节追加后证据哈希复跑以 GR 汇报实测为准。

### 追加 HA（2026-12-24 并行 HA：研究包 V9 登记同步复核）

> 本节 append-only；HA 未竞写上方登记行，历史正文未改写。
> 主机侧，未碰设备。时点 2026-12-24 约 12:15
> Asia/Shanghai。

- 同步对象 GS 研究包 V9：
  `onyx-linux-research-2026-12-24.tar.gz`
  11,214,391 B / 312 条目，SHA256 前缀
  `cb676176…4157`（GS 快照 2026-12-24 12:13:57
  Asia/Shanghai，GH/V8 308 条目 +4/-0，新增简报 V8、
  阶段报告 V7/V8、一致性 V7，删除 0，解包校验
  312/312 OK 见 `backups/2026-12-24-parallel-gs/`）。
  HA 独立复算大小/条目/哈希一致，根目录包与备份副本
  `cmp` 逐字节一致。
- 登记状态：同期 GY 已先行按 DN 惯例同步上方驱动矩阵
  行至 GV §11 追加后全文哈希（旧 §10 前缀
  `493e08f5…b71` 行内保留）、研究包行与哈希绑定行至
  V9 全文哈希（旧 GH/V8 前缀 `9c8e914f…98d3` 行内
  保留），并 append-only 追加 EVIDENCE_INDEX GY 节、
  RESEARCH_INDEX 现行指针与 CHANGELOG GY 节；HA 复核
  无须再改登记行，仅 append-only 追加三处复核节。
  追加前复跑 `scripts/check-evidence-hashes.py`：
  **55 PASS / 0 FAIL / 1 SKIP**（total 56；唯一 SKIP
  为专有固件包 SKIP-LARGE 未复算、不折入 PASS），
  驱动矩阵与研究包登记行均实测 PASS。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件）；快照后并行新文件不在
  包内；`artifacts/kmi-candidate-2026-12-24/` HA 实查
  仍为空、无 symvers 不宣称 KMI，
  `firmware/vendor-odm-manifest.tsv` 仍不存在供给未
  闭包，hashtree 仍 2/8（执行中未预称）；包内 artifacts
  UNVERIFIED 禁止刷写；哈希吻合非构建/KMI/恢复/真机
  验证，R-072 不因本时点 PASS 关闭（并行续改仍可再
  漂移，引用须带时点），探针 NO-GO 不变。

### 追加 HP（2026-12-24 并行 HP：研究包 V10 登记同步）

> 本节 append-only；HP 按 DN 惯例同步上方驱动矩阵行、
> 研究包行与哈希绑定行（旧前缀行内保留），历史正文其余
> 未改写。主机侧，未碰设备。时点 2026-12-24 约 12:17
> Asia/Shanghai。

- HP 开工复跑 `scripts/check-evidence-hashes.py`：
  **53 PASS / 2 FAIL / 1 SKIP**（total 56，rc=1）。FAIL 一为
  `DRIVER_MATRIX.md` 登记 `418cd071…` vs 实算
  `3e48f2e1…`（HB §12 + HJ §13 追加）；FAIL 二为研究包
  登记 `cb676176…` vs 实算 `d59e4ca9…`（HG 重打包 V10）。
- 同步对象 HG 研究包 V10：
  `onyx-linux-research-2026-12-24.tar.gz`
  11,176,820 B / 316 条目，SHA256 前缀
  `d59e4ca9…cd20`（HG 快照 2026-12-24 12:16:13
  Asia/Shanghai，GS/V9 312 条目 +4/-0，新增简报 V9、
  阶段报告 V9、一致性 V8、dropbear EQ23，删除 0，解包
  校验 316/316 OK 见 `backups/2026-12-24-parallel-hg/`）。
  HP 独立复算大小/条目/哈希一致，根目录包与备份副本
  `cmp` 逐字节一致。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件）；快照后并行新文件不在
  包内；`artifacts/kmi-candidate-2026-12-24/` HP 实查
  仍为空、无 symvers 不宣称 KMI，
  `firmware/vendor-odm-manifest.tsv` 仍不存在供给未
  闭包，hashtree 仍 2/8（执行中未预称）；包内 artifacts
  UNVERIFIED 禁止刷写；哈希吻合非构建/KMI/恢复/真机
  验证，R-072 不因本时点结果关闭（并行续改仍可再
  漂移，引用须带时点），探针 NO-GO 不变。收尾复跑
  结果以 HP 汇报实测为准。

### 追加 HK（2026-12-24 并行 HK：证据漂移同步 V9 复核）

> 本节 append-only；同期 HP 已先行同步上方驱动矩阵行、
> 研究包行与哈希绑定行，HK 未竞写登记行，历史正文
> 未改写。主机侧，未碰设备。时点 2026-12-24 约
> 12:16–12:17 Asia/Shanghai。

- HK 开工复跑 `scripts/check-evidence-hashes.py`：
  **54 PASS / 1 FAIL / 1 SKIP**（total 56，rc=1），
  唯一 FAIL 为 [DRIVER_MATRIX.md](DRIVER_MATRIX.md)
  登记 `418cd071…` vs 实算 `6d8550e4…`（HB §12
  dropbear EQ-2/EQ-3 回填 420→431 行，判定上限
  `SMOKE_LOGIC_ONLY`、非 `SMOKE_PASS_T5`，见
  [DROPBEAR_EQ23_2026-12-24.md](docs/nixos/DROPBEAR_EQ23_2026-12-24.md)）。
  作业期间 HJ §13 V8 追加至 461 行、HG 研究包
  重打包 V10 落盘，12:16:50 Asia/Shanghai 复跑转为
  **53 PASS / 2 FAIL / 1 SKIP**（驱动矩阵实算
  `3e48f2e1…`、研究包登记 `cb676176…` vs 实算
  `d59e4ca9…`）；HK 拟同步时 HP 已先行按 DN 惯例
  同步三处登记行（旧前缀 `418cd071…658`、
  `cb676176…4157` 行内保留），HK 改为独立复核。
- HK 独立复算：驱动矩阵全文 SHA256
  `3e48f2e1…8270`（全文见上方驱动矩阵登记行）
  与登记一致；研究包 HG/V10 11,176,820 B / 316 条目、
  SHA256 `d59e4ca9…cd20`（全文见上方研究包登记行）
  （快照 2026-12-24 12:16:13 Asia/Shanghai，GS/V9
  +4/-0，解包校验 316/316 OK），与
  `backups/2026-12-24-parallel-hg/` 副本 `cmp`
  逐字节一致，包内 `firmware/` 仅 5 个元数据文件、
  无 `.ko`/`.tgz`。12:17:26 Asia/Shanghai 复跑
  `scripts/check-evidence-hashes.py`：
  **55 PASS / 0 FAIL / 1 SKIP**（total 56，rc=0；
  唯一 SKIP 为专有固件包 SKIP-LARGE 未复算、
  不折入 PASS），驱动矩阵与研究包登记行均 PASS。
  本节追加后收尾复跑以 HK 汇报实测为准。
- 边界不变：同卷快照不满足异地门禁，快照后并行
  新文件不在包内；`artifacts/kmi-candidate-2026-12-24/`
  HK 实查仍为空、无 symvers 不宣称 KMI，
  `firmware/vendor-odm-manifest.tsv` 仍不存在供给
  未闭包，hashtree 执行中（scratch super.img 实查
  约 7.8 GB 仍增长）仍记 2/8、仅全六
  `PASS_STATIC_ONLY` 记 8/8；包内 artifacts
  UNVERIFIED 禁止刷写；哈希吻合非构建/KMI/恢复/
  真机验证，R-072 不因时点 PASS 关闭（并行续改
  仍可再漂移，引用须带时点），探针 NO-GO 不变。

### 追加 IF（2026-12-24 并行 IF：研究包 324 条目登记同步）

> 本节 append-only；IF 按 DN 惯例同步上方驱动矩阵行、
> CI 文档行、研究包行与哈希绑定行（旧前缀行内保留），
> 历史正文其余未改写。主机侧，未碰设备。时点
> 2026-12-24 约 12:20 Asia/Shanghai。

- IF 开工复跑 `scripts/check-evidence-hashes.py`：
  **52 PASS / 3 FAIL / 1 SKIP**（total 56，rc=1）。FAIL 一为
  `DRIVER_MATRIX.md` 登记 `3e48f2e1…` vs 实算
  `6ca971f6…`（HT §14 + ID §15 追加）；FAIL 二为
  `docs/ci/CI_STATIC_CHECKS.md` 登记 `eefb6ad2…` vs
  实算 `599811b5…`（HN 追加）；FAIL 三为研究包
  登记 `d59e4ca9…` vs 实算 `468ad3e5…`（HX 重打包）。
- 同步对象 HX 研究包：`onyx-linux-research-2026-12-24.tar.gz`
  11,248,506 B / 324 条目，SHA256 前缀
  `468ad3e5…29e98`（HX 快照 2026-12-24 12:19:30
  Asia/Shanghai，HG/V10 316 条目 +8/-0，新增简报
  V10/V11、阶段报告 V10/V11、一致性 V9/V10、
  vendor/odm manifest 文档、inventory 脚本，删除 0，
  解包校验 324/324 OK、原子改名落盘，见
  `backups/2026-12-24-parallel-hx/`）。IF 独立复算
  大小/条目/哈希一致，根目录包与备份副本 `cmp`
  逐字节一致。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件，manifest 本体未入包）；
  快照后并行新文件不在包内；
  `artifacts/kmi-candidate-2026-12-24/` IF 实查
  仍为空、无 symvers 不宣称 KMI，
  `firmware/vendor-odm-manifest.tsv` 已落盘但
  369 token 对账未做、R-070 不关闭，hashtree 仍 2/8
  （执行中未预称）；包内 artifacts UNVERIFIED 禁止
  刷写；哈希吻合非构建/KMI/恢复/真机验证，R-072
  不因本时点结果关闭（并行续改仍可再漂移，引用须
  带时点），探针 NO-GO 不变。收尾复跑结果以 IF
  汇报实测为准。

### 追加 IY（2026-12-24 并行 IY：研究包 329 条目登记同步）

> 本节 append-only；IY 按 DN 惯例同步上方研究包行与
> 哈希绑定行（旧前缀行内保留），历史正文其余未改写。
> 主机侧，未碰设备。时点 2026-12-24 约 12:23
> Asia/Shanghai。

- IY 开工复跑 `scripts/check-evidence-hashes.py`：
  **54 PASS / 1 FAIL / 1 SKIP**（total 56，rc=1）。唯一
  FAIL 为研究包登记 `468ad3e5…` vs 实算 `2940ef89…`
  （IO 重打包）；驱动矩阵与 CI 文档登记行均 PASS。
- 同步对象 IO 研究包：`onyx-linux-research-2026-12-24.tar.gz`
  11,280,999 B / 329 条目，SHA256 前缀
  `2940ef89…35f85`（IO 快照 2026-12-24 12:22:30
  Asia/Shanghai，HX/V11 324 条目 +5/-0，新增简报 V12、
  阶段报告 V12/V13、一致性 V11、
  intersect-firmware-manifest 脚本，删除 0，解包校验
  329/329 OK、原子改名落盘，见
  `backups/2026-12-24-parallel-io/`）。IY 独立复算
  大小/条目/哈希一致，根目录包与备份副本 `cmp`
  逐字节一致。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件，manifest/对账表本体未入包）；
  快照后并行新文件不在包内；
  `artifacts/kmi-candidate-2026-12-24/` IY 实查
  仍为空、无 symvers 不宣称 KMI，369 token 对账已完成
  但独立镜像成员清单等未关闭、R-070 不关闭，
  hashtree 仍 2/8（全六结果未登记、未预称）；包内
  artifacts UNVERIFIED 禁止刷写；哈希吻合非构建/KMI/
  恢复/真机验证，R-072 不因本时点结果关闭（并行续改
  仍可再漂移，引用须带时点），探针 NO-GO 不变。
  收尾复跑结果以 IY 汇报实测为准。

### 追加 JQ（2026-12-24 并行 JQ：研究包 337 条目登记同步）

> 本节 append-only；JQ 按 DN 惯例同步上方研究包行、
> 哈希绑定行与驱动矩阵登记行（旧前缀行内保留），
> 历史正文其余未改写。主机侧，未碰设备。时点
> 2026-12-24 约 12:26 Asia/Shanghai。

- JQ 开工复跑 `scripts/check-evidence-hashes.py`：
  **53 PASS / 2 FAIL / 1 SKIP**（total 56）。两 FAIL 为
  研究包登记 `2940ef89…` vs 实算 `f0313338…`（JH 重打包）
  与驱动矩阵登记 `e21d8c75…` vs 实算 `0ffc3009…`
  （JJ §18 追加），一并同步。
- 同步对象 JH 研究包：`onyx-linux-research-2026-12-24.tar.gz`
  11,294,753 B / 337 条目，SHA256 前缀
  `f0313338…ace9`（JH 快照 2026-12-24 12:25:03
  Asia/Shanghai，IO/V12 329 条目 +8/-0，新增简报
  V13/V14/V15、阶段报告 V14/V15、一致性 V12/V13、
  固件对账专文，删除 0，解包校验 337/337 OK、
  原子改名落盘，见 `backups/2026-12-24-parallel-jh/`）。
  JQ 独立复算大小/条目/哈希一致，根目录包与备份副本
  `cmp` 逐字节一致。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件，manifest/对账表本体未入包）；
  快照后并行新文件不在包内；
  `artifacts/kmi-candidate-2026-12-24/` JQ 实查
  仍为空、无 symvers 不宣称 KMI，369 token 对账已完成
  但独立镜像成员清单等未关闭、R-070 不关闭，
  hashtree 仍 2/8（全六结果未登记、未预称）；包内
  artifacts UNVERIFIED 禁止刷写；哈希吻合非构建/KMI/
  恢复/真机验证，R-072 不因本时点结果关闭（并行续改
  仍可再漂移，引用须带时点），探针 NO-GO 不变。
  收尾复跑结果以 JQ 汇报实测为准。

### 追加 KL（2026-12-24 并行 KL：研究包 347 条目登记同步）

> 本节 append-only；KL 按 DN 惯例同步上方研究包行与
> 哈希绑定行（旧前缀行内保留），历史正文其余未改写。
> 主机侧，未碰设备。时点 2026-12-24 约 12:30
> Asia/Shanghai。

- KL 开工复跑 `scripts/check-evidence-hashes.py`：
  **54 PASS / 1 FAIL / 1 SKIP**（total 56）。唯一 FAIL 为
  研究包登记 `f0313338…` vs 实算 `5ba4e0bf…`
  （JY 重打包登记漂移）。
- 同步对象 JY 研究包：`onyx-linux-research-2026-12-24.tar.gz`
  11,305,289 B / 347 条目，SHA256 前缀
  `5ba4e0bf…ff09`（JY 快照 2026-12-24 12:28:10
  Asia/Shanghai，JH/V13 337 条目 +10/-0，新增简报
  V16/V17/V18、阶段报告 V16/V17/V18、一致性
  V14/V15/V16/V17，删除 0，解包校验 347/347 OK、
  原子改名落盘，见 `backups/2026-12-24-parallel-jy/`）。
  KL 独立复算大小/条目/哈希一致，根目录包与备份副本
  `cmp` 逐字节一致。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件，manifest/对账表本体未入包）；
  快照后并行新文件不在包内；
  `artifacts/kmi-candidate-2026-12-24/` KL 实查
  仍为空、无 symvers 不宣称 KMI，369 token 对账已完成
  但独立镜像成员清单等未关闭、R-070 不关闭，
  hashtree 仍 2/8（全六结果未登记、未预称）；包内
  artifacts UNVERIFIED 禁止刷写；哈希吻合非构建/KMI/
  恢复/真机验证，R-072 不因本时点结果关闭（并行续改
  仍可再漂移，引用须带时点），探针 NO-GO 不变。
  收尾复跑结果以 KL 汇报实测为准。
- KL 收尾补记：同步期间线 J 追加 DRIVER_MATRIX §7.5
  致驱动矩阵登记漂移（`0ffc3009…` vs 实算
  `46614d13…`），已一并同步上方驱动矩阵登记行
  （旧前缀保留）。

### 追加 LT（2026-12-24 并行 LT：hashtree 8/8 证据登记）

> 本节 append-only；上方 hashtree「2/8」历史登记不回改，
> 当前口径以本节为准。主机侧，未碰设备。时点 2026-12-24
> 约 12:42 Asia/Shanghai；开工复跑
> `scripts/check-evidence-hashes.py` 为 55 PASS / 0 FAIL /
> 1 SKIP（SKIP-LARGE 专有固件包未复算、不折入 PASS）。

- 执行结果 `docs/recovery/HASHTREE_EXEC_RESULT_2026-12-24.md` SHA256 `03b0b60dabca9311cbec6ac76d1d51bb3a1bf9bec9efc0904a7481a7943bfabe`（97 行，EC）：六分区 + 回归两分区全部 PASS，全量 `PASS_STATIC_ONLY`、exit 0，hashtree 样本内部 8/8，G-D5 hashtree 部分关闭。
- 检查点 `firmware/scratch-hashtree/checkpoint-full.json` SHA256 `fa2d0e8cbda4c177477a3a30407a6b92c3921711a0088c16ad46e94c625467f8`（30,051 B）：顶层 `verdict=PASS_STATIC_ONLY`、`g_d5_hashtree=8/8 (sample-internal only)`、`errors=[]`、`warnings=[]`、`fec_verified=false`、`signature_verified=false`（本脚本不验签名，签名链证据见 BK）。LT 独立复算与 EC 登记逐字一致。
- sparse 输入 `firmware/scratch-hashtree/super.img` 10,196,658,420 B、SHA256 前缀 `ccd0040d…7c39`（raw 11,811,160,064 B、185 chunks；专有 scratch 不进研究包、保留未删，前缀登记避免大文件复算折入证据计数）。
- **FEC 边界保留**：FEC 区只登记大小/哈希，未复算
  Reed-Solomon、未验证纠错恢复，8/8 不得写成 FEC 有效；
  G-D5 另一半包内 CRC/MD5 清单仍未关闭，G-D5 不整体
  关闭。只证明同版本官方样本内部自洽，不证明信任根/
  U1/设备 ARB/可刷；候选目录 LT 实查仍空、无 symvers
  不宣称 KMI；R-072 不因本时点关闭（并行续改仍可再
  漂移，引用须带时点），探针 NO-GO、UNVERIFIED 禁刷
  不变。收尾复跑结果以 LT 汇报实测为准。
- LT 收尾补记（约 12:44 Asia/Shanghai）：LT 追加致
  `docs/ci/CI_STATIC_CHECKS.md` 登记漂移，已同批同步上方
  登记行（旧前缀 `89b12699…95b8` 保留）；收尾复跑
  **55 PASS / 2 FAIL / 1 SKIP**（total 58，LT 新增两项
  登记均 PASS）。余两 FAIL 为并行漂移：`DRIVER_MATRIX.md`
  登记 `46614d13…` vs 实算 `b9495a1b…`、研究包登记
  `5ba4e0bf…` vs 实算 `8aef23df…`（并行重打包），留
  对应线/集成批同步，R-072 不关闭。

### 追加 MC（2026-12-24 并行 MC：研究包 402 条目登记同步）

> 本节 append-only；MC 按 DN 惯例同步上方研究包行、
> 哈希绑定行与驱动矩阵登记行（旧前缀行内保留），历史
> 正文其余未改写。主机侧，未碰设备。时点 2026-12-24
> 约 12:44 Asia/Shanghai。

- MC 开工复跑 `scripts/check-evidence-hashes.py`：
  **55 PASS / 2 FAIL / 1 SKIP**（total 58）。两 FAIL 均为
  并行漂移：研究包登记 `5ba4e0bf…` vs 实算
  `8aef23df…`（LS 重打包），`DRIVER_MATRIX.md` 登记
  `46614d13…` vs 实算 `b9495a1b…`（LZ §19 追加）；
  MC 已一并同步三处登记行。
- 同步对象 LS 研究包：`onyx-linux-research-2026-12-24.tar.gz`
  11,523,076 B / 402 条目，SHA256 前缀
  `8aef23df…dd73`（LS/V15 快照 2026-12-24 12:42:59
  Asia/Shanghai，JY/V14 347 条目 +55/-0，新增 V19/V20
  简报与阶段报告、启动链/硬件/内核/NixOS/恢复专题、
  btqca 草案、wifi-bt 两件 manifest 及 14 个新脚本，
  解包校验 402/402 OK、原子改名落盘，见
  `backups/2026-12-24-parallel-ls/`）。MC 独立复算
  大小/条目/哈希一致，根目录包与备份副本 `cmp`
  逐字节一致。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件，vendor-odm/独立镜像清单
  与对账表本体未入包）；`tools/`（KV nix 树）不入包；
  快照后并行新文件不在包内；
  `artifacts/kmi-candidate-2026-12-24/` MC 实查仍为
  空、无 symvers 不宣称 KMI，R-070 不因打包关闭，
  hashtree 8/8 口径见 LT 节、FEC 未验不变；包内
  artifacts UNVERIFIED 禁止刷写；哈希吻合非构建/KMI/
  恢复/真机验证，R-072 不因本时点结果关闭（并行续改
  仍可再漂移，引用须带时点），探针 NO-GO 不变。
  收尾复跑结果以 MC 汇报实测为准。
- MC 收尾补记：同步后首轮复跑 56 PASS / 1 FAIL /
  1 SKIP，唯一 FAIL 为并行 LV 改
  `scripts/run-static-checks.py` 致登记漂移
  （`192962bc…` vs 实算 `580800a0…`），已一并同步
  上方登记行（旧前缀保留）；最终复跑结果以 MC
  汇报实测为准，R-072 不关闭。

### 追加 MS（2026-12-24 并行 MS：证据登记同步 + 回归复跑）

> 本节 append-only；MS 按 DN/MC 惯例同步上方驱动矩阵
> 登记行（旧前缀行内保留），历史正文其余未改写。主机侧，
> 未碰设备。时点 2026-12-24 约 12:50 Asia/Shanghai。

- MS 开工复跑 `scripts/check-evidence-hashes.py`：
  **56 PASS / 1 FAIL / 1 SKIP**（total 58）。唯一 FAIL 为
  并行 MP 追加 `DRIVER_MATRIX.md` §20 V13 现行口径致登记
  漂移（登记 `b9495a1b…` vs 实算 `23f80344…`，581 行）；
  MS 已同步上方登记行。唯一 SKIP 为 SKIP-LARGE 专有固件
  包未复算、不折入 PASS。
- 边界不变：`artifacts/kmi-candidate-2026-12-24/` MS 实查
  仍空、无 symvers 不宣称 KMI，R-070 6/7 仍未满足，
  hashtree 8/8 样本内部口径与 FEC 未验不变；哈希吻合非
  构建/KMI/恢复/真机验证，R-072 不因本时点结果关闭
  （并行续改仍可再漂移，引用须带时点），探针 NO-GO、
  UNVERIFIED 禁刷不变。收尾证据哈希与全套回归复跑结果
  以 MS 汇报实测为准。
### 追加 NC（2026-12-24 并行 NC：索引补收 + MZ 研究包 429 条目登记同步）

> 本节 append-only；NC 按 DN/MC 惯例同步上方研究包行与
> 哈希绑定行（旧前缀行内保留），历史正文其余未改写。
> 主机侧，未碰设备。时点 2026-12-24 约 13:00 Asia/Shanghai。

- NC 开工复跑 `scripts/check-evidence-hashes.py`：
  **56 PASS / 1 FAIL / 1 SKIP**（total 58）。唯一 FAIL 为
  MZ 重打包致研究包登记漂移（登记 `8aef23df…` vs 实算
  `272fd0cc…`）；NC 已同步上方两处登记行。唯一 SKIP 为
  SKIP-LARGE 专有固件包未复算、不折入 PASS。
- 同步对象 MZ 研究包：`onyx-linux-research-2026-12-24.tar.gz`
  11,576,456 B / 429 条目，SHA256 前缀
  `272fd0cc…67d8`（MZ/V16 快照 2026-12-24 12:58:03
  Asia/Shanghai，LS/V15 402 条目 +27/-0，解包校验
  429/429 OK、原子改名落盘，见
  `backups/2026-12-24-parallel-mz/`）。NC 独立复算
  大小/条目/哈希一致，根目录包与备份副本 `cmp`
  逐字节一致；上一包 LS 原件保留于
  `backups/2026-12-24-parallel-ls/`。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件，manifest/对账表本体未入包，
  入包口径仍待显式定版）；`tools/`（含 nix-kv）与新 pin
  产物树不入包；快照后并行新文件不在包内；
  `artifacts/kmi-candidate-2026-12-24/` NC 实查仍为
  空（0 项）、无 symvers 不宣称 KMI，签名三选一不默认，
  R-070 6/7 仍未满足、不因打包关闭，hashtree 8/8 样本
  内部口径与 FEC 未验不变；包内 artifacts UNVERIFIED
  禁止刷写；哈希吻合非构建/KMI/恢复/真机验证，R-072
  不因本时点结果关闭（并行续改仍可再漂移，引用须带
  时点），探针 NO-GO 不变。收尾复跑结果以 NC 汇报
  实测为准。

## 2026-12-24 并行 NJ：FEC 抽样证据登记（append-only，约 13:03 CST）

- LX 结果文档 `docs/recovery/AVB_FEC_SAMPLED_LX_2026-12-24.md` SHA256 `6719957f270c92066b5dcdb76f4f137fc2e7e0839a9ec0e36a69e45b163e8610`（64 行）。
- 脚本 `scripts/check-avb-fec-sampled-lx.py` SHA256 `63f926e99a54a69c06f517608caa9c0a368d19defa8914fe860e6b1865ce62a2`（184 行）。
- 机器结果 `docs/recovery/AVB_FEC_SAMPLED_LX_RESULT.json` SHA256 `84ef577d08bfe71d25d075ea97277c2faabd7292f2ea0e1aae590d91aba3b164`。
  NJ 独立复算三件哈希与 LX 登记一致，并复算 JSON 合计
  32,836 / 40,001,536、8 分区 verdict 全 `PASS_SAMPLED_ONLY`、
  `fec_verified=false`、FEC 哈希与 checkpoint 8/8 相等、
  mismatch/errors 全空。NJ 开工证据哈希 55 PASS / 2 FAIL /
  1 SKIP（FAIL 为并行 NI 追加 DRIVER_MATRIX §21 与 NG
  run-static-checks.py 接线两处登记漂移，非本线范围、未同步；
  SKIP 为 SKIP-LARGE 专有固件包未复算、不折入 PASS）。
- 口径：FEC 由「未验/只登记哈希」推进为抽样级实证，
  `fec_verified=false` 不变，未抽 99.92% 码字未验证，
  不得写成全量 FEC 有效；G-D5 hashtree 部分已关闭、
  CRC/MD5 半以 LU 判定为准，G-D5 不整体关闭。只证明
  同版本官方样本 FEC 格式/内容抽样自洽，不证明信任根/
  U1/ARB/可刷。LX 脚本读多 GB scratch，不进无输入静态
  回归，登记为真实样本项 SKIP 口径。
- 回填落点：VBMETA_CHAIN §9、RECOVERY_DRILL §8、
  RECOVERY_STATUS/PROJECT_STATUS/TASK_BOARD NJ 段与
  CHANGELOG NJ 节（均 append-only，历史前缀不变）。
  `artifacts/kmi-candidate-2026-12-24/` NJ 实查仍空
  （0 项），不宣称 KMI、签名三选一不默认；R-072 不因
  本时点关闭，探针 NO-GO、UNVERIFIED 禁止刷写不变。

### 追加 NS（2026-12-24 并行 NS：回归登记同步 + 复跑）

> 本节 append-only；NS 按 DN/MC/MS 惯例同步上方驱动矩阵
> 登记行（旧前缀行内保留），历史正文其余未改写。主机侧，
> 未碰设备。时点 2026-12-24 约 13:08 Asia/Shanghai。

- NS 开工复跑 `scripts/check-evidence-hashes.py`：
  **59 PASS / 1 FAIL / 1 SKIP**（total 61）。唯一 FAIL 为
  并行 NI §21 V14 现行口径 + NM T5/FEC 口径回填追加
  `DRIVER_MATRIX.md`（639 行）致登记漂移（登记
  `23f80344…` vs 实算 `63227fce…`）；NS 已同步上方登记行。
  唯一 SKIP 为 SKIP-LARGE 专有固件包未复算、不折入 PASS。
  NG 复跑（13:05:38–13:08:01 Asia/Shanghai）102/1/16 的
  唯一 FAIL 即此漂移，本线为其登记同步 + 全套复跑。
- 边界不变：`artifacts/kmi-candidate-2026-12-24/` NS 实查
  仍空（0 项）、无 symvers/protected 两表不宣称 KMI，
  签名三选一不默认；R-070 6/7 仍未满足；hashtree 8/8
  样本内部、FEC 仅抽样级（`fec_verified=false` 不变）、
  G-D5 不整体关闭；T5≠stage1 SSH 就绪。哈希吻合/静态
  回归 PASS 非构建/启动/KMI/恢复/真机验证，R-072 不因
  本时点结果关闭（并行续改仍可再漂移，引用须带时点），
  探针 NO-GO、UNVERIFIED 禁刷不变。收尾证据哈希与全套
  回归复跑结果以 NS 汇报实测为准。

### 追加 NT（2026-12-24 并行 NT：NQ 研究包 441 条目登记同步）

> 本节 append-only；NT 按 DN/MC/NC 惯例同步上方研究包行与
> 哈希绑定行（旧前缀行内保留），历史正文其余未改写。
> 主机侧，未碰设备。时点 2026-12-24 约 13:09 Asia/Shanghai。

- NT 开工复跑 `scripts/check-evidence-hashes.py`：
  **59 PASS / 1 FAIL / 1 SKIP**（total 61）。唯一 FAIL 为
  NQ 重打包致研究包登记漂移（登记 `272fd0cc…` vs 实算
  `201e4896…`）；NT 已同步上方两处登记行。唯一 SKIP 为
  SKIP-LARGE 专有固件包未复算、不折入 PASS。
- 同步对象 NQ 研究包：`onyx-linux-research-2026-12-24.tar.gz`
  11,687,061 B / 441 条目，SHA256 前缀
  `201e4896…1276`（NQ/V17 快照 2026-12-24 13:08:36
  Asia/Shanghai，MZ/V16 429 条目 +12/-0，解包校验
  441/441 OK、原子改名落盘，见
  `backups/2026-12-24-parallel-nq/`）。NT 独立复算
  大小/条目/哈希一致，根目录包与备份副本 `cmp`
  逐字节一致；上一包 MZ 原件保留于
  `backups/2026-12-24-parallel-mz/`。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件，manifest/对账表本体未入包，
  入包口径仍待显式定版）；`tools/`（含 nix-kv/qemu-mx）
  与新 pin 产物树不入包；快照后并行新文件不在包内；
  `artifacts/kmi-candidate-2026-12-24/` NT 实查仍为
  空（0 项）、无 symvers 不宣称 KMI，签名三选一不默认，
  R-070 6/7 仍未满足、不因打包关闭，hashtree 8/8 样本
  内部口径与 FEC 抽样级（`fec_verified=false` 不变）、
  G-D5 不整体关闭，T5≠stage1 SSH 就绪；包内 artifacts
  UNVERIFIED 禁止刷写；哈希吻合非构建/KMI/恢复/真机
  验证，R-072 不因本时点结果关闭（并行续改仍可再漂移，
  引用须带时点），探针 NO-GO 不变。收尾复跑结果以 NT
  汇报实测为准。

### 追加 OB（2026-12-24 并行 OB：登记同步 + 复跑）

> 本节 append-only；OB 按 DN/MC/MS/NS 惯例同步上方驱动矩阵
> 登记行（旧前缀行内保留），历史正文其余未改写。主机侧，
> 未碰设备。时点 2026-12-24 约 20:15 Asia/Shanghai。

- OB 开工复跑 `scripts/check-evidence-hashes.py`：
  **59 PASS / 1 FAIL / 1 SKIP**（total 61）。唯一 FAIL 为
  并行 NU 蓝牙八轨/振动阴性/回归口径回填追加
  `DRIVER_MATRIX.md`（639→692 行）致登记漂移（登记
  `63227fce…` vs 实算 `c5c361f2…`）；OB 已同步上方登记行。
  唯一 SKIP 为 SKIP-LARGE 专有固件包未复算、不折入 PASS。
- 边界不变：本线仅登记同步，不判定候选 KMI/protected
  交集与签名三选一（不得默认）；R-070 6/7 仍未满足；
  FEC 仅抽样级（`fec_verified=false` 不变）；T5≠stage1
  SSH 就绪。哈希吻合/静态回归 PASS 非构建/启动/KMI/
  恢复/真机验证，R-072 不因本时点结果关闭（并行续改
  仍可再漂移，引用须带时点），探针 NO-GO、UNVERIFIED
  禁刷不变。收尾证据哈希与全套回归复跑结果以 OB 汇报
  实测为准。

### 追加 OG（2026-12-24 并行 OG：OF 研究包 468 条目登记同步）

> 本节 append-only；OG 按 DN/MC/NC/NT 惯例同步上方研究包行与
> 哈希绑定行（旧前缀行内保留），历史正文其余未改写。
> 主机侧，未碰设备。时点 2026-12-24 约 23:57 Asia/Shanghai。

- OG 开工复跑 `scripts/check-evidence-hashes.py`：
  **59 PASS / 1 FAIL / 1 SKIP**（total 61）。唯一 FAIL 为
  OF 重打包致研究包登记漂移（登记 `201e4896…` vs 实算
  `0de5e8e0…`）；OG 已同步上方两处登记行。唯一 SKIP 为
  SKIP-LARGE 专有固件包未复算、不折入 PASS。
- 同步对象 OF 研究包：`onyx-linux-research-2026-12-24.tar.gz`
  12,509,121 B / 468 条目，SHA256 前缀
  `0de5e8e0…abf5b`（OF/V18 快照 2026-12-24 22:07:30
  Asia/Shanghai，NQ/V17 441 条目 +27/-0，新增候选 KMI
  产物 17 件、简报 V26/阶段 V25+V26、一致性 V22、KMI
  候选/路线②/protected 三文档、LU CRC/MD5 文档、NY
  patch 草案与 NZ 检查脚本，解包校验 468/468 OK、原子
  改名落盘，见 `backups/2026-12-24-parallel-of/`）。OG
  独立复算大小/条目/哈希一致，根目录包与备份副本 `cmp`
  逐字节一致；上一包 NQ 原件保留于
  `backups/2026-12-24-parallel-nq/`。
- 边界不变：同卷快照不满足异地门禁；专有 `firmware/`
  不进包（仅 5 个元数据文件，manifest/对账表本体未入包，
  入包口径仍待显式定版）；`tools/`（含 nix-kv/qemu-mx）
  与 pin 产物树不入包；快照后并行新文件不在包内；本线
  仅登记同步，不判定候选 KMI FAIL-5 清零/protected 交集
  与签名三选一（不得默认），R-070 6/7 仍未满足、不因
  打包关闭，FEC 仅抽样级（`fec_verified=false` 不变），
  T5≠stage1 SSH 就绪；包内 artifacts UNVERIFIED 禁止
  刷写；哈希吻合非构建/KMI/恢复/真机验证，R-072 不因
  本时点结果关闭（并行续改仍可再漂移，引用须带时点），
  探针 NO-GO 不变。收尾复跑结果以 OG 汇报实测为准。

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

## 2026-12-25 V23 补收（append-only）

- [PROBE_AUTHORIZATION_PACKAGE_2026-12-25.md](docs/boot-chain/PROBE_AUTHORIZATION_PACKAGE_2026-12-25.md) SHA256 `73656913…e203` — 探针授权包（待拍板，NO-GO）。
- [PROBE_TWO_STAGE_P04_2026-12-25.md](docs/boot-chain/PROBE_TWO_STAGE_P04_2026-12-25.md) SHA256 `d305bfb4…b070` — P-04 两段式冻结。
- [SIGNING_DECISION_OE_2026-12-24.md](docs/kernel/SIGNING_DECISION_OE_2026-12-24.md) SHA256 `7ca57b6d…aa43` — 签名三选一决策材料（未定版，工作假设 (a)）。
- [SIGN_FILE_ROUNDTRIP_SYNTH_2026-12-25.md](docs/kernel/SIGN_FILE_ROUNDTRIP_SYNTH_2026-12-25.md) SHA256 `a3dad7c9…e95b` — sign-file 合成验证（文件层）。
- [CONSISTENCY_V23_2026-12-25.md](docs/audit/CONSISTENCY_V23_2026-12-25.md) — 一致性审计 V23。
- 研究包现行指针：`onyx-linux-research-2026-12-25.tar.gz` 513 条目 / 13,133,578 B / SHA256 `851c3d42…1355`（取代 496/510 登记）。
- `nixos/hosts/onyx-minimal/authorized-keys.nix` 现行 SHA256 `c0a32081…a95a`（旧登记 `b7f8ff01…840c` 已失效，功能不变）。

## 2026-12-25 传感器预备补收（append-only）

- [SENSORS_FP_NFC_PREP_2026-12-25.md](docs/hardware/SENSORS_FP_NFC_PREP_2026-12-25.md) SHA256 `20230276…ddf8` — 传感器/指纹/NFC 闭包与阻塞分级（L2 预备/后置/排除）。
- V23 修复确认：[CONSISTENCY_V23_2026-12-25.md](docs/audit/CONSISTENCY_V23_2026-12-25.md) §6 漂移已修（双索引补收/指针更新/根看板回填/offsite sums），R-072 未关闭。
- `DRIVER_MATRIX.md` 现行 SHA256 `651ab661f1fae9aa17e934ece9f94a5cd2910cf199a3943ebe9091504e4f369c`（V23 根看板回填追加后；旧登记 `c5c361f26983…8c69d5` 为回填前时点，已被取代）。

- 2026-12-25 签名 (a) 定版：[DECISION_LOG.md](DECISION_LOG.md) 同日节（探针/L0 保留 protected 表，L1/L2 前再议 b/c）。

- [PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_FD_EXECUTION_PACKAGE_2026-12-25.md)：探针第一段执行包（用户 2026-12-25 11:41 授权，待主机）。

## 2026-12-25 相机/基带/GPU/B集/探针补收（append-only）

- [CAMERA_PREP_2026-12-25.md](docs/hardware/CAMERA_PREP_2026-12-25.md) SHA256 `87a85d01…228be` — 相机闭包 67 件与阻塞分级（RAW 后置/可用排除）。
- [MODEM_CELLULAR_PREP_2026-12-25.md](docs/hardware/MODEM_CELLULAR_PREP_2026-12-25.md) SHA256 `9c4b277c…7ae76` — 基带并集 77 件与阻塞分级（只读前置/移动数据后置/语音排除）。
- [GPU_PREP_2026-12-25.md](docs/hardware/GPU_PREP_2026-12-25.md) SHA256 `cdd735ce…a9f87` — Adreno 825 Mesa 缺口/kgsl 闭包/固件供给/M0 A-B 材料。
- [PROBE_STAGE1_FD_AUTHORIZATION_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_FD_AUTHORIZATION_2026-12-25.md) SHA256 `531b2825…4afe` — 探针第一段授权一页纸。
- B 集加密件 `onyx-bset.tar.gz.gpg` 17,030,865 B SHA256 `a93832d2…5238`（Drive 私有+VM 副本 `backups/bset-2026-12-25/`，明文未入包/未落 VM）；签名 (a) 定版见 DECISION_LOG，探针第一段已授权待执行。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 519 条目（514+相机/基带/GPU/探针授权/探针执行包，含本批记账回填；整包哈希以当批汇报登记为准，取代 514 登记）。

## 2026-12-25 电源预备补收（append-only）

- [POWER_PREP_2026-12-25.md](docs/hardware/POWER_PREP_2026-12-25.md) SHA256 `283d7ff8…694d1` — 电源/suspend/充电闭包 55 件与阻塞分级（遥测+guard L0 IN、suspend L2/G6、快充 OUT、无线排除）。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 520 条目（519+电源预备清单，含本批记账回填；整包哈希以当批汇报登记为准，取代 519 登记）。

## 2026-12-25 SBOM 接线补收（append-only）

- [CI_SBOM_PREP_2026-12-25.md](docs/ci/CI_SBOM_PREP_2026-12-25.md) SHA256 `f741ae09…7012` — §6 manifest 转换/check_sbom 接线记录。
- `docs/ci/sbom-manifest.json` SHA256 `ab0bf16d…bd0f` — 68 条声明输入（许可证实读 7 条）。
- `scripts/generate-sbom.py` SHA256 `ff5a1efc…4492` 自测 13/13；`scripts/run-static-checks.py` 现行哈希见上表登记行（SBOM 接线同步）。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 523 条目（520+CI_SBOM_PREP/sbom-manifest/generate-sbom，含本批记账回填；整包哈希以当批汇报登记为准，取代 520 登记）。

## 2026-12-25 上游预备补收（append-only）

- [UPSTREAM_PREP_2026-12-25.md](docs/UPSTREAM_PREP_2026-12-25.md) SHA256 `1f1d9891…0c44d` — U1–U5 就绪度/阻塞/提交规范/通用门禁（预备 only，未提交）。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 524 条目（523+上游预备清单，含本批记账回填；整包哈希以当批汇报登记为准，取代 523 登记）。

## 2026-12-25 LSM/SiPolicy 决策材料补收（append-only）

- [LSM_ABC_DECISION_2026-12-25.md](docs/nixos/LSM_ABC_DECISION_2026-12-25.md) SHA256 `093ab926…433` — LSM A/B/C 一页纸（推荐 A，未定版）。
- [SIPOLICY_PSTORE_DECISION_2026-12-25.md](docs/boot-chain/SIPOLICY_PSTORE_DECISION_2026-12-25.md) SHA256 `407b65b4…0ed` — SiPolicy A/B+pstore 双 guard 一页纸（推荐 A+双 guard，未定版）。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 526 条目（524+2，含本批记账回填；整包哈希以当批汇报登记为准，取代 524 登记）。

## 2026-12-25 备用钥双钥方案补收（append-only）

- [SPARE_KEY_DUAL_2026-12-25.md](docs/nixos/SPARE_KEY_DUAL_2026-12-25.md) SHA256 `f32a19c0…653c` — 双钥备用公钥方案（备用钥已生成、注入设计、故障域警告，待定版）。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 527 条目（526+1，含本批记账回填；整包哈希以当批汇报登记为准，取代 526 登记）。

## 2026-12-25 aarch64 builder 方案材料补收（append-only）

- [AARCH64_BUILDER_OPTIONS_2026-12-25.md](docs/nixos/AARCH64_BUILDER_OPTIONS_2026-12-25.md) SHA256 `f7a4a3ba…7a9e` — aarch64 builder 五方案与推荐（额度待核，未开通未上传，待拍板）。
- 研究包现行指针更新：`onyx-linux-research-2026-12-25.tar.gz` 528 条目（527+1，含本批记账回填；整包哈希以当批汇报登记为准，取代 527 登记）。

- DECISION_LOG 2026-12-25 LSM/SiPolicy/pstore 定版节 — 用户 11:59 按推荐定版（LSM A、SiPolicy 探针期 A、pstore 双 guard），不改现镜像哈希。

- 登记漂移修正指针（2026-12-25，伊蕾娜审阅）：[CONSISTENCY_V23_2026-12-25.md](docs/audit/CONSISTENCY_V23_2026-12-25.md) 已入研究包；研究包现行指针 529 条目（528+V23，含本批回填，取代 528 登记）；顶层标题日期为创建日期、五看板同文节为重复登记（指针以双索引为准）、RISK「至少 72 条」为编号上限口径。

- [PROBE_UKI_V4_LSM_2026-12-25.md](docs/kernel/PROBE_UKI_V4_LSM_2026-12-25.md) `e037a351…40a9` — UKI v4 `c4c84aed…83f1b`（40,804,352 B）、initrd `4c6dd6b6…f548`，accept 17/17 PASS，SHA256SUMS 6/6；静态 only，UNVERIFIED。

- 研究包指针更新：530 条目（529+UKI v4 文档，含本批回填；整包哈希以当批汇报为准）。

- [STAGE2_LSM_BPF_2026-12-25.md](docs/nixos/STAGE2_LSM_BPF_2026-12-25.md) `1bdbbb44…a46bc` — stage2 security.lsm=["bpf"] 落地（onyx-hardware.nix `74e99c6b…07c`），求值断言 1534/0，与 UKI v4 对齐；toplevel xattr 阻塞。
- [NOON_SUMMARY_2026-12-25.md](docs/NOON_SUMMARY_2026-12-25.md) `d4da4c23…d9c07` — 正午一页总结（上午定版/B 集/探针授权/三门/待拍板）。
- 研究包指针更新：532 条目（530+stage2 lsm 文档+正午总结，含本批回填；整包哈希以当批汇报为准，取代 530 登记）。

- [MESA825_OVERLAY_DRAFT_2026-12-25.md](docs/hardware/MESA825_OVERLAY_DRAFT_2026-12-25.md) `6315f933…984` — Mesa 825 overlay 草案物化（patch `4231f677…5f0` + mesa-onyx.nix `df04bfd9…88a`，未接线，求值差集恰一件、mesonFlags 相等）；M0 未定版。
- 研究包指针更新：535 条目（532+Mesa 草案文档+overlay 两件，含本批回填；整包哈希以当批汇报为准，取代 532 登记）。

- [CI_LOCAL_CRON_2026-12-25.md](docs/ci/CI_LOCAL_CRON_2026-12-25.md) `cef9c4cf…d8` — CI 本地 cron 入口（ci-local-cron.py `a1beb948…b321`+crontab 示例 `c955c53f…39d`，自测 6/6、全量 107/0/17，未安装未启用）。
- 研究包指针更新：538 条目（535+CI 本地化三件，含本批回填；整包哈希以当批汇报为准，取代 535 登记）。

- [CONSISTENCY_V24_2026-12-25.md](docs/audit/CONSISTENCY_V24_2026-12-25.md) `20aa73b9…2d3a` — V24 轻量审计全绿（证据哈希 60/0/1、回归 107/0/17、链接 2282/0、docs 284/284）；V23-01/02 指针层与 V23-04/08 关闭，R-072 结构未关闭。
- 研究包指针更新：539 条目（538+V24，含本批回填；整包哈希以当批汇报为准，取代 538 登记）。

- [PROBE_STAGE1_PREFLIGHT_SYNTH_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_PREFLIGHT_SYNTH_2026-12-25.md) `55ed5f66…63b` — 探针第一段预检合成演练（脚本 `e1a675c9…f0ea`，自测 23/23、10 类失败全拦、真载荷 `64ae5dd9…31178` 复算一致）；只证逻辑自洽，未碰设备。
- 研究包指针更新：541 条目（539+预检演练文档+脚本，含本批回填；整包哈希以当批汇报为准，取代 539 登记）。

- [USERDATA_COLLECT_WIFI_USB_DRAFT_2026-12-25.md](docs/recovery/USERDATA_COLLECT_WIFI_USB_DRAFT_2026-12-25.md) `d593006a…71fe` — userdata WiFi/USB 采集草案（脚本 `34d0060a…3f78`，dry-run 默认、--execute 拒绝 rc=2、合成 16/16、核心集≈4.89 GiB、relay 拒绝）；真执行须单独授权，未采集。
- 研究包指针更新：543 条目（541+userdata 草案文档+脚本，含本批回填；整包哈希以当批汇报为准，取代 541 登记）。

- [AFTERNOON_SUMMARY_2026-12-25.md](docs/AFTERNOON_SUMMARY_2026-12-25.md) `6a25bf9e…585a` — 下午总结一页纸（51 行，续正午总结；正午后增量均为静态/合成证据，待拍板清单附推荐）。
- 研究包指针更新：544 条目（543+下午总结，含本批回填；整包哈希以当批汇报为准，取代 543 登记）。

- [PROBE_UKI_V5_DUALKEY_DRAFT_2026-12-25.md](docs/kernel/PROBE_UKI_V5_DUALKEY_DRAFT_2026-12-25.md) `6d806bbb…aa39` — 双钥 UKI v5 草案（UKI 40,804,352 B `8195d082…59ab`、initrd 4,580,815 B、草案真源 `9e7c19f8…74382`；assemble 21/21、accept 17/17、SHA256SUMS 5/5）；只证打包/注入形态，专有产物不入研究包。
- 研究包指针更新：545 条目（544+v5 草案文档，含本批回填；整包哈希以当批汇报为准，取代 544 登记）。

- [BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md](docs/nixos/BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md) `58360f99…8fe` — builder 首验清单（官方额度口径 2026-12-25 复核、上传面实查、分级冒烟与回退）；未注册未上传，只证可构建不证可启动。
- 研究包指针更新：546 条目（545+builder 清单，含本批回填；整包哈希以当批汇报为准，取代 545 登记）。

- [UPSTREAM_U2_ONYX_TOML_ISSUE_DRAFT_2026-12-25.md](docs/UPSTREAM_U2_ONYX_TOML_ISSUE_DRAFT_2026-12-25.md) `b696e467…7894` — U2 草稿（本地树 HEAD `96d84de` 源码实查、92 份 toml 普查、补丁 0003 `b01563cb…2935`）；模板默认值仅推断，ABL 运行时接受度未知。
- 研究包指针更新：547 条目（546+U2 草稿，含本批回填；整包哈希以当批汇报为准，取代 546 登记）。

- [L1_WIFI_FIRMWARE_SUPPLY_RECHECK_2026-12-25.md](docs/kernel/L1_WIFI_FIRMWARE_SUPPLY_RECHECK_2026-12-25.md) `8aded959…9828` — 五件六源清单复扫（merged 370/vendor-odm 6,196/独立镜像 2,313/wcn7750 107 行）与字符串上下文；config.ini 日志文案残留新定性，余四件判读不变。
- 研究包指针更新：548 条目（547+WiFi 固件复核，含本批回填；整包哈希以当批汇报为准，取代 547 登记）。

- [BTQCA_LOAD_UA_RECHECK_2026-12-25.md](docs/hardware/BTQCA_LOAD_UA_RECHECK_2026-12-25.md) `090901af…8cc2` — load_uA 上游三表/语义链源码实查与维护者态度；模板沿袭为推断，S3B 共轨投票与模式档位影响运行时未证。
- 研究包指针更新：549 条目（548+btqca 复核，含本批回填；整包哈希以当批汇报为准，取代 548 登记）。

- [TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md](docs/hardware/TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md) `a6b29c37…183d` — 触控选份映射样本反汇编实查（GPIO27/46、value1 选名、Unknown 行为）；本机 GPIO27 电平未采，42 供映射不得反推。
- 研究包指针更新：550 条目（549+触控复核，含本批回填；整包哈希以当批汇报为准，取代 549 登记）。

- [AUDIO_HPD2_USERSPACE_RECHECK_2026-12-25.md](docs/hardware/AUDIO_HPD2_USERSPACE_RECHECK_2026-12-25.md) `6fbb526f…d9358` — H-PD-2 用户态公开依据复核（linux-msm pd-mapper、Qualcomm fastrpc adsprpcd、hexagonrpc 备选与 nixpkgs PR 状态）；开源件可自建 ≠ onyx 固件版本匹配，servreg/rfsa/ACDB 等 onyx 数据未采。
- 研究包指针更新：551 条目（550+音频复核，含本批回填；整包哈希以当批汇报为准，取代 550 登记）。

- [SENSORS_L2_PREP_RECHECK_2026-12-25.md](docs/hardware/SENSORS_L2_PREP_RECHECK_2026-12-25.md) `1f30e4a7…d593` — 传感器 L2 预备复核（闭包五根重跑、odm 64 件实数、pin 求值 libssc/iio-sensor-proxy、stock 链清单）；求值级未构建未运行，servreg/sensorspd/persist 等 onyx 数据未采。
- 研究包指针更新：552 条目（551+传感器复核，含本批回填；整包哈希以当批汇报为准，取代 551 登记）。

- [MODEM_READONLY_ENUM_RECHECK_2026-12-25.md](docs/hardware/MODEM_READONLY_ENUM_RECHECK_2026-12-25.md) `856c56ec…d30` — 基带只读枚举预备复核（闭包四组重跑、MODEM-FW 清单口径、config 实查、pin 求值用户态件）；闭包为符号口径、供给为清单存在性、pin 为求值级，MPSS 启动/注册/数据/语音全部未证。
- 研究包指针更新：553 条目（552+基带复核，含本批回填；整包哈希以当批汇报为准，取代 552 登记）。

- [CAMERA_RAW_DEFERRED_RECHECK_2026-12-25.md](docs/hardware/CAMERA_RAW_DEFERRED_RECHECK_2026-12-25.md) `6f99b831…21b0` — 相机 RAW 后置复核（闭包四根重跑、vendor+odm 合计计数实查、主线驱动公开检索）；闭包为符号口径、供给为清单存在性、三摄装配与 RAW 出图全部未证。
- 研究包指针更新：554 条目（553+相机复核，含本批回填；整包哈希以当批汇报为准，取代 553 登记）。

- [POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md](docs/hardware/POWER_TELEMETRY_CALIB_RECHECK_2026-12-25.md) `ab32c7f1…babd9c` — 电源遥测标定预备复核（闭包七根重跑、battery-guard 合成复跑、阈值口径核对、G-C2/G-C3 协议）；闭包为符号口径、guard 为合成模型，标定实测与服务单元物化全部未证。
- 研究包指针更新：555 条目（554+电源复核，含本批回填；整包哈希以当批汇报为准，取代 554 登记）。

- [BATTERY_GUARD_SERVICE_DRAFT_2026-12-25.md](docs/hardware/BATTERY_GUARD_SERVICE_DRAFT_2026-12-25.md) `4d9fbe4d…673` — battery-guard 服务单元物化草案（模块/守护哈希、未接线 grep 实证、pin 求值三形态、守护自测与合成复跑）；求值级未构建，sysfs 节点/单位/符号与 poweroff 真机行为全部未证。
- 研究包指针更新：558 条目（555+battery-guard 草案文档与模块两件，含本批回填；整包哈希以当批汇报为准，取代 555 登记）。

- [NFC_DEFERRED_RECHECK_2026-12-25.md](docs/hardware/NFC_DEFERRED_RECHECK_2026-12-25.md) `99e0d0a4…9057` — NFC 后置复核（闭包三根重跑、stm_nfc_i2c 字符串/OF alias 实查、双栈清单、pin 求值 neard/libnfc）；闭包为符号口径、供给为清单存在性，本机 dtbo 本体与装配/选份/通路全部未证。
- 研究包指针更新：559 条目（558+NFC 复核，含本批回填；整包哈希以当批汇报为准，取代 558 登记）。

- [PANEL_SELECTION_RECHECK_2026-12-25.md](docs/hardware/PANEL_SELECTION_RECHECK_2026-12-25.md) `72dca86e…6251` — 显示面板选择机制复核（样本 msm_drm.ko 反汇编、cmdline 参数解析与 probe 选节点静态解码）；静态样本口径，本机真实 cmdline 与 ABL 判供全部未证。
- 研究包指针更新：560 条目（559+面板复核，含本批回填；整包哈希以当批汇报为准，取代 559 登记）。

- [CONSISTENCY_V25_2026-12-25.md](docs/audit/CONSISTENCY_V25_2026-12-25.md) `87183abf…f0` — 一致性审计 V25（证据哈希/静态回归/链接实跑、研究包实包与五看板逐字节核对、docs 覆盖与 UKI v4/FD 绑定复算）；全绿仅静态/文件级证据，不构成运行时验证。
- 研究包指针更新：561 条目（560+V25，含本批回填；整包哈希以当批汇报为准，取代 560 登记）。

- [SUMMARY_1300_2026-12-25.md](docs/SUMMARY_1300_2026-12-25.md) `d9a71912…db0b` — 13 点阶段小结（12:31 后增量汇总、三门/待拍板/真机三步）；汇总口径，证据等级以各分项文档为准，不构成运行时验证。
- 研究包指针更新：562 条目（561+13 点小结，含本批回填；整包哈希以当批汇报为准，取代 561 登记）。

- [GPU_KGSL_CLOSURE_RECHECK_2026-12-25.md](docs/hardware/GPU_KGSL_CLOSURE_RECHECK_2026-12-25.md) `a5f1b331…acff9` — GPU kgsl 闭包复核（五根闭包重跑、来源/vermagic 清单核对、protected 名单交集、msm_kgsl 字符串实查）；闭包为符号口径、供给为清单存在性，M0/构建/枚举/渲染全部未证。
- 研究包指针更新：563 条目（562+GPU 复核，含本批回填；整包哈希以当批汇报为准，取代 562 登记）。

- [L0_CLOSURE_RECHECK_2026-12-25.md](docs/kernel/L0_CLOSURE_RECHECK_2026-12-25.md) `6f67cebc…d7ae` — L0 闭包复核（25 根闭包重跑、静态检查与 v3/v4/v5 staging 逐件对账）；闭包为符号口径，DT 供应商闭包与运行时可加载/绑定全部未证。
- 研究包指针更新：564 条目（563+L0 复核，含本批回填；整包哈希以当批汇报为准，取代 563 登记）。

- [KMI_SIGNING_A_RESIDUAL_RECHECK_2026-12-25.md](docs/kernel/KMI_SIGNING_A_RESIDUAL_RECHECK_2026-12-25.md) `5360ed90…04c4` — KMI 签名 (a) 残余复核（CRC/kmi-check/protected 表与 L0 交集静态核对）；运行时拒载/CFI 与 L1/L2 签名面全部未证，不得称签名门全关闭。
- 研究包指针更新：565 条目（564+KMI 复核，含本批回填；整包哈希以当批汇报为准，取代 564 登记）。

- [RECOVERY_BACKBONE_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_BACKBONE_RECHECK_2026-12-25.md) `a0bb7516…ffd3` — 恢复骨干复核（官方包在位、A 集 sha256sum -c、B 集/异地加密件复算、G-D1..G-D8 口径）；文件级证据，通道/ARB/U1 等同/实刷全部未证，恢复骨干未成立。
- 研究包指针更新：566 条目（565+恢复复核，含本批回填；整包哈希以当批汇报为准，取代 565 登记）。

- [RECOVERY_STATUS.md](RECOVERY_STATUS.md) 漂移回填节 — 取代「B 集仅哈希」过时登记（B 集加密上云、★残余仅 userdata、G-D 口径）；登记级证据，通道/ARB/U1 等同/实刷全部未证，恢复骨干未成立。
- 研究包指针更新：566 条目（无新增文件，RECOVERY_STATUS 与五看板回填含本批；整包哈希以当批汇报为准，取代 566 上一批登记）。

- [UEFI_FD_STATIC_RECHECK_2026-12-25.md](docs/boot-chain/UEFI_FD_STATIC_RECHECK_2026-12-25.md) `368f7678…b20` — UEFI FD 静态复核（accept 复跑与 FV/内嵌 FD/DTB 结构核查）；文件级证据，ABL/SEC/HOB/GOP/返回全部未证。
- 研究包指针更新：567 条目（566+FD 复核，含本批回填；整包哈希以当批汇报为准，取代 566 登记）。

- [UKI_V4_STATIC_RECHECK_2026-12-25.md](docs/kernel/UKI_V4_STATIC_RECHECK_2026-12-25.md) `f600c4ce…533` — UKI v4 静态复核（sha256sum -c 与 accept-uki 复跑、节哈希/cmdline/initrd 核对）；文件级证据，ABL/UEFI/内核启动/模块加载全部未证。
- 研究包指针更新：568 条目（567+UKI 复核，含本批回填；整包哈希以当批汇报为准，取代 567 登记）。

- [NIXOS_MINIMAL_EVAL_RECHECK_2026-12-25.md](docs/nixos/NIXOS_MINIMAL_EVAL_RECHECK_2026-12-25.md) `2fb7f2e8…00f` — NixOS minimal 求值复核（断言/kernelParams/lsm/真源哈希复跑核对）；配置级证据，构建/启动/模块加载全部未证。
- 研究包指针更新：569 条目（568+NixOS 复核，含本批回填；整包哈希以当批汇报为准，取代 568 登记）。

- [RISK_R064_R072_RECHECK_2026-12-25.md](docs/risk/RISK_R064_R072_RECHECK_2026-12-25.md) `0b19c1b2…ef84` — R-064 至 R-072 风险复核（残余等级与关闭条件逐条核对）；登记级证据，运行时拒载/CFI、logfs 写面、固件供给与漂移结构全部未关闭。
- 研究包指针更新：570 条目（569+风险复核，含本批回填；整包哈希以当批汇报为准，取代 569 登记）。

- [FIRMWARE_SUPPLY_R070_RECHECK_2026-12-25.md](docs/risk/FIRMWARE_SUPPLY_R070_RECHECK_2026-12-25.md) `fcfd6298…9ed` — R-070 固件供给复核（清单哈希/六源/子集逐项核对）；清单级证据，RTP 映射、AMBIG/bd/面板分叉、布局定版与运行时加载全部未关闭。
- 研究包指针更新：571 条目（570+R-070 复核，含本批回填；整包哈希以当批汇报为准，取代 570 登记）。

- [PARTITION_PL_GATES_RECHECK_2026-12-25.md](docs/recovery/PARTITION_PL_GATES_RECHECK_2026-12-25.md) `8d31f1f3…e5c6` — 分区 PL 门复核（PL-01..09 逐门状态核对）；登记级证据，GPT 快照、COW/OTA 样本、FBE 演练、闭包体积与恢复通道全部未关闭。
- 研究包指针更新：572 条目（571+PL 复核，含本批回填；整包哈希以当批汇报为准，取代 571 登记）。

- [DECISION_LOG_FINALIZED_RECHECK_2026-12-25.md](docs/audit/DECISION_LOG_FINALIZED_RECHECK_2026-12-25.md) `f7d47ca0…edbb` — 决策日志定版项复核（拍板三项/设计定版/未定版逐项核对）；登记级证据，运行时拒载/CFI、探针执行与第二段授权全部未关闭。
- 研究包指针更新：573 条目（572+决策复核，含本批回填；整包哈希以当批汇报为准，取代 572 登记）。

- [SUMMARY_1330_2026-12-25.md](docs/SUMMARY_1330_2026-12-25.md) `12db5bfb…a73` — 13 点半阶段小结（13:01 后增量汇总）；汇总级证据，各结论以所引复核文档为准，真机验证全部未关闭。
- 研究包指针更新：574 条目（573+13 点半小结，含本批回填；整包哈希以当批汇报为准，取代 573 登记）。

- [CONSISTENCY_V26_2026-12-25.md](docs/audit/CONSISTENCY_V26_2026-12-25.md) `545d5ec3…a6a9` — 一致性审计 V26（哈希/指针/重复记账轻量审计）；静态/文件级证据，启动、KMI 运行时、恢复与真机验证全部未关闭。
- 研究包指针更新：575 条目（574+V26，含本批回填；整包哈希以当批汇报为准，取代 574 登记）。

- [SBOM_MANIFEST_RECHECK_2026-12-25.md](docs/ci/SBOM_MANIFEST_RECHECK_2026-12-25.md) `bba5e3c7…9b43` — SBOM 清单复核（manifest/生成器/CycloneDX 复跑核对）；清单级证据，物料完备、许可证合规、schema 官方校验与 CI 启用全部未关闭。
- 研究包指针更新：576 条目（575+SBOM 复核，含本批回填；整包哈希以当批汇报为准，取代 575 登记）。

- [SBOM.md](SBOM.md) `bb304c21…ca12` — SBOM 口径漂移回填节（尾节/§20 过时口径取代）；登记级证据，物料完备、许可证合规、schema 官方校验与 CI 启用全部未关闭。
- 研究包指针更新：576 条目（无新增文件，含本批回填，条目清单与上批逐项一致；整包哈希以当批汇报为准，取代上批登记）。

- [ROADMAP_S_STAGES_RECHECK_2026-12-25.md](docs/audit/ROADMAP_S_STAGES_RECHECK_2026-12-25.md) `709b3e8b…d3cd` — 路线图 S 阶段复核（S0–S8 现行位置逐阶段核对）；登记级证据，探针执行、运行时加载、构建与桌面验证全部未关闭。
- 研究包指针更新：577 条目（576+路线图复核，含本批回填；整包哈希以当批汇报为准，取代 576 登记）。

- [docs/ROADMAP.md](docs/ROADMAP.md) `912fc2c2…d0be` — §19 现行口径补节（§9–§18 时点口径取代）；登记级证据，探针执行、运行时加载、构建与桌面验证全部未关闭。
- 研究包指针更新：577 条目（无新增文件，含本批回填，条目清单与上批逐项一致；整包哈希以当批汇报为准，取代上批登记）。

- [ELAINA_BUILDER_MESA_2026-12-25.md](docs/ELAINA_BUILDER_MESA_2026-12-25.md) `48bfca8c…83e2` — 伊蕾娜 builder/Mesa 结论落盘（额度与 backport 核查转达）；转达级证据，本地未独立复核原文，builder 注册、CI 公开、M0 与上游提交全部未关闭。
- 研究包指针更新：578 条目（577+伊蕾娜结论，含本批回填；整包哈希以当批汇报为准，取代 577 登记）。

- [BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md](docs/nixos/BUILDER_FIRST_TRIAL_CHECKLIST_2026-12-25.md) `e3171ce4…9cd8` — nixbuild 口径回填节（「25 小时/月」措辞取代）；转达级证据，本地未独立复核原文，builder 注册、绑卡、CI 公开与实际构建全部未关闭。
- 研究包指针更新：578 条目（无新增文件，含本批回填，条目清单与上批逐项一致；整包哈希以当批汇报为准，取代上批登记）。

- [ELAINA_MU_SILICIUM_2026-12-25.md](docs/ELAINA_MU_SILICIUM_2026-12-25.md) `13e4329d…8076` — 伊蕾娜 Mu-Silicium 结论落盘（onyx 先例与贡献规范核查转达）；转达级证据，本地未独立复核原文，上游提交、Linux Boot 实测与 USB Host 支持全部未关闭。
- 研究包指针更新：579 条目（578+伊蕾娜 Mu 结论，含本批回填；整包哈希以当批汇报为准，取代 578 登记）。

- [ELAINA_POSTMARKETOS_2026-12-25.md](docs/ELAINA_POSTMARKETOS_2026-12-25.md) `736b345e…1706` — 伊蕾娜 postmarketOS 结论落盘（onyx 支持现状与 SM8750 先例核查转达）；转达级证据，本地未独立复核原文，pmOS 支持、内核上游化与固件再分发全部未关闭。
- 研究包指针更新：580 条目（579+伊蕾娜 pmOS 结论，含本批回填；整包哈希以当批汇报为准，取代 579 登记）。

- [ELAINA_FIRMWARE_2026-12-25.md](docs/ELAINA_FIRMWARE_2026-12-25.md) `066e2531…b767` — 伊蕾娜 firmware 结论落盘（A825 公开来源与 A8xx 收录核查转达）；转达级证据，本地未独立复核原文，firmware 再分发、厂商提交与 GPU 运行时全部未关闭。
- 研究包指针更新：581 条目（580+伊蕾娜 firmware 结论，含本批回填；整包哈希以当批汇报为准，取代 580 登记）。

- [ELAINA_MOBILE_NIXOS_2026-12-25.md](docs/ELAINA_MOBILE_NIXOS_2026-12-25.md) `539620c5…359e` — 伊蕾娜 mobile-nixos 结论落盘（设备支持与 aarch64 cache 核查转达）；转达级证据，本地未独立复核原文，device port、内核/DT/firmware 自建与 builder 全部未关闭。
- 研究包指针更新：582 条目（581+伊蕾娜 mobile 结论，含本批回填；整包哈希以当批汇报为准，取代 581 登记）。

- [ELAINA_ABL_UKI_2026-12-25.md](docs/ELAINA_ABL_UKI_2026-12-25.md) `6af1c962…4e7` — 伊蕾娜 ABL/UKI 结论落盘（ABL 约束与 UKI/EDK2 已知坑核查转达）；转达级证据，本地未独立复核原文，ABL 接受度、GOP/EBS 行为、UKI 上机与 Linux Boot 全部未关闭。
- 研究包指针更新：583 条目（582+伊蕾娜 ABL/UKI 结论，含本批回填；整包哈希以当批汇报为准，取代 582 登记）。

- [ELAINA_UPSTREAMING_2026-12-25.md](docs/ELAINA_UPSTREAMING_2026-12-25.md) `a712aae9…b1aa` — 伊蕾娜上游化结论落盘（SoC 上游化流程与维护者期望核查转达）；转达级证据，本地未独立复核原文，上游提交、平台合入与时间表全部未关闭。
- 研究包指针更新：584 条目（583+伊蕾娜上游化结论，含本批回填；整包哈希以当批汇报为准，取代 583 登记）。

- [ELAINA_AUDIO_WIRELESS_2026-12-25.md](docs/ELAINA_AUDIO_WIRELESS_2026-12-25.md) `d5e13b89…7ea` — 伊蕾娜音频/WiFi/蓝牙结论落盘（mainline 音频/无线现状核查转达）；转达级证据，本地未独立复核原文，WCN7750 主线/供给、WiFi 固件五件、音频 PD/校准全部未关闭。
- 研究包指针更新：585 条目（584+伊蕾娜音频无线结论，含本批回填；整包哈希以当批汇报为准，取代 584 登记）。

- [ELAINA_DISPLAY_POWER_2026-12-25.md](docs/ELAINA_DISPLAY_POWER_2026-12-25.md) `9c1b3efa…5041` — 伊蕾娜显示/触控+电源结论落盘（mainline 显示/触控与电源/充电/suspend 现状核查转达）；转达级证据，本地未独立复核原文，panel/DSC/NT38771 主线、PMIC/charge pump/suspend 全部未关闭。
- 研究包指针更新：586 条目（585+伊蕾娜显示电源结论，含本批回填；整包哈希以当批汇报为准，取代 585 登记）。

- [ELAINA_UFS_USB_2026-12-25.md](docs/ELAINA_UFS_USB_2026-12-25.md) `8343c493…9282` — 伊蕾娜 UFS/USB 结论落盘（mainline UFS/USB/PHY 现状核查转达）；转达级证据，本地未独立复核原文，SM8735 PHY 表、DT 供应商闭包与运行时加载全部未关闭。
- 研究包指针更新：587 条目（586+伊蕾娜 UFS/USB 结论，含本批回填；整包哈希以当批汇报为准，取代 586 登记）。

- [ELAINA_CAMERA_SENSORS_2026-12-25.md](docs/ELAINA_CAMERA_SENSORS_2026-12-25.md) `46eab013…3bc0` — 伊蕾娜相机/传感器结论落盘（mainline 相机/传感器/指纹/NFC 现状核查转达）；转达级证据，本地未独立复核原文，CAMSS 合入、sensor 驱动、SSC registry 与 NFC 判别全部未关闭。
- 研究包指针更新：588 条目（587+伊蕾娜相机传感器结论，含本批回填；整包哈希以当批汇报为准，取代 587 登记）。

- [ELAINA_MODEM_GNSS_2026-12-25.md](docs/ELAINA_MODEM_GNSS_2026-12-25.md) `6a51fa19…c83` — 伊蕾娜 modem/GNSS 结论落盘（mainline modem/GNSS 现状核查转达）；转达级证据，本地未独立复核原文，IPA 版本、NV 写面与只读枚举六门全部未关闭。
- 研究包指针更新：589 条目（588+伊蕾娜 modem/GNSS 结论，含本批回填；整包哈希以当批汇报为准，取代 588 登记）。

- [ELAINA_FINGERPRINT_NFC_HAPTICS_2026-12-25.md](docs/ELAINA_FINGERPRINT_NFC_HAPTICS_2026-12-25.md) `0a543d33…7c7e` — 伊蕾娜指纹/NFC/震动结论落盘（mainline 指纹/NFC/震动现状核查转达）；转达级证据，本地未独立复核原文，TEE/TA、NFC 判别与震动双供/NV 全部未关闭。
- 研究包指针更新：590 条目（589+伊蕾娜指纹/NFC/震动结论，含本批回填；整包哈希以当批汇报为准，取代 589 登记）。

- [ELAINA_CPUFREQ_THERMAL_2026-12-25.md](docs/ELAINA_CPUFREQ_THERMAL_2026-12-25.md) `03d58f50…522b` — 伊蕾娜调频/热管理结论落盘（mainline CPU 调频/热管理/GPU devfreq 现状核查转达）；转达级证据，本地未独立复核原文，EPSS 校准/LMH/A825 OPP 与运行时全部未关闭。
- 研究包指针更新：591 条目（590+伊蕾娜调频热管理结论，含本批回填；整包哈希以当批汇报为准，取代 590 登记）。

- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `011aefcd…ba5e` — 伊蕾娜结论汇总阶段小结（14 份转达结论总览与本地口径修正清单）；转达级证据，本地未独立复核原文，真机三步与各子系统运行时全部未关闭。
- 研究包指针更新：592 条目（591+伊蕾娜结论汇总，含本批回填；整包哈希以当批汇报为准，取代 591 登记）。

- [ELAINA_TEE_NPU_VIRT_2026-12-25.md](docs/ELAINA_TEE_NPU_VIRT_2026-12-25.md) `cb1ee16a…2489` — 伊蕾娜 TEE/NPU/虚拟化三结论落盘（mainline TEE、NPU/CDSP、虚拟化/EL2 现状核查转达）；转达级证据，本地未独立复核原文，qcomtee 可用性、CDSP 固件供给与 EL2 运行时全部未关闭。
- 研究包指针更新：593 条目（592+伊蕾娜 TEE/NPU/虚拟化三结论，含本批回填；整包哈希以当批汇报为准，取代 592 登记）。

- [CONSISTENCY_V27_2026-12-25.md](docs/audit/CONSISTENCY_V27_2026-12-25.md) `77384344…2756` — 一致性审计 V27（哈希/指针/重复记账轻量审计）；静态/文件级证据，启动、KMI 运行时、恢复与真机验证全部未关闭。
- 研究包指针更新：594 条目（593+V27，含本批回填；整包哈希以当批汇报为准，取代 593 登记）。

- [ELAINA_VIDEO_CODEC_2026-12-25.md](docs/ELAINA_VIDEO_CODEC_2026-12-25.md) `60ed100f…ad2e4` — 伊蕾娜视频编解码结论落盘（mainline Iris/Venus 现状核查转达）；转达级证据，本地未独立复核原文，SM8735 VPU 参数、固件签名接受度与运行时全部未关闭。
- 研究包指针更新：595 条目（594+伊蕾娜视频编解码结论，含本批回填；整包哈希以当批汇报为准，取代 594 登记）。

- [ELAINA_PCIE_SMMU_2026-12-25.md](docs/ELAINA_PCIE_SMMU_2026-12-25.md) `612300a0…c470` — 伊蕾娜 PCIe/SMMU 结论落盘（mainline PCIe、SMMU/LLCC 现状核查转达）；转达级证据，本地未独立复核原文，SM8735 数据表/stream、LLCC 数值与运行时全部未关闭。
- 研究包指针更新：596 条目（595+伊蕾娜 PCIe/SMMU 结论，含本批回填；整包哈希以当批汇报为准，取代 595 登记）。

- [ELAINA_CLOCK_2026-12-25.md](docs/ELAINA_CLOCK_2026-12-25.md) `7c2eb6b2…ba1d` — 伊蕾娜时钟结论落盘（mainline 时钟子系统现状核查转达）；转达级证据，本地未独立复核原文，SM8735 compatible/PLL/频率表、corner 映射与运行时全部未关闭。
- 研究包指针更新：597 条目（596+伊蕾娜时钟结论，含本批回填；整包哈希以当批汇报为准，取代 596 登记）。

- [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md) `91636e22…7082` — 待拍板合并清单（已定版单列与 13 项待决五组汇总）；汇总级证据，推荐不等于定版，真机三步、抄存、builder/Mesa/CI 与上游发送全部未关闭。
- 研究包指针更新：598 条目（597+待拍板合并清单，含本批回填；整包哈希以当批汇报为准，取代 597 登记）。

- [ELAINA_PINCTRL_TLMM_2026-12-25.md](docs/ELAINA_PINCTRL_TLMM_2026-12-25.md) `6e5984a1…8e6e` — 伊蕾娜 pinctrl/TLMM 结论落盘（mainline pinctrl 现状核查转达）；转达级证据，本地未独立复核原文，SM8735 pin 数/功能表/PDC 映射/保留清单与运行时全部未关闭。
- 研究包指针更新：599 条目（598+伊蕾娜 pinctrl/TLMM 结论，含本批回填；整包哈希以当批汇报为准，取代 598 登记）。

- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `aacb83e7…44ff` — 伊蕾娜结论汇总更新（19 份结论/720 行阶段小结，新增 TEE/NPU/虚拟化、视频编解码、PCIe/SMMU、时钟、pinctrl/TLMM 五份并入）；转达级证据，本地未独立复核原文，取代原 14 份/543 行口径，真机三步与运行时全部未关闭。
- 研究包指针更新：599 条目（无新增文件，汇总更新+本批回填，条目清单与上批逐项一致；整包哈希以当批汇报为准，取代上批登记）。

- [ELAINA_POWERDOMAIN_IRQ_2026-12-25.md](docs/ELAINA_POWERDOMAIN_IRQ_2026-12-25.md) `e2c773d3…b7d8` — 伊蕾娜电源域/中断结论落盘（mainline 电源域/regulator 与中断现状核查转达）；转达级证据，本地未独立复核原文，SM8735 domain/corner/GDSC 与中断数据表、RPMh 资源 ID、PDC 模式与运行时全部未关闭。
- 研究包指针更新：600 条目（599+伊蕾娜电源域/中断结论，含本批回填；整包哈希以当批汇报为准，取代 599 登记）。

- [ELAINA_DMA_2026-12-25.md](docs/ELAINA_DMA_2026-12-25.md) `7659f8b0…622` — 伊蕾娜 DMA 结论落盘（mainline DMA/GPI/QUP 现状核查转达）；转达级证据，本地未独立复核原文，SM8735 GPI/QUP 映射、SE 固件所有权/eSE 避让与运行时全部未关闭。
- 研究包指针更新：601 条目（600+伊蕾娜 DMA 结论，含本批回填；整包哈希以当批汇报为准，取代 600 登记）。

- [ELAINA_INTERCONNECT_QUP_2026-12-25.md](docs/ELAINA_INTERCONNECT_QUP_2026-12-25.md) `07b39b82…8c38` — 伊蕾娜 interconnect/QUP 结论落盘（mainline interconnect/NoC 与 QUP 串行总线现状核查转达）；转达级证据，本地未独立复核原文，SM8735 拓扑/BCM、QUP/SE 映射、SE 所有权/eSE 避让与运行时全部未关闭。
- 研究包指针更新：602 条目（601+伊蕾娜 interconnect/QUP 结论，含本批回填；整包哈希以当批汇报为准，取代 601 登记）。

- [SUMMARY_1400_2026-12-25.md](docs/SUMMARY_1400_2026-12-25.md) `6c025ead…f57` — 14 点阶段小结（13:30 后增量汇总）；汇总级证据，伊蕾娜结论为转达未本地复核原文，真机三步与运行时全部未关闭。
- 研究包指针更新：603 条目（602+14 点小结，含本批回填；整包哈希以当批汇报为准，取代 602 登记）。

- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `77c8a927…87d` — 伊蕾娜结论汇总再更新（22 份/815 行）；汇总级证据，转达未本地复核原文，真机三步与运行时全部未关闭。
- 研究包指针更新：603 条目（既有汇总文件更新+本批回填，无新增文件；整包哈希以当批汇报为准，取代 603 登记）。

- [CONSISTENCY_V28_2026-12-25.md](docs/audit/CONSISTENCY_V28_2026-12-25.md) `dd203dab…5bb7` — 一致性审计 V28（603 条目时点哈希/指针/覆盖全绿）；静态/文件级证据，真机三步与运行时全部未关闭。
- 研究包指针更新：604 条目（603+一致性 V28，含本批回填；整包哈希以当批汇报为准，取代 603 登记）。

- [ELAINA_REMOTEPROC_SCM_2026-12-25.md](docs/ELAINA_REMOTEPROC_SCM_2026-12-25.md) `0c799786…a44` — 伊蕾娜 remoteproc/SCM 结论落盘（mainline remoteproc 与 SCM 现状核查转达）；转达级证据，本地未独立复核原文，SM8735 PAS ID/carveout/边表/PD、Gunyah 预启动状态、Mu PAS 转发与运行时全部未关闭。
- 研究包指针更新：605 条目（604+伊蕾娜 remoteproc/SCM 结论，含本批回填；整包哈希以当批汇报为准，取代 604 登记）。

- [ELAINA_RPMH_2026-12-25.md](docs/ELAINA_RPMH_2026-12-25.md) `9748ef00…aa4b` — 伊蕾娜 RPMh 结论落盘（mainline RPMh RSC/cmd-db 现状核查转达）；转达级证据，本地未独立复核原文，SM8735 RPMh 资源 ID/cmd-db 保留/TCS 配置与运行时全部未关闭。
- 研究包指针更新：606 条目（605+伊蕾娜 RPMh 结论，含本批回填；整包哈希以当批汇报为准，取代 605 登记）。

- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `28f8bc61…d99e` — 伊蕾娜结论汇总再更新（24 份/878 行）；汇总级证据，转达未本地复核原文，真机三步与运行时全部未关闭。
- 研究包指针更新：606 条目（既有汇总文件更新+本批回填，无新增文件；整包哈希以当批汇报为准，取代 606 登记）。

- [ELAINA_CPUIDLE_2026-12-25.md](docs/ELAINA_CPUIDLE_2026-12-25.md) `7f687737…c697` — 伊蕾娜 cpuidle 结论落盘（mainline cpuidle/CPU 低功耗现状核查转达）；转达级证据，本地未独立复核原文，SM8735 idle 数据表转录复核、UEFI/Gunyah 下 PSCI/OSI 与运行时全部未关闭。
- 研究包指针更新：607 条目（606+伊蕾娜 cpuidle 结论，含本批回填；整包哈希以当批汇报为准，取代 606 登记）。

- [ELAINA_AOSS_QMP_2026-12-25.md](docs/ELAINA_AOSS_QMP_2026-12-25.md) `80e4d1e4…a249` — 伊蕾娜 AOSS/QMP 结论落盘（mainline AOSS/QMP 低功耗现状核查转达）；转达级证据，本地未独立复核原文，SM8735 compatible/节点/mailbox、投票清零清单、residency 验收与运行时全部未关闭。
- 研究包指针更新：608 条目（607+伊蕾娜 AOSS/QMP 结论，含本批回填；整包哈希以当批汇报为准，取代 607 登记）。

- [ELAINA_SMEM_IPCC_SMP2P_2026-12-25.md](docs/ELAINA_SMEM_IPCC_SMP2P_2026-12-25.md) `a4cafd00…e085` — 伊蕾娜 SMEM/IPCC/SMP2P 结论落盘（mainline SMEM/IPCC/SMP2P 现状核查转达）；转达级证据，本地未独立复核原文，SM8735 数值表、EL1 stage-2 映射、outbound 单写者所有权与运行时全部未关闭。
- 研究包指针更新：609 条目（608+伊蕾娜 SMEM/IPCC/SMP2P 结论，含本批回填；整包哈希以当批汇报为准，取代 608 登记）。

- [ELAINA_WATCHDOG_2026-12-25.md](docs/ELAINA_WATCHDOG_2026-12-25.md) `b00deb55…4542` — 伊蕾娜 watchdog 结论落盘（mainline watchdog/WDT 现状核查转达）；转达级证据，本地未独立复核原文，SM8735 归属、Gunyah SMC 注册、MMIO 可用性与运行时全部未关闭。
- 研究包指针更新：610 条目（609+伊蕾娜 watchdog 结论，含本批回填；整包哈希以当批汇报为准，取代 609 登记）。

- [ELAINA_HWSPINLOCK_2026-12-25.md](docs/ELAINA_HWSPINLOCK_2026-12-25.md) `5529ef88…54c` — 伊蕾娜 hwspinlock 结论落盘（mainline hwspinlock/TCSR mutex 现状核查转达）；转达级证据，本地未独立复核原文，SM8735 锁号数值、smem_host_id、AP 侧 SMEM 锁所有权与运行时全部未关闭。
- 研究包指针更新：611 条目（610+伊蕾娜 hwspinlock 结论，含本批回填；整包哈希以当批汇报为准，取代 610 登记）。

- [ELAINA_SPMI_2026-12-25.md](docs/ELAINA_SPMI_2026-12-25.md) `c8623006…d49` — 伊蕾娜 SPMI 结论落盘（mainline SPMI/PMIC 仲裁器现状核查转达）；转达级证据，本地未独立复核原文，onyx SID 清单、APID 所有权、EL1 可见性与运行时全部未关闭。
- 研究包指针更新：612 条目（611+伊蕾娜 SPMI 结论，含本批回填；整包哈希以当批汇报为准，取代 611 登记）。

- [ELAINA_RTC_2026-12-25.md](docs/ELAINA_RTC_2026-12-25.md) `ffa51cb1…e4a9` — 伊蕾娜 RTC 结论落盘（mainline RTC/PMIC RTC 现状核查转达）；转达级证据，本地未独立复核原文，RTC 可读性、节点/SID、offset 策略、alarm 所有权与运行时全部未关闭。
- 研究包指针更新：613 条目（612+伊蕾娜 RTC 结论，含本批回填；整包哈希以当批汇报为准，取代 612 登记）。

- [ELAINA_TCSR_2026-12-25.md](docs/ELAINA_TCSR_2026-12-25.md) `e76e5bd3…b505` — 伊蕾娜 TCSR 结论落盘（mainline TCSR 现状核查转达）；转达级证据，本地未独立复核原文，clkref 归属、syscon 子窗口、dload 偏移与运行时全部未关闭。
- 研究包指针更新：614 条目（613+伊蕾娜 TCSR 结论，含本批回填；整包哈希以当批汇报为准，取代 613 登记）。

- [ELAINA_ADC_2026-12-25.md](docs/ELAINA_ADC_2026-12-25.md) `37bcc1c4…796d` — 伊蕾娜 ADC 结论落盘（mainline PMIC ADC/VADC 现状核查转达）；转达级证据，本地未独立复核原文，主线 Gen3 匹配、Gen4 有无、SDAM 拓扑、通道清洗、标定与运行时全部未关闭。
- 研究包指针更新：615 条目（614+伊蕾娜 ADC 结论，含本批回填；整包哈希以当批汇报为准，取代 614 登记）。

- [ELAINA_TEMP_ALARM_2026-12-25.md](docs/ELAINA_TEMP_ALARM_2026-12-25.md) `7c61eef8…c560` — 伊蕾娜 temp-alarm 结论落盘（mainline PMIC temp-alarm 现状核查转达）；转达级证据，本地未独立复核原文，主线匹配、本机 zone 对账、PMIC revision/stage2、阈值所有权与运行时全部未关闭。
- 研究包指针更新：616 条目（615+伊蕾娜 temp-alarm 结论，含本批回填；整包哈希以当批汇报为准，取代 615 登记）。

- [ELAINA_PON_2026-12-25.md](docs/ELAINA_PON_2026-12-25.md) `076c41b3…061` — 伊蕾娜 PON 结论落盘（mainline PMIC PON/按键与重启原因现状核查转达）；转达级证据，本地未独立复核原文，主线匹配、SDAM 通道、固件读取位置、权威写入者、其余按键接线与运行时全部未关闭。
- 研究包指针更新：617 条目（616+伊蕾娜 PON 结论，含本批回填；整包哈希以当批汇报为准，取代 616 登记）。

- [ELAINA_PMIC_GPIO_2026-12-25.md](docs/ELAINA_PMIC_GPIO_2026-12-25.md) `3630365d…34ab` — 伊蕾娜 PMIC GPIO 结论落盘（mainline PMIC GPIO/pinctrl 现状核查转达）；转达级证据，本地未独立复核原文，SID/APID/EL1、远程归属清单、func 语义表与运行时全部未关闭。
- 研究包指针更新：618 条目（617+伊蕾娜 PMIC GPIO 结论，含本批回填；整包哈希以当批汇报为准，取代 617 登记）。

- [ELAINA_SDAM_2026-12-25.md](docs/ELAINA_SDAM_2026-12-25.md) `5c78f20a…1538` — 伊蕾娜 SDAM 结论落盘（mainline PMIC SDAM/nvmem 现状核查转达）；转达级证据，本地未独立复核原文，SDAM 实例清单/分配、固件协议、共享状态所有权、PSCRR 配置状态与运行时全部未关闭。
- 研究包指针更新：619 条目（618+伊蕾娜 SDAM 结论，含本批回填；整包哈希以当批汇报为准，取代 618 登记）。

- [ELAINA_LPG_2026-12-25.md](docs/ELAINA_LPG_2026-12-25.md) `35cbbeb7…13f` — 伊蕾娜 LPG 结论落盘（mainline PMIC LPG/PWM 现状核查转达）；转达级证据，本地未独立复核原文，通道装配、与 AW21024 重叠判别、通道所有权、PPG/SDAM/PBS、RGB 修复基线与运行时全部未关闭。
- 研究包指针更新：620 条目（619+伊蕾娜 LPG 结论，含本批回填；整包哈希以当批汇报为准，取代 619 登记）。

- [ELAINA_LED_FLASH_2026-12-25.md](docs/ELAINA_LED_FLASH_2026-12-25.md) `aaf4f95c…4716` — 伊蕾娜 LED/闪光灯结论落盘（mainline PMIC LED/闪光灯现状核查转达）；转达级证据，本地未独立复核原文，主线匹配、safety timer 形态、SID/APID/EL1、charger 联动、双系统残留与运行时全部未关闭。
- 研究包指针更新：621 条目（620+伊蕾娜 LED/闪光灯结论，含本批回填；整包哈希以当批汇报为准，取代 620 登记）。

- [CONSISTENCY_V29_2026-12-25.md](docs/audit/CONSISTENCY_V29_2026-12-25.md) `ab30be54…45f` — 一致性 V29 轻量复核（哈希/指针/重复记账，只报不改）；静态/文件级证据，证据哈希 60/0/1、回归 109/0/17、链接 2769/0，docs 双索引并集覆盖、重复记账存量 25 条、R-072 结构与三门全部未关闭。
- 研究包指针更新：622 条目（621+一致性 V29 复核，含本批回填；整包哈希以当批汇报为准，取代 621 登记）。

- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `8778f536…2230` — 伊蕾娜结论汇总再更新（39 份结论/1318 行总览）；转达级证据，本地未独立复核原文，每代数据、firmware 再分发、TZ/Gunyah/PMIC 所有权与运行时全部未关闭。
- 研究包指针更新：622 条目（既有汇总文件更新+本批回填，无新增文件，条目清单不变；整包哈希以当批汇报为准，取代此前 622 登记）。

- [SUMMARY_1430_2026-12-25.md](docs/SUMMARY_1430_2026-12-25.md) `9294166a…d587` — 14 点半阶段小结（14:00 后增量与三门/待拍板总览）；文件级证据，伊蕾娜结论为转达未本地复核原文，真机三步、运行时与恢复全部未关闭。
- 研究包指针更新：623 条目（622+14 点半小结，含本批回填；整包哈希以当批汇报为准，取代 622 登记）。

- [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md) `4dd693f5…9fba1` — 待拍板清单复核更新（A–E 共 13 项与推荐不变）；文件级证据，推荐不等于定版，无一项被实施/接线/发送/注册，三门与运行时全部未关闭。
- 研究包指针更新：623 条目（既有待拍板文件更新+本批回填，无新增文件，条目清单不变；整包哈希以当批汇报为准，取代此前 623 登记）。

- [RISK_REGISTER_RECHECK_2026-12-25.md](docs/risk/RISK_REGISTER_RECHECK_2026-12-25.md) `504ea8b9…e69` — 风险登记复核（本体计数口径、尾部滞后、R-064..R-072 残余与登记缺口）；文件级证据，伊蕾娜所有权类结论为转达未本地复核原文，登记正文未改、缺口未编号，任何条目未预关，三门与运行时全部未关闭。
- 研究包指针更新：624 条目（623+风险登记复核，含本批回填；整包哈希以当批汇报为准，取代 623 登记）。

- [RISK_REGISTER.md](RISK_REGISTER.md) `5bca20ed…ed27` — 风险登记下午定版回填（523→599 行 append-only）；文件级证据，所有权类缺口为伊蕾娜转达未本地复核原文且未编号，R-064..R-072 无一整体关闭、R-072 结构未关闭，三门与运行时全部未关闭。
- 研究包指针更新：624 条目（既有风险登记文件更新+本批回填，无新增文件，条目清单不变；整包哈希以当批汇报为准，取代此前 624 登记）。

- [DECISION_LOG.md](DECISION_LOG.md) `d7307d68…d2d5bd` — 决策日志漂移回填（296→327 行 append-only）；文件级证据，分享规则为协作规则不改变三门/探针授权边界，推荐不等于定版、无新增技术定版，三门与运行时全部未关闭。
- 研究包指针更新：624 条目（既有决策日志文件更新+本批回填，无新增文件，条目清单不变；整包哈希以当批汇报为准，取代此前 624 登记）。

- [ROADMAP_DRIFT_RECHECK_2026-12-25.md](docs/audit/ROADMAP_DRIFT_RECHECK_2026-12-25.md) `74c6fb32…e19` — 路线图漂移复核（本体时点口径、§19 后增量与计数漂移、阶段无漂移）；文件级证据，伊蕾娜结论为转达未本地复核原文，路线图正文未改、时点行未 append，三门与运行时全部未关闭。
- 研究包指针更新：625 条目（624+路线图漂移复核，含本批回填；整包哈希以当批汇报为准，取代 624 登记）。

- [SBOM_DRIFT_RECHECK_2026-12-25.md](docs/ci/SBOM_DRIFT_RECHECK_2026-12-25.md) `1dacabfc…e075` — SBOM 漂移复核（本体无漂移、计数指针滞后与覆盖残余）；文件级证据，SBOM 只记录声明输入、不证明来源/许可证合规/可复现/物料完备，schema 未官方校验，三门与运行时全部未关闭。
- 研究包指针更新：626 条目（625+SBOM 漂移复核，含本批回填；整包哈希以当批汇报为准，取代 625 登记）。

- [RECOVERY_DRIFT_RECHECK_2026-12-25.md](docs/recovery/RECOVERY_DRIFT_RECHECK_2026-12-25.md) `14bba61f…d5c` — 恢复状态漂移复核（本体无实质漂移、文件级复算与 G-D 缺口）；文件级证据，未解密、未读口令，通道零验证、实刷零次、恢复骨干未成立，三门与运行时全部未关闭。
- 研究包指针更新：627 条目（626+恢复状态漂移复核，含本批回填；整包哈希以当批汇报为准，取代 626 登记）。

- [CONSISTENCY_V30_2026-12-25.md](docs/audit/CONSISTENCY_V30_2026-12-25.md) `35689825…8b77a` — 一致性 V30 轻量复核（哈希/指针/重复记账）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，伊蕾娜结论为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：628 条目（627+一致性 V30 复核，含本批回填；整包哈希以当批汇报为准，取代 627 登记）。

- [BUILD_MATRIX_DRIFT_RECHECK_2026-12-25.md](docs/ci/BUILD_MATRIX_DRIFT_RECHECK_2026-12-25.md) `0490b3be…ef47` — 构建矩阵漂移复核（本体时点口径、尾节后增量与未构建行）；文件级证据，静态 accept 不构成启动/KMI 运行时/恢复/真机验证，草案未接线不得称已集成，三门与运行时全部未关闭。
- 研究包指针更新：629 条目（628+构建矩阵漂移复核，含本批回填；整包哈希以当批汇报为准，取代 628 登记）。

- [DRIVER_MATRIX_DRIFT_RECHECK_2026-12-25.md](docs/hardware/DRIVER_MATRIX_DRIFT_RECHECK_2026-12-25.md) `e8e32f39…04bc704a` — 驱动矩阵漂移复核（本体时点口径、总矩阵滞后行与尾节后增量）；文件级证据，闭包/样本/静态证据不构成加载/绑定/运行时验证，伊蕾娜结论为转达未本地复核原文，矩阵正文未改、时点行未 append，三门与运行时全部未关闭。
- 研究包指针更新：630 条目（629+驱动矩阵漂移复核，含本批回填；整包哈希以当批汇报为准，取代 629 登记）。

- [MAINLINE_MIGRATION_DRIFT_RECHECK_2026-12-25.md](docs/kernel/MAINLINE_MIGRATION_DRIFT_RECHECK_2026-12-25.md) `18942700…43b2c` — 主线迁移路线漂移复核（本体时点口径、尾节/正文滞后行与尾节后增量）；文件级证据，样本/静态证据不构成加载/绑定/运行时验证，伊蕾娜结论为转达未本地复核原文，路线图正文未改、时点行未 append，三门与运行时全部未关闭。
- 研究包指针更新：631 条目（630+主线迁移路线漂移复核，含本批回填；整包哈希以当批汇报为准，取代 630 登记）。

- [PROJECT_STATUS_BOARD_DRIFT_RECHECK_2026-12-25.md](docs/audit/PROJECT_STATUS_BOARD_DRIFT_RECHECK_2026-12-25.md) `810af7f6…d813` — 项目状态看板漂移复核（本体一致性、文首时点口径与计数指针）；文件级证据，静态一致不构成启动/KMI 运行时/恢复/真机验证，伊蕾娜结论为转达未本地复核原文，看板正文未改、时点指针行未 append，三门与运行时全部未关闭。
- 研究包指针更新：632 条目（631+项目状态看板漂移复核，含本批回填；整包哈希以当批汇报为准，取代 631 登记）。

- [SUMMARY_1500_2026-12-25.md](docs/SUMMARY_1500_2026-12-25.md) `e85f18b2…0cc16` — 15 点阶段小结（14:30 后增量汇总）；文件级证据，静态/登记证据不构成启动/KMI 运行时/恢复/真机验证，伊蕾娜结论为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：633 条目（632+15 点阶段小结，含本批回填；整包哈希以当批汇报为准，取代 632 登记）。

- [EVIDENCE_INDEX_DRIFT_RECHECK_2026-12-25.md](docs/audit/EVIDENCE_INDEX_DRIFT_RECHECK_2026-12-25.md) `75f56278…37db` — 证据索引漂移复核（本体一致性、覆盖口径与登记缺口）；文件级证据，静态一致不构成启动/KMI 运行时/恢复/真机验证，伊蕾娜结论为转达未本地复核原文，索引正文未改，三门与运行时全部未关闭。
- 研究包指针更新：634 条目（633+证据索引漂移复核，含本批回填；整包哈希以当批汇报为准，取代 633 登记）。

- [RESEARCH_INDEX_DRIFT_RECHECK_2026-12-25.md](docs/audit/RESEARCH_INDEX_DRIFT_RECHECK_2026-12-25.md) `60d0390a…db67` — 研究索引漂移复核（本体一致性、覆盖口径与登记缺口）；文件级证据，静态一致不构成启动/KMI 运行时/恢复/真机验证，伊蕾娜结论为转达未本地复核原文，索引正文未改，三门与运行时全部未关闭。
- 研究包指针更新：635 条目（634+研究索引漂移复核，含本批回填；整包哈希以当批汇报为准，取代 634 登记）。

- [CHANGELOG_DRIFT_RECHECK_2026-12-25.md](docs/audit/CHANGELOG_DRIFT_RECHECK_2026-12-25.md) `bfc3b07f…0faf5` — 变更日志漂移复核（本体一致性、计数结构漂移与历史口径）；文件级证据，静态一致不构成启动/KMI 运行时/恢复/真机验证，伊蕾娜结论为转达未本地复核原文，日志正文未改，三门与运行时全部未关闭。
- 研究包指针更新：636 条目（635+变更日志漂移复核，含本批回填；整包哈希以当批汇报为准，取代 635 登记）。

- [TASK_BOARD_DRIFT_RECHECK_2026-12-25.md](docs/audit/TASK_BOARD_DRIFT_RECHECK_2026-12-25.md) `1d186a20…8b548e` — 任务板漂移复核（本体一致性、计数结构漂移与历史口径）；文件级证据，静态一致不构成启动/KMI 运行时/恢复/真机验证，伊蕾娜结论为转达未本地复核原文，任务板正文未改，三门与运行时全部未关闭。
- 研究包指针更新：637 条目（636+任务板漂移复核，含本批回填；整包哈希以当批汇报为准，取代 636 登记）。

- [PROJECT_STATUS_DRIFT_RECHECK_2026-12-25.md](docs/audit/PROJECT_STATUS_DRIFT_RECHECK_2026-12-25.md) `ee63c35b…1ee69` — 项目状态漂移复核（本体一致性、计数结构漂移与历史口径）；文件级证据，静态一致不构成启动/KMI 运行时/恢复/真机验证，伊蕾娜结论为转达未本地复核原文，项目状态正文未改，三门与运行时全部未关闭。
- 研究包指针更新：638 条目（637+项目状态漂移复核，含本批回填；整包哈希以当批汇报为准，取代 637 登记）。

- [CONSISTENCY_V31_2026-12-25.md](docs/audit/CONSISTENCY_V31_2026-12-25.md) `a77e1113…a933` — 一致性 V31 轻量复核（哈希/指针/重复记账）；文件级证据，静态一致不构成启动/KMI 运行时/恢复/真机验证，伊蕾娜结论为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：639 条目（638+一致性 V31 复核，含本批回填；整包哈希以当批汇报为准，取代 638 登记）。

- [SUMMARY_1530_2026-12-25.md](docs/SUMMARY_1530_2026-12-25.md) `9d53acac…9e71` — 15 点半阶段小结（15 点后增量与三门残余）；文件级证据，静态一致不构成启动/KMI 运行时/恢复/真机验证，伊蕾娜结论为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：640 条目（639+15 点半小结，含本批回填；整包哈希以当批汇报为准，取代 639 登记）。

- [PENDING_DECISIONS_2026-12-25.md](docs/PENDING_DECISIONS_2026-12-25.md) `9af81ee9…516f` — 待拍板清单复核更新（A–E 共 13 项与推荐不变）；文件级证据，推荐不等于定版，无一项被实施/接线/发送/注册，伊蕾娜结论为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：640 条目（既有待拍板清单更新+本批回填，无新增文件，条目清单不变；整包哈希以当批汇报为准，取代上批 640 登记）。

- [RISK_REGISTER_RECHECK_2026-12-25.md](docs/risk/RISK_REGISTER_RECHECK_2026-12-25.md) `1bfafe76…5f37` — 风险登记复核更新（下午定版回填与残余/缺口）；文件级证据，静态一致不构成启动/KMI 运行时/恢复/真机验证，所有权类风险只报未编号，伊蕾娜结论为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：640 条目（既有风险登记复核更新+本批回填，无新增文件，条目清单不变；整包哈希以当批汇报为准，取代上批 640 登记）。

- [SUMMARY_1600_2026-12-25.md](docs/SUMMARY_1600_2026-12-25.md) `b5925623…b5d8` — 16 点阶段小结（15 点半后增量与三门残余）；文件级证据，静态一致不构成启动/KMI 运行时/恢复/真机验证，伊蕾娜结论为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：641 条目（640+16 点小结，含本批回填；整包哈希以当批汇报为准，取代 640 登记）。

- [ELAINA_MPP_AMUX_2026-12-25.md](docs/ELAINA_MPP_AMUX_2026-12-25.md) `b75dde10…fd4c` — 伊蕾娜 MPP/AMUX 结论（近代无 MPP 节点、ADC AMUX 经 SDAM 路由）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 vendor mpp 形态样本级已知、mainline 节点未验，三门与运行时全部未关闭。
- [ELAINA_WLED_2026-12-25.md](docs/ELAINA_WLED_2026-12-25.md) `6226b4b0…a2c4` — 伊蕾娜 WLED/背光结论（qcom-wled 停 PM8150L、AMOLED 走 DDIC）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 DCS 背光已登记、LPG 装配未证，三门与运行时全部未关闭。
- [ELAINA_CHARGER_FG_2026-12-25.md](docs/ELAINA_CHARGER_FG_2026-12-25.md) `2f0afc4f…37d6` — 伊蕾娜 charger/fuel gauge 结论（pmic-glink+battmgr/ADSP、90W 非目标）；文件级证据，伊蕾娜结论为转达未本地复核原文，ishtar 为他机先例、本地 H-PD-2 BLOCKED，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `0963d8c4…25f` — 伊蕾娜结论汇总增补（39→42 份，260→297 行）；文件级证据，均为转达未本地复核原文，16 点小结上批已记账不重复，三门与运行时全部未关闭。
- 研究包指针更新：644 条目（641+伊蕾娜三结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 641 登记）。

- [CONSISTENCY_V32_2026-12-25.md](docs/audit/CONSISTENCY_V32_2026-12-25.md) `db752031…3def` — 一致性 V32 轻量复核（哈希/指针/重复记账）；文件级证据，静态一致不构成启动/KMI 运行时/恢复/真机验证，伊蕾娜结论为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：645 条目（644+一致性 V32 复核，含本批回填；整包哈希以当批汇报为准，取代 644 登记）。

- [ELAINA_TSENS_2026-12-25.md](docs/ELAINA_TSENS_2026-12-25.md) `abb7d983…6036` — 伊蕾娜 TSENS 热传感器结论（qcom-tsens/v2 fallback、LMH+EPSS 闭环、critical-only）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 TSENS×4/39 区映射样本级在册、校准/LMH 阈值未知，三门与运行时全部未关闭。
- [ELAINA_USB_TYPEC_PD_2026-12-25.md](docs/ELAINA_USB_TYPEC_PD_2026-12-25.md) `96339053…34ee` — 伊蕾娜 USB Type-C/PD 结论（PMIC GLINK+UCSI、PD 状态机在固件/aDSP、suspend 插拔坑）；文件级证据，伊蕾娜结论为转达未本地复核原文，ishtar 为他机先例、本地 H-PD-2 BLOCKED，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `9390790b…4412` — 伊蕾娜结论汇总增补（42→44 份，297→333 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：647 条目（645+伊蕾娜两结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 645 登记）。

- [ELAINA_DDR_DEVFREQ_BWMON_2026-12-25.md](docs/ELAINA_DDR_DEVFREQ_BWMON_2026-12-25.md) `ff962a15…b228` — 伊蕾娜 DDR devfreq/bwmon 结论（无 DDR 控制器驱动、投票定频、两路径与三坑）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 qnoc-tuna/qcom-dcvs 样本级在册、拓扑/OPP/bwmon/LLCC 表未采集，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `d8d40334…d8a` — 伊蕾娜结论汇总增补（44→45 份，333→368 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：648 条目（647+伊蕾娜 DDR 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 647 登记）。

- [ELAINA_CPU_TOPOLOGY_EM_2026-12-25.md](docs/ELAINA_CPU_TOPOLOGY_EM_2026-12-25.md) `bddb2c99…59a` — 伊蕾娜 CPU 拓扑与能效模型结论（框架成熟数值是难点、厂商初始值不可信、无小核四档推断）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 cpu-map/四域/capacity 样本级在册、coeff 未登记，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `df5c4020…30e` — 伊蕾娜结论汇总增补（45→46 份，368→401 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：649 条目（648+伊蕾娜 CPU 拓扑结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 648 登记）。

- [ELAINA_DSI_MDSS_DPU_2026-12-25.md](docs/ELAINA_DSI_MDSS_DPU_2026-12-25.md) `563669c7…51a` — 伊蕾娜 DSI PHY/MDSS/DPU 结论（PHY 代际差异、零售验证薄弱、DSC/TE、GOP 保底）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地面板已闭合按 DSC 核实、DDIC/lane/TE/LTPO 未定版，三门与运行时全部未关闭。
- [ELAINA_PERF_PMU_CORESIGHT_2026-12-25.md](docs/ELAINA_PERF_PMU_CORESIGHT_2026-12-25.md) `57c0718e…fe67` — 伊蕾娜 perf PMU/CoreSight 结论（通用 PMU、L2/LLCC 无专用 PMU、CoreSight 缺拓扑与电源域）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 ARM_PMUV3 在册节点未验、CORESIGHT 未启用，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `bd1bc56d…a79` — 伊蕾娜结论汇总增补（46→48 份，401→465 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：651 条目（649+伊蕾娜两结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 649 登记）。

- [CONSISTENCY_V33_2026-12-25.md](docs/audit/CONSISTENCY_V33_2026-12-25.md) `72ef8444…1b9f0` — 一致性 V33 轻量复核（哈希/指针/重复记账全绿）；文件级证据，伊蕾娜 48 份结论为转达未本地复核原文，三门与运行时全部未关闭。
- [ELAINA_THERMAL_COOLING_2026-12-25.md](docs/ELAINA_THERMAL_COOLING_2026-12-25.md) `dc4696e6…625` — 伊蕾娜 thermal cooling 结论（LMH/devfreq 分工、power_allocator 无前提、skin 缺口）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 vendor 骨架样本级在册、L0 不改 trip、skin 未立项，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `8700ca2a…20d` — 伊蕾娜结论汇总增补（48→49 份，465→501 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：653 条目（651+V33 复核与伊蕾娜 thermal 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 651 登记）。

- [ELAINA_USB_PHY_2026-12-25.md](docs/ELAINA_USB_PHY_2026-12-25.md) `b91168cb…fe8a` — 伊蕾娜 USB PHY 结论（eUSB2/repeater/QMP 形态、表不可复制、四坑）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 dtbo repeater 节点与 vendor SNPS 模块名样本级在册、表数值未采集、PMIC 实例/EL1 未判明，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `e1665656…255` — 伊蕾娜结论汇总增补（49→50 份，501→538 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：654 条目（653+伊蕾娜 USB PHY 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 653 登记）。

- [ELAINA_ADRENO_GMU_DEVFREQ_2026-12-25.md](docs/ELAINA_ADRENO_GMU_DEVFREQ_2026-12-25.md) `c09fce4b…2889` — 伊蕾娜 Adreno GMU/GPU devfreq 结论（GMU 框架、固件分工、ACD clamp、zap/PAS 风险）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 kgsl 闭包与 mainline 不同层、仅 gen80600_gmu.bin 一名在表、SQE/AQE 形态未知、M0 待拍板，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `d41da960…103f` — 伊蕾娜结论汇总增补（50→51 份，538→578 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：655 条目（654+伊蕾娜 Adreno GMU 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 654 登记）。

- [ELAINA_AUDIO_CODEC_WCD_WSA_2026-12-25.md](docs/ELAINA_AUDIO_CODEC_WCD_WSA_2026-12-25.md) `9f154677…a2ef` — 伊蕾娜音频 codec 结论（框架成熟、零售板级卡点、扬声器保护）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地拓扑 WCD9378+2×AW882xx+2×SIA91xx 已定版、WSA 疑超集、H-PD-2 BLOCKED，三门与运行时全部未关闭。
- [ELAINA_WIFI_ATH12K_WCN_2026-12-25.md](docs/ELAINA_WIFI_ATH12K_WCN_2026-12-25.md) `7cc2ccc8…f781` — 伊蕾娜 WiFi ath12k/WCN 结论（7850 先例、7880 不支持、board/SAR/suspend 坑）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 WCN7750+icnss2 已定、786x 推断不采信、固件五件未决 R-070 未满足，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `7307e567…393` — 伊蕾娜结论汇总增补（51→53 份，578→663 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：657 条目（655+伊蕾娜两结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 655 登记）。

- [ELAINA_UFS_PHY_HOST_2026-12-25.md](docs/ELAINA_UFS_PHY_HOST_2026-12-25.md) `70e12407…abf1` — 伊蕾娜 UFS PHY/host 结论（QMP 表逐 SoC、MCQ/ICE、retention）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 vendor 闭包与 dtbo 启用样本级在册、运行时零验证、表数值未采集、PL-05 未实测，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `8bf1c1e2…cfcf` — 伊蕾娜结论汇总增补（53→54 份，663→710 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：658 条目（657+伊蕾娜 UFS PHY/host 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 657 登记）。

- [ELAINA_BLUETOOTH_HCI_QCA_WCN_2026-12-25.md](docs/ELAINA_BLUETOOTH_HCI_QCA_WCN_2026-12-25.md) `8762e81c…7356` — 伊蕾娜蓝牙 hci_qca/WCN 结论（hci_qca 先例、IBS/波特率/coex 坑）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 WCN7750 已定、786x 推断不采信、orn*10 已闭、load_uA 0+TODO，三门与运行时全部未关闭。
- [ELAINA_TOUCH_2026-12-25.md](docs/ELAINA_TOUCH_2026-12-25.md) `53ffd1c4…12ef` — 伊蕾娜触控结论（零售先例、驱动家族、no-flash 固件）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 NT38771+THP 已定、双供选名只看 GPIO27、93 件闭包运行时零验证，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `a951b7f3…b9e9` — 伊蕾娜结论汇总增补（54→56 份，710→837 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：660 条目（658+伊蕾娜两结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 658 登记）。

- [ELAINA_MODEM_IPA_2026-12-25.md](docs/ELAINA_MODEM_IPA_2026-12-25.md) `52a1bc9d…bf68` — 伊蕾娜 modem IPA 数据面结论（IPA 上游、分层故障、守护进程）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地闭包在册供给≠可打包、config 未设、rmtfs 命中 0、X75 未证实、B 集已加密上云，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `4a5ff2c8…55d7` — 伊蕾娜结论汇总增补（56→57 份，837→894 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：661 条目（660+伊蕾娜 modem IPA 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 660 登记）。

- [CONSISTENCY_V34_2026-12-25.md](docs/audit/CONSISTENCY_V34_2026-12-25.md) `f51d2deb…9274` — 一致性 V34 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- [ELAINA_GNSS_LOC_2026-12-25.md](docs/ELAINA_GNSS_LOC_2026-12-25.md) `ebcc9ed0…a69ed` — 伊蕾娜 GNSS/定位 LOC 结论（modem 固件、QRTR LOC 链、XTRA/SUPL）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 MM/libqmi 在 pin、通路未裁决六门未满足、频段只作待核线索，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `751959b6…f68f` — 伊蕾娜结论汇总增补（57→58 份，894→956 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：663 条目（661+V34 复核与伊蕾娜 GNSS 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 661 登记）。

- [ELAINA_CAMERA_CAMSS_2026-12-25.md](docs/ELAINA_CAMERA_CAMSS_2026-12-25.md) `ee9c3054…f40` — 伊蕾娜相机 CAMSS 结论（CAMSS 代际、IFE/OPE/ICP、sensor）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 IMX882/OV08F/OV20B40 双供以本地为准、LYT-600 未证实、RAW 后置可用相机排除，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `5ae131a0…e71` — 伊蕾娜结论汇总增补（58→59 份，956→1008 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：664 条目（663+伊蕾娜相机 CAMSS 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 663 登记）。

- [ELAINA_FINGERPRINT_2026-12-25.md](docs/ELAINA_FINGERPRINT_2026-12-25.md) `eccd6ebd…2ced` — 伊蕾娜指纹结论（屏下光学、QSEE/QTEE、社区参照）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 Goodix/jiiov 双 HAL 本机装配未知、mi_fp 闭包在册、排除不立项，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `978957fa…367a` — 伊蕾娜结论汇总增补（59→60 份，1008→1060 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：665 条目（664+伊蕾娜指纹结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 664 登记）。

- [ELAINA_NFC_2026-12-25.md](docs/ELAINA_NFC_2026-12-25.md) `53830ec8…a7a` — 伊蕾娜 NFC 结论（料号、驱动家族、读卡目标）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地双栈并存装配未知、ST21NFC 与节点不匹配、qsn 选份未知、后置 L0 OUT，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `d267681c…985` — 伊蕾娜结论汇总增补（60→61 份，1060→1117 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：666 条目（665+伊蕾娜 NFC 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 665 登记）。

- [ELAINA_HAPTICS_2026-12-25.md](docs/ELAINA_HAPTICS_2026-12-25.md) `59c67475…d724` — 伊蕾娜震动马达结论（binding/驱动、零售实测、参数风险）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 AW8697/SIH6887 双供已登记装配与通路判别未知、NV 与升压编码未知、L2/后置，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `0d06b234…eda0` — 伊蕾娜结论汇总增补（61→62 份，1117→1172 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：667 条目（666+伊蕾娜震动马达结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 666 登记）。

- [CONSISTENCY_V35_2026-12-25.md](docs/audit/CONSISTENCY_V35_2026-12-25.md) `cc316701…b507` — 一致性 V35 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- [ELAINA_VIDEO_IRIS_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_IRIS_DEEP_2026-12-25.md) `410ad62f…2544` — 伊蕾娜视频 Iris 深查结论（代际、零售固件、PAS）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 iris 无 SM8735 资源、EVA/VPU 只登记、R-070 未满足、视频未立项，三门与运行时全部未关闭。
- [ELAINA_SENSORS_SSC_2026-12-25.md](docs/ELAINA_SENSORS_SSC_2026-12-25.md) `5e6ff20b…b5e8` — 伊蕾娜传感器 SSC 结论（sensor PD、libssc/proxy、先例）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 stock 链在册、pin 求值级、H-PD-2 BLOCKED、L2 可预备 L0 OUT，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `3d77eae8…5df` — 伊蕾娜结论汇总增补（62→64 份，1172→1252 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：670 条目（667+V35 复核与伊蕾娜 Iris/SSC 两结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 667 登记）。

- [ELAINA_PCIE_DEEP_2026-12-25.md](docs/ELAINA_PCIE_DEEP_2026-12-25.md) `26fc4308…e8a` — 伊蕾娜 PCIe 深查结论（RC/PHY、WCN、SAR/coex）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 WCN7750+icnss2、PCIe disabled、ath12k 无条目、单 RC 推断不采信、L1 预备，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `b0fb8299…2f8` — 伊蕾娜结论汇总增补（64→65 份，1252→1317 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：671 条目（670+伊蕾娜 PCIe 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 670 登记）。

- [CONSISTENCY_V36_2026-12-25.md](docs/audit/CONSISTENCY_V36_2026-12-25.md) `cf6f9b2d…dcf2` — 一致性 V36 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- [ELAINA_VOLTE_IMS_2026-12-25.md](docs/ELAINA_VOLTE_IMS_2026-12-25.md) `7c99c00f…d6e` — 伊蕾娜 VoLTE/IMS 结论（imsd/81voltd 两路、同代先例、打包缺口）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地语音/IMS/紧急呼叫排除不变、imsd 只登记远期候选、前置链全未证，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `34cac763…535` — 伊蕾娜结论汇总增补（65→66 份，1317→1386 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：673 条目（671+V36 复核与伊蕾娜 VoLTE/IMS 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 671 登记）。

- [ELAINA_PANEL_DDIC_2026-12-25.md](docs/ELAINA_PANEL_DDIC_2026-12-25.md) `6284781e…e81` — 伊蕾娜 panel/DDIC 结论（驱动形态、DSC/LTPO、FOD/HBM）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地面板已闭合、DDIC/slice/TE/LTPO 未定版、L0 framebuffer IN 触控 OUT，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `e855952f…fb9` — 伊蕾娜结论汇总增补（66→67 份，1386→1464 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：674 条目（673+伊蕾娜 panel/DDIC 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 673 登记）。

- [ELAINA_ESIM_UIM_2026-12-25.md](docs/ELAINA_ESIM_UIM_2026-12-25.md) `a8417817…4e65` — 伊蕾娜 eSIM/UIM 结论（lpac/MM 分工、双卡形态、onyx 规格）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 pin 求值级、profile 写面未定版、基带 L0/L1 OUT 移动数据后置，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `c446c422…54e` — 伊蕾娜结论汇总增补（67→68 份，1464→1526 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：675 条目（674+伊蕾娜 eSIM/UIM 结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 674 登记）。

- [CONSISTENCY_V37_2026-12-25.md](docs/audit/CONSISTENCY_V37_2026-12-25.md) `719ba286…30bf` — 一致性 V37 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- [ELAINA_CLOCK_DEEP_2026-12-25.md](docs/ELAINA_CLOCK_DEEP_2026-12-25.md) `d3a0a839…f70` — 伊蕾娜时钟深查结论（compatible/PLL 代际、corner、splash parking）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 tuna 供应商在册但 PLL/corner 未采集、clk_ignore_unused 未定版不改 v4，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `ca3ef97c…661` — 伊蕾娜结论汇总增补（68→69 份，1526→1592 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：677 条目（675+V37 复核与伊蕾娜时钟深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 675 登记）。

- [ELAINA_SMMU_DEEP_2026-12-25.md](docs/ELAINA_SMMU_DEEP_2026-12-25.md) `939f963c…21d8` — 伊蕾娜 SMMU 深查结论（MMU-500 形态、compute-cb/LLCC、Gunyah 所有权）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地草案同向未定版、compute-cb/SID/slice 未采集，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `ba9c9c25…1201` — 伊蕾娜结论汇总增补（69→70 份，1592→1666 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：678 条目（677+伊蕾娜 SMMU 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 677 登记）。

- [ELAINA_PINCTRL_DEEP_2026-12-25.md](docs/ELAINA_PINCTRL_DEEP_2026-12-25.md) `61657d1f…216` — 伊蕾娜 pinctrl 深查结论（TLMM 数据表、功能表/位定义、egpio/reserved 所有权）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 vendor 供应商样本级在册但 pin 数/功能表/PDC/保留清单未采集，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `10d63a43…fe` — 伊蕾娜结论汇总增补（70→71 份，1666→1735 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：679 条目（678+伊蕾娜 pinctrl 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 678 登记）。
- [ELAINA_POWERDOMAIN_DEEP_2026-12-25.md](docs/ELAINA_POWERDOMAIN_DEEP_2026-12-25.md) `11544e24…d8` — 伊蕾娜电源域/regulator 深查结论（rpmhpd 三代、corner 三坑、GDSC 标志）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 domain/corner/GDSC/SID/APID/regulator 表未采集，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `59fe5c68…a5d0` — 伊蕾娜结论汇总增补（71→72 份，1735→1812 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：680 条目（679+伊蕾娜电源域/regulator 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 679 登记）。

- [ELAINA_IRQ_DEEP_2026-12-25.md](docs/ELAINA_IRQ_DEEP_2026-12-25.md) `1a37fcfa…a8` — 伊蕾娜中断深查结论（GIC/ITS/PDC/TLMM 框架、MSI、wake 路径）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 SM8735 GIC/PDC/ranges/wakeirq 未采集、PCIe disabled，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `9c1d8567…10` — 伊蕾娜结论汇总增补（72→73 份，1812→1884 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：681 条目（680+伊蕾娜中断深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 680 登记）。


- [ELAINA_DMA_DEEP_2026-12-25.md](docs/ELAINA_DMA_DEEP_2026-12-25.md) `47e5c2d8…ffa` — 伊蕾娜 DMA 深查结论（GPI/QUPAC 所有权、FIFO 兜底、SE 表缺口）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 SE4 GPI-only、FIFO 须逐 SE 核，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `64fc8635…e2b` — 伊蕾娜结论汇总增补（73→74 份，1884→1962 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：682 条目（681+伊蕾娜 DMA 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 681 登记）。

- [ELAINA_INTERCONNECT_DEEP_2026-12-25.md](docs/ELAINA_INTERCONNECT_DEEP_2026-12-25.md) `4751ca0a…7018` — 伊蕾娜 interconnect/NoC 深查结论（RPMh NoC/BCM voter、sync_state 坑、拓扑缺口）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 `qnoc-tuna`/`icc-rpmh` 样本级在 L0 闭包内但 ID/links/BCM/slice/consumer 未采集，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `1b45724d…eb74` — 伊蕾娜结论汇总增补（74→75 份，1962→2035 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：683 条目（682+伊蕾娜 interconnect/NoC 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 682 登记）。

- [ELAINA_QUP_DEEP_2026-12-25.md](docs/ELAINA_QUP_DEEP_2026-12-25.md) `1f61c489…661a` — 伊蕾娜 QUP I2C/SPI/UART 深查结论（GENI SE 形态、QUPAC 所有权、kera/tuna 口径）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 tuna 命名登记优先、仅 SE4/SE11 样本点，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `a352caaf…f75d` — 伊蕾娜结论汇总增补（75→76 份，2035→2109 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：684 条目（683+伊蕾娜 QUP I2C/SPI/UART 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 683 登记）。

- [ELAINA_SCM_DEEP_2026-12-25.md](docs/ELAINA_SCM_DEEP_2026-12-25.md) `a4b12428…6c0` — 伊蕾娜 SCM/secure monitor 深查结论（SCM binding、generic PAS 分层、assign_mem/secure IO）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 vendor `qcom-scm` 在 L0 闭包内但 SM8735 compatible/PAS ID/VMID/allowlist 未采集，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `c4397a71…090` — 伊蕾娜结论汇总增补（76→77 份，2109→2196 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：685 条目（684+伊蕾娜 SCM/secure monitor 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 684 登记）。

- [ELAINA_REMOTEPROC_DEEP_2026-12-25.md](docs/ELAINA_REMOTEPROC_DEEP_2026-12-25.md) `16592673…c7ae` — 伊蕾娜 remoteproc 深查结论（PAS ID 通用表、SMP2P 状态机、零售先例）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 PAS ID/carveout/memory-region/power-domain/iommus 未采集，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `f980e1ab…b914` — 伊蕾娜结论汇总增补（77→78 份，2196→2274 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：686 条目（685+伊蕾娜 remoteproc 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 685 登记）。

- [CONSISTENCY_V38_2026-12-25.md](docs/audit/CONSISTENCY_V38_2026-12-25.md) `b8af0f99…31e5` — 一致性 V38 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- 研究包指针更新：687 条目（686+V38 复核，含本批回填；整包哈希以当批汇报为准，取代 686 登记）。


- [ELAINA_RPMH_DEEP_2026-12-25.md](docs/ELAINA_RPMH_DEEP_2026-12-25.md) `d0d59dee…0282` — 伊蕾娜 RPMh RSC/cmd-db 深查结论（RSC/TCS/cmd-db、tuna base 更正）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地资源 ID/RSC/TCS/cmd-db 区域未采集、kera 数值不套写，三门与运行时全部未关闭。
- [ELAINA_CPUIDLE_AOSS_DEEP_2026-12-25.md](docs/ELAINA_CPUIDLE_AOSS_DEEP_2026-12-25.md) `ca7dd748…627f` — 伊蕾娜 cpuidle/AOSS 深查结论（PSCI/OSI、投票清零、qcom_stats）；文件级证据，转达未本地复核原文，本地样本 OSI/suspend-param 已登记 U1 未证、qcom_stats 未采集，三门与运行时全部未关闭。
- [ELAINA_SMEM_DEEP_2026-12-25.md](docs/ELAINA_SMEM_DEEP_2026-12-25.md) `a46cb456…5246` — 伊蕾娜 SMEM/IPCC/SMP2P 深查结论（hwlock3、early-attach、EL1 stage-2）；文件级证据，转达未本地复核原文，本地节点形态样本级已知、边表/assignment 未采集，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `5a19670c…4cbf` — 伊蕾娜结论汇总增补（78→81 份，2274→2365 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：690 条目（687+伊蕾娜 RPMh/cpuidle/SMEM 三深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 687 登记）。

- [CONSISTENCY_V39_2026-12-25.md](docs/audit/CONSISTENCY_V39_2026-12-25.md) `f7513c54…f117` — 一致性 V39 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- 研究包指针更新：691 条目（690+V39 复核，含本批回填；整包哈希以当批汇报为准，取代 690 登记）。

- [ELAINA_RTC_TCSR_DEEP_2026-12-25.md](docs/ELAINA_RTC_TCSR_DEEP_2026-12-25.md) `de8dbd48…f37` — 伊蕾娜 RTC/TCSR 深查结论（PMK8550 RTC/alarm、offset 三路、clkref/dload）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 RTC 节点/SID/IRQ/offset 未登记、可读性未知、alarm/offset 未定版，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `8177df4d…a3` — 伊蕾娜结论汇总增补（81→82 份，2365→2404 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：692 条目（691+伊蕾娜 RTC/TCSR 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 691 登记）。

- [ELAINA_SPMI_DEEP_2026-12-25.md](docs/ELAINA_SPMI_DEEP_2026-12-25.md) `cbced699…b3f` — 伊蕾娜 SPMI/PMIC arbiter 深查结论（arbiter/APID 固件表、所有权崩溃面、EL1 先例与 SID）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 SID/APID/EL1 未采集未验、DTS 分级未实施，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `aeee4556…bfe` — 伊蕾娜结论汇总增补（82→83 份，2404→2444 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：693 条目（692+伊蕾娜 SPMI/PMIC arbiter 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 692 登记）。

- [CONSISTENCY_V40_2026-12-25.md](docs/audit/CONSISTENCY_V40_2026-12-25.md) `0d063fc2…860f` — 一致性 V40 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- [ELAINA_WATCHDOG_HWSPINLOCK_DEEP_2026-12-25.md](docs/ELAINA_WATCHDOG_HWSPINLOCK_DEEP_2026-12-25.md) `02de46c7…c5f7` — 伊蕾娜 watchdog/hwspinlock 深查结论（Gunyah SMC-only、reserved 姿势、SMEM lock3/TCSR/owner）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 watchdog 状态未知、reserved 未实施、TCSR 未登记，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `03b272bf…1e0` — 伊蕾娜结论汇总增补（83→84 份，2444→2488 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：695 条目（693+V40 复核与伊蕾娜 watchdog/hwspinlock 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 693 登记）。

- [ELAINA_PMIC_ADC_TEMP_DEEP_2026-12-25.md](docs/ELAINA_PMIC_ADC_TEMP_DEEP_2026-12-25.md) `e9fb14a1…52f` — 伊蕾娜 PMIC ADC/temp-alarm 深查结论（Gen3 ADC、temp-alarm stage2、tuna PMIC 表）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 SID 未采集、zone 对账未完成、标定未做，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `60ec0cc5…2df` — 伊蕾娜结论汇总增补（84→85 份，2488→2533 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：696 条目（695+伊蕾娜 PMIC ADC/temp-alarm 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 695 登记）。

- [ELAINA_PON_GPIO_SDAM_DEEP_2026-12-25.md](docs/ELAINA_PON_GPIO_SDAM_DEEP_2026-12-25.md) `8c284785…e6e0` — 伊蕾娜 PMIC PON/GPIO/SDAM 深查结论（reboot reason SDAM cell、mode-*/PSCRR、GPIO6/egpio、SDAM 共享）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 SDAM cell 落点未登记、权威写入者未定版，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `b2ea5869…f0f8b` — 伊蕾娜结论汇总增补（85→86 份，2533→2578 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：697 条目（696+伊蕾娜 PMIC PON/GPIO/SDAM 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 696 登记）。

- [CONSISTENCY_V41_2026-12-25.md](docs/audit/CONSISTENCY_V41_2026-12-25.md) `812f9415…b5b8` — 一致性 V41 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- 研究包指针更新：698 条目（697+V41 复核，含本批回填；整包哈希以当批汇报为准，取代 697 登记）。

- [ELAINA_LPG_LED_FLASH_DEEP_2026-12-25.md](docs/ELAINA_LPG_LED_FLASH_DEEP_2026-12-25.md) `6345b754…b9b3` — 伊蕾娜 LPG/LED/flash 深查结论（PMXR2230 flash、PMK8550 PWM、pattern/电流钳位）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 SID 未采集、LPG 入口两说并存、装配未证，三门与运行时全部未关闭。
- [ELAINA_MPP_WLED_CHARGER_DEEP_2026-12-25.md](docs/ELAINA_MPP_WLED_CHARGER_DEEP_2026-12-25.md) `a29a6a7b…7638` — 伊蕾娜 PMIC MPP/WLED/charger 深查结论（MPP 否定、WLED 非目标、battmgr/MCA 互斥）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 SMB1500 未登记、H-PD-2 BLOCKED，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `ac7c4b6f…569b` — 伊蕾娜结论汇总增补（86→88 份，2578→2675 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：700 条目（698+伊蕾娜 LPG/LED/flash 与 PMIC MPP/WLED/charger 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 698 登记）。

- [CONSISTENCY_V42_2026-12-25.md](docs/audit/CONSISTENCY_V42_2026-12-25.md) `2b1e2589…fbe3` — 一致性 V42 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- [ELAINA_RESERVED_MEMORY_DEEP_2026-12-25.md](docs/ELAINA_RESERVED_MEMORY_DEEP_2026-12-25.md) `c6394d14…509` — 伊蕾娜 reserved-memory/carveout 深查结论（UEFI/DT 两层叠加、Conventional 漏节点、reusable+assign_mem、tuna 清单/PIL）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地运行时 FDT 未采集、UEFI 内存图标记未验，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `7fa60170…3fb` — 伊蕾娜结论汇总增补（88→89 份，2675→2729 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：702 条目（700+V42 复核与伊蕾娜 reserved-memory/carveout 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 700 登记）。

- [ELAINA_PINCTRL_SLEEP_WAKEUP_DEEP_2026-12-25.md](docs/ELAINA_PINCTRL_SLEEP_WAKEUP_DEEP_2026-12-25.md) `bc41c1de…a97c6` — 伊蕾娜 pinctrl sleep-state/wakeup 深查结论（单 default 为主、sleep 切换责任、TLMM wake/PDC、tuna TLMM/PDC、vendor 双态/NFC）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 suspend 默认禁用、TLMM 数值未逐项转录复核、保留清单未明，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `d4b024b6…a02c6` — 伊蕾娜结论汇总增补（89→90 份，2729→2771 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：703 条目（702+伊蕾娜 pinctrl sleep-state/wakeup 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 702 登记）。

- [ELAINA_CMA_ION_HEAP_DEEP_2026-12-25.md](docs/ELAINA_CMA_ION_HEAP_DEEP_2026-12-25.md) `c761bdb7…00ed` — 伊蕾娜 CMA/ION/dmabuf heap 深查结论（mainline heap 极简、SMMU 后供给、gunyah/assign、tuna 动态池）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地样本表一致≠本机运行时已验、assign/claim 未定版，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `6cc01b60…b739` — 伊蕾娜结论汇总增补（90→91 份，2771→2803 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：704 条目（703+伊蕾娜 CMA/ION/dmabuf heap 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 703 登记）。

- [CONSISTENCY_V43_2026-12-25.md](docs/audit/CONSISTENCY_V43_2026-12-25.md) `ff71b57c…a74f6` — 一致性 V43 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- [ELAINA_TIMER_CLOCKSOURCE_DEEP_2026-12-25.md](docs/ELAINA_TIMER_CLOCKSOURCE_DEEP_2026-12-25.md) `f3bf9a65…04a4` — 伊蕾娜 timer/clocksource 深查结论（tuna PPI12、QTimer/CNTFRQ、suspend 分工）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 CNTFRQ/CNTVOFF/冻结未采集、PPI12 语义未证，三门与运行时全部未关闭。
- [ELAINA_USB_GADGET_CONFIGFS_DEEP_2026-12-25.md](docs/ELAINA_USB_GADGET_CONFIGFS_DEEP_2026-12-25.md) `b9d5f810…5cef` — 伊蕾娜 USB gadget/configfs 深查结论（role/glue/VBUS、configfs、onyx HS 形态/门序）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地运行时零验证、H-PD-2 BLOCKED，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `b3ceef18…861b` — 伊蕾娜结论汇总增补（91→93 份，2803→2844 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：707 条目（704+V43 复核与伊蕾娜 timer/clocksource、USB gadget/configfs 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 704 登记）。

- [ELAINA_SDC_MICROSD_DEEP_2026-12-25.md](docs/ELAINA_SDC_MICROSD_DEEP_2026-12-25.md) `72a003fc…f3db` — 伊蕾娜 SDC/microSD 深查结论（onyx 无槽/SDC2 非目标、三代 SDCC v5、onyx sdhc2 原文）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 fstab 残留条目不作有槽证据、SdccDxe 绑定未知，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `0b752e81…ea54` — 伊蕾娜结论汇总增补（93→94 份，2844→2870 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：708 条目（707+伊蕾娜 SDC/microSD 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 707 登记）。

- [CONSISTENCY_V44_2026-12-25.md](docs/audit/CONSISTENCY_V44_2026-12-25.md) `f52accab…995e` — 一致性 V44 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- [ELAINA_I3C_DEEP_2026-12-25.md](docs/ELAINA_I3C_DEEP_2026-12-25.md) `15620444…6264` — 伊蕾娜 I3C 深查结论（驱动 v8 未合入/SDR-only、QUPAC 所有权、onyx AP 无节点）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地无 I3C 登记、QUPAC 未采集、H-PD-2 BLOCKED，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `9c0520db…35e0e` — 伊蕾娜结论汇总增补（94→95 份，2870→2895 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：710 条目（708+V44 复核与伊蕾娜 I3C 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 708 登记）。

- [CONSISTENCY_V45_2026-12-25.md](docs/audit/CONSISTENCY_V45_2026-12-25.md) `73cc00b5…7548a` — 一致性 V45 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- 研究包指针更新：711 条目（710+V45 复核，含本批回填；整包哈希以当批汇报为准，取代 710 登记）。

- [ELAINA_RAMOOPS_PSTORE_DEEP_2026-12-25.md](docs/ELAINA_RAMOOPS_PSTORE_DEEP_2026-12-25.md) `df6754dd…638c` — 伊蕾娜 ramoops/pstore 深查结论（tuna 同址 2+2、裸 ramoops、存活/UEFI 分类、迁移门序）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地样本同址一致、内存图未验、改名未实施，三门与运行时全部未关闭。
- [ELAINA_QRTR_QMI_DEEP_2026-12-25.md](docs/ELAINA_QRTR_QMI_DEEP_2026-12-25.md) `edda74ad…28d` — 伊蕾娜 QRTR/QMI 深查结论（核心/传输、pd/tqftp/rmtfs、suspend/SSR、onyx 拓扑）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 `CONFIG_QRTR` 未设、`rmtfs` 命中 0、H-PD-2 BLOCKED，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `b4555e16…cd3e` — 伊蕾娜结论汇总增补（95→97 份，2895→2950 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：713 条目（711+伊蕾娜 ramoops/pstore、QRTR/QMI 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 711 登记）。

- [ELAINA_KDUMP_CRASH_DEEP_2026-12-25.md](docs/ELAINA_KDUMP_CRASH_DEEP_2026-12-25.md) `4f1d02a7…4581` — 伊蕾娜 kdump/crash 深查结论（FILE 优先、状态继承墙、crashkernel 预算与 P0–P3 分期）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地零登记零实施、内存图未验、P1–P3 未立项，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `d8ab1669…47e3` — 伊蕾娜结论汇总增补（97→98 份，2950→2979 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：714 条目（713+伊蕾娜 kdump/crash 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 713 登记）。

- [CONSISTENCY_V46_2026-12-25.md](docs/audit/CONSISTENCY_V46_2026-12-25.md) `ae5761f1…7601` — 一致性 V46 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- [ELAINA_EARLYCON_UART_DEEP_2026-12-25.md](docs/ELAINA_EARLYCON_UART_DEEP_2026-12-25.md) `aaeb9106…f2` — 伊蕾娜 earlycon/debug UART 深查结论（SE7 stdout、earlycon 配方、QUPAC 所有权、引出/门序）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 SE7/GPIO 未登记、UKI v4 绑定不变，三门与运行时全部未关闭。
- [ELAINA_GLINK_RPMSG_DEEP_2026-12-25.md](docs/ELAINA_GLINK_RPMSG_DEEP_2026-12-25.md) `dd2f0836…3793` — 伊蕾娜 GLINK/RPMsg 深查结论（glink-edge、pmic_glink 多路、intent、suspend/门序）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 MCA 互斥只读、H-PD-2 BLOCKED，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `e867268c…7249` — 伊蕾娜结论汇总增补（98→100 份，2979→3029 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：717 条目（714+V46 复核与伊蕾娜 earlycon/GLINK 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 714 登记）。

- [ELAINA_SIMPLEDRM_FRAMEBUFFER_DEEP_2026-12-25.md](docs/ELAINA_SIMPLEDRM_FRAMEBUFFER_DEEP_2026-12-25.md) `dc2dbc2b…c3d2` — 伊蕾娜 simpledrm/framebuffer 深查结论（simple-fb/sysfb、cont-splash、FC 区、park/sweep 坑）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 FC 直写非 scanout、GOP 交接未知、G0–G4 未立项，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `47a92ce3…0fc` — 伊蕾娜结论汇总增补（100→101 份，3029→3052 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：718 条目（717+伊蕾娜 simpledrm/framebuffer 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 717 登记）。

- [CONSISTENCY_V47_2026-12-25.md](docs/audit/CONSISTENCY_V47_2026-12-25.md) `6a728e37…c85` — 一致性 V47 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- 研究包指针更新：719 条目（718+V47 复核，含本批回填；整包哈希以当批汇报为准，取代 718 登记）。

- [CONSISTENCY_V48_2026-12-25.md](docs/audit/CONSISTENCY_V48_2026-12-25.md) `58e76efa…7828` — 一致性 V48 轻量复核（只报不改全绿、指针/覆盖/重复存量）；文件级证据，静态全绿不构成启动/KMI 运行时/恢复/真机验证，三门与运行时全部未关闭。
- [ELAINA_ACPI_DT_DEEP_2026-12-25.md](docs/ELAINA_ACPI_DT_DEEP_2026-12-25.md) `36a131f9…7fa` — 伊蕾娜 ACPI/DT 双轨深查结论（DT 优先、DT 供给、SPCR、表集/门序）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地定版只发布 DT、转达 UKI .dtb 收口不采信不实施，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `57fd226b…728` — 伊蕾娜结论汇总增补（101→102 份，3052→3083 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：721 条目（719+V48 复核与伊蕾娜 ACPI/DT 双轨深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 719 登记）。

- [ELAINA_EFI_RUNTIME_DEEP_2026-12-25.md](docs/ELAINA_EFI_RUNTIME_DEEP_2026-12-25.md) `51b81c28…912e` — 伊蕾娜 EFI runtime 深查结论（两套 UEFI、Mu variable、ESP 权威、capsule 非目标、G0–G7）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地 uefivarstore 只读永不写、整机零写未证、G0–G7 未立项，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `2ed3ead0…316` — 伊蕾娜结论汇总增补（102→103 份，3083→3111 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：722 条目（721+伊蕾娜 EFI runtime 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 721 登记）。

- [ELAINA_IOMMU_FAULT_DEEP_2026-12-25.md](docs/ELAINA_IOMMU_FAULT_DEEP_2026-12-25.md) `867576ba…26d3d` — 伊蕾娜 IOMMU/SMMU fault 深查结论（MMU-500/v2 推断、fault 可见性、stall、SID 优先级）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地形态推断非实测、CB/SID 未采集，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `bfb94561…ceb4` — 伊蕾娜结论汇总增补（103→104 份，3111→3138 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：723 条目（722+伊蕾娜 IOMMU/SMMU fault 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 722 登记）。

- [ELAINA_SECUREBOOT_DEEP_2026-12-25.md](docs/ELAINA_SECUREBOOT_DEEP_2026-12-25.md) `88a8c42c…4ffc` — 伊蕾娜 Secure Boot 深查结论（Mu No SB Builds、PK/shim/MOK 查不到、UKI 覆盖面、lockdown 纠偏、三层模型）；文件级证据，伊蕾娜结论为转达未本地复核原文，本地不假设 SB、内嵌 dtb 不采信、绝不为 green 重锁，三门与运行时全部未关闭。
- [ELAINA_SUMMARY_2026-12-25.md](docs/ELAINA_SUMMARY_2026-12-25.md) `0395e6ad…0681` — 伊蕾娜结论汇总增补（104→105 份，3138→3164 行）；文件级证据，均为转达未本地复核原文，三门与运行时全部未关闭。
- 研究包指针更新：724 条目（723+伊蕾娜 Secure Boot 深查结论，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 723 登记）。

- [CONSISTENCY_V49_2026-12-25.md](docs/audit/CONSISTENCY_V49_2026-12-25.md) `b0f1e599…2dc` — 一致性 V49 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：725 条目（724+V49 复核，含本批回填；整包哈希以当批汇报为准，取代 724 登记）。

- [CONSISTENCY_V50_2026-12-25.md](docs/audit/CONSISTENCY_V50_2026-12-25.md) `20ec5308…f3c5` — 一致性 V50 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：726 条目（725+V50 复核，含本批回填；整包哈希以当批汇报为准，取代 725 登记）。

- [CONSISTENCY_V51_2026-12-25.md](docs/audit/CONSISTENCY_V51_2026-12-25.md) `4a769712…a225` — 一致性 V51 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：727 条目（726+V51 复核，含本批回填；整包哈希以当批汇报为准，取代 726 登记）。

- [CONSISTENCY_V52_2026-12-25.md](docs/audit/CONSISTENCY_V52_2026-12-25.md) `64eb24fd…32b0` — 一致性 V52 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：728 条目（727+V52 复核，含本批回填；整包哈希以当批汇报为准，取代 727 登记）。

- [CONSISTENCY_V53_2026-12-25.md](docs/audit/CONSISTENCY_V53_2026-12-25.md) `c83034ee…28eb` — 一致性 V53 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：729 条目（728+V53 复核，含本批回填；整包哈希以当批汇报为准，取代 728 登记）。

- [CONSISTENCY_V54_2026-12-25.md](docs/audit/CONSISTENCY_V54_2026-12-25.md) `2b6fbc36…b075` — 一致性 V54 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：730 条目（729+V54 复核，含本批回填；整包哈希以当批汇报为准，取代 729 登记）。

- [CONSISTENCY_V55_2026-12-25.md](docs/audit/CONSISTENCY_V55_2026-12-25.md) `fb4e8e17…ebc` — 一致性 V55 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：731 条目（730+V55 复核，含本批回填；整包哈希以当批汇报为准，取代 730 登记）。

- [CONSISTENCY_V56_2026-12-25.md](docs/audit/CONSISTENCY_V56_2026-12-25.md) `1eae7727…ca20` — 一致性 V56 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：732 条目（731+V56 复核，含本批回填；整包哈希以当批汇报为准，取代 731 登记）。

- [CONSISTENCY_V57_2026-12-25.md](docs/audit/CONSISTENCY_V57_2026-12-25.md) `a35dd403…a025` — 一致性 V57 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：733 条目（732+V57 复核，含本批回填；整包哈希以当批汇报为准，取代 732 登记）。

- [CONSISTENCY_V58_2026-12-25.md](docs/audit/CONSISTENCY_V58_2026-12-25.md) `73b80a42…9ab` — 一致性 V58 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：734 条目（733+V58 复核，含本批回填；整包哈希以当批汇报为准，取代 733 登记）。

- [CONSISTENCY_V59_2026-12-25.md](docs/audit/CONSISTENCY_V59_2026-12-25.md) `a279bb18…be88` — 一致性 V59 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：735 条目（734+V59 复核，含本批回填；整包哈希以当批汇报为准，取代 734 登记）。

- [CONSISTENCY_V60_2026-12-25.md](docs/audit/CONSISTENCY_V60_2026-12-25.md) `6f559162…ac4` — 一致性 V60 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：736 条目（735+V60 复核，含本批回填；整包哈希以当批汇报为准，取代 735 登记）。

- [CONSISTENCY_V61_2026-12-25.md](docs/audit/CONSISTENCY_V61_2026-12-25.md) `eff981fc…5396` — 一致性 V61 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：737 条目（736+V61 复核，含本批回填；整包哈希以当批汇报为准，取代 736 登记）。

- [CONSISTENCY_V62_2026-12-25.md](docs/audit/CONSISTENCY_V62_2026-12-25.md) `e3c838a3…dd3` — 一致性 V62 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：738 条目（737+V62 复核，含本批回填；整包哈希以当批汇报为准，取代 737 登记）。

- [CONSISTENCY_V63_2026-12-25.md](docs/audit/CONSISTENCY_V63_2026-12-25.md) `99f17ce6…78a8` — 一致性 V63 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：739 条目（738+V63 复核，含本批回填；整包哈希以当批汇报为准，取代 738 登记）。

- [CONSISTENCY_V64_2026-12-25.md](docs/audit/CONSISTENCY_V64_2026-12-25.md) `8d74ef76…ffc4` — 一致性 V64 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：740 条目（739+V64 复核，含本批回填；整包哈希以当批汇报为准，取代 739 登记）。

- [CONSISTENCY_V65_2026-12-25.md](docs/audit/CONSISTENCY_V65_2026-12-25.md) `648c5597…3d46` — 一致性 V65 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：741 条目（740+V65 复核，含本批回填；整包哈希以当批汇报为准，取代 740 登记）。

- [CONSISTENCY_V66_2026-12-25.md](docs/audit/CONSISTENCY_V66_2026-12-25.md) `e3340e00…1534` — 一致性 V66 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：742 条目（741+V66 复核，含本批回填；整包哈希以当批汇报为准，取代 741 登记）。

- [CONSISTENCY_V67_2026-12-25.md](docs/audit/CONSISTENCY_V67_2026-12-25.md) `64f8b7ad…8cf2` — 一致性 V67 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：743 条目（742+V67 复核，含本批回填；整包哈希以当批汇报为准，取代 742 登记）。

- [CONSISTENCY_V68_2026-12-25.md](docs/audit/CONSISTENCY_V68_2026-12-25.md) `f4b35f2d…4edc` — 一致性 V68 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：744 条目（743+V68 复核，含本批回填；整包哈希以当批汇报为准，取代 743 登记）。

- [CONSISTENCY_V69_2026-12-25.md](docs/audit/CONSISTENCY_V69_2026-12-25.md) `eba0c7cb…7917` — 一致性 V69 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：745 条目（744+V69 复核，含本批回填；整包哈希以当批汇报为准，取代 744 登记）。

- [CONSISTENCY_V70_2026-12-25.md](docs/audit/CONSISTENCY_V70_2026-12-25.md) `5b0c2608…1be5` — 一致性 V70 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：746 条目（745+V70 复核，含本批回填；整包哈希以当批汇报为准，取代 745 登记）。

- [CONSISTENCY_V71_2026-12-25.md](docs/audit/CONSISTENCY_V71_2026-12-25.md) `508bb5c8…620b` — 一致性 V71 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：747 条目（746+V71 复核，含本批回填；整包哈希以当批汇报为准，取代 746 登记）。

- [CONSISTENCY_V72_2026-12-25.md](docs/audit/CONSISTENCY_V72_2026-12-25.md) `6ba7b0ba…3800` — 一致性 V72 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：748 条目（747+V72 复核，含本批回填；整包哈希以当批汇报为准，取代 747 登记）。

- [CONSISTENCY_V73_2026-12-25.md](docs/audit/CONSISTENCY_V73_2026-12-25.md) `d95dd099…f5a6` — 一致性 V73 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：749 条目（748+V73 复核，含本批回填；整包哈希以当批汇报为准，取代 748 登记）。

- [CONSISTENCY_V74_2026-12-25.md](docs/audit/CONSISTENCY_V74_2026-12-25.md) `b0b5b5ac…4b21` — 一致性 V74 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：750 条目（749+V74 复核，含本批回填；整包哈希以当批汇报为准，取代 749 登记）。

- [CONSISTENCY_V75_2026-12-25.md](docs/audit/CONSISTENCY_V75_2026-12-25.md) `73c0724a…692e` — 一致性 V75 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：751 条目（750+V75 复核，含本批回填；整包哈希以当批汇报为准，取代 750 登记）。

- [CONSISTENCY_V76_2026-12-25.md](docs/audit/CONSISTENCY_V76_2026-12-25.md) `7fec01b4…071b` — 一致性 V76 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：752 条目（751+V76 复核，含本批回填；整包哈希以当批汇报为准，取代 751 登记）。

- [CONSISTENCY_V77_2026-12-25.md](docs/audit/CONSISTENCY_V77_2026-12-25.md) `aed60960…8966b` — 一致性 V77 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：753 条目（752+V77 复核，含本批回填；整包哈希以当批汇报为准，取代 752 登记）。

- [CONSISTENCY_V78_2026-12-25.md](docs/audit/CONSISTENCY_V78_2026-12-25.md) `284796a4…6d620` — 一致性 V78 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：754 条目（753+V78 复核，含本批回填；整包哈希以当批汇报为准，取代 753 登记）。

- [CONSISTENCY_V79_2026-12-25.md](docs/audit/CONSISTENCY_V79_2026-12-25.md) `0ef70bf1…75205` — 一致性 V79 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：755 条目（754+V79 复核，含本批回填；整包哈希以当批汇报为准，取代 754 登记）。

- [CONSISTENCY_V80_2026-12-25.md](docs/audit/CONSISTENCY_V80_2026-12-25.md) `a60ea91f…50e3` — 一致性 V80 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：756 条目（755+V80 复核，含本批回填；整包哈希以当批汇报为准，取代 755 登记）。

- [CONSISTENCY_V81_2026-12-25.md](docs/audit/CONSISTENCY_V81_2026-12-25.md) `6c0309aa…bea3` — 一致性 V81 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：757 条目（756+V81 复核，含本批回填；整包哈希以当批汇报为准，取代 756 登记）。

- [CONSISTENCY_V82_2026-12-25.md](docs/audit/CONSISTENCY_V82_2026-12-25.md) `42d4df9d…2803` — 一致性 V82 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：758 条目（757+V82 复核，含本批回填；整包哈希以当批汇报为准，取代 757 登记）。

- [CONSISTENCY_V83_2026-12-25.md](docs/audit/CONSISTENCY_V83_2026-12-25.md) `bea385f7…5232` — 一致性 V83 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：759 条目（758+V83 复核，含本批回填；整包哈希以当批汇报为准，取代 758 登记）。

- [CONSISTENCY_V84_2026-12-25.md](docs/audit/CONSISTENCY_V84_2026-12-25.md) `71628289…d95f` — 一致性 V84 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：760 条目（759+V84 复核，含本批回填；整包哈希以当批汇报为准，取代 759 登记）。

- [CONSISTENCY_V85_2026-12-25.md](docs/audit/CONSISTENCY_V85_2026-12-25.md) `95459147…d3ed` — 一致性 V85 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：761 条目（760+V85 复核，含本批回填；整包哈希以当批汇报为准，取代 760 登记）。

- [CONSISTENCY_V86_2026-12-25.md](docs/audit/CONSISTENCY_V86_2026-12-25.md) `db561a3c…a258` — 一致性 V86 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：762 条目（761+V86 复核，含本批回填；整包哈希以当批汇报为准，取代 761 登记）。

- [CONSISTENCY_V87_2026-12-25.md](docs/audit/CONSISTENCY_V87_2026-12-25.md) `1ea3435c…1036` — 一致性 V87 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：763 条目（762+V87 复核，含本批回填；整包哈希以当批汇报为准，取代 762 登记）。

- [CONSISTENCY_V88_2026-12-25.md](docs/audit/CONSISTENCY_V88_2026-12-25.md) `651fb768…fe08` — 一致性 V88 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：764 条目（763+V88 复核，含本批回填；整包哈希以当批汇报为准，取代 763 登记）。

- [CONSISTENCY_V89_2026-12-25.md](docs/audit/CONSISTENCY_V89_2026-12-25.md) `e1ca4db4…fec0` — 一致性 V89 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：765 条目（764+V89 复核，含本批回填；整包哈希以当批汇报为准，取代 764 登记）。

- [CONSISTENCY_V90_2026-12-25.md](docs/audit/CONSISTENCY_V90_2026-12-25.md) `52c539b2…640a3` — 一致性 V90 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：766 条目（765+V90 复核，含本批回填；整包哈希以当批汇报为准，取代 765 登记）。

- [CONSISTENCY_V91_2026-12-25.md](docs/audit/CONSISTENCY_V91_2026-12-25.md) `9b77ef3c…04d9` — 一致性 V91 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：767 条目（766+V91 复核，含本批回填；整包哈希以当批汇报为准，取代 766 登记）。

- [CONSISTENCY_V92_2026-12-25.md](docs/audit/CONSISTENCY_V92_2026-12-25.md) `77ddf69d…db88` — 一致性 V92 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：768 条目（767+V92 复核，含本批回填；整包哈希以当批汇报为准，取代 767 登记）。

- [CONSISTENCY_V93_2026-12-25.md](docs/audit/CONSISTENCY_V93_2026-12-25.md) `097bbfb2…24db` — 一致性 V93 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：769 条目（768+V93 复核，含本批回填；整包哈希以当批汇报为准，取代 768 登记）。

- [CONSISTENCY_V94_2026-12-25.md](docs/audit/CONSISTENCY_V94_2026-12-25.md) `078d06bd…a548e` — 一致性 V94 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：770 条目（769+V94 复核，含本批回填；整包哈希以当批汇报为准，取代 769 登记）。

- [CONSISTENCY_V95_2026-12-25.md](docs/audit/CONSISTENCY_V95_2026-12-25.md) `c016fb4c…1fff` — 一致性 V95 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：771 条目（770+V95 复核，含本批回填；整包哈希以当批汇报为准，取代 770 登记）。

- [CONSISTENCY_V96_2026-12-25.md](docs/audit/CONSISTENCY_V96_2026-12-25.md) `60ff3845…daa0` — 一致性 V96 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：772 条目（771+V96 复核，含本批回填；整包哈希以当批汇报为准，取代 771 登记）。

- [CONSISTENCY_V97_2026-12-25.md](docs/audit/CONSISTENCY_V97_2026-12-25.md) `e20ec214…35998` — 一致性 V97 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：773 条目（772+V97 复核，含本批回填；整包哈希以当批汇报为准，取代 772 登记）。

- [CONSISTENCY_V98_2026-12-25.md](docs/audit/CONSISTENCY_V98_2026-12-25.md) `303a5387…b105` — 一致性 V98 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：774 条目（773+V98 复核，含本批回填；整包哈希以当批汇报为准，取代 773 登记）。

- [CONSISTENCY_V99_2026-12-25.md](docs/audit/CONSISTENCY_V99_2026-12-25.md) `888575d9…40c9d` — 一致性 V99 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：775 条目（774+V99 复核，含本批回填；整包哈希以当批汇报为准，取代 774 登记）。

- [CONSISTENCY_V100_2026-12-25.md](docs/audit/CONSISTENCY_V100_2026-12-25.md) `9b4e5b71…3000` — 一致性 V100 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：776 条目（775+V100 复核，含本批回填；整包哈希以当批汇报为准，取代 775 登记）。

- [CONSISTENCY_V101_2026-12-25.md](docs/audit/CONSISTENCY_V101_2026-12-25.md) `1e189d47…01c2` — 一致性 V101 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：777 条目（776+V101 复核，含本批回填；整包哈希以当批汇报为准，取代 776 登记）。

- [CONSISTENCY_V102_2026-12-25.md](docs/audit/CONSISTENCY_V102_2026-12-25.md) `2831e386…6198` — 一致性 V102 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：778 条目（777+V102 复核，含本批回填；整包哈希以当批汇报为准，取代 777 登记）。

- [CONSISTENCY_V103_2026-12-25.md](docs/audit/CONSISTENCY_V103_2026-12-25.md) `7ab05f0e…3308` — 一致性 V103 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：779 条目（778+V103 复核，含本批回填；整包哈希以当批汇报为准，取代 778 登记）。

- [CONSISTENCY_V104_2026-12-25.md](docs/audit/CONSISTENCY_V104_2026-12-25.md) `8b42be68…45e4` — 一致性 V104 轻量复核（哈希/指针/覆盖/重复记账，只报不改全绿）；文件级证据，三门与运行时全部未关闭。
- 研究包指针更新：780 条目（779+V104 复核，含本批回填；整包哈希以当批汇报为准，取代 779 登记）。

- [RESTORE_DRILL_2026-12-25.md](docs/recovery/RESTORE_DRILL_2026-12-25.md) `794bb32c…d3765` — 备份恢复演练（B 集/异地 A 集 VM 副本解密流校验 5/5、7/7，明文未落盘；Drive 未回读、真机恢复零演练）；主机侧实测证据，恢复骨干与三门全部未关闭。
- [MEMORY_LAYOUT_DRYRUN_2026-12-25.md](docs/boot-chain/MEMORY_LAYOUT_DRYRUN_2026-12-25.md) `3279e68b…95f6` — FD/UKI 内存布局 dry-run（静态实读+样本 reserved 求交无冲突性重叠，运行时落位未知）；静态/样本级证据，三门与运行时全部未关闭。
- 研究包指针更新：782 条目（780+恢复演练与内存布局 dry-run 两文档，含本批回填；整包哈希以当批汇报为准，取代 780 登记）。

- [RESTORE_DRILL_2026-12-25.md](docs/recovery/RESTORE_DRILL_2026-12-25.md) §4 `4b2cd418…7240` — Drive 回读校验补节（异地 A 集/B 集 Drive 私有加密件回读流式哈希、Drive 元数据 `sha256Checksum` 与登记哈希三方一致 2/2，`shared=false`；关闭 Drive 未回读残余，真机恢复零演练）；主机侧实测证据，恢复骨干与三门全部未关闭。
- 研究包指针更新：782 条目（条目数不变，恢复演练补 Drive 回读校验节并含本批回填；整包哈希以当批汇报为准，取代此前 782 登记）。

- [PROBE_STAGE1_HOST_SETUP_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_HOST_SETUP_2026-12-25.md) `a8f2c4b9…75a0` — 探针第一段主机接入包（主机准备/远程陪跑/载荷复核/预检清单，文档预备未执行）；流程级证据，三门与运行时全部未关闭。
- 研究包指针更新：783 条目（782+主机接入包，含本批回填；整包哈希以当批汇报为准，取代 782 登记）。

- [SUMMARY_1800_2026-12-25.md](docs/SUMMARY_1800_2026-12-25.md) `d8a9751b…aaf6` — 18 点晚间小结（状态汇总，非新证据）；探针未执行、运行时零验证，三门与恢复骨干全部未关闭。
- 研究包指针更新：784 条目（783+18 点小结，含本批回填；整包哈希以当批汇报为准，取代 783 登记）。

- [PROBE_STAGE1_HOST_SETUP_2026-12-25.md](docs/boot-chain/PROBE_STAGE1_HOST_SETUP_2026-12-25.md) §7 `cb244109…9829` — 主机接入包 DSH 审查补节（借机/ACL 清理/本地中止/白名单 dry-run/getvar 基线/USB 直连/证据链，文档预备未执行）；流程级证据，三门与运行时全部未关闭。
- 研究包指针更新：784 条目（条目数不变，主机接入包补 §7 并含本批回填；整包哈希以当批汇报为准，取代此前 784 登记）。

- [ELAINA_RAS_SERROR_DEEP_2026-12-25.md](docs/ELAINA_RAS_SERROR_DEEP_2026-12-25.md) `d58df50c…7eb2` — 伊蕾娜 RAS/SError 深查（转达未本地复核原文，结论 106 份、汇总 3195 行）；公开研究转达证据，RAS 不进分级，三门与运行时全部未关闭。
- 研究包指针更新：785 条目（784+RAS 深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 784 登记）。

- [ELAINA_TPM_MEASURED_BOOT_DEEP_2026-12-25.md](docs/ELAINA_TPM_MEASURED_BOOT_DEEP_2026-12-25.md) `ab6bf6d4…21d3` — 伊蕾娜 TPM/measured boot 深查（转达未本地复核原文，结论 107 份）；公开研究转达证据，TPM 不进分级，三门与运行时全部未关闭。
- [PROBE_STAGE2_USB_PREP_2026-12-25.md](docs/boot-chain/PROBE_STAGE2_USB_PREP_2026-12-25.md) `8e895a48…efc7` — 探针第二段 USB 介质预备清单（文档预备未制备未执行）；流程级证据，第二段未授权，三门与运行时全部未关闭。
- 研究包指针更新：787 条目（785+TPM 深查+USB 预备清单，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 785 登记）。

- [ELAINA_INITRAMFS_UKI_DEEP_2026-12-25.md](docs/ELAINA_INITRAMFS_UKI_DEEP_2026-12-25.md) `7a7247b3…d0a2` — 伊蕾娜 initramfs/UKI 构建深查（转达未本地复核原文，结论 108 份）；公开研究转达证据，本地 UKI v4 无 `.dtb` 段定版不因转达变更，三门与运行时全部未关闭。
- [ELAINA_FIRMWARE_LOADING_DEEP_2026-12-25.md](docs/ELAINA_FIRMWARE_LOADING_DEEP_2026-12-25.md) `5af77ca0…9e2` — 伊蕾娜固件加载深查（转达未本地复核原文，结论 109 份、汇总 3265 行）；公开研究转达证据，R-070 供给未满足、固件零分发，三门与运行时全部未关闭。
- 研究包指针更新：789 条目（787+initramfs/UKI 深查+固件加载深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 787 登记）。

- [ELAINA_ROOTFS_DEEP_2026-12-25.md](docs/ELAINA_ROOTFS_DEEP_2026-12-25.md) `d81c07bf…70ba` — 伊蕾娜根文件系统深查（转达未本地复核原文，结论 110 份、汇总 3297 行）；公开研究转达证据，分区仅设计 PL-01..09 无一满足、userdata 核心集未采，三门与运行时全部未关闭。
- 研究包指针更新：790 条目（789+根文件系统深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 789 登记）。

- [PROBE_EVIDENCE_ARCHIVE_2026-12-25.md](docs/boot-chain/PROBE_EVIDENCE_ARCHIVE_2026-12-25.md) `12fe9e10…e4cf` — 探针证据归档合成演练（主机侧合成自测 23/23 PASS）；流程级证据，探针未执行，三门与运行时全部未关闭。
- 研究包指针更新：792 条目（790+探针证据归档文档+合成脚本，含本批回填；整包哈希以当批汇报为准，取代 790 登记）。

- [ELAINA_GRAPHICS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GRAPHICS_USERSPACE_DEEP_2026-12-25.md) `67cffa2b…c9d` — 伊蕾娜图形用户态深查（转达未本地复核原文，结论 111 份、汇总 3326 行）；公开研究转达证据，Mesa overlay 草案未接线 M0 未定、GPU L0 OUT，三门与运行时全部未关闭。
- 研究包指针更新：793 条目（792+图形用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 792 登记）。

- [ELAINA_AUDIO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_AUDIO_USERSPACE_DEEP_2026-12-25.md) `a7c4e5f2…a062` — 伊蕾娜音频用户态深查（转达未本地复核原文，结论 112 份、汇总 3353 行）；公开研究转达证据，WCD9378 拓扑本地定版、H-PD-2 BLOCKED 音频 L2 OUT，三门与运行时全部未关闭。
- 研究包指针更新：794 条目（793+音频用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 793 登记）。

- [ELAINA_NETWORK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NETWORK_USERSPACE_DEEP_2026-12-25.md) `dc9dd1fa…4810` — 伊蕾娜网络用户态深查（转达未本地复核原文，结论 113 份）；公开研究转达证据，WCN7750 本地定版、基带六门语音排除，三门与运行时全部未关闭。
- [ELAINA_INPUT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_INPUT_USERSPACE_DEEP_2026-12-25.md) `8a0b258d…0e76` — 伊蕾娜输入用户态深查（转达未本地复核原文，结论 114 份、汇总 3386 行）；公开研究转达证据，NT38771 本地定版、触控 L0 OUT，三门与运行时全部未关闭。
- 研究包指针更新：796 条目（794+网络/输入用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 794 登记）。

- [ELAINA_CAMERA_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CAMERA_USERSPACE_DEEP_2026-12-25.md) `5f80ce2d…d4c` — 伊蕾娜相机用户态深查（转达未本地复核原文，结论 115 份、汇总 3409 行）；公开研究转达证据，IMX882/OV08F/OV20B40 本地样本登记、RAW 后置可用相机排除，三门与运行时全部未关闭。
- 研究包指针更新：797 条目（796+相机用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 796 登记）。

- [ELAINA_SENSORS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SENSORS_USERSPACE_DEEP_2026-12-25.md) `4be4a3ed…3cd` — 伊蕾娜传感器用户态深查（转达未本地复核原文，结论 116 份）；公开研究转达证据，H-PD-2 BLOCKED 传感器 L2，三门与运行时全部未关闭。
- [ELAINA_POWER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_POWER_USERSPACE_DEEP_2026-12-25.md) `0176cd9f…658` — 伊蕾娜电源用户态深查（转达未本地复核原文，结论 117 份）；公开研究转达证据，battery-guard 未武装快充 OUT，三门与运行时全部未关闭。
- [ELAINA_VIDEO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_USERSPACE_DEEP_2026-12-25.md) `d7613bba…56c` — 伊蕾娜视频用户态深查（转达未本地复核原文，结论 118 份、汇总 3442 行）；公开研究转达证据，iris 未立项 R-070 未满足，三门与运行时全部未关闭。
- 研究包指针更新：800 条目（797+传感器/电源/视频用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 797 登记）。

- [ELAINA_BIOMETRICS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BIOMETRICS_USERSPACE_DEEP_2026-12-25.md) `d2c461f9…dad2f` — 伊蕾娜生物识别用户态深查（转达未本地复核原文，结论 119 份、汇总 3461 行）；公开研究转达证据，Goodix FOD+jiiov 双 HAL 本地登记、指纹排除不立项，三门与运行时全部未关闭。
- 研究包指针更新：801 条目（800+生物识别用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 800 登记）。

- [ELAINA_FWUPD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FWUPD_USERSPACE_DEEP_2026-12-25.md) `d232a15a…560b` — 伊蕾娜固件更新用户态深查（转达未本地复核原文，结论 120 份、汇总 3482 行）；公开研究转达证据，ESP 文件权威、capsule 非目标 F-4 永不选，三门与运行时全部未关闭。
- 研究包指针更新：802 条目（801+固件更新用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 801 登记）。

- [ELAINA_BLUETOOTH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BLUETOOTH_USERSPACE_DEEP_2026-12-25.md) `14a4d01b…e41f` — 伊蕾娜蓝牙用户态深查（转达未本地复核原文，结论 121 份、汇总 3502 行）；公开研究转达证据，WCN7750 本地登记、btqca load_uA=0 未启用，三门与运行时全部未关闭。
- 研究包指针更新：803 条目（802+蓝牙用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 802 登记）。

- [ELAINA_STORAGE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_STORAGE_USERSPACE_DEEP_2026-12-25.md) `c3434277…544f` — 伊蕾娜存储用户态深查（转达未本地复核原文，结论 122 份、汇总 3519 行）；公开研究转达证据，ext4 首阶段、分区仅设计 PL 无一满足、super 尾部禁用，三门与运行时全部未关闭。
- 研究包指针更新：804 条目（803+存储用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 803 登记）。

- [ELAINA_TIME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TIME_USERSPACE_DEEP_2026-12-25.md) `b5e0f0c1…3abc` — 伊蕾娜时间同步用户态深查（转达未本地复核原文，结论 123 份、汇总 3535 行）；公开研究转达证据，RTC 可读性未知、offset 未定版，三门与运行时全部未关闭。
- 研究包指针更新：805 条目（804+时间同步用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 804 登记）。

- [ELAINA_BACKUP_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BACKUP_USERSPACE_DEEP_2026-12-25.md) `f8686721…bc86` — 伊蕾娜备份用户态深查（转达未本地复核原文，结论 124 份、汇总 3551 行）；公开研究转达证据，userdata 核心集未采、口令 VM 单副本，三门与运行时全部未关闭。
- 研究包指针更新：806 条目（805+备份用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 805 登记）。

- [ELAINA_LOG_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LOG_USERSPACE_DEEP_2026-12-25.md) `a8e9c387…3eec` — 伊蕾娜日志用户态深查（转达未本地复核原文，结论 125 份、汇总 3568 行）；公开研究转达证据，pstore 双 guard 定版、ramoops 同址样本、内存图未验，三门与运行时全部未关闭。
- 研究包指针更新：807 条目（806+日志用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 806 登记）。

- [ELAINA_SECURITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SECURITY_USERSPACE_DEEP_2026-12-25.md) `c24966ff…db47` — 伊蕾娜安全用户态深查（转达未本地复核原文，结论 126 份、汇总 3584 行）；公开研究转达证据，LSM bpf-only/SiPolicy A/签名 (a) 定版不变、MAC 未立项，三门与运行时全部未关闭。
- 研究包指针更新：808 条目（807+安全用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 807 登记）。

- [ELAINA_APPS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_APPS_USERSPACE_DEEP_2026-12-25.md) `bbf23662…bfbe` — 伊蕾娜应用生态用户态深查（转达未本地复核原文，结论 127 份、汇总 3601 行）；公开研究转达证据，用户态非瓶颈、中文输入风险登记、Waydroid 未立项，三门与运行时全部未关闭。
- 研究包指针更新：809 条目（808+应用生态用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 808 登记）。

- [ELAINA_NOTIFICATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NOTIFICATION_USERSPACE_DEEP_2026-12-25.md) `3c6eddde…88a5` — 伊蕾娜通知用户态深查（转达未本地复核原文，结论 128 份、汇总 3618 行）；公开研究转达证据，suspend 默认禁用、震动双供装配未判别、flash 电流登记，三门与运行时全部未关闭。
- 研究包指针更新：810 条目（809+通知用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 809 登记）。

- [ELAINA_REMOTE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_REMOTE_USERSPACE_DEEP_2026-12-25.md) `283cb8d1…bbe7` — 伊蕾娜远程访问用户态深查（转达未本地复核原文，结论 129 份）；公开研究转达证据，SSH 只走 tailnet、suspend 禁用、LUKS 未立项，三门与运行时全部未关闭。
- [ELAINA_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md) `fb401e42…573a` — 伊蕾娜无障碍用户态深查（转达未本地复核原文，结论 130 份、汇总 3652 行）；公开研究转达证据，TalkBack 式手势缺口只登记、无障碍未立项，三门与运行时全部未关闭。
- 研究包指针更新：812 条目（810+远程访问+无障碍用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 810 登记）。

- [ELAINA_CLIPBOARD_SHARE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CLIPBOARD_SHARE_USERSPACE_DEEP_2026-12-25.md) `ecd2f79d…8b03` — 伊蕾娜剪贴板共享用户态深查（转达未本地复核原文，结论 131 份、汇总 3670 行）；公开研究转达证据，FBE 不复用、独立交换区未立项，三门与运行时全部未关闭。
- 研究包指针更新：813 条目（812+剪贴板共享用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 812 登记）。

- [ELAINA_I18N_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_I18N_USERSPACE_DEEP_2026-12-25.md) `3a9b5a09…1dd` — 伊蕾娜国际化用户态深查（转达未本地复核原文，结论 132 份、汇总 3687 行）；公开研究转达证据，中文 OSK 短板只登记、MiSans 不进镜像，三门与运行时全部未关闭。
- 研究包指针更新：814 条目（813+国际化用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 813 登记）。

- [ELAINA_CONTAINER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CONTAINER_USERSPACE_DEEP_2026-12-25.md) `c86844f0…0b6d` — 伊蕾娜容器用户态深查（转达未本地复核原文，结论 133 份、汇总 3706 行）；公开研究转达证据，USER_NS 黑名单不补、Waydroid 未立项，三门与运行时全部未关闭。
- 研究包指针更新：815 条目（814+容器用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 814 登记）。

- [ELAINA_GAMING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GAMING_USERSPACE_DEEP_2026-12-25.md) `ee8bb38b…4415` — 伊蕾娜游戏用户态深查（转达未本地复核原文，结论 134 份、汇总 3724 行）；公开研究转达证据，Mesa M0 未定、GPU L0 OUT，三门与运行时全部未关闭。
- 研究包指针更新：816 条目（815+游戏用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 815 登记）。

- [ELAINA_OFFICE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_OFFICE_USERSPACE_DEEP_2026-12-25.md) `d1800132…26fc` — 伊蕾娜办公用户态深查（转达未本地复核原文，结论 135 份、汇总 3742 行）；公开研究转达证据，办公未立项，三门与运行时全部未关闭。
- 研究包指针更新：817 条目（816+办公用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 816 登记）。

- [ELAINA_DEV_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DEV_USERSPACE_DEEP_2026-12-25.md) `5ca1467d…67e4` — 伊蕾娜开发用户态深查（转达未本地复核原文，结论 136 份、汇总 3759 行）；公开研究转达证据，builder 待拍板、开发未立项，三门与运行时全部未关闭。
- 研究包指针更新：818 条目（817+开发用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 817 登记）。

- [ELAINA_MEDIA_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MEDIA_USERSPACE_DEEP_2026-12-25.md) `7f042dac…47a7` — 伊蕾娜媒体用户态深查（转达未本地复核原文，结论 137 份、汇总 3777 行）；公开研究转达证据，Mesa M0 未定、iris 未立项，三门与运行时全部未关闭。
- 研究包指针更新：819 条目（818+媒体用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 818 登记）。

- [ELAINA_NAVIGATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NAVIGATION_USERSPACE_DEEP_2026-12-25.md) `3231b8de…d0b3e` — 伊蕾娜导航用户态深查（转达未本地复核原文，结论 138 份、汇总 3794 行）；公开研究转达证据，GNSS 六门未满足，三门与运行时全部未关闭。
- 研究包指针更新：820 条目（819+导航用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 819 登记）。

- [ELAINA_COMMS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_COMMS_USERSPACE_DEEP_2026-12-25.md) `539efbe5…ee49` — 伊蕾娜通信用户态深查（转达未本地复核原文，结论 139 份、汇总 3812 行）；公开研究转达证据，语音/IMS 排除、六门未满足，三门与运行时全部未关闭。
- 研究包指针更新：821 条目（820+通信用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 820 登记）。

- [ELAINA_HEALTH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HEALTH_USERSPACE_DEEP_2026-12-25.md) `8f82fda2…d946` — 伊蕾娜健康与穿戴用户态深查（转达未本地复核原文，结论 140 份、汇总 3829 行）；公开研究转达证据，传感器 L2 可预备、H-PD-2 BLOCKED，三门与运行时全部未关闭。
- 研究包指针更新：822 条目（821+健康与穿戴用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 821 登记）。

- [ELAINA_PAYMENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PAYMENT_USERSPACE_DEEP_2026-12-25.md) `5f943219…dc1` — 伊蕾娜支付与金融用户态深查（转达未本地复核原文，结论 141 份、汇总 3845 行）；公开研究转达证据，NFC 后置、指纹排除，三门与运行时全部未关闭。
- 研究包指针更新：823 条目（822+支付与金融用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 822 登记）。

- [ELAINA_READING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_READING_USERSPACE_DEEP_2026-12-25.md) `339687e7…def8` — 伊蕾娜阅读与教育用户态深查（转达未本地复核原文，结论 142 份、汇总 3861 行）；公开研究转达证据，触控 L0 OUT/L1 预备、中文输入高风险，三门与运行时全部未关闭。
- 研究包指针更新：824 条目（823+阅读与教育用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 823 登记）。

- [ELAINA_CREATIVE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CREATIVE_USERSPACE_DEEP_2026-12-25.md) `da2ab8ba…ab6c` — 伊蕾娜创作用户态深查（转达未本地复核原文，结论 143 份、汇总 3878 行）；公开研究转达证据，GPU 渲染 L0 OUT、音频 H-PD-2 BLOCKED，三门与运行时全部未关闭。
- 研究包指针更新：825 条目（824+创作用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 824 登记）。

- [ELAINA_LIFESTYLE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LIFESTYLE_USERSPACE_DEEP_2026-12-25.md) `da410b2b…1bf6` — 伊蕾娜生活服务与出行用户态深查（转达未本地复核原文，结论 144 份、汇总 3894 行）；公开研究转达证据，Waydroid 未立项、NFC 只读卡，三门与运行时全部未关闭。
- 研究包指针更新：826 条目（825+生活服务与出行用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 825 登记）。

- [HANDOVER_ONYX_LINUX_2026-12-25.md](docs/HANDOVER_ONYX_LINUX_2026-12-25.md) `a678ed3b…6c9a` — 技术交接文档（553 行，整理既有资料、证据等级分列）；交接整理证据，不构成阶段推进，三门与运行时全部未关闭。
- 研究包指针更新：827 条目（826+技术交接文档，含本批回填；整包哈希以当批汇报为准，取代 826 登记）。

- [ELAINA_AIASSISTANT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_AIASSISTANT_USERSPACE_DEEP_2026-12-25.md) `94642f91…942a` — 伊蕾娜 AI 助手用户态深查（转达未本地复核原文，结论 145 份、汇总 3911 行）；公开研究转达证据，NPU 未立项、音频 H-PD-2 BLOCKED，三门与运行时全部未关闭。
- [ELAINA_PIM_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PIM_USERSPACE_DEEP_2026-12-25.md) `fc4f319a…a7a` — 伊蕾娜日历任务与联系人用户态深查（转达未本地复核原文，结论 146 份、汇总 3927 行）；公开研究转达证据，RTC 未知、alarm 未验，三门与运行时全部未关闭。
- 研究包指针更新：829 条目（827+AI 助手与日历任务联系人用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 827 登记）。

- [ELAINA_PHOTO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PHOTO_USERSPACE_DEEP_2026-12-25.md) `0c90696d…35df` — 伊蕾娜摄影与相册用户态深查（转达未本地复核原文，结论 147 份、汇总 3943 行）；公开研究转达证据，相机后置、可用相机排除，三门与运行时全部未关闭。
- 研究包指针更新：830 条目（829+摄影与相册用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 829 登记）。

- [ELAINA_NOTES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NOTES_USERSPACE_DEEP_2026-12-25.md) `1c0f5327…151d` — 伊蕾娜笔记与文档用户态深查（转达未本地复核原文，结论 148 份、汇总 3959 行）；公开研究转达证据，FBE 不可直挂、userdata 未采，三门与运行时全部未关闭。
- 研究包指针更新：831 条目（830+笔记与文档用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 830 登记）。

- [ELAINA_FILES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FILES_USERSPACE_DEEP_2026-12-25.md) `94fe8ea2…0a0a8` — 伊蕾娜文件管理用户态深查（转达未本地复核原文，结论 149 份、汇总 3977 行）；公开研究转达证据，FBE 不可直挂、userdata 未采，三门与运行时全部未关闭。
- 研究包指针更新：832 条目（831+文件管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 831 登记）。

- [ELAINA_VIDEO_PLAYBACK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_PLAYBACK_USERSPACE_DEEP_2026-12-25.md) `d4aa38c3…d898` — 伊蕾娜视频播放用户态深查（转达未本地复核原文，结论 150 份、汇总 3993 行）；公开研究转达证据，iris 未立项、Widevine L3 上限，三门与运行时全部未关闭。
- 研究包指针更新：833 条目（832+视频播放用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 832 登记）。

- [ELAINA_BROWSER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BROWSER_USERSPACE_DEEP_2026-12-25.md) `5fa8c543…9882` — 伊蕾娜浏览器用户态深查（转达未本地复核原文，结论 151 份、汇总 4008 行）；公开研究转达证据，Mesa M0 未定、iris 未立项，三门与运行时全部未关闭。
- 研究包指针更新：834 条目（833+浏览器用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 833 登记）。

- [ELAINA_MUSIC_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MUSIC_USERSPACE_DEEP_2026-12-25.md) `9179b17e…421c` — 伊蕾娜音乐与音频用户态深查（转达未本地复核原文，结论 152 份、汇总 4024 行）；公开研究转达证据，音频 L2 OUT、息屏续播不承诺，三门与运行时全部未关闭。
- 研究包指针更新：835 条目（834+音乐与音频用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 834 登记）。

- [ELAINA_LAUNCHER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LAUNCHER_USERSPACE_DEEP_2026-12-25.md) `4ed75085…c94e` — 伊蕾娜主屏启动器用户态深查（转达未本地复核原文，结论 153 份、汇总 4040 行）；公开研究转达证据，shell 未定版、边缘返回不承诺，三门与运行时全部未关闭。
- 研究包指针更新：836 条目（835+主屏启动器用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 835 登记）。

- [ELAINA_SETTINGS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SETTINGS_USERSPACE_DEEP_2026-12-25.md) `1a3fa669…a407` — 伊蕾娜系统设置与个性化用户态深查（转达未本地复核原文，结论 154 份、汇总 4056 行）；公开研究转达证据，shell 未定版、AOD/指纹不承诺，三门与运行时全部未关闭。
- 研究包指针更新：837 条目（836+系统设置与个性化用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 836 登记）。

- [ELAINA_APPSTORE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_APPSTORE_USERSPACE_DEEP_2026-12-25.md) `6e73a1f7…7ddd` — 伊蕾娜应用商店与软件更新用户态深查（转达未本地复核原文，结论 155 份、汇总 4071 行）；公开研究转达证据，商店/固件更新不承诺，三门与运行时全部未关闭。
- 研究包指针更新：838 条目（837+应用商店与软件更新用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 837 登记）。

- [ELAINA_IME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_IME_USERSPACE_DEEP_2026-12-25.md) `8275f9b6…6b22` — 伊蕾娜输入法与键盘用户态深查（转达未本地复核原文，结论 156 份、汇总 4087 行）；公开研究转达证据，中文 OSK/手写不承诺，三门与运行时全部未关闭。
- 研究包指针更新：839 条目（838+输入法与键盘用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 838 登记）。

- [ELAINA_PASSWORD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PASSWORD_USERSPACE_DEEP_2026-12-25.md) `09facda1…5aef` — 伊蕾娜密码与密钥管理用户态深查（转达未本地复核原文，结论 157 份、汇总 4103 行）；公开研究转达证据，autofill/passkey 不承诺，三门与运行时全部未关闭。
- 研究包指针更新：840 条目（839+密码与密钥管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 839 登记）。

- [ELAINA_TELEPHONY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TELEPHONY_USERSPACE_DEEP_2026-12-25.md) `101e82ff…7fde` — 伊蕾娜电话与短信用户态深查（转达未本地复核原文，结论 158 份、汇总 4119 行）；公开研究转达证据，语音/双卡/紧急呼叫不承诺，三门与运行时全部未关闭。
- 研究包指针更新：841 条目（840+电话与短信用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 840 登记）。

- [ELAINA_SMARTHOME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SMARTHOME_USERSPACE_DEEP_2026-12-25.md) `fc9d1fee…0cf4` — 伊蕾娜智能家居与物联网用户态深查（转达未本地复核原文，结论 159 份、汇总 4135 行）；公开研究转达证据，Matter/Thread/蓝牙配网不承诺，三门与运行时全部未关闭。
- 研究包指针更新：842 条目（841+智能家居与物联网用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 841 登记）。

- [ELAINA_WEATHER_CLOCK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WEATHER_CLOCK_USERSPACE_DEEP_2026-12-25.md) `4927bbf9…4f0b` — 伊蕾娜天气、时钟与小组件用户态深查（转达未本地复核原文，结论 160 份、汇总 4151 行）；公开研究转达证据，闹钟/AOD 不承诺，三门与运行时全部未关闭。
- 研究包指针更新：843 条目（842+天气、时钟与小组件用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 842 登记）。

- [ELAINA_TERMINAL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TERMINAL_USERSPACE_DEEP_2026-12-25.md) `6dfcb9c2…e432` — 伊蕾娜终端与 Shell 用户态深查（转达未本地复核原文，结论 161 份、汇总 4167 行）；公开研究转达证据，终端可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：844 条目（843+终端与 Shell 用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 843 登记）。

- [ELAINA_QR_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_QR_USERSPACE_DEEP_2026-12-25.md) `203fcbef…5494` — 伊蕾娜扫码与二维码用户态深查（转达未本地复核原文，结论 162 份、汇总 4185 行）；公开研究转达证据，相机扫码/NFC/支付不承诺，三门与运行时全部未关闭。
- 研究包指针更新：845 条目（844+扫码与二维码用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 844 登记）。

- [ELAINA_FITNESS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FITNESS_USERSPACE_DEEP_2026-12-25.md) `0b90c01d…1d3c` — 伊蕾娜运动与健身记录用户态深查（转达未本地复核原文，结论 163 份、汇总 4202 行）；公开研究转达证据，自动步数/GPS 轨迹/健康同步不承诺，三门与运行时全部未关闭。
- 研究包指针更新：846 条目（845+运动与健身记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 845 登记）。

- [ELAINA_UTILITIES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_UTILITIES_USERSPACE_DEEP_2026-12-25.md) `cf581b1c…979b` — 伊蕾娜计算器与小工具用户态深查（转达未本地复核原文，结论 164 份、汇总 4219 行）；公开研究转达证据，录音/手电筒/指南针/转写不承诺，三门与运行时全部未关闭。
- 研究包指针更新：847 条目（846+计算器与小工具用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 846 登记）。

- [ELAINA_DESKTOP_MODE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DESKTOP_MODE_USERSPACE_DEEP_2026-12-25.md) `d48d5c4c…a71` — 伊蕾娜桌面模式与外接显示用户态深查（转达未本地复核原文，结论 165 份、汇总 4236 行）；公开研究转达证据，原生外屏/桌面模式不承诺，三门与运行时全部未关闭。
- 研究包指针更新：848 条目（847+桌面模式与外接显示用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 847 登记）。

- [ELAINA_VOICE_MEMO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VOICE_MEMO_USERSPACE_DEEP_2026-12-25.md) `00f1f98d…b3a8` — 伊蕾娜语音备忘录音用户态深查（转达未本地复核原文，结论 166 份、汇总 4252 行）；公开研究转达证据，录音/转写/通话录音不承诺，三门与运行时全部未关闭。
- 研究包指针更新：849 条目（848+语音备忘录音用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 848 登记）。

- [ELAINA_WALLPAPER_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WALLPAPER_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md) `56acf179…dfdf` — 伊蕾娜壁纸与锁屏个性化用户态深查（转达未本地复核原文，结论 167 份、汇总 4268 行）；公开研究转达证据，动态壁纸/AOD/唤醒不承诺，三门与运行时全部未关闭。
- 研究包指针更新：850 条目（849+壁纸与锁屏个性化用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 849 登记）。

- [ELAINA_GAMING_MODE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GAMING_MODE_USERSPACE_DEEP_2026-12-25.md) `de8a7642…3567` — 伊蕾娜游戏模式与性能调度用户态深查（转达未本地复核原文，结论 168 份、汇总 4284 行）；公开研究转达证据，游戏模式/稳帧/狂暴等价不承诺，三门与运行时全部未关闭。
- 研究包指针更新：851 条目（850+游戏模式与性能调度用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 850 登记）。

- [ELAINA_MULTIUSER_GUEST_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MULTIUSER_GUEST_USERSPACE_DEEP_2026-12-25.md) `a5a84177…d301` — 伊蕾娜多用户与访客模式用户态深查（转达未本地复核原文，结论 169 份、汇总 4300 行）；公开研究转达证据，多用户/访客/儿童隔离不承诺，三门与运行时全部未关闭。
- 研究包指针更新：852 条目（851+多用户与访客模式用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 851 登记）。

- [ELAINA_SCREENSHOT_RECORD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SCREENSHOT_RECORD_USERSPACE_DEEP_2026-12-25.md) `fecb237a…a33f` — 伊蕾娜截图与录屏用户态深查（转达未本地复核原文，结论 170 份、汇总 4317 行）；公开研究转达证据，截图/录屏/长截图/Miracast 不承诺，三门与运行时全部未关闭。
- 研究包指针更新：853 条目（852+截图与录屏用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 852 登记）。

- [ELAINA_SPLITSCREEN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SPLITSCREEN_USERSPACE_DEEP_2026-12-25.md) `fa480920…bd32` — 伊蕾娜分屏与多窗口用户态深查（转达未本地复核原文，结论 171 份、汇总 4334 行）；公开研究转达证据，分屏/小窗体验不承诺，三门与运行时全部未关闭。
- 研究包指针更新：854 条目（853+分屏与多窗口用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 853 登记）。

- [ELAINA_FINDMY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FINDMY_USERSPACE_DEEP_2026-12-25.md) `9263e9c0…66c4` — 伊蕾娜查找设备与防丢失用户态深查（转达未本地复核原文，结论 172 份、汇总 4350 行）；公开研究转达证据，查找/激活锁/关机定位不承诺，三门与运行时全部未关闭。
- 研究包指针更新：855 条目（854+查找设备与防丢失用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 854 登记）。

- [ELAINA_SHORTCUTS_AUTOMATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SHORTCUTS_AUTOMATION_USERSPACE_DEEP_2026-12-25.md) `d077d2ec…7461` — 伊蕾娜快捷方式与自动化用户态深查（转达未本地复核原文，结论 173 份、汇总 4367 行）；公开研究转达证据，快捷方式/情景模式/NFC 语音触发不承诺，三门与运行时全部未关闭。
- 研究包指针更新：856 条目（855+快捷方式与自动化用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 855 登记）。

- [ELAINA_DUAL_APPS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DUAL_APPS_USERSPACE_DEEP_2026-12-25.md) `b763e980…6a1` — 伊蕾娜应用双开与工作资料用户态深查（转达未本地复核原文，结论 174 份、汇总 4383 行）；公开研究转达证据，双开/第二空间/隔离强度不承诺，三门与运行时全部未关闭。
- 研究包指针更新：857 条目（856+应用双开与工作资料用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 856 登记）。

- [ELAINA_DISPLAY_COLOR_EYECARE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DISPLAY_COLOR_EYECARE_USERSPACE_DEEP_2026-12-25.md) `89cdcb2c…7b78` — 伊蕾娜显示色彩与护眼用户态深查（转达未本地复核原文，结论 175 份、汇总 4400 行）；公开研究转达证据，色彩/HDR/护眼/调光不承诺，三门与运行时全部未关闭。
- 研究包指针更新：858 条目（857+显示色彩与护眼用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 857 登记）。

- [ELAINA_GESTURES_BUTTONS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GESTURES_BUTTONS_USERSPACE_DEEP_2026-12-25.md) `bc44c705…eb5f` — 伊蕾娜手势与按键用户态深查（转达未本地复核原文，结论 176 份、汇总 4416 行）；公开研究转达证据，手势/唤醒/单手模式不承诺，三门与运行时全部未关闭。
- 研究包指针更新：859 条目（858+手势与按键用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 858 登记）。

- [ELAINA_FONTS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FONTS_USERSPACE_DEEP_2026-12-25.md) `abff1f89…3e8f` — 伊蕾娜字体与排版用户态深查（转达未本地复核原文，结论 177 份、汇总 4432 行）；公开研究转达证据，字体再分发/缩放清晰度不承诺，三门与运行时全部未关闭。
- 研究包指针更新：860 条目（859+字体与排版用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 859 登记）。

- [ELAINA_RINGTONE_VIBRATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_RINGTONE_VIBRATION_USERSPACE_DEEP_2026-12-25.md) `38001ff3…9c2` — 伊蕾娜铃声与震动反馈用户态深查（转达未本地复核原文，结论 178 份、汇总 4448 行）；公开研究转达证据，铃声/震动/勿扰不承诺，三门与运行时全部未关闭。
- 研究包指针更新：861 条目（860+铃声与震动反馈用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 860 登记）。

- [ELAINA_GLOBAL_SEARCH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GLOBAL_SEARCH_USERSPACE_DEEP_2026-12-25.md) `3db594d6…d8` — 伊蕾娜全局搜索用户态深查（转达未本地复核原文，结论 179 份、汇总 4464 行）；公开研究转达证据，全局搜索/拼音检索不承诺，三门与运行时全部未关闭。
- 研究包指针更新：862 条目（861+全局搜索用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 861 登记）。

- [ELAINA_THEME_ICONS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_THEME_ICONS_USERSPACE_DEEP_2026-12-25.md) `304f23af…36d` — 伊蕾娜主题与图标用户态深查（转达未本地复核原文，结论 180 份、汇总 4480 行）；公开研究转达证据，主题/图标个性化不承诺，三门与运行时全部未关闭。
- 研究包指针更新：863 条目（862+主题与图标用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 862 登记）。

- [ELAINA_STATUSBAR_NOTIFICATIONS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_STATUSBAR_NOTIFICATIONS_USERSPACE_DEEP_2026-12-25.md) `9c3771fc…a790` — 伊蕾娜状态栏与通知中心用户态深查（转达未本地复核原文，结论 181 份、汇总 4496 行）；公开研究转达证据，状态栏/通知中心不承诺，三门与运行时全部未关闭。
- 研究包指针更新：864 条目（863+状态栏与通知中心用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 863 登记）。

- [ELAINA_BATTERY_CHARGING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BATTERY_CHARGING_USERSPACE_DEEP_2026-12-25.md) `4b89d121…1ab0` — 伊蕾娜电池与充电管理用户态深查（转达未本地复核原文，结论 182 份、汇总 4512 行）；公开研究转达证据，电池/充电可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：865 条目（864+电池与充电管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 864 登记）。

- [ELAINA_PERMISSIONS_PRIVACY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PERMISSIONS_PRIVACY_USERSPACE_DEEP_2026-12-25.md) `a90560af…cab9` — 伊蕾娜应用权限与隐私指示器用户态深查（转达未本地复核原文，结论 183 份、汇总 4528 行）；公开研究转达证据，权限/隐私可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：866 条目（865+应用权限与隐私指示器用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 865 登记）。

- [ELAINA_STORAGE_CLEANUP_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_STORAGE_CLEANUP_USERSPACE_DEEP_2026-12-25.md) `de362bd6…7b00` — 伊蕾娜存储管理与清理用户态深查（转达未本地复核原文，结论 184 份、汇总 4544 行）；公开研究转达证据，存储清理可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：867 条目（866+存储管理与清理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 866 登记）。

- [ELAINA_BRIGHTNESS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BRIGHTNESS_USERSPACE_DEEP_2026-12-25.md) `ab432d01…eaee` — 伊蕾娜亮度与自动亮度用户态深查（转达未本地复核原文，结论 185 份、汇总 4559 行）；公开研究转达证据，亮度可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：868 条目（867+亮度与自动亮度用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 867 登记）。

- [ELAINA_ROTATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ROTATION_USERSPACE_DEEP_2026-12-25.md) `3cea3b58…5a82` — 伊蕾娜屏幕旋转与方向锁定用户态深查（转达未本地复核原文，结论 186 份、汇总 4574 行）；公开研究转达证据，旋转可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：869 条目（868+屏幕旋转与方向锁定用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 868 登记）。

- [ELAINA_AIRPLANE_NETWORK_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_AIRPLANE_NETWORK_USERSPACE_DEEP_2026-12-25.md) `893150f2…24ef5` — 伊蕾娜飞行模式与网络切换用户态深查（转达未本地复核原文，结论 187 份、汇总 4589 行）；公开研究转达证据，飞行模式与网络切换可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：870 条目（869+飞行模式与网络切换用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 869 登记）。

- [ELAINA_VOLUME_AUDIO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VOLUME_AUDIO_USERSPACE_DEEP_2026-12-25.md) `99780873…8833` — 伊蕾娜音量与音频输出切换用户态深查（转达未本地复核原文，结论 188 份、汇总 4604 行）；公开研究转达证据，音量与音频输出切换可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：871 条目（870+音量与音频输出切换用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 870 登记）。

- [ELAINA_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LOCKSCREEN_USERSPACE_DEEP_2026-12-25.md) `be16523a…4107` — 伊蕾娜锁屏与解锁用户态深查（转达未本地复核原文，结论 189 份、汇总 4619 行）；公开研究转达证据，锁屏与解锁可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：872 条目（871+锁屏与解锁用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 871 登记）。

- [ELAINA_VPN_PROXY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VPN_PROXY_USERSPACE_DEEP_2026-12-25.md) `32b70613…f766` — 伊蕾娜 VPN 与代理用户态深查（转达未本地复核原文，结论 190 份、汇总 4634 行）；公开研究转达证据，VPN 与代理可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：873 条目（872+VPN 与代理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 872 登记）。

- [ELAINA_DND_FOCUS_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DND_FOCUS_USERSPACE_DEEP_2026-12-25.md) `94383665…e3b1` — 伊蕾娜勿扰与专注模式用户态深查（转达未本地复核原文，结论 191 份、汇总 4649 行）；公开研究转达证据，勿扰与专注模式可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：874 条目（873+勿扰与专注模式用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 873 登记）。

- [ELAINA_BLUETOOTH_PAIRING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BLUETOOTH_PAIRING_USERSPACE_DEEP_2026-12-25.md) `2aeaf83b…20fe` — 伊蕾娜蓝牙配对与连接管理用户态深查（转达未本地复核原文，结论 192 份、汇总 4664 行）；公开研究转达证据，蓝牙配对与连接管理可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：875 条目（874+蓝牙配对与连接管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 874 登记）。

- [ELAINA_WIFI_CONNECTION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WIFI_CONNECTION_USERSPACE_DEEP_2026-12-25.md) `212a1ceb…0c0b` — 伊蕾娜 Wi-Fi 连接管理用户态深查（转达未本地复核原文，结论 193 份、汇总 4679 行）；公开研究转达证据，Wi-Fi 连接管理可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：876 条目（875+Wi-Fi 连接管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 875 登记）。

- [ELAINA_MOBILE_DATA_SIM_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MOBILE_DATA_SIM_USERSPACE_DEEP_2026-12-25.md) `ef401d50…6b0b` — 伊蕾娜移动数据与 SIM 管理用户态深查（转达未本地复核原文，结论 194 份、汇总 4694 行）；公开研究转达证据，移动数据与 SIM 管理可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：877 条目（876+移动数据与 SIM 管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 876 登记）。

- [ELAINA_HOTSPOT_SHARING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HOTSPOT_SHARING_USERSPACE_DEEP_2026-12-25.md) `b2561efb…084d` — 伊蕾娜热点与共享网络用户态深查（转达未本地复核原文，结论 195 份、汇总 4709 行）；公开研究转达证据，热点与共享网络可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：878 条目（877+热点与共享网络用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 877 登记）。

- [ELAINA_USB_MODE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_USB_MODE_USERSPACE_DEEP_2026-12-25.md) `66749977…3b42` — 伊蕾娜 USB 连接模式用户态深查（转达未本地复核原文，结论 196 份、汇总 4724 行）；公开研究转达证据，USB 连接模式可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：879 条目（878+USB 连接模式用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 878 登记）。

- [ELAINA_ACCOUNT_SYNC_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ACCOUNT_SYNC_USERSPACE_DEEP_2026-12-25.md) `aa8d3876…6401` — 伊蕾娜账号与同步用户态深查（转达未本地复核原文，结论 197 份、汇总 4739 行）；公开研究转达证据，账号与同步可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：880 条目（879+账号与同步用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 879 登记）。

- [ELAINA_LOCATION_PERMISSION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_LOCATION_PERMISSION_USERSPACE_DEEP_2026-12-25.md) `2bbaa270…35f9` — 伊蕾娜位置定位权限用户态深查（转达未本地复核原文，结论 198 份、汇总 4754 行）；公开研究转达证据，位置定位权限可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：881 条目（880+位置定位权限用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 880 登记）。

- [ELAINA_DEVICE_MANAGEMENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DEVICE_MANAGEMENT_USERSPACE_DEEP_2026-12-25.md) `102f712d…3158` — 伊蕾娜设备管理与企业管控用户态深查（转达未本地复核原文，结论 199 份、汇总 4769 行）；公开研究转达证据，设备管理与企业管控可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：882 条目（881+设备管理与企业管控用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 881 登记）。

- [ELAINA_SCREEN_TIME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SCREEN_TIME_USERSPACE_DEEP_2026-12-25.md) `8440f407…8375` — 伊蕾娜屏幕使用时间与数字健康用户态深查（转达未本地复核原文，结论 200 份、汇总 4782 行）；公开研究转达证据，屏幕使用时间与数字健康可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：883 条目（882+屏幕使用时间与数字健康用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 882 登记）。

- [ELAINA_KEYBOARD_MOUSE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_KEYBOARD_MOUSE_USERSPACE_DEEP_2026-12-25.md) `4a3e6913…abf21` — 伊蕾娜键鼠与外设用户态深查（转达未本地复核原文，结论 201 份、汇总 4795 行）；公开研究转达证据，键鼠与外设可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：884 条目（883+键鼠与外设用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 883 登记）。

- [ELAINA_PARENTAL_CONTROL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PARENTAL_CONTROL_USERSPACE_DEEP_2026-12-25.md) `644f7487…ec4` — 伊蕾娜家长控制用户态深查（转达未本地复核原文，结论 202 份、汇总 4808 行）；公开研究转达证据，家长控制可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：885 条目（884+家长控制用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 884 登记）。

- [ELAINA_SYSTEM_MONITORING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SYSTEM_MONITORING_USERSPACE_DEEP_2026-12-25.md) `5f63ac11…355a` — 伊蕾娜系统监控诊断用户态深查（转达未本地复核原文，结论 203 份、汇总 4821 行）；公开研究转达证据，系统监控诊断可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：886 条目（885+系统监控诊断用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 885 登记）。

- [ELAINA_ARCHIVE_COMPRESSION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ARCHIVE_COMPRESSION_USERSPACE_DEEP_2026-12-25.md) `75f3f0b9…5809` — 伊蕾娜文件压缩归档校验用户态深查（转达未本地复核原文，结论 204 份、汇总 4834 行）；公开研究转达证据，文件压缩归档校验可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：887 条目（886+文件压缩归档校验用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 886 登记）。

- [ELAINA_REMOTE_DESKTOP_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_REMOTE_DESKTOP_USERSPACE_DEEP_2026-12-25.md) `84a4ca4f…0751` — 伊蕾娜远程桌面远程协助用户态深查（转达未本地复核原文，结论 205 份、汇总 4847 行）；公开研究转达证据，远程桌面远程协助可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：888 条目（887+远程桌面远程协助用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 887 登记）。

- [ELAINA_PRINT_SCAN_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PRINT_SCAN_USERSPACE_DEEP_2026-12-25.md) `ffaedfb4…e59` — 伊蕾娜打印扫描用户态深查（转达未本地复核原文，结论 206 份、汇总 4860 行）；公开研究转达证据，打印扫描可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：889 条目（888+打印扫描用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 888 登记）。

- [ELAINA_TASK_HABIT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TASK_HABIT_USERSPACE_DEEP_2026-12-25.md) `65342735…bde` — 伊蕾娜任务管理习惯用户态深查（转达未本地复核原文，结论 207 份、汇总 4873 行）；公开研究转达证据，任务管理习惯可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：890 条目（889+任务管理习惯用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 889 登记）。

- [ELAINA_MEETING_VIDEO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MEETING_VIDEO_USERSPACE_DEEP_2026-12-25.md) `aa8228e6…f278` — 伊蕾娜会议视频通话用户态深查（转达未本地复核原文，结论 208 份、汇总 4886 行）；公开研究转达证据，会议视频通话可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：891 条目（890+会议视频通话用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 890 登记）。

- [ELAINA_MINDMAP_WHITEBOARD_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MINDMAP_WHITEBOARD_USERSPACE_DEEP_2026-12-25.md) `c7595a80…753d` — 伊蕾娜思维导图白板用户态深查（转达未本地复核原文，结论 209 份、汇总 4899 行）；公开研究转达证据，思维导图白板可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：892 条目（891+思维导图白板用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 891 登记）。

- [ELAINA_ACCOUNTING_INVOICE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ACCOUNTING_INVOICE_USERSPACE_DEEP_2026-12-25.md) `8a5c7483…b2f6` — 伊蕾娜个人记账发票管理用户态深查（转达未本地复核原文，结论 210 份、汇总 4912 行）；公开研究转达证据，个人记账发票管理可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：893 条目（892+个人记账发票管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 892 登记）。

- [ELAINA_TRANSLATION_DICTIONARY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_TRANSLATION_DICTIONARY_USERSPACE_DEEP_2026-12-25.md) `b5f74ad4…3f79` — 伊蕾娜翻译词典用户态深查（转达未本地复核原文，结论 211 份、汇总 4925 行）；公开研究转达证据，翻译词典可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：894 条目（893+翻译词典用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 893 登记）。

- [ELAINA_DIARY_JOURNAL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DIARY_JOURNAL_USERSPACE_DEEP_2026-12-25.md) `c3772bce…39b2` — 伊蕾娜日记手账用户态深查（转达未本地复核原文，结论 212 份、汇总 4938 行）；公开研究转达证据，日记手账可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：895 条目（894+日记手账用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 894 登记）。

- [ELAINA_PODCAST_AUDIO_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PODCAST_AUDIO_USERSPACE_DEEP_2026-12-25.md) `1030b1c7…5096` — 伊蕾娜播客制作音频编辑用户态深查（转达未本地复核原文，结论 213 份、汇总 4951 行）；公开研究转达证据，播客制作音频编辑可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：896 条目（895+播客制作音频编辑用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 895 登记）。

- [ELAINA_DIGITAL_ID_WALLET_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DIGITAL_ID_WALLET_USERSPACE_DEEP_2026-12-25.md) `3a56f267…0be9` — 伊蕾娜电子证件票夹用户态深查（转达未本地复核原文，结论 214 份、汇总 4964 行）；公开研究转达证据，电子证件票夹可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：897 条目（896+电子证件票夹用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 896 登记）。

- [ELAINA_PET_PLANT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PET_PLANT_USERSPACE_DEEP_2026-12-25.md) `75872199…0fcb7` — 伊蕾娜宠物植物养护用户态深查（转达未本地复核原文，结论 215 份、汇总 4977 行）；公开研究转达证据，宠物植物养护可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：898 条目（897+宠物植物养护用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 897 登记）。

- [ELAINA_RECIPE_COOKING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_RECIPE_COOKING_USERSPACE_DEEP_2026-12-25.md) `df28ef33…573b` — 伊蕾娜菜谱烹饪用户态深查（转达未本地复核原文，结论 216 份、汇总 4990 行）；公开研究转达证据，菜谱烹饪可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：899 条目（898+菜谱烹饪用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 898 登记）。

- [ELAINA_FAMILY_SHARING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FAMILY_SHARING_USERSPACE_DEEP_2026-12-25.md) `173a33e1…d816` — 伊蕾娜家庭共享亲情关怀用户态深查（转达未本地复核原文，结论 217 份、汇总 5003 行）；公开研究转达证据，家庭共享亲情关怀可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：900 条目（899+家庭共享亲情关怀用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 899 登记）。

- [ELAINA_VEHICLE_TRAVEL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VEHICLE_TRAVEL_USERSPACE_DEEP_2026-12-25.md) `ba8fb3ae…c02d` — 伊蕾娜车辆出行记录用户态深查（转达未本地复核原文，结论 218 份、汇总 5016 行）；公开研究转达证据，车辆出行记录可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：901 条目（900+车辆出行记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 900 登记）。

- [ELAINA_CHILD_PARENTING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CHILD_PARENTING_USERSPACE_DEEP_2026-12-25.md) `606932bb…3c36` — 伊蕾娜儿童育儿用户态深查（转达未本地复核原文，结论 219 份、汇总 5029 行）；公开研究转达证据，儿童育儿可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：902 条目（901+儿童育儿用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 901 登记）。

- [ELAINA_FITNESS_TRAINING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FITNESS_TRAINING_USERSPACE_DEEP_2026-12-25.md) `9bf86dcb…8d4a` — 伊蕾娜健身运动训练用户态深查（转达未本地复核原文，结论 220 份、汇总 5042 行）；公开研究转达证据，健身运动训练可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：903 条目（902+健身运动训练用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 902 登记）。

- [ELAINA_MEDICAL_HEALTH_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MEDICAL_HEALTH_USERSPACE_DEEP_2026-12-25.md) `30de4a8d…6280` — 伊蕾娜医疗健康记录用户态深查（转达未本地复核原文，结论 221 份、汇总 5055 行）；公开研究转达证据，医疗健康记录可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：904 条目（903+医疗健康记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 903 登记）。

- [ELAINA_SLEEP_SCHEDULE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SLEEP_SCHEDULE_USERSPACE_DEEP_2026-12-25.md) `bad62296…31c6` — 伊蕾娜睡眠作息用户态深查（转达未本地复核原文，结论 222 份、汇总 5068 行）；公开研究转达证据，睡眠作息可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：905 条目（904+睡眠作息用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 904 登记）。

- [ELAINA_NUTRITION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_NUTRITION_USERSPACE_DEEP_2026-12-25.md) `42db6a38…4863` — 伊蕾娜饮食营养记录用户态深查（转达未本地复核原文，结论 223 份、汇总 5081 行）；公开研究转达证据，饮食营养记录可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：906 条目（905+饮食营养记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 905 登记）。

- [ELAINA_PERIOD_REPRODUCTIVE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PERIOD_REPRODUCTIVE_USERSPACE_DEEP_2026-12-25.md) `3cfa2b78…4f67` — 伊蕾娜经期生殖健康记录用户态深查（转达未本地复核原文，结论 224 份、汇总 5094 行）；公开研究转达证据，经期生殖健康记录可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：907 条目（906+经期生殖健康记录用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 906 登记）。

- [ELAINA_MOOD_MENTAL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MOOD_MENTAL_USERSPACE_DEEP_2026-12-25.md) `f9817185…78d2` — 伊蕾娜情绪心理健康用户态深查（转达未本地复核原文，结论 225 份、汇总 5107 行）；公开研究转达证据，情绪心理健康可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：908 条目（907+情绪心理健康用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 907 登记）。

- [ELAINA_HABIT_QUIT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HABIT_QUIT_USERSPACE_DEEP_2026-12-25.md) `8aba8f9a…6982` — 伊蕾娜习惯打卡戒断用户态深查（转达未本地复核原文，结论 226 份、汇总 5120 行）；公开研究转达证据，习惯打卡戒断可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：909 条目（908+习惯打卡戒断用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 908 登记）。

- [ELAINA_ELDERLY_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ELDERLY_ACCESSIBILITY_USERSPACE_DEEP_2026-12-25.md) `c4f69507…ad44` — 伊蕾娜老年与无障碍关怀用户态深查（转达未本地复核原文，结论 227 份、汇总 5133 行）；公开研究转达证据，老年与无障碍关怀可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：910 条目（909+老年与无障碍关怀用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 909 登记）。

- [ELAINA_JOB_RESUME_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_JOB_RESUME_USERSPACE_DEEP_2026-12-25.md) `91f27196…edbc` — 伊蕾娜求职与简历用户态深查（转达未本地复核原文，结论 228 份、汇总 5146 行）；公开研究转达证据，求职与简历可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：911 条目（910+求职与简历用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 910 登记）。

- [ELAINA_WORK_COLLABORATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WORK_COLLABORATION_USERSPACE_DEEP_2026-12-25.md) `06246b19…5b67` — 伊蕾娜工作协作与项目管理用户态深查（转达未本地复核原文，结论 229 份、汇总 5159 行）；公开研究转达证据，工作协作与项目管理可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：912 条目（911+工作协作与项目管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 911 登记）。

- [ELAINA_RENTAL_MOVING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_RENTAL_MOVING_USERSPACE_DEEP_2026-12-25.md) `4e687513…e4cf7` — 伊蕾娜租房与搬家用户态深查（转达未本地复核原文，结论 230 份、汇总 5172 行）；公开研究转达证据，租房与搬家可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：913 条目（912+租房与搬家用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 912 登记）。

- [ELAINA_SECOND_HAND_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SECOND_HAND_USERSPACE_DEEP_2026-12-25.md) `d6068254…a305` — 伊蕾娜二手闲置与回收用户态深查（转达未本地复核原文，结论 231 份、汇总 5185 行）；公开研究转达证据，二手闲置与回收可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：914 条目（913+二手闲置与回收用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 913 登记）。

- [ELAINA_WEDDING_EVENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WEDDING_EVENT_USERSPACE_DEEP_2026-12-25.md) `7a69daf9…7e00` — 伊蕾娜婚礼与活动策划用户态深查（转达未本地复核原文，结论 232 份、汇总 5198 行）；公开研究转达证据，婚礼与活动策划可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：915 条目（914+婚礼与活动策划用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 914 登记）。

- [ELAINA_HOME_RENOVATION_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HOME_RENOVATION_USERSPACE_DEEP_2026-12-25.md) `70b2d8a7…e7b6` — 伊蕾娜装修与家居改造用户态深查（转达未本地复核原文，结论 233 份、汇总 5211 行）；公开研究转达证据，装修与家居改造可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：916 条目（915+装修与家居改造用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 915 登记）。

- [ELAINA_GARDENING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_GARDENING_USERSPACE_DEEP_2026-12-25.md) `49b57bf0…0424` — 伊蕾娜园艺与阳台种植用户态深查（转达未本地复核原文，结论 234 份、汇总 5224 行）；公开研究转达证据，园艺与阳台种植可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：917 条目（916+园艺与阳台种植用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 916 登记）。

- [ELAINA_PET_MEDICAL_INSURANCE_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PET_MEDICAL_INSURANCE_USERSPACE_DEEP_2026-12-25.md) `7433fc38…f0b1` — 伊蕾娜宠物医疗与保险用户态深查（转达未本地复核原文，结论 235 份、汇总 5237 行）；公开研究转达证据，宠物医疗与保险可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：918 条目（917+宠物医疗与保险用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 917 登记）。

- [ELAINA_CAMPING_OUTDOOR_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CAMPING_OUTDOOR_USERSPACE_DEEP_2026-12-25.md) `3618d2bd…abc4` — 伊蕾娜露营与户外活动用户态深查（转达未本地复核原文，结论 236 份、汇总 5250 行）；公开研究转达证据，露营与户外活动可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：919 条目（918+露营与户外活动用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 918 登记）。

- [ELAINA_COLLECTIBLES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_COLLECTIBLES_USERSPACE_DEEP_2026-12-25.md) `c892b2d4…d38d` — 伊蕾娜收藏品与贵重物品管理用户态深查（转达未本地复核原文，结论 237 份、汇总 5263 行）；公开研究转达证据，收藏品与贵重物品管理可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：920 条目（919+收藏品与贵重物品管理用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 919 登记）。

- [ELAINA_HOME_EMERGENCY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HOME_EMERGENCY_USERSPACE_DEEP_2026-12-25.md) `46909f68…1469` — 伊蕾娜家庭应急与防灾用户态深查（转达未本地复核原文，结论 238 份、汇总 5276 行）；公开研究转达证据，家庭应急与防灾可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：921 条目（920+家庭应急与防灾用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 920 登记）。

- [ELAINA_FISHING_WATER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FISHING_WATER_USERSPACE_DEEP_2026-12-25.md) `91da24d3…4bb8` — 伊蕾娜钓鱼与水上活动用户态深查（转达未本地复核原文，结论 239 份、汇总 5289 行）；公开研究转达证据，钓鱼与水上活动可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：922 条目（921+钓鱼与水上活动用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 921 登记）。

- [ELAINA_BIRDWATCHING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BIRDWATCHING_USERSPACE_DEEP_2026-12-25.md) `862d440e…3569` — 伊蕾娜观鸟与自然观察用户态深查（转达未本地复核原文，结论 240 份、汇总 5302 行）；公开研究转达证据，观鸟与自然观察可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：923 条目（922+观鸟与自然观察用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 922 登记）。

- [ELAINA_ASTRONOMY_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_ASTRONOMY_USERSPACE_DEEP_2026-12-25.md) `7e2f5fb7…93b0` — 伊蕾娜天文与观星用户态深查（转达未本地复核原文，结论 241 份、汇总 5315 行）；公开研究转达证据，天文与观星可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：924 条目（923+天文与观星用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 923 登记）。

- [ELAINA_CYCLING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_CYCLING_USERSPACE_DEEP_2026-12-25.md) `1f7070e6…db66` — 伊蕾娜骑行与自行车维护用户态深查（转达未本地复核原文，结论 242 份、汇总 5328 行）；公开研究转达证据，骑行与自行车维护可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：925 条目（924+骑行与自行车维护用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 924 登记）。

- [ELAINA_HIKING_TRAIL_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_HIKING_TRAIL_USERSPACE_DEEP_2026-12-25.md) `bf7f7f1e…7767` — 伊蕾娜登山徒步与越野跑用户态深查（转达未本地复核原文，结论 243 份、汇总 5341 行）；公开研究转达证据，登山徒步与越野跑可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：926 条目（925+登山徒步与越野跑用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 925 登记）。

- [ELAINA_BOARD_GAMES_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_BOARD_GAMES_USERSPACE_DEEP_2026-12-25.md) `9548d831…deee` — 伊蕾娜棋牌与桌游用户态深查（转达未本地复核原文，结论 244 份、汇总 5354 行）；公开研究转达证据，棋牌与桌游可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：927 条目（926+棋牌与桌游用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 926 登记）。

- [ELAINA_SKIING_WINTER_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_SKIING_WINTER_USERSPACE_DEEP_2026-12-25.md) `8b3ce80d…8f7f6` — 伊蕾娜滑雪与冬季活动用户态深查（转达未本地复核原文，结论 245 份、汇总 5367 行）；公开研究转达证据，滑雪与冬季活动可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：928 条目（927+滑雪与冬季活动用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 927 登记）。

- [ELAINA_DIY_CRAFT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_DIY_CRAFT_USERSPACE_DEEP_2026-12-25.md) `18eb67f3…af8d` — 伊蕾娜手工与 DIY 制作用户态深查（转达未本地复核原文，结论 246 份、汇总 5380 行）；公开研究转达证据，手工与 DIY 制作可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：929 条目（928+手工与 DIY 制作用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 928 登记）。

- [ELAINA_FILM_TV_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_FILM_TV_USERSPACE_DEEP_2026-12-25.md) `6062dca3…7ebd` — 伊蕾娜电影剧集与影音收藏用户态深查（转达未本地复核原文，结论 247 份、汇总 5393 行）；公开研究转达证据，电影剧集与影音收藏可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：930 条目（929+电影剧集与影音收藏用户态深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 929 登记）。

- [ELAINA_PHOTO_POST_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_PHOTO_POST_USERSPACE_DEEP_2026-12-25.md) `4a8ca374…addfb` — 伊蕾娜用户态深查批量补齐（转达未本地复核原文，结论 251 份、汇总 5445 行）；公开研究转达证据，五项可用性不承诺，三门与运行时全部未关闭。
- [ELAINA_MUSIC_INSTRUMENT_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_MUSIC_INSTRUMENT_USERSPACE_DEEP_2026-12-25.md) `4688071f…52fe2` — 伊蕾娜用户态深查批量补齐（转达未本地复核原文，结论 251 份、汇总 5445 行）；公开研究转达证据，五项可用性不承诺，三门与运行时全部未关闭。
- [ELAINA_WRITING_PUBLISHING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_WRITING_PUBLISHING_USERSPACE_DEEP_2026-12-25.md) `29b569d2…51236` — 伊蕾娜用户态深查批量补齐（转达未本地复核原文，结论 251 份、汇总 5445 行）；公开研究转达证据，五项可用性不承诺，三门与运行时全部未关闭。
- [ELAINA_VIDEO_EDITING_USERSPACE_DEEP_2026-12-25.md](docs/ELAINA_VIDEO_EDITING_USERSPACE_DEEP_2026-12-25.md) `4bbb17d9…130ac` — 伊蕾娜用户态深查批量补齐（转达未本地复核原文，结论 251 份、汇总 5445 行）；公开研究转达证据，五项可用性不承诺，三门与运行时全部未关闭。
- 研究包指针更新：934 条目（929+电影/摄影/音乐/写作/视频五份深查，含汇总更新与本批回填；整包哈希以当批汇报为准，取代 930 登记）。
- [BUILDER_FIRST_TRIAL_RESULT_2026-12-25.md](docs/nixos/BUILDER_FIRST_TRIAL_RESULT_2026-12-25.md) `80d37fe7…` — nixbuild.net 远端构建实测（toplevel EXIT 0、闭包 581 paths）；非真机验证，产物 UNVERIFIED 禁刷。
- 研究包指针更新：935 条目（934+builder 首验结果，含本批回填；整包哈希以当批汇报为准）。
- [MESA825_BUILD_RESULT_2026-12-26.md](docs/hardware/MESA825_BUILD_RESULT_2026-12-26.md) `6ac2d083…9b0a` — Mesa 825 M0 选 A 远端构建实测（EXIT 0、outPath 1dad559w…）；非真机验证，产物 UNVERIFIED 禁刷。
- 研究包指针更新：942 条目（935+7 件，含本批回填；整包哈希以当批汇报为准）。
- [HAKIOS_ONYX_RESEARCH_2026-12-26.md](docs/boot-chain/HAKIOS_ONYX_RESEARCH_2026-12-26.md) `84e275b4…12c3` — 公开源码+自述证据；非真机验证，UNVERIFIED 禁刷。
- [UBOOT_ROUTE_EVAL_2026-12-26.md](docs/boot-chain/UBOOT_ROUTE_EVAL_2026-12-26.md) `f5a525d3…d387d` — 只读源码评估证据。
- [UBOOT_HOST_PREP_2026-12-26.md](docs/boot-chain/UBOOT_HOST_PREP_2026-12-26.md) `4ab95804…2e23` — 静态 dry-run+合成测试 14/14 证据。
- 研究包指针更新：946 条目（942+4 件，含本批回填；整包哈希以当批汇报为准）。
- [UBOOT_MAINLINE_PREP_2026-12-26.md](docs/boot-chain/UBOOT_MAINLINE_PREP_2026-12-26.md) `c91908f4…` — 定版+打包草案+验收 14/14；构建未做，不得称构建成功。
- 研究包指针更新：1003 条目（1002+1 件，含本批回填；整包哈希以当批汇报为准）。
- [LIVE_PROBE_ANALYSIS_2026-12-26.md](docs/boot-chain/LIVE_PROBE_ANALYSIS_2026-12-26.md) `7677411b…4317` — 真机只读采集脱敏分析（GPT 原始条目主机复算 CRC 6/6）；原始包私有不入册。
