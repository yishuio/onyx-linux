# ONYX 双系统分区布局细化（独立 linux + ESP）

- 日期：2026-12-24（Asia/Shanghai）；并行线 G，**DESIGN ONLY / UNVERIFIED**。
- 性质：主机侧纸面设计。未接触设备、未 adb/fastboot、未改 GPT、
  未格式化、未刷写；本文不含分区/格式化/刷写命令，不给可照抄的
  偏移量或分区号。实施须 ☆ 破坏性全量备份门禁 + 用户单独授权。
- 依据：[RECOVERY_STATUS.md](../../RECOVERY_STATUS.md) §1/§2、
  [NIXOS_MINIMAL_DESIGN.md](../nixos/NIXOS_MINIMAL_DESIGN.md) §5、
  [THIRD_PARTY_ROM_REC_IMPACT.md](THIRD_PARTY_ROM_REC_IMPACT.md)、
  官方同版本 Fastboot 包离线 LP 元数据
  （`firmware/lp-metadata.json`、`firmware/PROVENANCE.md`，只读）。
- 证据等级：`已验证（本项目）`=交接只读采集或离线样本实测；
  `源码依据`/`理论兼容`=机制推导；`未知`=onyx 未实测。尺寸推荐
  均为设计取值，不是实测结论。

## 0. 定版摘要

长期形态维持既定选项 A：从 `userdata` 尾部划出独立 `linux`
（ext4）+ `linux-boot` ESP（FAT32），不放 `super`、不占 A/B 整槽、
不用 userdata 内文件镜像作 rootfs。本批细化尺寸与约束：

| 分区 | 设计尺寸 | 文件系统 | 说明 |
|---|---|---|---|
| `linux-boot`（ESP） | **推荐 1 GiB**（下限 512 MiB，上限 2 GiB） | FAT32 | systemd-boot/UKI/FD 副本/救援日志；不放密钥与敏感数据 |
| `linux` | **推荐 64 GiB**（L0 下限 32 GiB，桌面宽裕 96 GiB） | ext4（首选） | NixOS rootfs+/nix+/home 一体，generation 回滚在分区内 |
| `userdata`（缩后） | 约 479 − 65 ≈ **414 GiB**（推荐档） | f2fs+FBE（原样重建） | 仍须满足 COW 预留公式（§5），不是划完即可 |

三档对照（userdata 约 479 GiB 为交接记录近似值，`已验证（本项目）`
量级、精确值未知，缩后数值为估算）：

| 档位 | ESP + linux | userdata 余量（估） | 适用 |
|---|---|---|---|
| L0 最小 | 0.5 + 32 = 32.5 GiB | ≈446 GiB | SSH 最小系统验证期，桌面未定 |
| **推荐** | 1 + 64 = 65 GiB | ≈414 GiB | 最小系统→桌面同一布局，不二次划区 |
| 宽裕 | 2 + 96 = 98 GiB | ≈381 GiB | 桌面+多 generation+本地构建缓存 |

推荐档理由：划区是一次性破坏性操作（§4），为省 32 GiB 而在桌面
阶段二次划区，等于把清数据风险再冒一次；512 GB 机型上 65 GiB
约占 userdata 的 14%，Android 侧余量仍远超 COW 预留需求量级
（§5，阈值本身仍未知）。

## 1. 输入事实与一处离线新证据

| 输入 | 值 | 等级 |
|---|---|---|
| 存储 / RAM | 512 GB / 16 GB；userdata 约 479 GiB f2fs，`/data` 经 dm 映射 | 已验证（本项目，交接） |
| A/B 与 Virtual A/B | 两槽、当前 `_a`；userspace snapshots + compression 开 | 已验证（本项目，交接） |
| dm-swapfile | 6 GiB，位于 userdata 空间内 | 已验证（本项目，交接） |
| `metadata` 分区 | f2fs，独立物理分区（FBE/快照状态相关） | 已验证（本项目，交接）；内容细节未知 |
| boot 分区 | 96 MiB；官方包 boot.img 100,663,296 B，原厂内核 36,387,328 B | 已验证（本项目，离线样本） |
| FD 尺寸 | 3 MiB（3,145,728 B） | 已验证（本项目，构建产物） |
| GPT 精确布局 | userdata 是否为所在 LUN 最后一区、空闲表项数、备份 GPT 位置 | **未知**（无新采集 GPT 快照） |
| FBE 形态细节 | Android 16 默认 FBE+metadata 加密为常识级推导 | 理论兼容，onyx 实测未知 |
| COW 峰值/OTA 写入集 | L-009 / L-006 | 未知 |

**super 尺寸矛盾的离线新证据（只记录，不改旧结论）**：官方
OS3.0.303.0.WOLCNXM 包内 super sparse 还原 raw 为
11,811,160,064 B（恰 11.0 GiB），LP 元数据组
`qti_dynamic_partitions_a/b` maximum_size 各 11,800,674,304 B
（≈10.99 GiB），A 槽 8 个逻辑分区尺寸求和 10,229,096,448 B
（≈9.53 GiB），B 槽全 0。这与交接记录的 `sda33`
11,534,336 KiB（11.0 GiB）一致，但与同批记录的 lpdump
8,053,063,680 B（7.5 GiB）及「A 槽已用 7612.91/7680 MiB」
互相矛盾——后者量级小于官方包 A 槽逻辑分区求和，不可能同时
成立。推论（理论兼容）：物理 super 大概率为 11.0 GiB，lpdump
一值疑为误读或口径不同；但设备侧 GPT 未实测，R-004 不关闭。
**不改变布局结论**：即便 super 组内有约 1.46 GiB 未分配量级，
OTA 重建 super 仍会覆盖其中逻辑分区，选项 C（super 内放
Linux）维持否决；该余量不得计入 Linux 可用空间。

## 2. 拓扑设计

```text
... Android 物理分区（不动） ... | metadata（不动） | super（不动）
| userdata（缩容重建，f2fs+FBE） | linux（ext4） | linux-boot ESP（FAT32） | 备份GPT/对齐保留 |
```

- 顺序取 `userdata | linux | ESP`：ESP 固定小尺寸置于尾部，
  `linux` 与 userdata 相邻；将来若评审扩容 linux，只能向
  userdata 方向（再次破坏性操作），不预设无痛扩容。UEFI 按
  GPT 分区类型 GUID 识别 ESP，位置不影响识别（理论兼容）。
- 对齐：分区边界按 1 MiB 对齐设计（UFS 逻辑块与 GPT 惯例的
  保守取值，理论兼容）；尾部必须保留备份 GPT 与对齐空间，
  userdata 是否为 LUN 末区未知（§1），实施前 GPT 快照是硬门禁，
  若 userdata 非末区或空闲表项不足，本拓扑须重审而非硬套。
- 标识：ESP 用标准 EFI System Partition 类型 GUID；`linux`
  用 Linux filesystem 类型 GUID；两者各有独立 unique GUID，
  名称 `linux-boot` / `linux`。rootfs 定位用文件系统 UUID/
  PARTUUID，禁止写死分区号（既定规则）。
- 不新增 swap 分区：16 GB RAM 下首发用 zram（设计取值）；
  hibernation 明确排除（与双系统/加密/快照叠加风险不成比例）。
- 不动 `metadata`、`persist`、校准/基带分区；Linux 侧对
  Android 分区默认不挂载，`persist` 如需只读亦须单独评审。

## 3. ESP 尺寸推导（1 GiB）

ESP 内容清单与量级（内核为离线实测，其余为场景估算）：

| 内容 | 量级 | 依据 |
|---|---|---|
| systemd-boot 本体+配置 | <10 MiB | 理论兼容（上游量级） |
| 每 generation UKI（内核+initrd+cmdline） | 80–160 MiB 场景 | 内核 36.4 MB 实测；initrd 未构建，未知 |
| 保留 generation 数 | 3（当前+上一+救援） | 设计取值 |
| UEFI FD 副本（若将来落盘） | 3 MiB/份 | 已验证（本项目） |
| 救援日志/标记文件 | 预留 64 MiB | 设计取值 |

3 × 160 + 64 ≈ 544 MiB 已超 512 MiB 下限档，故下限档只够
2 个大 initrd generation；1 GiB 可容 3 个上限场景并留余量，
2 GiB 仅在 initrd 实测超预期或保留 4+ generation 时才需要。
FAT32 无权限模型：ESP 只放可公开的启动载荷与日志，
**禁止放 SSH 私钥、LUKS 密钥、备份口令**；UKI 签名/校验
策略与 AVB 关系未定，属启动链评审项，不在本文定版。

## 4. linux 尺寸推导（64 GiB）与文件系统

NixOS 闭包体积未实测（nix 环境缺失、未构建，BLOCKED 既有
记录），以下为场景预算而非承诺：

| 组成 | L0 32 GiB | 推荐 64 GiB | 宽裕 96 GiB |
|---|---|---|---|
| 系统闭包（最小→桌面） | 2–6 GiB | 6–20 GiB | 20–35 GiB |
| 多 generation 增量（硬链接去重后） | 2–5 | 5–15 | 10–25 |
| vendor 模块/固件副本、日志 | 1–3 | 2–5 | 3–8 |
| /home 与用户数据 | 5–10 | 10–20 | 20–40 |
| 构建缓存/临时（可清） | 0–5 | 0–10 | 0–20 |
| 文件系统保留与碎片余量 | ≥10% | ≥10% | ≥10% |

- 文件系统首选 ext4：fsck/救援工具链成熟、Nix store 硬链接
  语义无特殊约束；btrfs 子卷快照与 generation 功能重叠且
  引入另一套 COW 语义，列备选不首发；f2fs 与 Android 侧
  一致但桌面救援生态弱于 ext4，不首选（均为理论兼容级判断）。
- 加密：首发不预设 LUKS（密钥保管/救援/双系统解锁体验均
  未评审）；若将来启用，须在划区前定版——事后加密等于
  重建分区。ESP 永不加密（UEFI 需直接读）。
- generation 保留策略与分区尺寸绑定：保留数×增量超预算时
  先删旧 generation，不靠扩分区解决（设计规则）。

## 5. COW 约束（Virtual A/B 快照）

机制（理论兼容，Android 通用行为；onyx 峰值未知 L-009）：
OTA 期间 userspace snapshot 的 COW 设备建在 userdata 空间，
compression 开启只降低占用、不消除峰值；快照合并完成前
userdata 处于特殊状态。划区缩小 userdata 后，COW 可用空间
= 缩后 userdata 空闲 − 用户数据 − 6 GiB swapfile − Android
低存储保留。设计规则：

1. **预留公式（门禁形式，数值待实测填充）**：
   OTA 开始时 userdata 空闲 ≥ COW 峰值实测值 × 安全系数
   （设计取 1.5）+ swapfile 6 GiB + 用户数据增长余量。
   在 L-009 实测前，任何「预留 X GiB 足够」的说法都不成立；
   规划参考量级可暂按 32/48/64 GiB 三档做敏感性分析，
   明确标注为假设、不得写入实施依据。
2. 划区时机：无待合并快照、无进行中 OTA、槽位状态已记录；
   快照未合并时禁止动 userdata/GPT（状态在 metadata，
   与分区布局耦合，未知细节按最坏假设）。
3. OTA 后顺序维持既定规则：先验 Android 正常与快照合并
   完成，再验 Linux 启动路径，最后才允许下一次更新/探针。
4. 第三方 ROM 的 format data 会重置快照/COW 状态并使备份集
   失效（既有结论）；若先刷第三方再划区，COW 基线按新系统
   重新实测，本文公式不变、参数重采。

## 6. FBE 约束

- 结构性事实（理论兼容+既有否决结论）：userdata 文件级加密
  密钥在 TEE/keymaster 体系内，Linux 侧无合法取钥路径且
  不应绕过；`metadata` 分区承载 metadata 加密与快照等状态。
  因此：Linux 不挂载 userdata/metadata；选项 B（文件镜像
  rootfs）维持否决；裸 userdata 镜像不作备份（既有规则）。
- **缩容的真实形态**：f2fs 在线/离线缩容在 Android userdata
  上的可行性未证（未知），设计按最坏情况假设——划区 =
  userdata 格式化重建（FBE 密钥轮换、凭据重录入、应用数据
  靠文件级备份还原），不承诺保数据缩容。任何「无损缩容」
  主张须先有独立实证才可改此假设。
- 数据交换通道（设计）：网络传输、Android 侧主动导出到
  非敏感中转、USB 大容量/文件传输；ESP 只作小文件非敏感
  中转（FAT32 无权限，§3）。禁止把共享目录设在 userdata
  明文区或要求 DFE 关加密来迁就 Linux。
- 第三方 ROM/DFE 会改变加密形态（既有分析）：刷前离线记录
  原厂 vbmeta/加密形态，刷后重新登记；Linux 布局不依赖
  userdata 是否加密——这是独立分区方案相对文件镜像的核心
  优势，第三方路径下依然成立。

## 7. 与 OTA / 官方恢复 / 第三方 ROM 的相互作用

| 事件 | 对 linux+ESP 的影响（等级） | 设计对策 |
|---|---|---|
| HyperOS OTA | 独立分区不在写入集内（理论兼容，L-006 未解）；B 槽载荷被覆盖（既定） | OTA 写入清单离线解析为实施前置；Linux 载荷不放 B 槽 |
| 官方 Fastboot 线刷恢复 | 大概率按原厂布局重建 userdata/GPT 相关区域，linux+ESP 被抹除（理论兼容，未实证） | ESP 内容+布局记录（尺寸/GUID/UUID）离线副本；恢复预期写明「回原厂=失去 Linux 分区，靠备份重建」 |
| 第三方 ROM 安装/OTA | format data 清 userdata；安装器对自定义 GPT 的校验行为未知 | 划区时机在刷第三方之前定版（既有结论）；刷后先验 GPT/分区未被动再启动 Linux |
| 第三方 REC | 仅辅助；其分区工具不得作为划区执行路径 | 划区执行方式单独评审授权，不借 REC 顺手操作 |
| NixOS generation 更新 | 只动 linux 分区内与 ESP 的 UKI 条目 | 与 HyperOS OTA 解耦（既定）；ESP 条目保留上一 generation 可选 |

## 8. 实施前门禁（PL 清单，全部满足才可评审实施）

| # | 门禁 | 状态 |
|---|---|---|
| PL-01 | ☆ 破坏性全量备份（双槽启动链、persist/modemst 加密异地、userdata 文件级全量、异地快照） | 未满足（RECOVERY_STATUS §4） |
| PL-02 | GPT 只读快照：userdata 位置/空闲表项/备份 GPT/LUN 归属实测，R-004 关闭 | 未满足 |
| PL-03 | COW 峰值实测或 OTA 包离线估算，L-009 关闭，§5 公式参数落值 | 未满足 |
| PL-04 | OTA 写入清单离线解析，L-006 关闭 | 未满足 |
| PL-05 | FBE 形态实测确认；按格式化重建假设完成数据还原演练（纸面+文件级） | 未满足 |
| PL-06 | NixOS 闭包/initrd 实测体积，§3/§4 场景预算换实测值 | 未满足（nix 环境 BLOCKED） |
| PL-07 | 恢复骨干成立（官方包已在手为文件级就绪；通道/ARB 设备侧未核） | 部分 |
| PL-08 | 第三方 ROM/REC 先后顺序决策（划区在刷第三方前定版） | 待用户决策 |
| PL-09 | 用户对 GPT 修改单独授权（尺寸档位一并确认） | 未授权 |

## 9. 未知项与下一步（主机侧优先）

1. L-006：以在手官方包为样本离线解析 OTA/线刷写入集与
   userdata 处理方式（只读，不运行包内脚本）——可主机侧先行。
2. super 矛盾：等 GPT 只读采集授权后与 §1 离线证据对账，
   关闭 R-004；在此之前布局计算只用 userdata 约数并标注估算。
3. nix 环境就绪后实测最小闭包与 initrd 体积，回填 §3/§4。
4. COW 参数：OTA 包大小与快照估算的离线方法调研（不触发
   真机 OTA）。

## 10. 红线复述

- 本文不授权划区/格式化/刷写/切槽；GPT 修改逐项单独授权。
- 不放 super、不占整槽、不挂载 userdata/metadata、不为
  Linux 关 FBE/AVB、不重锁、不把第三方 REC 当恢复或划区工具。
- 尺寸为设计取值：initrd/闭包/COW 三个实测值落地前，
  不得把推荐档写成已验证布局。
