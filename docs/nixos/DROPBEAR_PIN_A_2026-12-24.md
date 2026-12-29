# ONYX-LINUX dropbear 路线 A（pin aarch64）可复现获取与校验流程

- 日期：2026-12-24（Asia/Shanghai）；并行线 KF。
- 性质：**主机侧流程定版 + 校验器实现。** 未碰设备，未改共享看板，
  未改 flake/stage1 脚本/构建输入，未下载 nixpkgs 源码树或二进制，
  未注入真实公钥。
- 承接：[DROPBEAR_BUILD_2026-12-24.md](DROPBEAR_BUILD_2026-12-24.md)
  （线 EQ）路线 A 首选、路线 B 仅逻辑冒烟；
  [DROPBEAR_EQ1_2026-12-24.md](DROPBEAR_EQ1_2026-12-24.md)（线 EX）
  上游 2026.95 双验登记；
  [DROPBEAR_EQ23_2026-12-24.md](DROPBEAR_EQ23_2026-12-24.md)（线 GB）
  `SMOKE_LOGIC_ONLY`；
  [DROPBEAR_SMOKE_2026-12-24.md](DROPBEAR_SMOKE_2026-12-24.md)（线 EK）
  S-C 身份与 T5 关闭口径；
  [STAGE1_WIRING_2026-12-24.md](STAGE1_WIRING_2026-12-24.md)
  stage1 derivation 设计（未落地）。
- 判定：**T5 前置流程就绪，S-C 本体仍未执行。** 本机无 nix，
  pin 内 dropbear 版本/开关/产物身份仍未求值；本文与校验器通过
  均不等于 `SMOKE_PASS_T5`。

## 0. 现状核对（2026-12-24 本线实查）

| 项 | 实查结果 | 后果 |
|---|---|---|
| nixpkgs pin | `../../nixos/flake.nix` 钉 `github:NixOS/nixpkgs/b0447f79471269529c92a48bdf402ffc87ed515c` | 路线 A 的唯一允许 rev；换 rev 须走 pin 升级决策，不许为 dropbear 单独换源 |
| `flake.lock` | 不存在 | rev 虽写死，`narHash` 未登记；有 nix 后第一步生成并登记（§2 批 A0） |
| flake outputs | 只有 `nixosConfigurations.onyx-minimal`，无 `packages.*.dropbear`、无 stage1 derivation | `pkgs.dropbear` 目前只是接线设计表中的落点，**尚未接线**；获取批用显式 attr 路径（§2），不改 flake |
| stage1 调用 | `../../nixos/stage1/onyx-stage1-init.sh` T6a 裸命令名 `dropbearkey -t ed25519` + `dropbear -p 2222 -s -g -r … -D /etc/onyx` | 产物进 staging 时须保证两名在 PATH 内可解析（bin 或 sbin 形态在 manifest 登记，校验器认四种相对路径）；脚本本身不改 |
| 本机工具 | x86_64；`nix`、`qemu-aarch64` 缺失；`aarch64-linux-gnu-gcc`/`readelf`/`jq` 在位 | 路线 A 当前硬阻塞仍是无 nix；交叉链在位只影响路线 C 兜底评估，不构成改走路线 C 的理由（EQ §0.2） |
| pin 内版本 | 未求值。公开线索：nixpkgs 于 2026-12-10 有 dropbear 2026.94→2026.95 更新（PR #600132，见 §6） | pin 记录于 2026-12-24、晚于该更新，**大概率**含 2026.95，但 rev 与 PR 的祖先关系本线未证；求值实测前禁止宣称 pin 版本达标 |

## 1. 信任链分层（每层独立登记，缺层即停）

路线 A 的「可复现」不是一句口号，而是五层各自可核：

1. **表达式层**：nixpkgs rev 写死 + `flake.lock` 的 `rev`/`narHash`
   锁定源码树内容。只写 rev 无 lock 时，树内容靠 Git 对象哈希
   间接保证，`narHash` 缺席使登记不完整——批 A0 补齐。
2. **源码层**：nixpkgs 表达式内 `src` 为 fixed-output 抓取，
   哈希不符构建即失败；但登记时仍须把 src URL/SHA256/大小
   与 EQ-1 上游双验值对账（2026.95 时逐字相等，校验器硬编码
   对账）。nixpkgs 若改用 GitHub 归档等不同形态的 src，
   哈希必然不同——此时停批登记形态差异并以 upstream 签名
   链重新验真，不许把「哈希不同」当正常放行。
3. **构建层**：derivation 路径（`.drv`）+ `nix derivation show`
   的 env（configureFlags、patches、system）登记。尤其
   **bundled libtom 与否**必须实证：CVE-2026-146431 修复主体
   在 libtomcrypt，系统库形态下 2026.95 版本号不自证修复
   （EQ §3.1）。判据二选一，校验器强制：
   - bundled：configure 含 `--enable-bundled-libtom`（或等价
     证据）且两二进制 `DT_NEEDED` 无 `libtomcrypt*`/`libtommath*`；
   - 系统库：`DT_NEEDED` 含 libtomcrypt，且该库 store 路径、
     版本、CVE 补丁证据哈希齐全，并计入 stage1 闭包。
   两者皆不成立（例如开关不明、动态面未查）记 BLOCKED。
4. **分发层**（substitute 形态）：只认官方
   `https://cache.nixos.org` + `cache.nixos.org-1` 受信公钥；
   narinfo 的 `NarHash`/`NarSize`/`Sig` 登记，且签名须经 Nix
   本身验证（`signature_verified_by_nix=true`），「有 Sig 行」
   不算验证。第三方 cache、未签名 substitute 一律拒绝。
5. **产物层**：`dropbear`/`dropbearkey` 各自大小、SHA256、
   ELF machine=AArch64、interp、DT_NEEDED 全量登记；
   interp 存在时其 provider 必须出现在 closure references
   中——stage1 需要的是 loader+libc（及可能的 NSS 面）闭包，
   不是两个裸二进制。体积对照 initramfs 32 MiB 上限在
   derivation 批次（W1/W3）断言，本流程先登记 closure_size。

可选第六层**复现层**：aarch64 builder 上
`nix build --rebuild --option substitute false` 与 substitute
产物逐位比对。`--rebuild` 语义为重建并与既有输出逐位比较、
不一致报错（§6 Nix 手册）。结果 `differs` 时停批分诊
（非确定性 vs 篡改），不许带着差异进镜像；`not-run` 是
合法登记，但证据强度低于已复现，manifest 如实区分。

## 2. 获取批次（有 nix 的主机执行；本文不执行）

前置：公开免费源 only（GitHub nixpkgs + cache.nixos.org）；
先估体积再拉取——nixpkgs 源码树为数百 MB 量级、dropbear
闭包为 MB 量级，执行批先 `nix build --dry-run` 登记将下载/
将构建清单与预计体积，超预期停批。禁止 `--impure`、
禁止改 `trusted-public-keys` 加入非官方钥、禁止
`--option substitute false` 后在本机 x86_64 上「顺便」交叉
构建冒充路线 A（那是路线 C，须决策登记）。

### 批 A0：lock 与求值（不构建）

```sh
cd nixos
nix flake lock            # 只生成 flake.lock；rev 必须仍为 b0447f79…
nix flake metadata --json # 登记 nixpkgs locked rev / narHash
python3 ../scripts/check-dropbear-pin-manifest.py \
  --inspect-flake-lock flake.lock
nix eval --raw \
  'github:NixOS/nixpkgs/b0447f79471269529c92a48bdf402ffc87ed515c#packages.aarch64-linux.dropbear.version'
```

- attr 必须显式写 `packages.aarch64-linux.dropbear`：
  裸 `nixpkgs#dropbear` 在 x86_64 主机上求值出 x86_64 产物，
  是最易发生的静默错误，校验器对 attr 做全等检查。
- 版本 < 2026.95 即停：pin 升级是独立决策（影响整个
  minimal 闭包与 Mesa pin 等），不许在本批私自抬 rev。
- `flake.lock` 落仓与否由集成线定版；本流程只要求其
  `rev`/`narHash`/文件 SHA256 进入 manifest。

### 批 A1：derivation 身份（不构建）

```sh
REF='github:NixOS/nixpkgs/b0447f79471269529c92a48bdf402ffc87ed515c#packages.aarch64-linux.dropbear'
nix eval --raw "$REF.drvPath"
nix eval --raw "$REF.outPath"
nix derivation show "$REF"            # env: configureFlags/patches/system
nix derivation show -r "$REF"         # 递归：src FOD 的 urls/hash 在此对账
```

登记：drv/out 路径、system=aarch64-linux、configureFlags
原文、patches 清单（逐项名称+哈希）、src 的 urls 与
fixed-output hash（与 EQ-1 tarball SHA256 对账，形态差异
按 §1.2 停批）。

### 批 A2：获取产物（三选一，形态写入 manifest）

- **substitute（首选）**：x86_64 主机亦可，只下载不执行：
  `nix build --no-link --print-out-paths "$REF"`，随后
  `nix path-info --json --sigs <outPath>` 登记
  narHash/narSize/signatures/references/closureSize。
  cache 无此路径时停批登记，不自动转本地构建。
- **native-build**：aarch64 builder 上同命令 +
  `--option substitute false`，登记 builder 身份与命令日志哈希。
- **cross-build**：仅当表达式本身是交叉形态时如实登记
  builder_system；不得把 pkgsCross 产物与原生 attr 混称。
  本流程默认不启用，启用须决策登记（与路线 C 边界同理）。

### 批 A3：产物检查（不执行 aarch64 二进制）

```sh
python3 scripts/check-dropbear-pin-manifest.py --inspect-output <outPath>
```

校验器内建 ELF64-LE 解析（machine/interp/DT_NEEDED）与
SHA256，不依赖 readelf 在位；输出片段直接并入 manifest
的 `binaries` 节。随后组装完整 manifest 并校验：

```sh
python3 scripts/check-dropbear-pin-manifest.py --print-template > manifest.json
# 填入 A0–A3 登记值后：
python3 scripts/check-dropbear-pin-manifest.py manifest.json
```

判定词：`SC_IDENTITY_READY_RUNTIME_NOT_RUN`（身份齐全、
未运行）或 `SC_IDENTITY_READY_RUNTIME_ASSERTED`（批 A4 已跑）。
两者都只是 S-C 证据就绪，T5 关闭由集成线按 EK §6
（EQ-2/EQ-3 逻辑面 + S-C 身份）裁定，本校验器不宣称 T5。

### 批 A4（可选）：运行断言

qemu-aarch64 或原生 aarch64 上实跑 `-V`/`-h` 原文登记：
版本串须与 package.version 全等，`-h` 须含
`-D/-F/-E/-s/-g/-r/-p`。`strings` 找版本号不算断言
（EK §1.4），校验器对 not-run 形态强制清空运行字段，
防半真登记。登录矩阵复跑（SMK 关键用例）属 T5 执行批，
不在本流程内预跑。

### 批 A5（可选）：复现比对

aarch64 builder 上先 substitute 得产物，再
`nix build --rebuild --option substitute false --no-link "$REF"`；
逐位一致记 `bitwise-identical` + 证据日志哈希，
不一致记 `differs` 并停批（校验器拒绝 differs 的 manifest）。

## 3. 校验器（本线实现）

`../../scripts/check-dropbear-pin-manifest.py`（527 行，
SHA256 `8c09c117…beb7b`，纯标准库）：

- `--self-test`：18/18 通过（合成好 manifest、模板拒绝、
  11 类变异拒绝：错 rev、裸 attr 陷阱、旧版本、源码哈希
  不符、bundled 声明与 DT_NEEDED 矛盾、系统 libtomcrypt
  未打补丁、x86 ELF、interp 不在闭包、cache 签名未验证、
  rebuild differs、运行断言伪造、钥材料混入、未知键；
  合成 ELF 解析与 flake.lock 解析各验）。
- 严格 schema：未知键拒绝、类型逐项核、manifest 内出现
  私钥/公钥行形态即拒绝（只登记哈希与指纹）。
- `--inspect-output` / `--inspect-flake-lock` 只读生成
  manifest 片段，不执行被检二进制、不写仓内文件。

未接线说明：本线不改 `run-static-checks.py` 与共享看板；
校验器自测是否进静态回归由集成线定版。

## 4. 与 stage1 接线的关系

- 本流程只解决「最终件身份可核」，不解决 staging 组装：
  derivation 落地（W1/W3）、busybox 件、模块/固件闭包、
  唯一钥源注入仍按 STAGE1_WIRING 与 DE/DL 批次推进。
- 动态链接形态下，manifest 的 closure references 即
  staging 必须随行的 loader/libc（及 libtomcrypt 若系统库
  形态）清单来源；静态形态则 interp=null、needed 为空，
  校验器两种都接受但登记形态不可含糊。
- SMK-10（sk 钥）适用性与 pin 件 `DROPBEAR_SK_KEYS`
  开关面在批 A1 的 env/构建日志中登记，不预判。

## 5. 未关闭 / 停止条件

- 本机无 nix：批 A0–A5 全部未执行，pin 版本/开关/产物
  身份未求值，S-C 未关闭，T5 仍 `SMOKE_LOGIC_ONLY` 上限。
- 停止条件：版本 <2026.95；src 形态/哈希与 EQ-1 对账
  不清；bundled/system libtomcrypt 两判据皆不成立；
  cache 无签名或签名未经 Nix 验证；attr/system 非
  aarch64；rebuild differs；需真实钥才能继续。
  任一命中记 BLOCKED 并登记，不降级、不换源、不改 pin。
- 本流程不改变探针 NO-GO、L0 冻结、空钥 fail-closed、
  UNVERIFIED 禁刷；不产生设备动作授权。

## 6. 来源

- 仓内：EQ/EQ-1/EQ-2·3/EK/STAGE1_WIRING 四文（文首链）、
  `../../nixos/flake.nix` pin 原文、stage1 脚本 T6a 原文；
  本机工具在位情况为 2026-12-24 本线实查。
- nixpkgs dropbear 2026.94→2026.95 更新线索（2026-12-10）：
  https://github.com/NixOS/nixpkgs/pull/600132
  （经公开索引转述，pin 祖先关系未证，仅作 §0 线索登记）
- `nix derivation show` JSON 形态（outputs/env/urls 对账法）：
  https://nix.dev/manual/nix/2.19/command-ref/new-cli/nix3-derivation-show
- `nix path-info --json --sigs`（narHash/signatures 登记）：
  https://man.archlinux.org/man/nix3-path-info.1.en.raw
- binary cache 签名与受信公钥（cache.nixos.org-1）：
  https://wiki.nixos.org/w/index.php?title=Binary_Cache&direction=prev&oldid=21410
- `--rebuild`/`--check` 逐位复现语义：
  https://nix.dev/manual/nix/2.36/command-ref/nix-store/realise.html
