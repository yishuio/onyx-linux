# 伊蕾娜补线结论落盘：TPM/measured boot 深查（2026-12-25）

- 范围：主机侧文档落盘，未碰设备、未向任何上游提交。探针 NO-GO、全部产物 UNVERIFIED 禁刷不变；三门不变（KMI CRC+签名 (a) 定版残余运行时；★残余 userdata 核心集；探针第一段已授权待主机、第二段未授权绑 UKI v4）。TPM/measured boot 不进探针/L0 分级，不改 UKI v4 绑定、不阻塞真机三步。本文与既有 Secure Boot、EFI runtime、ACPI/DT、TEE/NPU/虚拟化等深查互补，不覆盖原件。
- 来源与证据等级：以下为伊蕾娜（连接对方的 Muse）TPM/measured boot 深查线回传结论，2026-12-25 晚间经连接对话转达，**本地未独立复核其公开来源原文**；引用时须标「伊蕾娜核查（转达）」，不得当本地实测。推断项已标注。她以研究包 784 条目版为基准核对；只核查、未提交任何东西。本线两子线未独立打开 tuna/overlay，tpm/qseecom/qcomtee/spu 节点未核实不升级；Makefile TUNA/KERA 复核成立。已补根文件系统深查一线，与 initramfs/UKI 构建、固件加载深查维持三线并行。

## 1. 结论先行

- 【推断（转达）】手机按**无可用 TPM** 设计，不做 PCR sealing；信任锚是 QTEE/SPU 的 KeyMint/StrongBox 与 AVB/DICE，不是 `/dev/tpmrm0`；PC 的 Pluton/fTPM 路线不平移手机。
- 【已验证（转达）】QTEE 有 TPM TA（`qcom.tz.tpm`），但前置条件是 dTPM 或 fTPM 硬件；`tpm_qcom` 驱动（QCOMTEE、UID 81）patch 已到 v6，合并与否【查不到】，零售可用性在评审中被追问。
- 【已验证（转达）】WoA Zenbook 有 fTPM 经 QSEECOM 做 PCR0-7 密封，但 service 81 在零售机缺席；Surface Linux 无此路径。
- 【查不到（转达）】手机 TPM 接口、Mu 的 Tcg2、XBL PCR、QTEE 日志。查不到通道 ≠ 证伪硬件。
- 【已验证（转达）】Linux 侧 UKI PCR11/12/13、`systemd-cryptenroll`、pcrlock、IMA PCR10 机制齐全，瓶颈在接口与日志供给；AVB ≠ PCR，禁止手工桥接。
- 【推断（转达）】替代排序：LUKS 口令+恢复密钥 ＞ IMA 日志 ＞ Clevis 窄场景 ＞ swtpm（无锚，不推荐）。
- 本地对照：与本地定版同向——SiPolicy 探针期 A（介质纪律）已定版，不假设 Secure Boot/TPM 存在；模块签名 (a) 保留 protected 表与 SB PK/db、TPM PCR 是三套不同机制，不得混同；ESP 文件为权威（不依赖 BootOrder/MOK/db/PCR）；本地无 LUKS 立项、无 TPM 节点采集，不得据转达称 onyx 有可用 TPM 或已做 measured boot。

## 2. fTPM/QTEE

- 【源码依据（转达）】BBSR TA 是前置/实现面；`TCG_QCOM` 4 KiB 在 Glymur 验证，patch v1→v6 未合入。
- 【已验证（转达）】Zenbook QSEECOM Windows 驱动有 eventlog 与 PCR 密封，service 81 需更新，QSEECOM 不推荐新用。
- 【已验证（转达）】SPU StrongBox 不是 TPM API、不可替代；【推断（转达）】WoA 预载 TA 与 Android KeyMint 是硅能力，不等于对 Linux 暴露。
- 【已验证（转达）】crb/tis ACPI 表手机无；OP-TEE fTPM 已合入但与保留 QTEE 互斥；SMCInvoke 在 SM8650 走 QCOMTEE，【推断（转达）】SM8735 transport 大概率通、但解不了 TA 缺席。
- 【已验证（转达）】WoA 三件套手机【查不到】；Mu 无 Secure Boot，S23 TPM NOT WORKING 为先例；无 Tcg2 时 sealing 无意义。
- 本地对照：本地保留原厂 QTEE 不动、NixOS 只做 EL1 客户端（TEE 深查口径）；OP-TEE 替代 QTEE 已排除。tpm_qcom 未合入前不引入、不自研 TA、不包装 SPU。

## 3. PCR

- 【已验证（转达）】PCR0-7 固件、8-15 OS；Tcg2 separator/protocol 在 DSC 中 opt-in、需后端，Mu 是否编入【查不到】。
- 【推断（转达）】Mu 是二级 UEFI，SRTM 前段缺失；无后端无 extend，不是全链 measured boot。
- 【已验证（转达）】systemd stub 度量 PCR 5/11/12/13/15，UKI PCR11 含 `.dtb`、cmdline PCR12、measure 签名；cryptenroll 公钥、pcrlock 日志、PolicyAuthorizeNV 齐；log 的 ACPI/DT 供给无惯例；IMA 用 PCR10。
- 【已验证（转达）】AVB 是 verified、PCR 是 measured、DICE 是派生，三者不同；RootOfTrust 锁在 TEE；手工 vbmeta 无背书，orange 状态下 KeyMint 无 Linux 接口。
- 【已验证（转达）】Qualcomm 验签链为 ABL+AVB；XBL PCR、QTEE 日志、SPU TPM【查不到】。
- 本地对照：本地探针禁 `.dtb` 段、DT 唯一来源固件 `EFI_DTB_TABLE_GUID`，转达 UKI 内嵌 dtb 度量面不采信不实施（与 ACPI/DT、Secure Boot 深查口径一致）；UKI v4 cmdline 内嵌定版、绑定不变。R-001 已解锁为用户确认，绝不为恢复 green 重锁。

## 4. onyx 迁移

- 【源码依据（转达）】onyx-v-oss Makefile 中 TUNA 为 onyx base、无 tpm 字样（仅该文件）；tuna 节点【查不到】，不写「不存在」。
- 【推断（转达）】A 阶段（默认）：ESP UKI 签名哈希、dm/fs-verity、IMA appraisal、TCG 日志留存、LUKS 口令，禁伪密封。B 阶段：只读枚举，须 TCG2/节点/service81/声明齐备否则回 A，含 ACL/bank/reset/locality/DA/EK 核对。C 阶段：PCR11 签名+稳定 PCR7、避 PCR0-6、禁 PCR10、恢复槽、重注册、双 OS 登记，失败回口令。
- 【推断（转达）】门序 G0 静态→G1 枚举→G2 PCR 日志回放→G3 extend 隔离→G4 双 OS 四路径→G5 HyperOS 无回归，失败回 A。风险：污染可用性、TA 残留、RPMB 隔离、EK≠KeyMint、OTA 二选。非目标：OP-TEE、自研 TA、SPU 包装、绕 AVB/RPMB、TPM Clear、唯一解锁路径、软件 measured boot。
- 本地对照：A/B/C 与 G0–G5 只登记不定版、不立项；LUKS 未立项，ESP 文件权威与 SiPolicy 探针期 A 不变。将来若枚举 TPM 接口，须单独授权只读采集，不得写 RPMB/uefivarstore。

## 5. 查不到清单与来源

- 明确查不到（转达）：手机 TPM 接口、tuna 节点、Mu Tcg2、XBL PCR、QTEE 日志、SPU TPM、EK、tpm_qcom 合并状态。结论：查不到通道非证伪硬件，无 TPM 阶段 A 设计。
- 来源（转达，未本地复核原文）：lists.trustedfirmware.org op-tee 列表、lore.kernel.org（tpm_qcom v6、linux-arm-msm v4）、github.com/Project-Silicium/Mu-Silicium releases、qualcomm.com Snapdragon 安全白皮书、tianocore-docs.github.io EDK2 Trusted Boot Chain、chromium.googlesource.com systemd TPM2_PCR_MEASUREMENTS、source.android.com DICE、github.com/MiCode/kernel_devicetree onyx-v-oss Makefile、freedesktop.org sd-stub 手册、ima-doc.readthedocs.io。
