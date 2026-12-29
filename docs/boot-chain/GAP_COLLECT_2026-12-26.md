# 缺口字段只读提取（2026-12-26 下午）

证据等级：本机实测。只读、零写入、不重启；身份字段未录。原始件私有存放于
`backups/gap-collect-20261226-private/`（700/600，不入研究包），
collect1/2/3 SHA256 分别为 d53b5a12…、fddb9d5e…、18d1dafb…。

## 相机三摄 exact（双采一致）

相机模组属性为逐字移位编码，解码后 sensor module 文件名：

- 主摄：`onyx_ofilm_imx882_wide`——Ofilm 模组，**IMX882**（此前 LYT-600 猜测作废）
- 前摄：`onyx_aac_ov20b40_front`——AAC 模组，**OV20B40**
- 超广角：`onyx_aac_ov08f_ultra`——AAC 模组，**OV08F**
- 模组信息：back_main=0x80，back_ultra=0x370，front_main=0x71

## 音频 codec exact

- `wcd9378-codec` 平台设备存在，驱动 `wcd9378_codec` 已绑定，DT 节点 status=okay
- `wcd939x-codec` 与 `wcd939x_i2c` DT 节点均为 status=disabled，无对应设备
- 结论：装配 **WCD9378**，WCD939x 为未启用备选节点
- 声卡：tuna-mtp-snd-card

## 时钟控制器（live DT compatible）

- gpucc：`clock-controller@3d90000`，`qcom,tuna-gpucc`
- videocc：`clock-controller@aaf0000`，`qcom,tuna-videocc`
- gcc：`clock-controller@100000`，`qcom,tuna-gcc`
- 其余：debugcc、cambistmclkcc、tcsrcc、gx_clkctl、evacc、camcc、dispcc 均有节点

## UFS / 充电 / 电池

- ufshc@1d84000：`qcom,ufshc`，status=ok；ufsphy_mem@1d80000：`qcom,ufs-phy-qmp-v4-niobe`，status=ok
- 电池型号：O10U_7550mah_90w；采集时电量 47%，36.9°C，AC 供电中
- 充电走 MCA 栈（mca_business_charger 等节点 status=ok），
  `qcom,battery-charger` 节点 status=disabled

## 通道健康

- Termux SSH 通，magpie 接口 200；onyx / Android 16 / 内核 6.6.77
- thermal zone 共 74 个
- input：NVTCapacitiveTouchScreen、awinic_haptic、gpio-keys、pmic_pwrkey 等
