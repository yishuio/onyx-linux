# 触控输入变体组装（2026-12-26，分线）

主机侧组装，零写入：未上机、未刷写、未重启、未执行首启。
产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。

## 只读补采：通道不通，未完成
- 2026-12-26 多次经 onyx-ssh 只读补采 NT38771 节点，
  通道均 `nc: proxy read: Broken pipe / Connection closed`
  （Termux 通道当前不通，可能主线占用或通道已掉）。
  双采未完成，原始件目录
  `backups/live-tree-touch-20261226-private/` 仅空文件，
  不作证据。通道恢复后须补采：novatek 节点全属性、
  spi@a90000、/proc/bus/input/devices（脱敏），双采 diff。
- 本变体触控字段来源：dtbo 离线样本解析
  （DTBO_PANEL_TOUCH_2026-12-24，样本级非本机实测）：
  novatek@0 compatible `novatek,NVT-ts-spi`，target
  qupv3_se4_spi（spi@a90000），SPI max 19.2 MHz，
  irq GPIO78，lcd_id GPIO27/46，18×39 几何。
  本机双供（tm/csot）仍未知。

## 关键发现：无驱动可绑
- ACK 6.6.77 树内 novatek 驱动只有
  `TOUCHSCREEN_NOVATEK_NVT_TS`（Novatek NT11205，depends
  I2C），**没有 `novatek,NVT-ts-spi` / THP 驱动**。
  本变体 DTB 节点预期无驱动绑定，evtest 诊断预期
  无 novatek event 节点；真触控需厂商 THP 驱动移植或
  自研 SPI 协议驱动，属后续独立线，不在本变体范围。

## 变体（累积于 UFS 只读变体之上）
- config: touch.fragment（over ufs-readonly）：
  INPUT_EVDEV/INPUT_TOUCHSCREEN/SPI/SPI_MASTER/
  QCOM_GENI_SE/SPI_QCOM_GENI/I2C/
  TOUCHSCREEN_NOVATEK_NVT_TS 全内建 =y。
  定版 684 个 =y（UFS 变体 677），touch.config
  SHA256 7841b008…b47。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2）：
  Image 4,857,864 B SHA256 3a7ee0f8…02e，
  image_size 0x4f0000。
- DTB: touch.dtsfrag = ufs-readonly.dtsfrag + spi@a90000
  （qcom,geni-spi，reg 0xa90000+0x4000）+ novatek@0
  （reg 0，spi-max-frequency 19200000）。
  GPIO/pinctrl/clocks/regulator 引用不转写（样本字段 +
  无 SM8735 tlmm/gcc 数据，靠遗留状态，DTS 已标注）。
  DTB 4,987 B。
- initrd: initramfs-touch.cpio.gz 852,335 B SHA256
  733616fe…899。diag init 加触控段（只读）：
  /proc/bus/input/devices、/dev/input、event 节点名，
  dmesg 关键词加 novatek/touch/input/spi/geni；
  保留 ttyGS0 shell 与分页。sh -n OK。
- bootargs 与 UFS 变体同串（maxcpus=8，ttyGS0 最后），
  未新增变量。
- 整镜像 6,600,704 B（768 MiB 上限 0.82%）SHA256
  cfce9d41…324，静态验收 19/19，布局候选
  0xa8000000/0xb62e0000 SAFE（零余量已知）。
  产物 artifacts/variants-20261226-UNVERIFIED/touch/。

## 判读与残余
- 只证明主机侧可组装（config/DTB 可编译、静态验收过），
  不证明真机触控。预期结果：GENI SPI 控制器可能枚举，
  novatek 节点无驱动、input 无触控事件——此为设计内
  预期，非失败判据混淆项。
- 残余：①live 补采双采（通道恢复后）；②THP 驱动
  移植/自研评估；③GPIO78 中断与 pinctrl 转写需
  tlmm 驱动数据；④双供 strap 电平。
- 执行 go/no-go 不变：组装就绪，执行 no-go，
  等用户确认首启那一步。
