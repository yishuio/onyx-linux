# HKUB 容器格式核实（2026-12-26）

> 主机侧源码核查，未上机未刷机，产物 UNVERIFIED 禁刷。
> 目标不是复现 HakiOS；HKUB 仅作 U-Boot 首启主线的镜像投递容器复用。

## 结论

本地 `scripts/hkub-pack.py` 的全部格式假设与 hakios load 源码一致，
无需改布局；仅更新工具注释为已核实并加布局金向量自测，合成自测
**38/38 PASS**（原 35/35）。

## 核查对象（隔离克隆，只读未执行其代码）

- `backups/uboot-mainline-2026-12-26/src/hakios-uefi`
  @ `93e98ee8f8b9ca42f43dbbfd91b10566ba8d328c`
  - `u-boot/files/cmd/hakios.c` SHA256
    `2d3d24dafc3a076f49a92fc8b0f6c48880c369613e81454ad365bd032c0fdd5a`
    （与隔离构建树 `build/u-boot-src/cmd/hakios.c` 同哈希）
  - `u-boot/pack.py` SHA256
    `645b4d028966c6860ff8fc86fb9dd377f45275a1881bb3782db560ebd16c9754`
- 本地工具 `scripts/hkub-pack.py` SHA256（改后）
  `4da18e958d0187b3e46f0f11898dcdb4f9606fa226405f2def74d8b8bdf2e0ca`

## 逐字段对照【源码依据】

| 项 | hakios.c / pack.py | hkub-pack.py | 一致 |
|---|---|---|---|
| 字节序 | 注释明示 little-endian；结构体原生 u32（aarch64 LE），无 le32/be32 转换 | `<` 小端 | ✅ |
| magic | `HKUB_MAGIC 0x42554B48`，内存字节 `48 4B 55 42` = "HKUB" | `b"HKUB"`，金向量断言 LE u32 == 0x42554B48 | ✅ |
| version | `HKUB_VERSION 1`，`!=1` 整容器拒绝 | `VERSION=1` | ✅ |
| count | u32，`>16` 拒绝 | u32，4 条，verify 要求 1..16 | ✅ |
| header | `struct hkub_header` 4×u32 = 16 B：magic/version/count/header_size | `<4sIII` = 16 B | ✅ |
| header_size | `16 + 32*count`（pack.py）；解析端要求 `>= 16+32*count` 且 `<= size` | 写 `16+32*4=144`；verify 要求恰等（更严） | ✅ |
| entry | `struct hkub_entry` 32 B：`char name[16]` + u32 offset/size/crc32/reserved | `<16sIIII` = 32 B，字段序同 | ✅ |
| name | 16 B 定宽，解析端 memcpy 后强制 NUL 结尾再 strcmp；pack.py 要求名字 <16 字符、NUL 填充 | 名字 NUL 填充至 16 B（kernel/initrd/dtb/env 均 <16） | ✅ |
| offset | u32，自容器起始计；越界整容器拒绝 | u32，自容器起始计 | ✅ |
| size | u32 | u32 | ✅ |
| crc32 | u32，`crc32(0, data, size)` 只覆盖条目数据，不符整容器拒绝（-EIO） | `zlib.crc32(data)` 同算法（IEEE），只覆盖数据 | ✅ |
| reserved | u32，pack.py 写 0，解析端不检查 | 写 0，verify 要求 0（更严） | ✅ |
| 条目体对齐 | pack.py 首体与每体 4 KiB 对齐；解析端不查对齐 | 4 KiB 对齐，verify 查对齐（更严） | ✅ |
| 未知条目 | CRC 通过后打印 skipped 跳过（loader/payload/env 之外） | kernel/initrd/dtb 即走此路，env 被 `env import -t` 导入 | ✅ |

## 语义注意点

- 条目按表序处理：本地顺序 kernel/initrd/dtb/env，env 最后导入，
  与 booti board env 消费 `onyx_*_addr` 的时序相容【推断，未上机】。
- CRC 是完整性检查不是签名：容器可被任何人重打包，首启信任根仍是
  ABL/fastboot 通道本身，不因 HKUB 增加或减少。
- 解析端不查对齐/reserved/count>0，本地 verify 更严只会误拒自家
  产物、不会放过坏容器；保持现状不放宽。
- ABL ramdisk/fastboot 大小上限仍未知，只能真机实测（未做）。

## 工具改动与自测

- `scripts/hkub-pack.py`：注释由"假设待确认"更新为已核实并引源码
  commit/文件；自测加 3 条金向量（magic LE u32、header 16 B 字节、
  entry 32 B 字段偏移 name@0/offset@16/size@20/crc32@24/reserved@28）。
- 实跑 `python3 scripts/hkub-pack.py --selftest` → **38/38 PASS**，
  rc=0。合成数据，非真机验证。

## 边界

三门/NO-GO/UNVERIFIED 禁刷不变；未上机、未执行第三方代码
（pack.py 只读对照，未运行）。
