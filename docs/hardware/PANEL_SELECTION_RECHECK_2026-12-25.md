# 显示面板选择机制复核（2026-12-25，主机侧静态）

证据等级：`静态`（样本模块反汇编）。未碰设备、未改看板/历史文档。
样本：`firmware/modules/vendor_boot/lib/modules/msm_drm.ko`
6,038,120 B，SHA256 `083e5481…133b`（与 vendor_dlkm 副本逐字节相同；
同版本官方样本口径，U1 逐字节等同仍未证）。
方法：`strings` + `aarch64-linux-gnu-objdump -dr`，rodata 字符串按重定位偏移解析。

## 新结论：选供由 ABL cmdline 决定，default-panel 只是无参数回退

此前登记为未证（[DTBO_PANEL_TOUCH_2026-12-24.md](DTBO_PANEL_TOUCH_2026-12-24.md) §1/§4、
[PANEL_IDENTITY_2026-12-24.md](PANEL_IDENTITY_2026-12-24.md) §6、
[L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md](../kernel/L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md) 阻塞 2）：
dtbo `qcom,dsi-default-panel` 指向 nt37801 参考面板，ABL/驱动如何选 o10u 节点未知。
本线静态解码 `dsi_display_dev_probe`（0x15ee08）与模块注册期参数解析，
机制如下：

1. **参数入口**：模块参数 `msm_drm.dsi_display0` / `dsi_display1`
   （parm 描述：`<display node>:<configX>`）。注册期
   `dsi_display_register` 逐项解析：取第一个 `:` 之前的部分存入
   512 B 名称缓冲（`.data+0x94c0`，步长 552 B/项），并置 present 标志
   （偏移 +520）；无 `:` 则记 `display name[%s]is not valid` 且不置标志。
   完整原串指针保留在偏移 +512（`mi_dsi_display_get_cmdline_panel_info`
   由此再截最后一个 `,` 之后、`:` 之前的部分供 sysfs `panel_name=%s` 上报）。
2. **probe 选节点**：`dsi_display_dev_probe` 先经 `qcom,mdp` phandle 取
   mdp 节点，`label` 属性定 primary/secondary（缺省 primary）。
   - present 标志为真：`of_find_node_by_name(mdp, 名称缓冲)` 按名查找
     面板节点。**找不到时只记 `%s panel_node %s not found`，面板节点置空，
     不回退 default-panel**。
   - present 标志为假（无 cmdline 参数）：才走
     `qcom,dsi-default-panel` phandle 回退；失败记
     `%s default panel not found`。
   - 名称等于 `qcom,mdss_dsi_nt37801_wqhd_plus_vid` 时另发 mievent
     （参考面板被选中属异常信号，与 dtbo 默认指向一致）。
3. 即 stock 路径下，**ABL 在 cmdline 写
   `msm_drm.dsi_display0=qcom,mdss_dsi_o10u_42_02_0a_dsc_vid:…`
   （本机 42 供）才是选供的决定动作**；dtbo 的 default-panel 指向
   nt37801 不是笔误，而是无参数时的参考回退，正常启动根本不走。
   驱动自身不读 lcd_id strap、不读 panel-id 来选节点——strap 只供
   触控选固件（见 [TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md](TOUCH_FIRMWARE_SELECTION_RECHECK_2026-12-25.md)），
   两条选择链互相独立、都由 ABL/硬件状态在启动前定版。

## 附带解码：mi,panel-id 枚举

`mi_get_panel_id(u64)`（0x16e1bc）按 `mi,panel-id` 两 cell 拼成的 u64
查表返回内部枚举：`0x4f3130550042020a`（42 供）→ **11**，
`0x4f3130550036020b`（36 供）→ **12**。此枚举与采集包 sysfs
`panel_id=1` 不是同一命名空间，不得混同（[PANEL_IDENTITY_2026-12-24.md](PANEL_IDENTITY_2026-12-24.md)
§2 的纪律不变）。`O10U_PANEL_PA/PB` 名称串与
`mi_dsi_panel_update_lhbm_param_O10U_PA/PB` 函数存在，
PA/PB 与 42/36 的对应本线未解码，不反推。

## 对 L1 的直接含义（处置）

- L0 探针不加载 msm_drm，UKI v4 cmdline 无 `dsi_display0` 不受影响；
  探针 NO-GO、UNVERIFIED 禁刷不变。
- L1 组镜像/启动时二选一，缺一面板选错或为空：
  (a) cmdline 显式带
  `msm_drm.dsi_display0=qcom,mdss_dsi_o10u_42_02_0a_dsc_vid:config0`
  （本机值；全型号须按个体供别生成，不得写死 42 为全机型事实）；
  (b) 修正运行时 DT 的 `qcom,dsi-default-panel` 指向 o10u 节点。
  推荐 (a)：与 stock 机制一致、不改 DT 语义；(b) 作无 cmdline
  通道时的备选。两者都未实施、未验证，L1 前定版。
- 残余：本机真实 cmdline 未采集（采集包 cmdline 为 SUSFS spoof 值，
  不含 `dsi_display0`，不得据此否定 ABL 写入）；ABL 如何判定供别
  （strap/panel-id 读取在 ABL 内）仍未知，UEFI 路径下由谁生成该参数
  未定——这正是 (a) 需要主机侧按本机身份生成的理由。
- 阻塞降级：由「选择机制未知」降为「机制已明，L1 启动参数待定版 +
  本机 cmdline 一采可证」；只读采集 `/proc/cmdline` 原值（注意 spoof）
  或 dmesg 中 panel_node 日志行即可闭合最后一环。
