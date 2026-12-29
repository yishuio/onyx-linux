# ONYX-LINUX：探针镜像打包草案（UKI / initrd 组装 + 静态验收）

- 日期：2026-12-24（Asia/Shanghai），并行线 K
- 性质：**UNVERIFIED 主机侧草案。** 未接触设备，未执行 adb/fastboot，未刷写、未写分区，未下载 stub。本文不构成上机授权；RAM-only 探针仍须 ★备份门禁 + 用户单独授权并绑定镜像哈希（[PROBE_DAY_RUNBOOK.md](PROBE_DAY_RUNBOOK.md)）。
- 配套：[`scripts/package-probe-image.py`](../../scripts/package-probe-image.py)（纯标准库，SHA256 见 §5）；FD 镜像验收仍归 [`scripts/accept-onyx-image.py`](../../scripts/accept-onyx-image.py)，本文只补 loader 侧 payload（UKI/initrd/entry），两条链在探针清单上以哈希汇合，不互相替代。
- 证据等级：`已验证（本项目）`仅指主机侧合成测试实际运行结果；UKI 格式为 UAPI.5 规范`源码依据`；stub 在 onyx 上运行、DT 发布、initrd 被消费、EBS 成功均为`未知`。

## 0. 定版决策（承 HANDOFF_DESIGN，不新造）

1. **initrd 正式通道** = UKI `.initrd` 段（与 loader LoadFile2 等价变体，[HANDOFF_DESIGN.md](HANDOFF_DESIGN.md) §4.1）；ABL `/chosen` ramdisk 范围默认删除、永不默认采用，两通道不可同时供数（§12.1）。故打包产物里**不存在** ABL ramdisk 形态的 initrd 交付物。
2. **禁止 `.dtb`/`.dtbauto` 段**：DT 唯一来源是固件 `EFI_DTB_TABLE_GUID` 配置表；`EFI_ARMSTUB_DTB_LOADER` 关闭，`dtb=` 恒被忽略（§12.4）。脚本对组装与验收双向拒绝 `.dtb/.dtbauto/.efifw/.ucode/.splash` 段。
3. **cmdline 自包含**：UKI `.cmdline` 非空时整体覆盖固件 `bootargs`（§12.2），故必须自带 `console=`；内建 `console=ttynull … bootconfig` 只能追加不能删除（§12.3），打包审查不把内建项出现判为错误、也不指望删除它。禁止烘焙 `androidboot.*`/`dtb=`/`initrd=`/`acpi=`/`mem*=`/`root=` 等交接面参数（§3.3）。
4. **initrd 压缩白名单**：本草案只组装/接受 `none`/`gzip`。GKI 基线另允许 lz4/zstd，但脚本以 magic 识别后明确拒绝并提示「须刻意扩展」，不静默放行；XZ/bzip2/LZMA/LZO 基线显式关闭（§12.3 附带注记），按名与按 magic 双重拒绝。
5. **签名 stub 拒绝组装**：追加 PE 段必然使 Authenticode 失效；带证书表的 stub 直接 REJECT，重签与 SecureBoot 策略是单独决策，不在打包脚本里静默处理。
6. **命名与不可覆盖**：所有输出文件名必须含 `UNVERIFIED`，已存在输出拒绝覆盖——探针镜像哈希冻结纪律（runbook P-01）的主机侧执行点。

## 1. 工具面（四个子命令 + 自测）

```bash
cd ~/workspace/onyx-linux
python3 scripts/package-probe-image.py --self-test
python3 scripts/package-probe-image.py assemble-initrd \
  --staging <stage1 staging 目录> --out <...-UNVERIFIED.cpio.gz> \
  --compression gzip --marker onyx-probe-1 [--require-authorized-keys]
python3 scripts/package-probe-image.py assemble-uki \
  --stub <linuxaa64.efi.stub，未签名> --kernel <arm64 Image> \
  --initrd <上一步产物> --cmdline 'console=tty0 loglevel=7 rdinit=/init' \
  --marker onyx-probe-1 --out <...-UNVERIFIED.efi>
python3 scripts/package-probe-image.py accept-uki <...-UNVERIFIED.efi>
python3 scripts/package-probe-image.py render-entry \
  --title 'ONYX probe UNVERIFIED' \
  --uki-path /EFI/Linux/onyx-probe-UNVERIFIED.efi \
  --out <...-UNVERIFIED.conf>
```

默认拒绝：无子命令 exit 2；任一校验失败输出 JSON `REJECT` 且不写文件（组装先在内存完成并通过自身验收才落盘）。

### 1.1 assemble-initrd

- 确定性 newc cpio：条目按路径排序，uid/gid=0、mtime=0、inode 顺序赋值，gzip `mtime=0`——同一 staging 两次组装逐字节相同（自测固化），哈希可复现绑定。
- staging 纪律：拒绝绝对路径/`..`、特殊文件（设备/FIFO/socket）、setuid/setgid、绝对 symlink 目标；`/init` 必须存在且可执行。
- 内容标记：`--marker` 要求 staging 内 `onyx-probe-marker` 文件内容恰等于标记串——内容标记探针（HANDOFF §4.2）的身份绑定，标记版与生产镜像以哈希/命名区分（§4.3）。
- `--require-authorized-keys`：要求存在非空 `authorized_keys`；空钥会让 stage-1 fail-closed 停泊，属打包错误而非运行时惊喜。
- 落盘前 round-trip：解包回读并逐项比对条目名/模式，不一致不写文件。

### 1.2 assemble-uki（纯 Python PE 段追加，非 ukify）

- 段序按 UAPI.5 canonical order：`.linux` → `.osrel` → `.cmdline` → `.initrd`（可选 `.uname` 末位）；乱序拒绝。`Subsystem` 必须为 `0x0A`（EFI application）、`Machine` 必须 AA64（`0xAA64`）。
- `.linux` 载荷校验：arm64 Image `ARM\x64` magic + 内嵌 EFI stub PE 头（MZ/PE/AA64），gzip 压缩内核拒绝。
- `.cmdline` 以 UTF-8 纯文本存储——**待交叉核对项**：选定 systemd-stub 版本对 `.cmdline` 编码的期望须在真实组装前与该 stub 版本核对，脚本在每次组装输出中明示此注记，不冒充已核实。
- PE 头部余量不足（新段头放不进首个 raw data 之前）时 fail-closed 并指明改走 ukify/objcopy 重建路径——本草案不做 PE 重排、不伪造成功。真实 `linuxaa64.efi.stub` 是否有足够余量`未知`（本机无 stub，未下载）。
- 更新 `NumberOfSections`/`SizeOfImage`/`SizeOfInitializedData`，`CheckSum` 清零；段 `VirtualSize`=实际长度、`SizeOfRawData` 按 FileAlignment 取整（与 stub 按 VirtualSize 度量的语义对齐）。
- 组装后立即以 §1.3 验收 + 逐段期望哈希自检，全过才落盘；输出 JSON 记录 stub/kernel/initrd/cmdline 与产物 SHA256，供探针清单绑定。

### 1.3 accept-uki（静态验收，19 项）

PE 解析、AA64、EFI 子系统、无证书表、无禁止段、`.linux` 恰一份、各单例段至多一份、canonical 段序、raw 区间不重叠且在界内、`.linux` 载荷形态、`.cmdline` 自包含（§0.3 全规则）、`.initrd` 格式白名单 + 解包 + 可执行 `/init`，可选逐段期望哈希。任一 FAIL → `REJECT` exit 1。`ACCEPT_STATIC_ONLY` 只证明主机侧格式/逻辑不变量，**不证明** stub 在 onyx 执行、DT 已发布、initrd 被 stub 消费或 EBS 成功。

### 1.4 render-entry（systemd-boot Type #2 草案）

只生成 `title` + `efi` 两行：initrd 已内嵌故无 `initrd` 行，DT 只走配置表故无 `devicetree` 行，无 `options` 行与烘焙 `.cmdline` 打架（§12.2 整体覆盖语义）。校验器对含 `devicetree/dtb/initrd/linux/options` 键的条目一律拒绝。ESP 实际布局（分区/卷从何而来）仍属存储门禁，本文不预设。

## 2. 与既有链的汇合点

| 环节 | 既有物 | 本文新增 | 汇合判据 |
|---|---|---|---|
| FD 探针镜像 | `accept-onyx-image.py` 14/14 | — | 哈希登记进 runbook P-01 |
| initrd | stage-1 脚本草案、INITRAMFS 设计 | 确定性组装 + 标记/空钥门 | 标记串与探针判读一致 |
| UKI | HANDOFF §4.1「等价变体，后置」 | 组装+验收草案落地 | stub 来源/版本/哈希登记后才可真实组装 |
| loader 条目 | HANDOFF §1 loader 行 | entry 渲染+校验 | 无 devicetree/initrd/options 键 |
| 静态回归 | `run-static-checks.py` | 新增 `probe-packaging:synthetic` 一项 | 全套回归实际运行（§5） |

## 3. 未解清单（不因本草案关闭）

1. 真实 `linuxaa64.efi.stub` 来源、版本、哈希与 PE 头部余量；余量不足时 ukify/objcopy 路径的工具链与可复现性。
2. `.cmdline` 编码与选定 stub 版本的交叉核对；stub 是否接受本草案段布局（`.sdmagic` 等可选段缺失的影响）。
3. 候选内核 Image 本体（ACK 构建线进行中）与 vendor 模块闭包进 initrd 的清单/加载序（KMI 门）。
4. UKI 交付介质：ESP 卷来源、UFS 上文件系统可见性、loader 本体（systemd-boot）来源——均属探针/存储门禁，未定版。
5. SecureBoot/签名策略：当前全链未签名，与 ABL/UEFI 验签行为的交互`未知`。
6. 一切运行时行为：DT 发布、LoadFile2/`.initrd` 消费、EBS、GOP、USB gadget——探针证据，主机侧零替代。

## 4. 失败模式（打包面）

| 失败 | 脚本行为 | 处置 |
|---|---|---|
| XZ 等禁用压缩混入 | 按 magic REJECT，不落盘 | 改 gzip/none 重组，查 NixOS 侧压缩选项 |
| cmdline 缺 `console=`/带 `dtb=` 等 | REJECT 并逐项列明 | 修 cmdline 后重组；不靠固件 bootargs 补位 |
| 标记不符/空 authorized_keys | REJECT | 查 staging 身份；空钥不许带病上机 |
| stub 已签名/错架构/无头部余量 | REJECT 并说明 | 换未签名 stub 或改 ukify 路径，单独决策 |
| 输出已存在/名无 UNVERIFIED | REJECT | 换名重组，旧哈希保留不覆盖 |
| 产物被篡改 | accept-uki 期望哈希 FAIL | 整集隔离，按 runbook 清单复算 |

## 5. 本次实际运行记录

```bash
python3 -m py_compile scripts/package-probe-image.py   # exit=0
python3 scripts/package-probe-image.py --self-test     # 25/25 PASS, exit=0
```

自测覆盖：newc round-trip/确定性、gzip 接受、XZ magic 拒绝、cmdline 六类负例（空/无 console/dtb/androidboot/root/引号走私）、标记不符、空钥、UKI 组装+19 项验收、确定性、`.dtb` 段拒绝、签名 stub 拒绝、错架构拒绝、无头部余量拒绝、乱序拒绝、篡改检出、entry 渲染/负例、命名纪律、绝对 symlink 拒绝。开发中自测实际抓到一处测试自身错误（篡改点落在段 padding 而非 VirtualSize 内），已修正为段内篡改并固化。

端到端合成组装（`/tmp/onyx-pkg-e2e/`，合成 stub/内核，**非真实产物**）：initrd 135 B、UKI 68,608 B、entry 渲染，`accept-uki` 为 `ACCEPT_STATIC_ONLY`；合成件不入仓、不作探针输入。

全套静态回归实际运行：**54 pass / 0 fail / 2 skip**（新增 `probe-packaging:synthetic` 一项；相对链接 168 条 0 断裂）。脚本 SHA256 `fd8ad5cd26164fd7ac74665bf794924f505bcd1846cce55668bef7fc290a53fe`。

## 6. 追加（2026-12-24 并行Q：stub/loader 来源评估）

§3 未解项 1/4 的来源面评估见
[SYSTEMD_STUB_SOURCE_EVAL_2026-12-24.md](SYSTEMD_STUB_SOURCE_EVAL_2026-12-24.md)：
首选 Debian trixie arm64 未签名 `systemd-boot-efi`（loader+stub 同源同版），
次选 Ubuntu noble 255.4 arm64，Fedora `systemd-boot-unsigned` 备选，
Nixpkgs 钉版为长期归宿，上游交叉构建兜底；签名 stub 与第三方散装二进制否决。
该评估未下载任何二进制，未解项 1/2/4 仍待实际获取时按其 §5 清单实测关闭。

## 7. 追加（2026-12-24 并行Y：`.cmdline` 编码核对）

§3 未解项 2 前半关闭：UAPI.5 与 systemd-stub 257 手册均不规定
`.cmdline` 编码；ukify v257.4 按 8 位文本（inspect 以 UTF-8
解码、字面量空白规范化、无尾随换行/NUL）落段，stub 消费端把
8 位字节逐个拓宽为 CHAR16、不做 UTF-8 解码。故本脚本 UTF-8
存储在 **ASCII 子集**内与 257 链一致，非 ASCII 会乱码、禁止使用。
详见
[SYSTEMD_STUB_SOURCE_EVAL_2026-12-24.md](SYSTEMD_STUB_SOURCE_EVAL_2026-12-24.md)
§8。遗留硬化项：`validate_cmdline` 尚未拒非 ASCII，真实组装前
须加 ASCII-only 校验与负例；§3.2 后半与探针门禁不变。
