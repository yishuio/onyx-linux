# bd 板文件选择机制与 btqca orn 命名映射（并行线 KU，2026-12-24）

承接线 J [WIFI_BT_FIRMWARE_2026-12-24.md](WIFI_BT_FIRMWARE_2026-12-24.md) 未关闭项：`bd_o10u/bd_o10ugl/bd_o10uin` 选择机制、btqca 无 orn 模板的映射。主机侧离线，未碰设备，未改共享看板，专有二进制不分发，本文只记文件名/大小/哈希与反汇编结论。

## 证据与方法

- 样本：同版本官方包 `OS3.0.303.0.WOLCNXM`（U1 本机逐字节等同未证）；线 J 清单 `artifacts/wifi-bt-2026-12-24/{wcn7750,bt-firmware}-manifest.tsv`。
- 模块静态反汇编（`aarch64-linux-gnu-objdump -dr`，重定位解析 `.rodata` 字符串）：
  - `icnss2.ko` vendor_dlkm，481,336 B，SHA256 `f5b1f2b1…b8e0`，`depends=…,hwid,wlan_firmware_service`；
  - `hwid.ko` vendor_boot，23,728 B，SHA256 `227b12e4…bbe3`；
  - `btqca.ko` system_dlkm，43,601 B，SHA256 `b1690b10…9e19`，与本地 ACK 树 `research/ack-kmi/kernel-common/drivers/bluetooth/{btqca.c,btqca.h,hci_qca.c}` 源码逐项对照（枚举、模板、分支一致；源码为公开依据，二进制为样本实证）。
- 证据等级标注：**实证**＝样本反汇编/清单直接读出；**推断**＝由命名/数值对应推出，未运行时验证；**未知**＝本机取值或行为未采集。

## 1. WiFi bd 选择：icnss2 内置决策树（实证）

`icnss_wlfw_bdf_dnld_send_sync(priv, type)` 是唯一 BDF 下载入口，`type` 仅 0/1/4 有效，其余返回 `-EINVAL` 并打印 `Invalid BDF type`：

| type | 语义（推断命名） | 文件名规则（实证） |
|---|---|---|
| 4 | REGDB | 固定 `regdb_xiaomi.bin` |
| 0 | BDF bin 形态 | 见下 board_id 分支，`.bin/.b%02x/.%03x` |
| 1 | BDF ELF 形态 | 见下 board_id 分支，`.e%02x` 或 `bd_*.elf` |

调用方 `icnss_driver_event_work` 先（条件成立时）以 type 4 下载 regdb，再以 priv 中保存的 type 下载 BDF；最终经 `icnss_add_fw_prefix_name` 加前缀（字符串 `wcn7750/%s`）后 `firmware_request_nowarn`。type 0 与 1 实际哪条被走、本机取值，**未知**，不得假设只下 ELF。

### 1.1 第一级：WLFW board_id（实证）

`board_id` 来自 WLFW QMI capability 响应（`wlfw_cap_send_sync_msg`：valid 字节置位时取响应字段存入 priv+1928，否则默认 `0xff`）。日志串 `Capability, chip_id/board_id/soc_id` 与 `Board ID: 0x%x` 佐证。

- `board_id != 0xff`：按编号拼名，不查 hwid：
  - type 0：`board_id >= 0x100` → `bdwlan.%03x`；否则 `bdwlan.b%02x`。
  - type 1：`board_id <= 0xfe` → `bdwlan.e%02x`；否则 `bdwlan%02x.e%02x`（高/低字节）。
  - 与清单互洽：`bdwlan.b01–b25`（缺 b1e）、`bdwlan.e01–e25`（缺 e1e）正是此拼名空间；缺号即该 board_id 无供给，请求将失败——**未知**本机 board_id 落点。
- `board_id == 0xff`（固件未报/无效）：走第二级 hwid 选板（type 0 则 `bdwlan.bin`，可再拼 priv 内后缀串）。

### 1.2 第二级：hwid platform × country（实证分支，语义推断）

type 1 且 `board_id == 0xff` 时，icnss2 依次调用 hwid 导出：`get_hw_country_version()`、`get_hw_version_platform()`、`get_hw_id_value()`（两次）。hwid.ko 反汇编：

- `get_hw_country_version() = hwid_value >> 20`（无掩码）；
- `get_hw_version_platform() = project`（模块参数，`parm=project:xiaomi project serial num predefine`）；
- `get_hw_id_value() = hwid_value`（模块参数）；major/minor/build 为其 u16 分片。
- 即 platform/country 不是 DT 属性，而是 **vendor_boot 阶段以模块参数注入的 `hwid.project` / `hwid.hwid_value`**；Linux 侧复现须从同一来源取值（bootconfig/cmdline/DT 注入点**未知**，待只读采集），不能凭机型名硬编码。

分支表（文件名实证；platform↔机型、country↔区域为命名推断）：

| platform | country=2 | country=1 | 其他（含 0） |
|---|---|---|---|
| 7（推断 o10u/onyx） | `bd_o10uin.elf` | `bd_o10ugl.elf` | **`bd_o10u.elf`** |
| 8（推断 o9） | `bd_o9in.elf` | `bd_o9.elf` | `bd_o9.elf` |
| 10 且 `((hwid>>16)&0xf)*10+(hwid&0xf)==10`（推断 p82_p1） | `bd_p82_p1_in.elf` | `bd_p82_p1_gl.elf` | `bd_p82_p1.elf` |
| 10 其他 | `bd_p82in.elf` | `bd_p82gl.elf` | `bd_p82.elf` |
| 其他 platform | `bdwlan.elf` | `bdwlan.elf` | `bdwlan.elf` |

注：platform 8 的 country=1 不单独分 gl（与清单无 `bd_o9gl.elf` 互洽）；cnss2.ko（PCI 平台共用模块）另含 `bd_o1/o2/o3/o8/o11u/o18/p11/p81` 等他机名与同一组 `get_hw_*` 引用，onyx 的 icnss2 名单与 NON-HLOS `image/wcn7750/` 清单逐一对应（o10u 三件 125,364/125,316/125,360 B，SHA256 `fcb649ec…5290`/`9b2961be…46c65`/`b26aefcf…a44639`）。

### 1.3 对 onyx 的判定

- **红线保留**：本机为国行 `WOLCNXM`，`bd_o10ugl.elf`/`bd_o10uin.elf` 禁用；预期落点 `bd_o10u.elf`（platform=7、country∉{1,2}）仅为**推断**，在采集到本机 `project/hwid_value/board_id/type` 四值前不得写死，更不得以试加载 gl/in 验证。
- 关闭路径（只读，须单独授权采集）：`/sys/module/hwid/parameters/{project,hwid_value}` 或等价 bootconfig、dmesg 中 `Capability … board_id` 与 `Downloading BDF: wcn7750/…` 行；四值齐备即可离线复算落点。
- Linux 镜像供给：`image/wcn7750/` 全集仍须保留（board_id 分支可能拼出 b/e 编号件），不能只留 `bd_o10u.elf` 一件；只读挂载 modem 或离线拷贝均可，专有内容不进研究包/不分发。

## 2. 蓝牙 orn 映射：btqca 无 orn 族（实证）

### 2.1 模板全集与枚举

样本 `btqca.ko` 字符串与 ACK `btqca.c:qca_uart_setup` 一致，patch/NVM 模板仅：`ap/cr/hp/ht/ms/hmt` 六族 + `rampatch_%08x.bin`/`nvm_%08x.bin` 兜底，**无 `ornbtfw%02x`/`ornnv%02x`**。`enum qca_btsoc_type`（btqca.h）：AR3002=0、ROME=1、WCN3988=2（ap）、WCN3990/3998/3991=3/4/5（cr）、QCA2066=6（hp）、QCA6390=7（ht）、WCN6750=8（ms，`.mbn` ELF patch + patch-config 命令）、WCN6855=9（hp）、WCN7850=10（**hmt**）。hci_qca OF 表最高只到 `qcom,wcn7850-bt`，无 wcn7750/orne 条目。

`rom_ver` 推导（源码实证）：`soc_ver=(soc_id<<16)|rom_ver_raw`，`rom_ver=((soc_ver&0xf00)>>4)|(soc_ver&0xf)`。线 J 版本串 orn `WCN7750ROM=0100`、hmt `WCN7850ROM=0200` 与文件名后缀 10/20 对应（**推断**：orne 控制器上报 rom_ver_raw=0x0100 时派生 rom_ver=0x10）。

### 2.2 映射选项与风险

| 方案 | 做法 | 判定 |
|---|---|---|
| A 链接伪装（yupei 式） | DT 用 `qcom,wcn7850-bt`，`qca/hmtbtfw10.tlv`→`ornbtfw10.tlv`、`qca/hmtnv10.bin`→`ornnv10.bin` | 仅文件名层成立；soc_type=10 还牵连 baudrate/电压轨/capabilities/reset/日志关闭等 WCN7850 假设，orne 等同性**未证**；且与「hmt 禁用」红线表面冲突，必须以内容哈希锁定链接目标并在镜像清单中显式登记，防误链真 hmt20 |
| B firmware-name 覆盖 | DT `firmware-name="ornnv10.bin"` | 源码实证只覆盖 **NVM** 名（`qca/%s`），patch 名仍按 soc_type 拼，单独不够 |
| C 新增 soc_type（推荐方向） | btqca/hci_qca 加 `QCA_WCN7750`/orne 族：`qca/ornbtfw%02x.tlv`+`qca/ornnv%02x.bin`，compatible `qcom,wcn7750-bt`，电压轨/baudrate 以 onyx DT 与实测为准 | 语义干净、不碰 hmt 名；但属驱动开发，参数（vregs、oper speed、bdaddr 来源）**未知**，L2 蓝牙阶段再立项，上游化需 DT binding 共识 |

- **红线保留**：`hmtbtfw20.tlv`/`hmtnv20*`（Hamilton/WCN7850）onyx 禁用；方案 A 的 `hmt*10` 链接名只是请求名伪装，目标必须是 orn 内容（`ornbtfw10.tlv` 121,827 B `65b92728…f70`、`ornnv10.bin` 9,928 B `fcb7afd5…230`；另有 `ornbtfw10.mbn` 133,803 B，btqca TLV 路径用 `.tlv`，`.mbn` 为何并存**未知**，勿混用）。
- 未知：orne 实际 soc_id/rom_ver 上报值、UART 路径与速率、BD 地址来源、patch 后是否需 disable-soc-logging/build-info（源码中仅 soc_type∈{3991,2066,6390,6750,6855,7850} 等分支触发，新 soc_type 须逐项决定）。

## 3. 结论

- bd 选择机制**已关闭到决策树层**：board_id（WLFW QMI，默认 0xff）→ hwid platform×country（模块参数注入）→ 文件名；剩余未知是本机四值（project/hwid_value/board_id/type），只读采集即可定版，gl/in 红线不变。
- btqca orn 映射**机制已明、方案未定**：现行 btqca 无 orn 族且 firmware-name 只救 NVM；推荐 C 新增 soc_type，A 链接法仅作 bring-up 临时手段且须哈希锁定。L1 WiFi/L2 蓝牙判定、探针 NO-GO 不变；索引/研究包登记待集成线。
