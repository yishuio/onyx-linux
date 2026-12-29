# 备份收尾准备（2026-12-25 23:58，只读核查）

未碰手机写操作、未删除任何东西、未输出口令/私钥内容。探针 NO-GO、UNVERIFIED 禁刷不变。

## 1. Windows 电脑通道（只读实测）

- `~/workspace/tools/winpc-ssh.sh` 通道仍通：hostname `<windows-pc>`，whoami `<windows-pc>\administrator`。
- C 盘：已用 73.88 GB，空闲 179.50 GB（dir 口径空闲 192,731,938,816 B），足够暂存 userdata 核心集（约 4.89 GiB）及加密件。
- platform-tools 在：`C:\onyx-probe\platform-tools\adb.exe` 8,659,608 B。
- `adb devices`：List of devices attached 为空——当前无 adb 设备连接（手机未插线或未授权 USB 调试）。未进 fastboot、未刷。

## 2. userdata 核心集 USB 采集：可直接执行方案

依据 `USERDATA_COLLECT_WIFI_USB_DRAFT_2026-12-25.md` 与 `scripts/userdata-collect-wifi-usb.py`（默认 dry-run，`--execute` 拒绝，真执行须单独授权后由执行者按本方案操作，不改草案安全门）。

范围：核心集 DCIM+Pictures+Documents+Movies+Music ≈4.89 GiB/6,329 文件；Download 10.21 GiB 可选（执行前用户勾选）；Android 42.1 GiB 永远排除。

### 用户只需做的三步

1. 手机用数据线直连电脑（不用转接坞），解锁屏幕，USB 模式选「文件传输」。
2. 若手机弹出「允许 USB 调试吗」/ RSA 指纹确认，勾选「一律允许」后点允许。只授权这一次 adb 读取，不授权刷机/fastboot。
3. 回一句「插好了」，并确认是否带 Download、加密件存 VM 还是 Drive（推荐：加密后 Drive 私有 + VM 留加密副本，明文不上传）。

### 执行者随后做（用户不用操作）

1. 预检：`adb devices` 见设备且状态 device；电脑空闲 ≥ 估算×1.2（已满足）；手机电量 ≥50% 或插电。
2. 逐目录 `adb pull -a /sdcard/DCIM` 等五目录到电脑暂存 `C:\onyx-userdata-2026-12-25\`（adb pull 无断点续传，中断以目录为单位重拉；先拉小目录 Documents/Music/Movies 验证，再拉 DCIM 大目录）。
3. 逐文件生成 `MANIFEST.sha256`，与文件数/总字节对账（约 6,329 文件/4.89 GiB，现场实数为准，偏差须解释）。
4. gpg AES256 加密打包（新口令或复用异地口令，执行前定；口令只存 VM 600 文件并提醒抄存），加密件经 tailnet 取回 VM，哈希对账后上传 Drive 私有（shared=false）并回读校验。
5. 明文暂存清理须用户单独确认后才删（本方案不预授权删除）；加密件与 MANIFEST 登记入恢复文档，★门 userdata 项关闭。
6. 失败回退：任一步失败停在该步报告，不重试刷机类操作；已拉目录保留续拉，不动手机数据（adb pull 只读）。

WiFi 备选：同局域网 rsync 有文件级断点续传，但 Termux 无 /sdcard 权限须 su 侧处理；USB 已有电脑+platform-tools 就绪，优先 USB。

## 3. 口令抄存清单（只报元数据，未读内容）

三件均为 VM 单副本，权限 600：

| 文件 | 大小 | 用途 |
|---|---|---|
| `~/.ssh/onyx-offsite-passphrase` | 65 B | 异地 A 集加密快照口令 |
| `~/.ssh/onyx-bset-passphrase` | 49 B | B 集加密件口令 |
| `~/.ssh/muse_onyx_spare` | 411 B | 备用 SSH 私钥（未启用） |

VM 丢失/损坏且无抄存 = 对应加密备份不可解、备用钥不可用。

### 抄存方法选项（用户选一）

- A（推荐）：密码管理器安全笔记——三件分别存入，标题注明用途与日期；私钥整段粘贴。
- B：纸质抄存——口令手写、备用私钥打印，放家中安全处；注意防火防潮，不拍照上传。
- C：加密 U 盘——三件加密压缩后存 U 盘，与电脑分开保管；U 盘口令另记。

抄存时由 Muse 在受控会话逐件展示、用户确认存好后清屏；口令/私钥不进聊天记录长期保存、不进研究包、不发伊蕾娜。

## 待用户决定

1. userdata 采集：插线授权 + 是否带 Download + 加密件存处。
2. 口令抄存选 A/B/C 及何时做。
3. 手机 B 集明文文件夹删除确认（另行授权，本准备未删）。
