# NFC SN binding 新增草案设计（2026-12-26）

主机侧设计，零写入：未上机、未刷写、未重启、未改记忆。
产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包、不碰 SSH 线。

## 证据与问题

- 本机实测（`LIVE_COLLECT2_2026-12-26.md` 双采一致）：
  `i2c@a80000/nq@28`，compatible `qcom,sn-nci`，reg `0x28`，
  `qcom,sn-irq`=GPIO55、`qcom,sn-ven`=GPIO114、
  `qcom,sn-clkreq`=GPIO115、`qcom,sn-szone=enable`，
  `interrupts=<55 0>`；stock 驱动 `qcom,sn-nci` 已绑定，
  `vendor.nfc_hal_service` running。本机是 NQ/sn-nci 栈，
  不是 ST21，ST21 路径已作废（`MEASURED_VARIANTS_2026-12-26.md`）。
- ACK 6.6.77 本地树实查：`drivers/nfc/` 无 sn-nci 驱动；
  最接近的是 `nxp-nci/i2c.c`，OF match 仅
  `nxp,nxp-nci-i2c`（i2c.c:331），读 `enable-gpios` /
  `firmware-gpios`（i2c.c:261-262）。既有 binding
  `Documentation/devicetree/bindings/net/nfc/nxp,nci.yaml`
  compatible 仅 `nxp,nxp-nci-i2c` 及
  `nxp,nq310`/`nxp,pn547` + fallback，required 为
  compatible/enable-gpios/interrupts/reg，
  `additionalProperties: false`。
- 结论：`qcom,sn-nci` 在 ACK 无 binding、无驱动匹配，
  现变体节点只能 disabled 占位。缺口是 binding + 驱动
  两件，本草案只设计 binding 与匹配判据，不写驱动、
  不解锁 NFC 功能，L0 OUT 不变。
- exact 芯片型号未知：`sn-` 指向 NXP SN 系列为转达级
  推断（伊蕾娜深查，dijun 有先例、binding 须新增），
  本机无型号字符串，**不得 invent `nxp,snXXXX`**。

## 路线裁决（推荐 B，A 为过渡）

### A. 下游 legacy binding：`qcom,sn-nci.yaml`（过渡）

原样描述 stock 节点，compatible 不动，属性用 stock 名
（`qcom,sn-irq/ven/clkreq/szone`）。好处是 DTB 与
live tree 逐字对应、可先过 dt-schema；代价是厂商前缀
`qcom` 与芯片厂不符、属性名非标准，上游大概率不收，
只能作下游过渡，且驱动须新写 match + 属性解析。

### B. 上游形态：扩 `nxp,nci.yaml` + DTS 改写（推荐终局）

exact 型号坐实后，compatible 改
`"nxp,<exact>", "nxp,nxp-nci-i2c"`，属性映射到标准名，
复用 nxp-nci 驱动骨架。exact 未坐实前不启用本路线，
不拿 nq310/pn547 冒充。

## 属性映射表

| stock（实测） | B 路线标准名 | 判据/备注 |
|---|---|---|
| reg `0x28` | `reg` | 不变，maxItems 1 |
| interrupts `<55 0>` | `interrupts` | 不变；触发类型 0=默认，驱动须核对电平/边沿，未实测前不改写 |
| `qcom,sn-irq` GPIO55 | （由 interrupts 覆盖） | 与 interrupts 重复表达，B 路线删除，A 路线保留但标注 deprecated |
| `qcom,sn-ven` GPIO114 | `enable-gpios` | 语义对应 VEN 使能；极性未实测，示例用 GPIO_ACTIVE_HIGH 须标注待核 |
| `qcom,sn-clkreq` GPIO115 | 无标准对应 | 新增可选 `clkreq-gpios`（输出请求时钟）或建模为 clock；方向/极性未实测，二选一须驱动设计时定，不预设 |
| `qcom,sn-szone=enable` | 不进 binding | szone/eSE 是支付安全策略，非硬件描述；B 路线删除，策略归用户态/HAL，fail-closed |
| （未采）supply | `vdd-supply` 等 | live tree 未采 supply 引用，不 invent；补采后按实测加，缺失时 binding 不 required |

## YAML 草案（A 路线，下游过渡，未应用）

```yaml
# SPDX-License-Identifier: GPL-2.0-only OR BSD-2-Clause
%YAML 1.2
---
$id: http://devicetree.org/schemas/net/nfc/qcom,sn-nci.yaml#
$schema: http://devicetree.org/meta-schemas/core.yaml#

title: NXP SN-series NCI NFC controller (Qualcomm downstream binding)

maintainers:
  - ONYX-LINUX maintainers

properties:
  compatible:
    const: qcom,sn-nci

  reg:
    maxItems: 1

  interrupts:
    maxItems: 1

  qcom,sn-irq:
    description: Deprecated duplicate of interrupts (GPIO number).
    $ref: /schemas/types.yaml#/definitions/uint32

  qcom,sn-ven:
    description: VEN enable GPIO.
    maxItems: 1

  qcom,sn-clkreq:
    description: Clock-request GPIO; direction/polarity unverified.
    maxItems: 1

  qcom,sn-szone:
    description: Secure-zone policy string; not hardware description.
    enum: [enable, disable]

required:
  - compatible
  - reg
  - interrupts
  - qcom,sn-ven

additionalProperties: false

examples:
  - |
    #include <dt-bindings/gpio/gpio.h>
    #include <dt-bindings/interrupt-controller/irq.h>

    i2c {
        #address-cells = <1>;
        #size-cells = <0>;

        nq@28 {
            compatible = "qcom,sn-nci";
            reg = <0x28>;
            interrupt-parent = <&tlmm>;
            interrupts = <55 IRQ_TYPE_LEVEL_HIGH>;
            qcom,sn-ven = <&tlmm 114 GPIO_ACTIVE_HIGH>;
            qcom,sn-clkreq = <&tlmm 115 GPIO_ACTIVE_HIGH>;
        };
    };
```

注：示例中 `&tlmm`、触发类型、GPIO 极性均为占位，
SM8735 tlmm 引用与极性未实测，启用前须以 live tree
引用补采为准；当前变体节点保持 disabled、无引用转写。

## B 路线 binding 增量（exact 坐实后，未应用）

- `nxp,nci.yaml` compatible enum 增加 `nxp,<exact>`，
  fallback 仍 `nxp,nxp-nci-i2c`；不新增文件。
- 新增可选属性 `clkreq-gpios`（maxItems 1），
  `firmware-gpios` 本机无对应引脚，不填、不 required。
- DTS 节点改写：删 `qcom,sn-*` 四属性，
  `enable-gpios`←GPIO114、`clkreq-gpios`←GPIO115、
  interrupts 保留；szone 不迁移。

## 驱动匹配判据

1. **compatible 判据**：A 路线驱动 match 表须含
   `qcom,sn-nci`；B 路线靠 fallback
   `nxp,nxp-nci-i2c` 命中 nxp-nci。两者都不许用
   `st,st21nfc`/`st,st21nfca-i2c` 冒充，本机非 ST21。
2. **probe 前置**：reg 0x28 可达、interrupts 申请成功、
   enable-gpios 可控；任一缺失 probe 失败且不写 eSE、
   不刷卡、不下载固件（`qsn*.bin` 选份规则未知，
   固件边界未定前 fail-closed）。
3. **时序判据**：VEN 拉起→clkreq→I2C NCI CORE_RESET
   应答为功能判据；时序参数无公开依据，不照抄
   nq310/pn547，须 exact 型号资料或实测波形。
4. **验收判据**：`dt_binding_check` 对草案 YAML 与
   示例 DTS 零 error；变体 DTB 反读 compatible 唯一；
   QEMU 无此硬件，只能验 schema/编译，不证 probe。
5. **回归判据**：节点 disabled 时预期无 NFC 设备，
   与现变体一致，不算回归；启用须单独变体 + 单变量。

## 未关闭

- exact SN 型号、VEN/clkreq 极性与方向、interrupts
  触发类型、supply 引用、固件选份与 szone/eSE 策略
  均未定；binding 草案未应用到任何树，驱动未立项。
- 首启门禁不变，NFC 维持后置、L0 OUT。
