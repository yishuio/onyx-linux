# L0 闭包 63 件运行时前提核查（2026-12-25，主机侧只读）

> UNVERIFIED，禁刷。探针 NO-GO 不变。本文不改任何产物，只核
> initrd v2 内 63 件（[L0_MODULE_SET_2026-12-25.md](L0_MODULE_SET_2026-12-25.md)）
> 的运行时前提。逐件清单：
> [L0_RUNTIME_PREREQ_CHECKLIST_2026-12-25.tsv](L0_RUNTIME_PREREQ_CHECKLIST_2026-12-25.tsv)
> （63 行，SHA256 `0bb77622…87cf`）。
> 证据等级：**已证**=样本文件/DT 实测；**推断**=由已证事实按内核
> 机制推导；**未知**=主机侧无法判定，须探针/实机。

## 输入与方法（已证）

- 63 件清单/加载序：`l0-module-check.json`（`4fbf923b…fd8`）。
- 每件 `modinfo` alias/firmware/softdep + 字符串 compatible 候选，
  对基底 DT（vendor_boot.img 内双 FDT 483,475+483,315 B，
  Tuna/Tuna 7）与 dtbo overlay（唯一 entry 440,076 B、1,682 节点，
  dtbo.img SHA256 `d46764e4…52b` 与登记一致，自已核验官方包
  选择性解出至临时目录解析后已删除，不打包不分发）求交。
- 原厂加载序：vendor_boot `modules.load`（142 件，第一阶段）、
  `modules.load.recovery`（433 件）、vendor_dlkm `modules.load`
  （556 件）。候选内核口径 `config.fragment-r510928`。

## 1. DT 节点/status

- **已证**：15 件有 OF alias 命中基底或 dtbo 节点，12 件仅
  字符串 compatible 命中，36 件无 DT 命中（多为库/子系统件：
  gh_*、glink/smd/qmi、mca_* 类框架、clk-qcom、sched-walt 等；
  无命中不等于无用，但其 probe 绑定路径主机侧不可见）。
- **已证（根模块）**：
  - `dwc3-msm`：基底 `/soc/ssusb@a600000`
    `qcom,dwc-usb3-msm`，无 status（=ok）；子节点
    `dwc3@a600000 snps,dwc3`，核心 dwc3/gadget/NCM/ACM 在
    候选 config 为 `=y`。dtbo fragment@17 target `usb0`。
  - `ufs_qcom`：基底 `/soc/ufshc@1d84000` **status=disabled**；
    dtbo fragment@16（target `ufshc_mem`）overlay status=ok
    启用之。**前提：探针运行时 FDT 必须含 dtbo 合并结果**，
    只有基底 DTB 时 UFS 节点禁用、模块驻留但不绑定。
  - `phy-qcom-ufs-qmp-v4-niobe`：基底无节点，dtbo
    fragment@15（target `ufsphy_mem`）注入
    compatible+status=ok，`vdd-phy-gdsc-supply` 指向
    `gcc_ufs_mem_phy_gdsc`。
  - `bq27z561`/`sc8581_sy6541`：基底无节点，dtbo
    fragment@22（target `qupv3_se11_i2c`）注入
    `bq27z561_standlone@55 ti,bq27z561_master` 与
    `sc8581_master@6f sc8581`，均 status=ok。
  - `pm8941-pwrkey`：基底
    `spmi@c42d000/pmk8550@0/pon_hlos@1300/pwrkey`
    `qcom,pmk8350-pwrkey`，无 status。
  - `wcd_usbss_i2c`：基底 `i2c@a8c000/wcd939x_i2c@e`，
    双 FDT 一份 status=ok、一份无 status（双 SoC 变体差异）。
  - `qcom_ice`：alias `qcom,inline-crypto-engine` 在基底+
    dtbo 普查中**无此节点**，绑定路径未知（推断：经 ufshc
    phandle/子节点间接绑定，或本机型不绑定）。
  - `redriver`/`repeater`：无 DT 命中；dtbo 的
    `eusb2-repeater@fd00 qcom,pmic-eusb2-repeater`
    （fragment@0，SPMI 子节点）是另一个驱动，不是
    `repeater.ko`。
- **推断**：DT 面本身对 6 个根模块是齐的（前提 dtbo 已合并），
  真正缺的是节点父总线/供应商驱动（§3）。

## 2. firmware 请求与供给

- **已证**：63 件 `modinfo firmware:` 全空；字符串普查无
  `request_firmware*` 符号；369-token 固件求交表
  （firmware-intersection-merged.tsv）中 requesters 无一
  命中这 63 件。initrd v2 内亦无 `lib/firmware`。
- **推断**：L0 63 件本身不直接请求固件文件，供给面不构成
  阻塞。间接面未知：`qti_pmic_glink`/`ucsi_qti_glink`/
  mca 充电链依赖 PMIC/ADSP glink 通道对端存活
  （基底 `pmic_glink/qcom,battery_charger` 为 disabled，
  dtbo fragment@23 target `mca_adsp_glink`），对端固件
  由谁加载、UEFI 路径下是否已运行，主机侧未知。

## 3. 与 stock 加载序差异 / 供应商缺口（主要阻塞）

- **已证**：63 件中仅 39 件在原厂第一阶段 `modules.load`
  （142 件）；**24 件原厂只在第二阶段 vendor_dlkm /
  recovery 表加载**（dwc3-msm、glink 全家、qmi/pdr、
  pmic-glink/ucsi、wcd_usbss、redriver/repeater、
  mca 全家、bq27z561、sc8581、pm8941-pwrkey）。
  63 件全部在 recovery 表中（433 件），即原厂 recovery
  形态下这组模块共存有先例；但 L0 拓扑序与 recovery
  相对序有 715 对逆序（多为无依赖关系的任意序，未必有害）。
- **已证（供应商不在闭包、候选内核亦未内建）**：原厂
  第一阶段在 L0 根模块之前加载、而闭包未含的供应商件：
  `pinctrl-msm`/`pinctrl-tuna`（#12/13）、`clk-rpmh`（#19）、
  `gcc-tuna`（#23）、`rpmh-regulator`（#68）、`arm_smmu`
  （#71）、`qcom-spmi-pmic`（#80）、`spmi-pmic-arb`（#83）、
  `qcom_hwspinlock`（#104）、`qcom_scmi_vendor`（#99）、
  `icc-rpmh`/`qnoc-tuna`（#113/116）。候选 config 实查：
  `PINCTRL_MSM`、`SPMI_MSM_PMIC_ARB`、`ARM_SMMU(_V3)`、
  `HWSPINLOCK_QCOM`、`PHY_QCOM_QMP` 均未设。
  vendor_dlkm 侧另缺 `i2c-msm-geni`、`phy-msm-ssusb-qmp`、
  `phy-msm-snps-eusb2`、`eud`、`pinctrl-spmi-gpio/mpp`。
- **已证（softdep 前置缺失）**：`dwc3-msm` softdep pre
  `phy-generic phy-msm-snps-hs phy-msm-ssusb-qmp eud`
  四件全缺；`smem` pre `qcom_hwspinlock` 缺；
  `qcom_scmi_client` pre `qcom_scmi_vendor` 缺。
  （`sched-walt` pre `socinfo`、`qcom-pmu-lib` pre
  `qcom_scmi_client` 在闭包内且序正确。）
- **推断（阻塞分级）**：
  1. **充电遥测与按键大概率绑不上**：bq27z561/sc8581 的
     父总线 i2c-msm-geni、pm8941-pwrkey 的父总线
     spmi-pmic-arb 均缺失且未内建——模块可驻留，
     设备节点永不出现，probe 不发生。
  2. **USB/UFS 大概率 deferred probe 或降级**：dwc3/ufs 的
     clock（gcc-tuna/clk-rpmh）、pinctrl、regulator
     （rpmh-regulator）、interconnect（icc-rpmh/qnoc）、
     USB PHY（phy-msm-ssusb-qmp/eusb2）供应商缺失；
     `clk-qcom.ko` 只是库、本身不注册任何时钟。
     内核 dummy clock/regulator 可能让部分 probe 勉强
     通过（未知），但 UDC 出现与否（init 等 15 s）是
     第一道生死线。
  3. **顺序差异本身次要**：拓扑序满足符号依赖；原厂
     "供应商先行"靠的是闭包外模块，补齐供应商后
     相对序大概率可接受（推断，未证）。

## 4. init 逐件 insmod 失败不驻留风险

- **已证（init 逻辑）**：staging/init 按
  `l0-load-order.txt` 逐件 `insmod`，失败记
  `$STATE/modules.log` 并继续，汇总 marker
  `S1-MOD-<ok>-<fail>`；随后等 UDC 15 s，无则 park
  （`S1-NOUDC`，不重启循环）。无重试、无 deferred
  复查、无 `/sys/kernel/debug/devices_deferred` 记录。
- **推断（失败形态）**：
  - **级联失败**：任一被依赖件 insmod 失败，其后依赖者
    以 unknown symbol 连锁失败。级联面最大：
    `qcom_ipc_logging`（8 个直接依赖者）、`mca_sysfs`/
    `mca_log`（各 6）、`smem`（5）、`gh_rm_drv`（4）。
    marker 计数会放大单点故障，须看 modules.log 首败。
  - **驻留但不绑定**（更隐蔽）：init 返回 0、模块驻留，
    但 probe 因供应商缺失 deferred 或节点 disabled/
    父总线缺失永不绑定——`S1-MOD-63-0` 也可能 UDC/UFS/
    充电全无。计数不能当功能证据。
  - **init 期硬失败候选**（未知）：`gh_*`（Gunyah RM 在
    UEFI 路径下是否存在未知）、`sched-walt`/`metis`/
    `mist`（原厂极早期/第一阶段加载，晚加载语义未知）、
    CFI 未验（既有口径）。与内建重叠：63 件无一在
    modules.builtin 名单内（已证）。
  - **无黑名单冲突**（已证）：63 件均不在 vendor_boot/
    vendor_dlkm modules.blocklist。

## 结论（阻塞项）

1. **供应商闭包不完整是当前最大运行时阻塞**（推断，
   依据已证缺口）：符号依赖闭包 ≠ DT 供应商闭包。
   建议下一版闭包按 DT 供应商补：pinctrl-msm/tuna、
   gcc-tuna、clk-rpmh、rpmh-regulator、spmi-pmic-arb+
   qcom-spmi-pmic、i2c-msm-geni、phy-msm-ssusb-qmp/
   snps-eusb2、icc-rpmh/qnoc-tuna、qcom_hwspinlock、
   arm_smmu（是否必需未知），再重算闭包与 CRC/protected。
   本次按任务不改产物。
2. **运行时 FDT 必须含 dtbo 合并**（已证前提）：否则
   ufshc disabled、UFS PHY/充电节点不存在。
3. **init 证据面不足**（已证逻辑+推断）：建议探针版
   init 增加 deferred 列表、UDC/UFS/i2c 设备节点存在性
   记录，否则 63-0 计数会误导判定。本次不改产物。
4. firmware 直接请求面无阻塞（已证）；glink 对端存活、
   Gunyah、CFI、dummy 供应商兜底均为未知，须探针实测。

三道门（★备份+异地、绑哈希探针授权、签名定版）与
NO-GO/UNVERIFIED 口径不变。
