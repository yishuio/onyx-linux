# GPU kgsl 闭包复核（2026-12-25，主机侧只读）

UNVERIFIED，未组镜像、未碰设备。承
[GPU_PREP_2026-12-25.md](GPU_PREP_2026-12-25.md) §2 与
[GPU_OFFLINE_2026-12-24.md](GPU_OFFLINE_2026-12-24.md)，
本线重跑闭包、实查模块字符串与清单、核 protected 名单层
交集。GPU 硬件渲染 L0 OUT、L1 IN 冻结不变，M0 未定，
探针 NO-GO、UNVERIFIED 禁刷不变。

## 闭包复算一致

`scripts/l0-module-closure.py --only-roots --allow-out`
逐根重跑（depends 口径，925 清单 universe）：

| 根 | 件数 | 字节 |
|---|---|---|
| msm_kgsl | 55 | 9,557,896 |
| msm_drm | 79 | 12,595,296 |
| gpucc-tuna | 19 | 1,813,224 |
| governor_msm_adreno_tz | 28 | 2,302,016 |
| governor_gpubw_mon | 1 | 15,224 |
| **五根并集** | **88** | **17,459,584** |

与登记逐件一致（kgsl 55、drm 79、并集 85、加 DT/调频
三件全集 88），missing 空、problems 空。kgsl∩drm=49 件，
kgsl 独有仅 6 件（coresight/msm_kgsl/msm_performance/
msm_sysstats/perfmgr/sched_walt）——离屏验证的增量面
就是这 6 件加自身。反向依赖边表内 msm_kgsl 被依赖
命中 0，可最后加载口径复现。

## 来源不对称与 vermagic 两形态

- 并集来源拆分 vendor_boot 87 + vendor_dlkm 1，唯一
  dlkm 件就是 `msm_kgsl.ko`（3,214,264 B，
  `1fefb901…a112e7a3`，清单与本地样本 sha256 一致）；
  `gpucc-tuna.ko`（49,928 B）只在 vendor_boot，
  且清单内另有 gpucc-kera/gpucc-sun 同族变体——取件
  必须按 tuna 精确名，两集合并口径不变。
- vermagic 两形态：77 件带 git 后缀
  `6.6.57-android15-8-gec8b9cedb7ab-4k`，11 件无后缀
  `6.6.57-android15-8-4k`，且 11 件恰是图形核心面
  （msm_kgsl/msm_drm/synx_driver/msm_hw_fence/
  sync_fence/msm_mmrm/msm_ext_display/smmu_proxy_dlkm/
  hdcp_qseecom_dlkm/smcinvoke_dlkm/ipclite）。
  两形态同属 6.6.57 样本口径、与候选 6.6.77 的
  vermagic 差集处理沿既有 KMI 口径，本线不新增结论；
  只登记图形核心面整簇同形态，取件/比对勿按单形态
  过滤。

## 签名面与固件引用面

- protected 名单层：`protected-intersection-nz.json`
  降级模块名单（30 件）与并集 88 件交集 0，required
  导入者名单亦无并集件——GPU_PREP「图形面零拒载
  （继承全集结论，未逐件重跑）」收窄为名单层逐件
  核过；符号级交集仍继承全集结论，运行时拒载未验。
- `msm_kgsl.ko` 字符串实查：description=`3D Graphics
  driver`，OF alias 仅 `qcom,kgsl-3d0`，无
  MODULE_FIRMWARE 声明；gen80600 引用恰 1 处
  `gen80600_gmu.bin`，无 gen80600 sqe/aqe/zap 文件名
  ——与 GPU_PREP §3 一致，SQE/AQE 形态未知不变。
- 固件求交表内并集模块引用 84 token：SUPPLIED 12
  （含 gen80600_gmu.bin 88,964 B，vendor 本体在表）、
  TEMPLATE-INST 3、MISSING 69，其中绝大多数是
  msm_kgsl 他代 GPU 表 OTHER-GEN-RESIDUE 与
  qcom_q6v5_pas 的 EXPECTED-INDEPENDENT-IMAGE，
  非 onyx 供给缺口；msm_drm 侧 fastboot.bin/
  maincode.bin DISPLAY-UNRESOLVED 两件沿显示口径，
  不归 GPU 闭包。

## 阻塞与残余

不变：M0 A/B 待拍板（材料齐）、aarch64 builder 缺位、
运行时全未验（KGSL probe/GMU 加载/zap 保留区保全/
Turnip 枚举，须 L0 后 L1 阶梯 G1→G2→G3）、SQE/AQE
形态与 speed-bin 未知。闭包为符号口径非 DT 供应商
闭包（gpucc/调频三件靠手工并入即为明证）；供给为
清单存在性非可用性。探针 NO-GO、UNVERIFIED 禁刷
不变；文档待下批批量记账入包。
