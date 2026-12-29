# 音频基线变体评估组装（2026-12-26，分线）

主机侧组装，零写入：未上机、未刷写、未重启、未执行首启。
产物 UNVERIFIED 禁刷。研究包攒批，本线不重打包。

## 样本口径（非本机实测）
- 来源：dtbo 离线样本解析（AUDIO_CHARGING_OFFLINE_2026-12-24）
  + AUDIO_PREP_2026-12-25。板级节点由 dtbo fragment 注入，
  基底 DTB 只有 SoC 级 LPASS/sound 节点。
- WCD9378：`qcom,wcd9378-codec`，split-codec，TX/RX
  SoundWire slave（va/rx-macro），mobile non-SDCA 推定。
- 双功放/声道：AW882xx@0x34/@0x35（L/R，hal_monitor，
  aw-cali-mode=none，irq GPIO127/129）+ SIA9187@0x6c/@0x6d
  （L/R，digital PA）；共享 reset GPIO124/128、spksw GPIO183。
  AW PID 未定（8 候选含 2308）；ACF `aw882xx_acf.bin`
  供给实证，SIA `sipa.bin` 供给实证。
- 内核闭包样本口径 63 件并集（vendor_dlkm 为主），
  CRC/protected 静态零面；H-PD-2 仍 BLOCKED：pd-mapper/
  adsprpcd 用户态件缺失、ADSP 四路共享单点、audiopd
  时序未知。音频保持 L2/OUT，L0 静音口径不变。

## 关键发现：驱动缺口（与触控同构）
- ACK 6.6.77 树内**无 WCD9378 驱动**（最接近
  WCD938X/WCD938X_SDW）、**无 SIA91xx 驱动**、
  AW 只有 `SND_SOC_AW88261`（对应 PID 2308 候选，
  本机 PID 未证，不得宣称匹配）。
- 无 SM8735 LPASS/SoundWire 控制器驱动数据、无
  tuna-gcc/tlmm 数据；ADSP/Q6/audiopd 链不在本变体范围。
- 本变体预期：ALSA 框架在，声卡不出现；此为设计内
  预期，非失败判据混淆项。真出声需 WCD9378/SIA 驱动
  移植或厂商模块链 + pd-mapper 证据，属后续独立线。

## 变体（累积于触控变体之上）
- config: audio.fragment（over touch）：
  SOUND/SND/SND_SOC/SOUNDWIRE/SOUNDWIRE_QCOM/
  SND_SOC_QCOM_SDW/SND_SOC_WCD938X(_SDW)/
  SND_SOC_AW88261/LPASS 五 macro 全内建 =y。
  定版 719 个 =y（触控变体 684），audio.config
  SHA256 edded1cc…d10。
- 内核构建 rc=0（ACK 6.6.77，aarch64 gcc 13.3，-j2；
  flex/bison 本地解包工具链）：Image 5,398,536 B
  SHA256 03b3a1c7…0e5。
- DTB: audio.dtsfrag = touch.dtsfrag + audio-sample
  节点组（aw882xx@34/@35、sia9187@6c/@6d、
  wcd9378-codec，全部 status=disabled，DTS 内标注
  SAMPLE-UNVERIFIED）。I2C/LPASS/SoundWire 控制器
  地址、GPIO/pinctrl/clocks/regulator 不转写
  （未知/无驱动数据，不 invent 地址）。DTB 5,510 B。
- initrd: initramfs-audio.cpio.gz 852,432 B SHA256
  e898d116…a61。diag init 加音频段（只读）：
  /proc/asound/cards、/dev/snd、/sys/class/sound，
  dmesg 关键词加 snd/wcd/aw882/soundwire/lpass/alsa；
  **不播放、不写 mixer**；保留 ttyGS0 shell 与分页。
  sh -n OK，cpio newc owner 0:0 mtime 0 可复现打包。
- bootargs 与触控/UFS 变体同串（maxcpus=8，ttyGS0
  最后），未新增变量。
- 整镜像 7,124,992 B（768 MiB 上限 0.88%）SHA256
  a6f58870…2e0，静态验收 19/19，布局候选
  0xa8000000/0xb62e0000 SAFE（零余量已知）。
  产物 artifacts/variants-20261226-UNVERIFIED/audio/。

## 判读与残余
- 只证明主机侧可组装（config/DTB 可编译、静态验收过），
  不证明真机音频。预期：无声卡、无 /dev/snd 节点。
- 残余：①live 补采音频节点双采（通道恢复后，含
  I2C/LPASS/SoundWire 控制器地址与 AW chip id 只读）；
  ②WCD9378/SIA9187 驱动移植评估；③AW PID 判别；
  ④H-PD-2 pd-mapper/adsprpcd 证据；⑤ACDB/mixer
  选套与 hal_monitor 运行时行为。
- 执行 go/no-go 不变：组装就绪，执行 no-go，
  等用户确认首启那一步。
