# 上游 U2 细化：onyx.toml kernel_compression Issue 草稿（2026-12-25）

> 状态：**DRAFT ONLY，未发送、未联系上游、未碰设备。** 主机侧细化，
> 承接 [UPSTREAM_PREP_2026-12-25.md](UPSTREAM_PREP_2026-12-25.md) §1 U2 与
> [UPSTREAM_DRAFT_2026-12-24.md](UPSTREAM_DRAFT_2026-12-24.md) 草案 B 中
> 与压缩相关的一问，将其拆为独立一事一帖。发送须用户逐项批准
> （账号、目标仓库、文本版本、公开范围）；探针 NO-GO、产物
> UNVERIFIED 禁刷不变。

## 1. 本线新核证据（主机侧，2026-12-25 实查本地树）

本地 Mu-Silicium 树 `research/Mu-Silicium`，HEAD `96d84de`
（浅克隆单提交，blame/历史不可用，发送前须复核上游当日 HEAD）。

| 事实 | 证据等级 | 出处 |
|---|---|---|
| `Resources/Configs/onyx.toml` 现值 `kernel_compression = "gzip"`、`append_dtb = true`、`header_version = 4`、FD base `0xA7100000`/size `0x300000` | 源码实查 | 本线 `cat` |
| 全仓 92 份机型 toml 中 91 份含该字段：78 份 `"gzip"`、13 份 `"none"` | 源码实查（普查） | 本线 `grep` 计数 |
| `"none"` 机型：a10/a30/a7/beyond1lte/c1s/dreamlte/e1s/gta3xllte/gtaxllte/r8s/starlte/x1s（Samsung 系）+ vili | 源码实查 | 本线 `grep -l` |
| `build_uefi.py:271-298`：字段缺失即报错；`gzip` 时压缩 shim+FD 组合文件，`none` 时原样；无机型白名单/ABL 能力协商 | 源码实查 | 本线读码 |
| 本地补丁 `patches/0003-onyx-toml-kernel-compression-none.patch`（27 行，SHA256 `b01563cb…2935`，真实 `git diff` 导出）单行 `gzip → none` | 本地静态 | 本线复算哈希与登记一致 |
| gzip 打包在本地静态验收被 REJECT（`kernel_not_gzip`/`arm64_magic`/`text_offset` FAIL）；改 `none` 后 FD 静态验收 14/14 `ACCEPT_STATIC_ONLY` | 本地静态 | 补丁头注 + UPSTREAM_DRAFT §2.1 |
| 「ABL 期望未压缩 kernel payload」源自第三方 UniXNU-onyx 约束线索 | 第三方线索，未真机证实 | 补丁头注 |
| onyx ABL 运行时是否接受 gzip payload | **未知**（探针未执行） | — |

推断（须在帖中标明为推断）：78:13 的分布说明 `gzip` 是多数机型
惯例而非 onyx 专属决定；onyx 的 `gzip` 可能为建 port 时的模板
默认值，未经 ABL 语义核对。此推断不能替代维护者确认。

## 2. Issue 草稿（英文，待用户批准后按当日上游复核再发）

```markdown
Title: [onyx] kernel_compression = "gzip" in onyx.toml — intended, or template default?

Hi, thanks for the existing onyx port.

Host-side only so far: I have not booted anything on a real device,
and locally built images are marked UNVERIFIED. Device in question:
Redmi Turbo 4 Pro, China model 25053RT47C, codename onyx, SM8735
(noting onyx is also used for POCO F7; happy to split reports by
region if preferred).

While packaging a local RELEASE build, our static acceptance checks
rejected the default onyx image. One of the failing criteria was
kernel payload compression: Resources/Configs/onyx.toml currently
sets

    [boot_image_kernel]
    kernel_compression = "gzip"
    append_dtb         = true

A third-party onyx fork records the ABL constraint for this device
as an uncompressed kernel payload, and switching the single line to

    kernel_compression = "none"

makes our static packaging checks pass (14/14, static only — this
does not prove the image boots).

For context, across the 92 device configs in-tree, 78 use "gzip"
and 13 use "none" (mostly Samsung devices, plus vili), and
build_uefi.py applies the setting per-device with no ABL capability
negotiation. So my guess is onyx inherited the majority default
when the port was created, but I cannot verify ABL behaviour
without a device probe.

Questions:
1. Is "gzip" for onyx a deliberate, device-tested choice, or a
   template default that was never checked against this ABL?
2. If uncompressed is correct for onyx, would you prefer a one-line
   PR to onyx.toml, or should this wait for a RAM-only device probe
   log first?
3. Are there other Xiaomi/Qualcomm devices whose ABL rejects a
   gzip kernel payload, i.e. should the regression scope be wider
   than onyx?
4. Would a CI/static check on boot image header + compression
   fields per device be welcome, and in what form?

I can attach the exact one-line diff and static-check output.
No proprietary firmware or device-identifying data involved.

Thanks!
```

## 3. 若维护者同意：PR 形态（预备，未提交）

- 单文件单行：`Resources/Configs/onyx.toml` `gzip → none`，
  即本地补丁 0003 去掉本地头注后的 diff 本体。
- PR 说明须含：影响机型仅 onyx；构建命令与静态验收结果；
  **如实写未真机测试**，不冒充 Tested-by；引用 Issue 结论。
- 不附 FD/img、固件、vendor 二进制；不与 BootShim（U3）、
  SEC/DXE（U4）混在同一 PR。
- 提交基线、CONTRIBUTING、许可证/DCO 以发送当日仓库为准复核。

## 4. 发送前检查（全部未勾）

- [ ] 用户逐项批准：发送账号、目标仓库（Mu-Silicium）、
      本文本版本、是否公开国行型号 `25053RT47C`
- [ ] 复核上游当日 HEAD、onyx 状态表（Inactive/Linux Boot ❌）、
      onyx.toml 现值是否已被他人改动（若已改，本草稿作废）
- [ ] 与草案 A（Inactive 阻塞清单）的发送顺序定版：
      建议 U2 先行（一事一帖、最小），或 A 先行后 U2 引用之
- [ ] 不声称真机启动；保留 host-side/static only 限定
- [ ] 不附 UNVERIFIED 镜像/专有物料/设备标识；日志脱敏

## 5. 本线结论

U2 是五条上游线中最小、最独立的一条：证据链（普查分布 +
构建脚本语义 + 本地静态验收 + 第三方约束线索）已齐，唯一未知
是 ABL 运行时行为，草稿已如实标注并把「等探针还是先改配置」
交回维护者决定。本文件未改共享看板，待下批批量记账。
