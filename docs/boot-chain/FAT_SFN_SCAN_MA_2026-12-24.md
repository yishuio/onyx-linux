# 原始 FAT SFN 硬规则扫描器（2026-12-24，并行 MA）

> 主机侧独立脚本：未碰设备、未改共享看板/历史文档、
> 未挂载任何卷。本文实现
> [FAT_NAME_MATCHING_LC_2026-12-24.md](FAT_NAME_MATCHING_LC_2026-12-24.md)
> §3.3 建议的原始 FAT 镜像 SFN 硬规则，关闭
> `scan-probe-media.py` 的 LFN 视角盲区：EnhancedFatDxe
> `FatSearchODir` 的 SFN 通道只比 11 字节 SFN、不核 LFN，
> 手工构造卷可在无害 LFN 下藏规范 SFN
> （`SIPOLICY.P7B`/`BOOTMGFW.EFI`/`BOOT`/`EFI`）而被
> SiPolicy 回调打开/删除。探针 NO-GO 不变。

## 1. 产出

- [scan-fat-sfn.py](../../scripts/scan-fat-sfn.py)
  （788 行，SHA256 `d24f3aac…ebd1ad`；纯标准库，只读）
- 用法：`scan-fat-sfn.py IMAGE [--offset BYTES] [--json]`；
  `IMAGE` 为原始 FAT 卷镜像（如 ESP 分区转储），`--offset`
  定位大镜像内的卷。退出码：0 `PASS_SFN_SCAN_ONLY`、
  2 `FAIL`、3 `INCOMPLETE`。

## 2. 解析面

- FAT12/16/32 BPB 几何校验（扇区大小、簇大小、保留区、
  FAT 数、总扇区与镜像长度、0x55AA、FAT32/FAT16 根目录
  形态）；exFAT 显式 `INCOMPLETE`（SFN 规则不适用、
  匹配语义未评估），不折成 PASS。
- 根目录（FAT12/16 固定区 / FAT32 簇链）与子目录簇链
  递归；簇链环、越界、free cluster、截断、目录簇重访
  全部 fail-closed `INCOMPLETE`。
- 每目录项记录 LFN（序号/checksum 校验，损坏按 FatDxe
  语义回退 SFN 派生名并 WARN）、SFN 11 字节、属性、
  首簇、大小；0xE5 删除项与 Volume-ID 项按 FatDxe
  跳过语义只 WARN 不 FAIL；0x05 首字节按 0xE5 还原。

## 3. 硬规则

| 规则 | 判定 |
|---|---|
| SFN-1 | 触发组合可达：root/`EFI`/`Microsoft`/`Boot` 逐组件 LFN-or-SFN（`Microsoft` 9 字符仅 LFN）下同时有 `bootmgfw.efi` 与 `SiPolicy.p7b`（各 LFN-or-SFN） |
| SFN-2 | `EFI/Microsoft` 目录存在（probe-media M-X2），或其 `Boot` 下有规范叶文件（LFN 或 SFN） |
| SFN-3 | 隐藏规范 SFN：`BOOTMGFW.EFI`/`SIPOLICY.P7B` SFN 字节在任意位置且 LFN 非规范名；`EFI`/`BOOT` SFN 字节在根/近根且 LFN 不符（路径外不可达，纵深防御 fail-closed） |
| SFN-4 | 同目录重复规范条目（FatDxe 命中哪份取决于加载顺序，LC §4） |
| WARN | `~N` 别名（`MICROS~1`/`BOOTMG~1.EFI`/`SIPOLI~1.P7B`，LC 实证 EnhancedFatDxe 不触发，防其它 SFS 提供方）、尾随点/空格近名、删除/Volume-ID 规范残留、LFN 损坏回退 |

大小写按 LC 语义 ASCII 折叠；`bootmgfw.efi` 为目录、
`SiPolicy.p7b` 只读属性均不豁免（LC：目录满足 T3、
只读仅拦删除不拦存在判定，介质纪律下仍 FAIL）。

## 4. 合成自测实跑

`--self-test` 内置 FAT16/FAT32 合成镜像构造器
（顺序簇分配、LFN checksum 正确/故意损坏两形态），
**20/20 PASS**（约 4 s）：

- PASS 向：干净 ESP（FAT16/FAT32）、`MICROS~1`-only
  路径不触发、删除/Volume-ID 规范残留仅 WARN。
- FAIL 向：标准 Windows 组合、隐藏 SFN 叶
  （SFN-1+SFN-3）、SFN-only 叶、大小写变体、
  bootmgfw 目录+只读 policy、LFN checksum 损坏回退
  SFN 仍命中、路径外隐藏 SFN、根目录 LFN `stuff` +
  SFN `EFI`、重复规范条目（SFN-4）、FAT32 隐藏组合；
  `~N` 叶单独验证无 SFN-1（目录本身仍 SFN-2）。
- INCOMPLETE 向：零镜像、截断、exFAT、子目录簇链环。

CLI 端到端另实跑：干净合成镜像 exit 0
`PASS_SFN_SCAN_ONLY`；隐藏组合镜像 exit 2，逐条列
SFN-2/SFN-1/SFN-3 与 `~N` WARN，`--json` 输出同判据。

## 5. 边界

- 只覆盖 EnhancedFatDxe FAT 语义（LC §4）；闭源厂商
  SFS 提供方、运行时 collation 竞争、真机行为未知。
- PASS 是 `PASS_SFN_SCAN_ONLY`：不替代
  `scan-probe-media.py` 的 M-X 规则、P-05M 现场登记
  与探针授权；内部 UFS FAT 卷内容仍不在主机清单
  可核范围（LN/LC 残余不变）。
- 脚本未接入静态回归/索引，留集成线定版（建议
  `--self-test` 作无输入回归项；真实镜像扫描为
  探针日主机日志证据）。
- 探针 NO-GO、UNVERIFIED 禁刷、CA A/B 与 pstore
  待拍板不变。
