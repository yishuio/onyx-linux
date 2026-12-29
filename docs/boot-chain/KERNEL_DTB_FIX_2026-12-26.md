# 最小内核 CPU_IDLE 对齐 + dtb-gen 三例补测（2026-12-26）

> 主机侧，未上机未刷机，产物 UNVERIFIED 禁刷，三门/NO-GO 不变。
> 起因：伊蕾娜 fragment 复核指出 `CPU_IDLE=y` 与设计建议（首启
> 单核、关 idle 变量）不一致；DTB 工具审计建议补 reserved 重叠、
> dtc 编译、确定性哈希三例。

## 1. 最小内核关 CPU_IDLE 重构建

- fragment `artifacts/min-kernel-UNVERIFIED/onyx-min.fragment`
  SHA256 `9b9f5663…3671`：`CONFIG_CPU_IDLE=y` 改为
  `# CONFIG_CPU_IDLE is not set`（附对齐注释）。
- 配置推导实跑：tinyconfig + merge_config(fragment) +
  olddefconfig（ACK 6.6.77 `4a507830…`，aarch64 gcc 13.3，
  主机工具 flex/bison/bc/m4 本地 deb 解包）。与旧 config diff
  仅 CPU_IDLE 块：`CPU_IDLE`、`CPU_IDLE_GOV_LADDER`、
  `CPU_PM`、`ARCH_HIBERNATION_POSSIBLE` 四个 =y 消失，
  518→**514 个 =y、0 个 =m**；PSCI/GICv3/simpledrm 仍 =y，
  NET/USB/BLOCK/MODULES/EFI/PCI/SOUND 仍 not set。
- 重构建 `make ARCH=arm64 CROSS_COMPILE=aarch64-linux-gnu- -j2
  Image` rc=0（4m39s，autoconf 变更全量重编）。

| 件 | 大小 | SHA256 |
|---|---|---|
| `Image-UNVERIFIED`（新） | 3,360,776 B | `2629eb45bd6dd85a2f0900c4e25a093d160b6eba87c34a6d925348af2685a7fa` |
| `Image-cpuidle-prev-UNVERIFIED`（旧，留档） | 3,364,872 B | `e92d90f8…b40a` |
| `min.config`（新） | 55,712 B | `b19510ac…a92b55` |

静态验收：ARM64 Image magic `ARM\x64`、`text_offset=0`、
`image_size=3,670,016 B`（3.50 MiB，与旧版相同）、flags `0xa`；
simpledrm/arch_timer 符号在，cpuidle 仅剩段界符号
`__cpuidle_text_start/end`，无 cpuidle 驱动/治理器符号。
新 Image 比旧小 4,096 B。只证明可编译与静态格式，不证明
onyx 可启动；QEMU 冒烟变体（PL011 三项 diff）未随本次重跑，
init 逻辑结论不受 CPU_IDLE 影响，但严格说新 Image 未冒烟。

## 2. dtb-gen 补三例（并抓到一个真 bug）

`scripts/dtb-gen.py` SHA256 `59ff3801…581b`：

- **reserved 重叠/越界校验**（validate 新增，工具强制）：
  reserved 段两两重叠、零大小、任一段不被 memory 段完整包含
  均拒绝生成并报段名；framebuffer 校验由地址落 cont-splash
  加强为整段（addr+stride×height）落入。合成 memory 第一段
  随之改到覆盖 cont-splash（合成值，非真机数据）。
- **dtc 编译例**：selftest 在 `DTC` 环境变量或 PATH 有 dtc 时
  编译合成 DTS 并验 DTB magic `0xd00dfeed` 与 totalsize=文件
  大小；无 dtc 时打印 SKIP 不误报。本机 dtc 来源：Ubuntu noble
  `device-tree-compiler 1.7.0-2build1` + `libfdt1` deb 本地解包
  （deb SHA256 `b2c1e8c8…d2ed7` / `274d20df…eb96a`），未装系统。
  首跑即抓到真 bug：GIC reg 多段被写成多个 `<...>` 组，dtc
  语法错误——已改为单组 cells，并补 `gic:` label 与 timer
  `interrupt-parent = <&gic>`。修复后 dtc 编译零警告，合成
  DTB 1,718 B，反编译 compatible/reg 核对一致，`verify` OK。
- **确定性哈希例**：同采集表两次生成 SHA256 逐字一致。

自测：带 dtc **15/15 PASS**；无 dtc 14/14 PASS + 1 SKIP。

## 未关闭

- 真实采集表仍待 live tree 填值（GIC/memory/MPIDR/reserved）；
  dtc 编译只证明合成 DTS 语法与结构成立，不证明真机值正确。
- 硬缺口仍 live tree 节点值 + ABL 落点，门禁 no-go 不变。
- 新最小 Image 未重跑 QEMU 冒烟（变体需同步关 CPU_IDLE 重建，
  属可选复测，不阻塞组装口径）。
