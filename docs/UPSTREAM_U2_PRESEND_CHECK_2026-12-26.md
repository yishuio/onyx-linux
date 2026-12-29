# 上游 U2 发送前复核（2026-12-26）

> **未发送任何东西。** 发送须用户逐项批准：发送账号、目标仓库
> `Project-Silicium/Mu-Silicium`、定稿文本版本、是否公开国行型号。
> 探针 NO-GO、产物 UNVERIFIED 禁刷不变。不回填看板、不重打包。

## 复核结果（2026-12-26 公开核查）

- 上游 main HEAD `afbb34fc538b63ded6b767e644f800c55313e854`
  （2026-12-24，本地树 `96d84de` 已落后，草稿须更新基线表述）。
- `Resources/Configs/onyx.toml` 现值仍 `kernel_compression = "gzip"`、
  `append_dtb = true`、`header_version = 4`、FD `0xA7100000/0x300000`，
  与草稿一致，未被他人改动，草稿不作废。
- `Resources/Configs` 仍 92 份 toml（API 计数），与草稿普查口径一致；
  78 gzip / 13 none 分布未逐份重跑，发送时可保留并标注本地普查日期。
- `Status.md`：onyx **State: Inactive**，Contributors Robotix，
  配图为 POCO F7——与草稿「Inactive + POCO F7 同代号」表述一致。
- 草稿过期/修正点：①本地 HEAD 表述更新为上游 `afbb34f`；
  ②「92 份中 91 份含字段」与正文「78+13」自洽，保留；
  ③其余无错误表述，host-side/static only 限定完整。

## 定稿文本（可直接发送版，待批准）

Title: [onyx] kernel_compression = "gzip" in onyx.toml — intended, or template default?

Hi, thanks for the existing onyx port (currently Inactive in Status.md).

Host-side only so far: I have not booted anything on a real device,
and locally built images are marked UNVERIFIED. Device in question:
Redmi Turbo 4 Pro, China model 25053RT47C, codename onyx, SM8735
(noting onyx is also used for POCO F7; happy to split reports by
region if preferred). Checked against main @ afbb34f (2026-12-24).

While packaging a local RELEASE build, our static acceptance checks
rejected the default onyx image. One failing criterion was kernel
payload compression: Resources/Configs/onyx.toml currently sets
kernel_compression = "gzip" with append_dtb = true.

A third-party onyx fork records the ABL constraint for this device
as an uncompressed kernel payload, and switching the single line to
kernel_compression = "none" makes our static packaging checks pass
(14/14, static only — this does not prove the image boots).

For context, across the 92 device configs in-tree, 78 use "gzip"
and 13 use "none" (mostly Samsung devices, plus vili), and
build_uefi.py applies the setting per-device with no ABL capability
negotiation. So my guess is onyx inherited the majority default
when the port was created, but I cannot verify ABL behaviour
without a device probe.

Questions:
1. Is "gzip" for onyx a deliberate, device-tested choice, or a
   template default never checked against this ABL?
2. If uncompressed is correct, would you prefer a one-line PR to
   onyx.toml, or should this wait for a RAM-only device probe log?
3. Are there other Xiaomi/Qualcomm devices whose ABL rejects a
   gzip kernel payload?
4. Would a CI/static check on boot image header + compression
   fields per device be welcome, and in what form?

I can attach the exact one-line diff and static-check output.
No proprietary firmware or device-identifying data involved. Thanks!

## 发送渠道

GitHub Issue：`Project-Silicium/Mu-Silicium` 仓库 Issues 页新建，
标题如上，正文粘贴定稿。不附镜像/固件/设备标识。

## 已发送登记（2026-12-26）

- 用户 2026-12-26 批准发送，并亲自提交 Issue：
  https://github.com/Project-Silicium/Mu-Silicium/issues/2236
- Muse 经 GitHub App 代发曾返回 403（App 未授权该仓库），
  最终由用户用预填链接以本人账号提交；定稿文本即上文版本。
- 后续：盯上游回复；若维护者确认改 `none` 或要求 PR，
  再逐项批准 PR 发送。探针 NO-GO、UNVERIFIED 禁刷不变。
