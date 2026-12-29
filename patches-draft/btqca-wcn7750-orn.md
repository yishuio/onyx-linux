# btqca WCN7750/orn 方案 C 补丁草案（2026-12-24，并行 LL 起草、NL 填轨修订）

> 状态：**草案，未应用、未构建、未上机**。主机侧基于公开 ACK
> 源码起草，在 `/tmp` 副本上试打并静态检查；未改 ACK 树
> `research/ack-kmi/`、未碰设备、未改共享看板。落实
> [BD_BT_SELECTION_KU_2026-12-24.md](../docs/hardware/BD_BT_SELECTION_KU_2026-12-24.md)
> §2.2 方案 C（推荐方向）：新增 `QCA_WCN7750` soc_type + orn
> 模板，不用方案 A 的 `hmt*10` 链接伪装。L2 蓝牙、探针
> NO-GO、hmt20 禁用红线不变；立项/应用须 L2 阶段另行决策。
> NL 修订（承 [BT_VREG_DT_LR_2026-12-24.md](../docs/hardware/BT_VREG_DT_LR_2026-12-24.md)）：
> 电压轨表由空占位填为下游 DT 实测八轨，load_uA 暂记下游值 0
> 并保留 TODO 阻塞构建启用（见 §4）。

## 1. 目标与非目标

- 目标：`qcom,wcn7750-bt`（DRIVER_MATRIX 登记的 onyx DT
  compatible）能走通 btqca UART setup，patch/NVM 请求名由
  rom_ver 派生为 `qca/ornbtfw%02x.tlv` + `qca/ornnv%02x.bin`；
  按 KU 推断 orne ROM=0x0100 → rom_ver=0x10，落点
  `ornbtfw10.tlv`（121,827 B）/`ornnv10.bin`（9,928 B），
  与 BTFM 清单实证件对应。
- 非目标：不发明 load_uA 投票值（下游为 0、上游语义未定，
  见 §4 TODO；轨集禁止照抄 WCN6750/7850，LR 实测集合不同）；不处理 `ornbtfw10.mbn` 并存原因
  （btqca TLV 路径用 `.tlv`，`.mbn` 勿混用）；不决定
  UART 速率/BD 地址来源（DT `max-speed`/`local-bd-address`
  既有机制，onyx 取值待采集）；不改 WCN7850 既有行为。

## 2. 基线（本机实测，2026-12-24）

ACK r15 `4a507830d8909940399dbc711cc4d0bf54f4069b` 本地树
`research/ack-kmi/kernel-common/`（公开源码）：

| 文件 | 行数 | SHA256 |
|---|---|---|
| `drivers/bluetooth/btqca.c` | 968 | `ec0d4fe25576b90eb3175dcee63dba27a0d7c554b19f43123bfbf2bf79a773a2` |
| `drivers/bluetooth/btqca.h` | 200 | `0239db593082ae68154fe9505b6cc109e89b21d5f508f49fa9a80a3496fd0e57` |
| `drivers/bluetooth/hci_qca.c` | 2673 | `50a71c264b54992e5d8ead4697cd86f61ead3afaba662ae0202d129d2ae552d7` |
| `Documentation/devicetree/bindings/net/bluetooth/qualcomm-bluetooth.yaml` | — | `d5778c7cd7bf804325017528a196354ee0c87e197438323b0f303989240c4344` |

基线缺口（KU 实证，本线复核）：枚举最高 `QCA_WCN7850=10`、
模板仅 ap/cr/hp/ht/ms/hmt 六族、OF 表最高
`qcom,wcn7850-bt`、binding enum 无 wcn7750。

## 3. 逐分支决策表

新 soc_type 追加为枚举值 11（既有 0–10 不变）。btqca.c 内
五处 `soc_type >= QCA_WCN3991` 比较（版本请求事件形态、
NVM baudrate tag 偏移、TLV 段响应形态）自动覆盖新值，
与 WCN6750/6855/7850 同路——**推断** orne 同协议族，
待实测。其余分支逐项：

| 分支 | 草案决定 | 依据/风险 |
|---|---|---|
| patch 模板 | `qca/ornbtfw%02x.tlv`，TLV_TYPE_PATCH | BTFM 实证件名；非 ELF（ms 族 `.mbn` 路径不走） |
| NVM 模板 | `qca/ornnv%02x.bin`（firmware-name 仍可覆盖） | BTFM 实证件名 |
| patch-config 命令 | 不发（仅 WCN6750） | 无 orne 证据，不发明 |
| disable-soc-logging | 发（随 6750/6855/7850 组） | 推断；失败即 setup 失败，实测可证伪 |
| MSFT opcode 0xFD70 | 不设（随 6855/7850） | 推断 |
| fw build info | 读（随 6750/6855/7850） | 推断；失败即 setup 失败 |
| hci_qca 现代组 9 处 case 列表 | 全部加入（波特率延时/速率检查/流控×2/regulator_init/setup 读版本/AOSP capable/probe 电源/remove） | 与 6855/7850 同构；init_speed 不单独接线（6855/7850 亦然，靠 proto 115200+DT max-speed） |
| soc_name | `"wcn7750"` | 日志可辨 |
| bt_en 必需性 | 不强制（随 7850；6750/6855 才强制） | onyx bt_en 是否存在未知 |
| sw_ctrl 必需性 | 强制（随 6750/6855/7850） | 推断；DT 无 swctrl 则 probe 失败，采集可证伪 |
| power_shutdown | 走 default（bt_en 拉低，不关 regulator；与现行 WCN7850 相同） | 既有 7850 亦不在 6750/6855 关断分支——疑似上游遗漏，本草案不顺带改 7850；7750 轨表定版时须复核关断序列 |
| capabilities | WBS + VALID_LE_STATES（随 6855/7850） | 推断，未证 |
| vregs | **八轨实测填表，load=0 + TODO** | LR §2：vddio/vddaon/vddrfacmn/vdddig/vddrfa0p8/vddrfa1/vddrfa2/vddipa2p2；asd 无 supply 省略；aon/rfacmn/dig 共用 S3B（6750 aon/btcxmx 共轨先例）；见 §4 |
| binding | enum 加 `qcom,wcn7750-bt`；新增 vddrfa1/vddrfa2/vddipa2p2-supply 属性；allOf required enable/swctrl + 八轨 supply | LR §5；三新名不在既有 properties 内，additionalProperties: false 须同步加 |

## 4. 未知与关闭路径

- **电压轨（轨集已填，load 仍阻塞构建）**：NL 按 LR §2 填
  八轨（`num_vregs=8`），轨名去 `qcom,bt-` 前缀为提议命名；
  第九轨 `bt-vdd-asd` 下游无 supply、btpower 容忍缺失，省略。
  hci_qca 只吃 name+load_uA 并 bulk-enable，不设电压——电压
  范围须由主线 DT regulator 约束承载（LR §2 config 表，含
  io/rfa-0p8 两处 config min 低于物理轨下限的不一致登记）。
  **load_uA 八轨暂记下游 btpower/DT 值 0**，非上游 RPMh
  模式投票；`regulator_set_load(0)` 与 6750 类投票值的行为
  差异未证，TODO(onyx/NL) 保留、检查器断言其存在，load
  定版前不得构建启用。关断序列（retention/fmd 标记与
  default 路径对应）与 bt_rf_clk1≠susclk 亦未定（LR §5）。
- orne 实际 soc_id/rom_ver 上报、UART 路径与速率、BD 地址
  来源、bt_en/swctrl 实际接线：只读采集 DT + dmesg 可定版
  大半，运行时行为仍须 L2 实测。
- disable-logging/build-info 两项推断若实测失败，删对应
  case 即可，不影响模板主体。

## 5. 补丁草案（unified diff，未应用）

```diff
diff -ruN a/Documentation/devicetree/bindings/net/bluetooth/qualcomm-bluetooth.yaml b/Documentation/devicetree/bindings/net/bluetooth/qualcomm-bluetooth.yaml
--- a/Documentation/devicetree/bindings/net/bluetooth/qualcomm-bluetooth.yaml	2026-12-24 03:08:13.303932855 +0000
+++ b/Documentation/devicetree/bindings/net/bluetooth/qualcomm-bluetooth.yaml	2026-12-24 05:04:58.704266057 +0000
@@ -27,6 +27,7 @@
       - qcom,wcn6750-bt
       - qcom,wcn6855-bt
       - qcom,wcn7850-bt
+      - qcom,wcn7750-bt
 
   enable-gpios:
     maxItems: 1
@@ -86,6 +87,15 @@
   vddasd-supply:
     description: VDD_ASD supply regulator handle
 
+  vddrfa1-supply:
+    description: VDD_RFA1 supply regulator handle
+
+  vddrfa2-supply:
+    description: VDD_RFA2 supply regulator handle
+
+  vddipa2p2-supply:
+    description: VDD_IPA_2P2 supply regulator handle
+
   max-speed:
     description: see Documentation/devicetree/bindings/serial/serial.yaml
 
@@ -181,6 +191,27 @@
         - vddrfa1p2-supply
         - vddrfa1p9-supply
 
+  # Rails from the onyx downstream DT (bt_tuna node, eight supplies;
+  # the btpower table's ninth rail bt-vdd-asd has no supply there).
+  - if:
+      properties:
+        compatible:
+          contains:
+            enum:
+              - qcom,wcn7750-bt
+    then:
+      required:
+        - enable-gpios
+        - swctrl-gpios
+        - vddio-supply
+        - vddaon-supply
+        - vddrfacmn-supply
+        - vdddig-supply
+        - vddrfa0p8-supply
+        - vddrfa1-supply
+        - vddrfa2-supply
+        - vddipa2p2-supply
+
 examples:
   - |
     #include <dt-bindings/gpio/gpio.h>
diff -ruN a/drivers/bluetooth/btqca.c b/drivers/bluetooth/btqca.c
--- a/drivers/bluetooth/btqca.c	2026-12-24 03:08:17.848724341 +0000
+++ b/drivers/bluetooth/btqca.c	2026-12-24 05:04:58.701277660 +0000
@@ -805,6 +805,10 @@
 		snprintf(config.fwname, sizeof(config.fwname),
 			 "qca/hmtbtfw%02x.tlv", rom_ver);
 		break;
+	case QCA_WCN7750:
+		snprintf(config.fwname, sizeof(config.fwname),
+			 "qca/ornbtfw%02x.tlv", rom_ver);
+		break;
 	default:
 		snprintf(config.fwname, sizeof(config.fwname),
 			 "qca/rampatch_%08x.bin", soc_ver);
@@ -864,6 +868,10 @@
 			snprintf(config.fwname, sizeof(config.fwname),
 				 "qca/hmtnv%02x.bin", rom_ver);
 			break;
+		case QCA_WCN7750:
+			snprintf(config.fwname, sizeof(config.fwname),
+				 "qca/ornnv%02x.bin", rom_ver);
+			break;
 
 		default:
 			snprintf(config.fwname, sizeof(config.fwname),
@@ -884,6 +892,7 @@
 	case QCA_WCN6750:
 	case QCA_WCN6855:
 	case QCA_WCN7850:
+	case QCA_WCN7750:
 		err = qca_disable_soc_logging(hdev);
 		if (err < 0)
 			return err;
@@ -919,6 +928,7 @@
 	case QCA_WCN6750:
 	case QCA_WCN6855:
 	case QCA_WCN7850:
+	case QCA_WCN7750:
 		/* get fw build info */
 		err = qca_read_fw_build_info(hdev);
 		if (err < 0)
diff -ruN a/drivers/bluetooth/btqca.h b/drivers/bluetooth/btqca.h
--- a/drivers/bluetooth/btqca.h	2026-12-24 03:08:17.848724341 +0000
+++ b/drivers/bluetooth/btqca.h	2026-12-24 05:04:58.701364009 +0000
@@ -154,6 +154,7 @@
 	QCA_WCN6750,
 	QCA_WCN6855,
 	QCA_WCN7850,
+	QCA_WCN7750,
 };
 
 #if IS_ENABLED(CONFIG_BT_QCA)
diff -ruN a/drivers/bluetooth/hci_qca.c b/drivers/bluetooth/hci_qca.c
--- a/drivers/bluetooth/hci_qca.c	2026-12-24 03:08:17.870048814 +0000
+++ b/drivers/bluetooth/hci_qca.c	2026-12-24 05:04:58.705264062 +0000
@@ -1360,6 +1360,7 @@
 	case QCA_WCN6750:
 	case QCA_WCN6855:
 	case QCA_WCN7850:
+	case QCA_WCN7750:
 		usleep_range(1000, 10000);
 		break;
 
@@ -1446,6 +1447,7 @@
 	case QCA_WCN6750:
 	case QCA_WCN6855:
 	case QCA_WCN7850:
+	case QCA_WCN7750:
 		if (!qca_get_speed(hu, QCA_INIT_SPEED) &&
 		    !qca_get_speed(hu, QCA_OPER_SPEED))
 			return -EINVAL;
@@ -1488,6 +1490,7 @@
 		case QCA_WCN6750:
 		case QCA_WCN6855:
 		case QCA_WCN7850:
+		case QCA_WCN7750:
 			hci_uart_set_flow_control(hu, true);
 			break;
 
@@ -1522,6 +1525,7 @@
 		case QCA_WCN6750:
 		case QCA_WCN6855:
 		case QCA_WCN7850:
+		case QCA_WCN7750:
 			hci_uart_set_flow_control(hu, false);
 			break;
 
@@ -1793,6 +1797,7 @@
 	case QCA_WCN6750:
 	case QCA_WCN6855:
 	case QCA_WCN7850:
+	case QCA_WCN7750:
 		ret = qca_regulator_init(hu);
 		break;
 
@@ -1869,6 +1874,10 @@
 		soc_name = "wcn7850";
 		break;
 
+	case QCA_WCN7750:
+		soc_name = "wcn7750";
+		break;
+
 	default:
 		soc_name = "ROME/QCA6390";
 	}
@@ -1891,6 +1900,7 @@
 	case QCA_WCN6750:
 	case QCA_WCN6855:
 	case QCA_WCN7850:
+	case QCA_WCN7750:
 		qcadev = serdev_device_get_drvdata(hu->serdev);
 		if (qcadev->bdaddr_property_broken)
 			set_bit(HCI_QUIRK_BDADDR_PROPERTY_BROKEN, &hdev->quirks);
@@ -1924,6 +1934,7 @@
 	case QCA_WCN6750:
 	case QCA_WCN6855:
 	case QCA_WCN7850:
+	case QCA_WCN7750:
 		break;
 
 	default:
@@ -2102,6 +2113,30 @@
 	.capabilities = QCA_CAP_WIDEBAND_SPEECH | QCA_CAP_VALID_LE_STATES,
 };
 
+/* Rails measured on the onyx downstream DT bt_tuna node (eight
+ * supplies; btpower's ninth table rail bt-vdd-asd has no supply
+ * there and is omitted). TODO(onyx/NL): load_uA values are the
+ * downstream btpower/DT load of 0, not an upstream RPMh mode vote;
+ * resolve the vote values before enabling this table. Voltages are
+ * not set here (hci_qca only votes load and bulk-enables); the DT
+ * regulator constraints must carry the downstream ranges.
+ */
+static const struct qca_device_data qca_soc_data_wcn7750 __maybe_unused = {
+	.soc_type = QCA_WCN7750,
+	.vregs = (struct qca_vreg []) {
+		{ "vddio", 0 },
+		{ "vddaon", 0 },
+		{ "vddrfacmn", 0 },
+		{ "vdddig", 0 },
+		{ "vddrfa0p8", 0 },
+		{ "vddrfa1", 0 },
+		{ "vddrfa2", 0 },
+		{ "vddipa2p2", 0 },
+	},
+	.num_vregs = 8,
+	.capabilities = QCA_CAP_WIDEBAND_SPEECH | QCA_CAP_VALID_LE_STATES,
+};
+
 static void qca_power_shutdown(struct hci_uart *hu)
 {
 	struct qca_serdev *qcadev;
@@ -2289,6 +2324,7 @@
 	case QCA_WCN6750:
 	case QCA_WCN6855:
 	case QCA_WCN7850:
+	case QCA_WCN7750:
 		qcadev->bt_power = devm_kzalloc(&serdev->dev,
 						sizeof(struct qca_power),
 						GFP_KERNEL);
@@ -2322,7 +2358,8 @@
 		if (IS_ERR(qcadev->sw_ctrl) &&
 		    (data->soc_type == QCA_WCN6750 ||
 		     data->soc_type == QCA_WCN6855 ||
-		     data->soc_type == QCA_WCN7850)) {
+		     data->soc_type == QCA_WCN7850 ||
+		     data->soc_type == QCA_WCN7750)) {
 			dev_err(&serdev->dev, "failed to acquire SW_CTRL gpio\n");
 			return PTR_ERR(qcadev->sw_ctrl);
 		}
@@ -2407,6 +2444,7 @@
 	case QCA_WCN6750:
 	case QCA_WCN6855:
 	case QCA_WCN7850:
+	case QCA_WCN7750:
 		if (power->vregs_on) {
 			qca_power_shutdown(&qcadev->serdev_hu);
 			break;
@@ -2613,6 +2651,7 @@
 	{ .compatible = "qcom,wcn6750-bt", .data = &qca_soc_data_wcn6750},
 	{ .compatible = "qcom,wcn6855-bt", .data = &qca_soc_data_wcn6855},
 	{ .compatible = "qcom,wcn7850-bt", .data = &qca_soc_data_wcn7850},
+	{ .compatible = "qcom,wcn7750-bt", .data = &qca_soc_data_wcn7750},
 	{ /* sentinel */ }
 };
 MODULE_DEVICE_TABLE(of, qca_bluetooth_of_match);
```

## 6. 静态检查（本线实测）

- `/tmp` 副本试打：`git apply --check` 通过，应用后与编辑
  副本 `diff -r` 逐字节一致（roundtrip identical）；ACK 树
  本体未改（基线哈希见 §2）。
- binding YAML `yaml.safe_load` 解析通过，compatible enum
  末项 `qcom,wcn7750-bt`，allOf 增至 7 组，wcn7750 组
  required 为 enable/swctrl + 八轨 supply，三新 supply 属性
  已入 properties。未跑
  dt_binding_check（主机无该工具链），不称 binding 验收。
- `scripts/check-btqca-wcn7750-draft.py`（NL 更新）：基线
  缺口、草案增行（14 处 `case QCA_WCN7750:`）、无 hmt*10
  伪装、无 `.mbn` 模板、rom_ver(0x0100)=0x10 派生名、八轨
  轨名集合与 `num_vregs=8`、无 asd/Hamilton 轨混入、
  binding 八轨 required、load TODO 存在，全部断言；
  `--self-test` 含变异负例。
  未接入回归/索引，待集成线。
- 未编译（无内核构建配置验证）、未上机；证据等级为
  源码依据 + 静态检查，功能验证为零。
