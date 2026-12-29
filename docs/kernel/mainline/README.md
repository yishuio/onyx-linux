# SM8735 主线骨架 DTS 草案（理论/未验证）

- `sm8735.dtsi`：SoC 骨架，22 个节点（含 7 个结构节点），15 个设备节点显式 `status = "disabled"`（结构节点无 status），27 处 TODO 占位。
- `xiaomi-onyx.dts`：板级骨架，面板/触摸/音频/电池节点故意缺席，等 M0 资产。
- `onyx-panel-touch-draft.dtsi`：面板/触摸草案（说明见 `ONYX_PANEL_TOUCH_DRAFT.md`），10 个节点 + 2 处 amendment，5 处显式 `status = "disabled"`，36 处 TODO，未被板级文件 include。
- 状态：未编译（本机无 dtc，未对主线树构建）、未启动、零功能验证。括号平衡与 disabled/TODO 计数已做静态文本核对（2026-12-24）。
- 使用方式：M1 时逐项以 M0 资产替换占位、逐节点启用并过门禁；compatible 命名先经 linux-arm-msm 共识（见 `../MAINLINE_PATCH_SERIES_DETAIL.md` S-A）。
- 禁止：照抄 yupei/sheng/sm8750 数值、把草案当可启动 DTB、未经真机验证声称主线支持。
