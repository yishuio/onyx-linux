# V39 备选：CBCR 五时钟偏移证据清单（2026-12-27）

> 主机侧，零真机。结论：**不构建 V39**。
> 伊蕾娜判读：tuna CBCR 偏移公开查不到，只读也须
> live + vendor 双实证，补齐前不读。
> 本地复核一致：ACK 6.6 / 主线无 SM8735（tuna）gcc
> 驱动表（GCC_CLOCK_PLAN_2026-12-26），现
> gcc-sm8735.c 为 no-op provider，CBCR 偏移全未知。
> sm8550/sm8650 对照不构成实证，禁止按他机偏移
> 读/写（fail-closed 门禁 1/5）。

## 已实证（live 双采，GCC_CLOCK_PLAN）

- gcc：clock-controller@100000，compatible
  `qcom,tuna-gcc`，reg 0x100000+0x1f4200。
- ssusb 五时钟 ID：core 0x82 / iface 0x10 /
  bus_aggr 0x8 / utmi 0x84 / sleep 0x87。
- USB30 GDSC 0x139004，V36 大字 P3 ALREADY-ON，
  GDSC 非卡点（读数级）。
- V38 已备：repeater+tuning live 原文版，
  等电脑 RAM-only 上机；V38 结果出来前 CBCR
  不是关键路径（未知+NOREP2=0 才转 CBCR）。

## 未实证（缺一不可，双实证门禁）

| 项 | live 侧缺 | vendor 侧缺 |
|---|---|---|
| 五时钟 CBCR 偏移 | 安卓侧寄存器回读未采 | tuna gcc 驱动表未找到 |
| halt/CLK_OFF 位语义 | 同上 | 同上 |
| 父时钟/PLL/rate 表 | debugfs clk 摘要未采 | 同上 |
| BCR reset 偏移（0x14 等） | 未采 | 同上 |

## 补齐路径（按序）

1. vendor 源码：MiCode / vendor OSS 找 tuna
   （SM8735）gcc 驱动（gcc-tuna.c 类）与
   dt-bindings 时钟 ID 头，逐项核对五 ID 与偏移；
   找不到即维持 no-op，不降级用他机表。
2. live 只读补采（回安卓、用户批准后，一次采全）：
   - gcc 节点全属性（compatible/reg/#clock-cells/
     #reset-cells/power-domains 子节点）；
   - debugfs clk 摘要中 usb3 五时钟 rate/enable/
     prepare 计数（若 debugfs 可读）；
   - ssusb 节点 clocks/clock-names 原文复核。
   禁止盲扫 MMIO 猜 CBCR（错址可挂机）。
3. 双实证对齐后才开 V39 只读日志版：probe 读
   五 CBCR 原值打 `ONYX39-CBCR`，不写；
   判读 CLK_OFF/halt 位后，写使能另开单变量版。

## V38 hkub 独立验（补上，2026-12-27 本机实测）

`scripts/hkub-pack.py --verify
artifacts/v38-spmi-live-20261227-UNVERIFIED/ramdisk-hkub-v38.bin`
rc=0，32 项 PASS（magic/version/count/header_size、
四 entry bounds/align4k/crc32/reserved0、payload
magics、env offset/size/no-absolute-addrs/bootargs）。
entry sha256 与 manifest 一致：kernel
`b3fa19b5…`、initrd `c09783fd…`、dtb `6f9b53a9…`；
容器 sha256 `c9ec6ddb…`，15,622,144 B。
V37 文档注的「hkub-pack 独立验超时未完成」对
V38 不成立，已补齐。
