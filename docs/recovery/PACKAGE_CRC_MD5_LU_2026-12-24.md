# 官方包内 CRC/MD5 清单核查（LU，2026-12-24）

- 并行线 LU，主机侧只读。未碰设备、未用 adb/fastboot、未刷写、
  **未运行包内任何脚本**（生成/线刷脚本仅作纯文本读取语义）、
  未改共享看板。专有二进制未分发；本文只登记文件名/大小/哈希。
- 对象：同版本官方国行 Fastboot 包
  `onyx_images_OS3.0.303.0.WOLCNXM_20260414.0000.00_16.0_cn_ee24015b18.tgz`
  （10,781,814,919 B；包级 MD5/SHA256 与六步核验链见
  `firmware/PROVENANCE.md`，本线未重算整包哈希）。
- 定位：[RECOVERY_DRILL_2026-12-24.md](RECOVERY_DRILL_2026-12-24.md)
  缺口 G-D5 的「包内 CRC/MD5 清单未核」一半；hashtree 一半已由
  [HASHTREE_EXEC_RESULT_2026-12-24.md](HASHTREE_EXEC_RESULT_2026-12-24.md)
  （EC）以 8/8 `PASS_STATIC_ONLY` 关闭。FEC 仍另线（LJ），不在本文。

## 1. 结论先行

1. **crclist 42/42 PASS**：`images/crclist.txt`（827 B，SHA256
   `a333d347…34ec`）全部条目与包内对应文件整文件 CRC32
   （`binascii.crc32`，标准 CRC-32）逐项相等。
2. **sparsecrclist 5/5 PASS**：`images/sparsecrclist.txt`（287 B，
   SHA256 `0456609b…ca7`）五分区（super 14 段、userdata 3 段、
   rescue/metadata/vm-bootsys 各 1 段）按生成器语义复算的
   分段 CRC 全部相等（§3）。
3. **包内没有 MD5 清单**：109 成员中无 `md5sum.xml`；只有生成器
   `flash_gen_md5_list.py`（SHA256 `9d944fde…0719`，其逻辑为对
   `images/*` 逐文件 MD5 写包根 `md5sum.xml`）。因此 MD5 一半
   以「清单不存在」定版：**不存在可核对的包内 MD5 清单，
   不得宣称 MD5 已验**。本线对全部 107 文件自算 MD5/SHA256/CRC32
   作自有记录（`firmware/scratch-lu/members.json`，SHA256
   `e0222976…a532`，专有目录不入研究包），仅供后续对照，
   不是包内清单的验证。
4. G-D5 口径建议（回填留集成线 append-only）：hashtree 8/8（EC）
   + CRC 清单 42/42 与 sparse 5/5（LU）+ MD5 清单不存在（LU），
   G-D5 可记关闭；FEC 未验、信任根/U1/ARB 未证等上限不变。

## 2. 方法

- 单遍流式读 tgz（`scripts/check-package-crc-md5.py`，374 行，
  SHA256 `200d68ac…f309`，合成自测 9/9 PASS 含负例）：
  109 成员/107 文件/解压后合计 12,815,288,197 B，逐文件
  大小+CRC32+MD5+SHA256；小文本成员（清单/XML/脚本）捕获读语义；
  sparse 四件（userdata/rescue/metadata/vm-bootsys）暂存复算后删除，
  super 用 EC 暂存件（SHA256 `ccd0040d…7c39` 与本线成员表
  super.img SHA256 一致，证明同件）。
- 分区名→文件名映射取自生成器 `flash_gen_crc_list.py`
  （SHA256 `e5b7758d…fce5`）的 `unsparse_file_list`/`sparse_file_list`
  字典转录，并与 `rawprogram0..5.xml` 的 label/filename 对交叉核对：
  42 个 unsparse 映射与 rawprogram 零冲突（如 `hyp`→
  `hypvmperformance.mbn` 而非 `hypvm.mbn`、`keymaster`→`keymint.mbn`、
  `bluetooth`→`BTFM.bin`、`modem`→`NON-HLOS.bin`、`dsp`→`dspso.bin`）。
  生成器字典中 `uefisecapp` 键重复出现（`uefi_sec.elf` 后被
  `uefi_sec.mbn` 覆盖，Python 字典语义），故 43 键去重为 42 条，
  与清单条数闭合。`rescue` 不在 rawprogram label 中，映射仅据生成器。
- 生成器为 Python 2 代码（`xrange`/`has_key`），本线以 py3 等价
  复刻其语义（含整数除法），未执行原脚本。
- 清单用途（线刷脚本纯文本）：`flash_all*.sh/.bat` 先
  `getvar crc`，为 `crc: 1` 时先把两份清单以伪分区名
  `crclist`/`sparsecrclist` 刷入，再刷各分区。设备侧如何校验
  （推断为 ABL 侧逐分区 CRC 对照）**未实证**，本线不宣称。

## 3. sparse 分段 CRC 语义与结果

生成器 `gen_sparse_crc` 语义（复刻依据）：对 sparse 展开数据算
CRC32——raw chunk 原样、fill chunk 按填充值展开、don't-care chunk
不贡献字节；按 `MAX_DOWNLOAD_SIZE=768 MiB` 的 sparse 文件大小
记账（`split_sparse_chunk`，含 7/8 阈值与 chunk 内切分）把展开
流切成 parts，每 part 一个 CRC。故 sparse CRC 不是整文件 CRC
（super 整文件 CRC32 `0x25419f37` 与 14 段值均不同，属预期）。

| 分区 | 文件 | 大小 B | 段数 复算/清单 | 清单分段 CRC（复算全等） | 文件 MD5（自算） | 判定 |
|---|---|---|---|---|---|---|
| metadata | metadata.img | 2236644 | 1/1 | 0x9e891971 | d06a7d6d5e0f4e81217ae9a5475927ff | PASS |
| rescue | rescue.img | 41036 | 1/1 | 0x6e6bfcd6 | 3994dc1b72a11fc35693dc18df4d7ec0 | PASS |
| super | super.img | 10196658420 | 14/14 | 0xe798393f, 0xd55247c7, 0xa95b8b27, 0xb6082498, 0xee389d07, 0x045eb758, 0x627fa14f, 0x837df21b, 0xe16c4417, 0xad78d94f, 0xac96c657, 0xa1157b10, 0xc69b6547, 0xdd551aaa | 48b39ad91aa49bde6403e92fcf340b93 | PASS |
| userdata | userdata.img | 1838109416 | 3/3 | 0xbe39f6a4, 0xca1a9fe0, 0x81c4971b | a8c7b366fb939d7350c8f28829e84796 | PASS |
| vm-bootsys | vm-bootsys.img | 18637056 | 1/1 | 0x704bb465 | 75128f669d021478b47feecc6b9f2cbc | PASS |

sparse 覆盖文件合计 12,055,682,572 B；展开量 super
11,811,160,064 B、userdata 48,318,382,080 B 等与 sparse 头一致。

## 4. crclist 逐项结果（42/42 PASS）

覆盖文件合计 685,825,920 B。MD5 列为本线自算（包内无 MD5 清单）。

| 分区 | 文件 | 大小 B | CRC32（清单=复算） | MD5（自算） | 判定 |
|---|---|---|---|---|---|
| abl | abl.elf | 335672 | 0x24793c95 | 284241e3f1813fa7c9ca6349bc3687bd | PASS |
| aop | aop.mbn | 335660 | 0xc5c5aa1a | 4ee8c8058d108a570298aa093739ccc1 | PASS |
| aop_config | aop_devcfg.mbn | 22236 | 0x5d305fb6 | 4612f96bb23979e6efd1d646bb8ff9ec | PASS |
| bluetooth | BTFM.bin | 1667072 | 0x60bb9220 | 8e8e63db2cdf05d8cc848d3a552e7420 | PASS |
| boot | boot.img | 100663296 | 0xccfb1f31 | f44cbf9f28e7e56f64094a2ec48b7fa0 | PASS |
| countrycode | countrycode.img | 1048576 | 0xb852dcbc | b13f3ca0144468e11dfc11049366d186 | PASS |
| cpucp | cpucp.elf | 237576 | 0x4e53d037 | e9cd4fac1a94dea3a97acbe77486d85c | PASS |
| cpucp_dtb | cpucp_dtbs.elf | 13940 | 0x87a410d9 | 8730f3ff673d60e1d93dfa3a491789ce | PASS |
| devcfg | devcfg.mbn | 55004 | 0xa804887f | 9076271bd990f9b20818e0c10308292b | PASS |
| dsp | dspso.bin | 67108864 | 0xef3a8e10 | 774fc20a066c4f40e35fe1ce358678af | PASS |
| dtbo | dtbo.img | 18874368 | 0x72abb887 | b76c0d7165e5cbec62d6af6019d6a234 | PASS |
| featenabler | featenabler.mbn | 105440 | 0x26c0b243 | 7129a633785c9e237fe3d27a5cbafe5c | PASS |
| hyp | hypvmperformance.mbn | 1601144 | 0x50eb04e6 | f498e41fd4ab5ff0fa275fee1d35594a | PASS |
| idmanager | idmanager.mbn | 65624 | 0x5d2a6295 | 169938bc8c71be678df528dbb36c0b7e | PASS |
| imagefv | imagefv.elf | 6299448 | 0xb7c4753b | a078f63edbb601810fc9411e7099292f | PASS |
| init_boot | init_boot.img | 8388608 | 0xb94f6b58 | bbccd2d350ce42ffb8204bdb6d47088c | PASS |
| keymaster | keymint.mbn | 454744 | 0x46a560b2 | dfb7d0d3adcb561a05b746223c5631c2 | PASS |
| logfs | logfs_ufs_8mb.bin | 16384 | 0x62f52b13 | c040a889d66a4f120f502f89b551f42b | PASS |
| misc | misc.img | 8192 | 0xd8f49994 | 0829f71740aab1ab98b33eae21dee122 | PASS |
| modem | NON-HLOS.bin | 127922176 | 0x407042af | 7d01f51baa98a429b4cc084dd66322c4 | PASS |
| modemfirmware | MODEM-FW.bin | 133451776 | 0x6653290c | ce62ed53f1c3cac55b752782f1f2086d | PASS |
| multiimgoem | multi_image.mbn | 32768 | 0x011ffca6 | bb7df04e1b0a2570657527a7e108ae23 | PASS |
| multiimgqti | multi_image_qti.mbn | 12088 | 0x2de2accd | 422e4cb7a893c257b9fccf49818714b2 | PASS |
| pvmfw | pvmfw.img | 1048576 | 0xc6a7926e | 9693571c58be5f8e161f4fb765a098bd | PASS |
| qupfw | qupv3fw.elf | 64720 | 0x668a1c2a | c38c49be19608465c597c1623cbb9789 | PASS |
| recovery | recovery.img | 104857600 | 0x39361bc3 | dce2ba1ded06de371c2e885c20f92473 | PASS |
| shrm | shrm.elf | 151460 | 0xf6f380a2 | cd81b61b9c3bc5303722e1abb4de8b02 | PASS |
| soccp_dcd | dcd.mbn | 13988 | 0xa7329669 | 6f43654c8ad86f045e3f6d7a7664b05e | PASS |
| soccp_debug | sdi.mbn | 146940 | 0xb3d3a2cd | 17b1cdccb7434a66cd32693b350c8891 | PASS |
| spuservice | spu_service.mbn | 90200 | 0x90f2584f | bf04b345549ea6d829763a763bcf08f3 | PASS |
| storsec | storsec.mbn | 32856 | 0xd3480e0d | 3d03f459f986b28b91dc964f1f31079d | PASS |
| toolsfv | tools.fv | 393216 | 0xf77a8d34 | 37fcea28340987b61ce954ab148c956e | PASS |
| tz | tz.mbn | 4220972 | 0xec95912f | 05ee394d1c9ddbcf751c9e7a4864395a | PASS |
| uefi | uefi.elf | 2803316 | 0x2d09dcce | 56135cc7a3ebcc621c13ca1c263d2231 | PASS |
| uefisecapp | uefi_sec.mbn | 200792 | 0xa2ce5642 | d7227a1b68a2529d505e9c6bc497177f | PASS |
| vbmeta | vbmeta.img | 12288 | 0xb7b0b7df | fe40a446214788c3b379a5f4946fa2bb | PASS |
| vbmeta_system | vbmeta_system.img | 4096 | 0x9076a697 | f4f4ed3c9c8a99f2336150ada6a94585 | PASS |
| vendor_boot | vendor_boot.img | 100663296 | 0xa3d1f979 | da4e887447ef5b8f67d17b786d69e7d4 | PASS |
| xbl | xbl_s.melf | 1167700 | 0x0d92e192 | 9ecc75656fe19ff00b17f782a641b8b1 | PASS |
| xbl_config | xbl_config.elf | 281116 | 0x80efd563 | e1de582b5a4ac980e0edec0e81e05ab5 | PASS |
| xbl_ramdump | XblRamdump.elf | 886596 | 0x7750269e | 334190810e06bd288d40ac054c37551b | PASS |
| xbl_sc_test_mode | xbl_sc_test_mode.bin | 65536 | 0x8d4bcb9c | 452479a4df533ed48a90a1168b954819 | PASS |

## 5. 覆盖边界（清单未覆盖项）

`images/` 下 98 文件中清单覆盖 47 件（42 unsparse + 5 sparse），
未覆盖 51 件（合计 73,727,293 B），包括：`persist.img`
（33,554,432 B）、`vm-persist.img`（35,238,060 B）、`hypvm.mbn`、
`apdp.mbn`、`frp_erase.mbn`、`xbl_s_devprg_ns.melf`、`dummy.img`、
全部 `gpt_*.bin`（24 件）、`zeros_*.bin`、rawprogram/patch XML、
两份清单自身及 txt/html。未覆盖 ≠ 异常，只说明 CRC 清单是
线刷校验子集而非全包清单；persist 类本机校准红线不变
（官方包内同名件禁止套用，见恢复演练 S7）。

## 6. 上限与未关闭

- CRC32 只是差错检测：清单与镜像同包、无清单签名，清单全等
  只证明**包内部自洽**（与 EC hashtree 同级），不证明来源真实性；
  真实性仍靠六步核验链（官方域名+整包哈希）。
- 不证明本机逐字节等同（U1）、设备 ARB、信任根、ABL 实际
  CRC 校验行为、FEC 有效性；不构成「可刷」结论。
- MD5：清单不存在已定版；若后续需要 MD5 对照，只能用本线自算表
  或重新走来源核验，不得把自算 MD5 冒充包内清单。
- 回填留集成线：RECOVERY_DRILL G-D5、VBMETA_CHAIN §6 第 2 项、
  RECOVERY_STATUS/EVIDENCE_INDEX append-only，及研究包/索引登记
  （R-072 漂移同步）。探针 NO-GO、UNVERIFIED 禁止刷写不变。
- 本线暂存清理：`firmware/scratch-lu/keep/` 四件 sparse 暂存与
  `text/` 文本捕获在本文落盘后删除；保留 `members.json` 与
  `analyze-result.json`（SHA256 `4eacd6f7…ec6d`）哈希元数据。
