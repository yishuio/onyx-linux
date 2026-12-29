# ONYX-LINUX 阶段总结二版（2026-12-26 傍晚）

supersede STAGE_SUMMARY_2026-12-26.md（一版不改不删）。
目标：Redmi Turbo 4 Pro（onyx）NixOS ARM64 与 HyperOS 共存，先证明启动路径；不复现 HakiOS/XNU，只借 ABL 吃 gzip U-Boot 入口证明。
本日全部主机侧/只读，零真机写入（fastboot 只读复查除外，无刷写），产物 UNVERIFIED 禁刷，研究包攒批。
首启用户决定先放着，执行仍 no-go，未签不执行。

## 今日成果（全日）

- **启动链**：U-Boot 隔离构建+booti env 定版（ONYX-BOOTI echo/ONYX-FAIL 回滚）；HKUB 工具自测 46/46；最小内核 514 =y、诊断 initramfs、DTB 工具、布局检查、主机验收；首启决策包已到第三版（FIRSTBOOT_DECISION3）。
- **真机只读实测全定版**：live tree/补采二/全量补采/缺口采集/全量采集多轮双采一致。面板 CSOT（非天马）、触控 NT38771 SPI/THP、NFC NQ SN（非 ST21）、震动 AW8697（代际待 chip ID）、指纹 Goodix ofilm、无线 WCN7750 集成式、UFS SK hynix、充电 bq27z561+sc8581+hl7603、GPU Adreno 825 gen8-6-0、主摄 Ofilm IMX882/超广 OV08F/前摄 OV20B40、音频 WCD9378+2×AW882xx、传感器 LSM6DSV+MMC56x3X+TSL2522、thermal 74 区、reserved-memory 55 项全表、CPU 频率表、背光 max 16383。
- **深度模式复查（用户插线，fastboot 只读）**：getvar 与上午一致；oem device-info 定版 Device unlocked=true、critical unlocked=true、Verity=true，A6 关闭；vbmeta rollback_index=0 flags=1、vbmeta_system=1769904000 flags=0，A5 关闭；overlayfs 22 条尾巴关闭。
- **⚠️ B 槽损坏（用户确认）**：无法进系统，后续禁止切槽、只走 A 槽，A/B 双槽回滚假设作废。fastboot reboot fastboot 后闪屏循环，normal reboot/recovery 未恢复，fastboot continue 成功——禁止再进 fastbootd，闪屏循环优先 continue。手机已恢复桌面、通道全通。
- **变体群**：全变体合并内核 1079 =y、configfs gadget ACM+ECM、实测变体一/二/三（样本标注升级本机实测，删 ST21/SIH6887/wcd939x），静态验收均 19/19、布局 SAFE。
- **NixOS rootfs**：closure 581 paths、ext4 4 GiB；QEMU 到 Multi-User（6.573s）；systemd 必需集回填；generation 切换/回滚演练（只证机制）。
- **SSH 修通（主机 QEMU）**：dropbear 公钥 PASS；toplevel OpenSSH 公钥登录两次 PASS（uid=1000 wheel，sudo 得 root）。主因冒烟内核缺 FILE_LOCKING/POSIX_TIMERS/HIGH_RES_TIMERS/POSIX_MQUEUE/FANOTIFY 五项，补后 881 =y 通；UsePAM 判据定版（锁定账号必须 yes）。五项回填真机变体并行线处理中，验收前首启镜像不得宣称含 SSH 修复。
- **方案二版群**（均零写入、fail-closed、单变量回滚）：CSOT dtbo（MiCode 无 o10u 该路关闭，自有 dtbo 反编译为唯一现实源，执行待用户决定）、GCC 时钟骨架、NFC binding 草案、AW8697/Goodix/触控二/WCN7750（ath12k 硬阻塞）/传感器二（SSC QMI 唯一通路）/音频二（H-PD-2 仍 BLOCKED）/相机二（camss 无 SM8735）/GPU 二（zap 保全、软渲染首版）/DPU 二（dispcc 无表 no-init-park）/modem 二（QRTR 与 IPA 两链独立）/电源热二（guard 标定前不接线）/视频二（iris 软编唯一承诺）/蓝牙二/USB 二（gadget 先行）。伊蕾娜增量深查多批并行，转达未本地复核，多为表查不到须新建/fail-closed。
- **研究包**：1322 条目版已分享伊蕾娜（回归 117 pass/0 fail/17 skip），她已核对多版一致；FULL_COLLECT 更新与本总结攒批下一版带上。
- **电脑侧**：Windows 只读核查完成（platform-tools 37.0.3、C 盘空闲约 178.6 GiB）；用户下次用电脑下周四，本阶段电脑活已一次做完，手机当前没挂电脑。

## 证据等级

- 真机实测：多轮双采一致字段、fastboot 只读（解锁/回滚索引/分区表）、B 槽损坏与 fastbootd 循环（用户确认+实测恢复）。
- 主机实测：QEMU Multi-User/OpenSSH 登录/configfs/generation 机制、静态验收 19/19、构建 rc=0。
- 样本/源码/转达：方案二版群的驱动边界、伊蕾娜深查结论（未本地复核）。
- 自述级：HakiOS 真机启动（用户定版按已复现规划）。

## 剩余硬缺口

1. ABL 落点 prevbl 回读——靠首启 ONYX-BOOTI echo 单点复核；首启 no-go 等用户针对那一步确认，且只走 A 槽、不进 fastbootd。
2. framebuffer live 参数借用（splash 基址/大小已实测，stride/格式仍借用）；UEFI 变量、ramdisk 实际加载上限、USB 遗留状态、watchdog 行为未证。
3. CSOT DDIC/init/DSC 公开查不到；dtbo 只读反编译执行与时机待用户决定。
4. 驱动硬阻塞：触控 THP 帧、相机 camss、GPU zap、视频 iris、传感器 SSC、指纹 TEE、音频 H-PD-2、WCN7750 ath12k、modem 三链。
5. UFS 时钟链签字未签；battery-guard 标定前不接线；SSH 五项回填验收未完。
6. 恢复骨干未成立，不得承诺刷官方包即可恢复；B 槽损坏使恢复余量更小。

## 下一步

- 主机侧：SSH 五项回填验收、研究包攒批、伊蕾娜增量深查自动补线（不重复复核）。
- 待用户拍板：首启执行（先放着）、CSOT dtbo 执行时机、UFS 签字、双钥、CI 公开边界、builder 续建等。
- 下周四电脑窗口：插线复核（只读、A 槽）、首启决策、通道持久化实施、作废未用 Tailscale auth key。
