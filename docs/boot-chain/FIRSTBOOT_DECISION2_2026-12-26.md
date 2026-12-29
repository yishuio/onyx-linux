# 首启决策包一页（第二版，2026-12-26）

> supersede `ACCEPTANCE_DECISION_2026-12-26.md` §2 决策包
> （旧版不改不删）。主机侧材料，未上机执行；全部产物
> UNVERIFIED 禁刷。首启执行仍等用户针对那一步明确确认，
> 未签不执行；本文不构成授权。

## 结论一句

组装就绪、证据比第一版厚了一层（live tree 已采、QEMU
systemd 到 Multi-User、装配判别关闭），**执行仍 no-go，
只剩 ABL 落点 prevbl 回读这一项要在首启观察内单点
复核**；framebuffer 借用值仍是已知放行。

## 自第一版以来的增量（证据等级）

- **live tree 实测关闭**：双采逐字一致，GIC/PSCI/MPIDR/
  memory/reserved 实测回填，真实组装整镜像 5,089,280 B
  SHA256 `19615453…cf6fd`，静态验收 19/19，布局候选
  `0xa8000000`/`0xb62e0000` SAFE（`0x90000000` UNSAFE）。
- **补采二关闭装配判别**（本机实测）：面板 CSOT（非
  天马，GPIO27 high/GPIO46 low 与固件名互证）、触控
  NT38771 SPI GPIO78、NFC 为 NQ/sn-nci（非 ST21）、
  震动 AW8697、指纹 Goodix ofilm。驱动缺口结论不变。
- **QEMU systemd 成立**：真实 closure switch_root →
  Reached Multi-User System（Startup 6.573s，无 panic）；
  systemd 必需集已回填 rootfs 变体（765 个 =y，整镜像
  9,091,072 B `4f41a307…60f`，验收 19/19，QEMU 复测
  Multi-User）。只证明主机 QEMU，不证明真机。
- **SSH 登录冒烟：待定**（QEMU 线在跑，结果未回；
  回来后只更新本行，不改门禁）。
- **合并内核**：18 份 fragment 合并 1079 个 =y、0 模块，
  Image 10,659,848 B `99f1f3bb…960`，冲突 11 个单列，
  USB 取 DWC3 双角色 + configfs。首启仍用单变量最小
  变体，合并内核不进首启。
- **configfs gadget**：ACM(ttyGS0)+ECM(usb0 10.42.0.2/24)
  双 function 共存，QEMU dummy_hcd 冒烟 PASS，整镜像
  12,498,944 B `81d52a31…92af` 验收 19/19。真机 DWC3/
  PHY 遗留状态与 otg 切换未实测，属第二阶段。

## go/no-go 勾选（执行前逐项打勾）

- [ ] 用户针对首启执行那一步明确确认（签字栏 go）
- [ ] 整镜像哈希与清单一致（首启镜像 SHA256 见签字栏）
- [ ] 静态验收 19/19、布局验算 SAFE 复核过
- [ ] 观察分工：操作者/记录者/拍照者、窗口时段
- [ ] 回滚路径确认（见下）、硬件强制重启方式确认
- [ ] 已知放行知情：framebuffer 借用、ITS 省略、
      maxcpus=1、USB 未开、watchdog 未知、fbcon/字体校准
- [ ] UFS 步不在本次范围（时钟链签字未签，不执行）

任一未勾 = no-go，停在组装就绪，不上机。

## 观察判据与回滚

- 五阶段看：ONYX-BOOTI 回读（prevbl 基址单点复核布局，
  对不上立即停）→ 内核横幅 → INIT-START → 诊断分页 →
  INIT-DONE 循环。黑屏不等于死机，纯色不作 PASS；
  simpledrm 非判据，以 init 串口/分页为准。
- 全程 RAM-only 不写分区；出现写分区提示、回 Android
  异常、数据完整性疑问立即停。
- 回滚：优先等 U-Boot 兜底 sleep 60 reset 回 Android；
  失败单变量回滚上一成功哈希；同类连败 3 次止损换策略。
- 超时口径：60/60/120 与 5 分钟观察窗（既有设计）。

## 签字栏

go / no-go（圈一）　签字人＿＿＿＿　日期＿＿＿＿
首启整镜像 SHA256＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿＿
备注（放行项/窗口）＿＿＿＿＿＿＿＿＿＿＿＿＿＿

## 未关闭

- ABL 落点 prevbl 回读（首启观察内关闭）、framebuffer
  借用、fbcon/watchdog/字体校准、SSH 冒烟待定。
- 全部产物 UNVERIFIED 禁刷；研究包攒批，本次未重打包。
