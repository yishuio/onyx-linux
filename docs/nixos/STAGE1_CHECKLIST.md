# stage-1 检查清单（2026-12-24 并行线 A 追加）

性质：UNVERIFIED。承接 `INITRAMFS_USB_DESIGN.md` §7，本表只登记
本批草案落位与剩余门禁，不授权上机。

## 本批已落（主机侧静态）

- [x] `nixos/stage1/onyx-stage1-init.sh`：T0–T6 顺序、S1/S2 标记、
  pstore 先收割、空钥 fail-closed 停泊（不开无认证 shell）、
  UDC 超时停泊不重启循环、dropbear :2222 密钥登录、RAM-only 默认。
- [x] `nixos/stage1/onyx-usb-gadget.sh`：与 stage-2 模块同契约，
  接管不重建、绑定最后、无 UDC 可见失败。
- [x] `scripts/test-stage1-synthetic.py` 实际运行（见汇报日志）：
  sh -n、顺序不变量、禁词缺席。合成/文本级，非真机证据。

## 主机侧剩余（H 项映射）

- [ ] H-1 内核配置逐项有据（USB_F_*/PSTORE/看门狗/U_SERIAL_CONSOLE）
- [ ] H-2 模块闭包清单（依赖 KMI 定版；固件样本提取后填实）
- [ ] H-3 构建断言负向测试（依赖 nix 主机；草案断言已在 flake）
- [ ] H-4 dummy UDC 虚拟演练 configfs 组装/拆解
- [ ] H-5 initramfs 内容/体积审计（依赖实际组装；预算 ≤32 MiB）
- [ ] H-6 DT 离线解包 ramoops/reserved-memory 表
- [ ] H-7 主机侧串口录制/枚举时间线/SSH 分端口演练

## 上机门禁（D 项，逐项单独授权）

D-1 UDC/ADSP、D-2 枚举+ACM+SSH、D-3 顺序与 emergency、D-4 UFS
只读枚举、D-7 回退零变化为 L0 必需；D-5 switch_root 接管、
D-6 ramoops 跨复位、D-8 供电热、D-9 主机 OS 识别为定版前置。
探针前另须 ★备份/异地快照/电量/恢复走查（PROBE_DAY_RUNBOOK）。
