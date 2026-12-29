# ONYX systemd-boot / systemd-stub 来源评估（并行Q，2026-12-24）

状态：**评估完成，未下载、未安装、未执行任何 EFI 二进制**；主机侧文档工作，
不接触设备、不授权探针。证据等级：上游手册/发行版包元数据为源码级依据（T2），
本机 apt 元数据为本机实测（T0，仅 amd64），arm64 包内容清单/哈希/PE 余量
**尚未实测**，须在实际获取时按 §5 清单逐项核验后才可关闭
[PROBE_IMAGE_PACKAGING.md](PROBE_IMAGE_PACKAGING.md) §3 未解项 1/2/4。

## 1. 先分清三个对象（不可混称 "stub"）

| 对象 | 文件 | 角色 | 本项目状态 |
|---|---|---|---|
| systemd-stub（UKI stub） | `linuxaa64.efi.stub` | UKI 的 PE 外壳：读 `.linux/.osrel/.cmdline/.initrd` 等段，经 LoadFile2 交 initrd、LoadOptions 交 cmdline，再启动内核 | **当前缺口**：真实来源/版本/哈希/PE 头部余量未定（打包草案 §3.1） |
| systemd-boot（loader 本体） | `systemd-bootaa64.efi`，ESP 回退名 `BOOTAA64.EFI` | 菜单/条目选择，Type #2 条目只写 `title`+`efi` | 同缺：来源未定（打包草案 §3.4）；与 stub 应同版本同源获取 |
| 内核内建 EFI stub | ACK/GKI arm64 Image 内建 | 被 systemd-stub 启动的内核自身入口；DT 只能经配置表进入 | 已审计（`docs/kernel/GKI_STUB_CONFIG.md`），非下载对象 |

上游手册确认 stub 的 per-arch 文件名与路径 `/usr/lib/systemd/boot/efi/linuxaa64.efi.stub`
及段集合（含 `.dtb/.dtbauto`，本项目**禁止**烘焙，见打包草案决策 2）：
<https://www.freedesktop.org/software/systemd/man/257/systemd-stub.html>；
255 版（对应 Ubuntu noble 档）：<https://www.freedesktop.org/software/systemd/man/255/linuxaa64.efi.stub.html>。

硬约束（来自既有决策，来源选择必须服从）：

1. **stub 必须未签名**。`scripts/package-probe-image.py` 对带 Authenticode
   证书表的 stub 直接 REJECT——追加 PE 段必然使签名失效，签名 stub 组装后
   既不合法也无意义。loader 本体同理按未签名获取：当前全链未签名，
   SecureBoot 策略未定版（打包草案 §3.5），不引入 shim 链。
2. **架构必须是 arm64/aarch64**。本机（x86_64，Ubuntu 24.04.5 LTS）apt 元数据
   实测：`systemd-boot-efi` 候选 `255.4-1ubuntu8.19` **amd64**（未安装，
   noble-updates/universe），其 .deb SHA256
   `bf0b34686502dc217f4978d23c4e5e6bbaab2086ae6e47d3a472b923a3899391`——
   这只证明 amd64 包存在，**不能**证明 arm64 stub 可用；amd64 包内是 x64
   EFI 二进制，对 onyx 无用。`ukify`/`bootctl` 本机不在 PATH，
   `objcopy` 与 `aarch64-linux-gnu-objcopy` 存在。
3. **loader + stub + ukify（如用）同 systemd 版本**，避免段语义/
   `.cmdline` 编码跨版本漂移；`.cmdline` 编码须与选定版本手册交叉核对
   （打包草案 §3.2，本评估不预判结论）。
4. **只提取、不安装**：不运行维护者脚本、不写主机 ESP/NVRAM。
   Debian 的 systemd-boot 集成靠 `systemd-boot` 包 postinst/prerm 写 ESP
   并建 EFI 启动项（见 §3 签名包条目），本项目只要二进制文件本身。
5. 公开免费优先（用户既定偏好）；许可证 systemd 为 LGPL-2.1-or-later，
   内部使用无障碍，若日后随镜像分发须保留声明并履行源码提供义务，
   获取时同步登记 SBOM。

## 2. 候选来源排名

### 首选：Debian trixie arm64 `systemd-boot-efi`（未签名）

- 依据：Debian 自 257 起拆分 `systemd-boot`（工具/服务）与
  `systemd-boot-efi`（EFI 二进制本体）；trixie 为当前 stable，systemd 257 档。
  签名变体 `systemd-boot-efi-arm64-signed` 独立成包、由
  `systemd-boot-efi` 二进制签名生成（Debian 变更公告原文
  "Sign EFI binaries from systemd-boot-efi …"：
  <https://lists.debian.org/debian-devel-changes/2026/12/msg00479.html>），
  反证未签名本体包即 `systemd-boot-efi` arm64。
- 优点：公开免费、arm64 原生包、体积小（EFI 二进制包，百 KB 量级）、
  仓库元数据有发行版签名链可验、版本可钉（包版本 + SHA256 双登记）、
  257 档与上游手册 257 版可直接对照。
- 缺点/待验：须从 Debian arm64 仓库取包（本机 amd64 源没有）；确切当前
  版本号、包内文件清单（是否同时含 `systemd-bootaa64.efi` 与
  `linuxaa64.efi.stub`）、stub 的 PE 证书表为空、头部余量够 +4 段、
  `.sbat/.sdmagic` 段现状——全部**未实测**，按 §5 核验。
- 明确不用：`systemd-boot-efi-arm64-signed`（签名 stub 被打包脚本拒绝；
  且其用途是配合 shim 的 SecureBoot 链，与当前未签名全链不符）。
  Debian SecureBoot 集成说明：<https://wiki.debian.org/SecureBoot?pow_referer=https%3A%2F%2Fwww.google.com%2F>

### 次选：Ubuntu noble arm64 `systemd-boot-efi` 255.4 档（未签名）

- 依据：Ubuntu systemd 源包 `.dsc` 的 Package-List 明示
  `systemd-boot-efi … arch=amd64,i386,arm64,armhf,riscv64`，即 arm64
  二进制包在打包面存在：<https://mirrors.edge.kernel.org/ubuntu/pool/main/s/systemd/systemd_255.4-1ubuntu8.dsc>
  （源包 `systemd_255.4.orig.tar.gz` SHA256
  `96e75bd08c57ad401677456fb88ef54a9f05bb1695693013bc6ecce839640fd5`）。
- 优点：与本机发行版同源、版本钉死在 255.4 LTS 档、255 版手册可对照。
- 缺点：255 较 257 旧两个大版本（段语义/companion 行为差异须按 255 手册
  核对，不得套 257 结论）；arm64 包在 ports 仓库，本机 apt 源取不到，
  获取路径与哈希均未实测。

### 备选：Fedora aarch64 `systemd-boot-unsigned`

- 依据：Fedora 存在显式未签名的 `systemd-boot-unsigned` aarch64 RPM
  （镜像索引可见 `systemd-boot-unsigned-262.2-1.fc45.aarch64.rpm`，
  约 129K：<https://ftp.fau.de/fedora/linux/updates/45/Everything/aarch64/Packages/s/?C=D;O=D>）。
- 优点："unsigned" 语义与本项目约束直接对齐；版本新。
- 缺点：包内是否含 `linuxaa64.efi.stub`（还是只有 loader）**未核验**；
  RPM 提取与仓库元数据验签是额外工具链；版本滚动快、钉版成本高；
  SBAT 字段须审查。仅在 Debian/Ubuntu 路径受阻时启用。

### 长期归宿：Nixpkgs 钉版 systemd（随 NixOS 闭包）

- 依据：`nixos/flake.nix` 已钉 nixpkgs
  `b0447f79471269529c92a48bdf402ffc87ed515c`；目标系统即 NixOS，
  loader/stub 随系统闭包同源同版是最终形态，可复现性最好。
- 缺点（当前不可用）：本机无 `nix`、无 `flake.lock`；该钉版 aarch64
  systemd 派生是否产出 `linuxaa64.efi.stub`/`systemd-bootaa64.efi`、
  二进制缓存是否命中、stub 是否未签名、PE 余量——全部未核验。
  待 nix 环境就绪后按 §5 同清单核验，再决定是否替换发行版包来源；
  在此之前不宣称缓存命中或 stub 存在。

### 兜底：上游 systemd 源码交叉构建

- 依据：上游 Meson 提供 boot 组件单独构建/安装路径
  （`meson install --tags systemd-boot` 一类，v251 起有据：
  <https://github.com/systemd/systemd/releases/tag/v251>）；
  stub 源码 `src/boot/efi/stub.c` 为 LGPL-2.1-or-later。
- 优点：权威源、版本/tag 可钉、构建参数（SBAT、版本串）完全自控。
- 缺点：x86 主机交叉构建 aarch64 EFI 需 cross file + 工具链，
  拉取代码执行须走既有执行风险流程；可复现性负担最重。
  仅当发行版/Nix 来源在 PE 余量或溯源上不合格时启用。

### 否决

- 第三方独立 stub 仓库/散装 EFI 二进制：版本陈旧、溯源弱、
  架构错配风险，不作探针基线。
- 任何签名 stub（含 Debian signed 包、shim 链）：与打包脚本
  fail-closed 规则冲突；SecureBoot 若日后立项，须整链单独决策，
  不在本评估内偷换。

## 3. 来源选择解决不了的运行时问题（防误判）

1. **EFI 变量写入**：systemd-boot/stub 会读写 `Loader*` 等 EFI 变量
   （volatile 为主，但具体集合随版本变）；Mu-Silicium 变量存储行为未知，
   RAM-only 前提是否被触碰只能探针观察，换来源不消除此项。
   另注意 GKI 侧 `EFIVAR_FS=n`/`EFI_BOOTLOADER_CONTROL=n`：
   用户态不能靠 efivarfs/bootctl 管启动项，生成/条目管理走 ESP 文件
   （`docs/kernel/GKI_STUB_CONFIG.md`）。
2. **Companion 文件收集**：新版 stub 会自动收集同分区 drop-in 目录的
   addons/credentials/extensions。探针 ESP 布局**不得**出现未审查的
   `.extra.d`、loader addons/credentials/extensions 目录；
   获取时按选定版本手册确认收集规则并写入 ESP 布局审查项。
3. **DT 通道**：UKI 无 `.dtb/.dtbauto`、条目无 `devicetree` 时，
   DT 唯一来源是固件 `EFI_DTB_TABLE_GUID` 配置表（既有决策）；
   stub/loader 来源不改变此契约，发布与否仍是探针证据。
4. **交付介质**：ESP 卷来源、UFS 文件系统可见性、loader 调用方式
   仍属探针/存储门禁（打包草案 §3.4），本评估只定二进制来源。

## 4. 推荐决策（待获取时执行，本批不下载）

1. 首选 Debian trixie arm64 `systemd-boot-efi` 未签名包，
   一次获取同时解决 loader + stub；版本在获取当日从 trixie arm64
   索引钉死，不追 testing/unstable 滚动版。
2. 若 trixie 包文件清单缺 stub 或 PE 余量不足：先查 Ubuntu noble
   255.4 arm64 同名包；仍不合格再评估 ukify/objcopy 重建路径
   （同版本 `systemd-ukify`）或上游交叉构建，单独记录决策。
3. Nix 环境就绪后复核 Nixpkgs 钉版来源，合格则长期切换，
   切换时 loader/stub/ukify 整组同版替换并重跑 §5。

## 5. 获取与验收清单（执行时逐项登记，缺一不关闭未解项）

溯源登记：

- [ ] 来源 URL、发行版/套件、包名/版本/架构、获取日期时间（Asia/Shanghai）
- [ ] 包文件 SHA256；仓库元数据验签方式与结果（发行版签名链）
- [ ] 隔离目录只读提取；未运行维护者脚本、未写 ESP/NVRAM、未执行 EFI 二进制
- [ ] 包内文件清单全量登记；每个 EFI 二进制 SHA256；SBOM 追加条目

`linuxaa64.efi.stub` 静态核验：

- [ ] PE Machine `0xAA64`、Subsystem EFI application `0x0A`
- [ ] Authenticode 证书表为空（打包脚本同判据，先人工复核再组装）
- [ ] 既有段清单、SizeOfHeaders、首个 raw data 偏移；
      头部余量够追加 4 段（`.linux/.osrel/.cmdline/.initrd`），
      不足则 fail-closed 转 ukify/objcopy 决策，不做 PE 重排硬凑
- [ ] `.sbat`/`.sdmagic` 等既有段登记在案，不静默剥离
- [ ] 版本标识：包版本与二进制内嵌版本串互证（只读 strings，不执行）
- [ ] `.cmdline` 编码与该版本手册核对结论落字（关闭打包草案 §3.2 前半）
- [ ] companion 收集规则与 EFI 变量读写集合按该版本手册登记（§3.1/3.2）

`systemd-bootaa64.efi` 静态核验：

- [ ] PE Machine/Subsystem、证书表为空、SBAT 内容登记
- [ ] 与 stub 同版本互证；Type #2 条目仍只含 `title`+`efi`

组装演练（静态，非探针）：

- [ ] 真实 stub + 合成 kernel/initrd 组装，`accept-uki` 19 项
      `ACCEPT_STATIC_ONLY`；产物名含 UNVERIFIED、哈希登记
- [ ] 真实 kernel/initrd 组装须等 KMI/模块闭包与哈希冻结，
      且探针仍须 ★备份 + 绑定镜像哈希的单独授权

## 6. 未决（本评估不关闭）

1. Debian trixie arm64 `systemd-boot-efi` 确切版本、文件清单、哈希、
   PE 头部余量——获取时实测。
2. `.cmdline` 编码与选定版本 stub 的最终交叉核对。
3. stub/loader 的 EFI 变量写入与 Mu-Silicium 变量存储的交互——探针观察。
4. SecureBoot/签名整链策略——单独决策；当前未签名前提不变。
5. ESP 交付介质与 loader 调用方式——探针/存储门禁。
6. Nixpkgs 钉版来源复核——待 nix 环境。

## 7. 获取执行记录（并行V，2026-12-24 11:29 Asia/Shanghai）

首选路径已执行：Debian trixie（stable 13.8）arm64 未签名
`systemd-boot-efi 257.13-1~deb13u1`，自 deb.debian.org 获取，
仅 `dpkg-deb -x` 数据提取，未安装、未运行维护者脚本、未执行 EFI
二进制、未写 ESP/NVRAM、未接触设备。产物与全量哈希见
`artifacts/systemd-stub-debian-trixie-UNVERIFIED/PROVENANCE.md`
（SHA256SUMS 12/12 OK）。信任链实测范围：HTTPS + InRelease 哈希条目
→ Packages.gz（SHA256 `709e6e80…`）→ stanza → .deb
（SHA256 `0e4529d9…`，126,624 B，MD5 亦合）；InRelease 的 PGP 签名
**未验**（本机无 Debian keyring），不得宣称签名链已验。

§5 清单关闭情况：

- [x] 来源/版本/架构/时间、包哈希、只读提取、文件清单全量登记
      （loader+stub+addon 三二进制同包同版 257.13-1~deb13u1）
- [x] stub PE：Machine 0xAA64、Subsystem 0x0A、证书表为空（未签名）、
      6 段、SizeOfHeaders=20480、头部余量 19,912 B（追加 4 段需
      160 B，充足）；.sbat/.sdmagic 登记且版本与包版本互证
- [x] loader PE：0xAA64/0x0A、证书表为空、SBAT 登记、与 stub 同版
- [x] 合成组装演练：真实 stub + 合成 kernel/initrd，
      `ASSEMBLED_UNVERIFIED` 19 项全 PASS，`accept-uki`
      `ACCEPT_STATIC_ONLY`，产物哈希 `044ca22c…`（静态，非启动证据）
- [ ] `.cmdline` 编码：脚本存 UTF-8；257 手册原文未明示段编码，
      仍须对 UKI 规范/ukify 行为交叉核对后才关闭打包草案 §3.2
- [ ] companion/EFI 变量：257 手册确认 `.extra.d`/`loader/addons`/
      `loader/credentials` 收集规则（探针 ESP 不得有未审查 drop-in）；
      变量写入集合与 Mu-Silicium 交互仍为探针观察项

打包草案 §3 未解项 1（stub 来源/版本/哈希/余量）与 4 的 loader
来源部分就此关闭；真实 kernel/initrd 组装仍等 KMI/模块闭包与哈希
冻结，探针门禁（★备份 + 绑定哈希单独授权）不变。

## 8. `.cmdline` 编码交叉核对（并行Y，2026-12-24）

结论：**探针 cmdline 限 ASCII 时，现脚本的 UTF-8 存储与
systemd 257 链一致，编码问题关闭；非 ASCII 不得使用。**
§7 中未勾选的 `.cmdline` 项由本节取代（历史行不改）。

三方核对：

1. **UAPI.5（v1.0）不规定编码**：仅定义可选 `.cmdline` 段、
   canonical 段序与 addon 后缀合并，未写字符编码、NUL 终止或
   尾随换行；同规范对 `.pcrsig` 明写 zero-terminated UTF-8，
   反衬 `.cmdline` 的省略是规范空白而非默示 UTF-16。
   <https://uapi-group.org/specifications/specs/unified_kernel_image/>
2. **systemd-stub 257 手册同样不写编码**，只说 `.cmdline` 段为
   传给内核的命令行。
   <https://www.freedesktop.org/software/systemd/man/257/systemd-stub.html>
3. **ukify v257.4 源码按 8 位文本处理**：`.cmdline` 归类
   `text`，`inspect` 以 Python 默认 UTF-8 `decode()` 解码并把
   失败报为 `(not valid UTF-8)`；字面量 `--cmdline` 先做空白
   规范化（`' '.join(split())`），落段时不追加尾随换行或 NUL；
   `@文件` 则逐字复制（含文件自带换行）。
   <https://raw.githubusercontent.com/systemd/systemd/v257.4/src/ukify/ukify.py>
   注：`Section.create` 写字符串用文本模式未显式指定 encoding
   （依赖 locale，实践为 UTF-8），且 Debian 包为 257.13、
   此处核对的是上游 v257.4 源码，Debian 补丁差异未逐项比对；
   编码语义层面的结论不受此影响，但不宣称与所获二进制同源逐字。

消费端语义（关键约束）：stub 以 `pe_section_to_str16` /
`xstrn8_to_16` 把段内 8 位字节逐个拓宽为 CHAR16 LoadOptions，
**不做 UTF-8 解码**。故 ASCII 字节拓宽后与 UTF-16LE 表示等价、
内核侧 UCS-2→UTF-8 转换可无损还原；而非 ASCII 的 UTF-8
多字节序列会被逐字节拓宽、再被内核逐个重编码，产生乱码而非
原文。因此 `.cmdline` 的事实编码是「8 位文本、ASCII 子集安全」，
不是 UTF-16，也不是可任意用非 ASCII 的 UTF-8。

与现脚本对照（`scripts/package-probe-image.py`，
SHA256 `fd8ad5cd…53fe`，本线未改脚本）：

- 组装：`a.cmdline.encode()`（UTF-8）、无尾随换行/NUL、
  `VirtualSize=len(blob)`、raw 区零填充在 VirtualSize 之外，
  与 ukify 字面量形态一致；合成 UKI 实测段内为 ASCII 字节
  `console=tty0 loglevel=7 rdinit=/init`，无 UTF-16LE 形态。
- 验收：段按 UTF-8 解码后做自包含校验，与 ukify inspect 口径一致。
- **缺口（待硬化，未关闭）**：`validate_cmdline` 只拒控制字符，
  未拒非 ASCII；真实组装前应加 ASCII-only 校验（可打印 ASCII
  + 空格），并加负例自测。在此之前靠人工保证探针 cmdline 全 ASCII。

打包草案 §3.2 前半（`.cmdline` 编码）就此关闭，条件为上行
ASCII 约束；§3.2 后半（stub 是否接受本草案段布局）与探针门禁不变。
本节为规范/源码文本核对 + 合成件字节实测，非 stub 运行时证据。
