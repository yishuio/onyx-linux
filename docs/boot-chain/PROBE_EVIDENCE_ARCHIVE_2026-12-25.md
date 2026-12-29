# 探针证据归档合成演练（2026-12-25）

主机侧合成演练，未碰设备、未调用 adb/fastboot、无网络。脚本
`scripts/probe-evidence-archive-synth.py` 自测 **23/23 PASS**。
与既有 `scripts/probe-evidence-pack.py`（真实证据包打包/校验）分工：
本脚本在探针日之前演练目录结构、manifest 与判读字段一致性；
真实归档仍走 evidence-pack。合成通过只证明归档机制可用，
不证明 UEFI 已执行，不升级任何探针判读。

## 1. 当日目录结构

```
probe-evidence/<YYYY-MM-DD>/stage1-fd/
  00-authorization/   授权原文记录
  01-preflight/       P-05M/06/07/08 预检清单
  02-host-log/        主机日志原件（不编辑）
  03-usb-timeline/    USB 枚举时间线原始记录
  04-screen-media/    屏幕照片/视频原件
  05-probe-log/       探针日志（基线/时间线/复核/判读）
  06-verdict/         verdict.json 判读记录
  MANIFEST.json       文件清单（path/size/sha256）
  SHA256SUMS.txt      同清单的 sha256sum 格式
```

第二段沿用同一结构，stage 目录换 `stage2-uki`，不混放。

## 2. Manifest 哈希

- 生成：遍历当日目录全部文件（manifest 自身两件除外），逐件记
  相对路径、字节数、SHA256，写 `MANIFEST.json` + `SHA256SUMS.txt`。
- 复验：文件集合三方对齐（目录实物 / MANIFEST / SHA256SUMS），
  逐件复算大小与哈希；篡改、缺件、多件（未登记文件）任一出现
  即报问题清单，不静默通过。
- 自测覆盖：完整包通过、篡改检出、恢复后通过、缺件检出、
  多件检出、清理后通过。

## 3. 判读字段（与第一段执行包 §4 同口径）

`verdict.json` 字段：`signal_level`（strong/medium/weak/none）、
`verdict`（PASS/FAIL/INCONCLUSIVE/HARD_STOP）、观测布尔项
（`screen_bds_text`、`usb_timeline`、`returned_ok`、
`baseline_recheck_ok`、`error_receipt`、`instant_return`、
`unregistered_boot_item`、`hard_stop`）、`retention`。

一致性规则（自测逐项覆盖）：

- 强信号（屏幕 DEBUG/BDS 文案 + 自行返回 + 基线复核）才可记
  strong/PASS；缺基线复核的强信号不得记 PASS。
- 中信号（USB 时间线 + 自行返回 + 基线复核）记 medium，
  无 Error 时不得记 FAIL；中信号只许申请第二段评审。
- 弱信号（仅 `Booting OKAY`/纯色屏/时长）必须记
  INCONCLUSIVE，不得记 PASS 或 FAIL，不得声称 strong/medium，
  不进第二段。
- Error 回执/秒回必须记 FAIL 不重试；未登记启动项/硬停
  必须记 HARD_STOP。

## 4. 弱/失败证据不删

- `signal_level` 为 weak/none，或 `verdict` 为
  FAIL/INCONCLUSIVE/HARD_STOP 时，`retention` 必须为 `keep`，
  写成其他值判读记录校验不通过。
- 删除门 fail-closed：对弱/失败证据的删除请求一律拒绝；
  合成演练对任何证据都不执行删除。
- 理由：弱信号与失败记录是判读 INCONCLUSIVE/FAIL 的依据本身，
  删掉即无法复核「为什么没进第二段」；当日归档算哈希后
  原样保留，标注件另放不替代原件（与 evidence-pack 口径一致）。

## 5. 残余

- 未接回归（run-static-checks 计数不变），待下批记账时决定是否接入。
- 真实探针日证据的脱敏扫描与敏感件拒绝仍由
  `probe-evidence-pack.py` 负责，本脚本不替代。
- 三门不变：探针第一段已授权待主机执行、第二段未授权
  （绑 UKI v4 哈希 + `panic=` 秒数）。NO-GO，产物 UNVERIFIED 禁刷。
