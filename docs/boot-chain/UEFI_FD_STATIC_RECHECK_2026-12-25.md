# UEFI FD 静态复核复跑（2026-12-25）

主机侧只读复跑，未碰设备、未调用 fastboot/adb。证据等级：静态/文件级，不构成运行时验证。

## 产物（复算与登记一致）

- FD：`artifacts/onyx-fd-sec-hob-UNVERIFIED/SILICIUM_UEFI-sec-hob-UNVERIFIED.fd`，3,145,728 B（0x300000），SHA256 `c3c51e90…e3f`。
- img：`artifacts/onyx-fd-sec-hob-UNVERIFIED/Mu-onyx-sec-hob-UNVERIFIED.img`，3,645,440 B，SHA256 `64ae5dd9…31178`，与探针第一段授权绑定一致。
- 既有验收记录 `acceptance-sec-hob.json`（2,078 B，`c67a6fc2…184`）未改动。

## 复跑结果

`scripts/accept-onyx-image.py --fd <FD> --require-dtb <img>` rc=0，verdict `ACCEPT_STATIC_ONLY`，14/14 PASS，与既有记录逐项一致：

- boot magic `ANDROID!`、header v4、header_size 1584、kernel_size 3,629,364 在文件内、ramdisk_size 5（通道 onyx 未验）。
- payload 非 gzip（head `81030010`）、ARM64 magic `ARMd` @56、`text_offset=0x0`。
- `image_size=0x300070` = shim 0x70 + FD 0x300000，kernel_len 0x376134 覆盖。
- appended DTB magic @3145840；FD 大小精确 0x300000、FD SHA256 与登记一致。

## 附加结构核查（本线新增）

- FD 内 FV 签名 `_FVH` 恰 1 处 @0x28，FV 基址 0x0、`FvLength=0x300000` 与 FD 全长一致。
- img 内嵌 FD 起于 0x1070（boot 头 0x1000 + shim 0x70），与独立 FD 文件逐字节相等。
- DTB magic `d00dfeed` 在 img 内恰 1 处，无多余追加物。

## 边界

- 只证打包形态与登记口径自洽；ABL 接受度、SEC/HOB、GOP、返回 HyperOS 全部运行时未验。
- 探针第一段已授权待主机现场执行（载荷哈希未变，授权绑定仍有效）；第二段未授权绑 UKI v4。NO-GO，UNVERIFIED 禁刷不变。
- 文档待下批批量记账入包。
