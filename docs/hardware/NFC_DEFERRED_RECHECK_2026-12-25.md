# NFC 后置清单复核（2026-12-25，主机侧只读）

UNVERIFIED，未组镜像、未碰设备。承
[SENSORS_FP_NFC_PREP_2026-12-25.md](SENSORS_FP_NFC_PREP_2026-12-25.md)
NFC 节与 [SENSORS_OFFLINE_2026-12-24.md](SENSORS_OFFLINE_2026-12-24.md)
§3，本线复算闭包、实查模块字符串与 stock config、清单复扫、
pin 求值。NFC 维持单独立项后置、L0 OUT，探针 NO-GO 不变。

## 闭包复算一致

三根（stm_nfc_i2c / nfc / gpio-mi-t1）重跑
`scripts/l0-module-closure.py --only-roots --allow-out`：
**26 件 / 1,942,730 B**，与登记逐件一致（vendor_boot 23 +
vendor_dlkm 1 + system_dlkm 2），missing 空。TEE 簇拖入
（qseecom_proxy/si_core_module/mem_object/smcinvoke_dlkm）复现。
签名面：`nfc.ko` 不在 NZ 降级名单
（`protected-intersection-nz.json` 全文 nfc 命中 0），原
「交集未逐件核」收窄为名单层无命中；唯一拒载面仍是原厂
rfkill（protected 15，假设 (a) 下须候选自建替代件，同
L1 WiFi 口径，替代件已证覆盖）。

## 新定性：双栈并存，绑定张力坐实为不匹配

- `stm_nfc_i2c.ko`（48,136 B）字符串实查：description=
  `NFC ST21NFC driver`，OF alias 仅 `st,st21nfc`，字符设备
  fops（st21nfc_dev_open/read/write/ioctl/poll）+ secure_zone
  日志 + st54spi 回调注册——是 ST ST21NFC 的 vendor 字符
  设备驱动，**不走内核 NFC NCI 子系统**。
- stock config 实查：`CONFIG_NFC=m`，但 `CONFIG_NFC_NCI`、
  `CONFIG_NFC_HCI`、`CONFIG_NFC_DIGITAL` 均未设。即 nfc.ko
  只是 GKI 核心在场，stock 通路是 HAL 直开字符设备。
- dtbo 节点 compatible 为 `qcom,sn-nci`（离线样本登记，
  本机 dtbo 本体不在本地树、U1 等同未证），与模块唯一
  alias `st,st21nfc` **不匹配**——该模块绑不上该节点。
  原「超集/改名/双供未知」收窄：至少样本 dtbo 形态下
  两者不是同一绑定关系；是否存在第二个 st21nfc 节点、
  或本机 dtbo 与样本不同，未证，不得反推本机芯片厂商。
- 清单复扫双栈实证：odm 同时有 NXP 栈
  （`nqnfc-service.nxp`、`nfc_nci.nqx.default.hw.so`
  504,880 B、libnfc-nxp 配置、ese/hce/hcef/uicc 权限）
  与 ST 栈（`nfc_nci.st21nfc.st.so` 200,560 B，vendor 侧
  `libstnfc-auth.so`/`libstnfc-streset.so`）。双供/超集
  形态在用户态同样成立，装配判别仍未知。
- 固件供给计数补齐：`vendor_a/lib64/qsn*.bin` 共 **18 件 /
  1,069,412 B**（qsn1 系列多时钟/角度变体 + qsn2all/
  qsn3all 小件），选份规则（型号/时钟对应）仍未知；
  vendor libnfc 配置仍 SN100/SN220/SN300 超集并存，
  型号不得定版。mi_t1_chip 定性仍开放。

## 用户空间：pin 有件，但通路不通

便携 Nix 2.36.1 对项目 pin 求值（aarch64-linux）：
neard 0.20、libnfc 1.8.0 均在 pin（求值级，未构建未运行）。
但 neard 依赖内核 NFC NCI 设备，stock 未开 `CONFIG_NFC_NCI`
且 vendor 驱动是字符设备形态——**有件 ≠ 可用**。Linux 侧
真通路二选一，均未立项：①补开 NFC_NCI + 主线 NCI 驱动
（须先定芯片型号，config 变更走 fragment/KMI 复核）；
②复刻 vendor 字符设备 ioctl 协议做用户态桥（协议未逆向，
且 szone/eSE 支付栈依赖未核）。原「neard/libnfc 用户空间
未定」口径修正为「件在 pin、通路阻塞在驱动形态」。

## 阻塞与残余

维持后置。开工前置缺一不开：本机芯片装配判别（dtbo 本体
或运行时节点一采）、绑定关系裁决、固件选份规则、
szone/eSE 策略、通路二选一定版、rfkill 替代件衔接。
闭包为符号口径非 DT 供应商闭包；供给为清单存在性非
可用性。探针 NO-GO、UNVERIFIED 禁刷不变；文档待下批
批量记账入包。
