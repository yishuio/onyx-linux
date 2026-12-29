# ONYX dtbo reserved-memory 补扫（离线样本）

> 并行 CY，2026-12-24。主机侧只读，未碰设备/共享看板，未改历史文档。本文关闭 [RESERVED_MEM_2026-12-24.md](RESERVED_MEM_2026-12-24.md)（BF）§4/§7 的「dtbo 全 fragment reserved 专项扫描」缺口；证据等级：同版本官方样本 `OS3.0.303.0.WOLCNXM` dtbo 离线解析，U1 本机等同未证，运行时 FDT（ABL 合并后）未采集，Linux 功能验证为零。

## 1. 来源与方法

- `dtbo.img` 18,874,368 B，SHA256 `d46764e47e28fc0ab3b63879abaae93979a741fa4ef2e0164d868968dc3a952b`，与 [DTBO_PANEL_TOUCH_2026-12-24.md](DTBO_PANEL_TOUCH_2026-12-24.md) §1 登记一致；仅从已核验 Fastboot 包选择性解出到临时目录，不打包、不分发。唯一 overlay 440,076 B，SHA256 `fd7c8a4c61a07dd101d5a1d8ddd00290f0c03867bf51c0b9304d49344cf1d70b`，1682 节点、142 个 fragment。
- 可复现：`scripts/parse-dtbo-reserved.py <dtbo.img>`（标准库自写 FDT 解析，SHA256 `717dd11837270c8cbde7aa9331ef4c7b738e1502f894fc5bf49426d3bc9bb953`）。扫描面四重：① 全部 142 个 fragment 的 target 标签经 `__fixups__` 逐一解析（142/142 有 target，无一遗漏）；② 节点名含 `reserved/splash/ramoops/*_region` 的全树扫；③ 全部 `memory-region` 属性；④ FDT memory reserve map + strings 块扫。target 为 `reserved_memory` 或 `*_mem` 标签的 fragment，其 overlay 直属属性（改写 target 节点本身）与全部子节点（不限名）整段导出，防 `shm@…` 类异名漏检。
- 基底对照为 BF 表（vendor_boot 双 FDT reserved-memory 逐项一致）；基底 `__symbols__` 已复核：`reserved_memory=/reserved-memory`、`qseecom_ta_mem=/reserved-memory/qseecom_ta_region`、`oem_vm_mem=/reserved-memory/oem_vm_region@f7c00000`（双 FDT 相同）。

## 2. 全扫结论：只有三个 fragment 动 reserved-memory

142 个 fragment 中，target 为 `reserved_memory` 的只有 **fragment@34 与 fragment@111**；target 为 reserved-memory 子节点标签的只有 **fragment@31**（`qseecom_ta_mem`）。其余 `*_mem` 标签是假阳性：`ufsphy_mem`/`ufshc_mem` 是 UFS MMIO 节点标签（fragment@15/@16 只改 compatible/供电/status），`wlan_msa_mem`/`vm_comm_mem` 只是 phandle 引用 fixup（§3.4），均不注入/改写保留区。节点名扫只命中 3 个节点（§3.1/§3.3），strings 扫只有 `qcom,gpios-reserved`、`reserved_memory`、`splash_memory` 三串，**dtbo 内无 ramoops 节点/字符串**（与 BF §4 一致，ramoops 只在基底 `0xa3500000+4 MiB`）。FDT memory reserve map 为空。

### 2.1 fragment@34 → `reserved_memory`：oem_vm 缩容 + 新增 shm

| 节点 | dtbo 注入 | 与基底关系 |
|---|---|---|
| `oem_vm_region@f7c00000` | `reg <0 0xf7c00000 0 0x3800000>`（56 MiB），phandle `0x12`，无其他属性 | 同名合并：基底 `reg` 76 MiB（`0x4c00000`）被 **56 MiB 覆盖**；基底的 `compatible=shared-dma-pool`、`reusable`、`alignment <0 0x400000>` 在 overlay 未提及，按 overlay 合并语义保留（合并后形态为推论，运行时未测） |
| `shm@fb400000` | `reg <0 0xfb400000 0 0x400000>`（4 MiB），`no-map`，`gunyah-label <3>`，phandle `0x13`；`__symbols__` 名 `oem_vm_shm` | **基底没有的新增保留区**，恰接在缩容后 oem_vm 结束处（`0xf7c00000+56 MiB=0xfb400000`） |

引用侧互证（fragment@35，target `soc`）：`gh-secure-vm-loader@1` 的 `memory-region=<0x12 0xffffffff>`，第二格经 `vm_comm_mem` fixup 指向基底 `vm_comm_mem_region`；`mitee-oemvm`（`xiaomi,mitee-hlos-ipc`）的 `shared-buffer=<0x13>` 即 shm，`gunyah-shm-label <3>` 与 shm 的 `gunyah-label <3>` 对应。dtbo 全树 `memory-region` 属性仅此一处（+其 `__local_fixups__` 镜像）。

### 2.2 fragment@31 → `qseecom_ta_mem`：动态池扩容 20→200 MiB

overlay 直属属性只有 `size=<0 0xc800000>`（**200 MiB**），即把基底 `qseecom_ta_region` 的 `size` 由 20 MiB（`0x1400000`）改写为 200 MiB；基底的 `compatible=shared-dma-pool`、`alloc-ranges <0 0 0 0xffffffff>`（<4 GiB）、`reusable`、`alignment 4 MiB` 未被 overlay 提及，按合并语义保留。**这是 BF 动态池表（§3）的一处实质修正**：合并后动态池合计约 416−20+200=**596 MiB**（BF 口径约数）。落位仍由内核分配器运行时决定，UEFI 内存图不得预标死（BF §3 纪律不变）；200 MiB 池对 <4 GiB 可用内存的挤压须在探针内存图核对时显式登记，不得按 BF 旧表估算余量。

### 2.3 fragment@111 → `reserved_memory`：splash；fragment@110 不是保留区

| 节点 | fragment / target | 属性 |
|---|---|---|
| `splash_region` | @111 → `reserved_memory` | `label="cont_splash_region"`，`reg <0 0xfc800000 0 0x2b00000>`（43 MiB），phandle `0x196`；**无 `no-map`、无 `reusable`、无 compatible**；`__symbols__` 名 `splash_memory` |
| `disp_rdump_region@FC800000` | @110 → **`soc`**（非 reserved-memory） | `label="disp_rdump_region"`，`reg <0xfc800000 0x800000>`（8 MiB，soc 的 1+1 cell 口径），phandle `0x195`，与 `qcom,wb-display@1/@2` 同 fragment；`__symbols__` 名 `disp_rdump_memory` |

BF §4 的 splash/rdump 同址重叠口径据此收窄：rdump 节点挂在 `/soc` 下、**不是 reserved-memory 子节点**，不经 reserved-memory 分配器再保留一份；它是对 splash 区前 8 MiB 的 soc 侧别名/声明（用途推论，未证）。两节点 phandle 在 dtbo 内均无引用者。splash 本体是 reserved-memory 子节点但无 `no-map`——内核是否按普通 reserved 区保留、UEFI 内存图 `Display_Reserved 0xfc800000+43 MiB`（Reserv）与之一致性，仍属探针内存图门禁（BF §5/R-055），本文不升级结论。旧文「cont_splash_region」是 label 而非节点名，节点名是 `splash_region`，引用时勿混。

## 3. 合并后布局复核（静态算术）

`trust_ui_vm 0xf3800000+68 MiB` → `oem_vm 0xf7c00000+56 MiB` → `shm 0xfb400000+4 MiB`（结束 `0xfb800000`）→ 16 MiB 空档 → `splash 0xfc800000+43 MiB`（结束 `0xff300000`）→ 5 MiB 空档 → `llcc_lpi 0xff800000+6 MiB`。链条连续无重叠；基底 oem_vm 的 76 MiB 恰被 dtbo 拆成 56+4+16（oem/shm/空档），布局意图自洽。合并后固定 reg 区由 BF 的 44 项变为 **46 项**（+shm、+splash；oem 同名不增项），合计约 637.3−20+4+43=**664.3 MiB**（BF 约数口径）；rdump 不计入（非 reserved-memory 子节点）。与 UEFI 静态区（FD/Kernel/Heap 等，BF §5）的新增对照：shm/splash 均在 `0xfb400000` 以上，与 FD 区（`0xa7000000` 起）、Kernel 区、记录 initrd 无交叠；唯一同址仍是 splash 与静态表 `Display_Reserved`（同区两名，互证非冲突）。

## 4. 对既有结论的影响

- **BF §7 第一项关闭**：dtbo 全 fragment reserved 扫描完成，除 §2 三个 fragment 外无其他 reserved 注入/改写（142/142 target 解析为据）。BF 表引用时须叠加本文三处修正：oem_vm 56 MiB（非 76）、新增 shm 4 MiB no-map、qseecom_ta 池 200 MiB（非 20）、splash 43 MiB 入表、rdump 非保留区。
- **RAMOOPS R-1**：基底+dtbo 两半均已离线产出，R-1 的离线部分可关闭；ramoops 子属性、pstore 实测、stage-1 清单 diff（R-5）仍开，探针 NO-GO 不变。
- **ADSP_CHAIN 保留区缺口**：overlay 增量一侧关闭（ADSP/modem 相关区 dtbo 未动）；运行时落位与 ABL 改写仍开。
- **OEM VM / Gunyah**：oem_vm 池缩容与 shm 新增说明 OEM VM 内存形态由 dtbo 定版，DT 透传若丢 overlay 合并，oem_vm 会回到 76 MiB 且 shm/mitee 通道消失——overlay 合并完整性（桌面 G1 同源）新增一个可机检判据：stage-1 `/proc/device-tree/reserved-memory` 应含 `shm@fb400000`、`splash_region`，且 `oem_vm_region` reg 大小为 `0x3800000`、`qseecom_ta_region` size 为 `0xc800000`。

## 5. 未关闭

- [ ] 运行时 FDT reserved-memory 与「BF 基底表 + 本文 dtbo 修正」diff（探针 stage-1，含 ABL 注入/改写；判据见 §4 末项）。
- [ ] overlay 合并后 oem_vm/qseecom_ta 保留属性（compatible/reusable/alignment/alloc-ranges）确如合并语义保留的运行时实证。
- [ ] qseecom_ta 200 MiB 动态池运行时落位与 <4 GiB 内存余量、EFI 内存图 Reserved 标记一致性。
- [ ] splash 无 `no-map` 的内核保留行为与 rdump 别名的实际消费者（dtbo 内无引用者，消费者在 ABL/厂商驱动侧，未证）。
- [ ] shm/gunyah-label 3 与 mitee 通道的 Linux 侧处置（L0 OUT 不变，区存在不证明可用）。

## 6. 机检判据登记（EG 追加，2026-12-24）

> 本节 append-only，§1–§5 历史正文未改写；§1 登记的脚本哈希
> `717dd118…` 为 CY 时点版本，EG 扩展后脚本现行哈希见下。

CY §2–§4 结论已登记为机检判据，执行形态（主机侧只读，
dtbo.img 须自已核验官方包选择性解出、不打包不分发）：

```sh
python3 scripts/parse-dtbo-reserved.py --check-criteria <dtbo.img>
# rc=0 且 verdict=PASS_CRITERIA_STATIC_ONLY 才记判据全过
python3 scripts/parse-dtbo-reserved.py --self-test   # 合成夹具，进回归
```

判据共 14 项，逐项输出 `name/ok/detail`：

- **样本同一性 2 项**：dtbo.img 18,874,368 B + SHA256
  `d46764e4…`；单 overlay 440,076 B + SHA256 `fd7c8a4c…`、
  1682 节点、142 fragment。异版 dtbo 必须在此 FAIL，
  不得静默继承 CY 布局结论。
- **覆盖/目标 3 项**：142/142 fragment target 可解析；
  `reserved_memory` 目标恰为 {@34,@111}；
  `qseecom_ta_mem` 目标恰为 {@31}。
- **三处修正 4 项**：@31 overlay `size=0xc800000`
  （200 MiB）；@34 `oem_vm_region@f7c00000` reg
  56 MiB；@34 `shm@fb400000` reg 4 MiB + `no-map` +
  `gunyah-label <3>`；@111 `splash_region` reg 43 MiB +
  label `cont_splash_region` + 无
  `no-map`/`reusable`/`compatible`。
- **负对照/缺席 3 项**：@110 rdump 挂 `soc` 且不在
  reserved 目标集；dtbo 无 ramoops 节点/字符串；
  FDT reserve map 为空。
- **引用/布局 2 项**：`gh-secure-vm-loader` 存在
  `memory-region` 引用；oem→shm→splash 地址链
  （oem 结束=shm 起始、shm 结束 `0xfb800000`、
  16 MiB 空档、splash 结束 `0xff300000`）无重叠。

回归口径：`run-static-checks.py` 只接 `--self-test`
（合成 142-fragment dtbo 夹具，含 qseecom 20 MiB、
shm 移位、多余 reserved fragment、splash 加 `no-map`、
注入 ramoops、样本同一性拒绝等变异负例）；
真实样本 `--check-criteria` 因专有 dtbo.img 不进研究包
记 SKIP，不宣称 CY 布局已复验。判据 PASS 上限为
样本绑定静态一致，不证运行时 FDT、overlay 合并保留
属性、qseecom 200 MiB 落位或真机行为；§5 未关闭项与
探针 NO-GO 不变。stage-1 运行时判据（§4 末项：
`/proc/device-tree/reserved-memory` 含
`shm@fb400000`/`splash_region` 且两处 size/reg 如上）
仍为探针日实测项，不由本机检替代。
