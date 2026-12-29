# 研究包攒批清单更新（2026-12-27 晚，V40 后）

> 主机侧清单，零真机。研究包基线仍 1329 条目
> 待重打包、基准未切换；本清单只登记攒批范围，
> 不打包、不分享、不切换。切换须冻结→四核对→
> 旧锚保留（伊蕾娜口径）。镜像/DTB 本体/照片
> 不入包；文档、manifest、补丁、合成记录入包。

## 自上次攒批以来新增（待入包）

### 版本文档 docs/boot-chain/
- V28_2026-12-27.md ～ V39_2026-12-27.md（12 件）
- V39_CBCR_EVIDENCE_2026-12-27.md（已被双实证
  supersede，入包时标注 superseded 不删原件）
- V40_2026-12-27.md（本次新增，CBCR 写使能）
- 本清单 RESEARCH_PACK_BATCH_2026-12-27.md

### 蜂巢合成 reports/agent-fleet-20261227/
- TASK.md、agy-helium.md、kiro.md、copilot.md、
  gemini-lite.md、gemini-web.md（unknown endpoint
  event 0 一题五答，额度暂停记录在合成口径内）
- cbcr/SYNTHESIS.md、cbcr/agy-helium.md、
  cbcr/codex-astra.md、cbcr/kiro.md（CBCR 偏移
  双实证；Kiro 无联网授权不作实证，标注保留）
- opencode-glm.md / pi-deepseek.md / dsh-deepseek.md
  若为空/超时记录，入包时标注无交卷不作结论

### 产物侧（只入文本件，不入镜像本体）
- artifacts/v28～v40-*-UNVERIFIED/manifest.json
- artifacts/v37～v40/patches/*.patch 与
  patches/gcc-sm8735.c（V40 版含写使能）
- artifacts/v40/build-v40.py、init-v40.sh
- 不入：boot-*.img、Image、*.dtb、ramdisk、
  initramfs、build/ 对象、bigtext 二进制

## 关键结论增量（入包摘要须带）
- V36 大字恢复：驱动全绑、GDSC already-on、
  VB=1 SS=1、NOREP2=1、STATE DEFAULT、未知设备
- SPMI live 原文：arb 五段 cnfg/core/chnls/
  obsrvr/intr、repeater param seq 四组逐字
- V38 repeater+tuning、V39 CBCR 只读、
  V40 CBCR 写使能三版均未上机 UNVERIFIED
- CBCR 双实证：live gcc qcom,tuna-gcc
  0x100000/0x1f4200 + MiCode gcc-tuna.c
  onyx-v-oss（sha256 053a0883…）五偏移
  core39018 iface39090 bus39094 utmi3902c
  sleep39028，enable_mask 全 BIT(0)
- 更正链：无花屏；V35 无刷屏无大字页；
  V31 照片亦无刷屏（禁止再称花屏）

## 重打包前核对（未执行）
1. 冻结清单后逐件 sha256，与伊蕾娜在盘草案
   对账（1329 条目与在盘件数不可直接相加）
2. 重复哈希组复查（上次 803 件重复组 0）
3. superseded 件标注不删（V39_CBCR_EVIDENCE 等）
4. 旧锚保留，切换后回报件数/总字节/哈希
