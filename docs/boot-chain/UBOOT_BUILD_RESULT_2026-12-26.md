# HakiOS U-Boot 隔离构建结果（2026-12-26）

> 用户 2026-12-26 明确批准隔离构建。主机侧，未上机未刷机，
> 产物 UNVERIFIED 禁刷，探针 NO-GO、三门不变。

## 来源与工具链

- hakios-uefi @ `93e98ee8f8b9ca42f43dbbfd91b10566ba8d328c`
- hakios-onyx-16.5 @ `706cc69177dd76b4e8ca2ef833cf26101b913f7b`
- 上游 U-Boot v2026.07 @ `ece349ade2973e220f524ce59e59711cc919263f`
  （source.denx.de 浅克隆，与 hakios BASE_COMMIT pin 一致）
- 交叉工具链：系统 aarch64-linux-gnu-gcc 13.3.0
  (Ubuntu 13.3.0-6ubuntu2~24.04.2)
- host 工具本地解包（apt download + dpkg-deb -x，未装系统）：
  bison 3.8.2 `9d75084d…a353`、flex 2.6.4 `c5604f55…1ff`、
  m4 1.4.19 `30ea7158…95c`、dtc 1.7.0 `b2c1e8c8…ed7`；
  xxd 用 python shim（-i 格式）替代。

## 构建

隔离目录 `backups/uboot-mainline-2026-12-26/build/`：
上游源码 + hakios.patch + hakios-uefi files + onyx board files，
`hakios_onyx_defconfig`，`make -j2` 成功（rc=0）。
配置确认 `CONFIG_CMD_BOOTI=y`、`CONFIG_CMD_HAKIOS=y`。

## 静态验收

| 件 | 大小 | SHA256 |
|---|---|---|
| u-boot.bin | 1,403,840 B | `d37934eec4f21063f8dde8221082881c9e730f90ac5a79a67b858003045b3d52` |
| u-boot.dtb | 8,544 B | `525236f04e205c6df173d03499ace7f8ee98d5dfda946980e283c65ce394dda4` |

- ELF 64-bit ARM aarch64，静态链接。
- 符号：`do_booti`、`do_hakios`/`do_hakios_boot`/`do_hakios_load`、
  `board_init` 均在。
- DTB magic 0xd00dfeed，model "Xiaomi Redmi Turbo 4 Pro (onyx)"，
  compatible qcom,tuna-mtp/qcom,tuna，framebuffer@fc800000
  1280x2772 与本地面板口径一致。

## 未关闭

- bootcmd 仍写死 hakios boot，改 booti 序列须改 board env（设计见
  UBOOT_MAINLINE_PREP），本轮未改。
- x0 运行时 FDT 转交未实现；自带 Linux DTB 路线待定。
- 真机证据：用户确认复现，公开自述级；自有真机步须单独授权。
