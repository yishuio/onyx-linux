# 触控固件选份复核（2026-12-25，主机侧静态）

证据等级：`静态`（样本模块反汇编）+ `公开搜索`。未碰设备、未试错加载任何固件。
样本：`firmware/modules/vendor_dlkm/lib/modules/nt38771_touch.ko`
1,037,816 B，SHA256 `1c24cbbc…6353`（同版本官方样本口径，U1 逐字节等同仍未证）。

## 新结论：选份映射已静态解明，只差本机 GPIO27 电平

此前登记为最大未知（[L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md](../kernel/L1_DISPLAY_TOUCH_CLOSURE_2026-12-25.md)
阻塞 1、[PANEL_IDENTITY_2026-12-24.md](PANEL_IDENTITY_2026-12-24.md) §3）。
本线对样本模块做 `strings` + `aarch64-linux-gnu-objdump -dr` 静态解码，
`nvt_parse_dt`（日志行 2309）与选名分支如下：

- `novatek,lcd_id-gpio1`（本机 DT = GPIO27）读入 `ts+900`（`lcd_id_value1`），
  `novatek,lcd_id-gpio2`（GPIO46）读入 `ts+904`（`lcd_id_value2`），
  均 `gpiod_direction_input` + `gpiod_get_raw_value`。
- 日志判读（`lcd_id_value1 = %d, lcd_id_value2 = %d this panel is %s`）：
  (0,1) → `TM`；(1,0) → `CSOT`；其余组合 → `Unknown`。
- **实际选名只看 value1 一位**（value2 不参与）：
  - `nvt_update_firmware`：value1==0 → `novatek_nt38771_o10u_fw_tm.bin`
    （MP 同理 `_mp_tm`），value1!=0 → `..._fw_csot.bin`（`_mp_csot`）。
  - THP ini（probe 内）：value1==0 → `o10u_nova_tm_thp_config.ini`，
    value1!=0 → `o10u_nova_csot_thp_config.ini`。
  - 即 Unknown 组合（00/11）不会停机，仍按 value1 选一份——
    识别与选名不一致是原厂行为，复刻时须保留并在 Unknown 时告警，
    不得自行改成试错或双份轮试。

## 残余（仍须只读采集，不试错）

1. 本机 GPIO27 电平未采——这是选份的唯一决定位；GPIO46 作组合校验
   （期望与 GPIO27 反相，00/11 即异常/换屏信号）。
   采集路径不变：只读 GPIO 电平或 dmesg 中 `this panel is` 日志行，
   二者任一即可定版 tm/csot；不得以加载固件试错代替。
2. 42 供面板 ↔ tm/csot 公司名对应仍未直接证：本机面板已闭合
   `o10u_42_02_0a`，但 strap 电平采到前不得反推 42=TM 或 42=CSOT。
   采到电平后该对应关系对本机即闭合（全型号仍须运行时选供）。
3. `nvt_panel_vendor_read` 返回 `ts` 结构字节（flag+char，缺省 `'0'`），
   `nvt_touch_vendor_read` 硬编码返回 `'4'`——均为上报接口，
   不参与选名，不得当选份依据。
4. 公开搜索（2026-12-25）：`novatek_nt38771_o10u_fw` 与
   `lcd_id-gpio1/2` 均无公开源码/映射命中，与既有「查不到」结论一致；
   上游 novatek-nvt-ts 仍无 NT38771。选份依据只能来自样本静态解码
   + 本机只读电平。

## 处置

- 阻塞降级：由「选份逻辑未知」降为「本机 GPIO27 电平一采即定」；
  L1 组镜像时双份 fw/ini 全带、运行时按 value1 选名，逻辑可照此复刻。
- 探针 NO-GO、UNVERIFIED 禁刷、L0 触控 OUT 不变；本文待下批批量记账入包。
