# ONYX 固件文件闭包清单（request_firmware 离线，2026-12-24）

> 主机侧只读清单：只记录文件名/请求方/预期位置，不复制、不分发任何专有固件内容；未碰设备，未碰共享看板。样本为同版本官方 Fastboot 包 OS3.0.303.0.WOLCNXM（溯源见 firmware/PROVENANCE.md），与本机逐字节等同未证（U1）。

## 1. 方法与证据等级

- 输入：firmware/ko-manifest.tsv 925 条记录，按 SHA256 去重为 **632 个 canonical .ko**（vendor_dlkm 优先），逐个离线扫描。
- `MODULE_FIRMWARE`（.modinfo firmware=）：**0 条**——vendor 模块普遍不声明，闭包不能靠 modinfo。
- 两条实证线：①未定义/引用符号 `request_firmware*` 出现于 **28 个模块**；②可打印字符串中的固件文件名 token（.bin/.fw/.mbn/.mdt/.elf/.ini/.cfg 等）共 **369 个唯一 token**（含 10 个 % 格式模板）。
- 字符串存在 ≠ onyx 运行时必请求：多机型共用驱动带整表（如 msm_kgsl 69 个、cnss2 57 个 board 文件、haptic 171 个 RTP 波形），须按 DT/compatible/机型代号 o10u 筛选，本文 §3 给 onyx 相关子集，§6 附全表供 vendor 解包后逐项求交。
- 已解包树内固件文件：vendor_dlkm/system_dlkm/vendor_boot 三树除 .ko 外仅 38 个元数据文件，**固件文件 0 个**。即闭包文件全部不在 dlkm，预期在 super 内 vendor_a（1,760,661,504 B）/odm_a（1,620,733,952 B）的 firmware/ 与 etc/，或独立固件分区（modem/bluetooth/dsp，见 §5）——vendor/odm 尚未解包，故本文是「需求侧闭包」，供给侧哈希待解包后回填，**不得宣称闭包已满足**。

## 2. request_firmware 调用方（28 模块）

`aw8697-haptic.ko`、`aw882xx_dlkm.ko`、`btqca.ko`、`camera.ko`、`cfg80211.ko`、`cnss2.ko`、`cs35l43_dlkm.ko`、`cs40l26-core.ko`、`fs19xx_dlkm.ko`、`gunyah_loader.ko`、`hci_uart.ko`、`ipam.ko`、`lt9611uxc.ko`、`mbhc_dlkm.ko`、`mdt_loader.ko`、`mhi.ko`、`msm-eva.ko`、`msm_drm.ko`、`msm_kgsl.ko`、`msm_video.ko`、`nt38771_touch.ko`、`qcom_q6v5_pas.ko`、`r8152.ko`、`si_haptic.ko`、`sia91xx_dlkm.ko`、`snd-soc-cs40l26.ko`、`tas25xx_dlkm.ko`、`tfa98xx_dlkm.ko`

注：qca_cld3_wcn7750/icnss2/smcinvoke_dlkm/qcom_spss 未在符号表中直接出现 request_firmware（经 cnss/QMI/TEE 包装层加载），但字符串含固件名，一并入表。btqca/hci_uart 有调用符号但无文件名字符串——蓝牙固件名由 DT/用户空间决定（§4）。

## 3. onyx 相关子集（L0/L1 优先核对）

| 子系统 | 文件名 | 请求方 | 说明 |
|---|---|---|---|
| GPU | gen80600_gmu.bin | msm_kgsl | gen8 唯一固件名，与 qcom,adreno-gpu-gen8-6-0 对应；无 sqe/zap/aqe 字符串，zap 疑 TZ/ABL 预载（见 GPU_OFFLINE） |
| WiFi | wcn7750/athwlan.bin, wcn7750/athsetup.bin | qca_cld3_wcn7750 | WCN7750 主固件 |
| WiFi | wlan/qca_cld/wcn7750/WCNSS_qcom_cfg.ini, wifi_module_param.ini, config.ini | qca_cld3_wcn7750 | 配置，非固件但闭包必需 |
| WiFi | wlan/qca_cld/wcn7750/wlan_mac.bin | qca_cld3_wcn7750 | MAC 地址文件，通常 persist 派生，勿照搬样本值 |
| WiFi board | bd_o10u.elf（国行）/ bd_o10ugl.elf / bd_o10uin.elf | icnss2 | o10u=onyx 代号；国行应取 bd_o10u，gl/in 为他区变体勿混 |
| WiFi | bdwlan.bin/.elf, phy_ucode.elf, aux_ucode.elf, regdb_xiaomi.bin, qdss_trace_config.cfg | icnss2/cnss2 | 通用件，实际取舍待 vendor 清单求交 |
| 触摸 | novatek_nt38771_o10u_fw_tm.bin / _fw_csot.bin | nt38771_touch | 双供面板对应两份，取舍依 lcd_id strap |
| 触摸 | novatek_nt38771_o10u_mp_tm.bin / _mp_csot.bin | nt38771_touch | MP 测试固件，量产运行可缺 |
| 触摸 | o10u_nova_tm_thp_config.ini / o10u_nova_csot_thp_config.ini | nt38771_touch | THP 配置双供两份 |
| 音频 PA | aw882xx_acf.bin | aw882xx_dlkm | ACF 调音，禁止跨机型替代 |
| 音频 PA | aw882xx_pid_*_monitor.bin（1852/2013/2032/2055/2055a/2071/2113/2308） | aw882xx_dlkm | 按 chip PID 选一，onyx PID 未定版 |
| 音频 PA | sipa.bin | sia91xx_dlkm | SIA9187 固件/调音 |
| 远程处理器 | adsp.mdt, cdsp.mdt, modem.mdt, wcnss.mdt, wpss.mdt, slpi.mdt, soccp.mbn, adsp_dtb.mdt, cdsp_dtb.mdt, modem_dtb.mdt | qcom_q6v5_pas | .mdt 为 MDT 头，实际为 .b00.. 分段集，供给在 modem/dsp 分区 |
| 显示 | 3dlut9_%08x.bin, paneldata_0x%08x.bin, maincode.bin, fastboot.bin | msm_drm | 模板名，实例待 vendor 求交 |
| 相机/视频 | CAMERA_ICP.elf, %s.elf, %s.mbn | camera/msm-eva/msm_video | 首发 OUT，仅登记 |
| TEE | %s.b00 | smcinvoke_dlkm | TrustZone app 分段，供给在 tz 分区 |
| SPSS | spss1t.mdt | qcom_spss | 安全处理器 |
| MHI | Q6-SFR.bin | mhi |  |
| USB-C 桥 | lt9611uxc_fw.bin | lt9611uxc | DP 桥固件，是否装配待 DT 核对 |
| 振动 | aw8697_haptic.bin, aw8697_haptic_nv.bin + 170 个 *_RTP.bin 波形 | aw8697-haptic/si_haptic | 波形为可选资源，缺失只丢效果 |
| 其他 PA | cs40l26*.bin（9）, %s-delta-%s-spk-prot.bin, tismartpa_driver_tuning.bin | cs40l26/cs35l43/tas25xx | 多为他机型共用驱动表，onyx 装配为 AW+SIA，默认不入闭包 |

## 4. 字符串外已知项（DT/交接记录，非本次扫描实证）

- 蓝牙 orne：`ornbtfw10.mbn` + `ornnv10.bin`（交接记录）；`hmtbtfw20/hmtnv20` 为他型，**禁用**。供给预期 bluetooth 分区（包内 BTFM.bin）或 vendor/firmware。
- ACDB/mixer/PAL 配置：文件名不在 .ko 字符串中，由用户空间 HAL 加载，闭包须 vendor/odm 解包清单补齐（并行 W 线）。
- 传感器/指纹/NFC 固件：本次 token 扫描无对应条目，可能走 ADSP/SLPI 侧或用户空间，标记未知，不得宣称无需求。

## 5. 供给侧预期位置（包内成员名，tar-list 实证，未解包未哈希）

- super.img 内：vendor_a / odm_a（LP 元数据实测大小见 §1）——request_firmware 主供给，Linux 侧须以只读方式挂载或离线提取子集到 /lib/firmware，路径前缀须与上表相对名一致（如 wcn7750/、wlan/qca_cld/wcn7750/）。
- 独立镜像：NON-HLOS.bin（modem）、BTFM.bin（bluetooth）、MODEM-FW.bin、dspso.bin（dsp）——远程处理器 .mdt 分段集预期在此。
- persist 相关（wlan_mac、蓝牙 NV、校准）：含设备个体数据，**只清单不提取不分发**，Linux 侧应读本机 persist 而非样本。

## 6. 全表（369 token，按请求方计数）

请求方 token 数：aw8697-haptic.ko 171；si_haptic.ko 170；msm_kgsl.ko 69；cnss2.ko 57；icnss2.ko 18；qcom_q6v5_pas.ko 10；aw882xx_dlkm.ko 9；cs40l26-core.ko 9；nt38771_touch.ko 8；qca_cld3_wcn7750.ko 7；msm_drm.ko 4；camera.ko 3；cs35l43_dlkm.ko 2；snd-soc-cs40l26.ko 2；msm-eva.ko 1；msm_video.ko 1；gunyah_loader.ko 1；ipam.ko 1；lt9611uxc.ko 1；mhi.ko 1；qcom_spss.ko 1；sia91xx_dlkm.ko 1；smcinvoke_dlkm.ko 1；tas25xx_dlkm.ko 1。

```
%s-%s-delta-%s-spk-prot.bin | cs35l43_dlkm.ko
%s-delta-%s-spk-prot.bin | cs35l43_dlkm.ko
%s.b00 | smcinvoke_dlkm.ko
%s.elf | camera.ko
%s.mbn | camera.ko,msm-eva.ko,msm_video.ko
%s.mdt | gunyah_loader.ko,ipam.ko
3dlut9_%08x.bin | msm_drm.ko
AcousticGuitar_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Atlantis_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Blues_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Bottle_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Bubble_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Bullfrog_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Burst_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CAMERA_ICP.elf | camera.ko
CFM_Headshot_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CFM_Headshot_Strong_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CFM_Hero_Appear_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CFM_ImpactFlesh_Normal_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CFM_KillOne_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CFM_KillOne_Strong_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CFM_MultiKill_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CFM_MultiKill_Strong_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CFM_UI_Reward_OpenBox_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CFM_UI_Reward_Task_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CFM_Weapon_BLT_Shoot_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CFM_Weapon_C4_Installed_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CFM_Weapon_Grenade_Explode_RTP.bin | aw8697-haptic.ko,si_haptic.ko
CFM_Weapon_Grenade_KillOne_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Candy_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Carousel_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Celesta_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Charge_Wire_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Charge_Wireless_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Childhood_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Chirp_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Clank_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Country_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Cowboy_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Crystal_RTP.bin | aw8697-haptic.ko,si_haptic.ko
DigitalUniverse_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Echo_RTP.bin | aw8697-haptic.ko,si_haptic.ko
FOD_Motion1_RTP.bin | aw8697-haptic.ko,si_haptic.ko
FOD_Motion2_RTP.bin | aw8697-haptic.ko,si_haptic.ko
FOD_Motion3_RTP.bin | aw8697-haptic.ko,si_haptic.ko
FOD_Motion4_RTP.bin | aw8697-haptic.ko,si_haptic.ko
FOD_Motion_Aurora_RTP.bin | aw8697-haptic.ko,si_haptic.ko
FOD_Motion_Flare_RTP.bin | aw8697-haptic.ko,si_haptic.ko
FOD_Motion_Planet_RTP.bin | aw8697-haptic.ko,si_haptic.ko
FOD_Motion_Ripple_RTP.bin | aw8697-haptic.ko,si_haptic.ko
FOD_Motion_Spiral_RTP.bin | aw8697-haptic.ko,si_haptic.ko
FOD_Motion_Triang_RTP.bin | aw8697-haptic.ko,si_haptic.ko
FaceID_Wrong2_RTP.bin | aw8697-haptic.ko,si_haptic.ko
FadeIn_RTP.bin | aw8697-haptic.ko,si_haptic.ko
FadeOut_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Fairyland_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Fantasy_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Field_Trip_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Flute_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Fresh_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Frog_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Gesture_Back_Pull_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Gesture_Back_Release_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Gesture_UpSlide_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Glee_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Glockenspiel_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Guitar_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Harp_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Ice_Latte_RTP.bin | aw8697-haptic.ko,si_haptic.ko
IncomingMessage_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Kung_Fu_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Leisure_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Lollipop_RTP.bin | aw8697-haptic.ko,si_haptic.ko
MessageSent_RTP.bin | aw8697-haptic.ko,si_haptic.ko
MiHouse_RTP.bin | aw8697-haptic.ko,si_haptic.ko
MiJazz_RTP.bin | aw8697-haptic.ko,si_haptic.ko
MiMix2_RTP.bin | aw8697-haptic.ko,si_haptic.ko
MiRemix_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Mi_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Moment_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Mountain_Spring_RTP.bin | aw8697-haptic.ko,si_haptic.ko
NFC_card_rtp.bin | aw8697-haptic.ko,si_haptic.ko
NFC_card_slow_rtp.bin | aw8697-haptic.ko,si_haptic.ko
NotificationXylophone_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Orange_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Potion_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Q6-SFR.bin | mhi.ko
Radar_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Reveries_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Space_Age_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Spring_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Swoosh_RTP.bin | aw8697-haptic.ko,si_haptic.ko
ToyRobot_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Unlock_Failed_RTP.bin | aw8697-haptic.ko,si_haptic.ko
Vigor_RTP.bin | aw8697-haptic.ko,si_haptic.ko
WindChime_RTP.bin | aw8697-haptic.ko,si_haptic.ko
a506_zap.mdt | msm_kgsl.ko
a508_zap.mdt | msm_kgsl.ko
a512_zap.mdt | msm_kgsl.ko
a530_gpmu.fw2 | msm_kgsl.ko
a530_pfp.fw | msm_kgsl.ko
a530_pm4.fw | msm_kgsl.ko
a530_zap.mdt | msm_kgsl.ko
a530v2_seq.fw2 | msm_kgsl.ko
a530v3_gpmu.fw2 | msm_kgsl.ko
a530v3_seq.fw2 | msm_kgsl.ko
a540_gpmu.fw2 | msm_kgsl.ko
a540_zap.mdt | msm_kgsl.ko
a610_zap.mbn | msm_kgsl.ko
a610_zap.mdt | msm_kgsl.ko
a612_rgmu.bin | msm_kgsl.ko
a612_zap.mdt | msm_kgsl.ko
a615_zap.mdt | msm_kgsl.ko
a619_gmu.bin | msm_kgsl.ko
a620_zap.mdt | msm_kgsl.ko
a621_gmu.bin | msm_kgsl.ko
a630_gmu.bin | msm_kgsl.ko
a630_sqe.fw | msm_kgsl.ko
a630_zap.mdt | msm_kgsl.ko
a640_gmu.bin | msm_kgsl.ko
a640_zap.mdt | msm_kgsl.ko
a650_gmu.bin | msm_kgsl.ko
a650_sqe.fw | msm_kgsl.ko
a650_zap.mdt | msm_kgsl.ko
a660_gmu.bin | msm_kgsl.ko
a660_sqe.fw | msm_kgsl.ko
a660_zap.mdt | msm_kgsl.ko
a662_gmu.bin | msm_kgsl.ko
a662_zap.mdt | msm_kgsl.ko
a663_gmu.bin | msm_kgsl.ko
a663_zap.mdt | msm_kgsl.ko
a702_sqe.fw | msm_kgsl.ko
a702_zap.mdt | msm_kgsl.ko
a710_sqe.fw | msm_kgsl.ko
a710_zap.mdt | msm_kgsl.ko
a730_sqe.fw | msm_kgsl.ko
a730_zap.mdt | msm_kgsl.ko
a740_sqe.fw | msm_kgsl.ko
a740_zap.mbn | msm_kgsl.ko
a740v3_sqe.fw | msm_kgsl.ko
a740v3_zap.mbn | msm_kgsl.ko
adsp.mdt | qcom_q6v5_pas.ko
adsp_dtb.mdt | qcom_q6v5_pas.ko
alert_rtp.bin | aw8697-haptic.ko,si_haptic.ko
amss.bin | cnss2.ko
amss20.bin | cnss2.ko
aux_ucode.elf | cnss2.ko,icnss2.ko
aux_ucode20.elf | cnss2.ko
aw8697_haptic.bin | aw8697-haptic.ko,si_haptic.ko
aw8697_haptic_nv.bin | aw8697-haptic.ko
aw8697_rtp_1.bin | aw8697-haptic.ko,si_haptic.ko
aw882xx_acf.bin | aw882xx_dlkm.ko
aw882xx_pid_1852_monitor.bin | aw882xx_dlkm.ko
aw882xx_pid_2013_monitor.bin | aw882xx_dlkm.ko
aw882xx_pid_2032_monitor.bin | aw882xx_dlkm.ko
aw882xx_pid_2055_monitor.bin | aw882xx_dlkm.ko
aw882xx_pid_2055a_monitor.bin | aw882xx_dlkm.ko
aw882xx_pid_2071_monitor.bin | aw882xx_dlkm.ko
aw882xx_pid_2113_monitor.bin | aw882xx_dlkm.ko
aw882xx_pid_2308_monitor.bin | aw882xx_dlkm.ko
bandage_RTP.bin | aw8697-haptic.ko,si_haptic.ko
bd_o1.elf | cnss2.ko
bd_o10u.elf | icnss2.ko
bd_o10ugl.elf | icnss2.ko
bd_o10uin.elf | icnss2.ko
bd_o11u.elf | cnss2.ko
bd_o11u_v1.elf | cnss2.ko
bd_o11ugl.elf | cnss2.ko
bd_o11ugl_v1.elf | cnss2.ko
bd_o18.elf | cnss2.ko
bd_o18gl.elf | cnss2.ko
bd_o1gl.elf | cnss2.ko
bd_o1in.elf | cnss2.ko
bd_o2.elf | cnss2.ko
bd_o2_v1.elf | cnss2.ko
bd_o2gl.elf | cnss2.ko
bd_o2gl_v1.elf | cnss2.ko
bd_o2in.elf | cnss2.ko
bd_o3.elf | cnss2.ko
bd_o3_v1.elf | cnss2.ko
bd_o3gl.elf | cnss2.ko
bd_o3gl_v1.elf | cnss2.ko
bd_o3in.elf | cnss2.ko
bd_o8.elf | cnss2.ko
bd_o8gl.elf | cnss2.ko
bd_o9.elf | icnss2.ko
bd_o9in.elf | icnss2.ko
bd_p11.elf | cnss2.ko
bd_p11gl.elf | cnss2.ko
bd_p81.elf | cnss2.ko
bd_p81gl.elf | cnss2.ko
bd_p82.elf | icnss2.ko
bd_p82_p1.elf | icnss2.ko
bd_p82_p1_gl.elf | icnss2.ko
bd_p82_p1_in.elf | icnss2.ko
bd_p82gl.elf | icnss2.ko
bd_p82in.elf | icnss2.ko
bdwlan.bin | cnss2.ko,icnss2.ko
bdwlan.elf | cnss2.ko,icnss2.ko
bdwlan30.bin | cnss2.ko
bdwlang.bin | cnss2.ko
bdwlang.elf | cnss2.ko
c500_gmu.bin | msm_kgsl.ko
cdsp.mdt | qcom_q6v5_pas.ko
cdsp_dtb.mdt | qcom_q6v5_pas.ko
config.ini | qca_cld3_wcn7750.ko
crawl_RTP.bin | aw8697-haptic.ko,si_haptic.ko
cs40l26-a2h%d.bin | snd-soc-cs40l26.ko
cs40l26-a2h.bin | cs40l26-core.ko,snd-soc-cs40l26.ko
cs40l26-calib.bin | cs40l26-core.ko
cs40l26-dbc.bin | cs40l26-core.ko
cs40l26-dvl.bin | cs40l26-core.ko
cs40l26-ep.bin | cs40l26-core.ko
cs40l26-lf0t.bin | cs40l26-core.ko
cs40l26-ls.bin | cs40l26-core.ko
cs40l26-svc.bin | cs40l26-core.ko
cs40l26.bin | cs40l26-core.ko
door_open_RTP.bin | aw8697-haptic.ko,si_haptic.ko
epping.bin | cnss2.ko
epping30.bin | cnss2.ko
evicted.bin | cnss2.ko
evicted30.bin | cnss2.ko
fastboot.bin | msm_drm.ko
feedback_negative_light_rtp.bin | aw8697-haptic.ko,si_haptic.ko
feedback_neutral_rtp.bin | aw8697-haptic.ko,si_haptic.ko
feedback_positive_rtp.bin | aw8697-haptic.ko,si_haptic.ko
fingerprint_record_rtp.bin | aw8697-haptic.ko,si_haptic.ko
firearms_akm_RTP.bin | aw8697-haptic.ko,si_haptic.ko
firearms_awm_RTP.bin | aw8697-haptic.ko,si_haptic.ko
firearms_dp28_RTP.bin | aw8697-haptic.ko,si_haptic.ko
firearms_m16a4_RTP.bin | aw8697-haptic.ko,si_haptic.ko
firearms_mini14_RTP.bin | aw8697-haptic.ko,si_haptic.ko
firearms_p18c_RTP.bin | aw8697-haptic.ko,si_haptic.ko
firearms_qbz_RTP.bin | aw8697-haptic.ko,si_haptic.ko
firearms_s1897_RTP.bin | aw8697-haptic.ko,si_haptic.ko
firearms_ump9_RTP.bin | aw8697-haptic.ko,si_haptic.ko
firearms_vss_RTP.bin | aw8697-haptic.ko,si_haptic.ko
game_turbo_rtp.bin | aw8697-haptic.ko,si_haptic.ko
gamebox_launch_rtp.bin | aw8697-haptic.ko,si_haptic.ko
gen6_3_25_0_zap.mdt | msm_kgsl.ko
gen6_3_26_0_zap.mdt | msm_kgsl.ko
gen70900_aqe.fw | msm_kgsl.ko
gen70900_sqe.fw | msm_kgsl.ko
gen70900_zap.mbn | msm_kgsl.ko
gen70e00_sqe.fw | msm_kgsl.ko
gen70e00_zap.mbn | msm_kgsl.ko
gen71100_gmu.bin | msm_kgsl.ko
gen71100_sqe.fw | msm_kgsl.ko
gen71100_zap.mbn | msm_kgsl.ko
gen71700_gmu.bin | msm_kgsl.ko
gen80000_aqe.fw | msm_kgsl.ko
gen80000_gmu.bin | msm_kgsl.ko
gen80000_sqe.fw | msm_kgsl.ko
gen80000_zap.mbn | msm_kgsl.ko
gen80300_gmu.bin | msm_kgsl.ko
gen80300_sqe.fw | msm_kgsl.ko
gen80300_zap.mbn | msm_kgsl.ko
gen80600_gmu.bin | msm_kgsl.ko
gmu_gen70000.bin | msm_kgsl.ko
gmu_gen70200.bin | msm_kgsl.ko
gmu_gen70900.bin | msm_kgsl.ko
gmu_gen70e00.bin | msm_kgsl.ko
grenade_RTP.bin | aw8697-haptic.ko,si_haptic.ko
grenade_explosion_RTP.bin | aw8697-haptic.ko,si_haptic.ko
haptics_video_rtp.bin | aw8697-haptic.ko,si_haptic.ko
keyboard_clicky_down_rtp.bin | aw8697-haptic.ko,si_haptic.ko
keyboard_clicky_up_rtp.bin | aw8697-haptic.ko,si_haptic.ko
keyboard_linear_down_rtp.bin | aw8697-haptic.ko,si_haptic.ko
keyboard_linear_up_rtp.bin | aw8697-haptic.ko,si_haptic.ko
launcher_edit_rtp.bin | aw8697-haptic.ko,si_haptic.ko
launcher_icon_selection_rtp.bin | aw8697-haptic.ko,si_haptic.ko
lockdown_rtp.bin | aw8697-haptic.ko,si_haptic.ko
lockscreen_camera_entry_rtp.bin | aw8697-haptic.ko,si_haptic.ko
lt9611uxc_fw.bin | lt9611uxc.ko
m3.bin | cnss2.ko
magazine_quick_RTP.bin | aw8697-haptic.ko,si_haptic.ko
maincode.bin | msm_drm.ko
modem.mdt | qcom_q6v5_pas.ko
modem_dtb.mdt | qcom_q6v5_pas.ko
new_iconfolder_rtp.bin | aw8697-haptic.ko,si_haptic.ko
notification_cleanall_rtp.bin | aw8697-haptic.ko,si_haptic.ko
notification_remove_rtp.bin | aw8697-haptic.ko,si_haptic.ko
notification_setting_rtp.bin | aw8697-haptic.ko,si_haptic.ko
novatek_nt38771_o10u_fw_csot.bin | nt38771_touch.ko
novatek_nt38771_o10u_fw_tm.bin | nt38771_touch.ko
novatek_nt38771_o10u_mp_csot.bin | nt38771_touch.ko
novatek_nt38771_o10u_mp_tm.bin | nt38771_touch.ko
novatek_ts_fw.bin | nt38771_touch.ko
novatek_ts_mp.bin | nt38771_touch.ko
o10u_nova_csot_thp_config.ini | nt38771_touch.ko
o10u_nova_tm_thp_config.ini | nt38771_touch.ko
offline_countdown_RTP.bin | aw8697-haptic.ko,si_haptic.ko
otp.bin | cnss2.ko
otp30.bin | cnss2.ko
pan_RTP.bin | aw8697-haptic.ko,si_haptic.ko
paneldata_0x%08x.bin | msm_drm.ko
peach_dpr.bin | cnss2.ko
peach_rpr.bin | cnss2.ko
peach_sec.dat | cnss2.ko
phy_ucode.elf | cnss2.ko,icnss2.ko
phy_ucode20.elf | cnss2.ko
punch_RTP.bin | aw8697-haptic.ko,si_haptic.ko
qdss_trace_config.cfg | icnss2.ko
qdss_trace_config_%s%s.cfg | cnss2.ko,icnss2.ko
qwlan.bin | cnss2.ko
qwlan30.bin | cnss2.ko
regdb_xiaomi.bin | cnss2.ko,icnss2.ko
scene_bomb_RTP.bin | aw8697-haptic.ko,si_haptic.ko
scene_bomb_injury_RTP.bin | aw8697-haptic.ko,si_haptic.ko
scene_closeparachute_RTP.bin | aw8697-haptic.ko,si_haptic.ko
scene_getshot_RTP.bin | aw8697-haptic.ko,si_haptic.ko
scene_jump_RTP.bin | aw8697-haptic.ko,si_haptic.ko
scene_openparachute_RTP.bin | aw8697-haptic.ko,si_haptic.ko
scene_step_RTP.bin | aw8697-haptic.ko,si_haptic.ko
scope_off_RTP.bin | aw8697-haptic.ko,si_haptic.ko
scope_on_RTP.bin | aw8697-haptic.ko,si_haptic.ko
screenshot_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_button_highlight_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_button_negative_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_button_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_clock_high_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_clock_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_clock_unit_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_inputbox_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_key_high_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_key_unit_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_list_highlight_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_list_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_picker_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_popup_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_seekbar_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_switch_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_tab_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_text_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_transition_light_rtp.bin | aw8697-haptic.ko,si_haptic.ko
signal_transition_rtp.bin | aw8697-haptic.ko,si_haptic.ko
sipa.bin | sia91xx_dlkm.ko
sliding_damping_rtp.bin | aw8697-haptic.ko,si_haptic.ko
slpi.mdt | qcom_q6v5_pas.ko
soccp.mbn | qcom_q6v5_pas.ko
spss1t.mdt | qcom_spss.ko
task_cleanall_rtp.bin | aw8697-haptic.ko,si_haptic.ko
taskcard_remove_rtp.bin | aw8697-haptic.ko,si_haptic.ko
tismartpa_driver_tuning.bin | tas25xx_dlkm.ko
tmel_peach_10.elf | cnss2.ko
tmel_peach_20.elf | cnss2.ko
todo_alldone_rtp.bin | aw8697-haptic.ko,si_haptic.ko
uninstall_animation_icon_rtp.bin | aw8697-haptic.ko,si_haptic.ko
uninstall_animation_rtp.bin | aw8697-haptic.ko,si_haptic.ko
uninstall_dialog_rtp.bin | aw8697-haptic.ko,si_haptic.ko
utf.bin | cnss2.ko
utf30.bin | cnss2.ko
utfbd.bin | cnss2.ko
utfbd30.bin | cnss2.ko
vehicle_buggy_RTP.bin | aw8697-haptic.ko,si_haptic.ko
vehicle_collision_RTP.bin | aw8697-haptic.ko,si_haptic.ko
vehicle_dacia_RTP.bin | aw8697-haptic.ko,si_haptic.ko
vehicle_moto_RTP.bin | aw8697-haptic.ko,si_haptic.ko
vehicle_plane_RTP.bin | aw8697-haptic.ko,si_haptic.ko
wakeup_voice_assistant_rtp.bin | aw8697-haptic.ko,si_haptic.ko
wcn7750/athsetup.bin | qca_cld3_wcn7750.ko
wcn7750/athwlan.bin | qca_cld3_wcn7750.ko
wcnss.mdt | qcom_q6v5_pas.ko
wifi_module_param.ini | qca_cld3_wcn7750.ko
wlan/qca_cld/wcn7750/WCNSS_qcom_cfg.ini | qca_cld3_wcn7750.ko
wlan/qca_cld/wcn7750/wlan_mac.bin | qca_cld3_wcn7750.ko
wlan_mac.bin | qca_cld3_wcn7750.ko
wlfw_cal_db.bin | cnss2.ko
wpss.mdt | qcom_q6v5_pas.ko
```

## 7. 未关闭

1. vendor/odm 未解包：供给侧存在性/大小/SHA256 全部待回填，求交后才能定版最小闭包。
2. .mdt 分段集（.b00…）实例名不在字符串中，须供给侧枚举。
3. AW PID、面板双供、bd_o10u 区域选择三处运行时分叉未定版。
4. 蓝牙/ACDB/传感器供给路径为记录级证据，待解包实证。
5. 固件文件许可：专有二进制，本地自用提取与再分发是两件事，NixOS 镜像不得打包分发。
