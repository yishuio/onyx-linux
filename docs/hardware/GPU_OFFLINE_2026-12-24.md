# ONYX GPU / KGSL 离线闭包与固件清单（2026-12-24，并行 AA）

- 范围：主机侧只读。未碰设备、未刷写、未运行包内脚本、未碰 `research/ack-kmi` 构建树与共享看板；专有二进制只记清单与 SHA256，不打包、不分发、不转录固件字节。
- 来源样本：同版本官方 Fastboot 包 `OS3.0.303.0.WOLCNXM` 已提取物（溯源见 `firmware/PROVENANCE.md`）：`firmware/ko-manifest.tsv`（925 条，SHA256 `749bdcaa…e11100`）、`artifacts/kmi-2026-12-24/depends-edges.tsv`（SHA256 `8f478bf2…a42366`）、`vendor_boot.img` 内基底 DTB、`artifacts/kmi-2026-12-24/stock-ikconfig.txt`。`.ko` 字符串与 DTB 解析在沙箱内只读完成（自写解析器，输入逐项声明）。
- 证据等级：下文标 `已验证（本项目，离线样本）` 者为样本实测解析；与本机逐字节等同未证（U1 残余），Linux 功能验证仍为零。**模块存在/闭包完整 ≠ KGSL 能 probe，更 ≠ Turnip 能渲染**；同 SoC yupei 实证只作 `已验证（第三方）` 引用，不作 onyx 结论。
- 定位：GPU 硬件渲染在 L0 明确 OUT、L1 IN（见 `DRIVER_MATRIX.md` §7.3 冻结清单）；本文只为 L1 备料，不改变 L0 范围。

## 1. 结论摘要

1. **KGSL 闭包样本侧完整**：`msm_kgsl` depends 传递闭包 55 个模块（含自身，与 KMI 真实分析口径复算一致），全部在 925 条清单内有实物，合计约 9.56 MB；`msm_drm` 闭包 79 个、约 12.60 MB；两者并集 85 个、约 17.37 MB。再加 DT/调频侧必需的 `gpucc-tuna`、`governor_msm_adreno_tz`、`governor_gpubw_mon`（三者均**不在** KGSL/DRM 的 depends 闭包内，见 §2.3），图形栈全集 88 个模块、约 17.46 MB，清单内零缺失。
2. **chipid 由样本 DT 实证**：基底 DTB 的 `qcom,kgsl-3d0@3d00000` 节点 `qcom,chipid=0x44030000`、`qcom,gpu-model="Adreno825"`（Tuna 份；Tuna 7 份为 `Adreno822`、chipid 相同）。此前 chipid 只来自 yupei 第三方记录，现升级为离线样本实测；Mesa 主线 825 条目只有 `0xffff44030000` 形式、KGSL 裸 id 匹配仍待验（既有结论不变）。
3. **固件引用面极窄**：`msm_kgsl.ko` 字符串中 gen8 世代固件名只有 **`gen80600_gmu.bin`** 一个（与 compatible `qcom,adreno-gpu-gen8-6-0` 对应）；无 `gen80600_sqe/zap/aqe` 文件名字符串。zap 在 DT 中只有保留区引用（`gpu_microcode_region@94e9a000`，8 KiB，no-map），无 `firmware-name`——zap 大概率由 TZ/ABL 预载入保留区、驱动经 SCM 恢复（模块内有 `SCM zap resume call failed` 字符串），此为 `理论兼容` 推导，未实证。
4. **固件文件本体不在已提取集内**：`gen80600_gmu.bin` 本体未定位——`vendor_a`/`odm_a` 分区未解包（LP 元数据记 vendor_a 1,760,661,504 B、odm_a 1,620,733,952 B），包内 `NON-HLOS.bin` 未解出。故其路径、大小、SHA256 均为 `未知`，是 L1 前必须补的清单项（§4）。
5. **加载形态不对称**：`msm_kgsl.ko` 只在 vendor_dlkm（不在 vendor_boot 一阶段集），`gpucc-tuna.ko` 只在 vendor_boot（不在 vendor_dlkm）。Linux 侧若只搬 vendor_dlkm 模块集，GPU 时钟驱动会缺席；只搬一阶段集则没有 KGSL 本体。两集必须合并取用（§3）。

## 2. 模块闭包（depends 口径）

口径说明：闭包由 `depends-edges.tsv`（源自各 `.ko` modinfo `depends=`）传递计算，含自身；这是**声明依赖**口径，不含 DT phandle 依赖、不含符号级 CRC 判定（CRC 见 KMI 真实分析：样本侧 3905/3905 全等，候选内核待证）。大小为清单内唯一取件（vendor_dlkm 优先）之和。

### 2.1 msm_kgsl 闭包：55 个

- 直接依赖 22：`socinfo, llcc-qcom, qcom-dcvs, qcom-scm, cmd-db, msm_performance, qcom_aoss, metis, mist, msm_sysstats, mem_buf_dev, qcom_iommu_util, qcom_q6v5_pas, clk-qcom, perfmgr, secure_buffer, mdt_loader, minidump, qcom_va_minidump, miev, coresight, synx-driver`（与 modinfo `depends=` 逐字一致）。
- 传递全集 55：`clk-qcom, cmd-db, coresight, cpu_phys_log_map, crm-v2, dcvs_fp, debug-regulator, debug_symbol, gdsc-regulator, gh_arm_drv, gh_dbl, gh_msgq, gh_rm_drv, ipclite, llcc-qcom, mdt_loader, mem_buf_dev, metis, mi_schedule, miev, minidump, mist, msm_dma_iommu_mapping, msm_hw_fence, msm_kgsl, msm_performance, msm_sysstats, perfmgr, proxy-consumer, qcom-dcvs, qcom-pmu-lib, qcom-scm, qcom_aoss, qcom_dma_heaps, qcom_glink, qcom_glink_smem, qcom_iommu_util, qcom_ipc_logging, qcom_llcc_pmu, qcom_pil_info, qcom_q6v5, qcom_q6v5_pas, qcom_ramdump, qcom_rpmh, qcom_scmi_client, qcom_smd, qcom_sysmon, qcom_va_minidump, qmi_helpers, rproc_qcom_common, sched-walt, secure_buffer, smem, socinfo, synx-driver`。
- 结构判读（`理论兼容`）：闭包主体是平台基础设施（时钟/RPMh/SCM/LLCC/SMMU 工具/remoteproc 通道/内存堆/synx fence），无显示、无音频、无 WLAN——KGSL 可独立于 `msm_drm` 加载做离屏验证，与驱动矩阵「无 KMS 时仅可离屏渲染验证」一致。反向依赖为空：没有任何模块 depends `msm_kgsl`，它可最后加载、失败不拖垮他者。
- 本体：`msm_kgsl.ko` 3,214,264 B，SHA256 `1fefb901ea3dcdbf2adf76b0e9cd9fb1df88cabb0ecfc21eebe1fba0a112e7a3`，vermagic `6.6.57-android15-8-4k`（无 commit 后缀的 vendor 世代口径），`license=GPL v2`，`description=3D Graphics driver`，alias `of:N*T*Cqcom,kgsl-3d0`；参数含 `preempt_enable`、`gpu_sku_override`、`gpu_speed_bin_override`（后两者为调试/判别手段，正式镜像不得用 override 掩盖 speed-bin 识别问题）。
- 源码路径字符串为 `../vendor/qcom/opensource/graphics-kernel/` 下 `adreno_gen8*.c`/`kgsl*.c` 等——只证明构建来源目录名，**不证明该源码可公开取得或可重建**；「无 KGSL 内核源码、只能复用预编译 `.ko`」既有结论不变。

### 2.2 msm_drm 闭包：79 个（对照）

- 直接依赖 33，传递 79，约 12.60 MB；本体 `msm_drm.ko` 6,038,120 B，SHA256 `083e54819220b7f8b222b6278331eb0f6f063b3d49823eef694a063df1d5133b`，vendor_dlkm 与 vendor_boot 两份逐字节相同。
- 与 KGSL 闭包交集 49 个（平台基础设施共享）；KGSL 独有仅 6 个（`coresight, msm_kgsl, msm_performance, msm_sysstats, perfmgr, sched-walt`）；DRM 独有 30 个（含显示/面板/USB altmode/HDCP 等）。
- 反向依赖：`nt38771_touch` depends `msm_drm`——触摸加载被显示栈绑住，L1 排序须 DRM 先于触摸（与面板/触摸批的 DT 耦合互证）。

### 2.3 闭包外但必需的三件

| 模块 | 为何必需 | 闭包 | 实物 |
|---|---|---|---|
| `gpucc-tuna.ko` | DT `clock-controller@3d90000` compatible `qcom,tuna-gpucc`（两份基底 DTB 均为 tuna，非 sun）；KGSL 节点 clocks 经 phandle 引用它，但 modinfo depends 只有 `clk-qcom`，**不在 KGSL depends 闭包内** | 19 | 49,928 B，SHA256 `006bcd474b1d8a57627d2746ebc3d92ed34d0b48dbcd65c897f604cb43e25c09`，仅 vendor_boot |
| `governor_msm_adreno_tz.ko` | devfreq 调频 governor（`msm-adreno-tz`），depends `qcom-scm,mist` | 28 | 27,016 B，SHA256 `07d4a141e196ae3efadcfdb2e218988ff75a10c1c7d53f128fc905ecbb795f94`，两集同哈希 |
| `governor_gpubw_mon.ko` | GPU 带宽监测 governor，无 depends | 1 | 15,224 B，SHA256 `bb4ae4964e8ddc7dace64ee63a0d2243223ea728100cc540eeb64e3077a6c77e`，两集同哈希 |

- `gpucc-sun.ko`（49,928 B，`8eca11bc…ba7276fa`）与 `gpucc-kera.ko`（52,560 B，`1b907fee…dcb71fb34b`）同在 vendor_boot 加载表内，但 alias（`qcom,sun-gpucc`/`kera`）与 onyx DT 的 `qcom,tuna-gpucc` 不匹配，属公共超集——**不得因同名族就认定三者都装配**；Linux 侧只需 tuna，sun/kera 可不进镜像（省体积且减失败面）。
- 辅助件：`gpu_dump_skip_cdev.ko`（14,472 B，`ca6f9202…a1380`）、`dump_display.ko`（14,208 B，`3a6967d2…fff66`）为调试/转储类，非渲染必需，L1 首版可排除。

## 3. 加载顺序与集分布（modules.load 实测）

- vendor_dlkm `modules.load` 556 行（唯一 394，含重复块拼接）：`drm_dp_aux_bus` 第 88、`drm_display_helper` 第 89、`gpu_dump_skip_cdev` 第 192、`governor_msm_adreno_tz` 第 226、`governor_gpubw_mon` 第 227、`dump_display` 第 234、`msm_drm` 第 531、**`msm_kgsl` 第 556（末行）**。KGSL 在原厂顺序中最后加载，与其零反向依赖一致；Linux 侧 modprobe 依赖序可复现此形态，不必照抄行序。
- vendor_boot `modules.load` 142 行：`gpucc-tuna` 第 24、`gpucc-kera` 第 25、`gpucc-sun` 第 32——GPU 时钟在一阶段即加载（供 splash/显示早期时钟，`理论兼容`）；`msm_kgsl`/`msm_drm` 本体不在一阶段表（`msm_drm.ko` 文件在 vendor_boot 集内但不在其 load 表，属备件形态）。
- 集分布汇总：KGSL 本体仅 vendor_dlkm；gpucc 三件仅 vendor_boot；governor 两件、drm 辅助件两集同哈希。**镜像组装规则：图形栈 = vendor_dlkm 闭包 ∪ vendor_boot 的 gpucc-tuna**，缺一不可。

## 4. 固件清单（引用面 vs 实物面）

### 4.1 驱动引用面（字符串实证）

`msm_kgsl.ko` 内固件文件名字符串全集按世代分组（节选与判定相关者）：a5xx/a6xx 旧名（`a530_pfp.fw`、`a630_sqe.fw`、`a660_gmu.bin` 等）、gen7 名（`gen70900_sqe/zap`、`gen71100_gmu/sqe/zap` 等）、gen8 名只有三组：`gen80000_{aqe,gmu,sqe,zap}`、`gen80300_{gmu,sqe,zap}`、**`gen80600_gmu.bin`（唯一 gen80600 条目）**。

- 判定：onyx compatible 为 `qcom,adreno-gpu-gen8-6-0`，与 `gen80600` 编号对应（`理论兼容`，编号规则由 gen80000/80300 与各自 compatible 形态类推）；驱动为 onyx 实际请求的文件名推定为 `gen80600_gmu.bin`（GMU 微码）。无 gen80600 的 sqe/aqe/zap 文件名，推定 SQE/AQE 微码或内嵌、或由 GMU 固件包内含、或经 TZ 通道加载——三种可能均 `未知`，不得宣称「只需一个固件文件」为已证事实，只能说**文件系统引用面只有一个名字**。
- 加载机制字符串：`Couldn't load the firmware %s`、`adreno_get_firmware`、`GMU FW version 0x%x error (expected 0x%x)`——GMU 固件有版本校验，版本不匹配会明确报错；Linux 侧固件必须与本样本同版本取件，**禁止跨机型/跨版本借用 gen80600_gmu.bin**（与 ACDB 禁跨机型同纪律）。
- zap 面：DT `zap-shader` 子节点只有 `memory-region` 指向 `gpu_microcode_region@94e9a000`（reg 0x94e9a000+0x2000，no-map）；模块字符串 `Couldn't parse the mem-region from the zap-shader node`、`SCM zap resume call failed`。即 zap shader 不经文件系统、由安全世界预载保留区。**UEFI/DT 透传若改动或回收该保留区，GPU 安全模式切换将失败**——列入 DT 发布复核项（与 dtbo overlay 合并、splash 保留区同批核对）。

### 4.2 实物面（缺口登记）

| 固件 | 引用证据 | 实物状态 |
|---|---|---|
| `gen80600_gmu.bin` | `msm_kgsl.ko` 字符串（样本实测） | **未定位**：vendor_a/odm_a 未解包，路径/大小/SHA256 `未知` |
| zap shader | DT 保留区 + SCM 字符串 | 无文件形态；保留区内容运行时由 TZ 填，离线不可取、也不应取 |
| SQE/AQE 微码 | 无文件名字符串；有 `SQE/AQE VERSION DEBUG`、`GPMU_FIRMWARE` 等运行期字符串 | 形态 `未知`（内嵌/GMU 包内/TZ 三选一未判） |
| Adreno 用户态固件/驱动库（Android 侧） | 本批未查 | Linux 路线用 Mesa Turnip，不依赖 Android 用户态库；不列入清单 |

补清单方法（主机侧、只读、后续批次）：从已核验 tgz 选择性解 `super.img` → LP 切 `vendor_a`（及必要时 `odm_a`）→ EROFS 只读提取 `firmware/` 目录清单，只记文件名/大小/SHA256，不分发；同时核对是否存在 `gen80600_*` 其他成员与 `a825*` 命名文件。此与并行 W（vendor/odm 清单）天然同批，本文不重复解包以免并行冲突。

## 5. DT 与 config 侧实测

- KGSL 节点（两份基底 DTB 同构，差异仅 gpu-model 825/822 与 phandle 编号）：reg 七段（`kgsl_3d0_reg_memory` 0x3d00000+0x40000、rscc、cx_dbgc、cx_misc、qdss 三段），中断 `kgsl_3d0_irq`/`cx_host_irq`，clocks 三路（`gcc_gpu_memnoc_gfx`/`gpu_cc_ahb`/`apb_pclk`），`qcom,ubwc-mode=5`，`qcom,tzone-names` gpu-0..5，nvmem `speed_bin` 单元，interconnect `gpu_icc_path`，bus-table-ddr 12 档。**节点在基底 DTB 内**（非 dtbo 注入）——与面板/音频/充电节点全在 dtbo 不同，GPU 节点不依赖 overlay 合并；但其 clocks phandle 指向 gpucc、SMMU 节点 `kgsl-smmu@3da0000`（`qcom,qsmmu-v500`+`qcom,adreno-smmu`，power-domains/clocks 引用 gpucc）同在基底，整组自洽。
- 功耗档位（Tuna 份）：3 个 speed-bin 组（speed-bin 0x0/0xd8/0xf2），bin0/bin2 各 11 档、bin1 9 档；频率表 bin0/bin2：1150/1100/1050/937/873/763/688/644/510/362/264 MHz，bin1 上限 1025 MHz。initial-pwrlevel bin0/bin2 为第 10 档、bin1 第 8 档（低频起步）。本机 speed-bin 实际值由 nvmem 熔丝决定，离线 `未知`，须上机只读确认；频率/电压表不得照抄他机（829 等）数值，本表为 onyx 样本自有数据可直接引用。
- GKI config（样本 IKCONFIG）：`CONFIG_DRM=y`、`DRM_TTM=y`、`DRM_GEM_SHMEM_HELPER=y`、`DMA_SHARED_BUFFER=y`、`SYNC_FILE=y`；`# CONFIG_DRM_MSM is not set`，无 KGSL 相关 config（厂商模块形态）。即 GKI 侧 DRM 基础设施在、显示/GPU 驱动全靠 vendor 模块——与既有结论一致，fragment 无需为 GPU 增项（零新增 CRC 风险）。

## 6. 对 L1 的含义与未关闭项

已备齐（样本侧）：模块闭包全集与哈希、加载序、DT 节点与功耗表、chipid、固件引用名。L1 GPU 门（桌面 G2）仍缺：

1. `gen80600_gmu.bin` 实物清单（路径/大小/SHA256）——vendor/odm 解包批关闭；取件后只入本机镜像、不分发，再分发许可未确认前不得进公开仓库（与主线 P22 linux-firmware 项同纪律）。
2. SQE/AQE 微码形态判定——只能上机看 GMU 启动日志，或对照同世代公开 KGSL 源码形态推断（`理论兼容` 上限）。
3. zap 保留区在 UEFI 形态下的保全证明——DT 发布设计复核项：`gpu_microcode_region` 必须原样保留且 no-map 语义不被 RamManager 回收。
4. Mesa Turnip KGSL backend 对裸 id `0x44030000` 的匹配（可能仍需 yupei 一行补丁）、与 `msm_drm` GBM/10 bpc 配合——用户态构建与上机验证项，离线不可关闭。
5. 本机 speed-bin、GMU 固件版本校验通过与否、`/dev/kgsl-3d0` 出现与否——探针/L1 上机观测项；KGSL 加载失败只降级软件渲染、不阻塞 L0（既有失效传播结论不变）。

## 7. 来源

1. 本项目离线样本：`firmware/PROVENANCE.md`、`firmware/ko-manifest.tsv`、`firmware/lp-metadata.json`、`artifacts/kmi-2026-12-24/depends-edges.tsv`、`artifacts/kmi-2026-12-24/stock-ikconfig.txt`、vendor_boot 基底 DTB 两份（483,475 / 483,315 B，Tuna / Tuna 7）。
2. 本项目既有报告：`docs/hardware/DRIVER_FEASIBILITY_PHASE2.md` §2.1（GPU 双路径、Mesa 825 条目、yupei 实证）、`DRIVER_MATRIX.md` §3.1/§7（L0/L1 冻结、失效传播）、`docs/kernel/KMI_REAL_ANALYSIS_2026-12-24.md`（闭包计数与 CRC 口径）、`docs/hardware/DTBO_PANEL_TOUCH_2026-12-24.md`（基底 DTB 拼接形态）。
3. 方法：depends 传递闭包复算（55/79 与 KMI 批一致）、`.ko` 可打印字符串提取（modinfo/固件名）、FDT 结构解析（自写标准库解析器，沙箱只读运行）；未执行任何专有二进制，未转录固件/命令流字节。
