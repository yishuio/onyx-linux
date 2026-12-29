# hashtree 真实六分区执行结果（2026-12-24，并行 EC）

主机侧执行，未碰设备，未挂载/解包文件系统，未运行包内脚本。
承接 [HASHTREE_EXEC_PREP_2026-12-24.md](HASHTREE_EXEC_PREP_2026-12-24.md)
（DZ）四步顺序，禁止的三个降级开关
`--no-hash-super` / `--allow-no-regression` / `--no-expect-table`
均未使用。判定：**`PASS_STATIC_ONLY`，exit 0**；
hashtree 样本内部 **8/8**（含回归向量两分区），
G-D5 的 hashtree 部分可关闭（回填见 §4）。

## 1. 输入与解包

- E-1 实核：官方 tgz
  `firmware/onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz`
  10,781,814,919 B 与 DZ §1 一致；`vbmeta.img` SHA256
  `84dd444843a3275dbbb9c63a0f1860816758b0cf9896f902d823c8af09b0fc33`、
  `vbmeta_system.img` SHA256
  `5a12fb95c8a7f19c2fa868af3486e41fe31963ac36392c7336896423e33b8701`，
  与 BK/DZ 登记逐字一致；检查器
  `scripts/check-hashtree-super.py` SHA256
  `2156facaef485b5e7d7f78b05f5c208ac6e0c484fa10148954dfe933cff97cad`。
- 选择性解包单成员
  `onyx_images_OS3.0.303.0.WOLCNXM_16.0/images/super.img`
  到 `firmware/scratch-hashtree/super.img`（专有 scratch，
  不进研究包），耗时 22m6s（并行负载下）；
  大小 **10,196,658,420 B** 与 DZ 预期逐字一致。
  脚本登记 sparse SHA256
  `ccd0040d2beb907f07bb07a4c6dbe535a73cfe481a1962b84b604f432a9f7c39`，
  sparse raw_size 11,811,160,064 B、185 chunks、块 4096 B。
  sparse 按 DZ §4 保留，未删除（清理待共用方时点齐备）。

## 2. 冒烟与全量

冒烟（`--partition mi_ext`，5m40s，exit 0）：
回归 vendor_dlkm/system_dlkm 均 PASS，mi_ext PASS，
`PASS_STATIC_ONLY_SUBSET`；检查点
`firmware/scratch-hashtree/checkpoint-smoke.json`
（12,163 B，SHA256
`de872c79d028d937748525306b3ef3a0b4d1ba6fe97dc5e0533ed077f9bd649b`）。

全量六分区（去掉 `--partition`，13m49s，exit 0）：

```
regression vendor_dlkm: PASS
regression system_dlkm: PASS
mi_ext: PASS root_match=True errors=[]
system_ext: PASS root_match=True errors=[]
system: PASS root_match=True errors=[]
odm: PASS root_match=True errors=[]
vendor: PASS root_match=True errors=[]
product: PASS root_match=True errors=[]
verdict: PASS_STATIC_ONLY (FEC unverified, signatures unverified by this script)
```

检查点 `firmware/scratch-hashtree/checkpoint-full.json`
（30,051 B，SHA256
`fa2d0e8cbda4c177477a3a30407a6b92c3921711a0088c16ad46e94c625467f8`）：
顶层 `verdict=PASS_STATIC_ONLY`、`g_d5_hashtree=8/8 (sample-internal only)`、
`errors=[]`、`warnings=[]`、`fec_verified=false`、
`signature_verified=false`（本脚本不验签名，签名链证据见 BK）。

## 3. 逐分区三齐备

每分区均 root 全值相等 + 存储树逐字节相等 + footer/内嵌
描述符副本一致（`descriptor_copy_match=true`）：

| 分区 | LP 大小 B | image_size B | tree B | FEC B（仅登记） | root SHA256 |
|---|---:|---:|---:|---:|---|
| vendor_dlkm（回归） | 47,276,032 | 46,309,376 | 368,640 | 376,832 | `cd7136e9c570bfd0d5c1c462a076ee9f130a0d4a96618f58f5cf0986b3d00c5e` |
| system_dlkm（回归） | 15,212,544 | 14,843,904 | 122,880 | 122,880 | `47ac464205e67a362a0aad98f4b3574eba0f5426ac3777f32762b6326c38e370` |
| mi_ext | 50,728,960 | 49,922,048 | 397,312 | 401,408 | `e3d9be97d253211dd90f441f7fffb013d874788dd33c9238d6e119e3e184b7b6` |
| system_ext | 705,228,800 | 691,937,280 | 5,455,872 | 5,513,216 | `86d366db32c2f98d72e004ffe094d97fcd1b4e86b6333b203f78b06fcb073b0a` |
| system | 911,765,504 | 894,607,360 | 7,053,312 | 7,135,232 | `ea03ca934001ee03a851b8d4a3c84f4c815459ecdbe088e7d45c7e5fb07c5131` |
| odm | 1,620,733,952 | 1,590,304,768 | 12,529,664 | 12,673,024 | `7bd403a90ae9225eefc24456a0c63a8b57475d9dee7054f8c2d00a17609ef767` |
| vendor | 1,760,661,504 | 1,727,602,688 | 13,611,008 | 13,770,752 | `c64ea341f2b51d34f81c23df173917f4ff336edee5c55ec4c74048bf2fcf5b04` |
| product | 5,117,489,152 | 5,021,589,504 | 39,542,784 | 40,009,728 | `d7a25e9574aa3054f9b300544488310d56cbc83d6b382100b0f8f6010f417e98` |

尾部（tail）大小与哈希逐分区登记于 checkpoint-full.json；
product 尾部 16,347,136 B（16.3 MiB）只登记起止/哈希，
形态判读另开线（DZ §5）。

## 4. 判定与回填口径

- 按 DZ §5 关闭条件（六分区三齐备 + 回归通过 + exit 0
  `PASS_STATIC_ONLY`），hashtree 记 **8/8**、G-D5 hashtree
  部分关闭。G-D5 另一半（包内 CRC/MD5 清单）不在本线范围，
  仍未关闭。
- 回填（append-only）留集成线：VBMETA_CHAIN §6 第 1 项、
  RECOVERY_DRILL G-D5、CI `hashtree-super:real-six-partitions`
  SKIP 口径、证据索引登记 checkpoint-full.json 与 sparse
  哈希，并同步登记漂移（R-072）。回归本身仍只接
  `--self-test`，不自动跑多 GB 复算。
- 成功上限不变：只证明同版本官方样本内部自洽；不证明
  签名钥等于本机信任根、不证明本机逐字节等同（U1）、
  不证明设备 ARB、不证明 FEC 有效（`fec_verified=false`，
  FEC 区只登记哈希）、不构成「可刷」结论。
  探针 NO-GO、UNVERIFIED 禁止刷写不变。
