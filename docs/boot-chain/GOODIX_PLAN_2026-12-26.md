# Goodix 指纹接入方案设计（2026-12-26）

主机侧方案设计，零写入：未上机、未刷写、未录指纹、
未读模板。产物口径 UNVERIFIED 禁刷。研究包攒批，
本线不重打包。避开 SSH 线。

## 证据基线

- 本机实测装配（LIVE_COLLECT2 双采一致）：节点
  `xiaomi_fingerprint`，compatible `xiaomi,xiaomi-fp`，
  status ok，gpio_irq GPIO131，vendor_names
  `O10U_n2_113_311`；`persist.vendor.sys.fp.vendor=
  goodix_fod`，模组 ofilm。**本机装 Goodix FOD，
  jiiov 未装配**，双供未知已关闭。
- 样本级字段（未本机复核）：reset GPIO130、
  `fp_3v3_vreg-supply` → L16B 3.3 V
  （FINGERPRINT_VARIANT_2026-12-26）。
- 驱动缺口（本线前序实查）：ACK 6.6.77 无
  `xiaomi,xiaomi-fp` 绑定、无 Goodix FOD 驱动
  （goodix 命中只有触控与 HID）；伊蕾娜深查转达
  Goodix exact 传感器型号查不到（未本地复核原文，
  引用标转达）。变体 DTB 节点保持 disabled，
  SPI 核心内建不改变排除结论，L0 OUT 不变。

## TEE / HAL 边界（设计前提，不绕过）

- 模板录入、存储、匹配在 TEE（QTEE/TA）侧；
  AP 侧 vendor biometrics fingerprint V5 / qti
  fingerprint HAL 只是通道。Linux 侧即使补出 SPI
  驱动，也只拿到传感器原始帧通路，解锁不了
  录入/解锁/支付闭环。
- 硬边界：不读模板、不碰 persist 指纹数据、
  不尝试绕 TEE、不提取 TA、不伪造匹配结果。
  支付与系统解锁闭环留 HyperOS。
- 因此本方案目标不是「Linux 指纹解锁」，而是
  分阶段证明 AP 侧通路存在性，并为将来
  fprintd/libfprint 类用户态预留判据；任一阶段
  失败不影响 PIN 登录主线。

## PIN 优先判据（定版）

1. NixOS 登录/解锁默认 PIN/密码，指纹永不作为
   唯一因子；指纹未通前不设任何依赖它的流程。
2. 指纹接入验收不看「能解锁」，只看分阶段
   判据（下节）；判据未过不进下一阶段，
   不以样本/他机驱动冒充本机通路。
3. 失败单变量回滚：节点回 disabled、config
   fragment 撤下，PIN 主线不受影响。
4. 涉及录入真实指纹、读模板、写 persist 的
   步骤一律不在本方案内；将来若立项，须用户
   针对那一步明确确认。

## 分阶段方案（每阶段独立判据）

- **阶段 0（已完成）**：装配判别 + 变体组装。
  判据：本机实测 Goodix ofilm、节点 disabled、
  静态验收 19/19。已满足。
- **阶段 1（只读枚举）**：首启后 init 只读列
  platform/SPI 设备与 GPIO131 中断计数，
  不发 SPI 事务、不上电时序试探。
  判据：节点枚举与 live tree 一致、无驱动绑定
  即预期，不算回归。
- **阶段 2（驱动骨架，主机侧）**：绑 compatible
  的空驱动骨架（probe 只记日志、帧读取
  -ENOSYS），类触控骨架做法；exact 型号与
  SPI 挂载点未定前不写寄存器序列、不照抄
  他机 Goodix 驱动参数。
  判据：编译 rc=0、QEMU/静态验收过、
  未并入首启镜像。
- **阶段 3（TEE 通路评估，纸面）**：评估 QTEE
  TA 接口公开依据与 HAL 通道可复用性；
  查不到即停在纸面，不升级不存在。
  判据：有公开来源才立项，无来源维持
  PIN 优先 + HyperOS 闭环。
- **阶段 4（用户态预留）**：仅当阶段 2/3 均过，
  才评估 fprintd/libfprint 适配与 PAM 集成，
  且指纹只作第二因子、PIN 兜底。
  判据：真登录 + 重启复现 + PIN 回退三者齐。

## 未关闭 / 风险

- Goodix exact 传感器型号、SPI 总线挂载点、
  reset/supply 本机复核未采；补采须只读且
  用户确认，身份/模板数据不采。
- FOD 光学通路依赖面板/DPU（CSOT DDIC 未定），
  指纹阶段 2 之后与 DPU 线耦合，不单独承诺。
- TA/HAL 为闭源通道，阶段 3 大概率停在纸面；
  这不阻塞 NixOS 日常使用，PIN 主线先行。
