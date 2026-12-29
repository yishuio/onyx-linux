# FatDxe 文件名匹配语义审计（2026-12-24，并行 LC）

> 主机侧源码审计：未碰设备、未改共享看板/历史文档/构建输入、
> 未运行任何 EFI 二进制。本文关闭
> [PROBE_MEDIA_NEGATIVE_KP_2026-12-24.md](PROBE_MEDIA_NEGATIVE_KP_2026-12-24.md)
> §5 与 [SIPOLICY_CALLBACK_2026-12-24.md](SIPOLICY_CALLBACK_2026-12-24.md)
> （CA）§6 的「EDK2 FatDxe 别名匹配语义未知」项：逐项核
> SFN、尾随点/空格、大小写、全角、长名在 SiPolicy 删除回调
> 固定路径打开下的实际匹配结果。结论要点：**大小写不敏感
> 实证；SFN-only 的 `BOOTMGFW.EFI`/`SIPOLICY.P7B` 会匹配；
> `SIPOLI~1.P7B`/`MICROS~1` 这类 ~N 别名本身不匹配；
> 尾随点/空格、全角、改名 LFN 均不匹配——但任一目录项只要
> 其 SFN 字节恰为规范 SFN，无论 LFN 是什么都会被打开**
> （SFN 别名面，扫描器看不见）。探针 NO-GO 不变，CA 选项 B
> 仍是长期形态，KP 的 fail-closed 折叠不因本文放宽。

## 0. 输入与方法

- 回调侧：构建树
  `research/Mu-Silicium-build/Silicon/Silicium/SiliciumPkg/Library/SecureBootHandlerLib/`
  `SecureBootHandler.c`（SHA256 `0ce82453…a91d`）+
  `SecureBootHandler.h`（`36642a92…76e72`）。路径为编译期
  常量：`\EFI\Microsoft\Boot\bootmgfw.efi` 与
  `\EFI\Microsoft\Boot\SiPolicy.p7b`（.h:7-8），
  `ProcessFileSystem`（.c:189）对每个 SFS 卷根做两次
  `Open`，无枚举、无通配、无名字变换。**因此匹配语义完全
  由 SFS 提供方决定，回调侧没有可绕过的比较逻辑。**
- FAT 侧：同树 `Mu_Basecore/FatPkg/EnhancedFatDxe/`
  （DSC `SiliciumPkg.dsc.inc:450`、onyx `DXE.inc:43` 选入
  `Fat.inf`）：`DirectoryManage.c`（`c643ac42…9d9`）、
  `FileName.c`（`cc438fad…205c`）、`Hash.c`
  （`84ccecd9…a8898`）、`Open.c`（`122dd845…7ef5`）、
  `Delete.c`（`21d056be…6042`）、`UnicodeCollation.c`
  （`e927241b…7780d9`）。
- Collation 侧：`MdeModulePkg/Universal/Disk/UnicodeCollation/EnglishDxe/UnicodeCollationEng.c`
  （`8e4a4650…519e3`）是 DSC/APRIORI/DXE 三处唯一登记的
  UnicodeCollation 驱动（`SiliciumPkg.dsc.inc:439`、
  `APRIORI.inc:47`、`DXE.inc:44`）；
  `PcdUnicodeCollation2Support` 默认 TRUE
  （`MdeModulePkg.dec:948`），EnglishDxe 据此安装
  Collation2（`UnicodeCollationEng.c:90` 入口），FatDxe
  `InitializeUnicodeCollationSupport` 只定位 Collation2。
- 证据等级：下文「实证」= 本树源码逐行依据；「未知」=
  闭源 SFS 提供方（厂商 UFSDxe 等若自带 SFS）、运行时
  协议竞争、真机行为。零上机验证。

## 1. 匹配管线（源码依据）

回调的固定路径进入 FatDxe 后逐组件解析
（`FatLocateOFile`，DirectoryManage.c:1268）：

1. 首字符 `\` → 卷根（根锚定，嵌套 `a\EFI\…` 永不命中）；
   `FatGetNextNameComponent`（FileName.c:410）只以 `\`
   （`PATH_NAME_SEPARATOR`，Fat.h:111）切分并吞连续分隔符；
   组件 `.` 跳过、`..` 上溯（根上溯返回
   `EFI_INVALID_PARAMETER`）。`/` 不是分隔符且是非法字符。
2. 每组件过 `FatFileNameIsValid`（FileName.c:444）：裁
   **查询名**的前导空格与尾随空格/点，拒 `<0x20` 与
   `" * / : < > ? \ |`。注意裁剪作用于查询侧——回调查询
   名是规范常量，此裁剪对磁盘侧变体**不产生**任何等价性
   （见 §2 尾随点/空格）。
3. 每组件在父目录 `FatSearchODir`（DirectoryManage.c:512）
   双通道查找，任一命中即返回该目录项：
   - **LFN 通道**：`FatStriCmp(查询名, DirEnt->FileString)==0`。
     `FileString` 由 `FatLoadLongNameEntry`
     （DirectoryManage.c:232）从 LFN 条目原样拼 UCS-2
     （校验 ordinal/checksum/MustBeZero，失败回退 SFN
     派生名）；哈希表（Hash.c:72）与线性扫描同判据。
   - **SFN 通道**：仅当查询名是合法 8.3
     （`FatCheckIs8Dot3Name`，FileName.c:25）时启用，
     把查询名转大写 SFN 字节（`EngStrToFat`，
     UnicodeCollationEng.c:398，跳 `.`/空格、非 FAT
     合法字置 `_`）后与目录项 `Entry.FileName` 11 字节
     `CompareMem` 全等（Hash.c:103 及线性扫描同判据）。
     **此通道不核对 LFN。**
4. `FatStriCmp` = EnglishDxe `EngStriColl`
   （UnicodeCollationEng.c:151）：逐字 `TO_UPPER` 后比较；
   `TO_UPPER`（.h）仅映射 `<=0xFF`，映射表只含
   `a-z` 与 Latin-1 `0xe0-0xf6`/`0xf8-0xfe` 的大小写对，
   其余码点恒等。无 Unicode 规范化、无全角折叠、无
   组合字符处理。

四组件的 8.3 合法性决定 SFN 通道开关：`EFI`、`Boot`、
`bootmgfw.efi`（8+3）、`SiPolicy.p7b`（8+3）合法；
**`Microsoft`（9 字符）不合法**——该组件只能靠 LFN 通道。

## 2. 变体逐项判定

判定对象：磁盘上已有目录项、回调以规范路径打开时是否
命中（T3/T4 是否成立）。「命中」均以该卷由本树
EnhancedFatDxe 提供 SFS 为前提。

| 磁盘侧形态 | 判定 | 依据 |
|---|---|---|
| 任意 ASCII 大小写组合（LFN 或 SFN-only） | **命中** | EngStriColl ASCII 折叠；SFN 通道转大写后字节全等。KP casefold 口径实证 |
| 标准 Windows ESP 形态：LFN 规范名 + ~N SFN 别名 | **命中**（经 LFN） | FileString=LFN，StriCmp 相等；~N 别名与命中无关 |
| SFN-only `BOOTMGFW.EFI` / `SIPOLICY.P7B`（无 LFN 或 LFN 校验失败回退） | **命中** | 回退 FileString 由 SFN+CaseFlag 派生（`FatGetFileNameViaCaseFlag`），StriCmp 相等；SFN 通道亦全等 |
| SFN-only `EFI`/`BOOT` 目录 | **命中** | 同上，8.3 合法 |
| `Microsoft` 无 LFN、仅 `MICROS~1` | **不命中** | 查询名非 8.3，SFN 通道关闭；FileString=`MICROS~1`≠`Microsoft`。KP 折 `micros~N` 是纵深防御，非触发面 |
| SFN-only `BOOTMG~1.EFI` / `SIPOLI~1.P7B`（无规范 LFN） | **不命中** | FileString 为 ~N 名，StriCmp 不等；SFN 字节 `BOOTMG~1`≠`BOOTMGFW`。同上，KP 折叠不等于会触发 |
| LFN 尾随点/空格：`SiPolicy.p7b.`、`SiPolicy.p7b `、`Microsoft.`、`Microsoft ` | **不命中**（LFN 通道） | FileString 原样含尾随字符，StriCmp 不等；查询侧裁剪不作用于磁盘名。例外见 SFN 别名面 |
| LFN 前导空格 ` SiPolicy.p7b` | **不命中** | 同上 |
| 全角 `ＳｉＰｏｌｉｃｙ.p7b`、同形字、组合字符 | **不命中** | TO_UPPER 对 >0xFF 恒等，无规范化。KP §3 惰性判定实证，翻案条件关闭 |
| 改名 LFN：`SiPolicy.p7b.bak`、`.SiPolicy.p7b`、`SiPolicy.p7b.efi` | **不命中**（LFN 通道） | StriCmp 不等。例外见 SFN 别名面 |
| **任意 LFN + SFN 字节恰为规范 SFN**（如 LFN `evil.bin`、SFN `SIPOLICY.P7B`；LFN `x` 目录、SFN `BOOT`） | **命中** | SFN 通道不核 LFN（§1.3）。须原始 FAT 编辑构造；常规工具按 LFN 生成 SFN 不会产生此形态。`Microsoft` 组件无此面 |
| `bootmgfw.efi` 为目录 | **T3 成立** | 回调不查类型；`FatOpenDirEnt` 对目录正常打开。打开属性 `READ_ONLY\|SYSTEM` 在非 CREATE 时被忽略（Open.c `FatOFileOpen`:85、FatOpenEx 属性校验仅 CREATE） |
| `SiPolicy.p7b` 为空目录（正常 `.`/`..`） | **会被删除** | WRITE 打开对目录豁免只读属性拦截（Open.c）；`FatDelete`（Delete.c:24）允许删空目录。非空目录 ACCESS_DENIED 不删；无 dot 条目的手工空目录亦拒绝 |
| `SiPolicy.p7b` 只读属性文件 | **不删** | WRITE 打开返回 `EFI_ACCESS_DENIED`（非 NOT_FOUND），回调直接返回。CA T4「只读属性拦截」实证 |
| 只读卷（BlockIo Media ReadOnly） | **不删** | `Volume->ReadOnly`（Init.c:54）使 WRITE 打开返回 `EFI_WRITE_PROTECTED`，回调返回 |
| Hidden/System 属性文件 | **命中照常** | 搜索/打开/删除均不查 H/S 属性 |
| Volume-ID 属性的普通文件 | **不命中** | `FatLoadNextDirEnt`（DirectoryManage.c:345）跳过带 VOLID 位条目（LFN 条目本身即靠此跳过） |
| 已删除标记（0xE5）/空条目（0x00） | **不命中** | 同上跳过/终止 |
| LFN 条目 checksum/ordinal 损坏 | 回退 SFN 派生名后按 SFN-only 行判定 | `FatLoadLongNameEntry` 回退分支；`Microsoft` 损坏 LFN → 不命中，叶文件损坏 LFN → 仍命中 |
| LFN 无 NUL、以 0xFFFF 填充直达规范名后 | **不命中** | StriCmp 在查询名 NUL 处与 0xFFFF 比较不等。标准 LFN 有 NUL 终止，属手工构造面 |

## 3. 对 KP/CA 口径的回填建议（本文不改其文档）

1. KP K-1/K-2 折叠（尾随点/空格、~N）保留为纵深防御，
   但证据等级可由「语义未知」改述为「本树 FatDxe 源码
   实证不触发、折叠防的是其它 SFS 提供方与工具链差异」。
   KP §3 全角惰性判定的翻案条件（FatDxe 全角折叠）已
   关闭：不折叠。
2. CA T3 注「Fat 驱动对打开属性校验强度未知」可关闭：
   非 CREATE 打开完全忽略 Attributes，`bootmgfw.efi`
   目录形态亦满足 T3。CA T4 只读拦截实证成立。
3. **新增残余面（扫描器盲区）**：SFN 别名命中（§2 倒数
   第四行）。`scan-probe-media.py` 基于主机文件清单
   （LFN 视角），看不见目录项 SFN 字节；手工构造的
   FAT 卷可在 LFN 无害名下藏规范 SFN 而被回调打开/删除，
   扫描 PASS 不覆盖此面。缓解仍是 CU 零外接/白名单 +
   介质来源纪律；若未来扫描原始 FAT 镜像，应增记每项
   SFN 11 字节并对规范 SFN 做硬规则。探针介质由本机
   常规工具生成时此面不自然产生，登记为残余即可。
4. 介质纪律不变：真正会触发的仍是规范 LFN 组合
   （Windows ESP 典型形态）与 SFN-only 规范名组合；
   KP 的 M-X1/M-X2 硬规则覆盖前者，后者在主机清单上
   表现为大写规范名、同样被 casefold 规则覆盖。

## 4. 未知与边界

- 闭源厂商驱动（UFSDxe/EmmcDxe 等）若自带 SFS 提供方
  服务非 FAT 卷，其匹配语义全`未知`，本文结论只覆盖
  EnhancedFatDxe 的 FAT 卷。回调对一切 SFS 卷生效
  （CA §1），此残余不因本文关闭。
- 运行时若有其它驱动抢先安装 UnicodeCollation2 并被
  FatDxe 选中（语言匹配 `PlatformLang`），折叠表可能
  不同；本树 DSC 只登记 EnglishDxe，厂商二进制行为
  `未知`。ASCII 大小写不敏感在任何合理 collation 下
  不变，全角/Latin-1 细节以 EnglishDxe 为据。
- 重复目录项（同 LFN 或同 SFN 多项）时命中哪一项取决
  于哈希/加载顺序，`未知`；不影响「是否命中」判定，
  影响「删的是哪一份」，介质纪律下不构造此形态。
- 本文未核 FatDxe 写路径的簇链/目录回写正确性；
  T5（Delete 本身成功）仍按 CA 口径，删除失败仅 DEBUG。
- 探针 NO-GO、UNVERIFIED 禁止刷写、P-05M 现场待勾选、
  CA 选项 B 未实施，均不变；索引/证据登记待集成线。
