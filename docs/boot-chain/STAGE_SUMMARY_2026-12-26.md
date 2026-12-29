# ONYX-LINUX 阶段总结一页（2026-12-26）

目标：Redmi Turbo 4 Pro（onyx）NixOS ARM64 与 HyperOS 共存，先证明启动路径。
本日全部主机侧/只读，零真机写入，产物 UNVERIFIED 禁刷，研究包攒批。
首启用户决定先放着，继续主机侧；探针线已停不重试。

## 今日成果

- **启动链**：HakiOS 按用户定版已复现规划（只借 ABL 吃 gzip U-Boot 入口，不复现 XNU）；U-Boot 隔离构建+booti env 定版（ONYX-BOOTI echo/ONYX-FAIL 回滚）；HKUB 打包工具自测 46/46；最小内核 514 =y、诊断 initramfs、DTB 生成工具、布局检查、主机验收一键、首启决策包第二版。
- **真机只读实测**：live tree 双采一致（GIC/PSCI/MPIDR/msm-id/board-id/initrd 窗口）；补采二定版 CSOT 面板（非天马）、NT38771 触控、NQ NFC（非 ST21）、AW8697 震动、Goodix 指纹；全量补采定版 WCN7750 无线、SK hynix UFS、bq27z561+sc8581+hl7603 充电、Adreno 825 gen8-6-0、thermal 74 区、platform 绑定 582 条。
- **变体群**：USB 串口/网络、UFS 只读、rootfs 外部存储、触控/音频/WiFi/蓝牙/NFC 震动/传感器/相机/GPU/DPU/modem/电源热/指纹/视频，静态验收均 19/19、布局 SAFE；实测更新变体一/二把样本标注升级本机实测。
- **NixOS rootfs**：closure 581 paths 补齐，ext4 4 GiB；QEMU 三跑到 Reached Multi-User System（6.573s）；systemd 必需集回填变体；generation 切换/回滚 QEMU 演练（同 toplevel stand-in，只证机制）；全变体合并内核 1079 =y、configfs gadget ACM+ECM QEMU 冒烟 PASS。
- **研究包**：1211 条目版已分享伊蕾娜；伊蕾娜增量深查多线并行（AW8697 主线补丁、CSOT 正源 MiCode display 分支等，转达未本地复核）。
- **电脑侧**：Windows 只读核查完成，platform-tools 37.0.3 未漂移，C 盘空闲约 178.6 GiB。

## 证据等级

- 真机实测：live tree/补采二/全量补采双采一致字段、fastboot 只读采集（unlocked:yes、分区表）。
- 主机实测：QEMU Multi-User、configfs 自枚举、generation 机制、静态验收 19/19、构建 rc=0。
- 样本/源码：未补采变体节点、驱动绑定推断；相机装配厂家、exact audio codec、传感器 exact 仍未判别。
- 自述级：HakiOS 真机启动（用户定版按已复现规划，公开证据无原始日志）。

## 剩余硬缺口

1. ABL 落点 prevbl 回读——靠首启 ONYX-BOOTI echo 单点复核，首启执行仍 no-go 等用户针对那一步确认。
2. framebuffer live 参数仍借用（无 fbdev，DRM 1280x2772，splash_region 在）。
3. CSOT DDIC/init/DSC 参数公开查不到，正源 MiCode onyx-v-oss display 分支。
4. 驱动硬阻塞：触控 THP 帧协议、相机 camss 无 SM8735、GPU gen8 zap、视频 iris 无 SM8735、传感器 SSC 后、指纹 TEE 通路。
5. UFS 时钟链遗留状态假设未签字；battery-guard 标定前不接线。
6. 恢复骨干未成立，不得承诺刷官方包即可恢复。

## 下周四电脑活清单（用户下次用电脑时）

- [ ] 首启决策：看决策包第二版，决定是否执行 RAM-only 首启（单独确认，不与探针混）。
- [ ] 若首启：电脑接手机、fastboot 只读复核槽位/unlocked、按决策包五阶段观察、单变量回滚。
- [ ] Termux 通道持久化实施（白名单/Termux:Boot，每步确认，方案见 CHANNEL_PERSIST）。
- [ ] 作废未用 Tailscale auth key。
- [ ] 口令文件用户已说不用管，不追问。
