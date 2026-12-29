# 相机接入方案设计（2026-12-26）

主机侧设计，零写入：未上机、未刷写、未重启、不改记忆。
产物口径 UNVERIFIED 禁刷，研究包攒批，本线不重打包。
避开 SSH 线。承 CAMERA_PREP_2026-12-25 冻结口径（相机排除
L0/L1、L2 不预承诺、单独立项）与 CAMERA_VARIANT_2026-12-26
骨架变体；本文只在三摄装配定版后划清 camss 边界与接入
顺序，不改分级、不构成立项承诺。

## 定版输入（本机实测）

- 三摄装配定版（GAP_COLLECT 双采一致，MEASURED3 升级标注）：
  主摄 Ofilm **IMX882**（`onyx_ofilm_imx882_wide`）、超广 AAC
  **OV08F**（`onyx_aac_ov08f_ultra`）、前摄 AAC **OV20B40**
  （`onyx_aac_ov20b40_front`）；模组 id back_main=0x80 /
  back_ultra=0x370 / front_main=0x71。LYT-600 猜测作废。
  双供判别问题关闭，tuned/校准选份随之收敛到单供一份，
  但 tuned 件仍为专有件，不打包、不入研究包。
- 拓扑实测（LIVE_COLLECT3）：cam-sensor0/1/2 三路（cci0/cci1）
  + csiphy0-4 在 HyperOS 下已绑定；actuator GT9764BER、
  eeprom GT24P128F/GT24P64F 在供给清单。camcc 节点在 live DT
  （GAP_COLLECT 时钟控制器清单），compatible 与时钟 ID 未采，
  仅样本级 `camcc-tuna` 闭源闭包口径。
- 未采/未知：CSI 通道映射（哪摄走哪路 csiphy、lane 数/速率）、
  供电轨/上电时序、MCLK 频率、reset/standby GPIO、OIS 拓扑、
  CCI 从地址、EEPROM 内容与校准读取路径。以上均不得 invent，
  须只读补采或 dtbo/vendor 只读反编译定版（原文不入包）。

## camss 边界（本线实测 ACK 6.6.77 树）

- `drivers/media/` grep `imx882|ov08f|ov20b40` 零命中；
  `drivers/media/i2c/` 有 imx219/258/355/412 等与 ov08x40，
  无三颗目标驱动。ov08x40 与 OV08F 为不同传感器，不得混同
  或改名套用。
- camss（`VIDEO_QCOM_CAMSS`）compatible 表只到
  msm8916/msm8996/sdm660/sdm845/**sm8250**-camss，无
  SM8735/tuna 资源表（CSIPHY/CSID/VFE/CCI 地址、中断、
  时钟、复位、IOMMU SID 全缺）。即 ACK 内 camss 对 onyx
  是**不可绑定的骨架**：开 CONFIG 只证明 MEDIA/V4L2 栈
  可编译（CAMERA_VARIANT 已验 791 个 =y、验收 19/19），
  不产生 /dev/video*、不出帧，节点保持 disabled 正确。
- 厂商路径为闭源闭包：camera/cameramsger/camcc-tuna 等
  67 件 / 11,808,480 B（CAMERA_PREP 实算），拖入
  Gunyah/qseecom、q6v5_pas（ICP remoteproc）、mem_buf、
  synx/hw_fence 等簇；ICP 固件 `CAMERA_ICP*.elf` 多变体
  选份规则未知，ISP/3A/CHI 全闭源。**该闭包不移植、
  不内建**：模块能加载 ≠ 能出帧，且与 NixOS 主线化目标
  相悖。可用相机（ISP/3A/libcamera pipeline + tuning）
  维持排除口径。
- 相邻代先例（伊蕾娜转达，未本地复核原文）：SM8550/8650
  CAMSS raw 进主线、SM8750 仍评审路线，IFE/ICP 为 RFC。
  只作节奏参考，不得推断 SM8735 已有支持，不得套
  SM8750 资源表到 onyx（同 SoC/相邻代不冒充 onyx 实证）。

## 接入顺序（设计，逐级门禁）

1. **只读定版拓扑**（前置，缺一不开）：补采 live tree 相机
   节点全集——csiphy/csid/vfe/cci 地址与中断、camcc
   compatible 与时钟 ID、三摄 CCI 地址/供电/reset/MCLK、
   CSI lane 映射。只读、脱敏、原始件私有不入包。
2. **camcc 时钟表新建**：与 GCC_CLOCK_PLAN 同批，表查不到
   须新建，不照抄相邻代；dispcc no-init-park 类保守策略
   同样适用于 camcc，未签字不初始化。
3. **camss 资源表新写**：为 SM8735 新增 camss resources
   （CSIPHY×5/CSID/VFE/CCI/IOMMU），compatible 新登记；
   先 TPG（测试图）出帧验证 CSID/VFE RDI 通路，再接
   真传感器。TPG 不过不进下一步。
4. **传感器驱动新写**：三颗均无主线驱动，按 CCI/I2C
   subdev 新写（寄存器表来源须公开或自有只读反编译，
   专有 tuned 不作驱动依据）；顺序建议前摄 OV20B40 →
   超广 OV08F → 主摄 IMX882（主摄含 actuator/OIS，
   最后）。每颗单独 RAW10 抓取验收，不承诺 3A。
5. **用户态**：libcamera Soft ISP 为唯一现实路线（转达
   推断），uncalibrated tuning 只算 bring-up 出图，
   不得称可用相机；色彩/AWB 逐 sensor+镜头调校后置。
6. **ICP/IFE/OPE**：RFC 未合入前不接；CAMX CHI 专有链
   不进 NixOS。HDR/MFNR/EIS/AI3A 不承诺。

## 验收与回滚判据

- 每级单变量：TPG 帧 → 单摄 RAW → 三摄 RAW → Soft ISP
  预览；任一级失败回滚到上一级 disabled 节点状态，
  不连带改其他子系统。
- 负向检查维持：L0/L1 验收中 HAL 缺席、ICP 不自启、
  /dev/video* 为空与驱动缺口一致不算回归。
- 隐私指示（录制指示灯/权限）方案未定前，不开真摄流；
  拍照/开流/加载 ICP 固件均须单独授权与立项。

## 边界

装配定版只降低 RAW 立项的信息门槛，不构成接近可用。
camss 在 ACK 内为不可绑定骨架，SM8735 资源表、camcc
时钟表、三颗传感器驱动均为新建工作量；拓扑字段未采前
不写 DT 地址。首启 no-go、UNVERIFIED 禁刷不变。
