# NFC + 震动基线变体评估与组装（2026-12-26）

主机侧组装，零写入：未上机、未刷写、未重启、未执行首启。
产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。

## 评估结论（样本口径）

### NFC：双栈不匹配坐实，维持后置

- 样本 dtbo 节点 `nq@28` compatible `qcom,sn-nci`
  （I2C 0x28、irq GPIO55、ven GPIO114、clkreq GPIO115、
  `qcom,sn-szone=enable`；SENSORS_OFFLINE_2026-12-24 §3），
  指向 NXP SN 系列，具体型号无字符串、不得定版。
- vendor `stm_nfc_i2c.ko` 是 ST21NFC 字符设备驱动，
  OF alias 仅 `st,st21nfc`，**绑不上 `qcom,sn-nci` 节点**
  （NFC_DEFERRED_RECHECK_2026-12-25）；stock
  `CONFIG_NFC=m` 但 NCI/HCI/DIGITAL 均未设，通路是
  HAL 直开字符设备，不走内核 NFC 子系统。
- odm 双栈并存：NXP `nqnfc-service.nxp` +
  `nfc_nci.nqx` 与 ST `nfc_nci.st21nfc.st`，装配判别
  未知；固件 `qsn*.bin` 18 件选份规则未知，
  szone/eSE 支付栈未核，mi_t1_chip 定性开放。
- 本线实查 ACK 6.6.77 树：有 `st21nfca`（compatible
  `st,st21nfca-i2c`，HCI 形态，与 vendor st21nfc
  字符设备不是同一驱动）与 `nxp-nci`（compatible
  `nxp,nxp-nci-i2c`），**两者都绑不上样本两个
  compatible**。内建只证明 NFC 核心/NCI/HCI 栈骨架
  可编译，预期无 NFC 设备出现。neard/libnfc 在
  Nix pin 但通路阻塞在驱动形态（承 NFC 复核）。

### 震动：AW8697/SIH6887 双供，ACK 无驱动

- 样本 dtbo 双供节点（fragment@61，qupv3_se5_i2c）：
  `aw8697_haptic@5A`（`awinic,awinic_haptic`，
  AW8697/AW86927 超集参数并存）与
  `sih6887_haptic@6B`（`silicon,sih_haptic_688X`），
  共用 reset GPIO38 / irq GPIO135，f0 预置均 1700，
  同一 LRA（0809）两种驱动 IC，本机装配未知
  （SENSORS_OFFLINE §2.1）。模块侧
  `aw8697-haptic.ko` / `si_haptic.ko` 双件对应；
  RTP 波形约 170 件为可选资源，本变体不打包。
- PMIC LDO 路径 `qcom,vibrator@df00`
  （qpnp-vibrator-ldo，3.0 V）与 SWR haptics
  （disabled）并存，哪条为实际通路未知。
- 本线实查 ACK 树 input/misc：**无 AW8697/AW86927、
  无 SIH6887 驱动**（grep Kconfig/Makefile 零命中）。
  `INPUT_FF_MEMLESS` 内建只备 force-feedback 核心，
  无硬件驱动即无震动设备，预期判读与此一致。

## 变体（累积于蓝牙变体之上）

- config: nfcvib.fragment（over bt）：NFC/NFC_NCI/
  NFC_HCI/NFC_SHDLC/NFC_ST21NFCA_I2C/NFC_NXP_NCI/
  NFC_NXP_NCI_I2C + INPUT/INPUT_EVDEV/
  INPUT_FF_MEMLESS/INPUT_MISC 全内建 =y。
  定版 792 个 =y（蓝牙变体 780）。
  nfcvib.config SHA256 b1fcbf2a…e95。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2；
  bc/flex/bison/dtc 为本地解包 noble 工具，未装系统）：
  Image 6,592,520 B SHA256 41f6585c…042。
- DTB: nfcvib.dtsfrag = bt.dtsfrag + 样本节点
  `qcom,sn-nci`、`st,st21nfc`、`awinic,awinic_haptic`、
  `silicon,sih_haptic_688X`，均 **status=disabled**，
  无 I2C 总线/GPIO 引用（live tree 未采，不 invent）：
  不 probe、不刷卡、不震动。DTB 5,316 B
  SHA256 c3101283…fdc。
- initrd: initramfs-nfcvib.cpio.gz 852,336 B
  SHA256 8bce4256…10c。diag init 加 NFC/震动只读
  诊断段（/sys/class/nfc、/dev nfc/st21 过滤、
  /sys/class/input、/proc/bus/input/devices 摘要、
  platform devices nfc/haptic/vibr 过滤），
  **不刷卡、不写 eSE、不发震动事件**；保留分页循环。
  预期判读：nfc 类为空、input 无 haptic 设备即与
  驱动缺口一致，不算回归。
- bootargs 与蓝牙变体同串，未新增变量。
- 整镜像 8,370,176 B（768 MiB 上限 1.04%）
  SHA256 e902c083…fce，静态验收 19/19，布局候选
  0xa8000000/0xb62e0000 SAFE（零余量已知）。
  产物 artifacts/variants-20261226-UNVERIFIED/nfcvib/。

## 未关闭 / 后续

- NFC 维持单独立项后置、L0 OUT：本机芯片装配判别、
  绑定关系裁决、固件选份、szone/eSE 策略、通路
  二选一（补 NCI 驱动 vs 字符设备用户态桥）均未定，
  本变体不解锁 NFC 功能。
- 震动本机供货（AW8697/AW86927 vs SIH6887）与
  PMIC LDO 实际通路未判别；驱动移植未立项，
  ff-memless 只是核心骨架，L2 判定不变。
- live tree NFC/震动节点 I2C/GPIO/supply 引用未采
  （只读补采可做，须用户确认那一步）。
