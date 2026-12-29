# ONYX-LINUX：签名三选一决策材料更新 OE（2026-12-24，主机侧）

- 范围：依据 NZ 交集实证更新签名三选一的代价核算，给推荐与代价，
  **不代选**。未碰设备、未改共享看板、未应用 patch、未重签任何模块。
- 依据：[PROTECTED_INTERSECTION_NZ_2026-12-24.md](PROTECTED_INTERSECTION_NZ_2026-12-24.md)
  （protected 506 / unprotected 8858，两变体逐字节相同）、
  [PROTECTED_SIGNING_2026-12-24.md](PROTECTED_SIGNING_2026-12-24.md)
  （system_dlkm 96/96 一次性密钥签名、vendor 829 全 unsigned）。
- 证据等级：离线样本 + 候选构建产物静态求交；运行时拒载/taint/日志
  未验，探针 NO-GO、产物 UNVERIFIED 禁刷不变。本材料不定版、
  不构成 DECISION_LOG 记录，用户选定后须另行显式登记。

## 1. NZ 之后的新事实（决策输入变化）

决策队列①此前等的是「两表交集数字」，现已齐备，三点改变了代价结构：

1. **vendor 面零命中**：protected ∩ 4189 unsigned 导出 = **0**。
   cfg80211/mac80211 等 vendor unsigned 模块不会因导出保护被拒。
   旧材料中「(c) 重签不解决 unsigned vendor 导出命中」的保留项
   就此消解——该面不存在。
2. **340 命中全部集中在降级面**：protected ∩ 351 降级 signed = **340**，
   涉及 30 个 system_dlkm 模块（bluetooth 54、can-dev 34、kunit 32、
   usbnet 32、virtio_pci_modern_dev 18、l2tp_core 17、ieee802154 16、
   rfkill 15、ppp_generic 11、usbserial 11、virtio_pci_legacy_dev 11、
   btbcm 8、mac802154 8、ptp 8、mii 7、6lowpan 6、9pnet 6、slhc 6、
   wwan 6、btqca 5、can 5、pppox 5、cdc_ether 4、tipc 4、hci_uart 3、
   pps_core 3、libarc4 2、r8152 1、regmap-ram 1、regmap-raw-ram 1）；
   唯一不命中的有导出 signed 模块是 zsmalloc（11 个 `zs_*` 不在表内）。
3. **22 个导入面全部是 signed 导入方**：3905 required 中 3883 在
   unprotected 表内，余 22 个的导入方全部为 signed 模块
   （18 个属 `*_test` 测试模块；非测试为 bluetooth 的
   `device_find_any_child`、9pnet_fd 的 `kernel_read`/`kernel_write`、
   rtl8150 的 `usb_check_int_endpoints`）。vendor unsigned 导入全覆盖。

即：**无论选哪一项，vendor 驱动链（L0 的 UFS/USB gadget/充电等
vendor 模块面）都不受签名门影响**；三选一的全部代价只落在
system_dlkm 96 个模块的身份处置上。

## 2. 三选一逐项代价

### (a) 保留 protected 表（原厂 system_dlkm 原样加载被拒 30 个）

- 机制：不改构建、不改二进制。换钥后 96 个 system_dlkm 降级为
  unsigned，其中 30 个导出 protected 符号者加载时 -EACCES
  （`exports protected symbol`）；另有导入侧 22 符号面
  （`Protected symbol: … (err -13)`），主要波及测试模块与
  bluetooth/9pnet_fd/rtl8150。
- 功能代价：30 个模块不可原样加载。按 L0 冻结口径核对，
  命中清单以蓝牙（bluetooth/btbcm/btqca/hci_uart，L2 OUT）、
  CAN/802.15.4/TIPC/PPP/L2TP/9p（非 L0）、kunit（测试）、
  USB 网卡/串口（usbnet/cdc_ether/r8152/usbserial，非 gadget 面）、
  virtio_pci（非设备面）为主，**L0 IN 面（UFS、USB gadget+SSH、
  充电遥测、按键、framebuffer、静音功放）无一依赖这 30 个原样加载**。
  例外须登记：rfkill（15）与 libarc4（2）是 unsigned→signed 仅有的
  14 边/10 符号提供方（PROTECTED_SIGNING §5）；rfkill 被拒会使
  依赖它的 vendor cfg80211 链在 L1 WiFi 阶段断裂，libarc4 同理
  影响其 2 符号导入方。候选自建模块已导出 266 个 protected 符号
  （27 个提供方模块，候选密钥签名为 signed 身份），替代路径存在，
  但「候选 rfkill/libarc4/bluetooth 等替代件是否已在候选 config
  中启用并产出」NZ 未逐项核对，选 (a) 后须补这一核查，
  不能预设替代齐备。
- 安全：三项中最高。防冒充导出保护与导入保护完整保留，
  与原厂口径一致。
- 工程/维护：零构建改动、零二进制改动；代价转为「维护一份
  30 模块拒载清单 + 按需启用候选替代模块」的长期清单管理。
  OTA/换样本后须重跑 NZ 交集（脚本已备）。
- 可逆性：完全可逆，随时可改选 (b)/(c)，无沉没改动。

### (b) 清空 protected 清单（只关导出保护，22 导入面仍在）

- 机制：构建时移除/清空 `android/abi_gki_protected_exports_aarch64`
  生成面。340 导出面消失，30 个模块可原样加载（导出侧）；
  但两道检查共用 `NR_UNPROTECTED_SYMBOLS != 0` 总开关
  （NZ §2），只清 protected 不动 unprotected（8858）时
  **导入保护仍启用，22 个导入面原样保留**——bluetooth 仍会因
  `device_find_any_child` 导入被拒，9pnet_fd/rtl8150 同理，
  测试模块 18 个面亦在。即 (b) 单独实施**不恢复完整蓝牙链**，
  这是 NZ 之前材料未量化、现须明示的一点。
  若连 unprotected 一并清空，则两道检查整体关闭，
  安全含义显著大于 (b) 本身，须作为独立决定明示，
  不得混在 (b) 里默认带过。
- 功能代价：30 模块导出侧全恢复（含 rfkill/libarc4，
  L1 WiFi 依赖面随之恢复）；残余 22 导入面如上。
- 安全：主动关闭防 vendor 冒充 GKI 导出的保护层。
  本机单用户、模块来源为原厂样本时实际风险低，
  但与原厂安全口径的偏离须显式记录（R-064）。
- 工程/维护：构建侧一处清单改动，每次换 baseline 须重申；
  与社区自建 GKI 通行做法一致，资料多。
- 可逆性：构建可逆；已产出镜像的口径随镜像走，
  改回 (a) 须重构建。

### (c) 候选密钥重签 system_dlkm（340+22 同时消失）

- 机制：用候选构建密钥对 96 个 system_dlkm 模块重签，
  恢复 signed 身份。导出保护只查 `!sig_ok` 模块，
  导入保护对 signed 模块放行，故 **340 导出面与 22 导入面
  同时消失**，三项中唯一全恢复。vendor 面本就零命中，不受影响。
- 功能代价：无。96 模块全部原样功能加载，含蓝牙全链与测试模块。
- 安全：保护机制完整保留；但信任根变为本机候选密钥，
  密钥保管即成为新的安全面——密钥泄漏等于可签任意模块
  获得 signed 身份。候选密钥若为每次构建自动生成，
  重签须与构建绑定成流水线；若固定密钥，须定保管方式。
- 工程/维护：三项中最高。须建重签流水线：剥离原 PKCS#7 签名尾
  （96 条 `sig_len=681` B，格式已实测）、以候选密钥重签、
  逐件哈希登记（重签件与原厂件哈希必然不同，证据链须双登记）、
  换样本/OTA/换密钥后全量重做。改动专有二进制，
  **仅本机使用、不得分发**，研究包/备份口径须排除重签件。
  sign-file 工具可用性与剥离-重签往返完整性尚未实测，
  选 (c) 后须先做主机侧合成/样本往返验证，不得直接产出
  探针镜像构成件。
- 可逆性：原厂件保留不动时可逆（重签件为派生副本）；
  流水线与登记成本为沉没成本。

## 3. 对照表

| 维度 | (a) 保留 | (b) 清 protected | (c) 重签 |
|---|---|---|---|
| 340 导出面 | 30 模块拒载 | 消失 | 消失 |
| 22 导入面 | 保留（测试+bt/9p/rtl8150） | **保留（同左）** | 消失 |
| vendor 面 | 零命中，不受影响 | 同左 | 同左 |
| L0 影响 | 无（命中清单不在 L0 IN 面） | 无 | 无 |
| L1/L2 影响 | rfkill/libarc4 须候选替代；蓝牙原样不可用 | rfkill 恢复；蓝牙仍卡 1 导入符号 | 全恢复 |
| 安全口径 | 与原厂一致 | 关闭防冒充层（须明示） | 机制保留，信任根转本机密钥 |
| 工程成本 | 清单管理 + 替代核查 | 构建一处改动 | 重签流水线 + 密钥保管 + 双登记 |
| 二进制改动 | 无 | 无 | 改 96 件专有二进制（本机专用） |
| 可逆性 | 完全 | 重构建 | 保留原件则可逆 |

## 4. 推荐（不代选）

**推荐分阶段：探针/L0 阶段选 (a)，L1/L2 启用前再在 (b)/(c) 间定版，
且届时优先评估 (c)。** 理由：

1. NZ 已证 vendor 面零命中、340 命中清单不在 L0 IN 面，
   (a) 对探针与 L0 的功能代价为零，同时保留与原厂一致的
   安全口径、零二进制改动、完全可逆——在探针尚 NO-GO、
   运行时拒载未验的阶段，没有理由先付 (b) 的安全偏离
   或 (c) 的流水线成本。
2. (b) 的性价比被 22 导入面削弱：它付了关闭保护层的安全代价，
   却不恢复蓝牙全链（仍卡 `device_find_any_child`）。
   若目标是 L2 蓝牙可用，(b) 单独不够，还须连带决定
   unprotected 清空与否，决定面反而扩大。
3. (c) 是唯一全恢复且不关保护机制的选项，代价集中在
   工程与密钥保管，适合在 L1（rfkill/WiFi）或 L2（蓝牙）
   真正排期时一次性投入；届时先做 sign-file 往返验证
   再定版。选 (a) 期间须补的候选替代核查
   （rfkill/libarc4 替代件是否产出）同时也是 (c) 评估的输入，
   不浪费。

若用户倾向一步到位：选 (c) 的功能完整性最高，
选 (b) 的工程成本最低但须接受 22 导入面与保护层关闭两项明示；
选 (a) 为长期形态亦成立，前提是接受 30 模块拒载清单
与候选替代维护。**以上均为推荐，最终由用户选定并登记
DECISION_LOG 后生效；未选定前维持现状口径：
三选一未定版、不得默认，候选产物 UNVERIFIED。**

## 5. 选定后的落地清单（供登记时引用）

- 选 (a)：登记 30 模块拒载清单为预期行为（探针日志出现
  `exports protected symbol` 不判失败）；补候选替代件核查
  （rfkill/libarc4/bluetooth/btqca/hci_uart 是否在候选
  config 启用）；NZ 脚本纳入换样本复跑清单。
- 选 (b)：登记保护层关闭的明示决定（R-064 残余更新）；
  构建改动独立 patch 保存并说明 diff；明示 unprotected
  是否保留（保留则 22 面为预期拒载，清空则为独立决定）；
  重构建后复跑 NZ 确认 protected 表为 0、unprotected 口径如登记。
- 选 (c)：先主机侧验证剥离-重签往返（样本件、哈希双登记、
  sign-file 来源/版本）；定密钥生成与保管方式；
  重签件标记本机专用、排除出研究包与分发；
  换样本/OTA 重做流程入册。

## 6. 边界

- 本材料不关闭 KMI 门：候选 symvers 另有 5 个 icc 符号
  CRC mismatch（NZ §8），与签名三选一独立，须另行归因。
- R-064 残余维持「三选一未定版 + 运行时未验」；
  本材料只更新决策输入，不改变残余等级。
- 运行时拒载/taint/日志行为、候选替代件齐备度、
  sign-file 往返完整性均未实测，不得据本材料预称。
- 索引/回归接线/研究包登记待集成线。
