# 启动链整分区哈希 vs 官方包镜像比对（2026-12-24，线 CK 增量）

> 主机侧只读：流式读取官方 Fastboot 包 tgz 中 6 个镜像并计算哈希，未解包落盘、
> 未运行包内脚本、未接触设备。本机侧输入为用户采集包
> `evidence/boot_chain_hashes.txt` 的整分区 SHA256（见
> [DEVICE_COLLECTION_2026-12-24.md](DEVICE_COLLECTION_2026-12-24.md) §7）。

## 方法

官方包 `onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz`
中选择性流式哈希 `images/{boot,init_boot,vendor_boot,dtbo,vbmeta,recovery}.img`；
文件小于分区者另算「文件 + 零填充至分区大小」哈希，与本机整分区哈希比对。
分区大小取采集包实测（boot/vendor_boot 96 MiB、init_boot 8 MiB、dtbo 24 MiB、
vbmeta 128 KiB、recovery 100 MiB）。

## 结果（5/6 已算，boot 未及）

| 分区 | 官方文件大小 | 官方文件 SHA256（前16） | 零填充后 SHA256（前16） | 本机整分区 SHA256（前16） | 判定 |
|---|---:|---|---|---|---|
| vendor_boot_a | 100,663,296 | `4a050d92d149551b` | 同左（等大） | `3e8ab871cf44ebd8` | 不等 |
| init_boot_a | 8,388,608 | `e5d7dd7fd77a6482` | 同左（等大） | `c25e82da568ed137` | 不等 |
| dtbo_a | 18,874,368 | `d46764e47e28fc0a` | `ebf5ca7d97f510d0` | `f95ac0153f91bcc6` | 不等 |
| recovery_a | 104,857,600 | `dc3c8b79e8e04097` | 同左（等大） | `09f9aa5d47e15735` | 不等 |
| vbmeta_a | 12,288 | `84dd444843a3275d` | `df85ad90df9c2bb7` | `1ba85e869faca139` | 不等 |
| boot_a | — | 未算（流式扫描在到达 boot.img 前终止，避免与并行线争 IO） | — | `b1bfa462afb8da2ca` | 未比 |

dtbo/vbmeta 官方文件哈希与既有登记一致（`d46764e4…`、`84dd4448…`），
证明取件无误。

## 判读（不得过度推论）

1. **整分区哈希不等 ≠ 本机分区被改动**。官方镜像文件在 `image_size` 之后是
   内嵌 vbmeta 结构 + 零填充至分区大小（见 VBMETA_CHAIN 文档 §3）；而 OTA
   写入通常只写有效镜像区，分区尾部可能保留旧字节。整分区哈希对尾部字节
   敏感，故本比对**不能**判定有效内容是否与官方一致，U1 逐字节等同仍未证。
2. init_boot 不等与 KSU 修补预期相容，但同样不能单独证明修补位置/范围；
   vbmeta 不等与 AVB flags 修补相容，亦不构成证明。
3. 要真正关闭 U1，需采集侧提供**分区前 `image_size` 字节的哈希**（或 AVB
   hash 描述符口径的 salted hash），或整镜像备份后主机侧逐段比对；两者均
   需新的只读采集授权，本线未执行。
4. 本结果不改变探针 NO-GO 与 ★备份未满足状态；哈希仍不能替代整镜像备份。
