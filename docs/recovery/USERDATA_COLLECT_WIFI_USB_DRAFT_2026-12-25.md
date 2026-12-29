# userdata 核心集 WiFi/USB 采集脚本草案（2026-12-25，主机侧合成）

未碰设备、未采集。依据 `USERDATA_INVENTORY_2026-12-25.md`：核心集
DCIM+Pictures+Documents+Movies+Music ≈4.89 GiB/6,329 文件；
Download 10.21 GiB 可选勾选；Android 42.1 GiB 永远排除。
移动中继已实证停滞（2026-12-25），草案只接受 wifi/usb 两种 transport，
relay 直接拒绝。

## 草案

`scripts/userdata-collect-wifi-usb.py` SHA256
`34d0060a7ccc2e47ed7fad7725d4e3177a1bccc3bef874fb6cd059a4df823f78`

- 默认 dry-run 只打印计划 JSON；`--execute` 无
  `ONYX_USERDATA_CONFIRM=YES` 拒绝（rc=2），即使有也拒绝——真执行是
  单独授权步骤，草案不含执行路径。
- WiFi：同局域网 rsync over SSH（8022，`--partial --append-verify`
  文件级断点续传，不落手机临时文件）。
- USB：`adb pull -a` 逐目录。
- 收尾：逐文件 `MANIFEST.sha256` + gpg AES256 加密；明文不上传、
  不入研究包。
- 预检：目标盘可用空间 ≥ 估算×1.2，否则拦。

## 合成测试

`--self-test` 16/16 PASS：核心/可选/排除目录选择、容量估算、空间
预检拦放、wifi/usb 计划形态与排除项、relay 拒绝、manifest 摘要
顺序无关。dry-run 两 transport 计划输出正常，`--execute` 实测 rc=2 拒绝。

## 已知残余（真执行前须解）

- Termux 用户无 /sdcard 权限（FUSE 空视图，清单已实证）：WiFi 路径
  须 su 侧 rsync/sshd 或先授权存储权限，草案命令为形态占位，
  `<LAN-IP>` 待现场填。
- adb pull 对大目录无断点续传，中断以目录为单位重拉；核心集优先
  WiFi rsync，USB 为备选。
- 加密口令保管同 A/B 集问题：VM 单副本风险，执行前先定抄存。

边界：只证计划逻辑自洽；★门 userdata 项仍未齐，探针 NO-GO、
UNVERIFIED 禁刷不变。
