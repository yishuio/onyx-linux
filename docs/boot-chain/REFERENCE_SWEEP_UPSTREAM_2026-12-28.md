# 上游参考扫掠（2026-12-28，英文/上游，只读）

范围：lkml/lore、linux-msm、postmarketOS、GitHub，关键词 SM8735/tuna/dwc3/eusb2 repeater/gcc。重点 USB 枚举卡点。证据分级：上游补丁原文=单证（未合入者标在审），同 SoC 实证不得冒充 onyx。

## 与枚举卡点直接相关的新证据

1. **eUSB2 repeater squelch 覆盖（在审，2025-12）**：高通补丁给 repeater 加 `qcom,squelch-detector-bp`（-6000..1000 bp），调 HS 数据有效检测阈值电压；sm8750-mtp 用 preem=0x3、amplitude=0xa、squelch=-2000。意义：我们 param-override-seq 逐字带入方向获上游印证；若 V42/V44 静态全通仍未知，squelch/preem/amplitude 是 PHY tuning 的上游参数面，排在投票链之后。来源 lore linux-phy 2025-12-19 v3。
2. **GDSC hwmode 跨 suspend 保持（在审，2026-12-08）**：USB/PCIe GDSC 用 GenPD hwmode 由消费者请求保持开启，替代 PWRSTS_RET_ON；Nord/Glymur/QCS615/Shikra。意义：GDSC「本来开着」不等于枚举瞬间不被撤——与投票链时变撤回假设同向，V44 快照判读时对照 RET_ON 语义。
3. **dwc3-qcom firmware-managed 资源（在审，2026-12-09 v6，SA8255P）**：固件拥有时钟/GDSC/互连，Linux 只投 power/bus 两域；GDSC 掉电丢 Qscratch，resume 须 full reinit + 恢复 VBUS override。意义：Qscratch 丢失机制上游明示；我们的 VBUS 写落盘若在复位瞬间被 GDSC 撤回清掉，现象与 V36 相容。
4. **U-Boot lisa USB after loader（GitHub mateusseiboth/u-boot-lisa）**：gadget 结束 device_remove 关 GDSC，QSCRATCH 的 PIPE 时钟源与 VBUS valid 丢失，下一个 gadget 无 pull-up。修法每 gadget probe 重设 QSCRATCH 且 remove 不关电源域。意义：我们 U-Boot 阶段不碰 USB，与此不同；但 Linux 侧 gadget 重绑（V36 已做）若 GDSC 被关过，QSCRATCH 须重设——V44 快照含 QSCRATCH 三寄存器可判。
5. **USB RCG 注册 park（6.6 stable，sm8550）**：clk_rcg2_shared_init 把 master_clk_src park 到 XO 会弄坏 USB-C host，须 skip parking。意义：V42 force ROOT_EN 后若 CFG 源被 park，ROOT_OFF 清不等于有效时钟——Gemini「假清零」提醒的上游先例，V43 CFG 只读覆盖。
6. **eUSB2 中断处理（在审，2026-07）**：host 远程唤醒 DP/DM 中断按速度互换，新增 qcom,has-eusb2-phy。host 侧问题，gadget 枚举不直接相关，登记备查。
7. **SM8750 USB 上游（2025-10 v7）**：DWC3 rev200a + QMP v8 + M31 eUSB2 PHY。tuna 同代际参考，寄存器不可移植。

## 移植形态参考

- pa2q-pmos（SM8750 三星，GitHub）：厂商内核 + pmOS，CDC-NCM gadget 172.16.42.1 SSH，splashcon 无 UART 可见性。形态可借，驱动不可借。
- OnePlus 13s pagani（SM8750，pmOS wiki 镜像）：主线 7.1 + Silicium UEFI，USB 网络未测、OTG 部分。说明 SM8750 主线 USB 仍在补齐。
- tuna-usb.dtsi（lineage sm8735 devicetrees）：qcom,use-eusb2-phy、core-clk-rate 200MHz、interconnect MASTER_USB3_0、dummy-supply apps_smmu。与我们 live 采集对照源。

## 结论

无改变直发 V42 的新证据；三条机制（GDSC 撤回清 Qscratch、RCG park 假清零、squelch 阈值）分别对应 V44 快照、V43 CFG、PHY tuning 三个备选判读面，顺序不变：V42 → stuck=0 先 V44 → CFG/phy_aux → tuning。
