# Windows 电脑阶段核查（2026-12-26）

用户说明：本阶段需要电脑的活尽量现在做完，下次用上这台电脑是下周四。
本轮经 `~/workspace/tools/winpc-ssh.sh` 只读核查：未重启电脑或手机、未进
bootloader、未刷写、未写任何分区、未传探针载荷（探针线已停）。未读取
probe-logs 内文件内容，仅列名/大小/哈希；身份字段未录入。

## 主机

- 主机名 `<windows-pc>`，账号 administrator，SSH 通道正常。
- 系统 Microsoft Windows 10 IoT LTSC，build 19044。
- 核查时间 2026-12-26T15:35:19+08:00（电脑本地时钟）。

## 磁盘空间

| 盘 | 总量 (B) | 空闲 (B) | 空闲约 |
|---|---|---|---|
| C: | 272,060,203,008 | 191,840,354,304 | 178.6 GiB / 253.4 GiB |
| D: | 16,003,534,848 | 15,947,309,056 | 14.85 GiB / 14.91 GiB |

C 盘空间充足，后续阶段产物落盘无压力。

## platform-tools

- 路径 `C:\onyx-probe\platform-tools\`，`source.properties` Pkg.Revision=37.0.3。
- adb：Android Debug Bridge 1.0.41，Version 37.0.3-16887417。
- fastboot：37.0.3-16887417。
- 与 2026-12-26 上午真机只读采集所用版本一致，未漂移。

| 文件 | 大小 (B) | SHA256 |
|---|---|---|
| adb.exe | 8,659,608 | `bae5ce98846b19caa74a34900850caa8b21d01976932b2ad83baeb5de5651aee` |
| fastboot.exe | 2,519,704 | `f8335c9f07a945aa5226418906f0be42c6349def16643343549174e55ac7c789` |
| platform-tools.zip（源包） | 8,188,601 | `89d108360a3bf2924d3bea837239edaccc22fd6ff5befd3787c4348a9fe4f09d` |

platform-tools 目录共 13 个文件、17,857,924 B（adb/fastboot、AdbWinApi.dll、
AdbWinUsbApi.dll、etc1tool、hprof-conv、make_f2fs、make_f2fs_casefold、
mke2fs + mke2fs.conf、sqlite3、NOTICE.txt、source.properties）。

## 设备可见性（只读）

- `adb devices`：无设备（仅表头）。
- `fastboot devices`：无设备。

即核查时手机未以 adb/fastboot 形式挂在这台电脑上；未做任何连接尝试之外的
动作，未重启、未进 bootloader。下次用电脑做真机相关步骤时需重新插线确认
可见性（并按既有规则逐步授权）。

## C:\onyx-probe 清单

递归共 136 个文件、27,059,781 B。

| 子目录 | 文件数 | 字节 |
|---|---|---|
| platform-tools\ | 13 | 17,857,924 |
| probe-logs\（含 raw-gpt\ 7 个文件 / 172,032 B） | 116 | 570,536 |
| 顶层文件 | 7 | 8,631,321 |

顶层文件与 SHA256：

| 文件 | 大小 (B) | SHA256 |
|---|---|---|
| gpt-live.bin | 167,936 | `06ce6604af9cd1f2ac9d90686216cdeb00a29beb3715b4a3d3defe18bb72621d` |
| gpt-live.manifest.json | 1,537 | `aed8e1613d8845a35d7d52caa2f3a0d74df07261d3595687b6704fe049ed3e21` |
| LIVE-PARTITION-REPORT.md | 28,427 | `96dbec18f0f207e9154505078a2fac796e93f2fead1455ecbb318d67baa35473` |
| live-partitions.json | 130,000 | `6a0ffc3b06cff33e9a80026e3aace0222ea593240447d9ec91777742e8813b02` |
| onyx-live-partition-probe-20261226.zip | 89,311 | `0ad510572ab6df0a9e4cc68dd882be376f45939f40f4f5f01e8f9f5491642957` |
| partition-diff.csv | 25,509 | `870baceea63695c00ba07d176b6f6e11e4fb6f9c85fb604e5c411e5130135620` |
| platform-tools.zip | 8,188,601 | `89d108360a3bf2924d3bea837239edaccc22fd6ff5befd3787c4348a9fe4f09d` |

交叉核对：`onyx-live-partition-probe-20261226.zip` 哈希与用户 2026-12-26
上传件记录一致（`0ad51057…2957`），电脑侧原件未变。probe-logs 内 116 个
文件已逐个算 SHA256 核对存在（脚本、日志、GPT 原始件），明细不入本文，
原始件仍只留电脑侧，不入研究包。

## 阶段结论

- 本阶段需要这台电脑的只读活已做完：工具版本定版、目录与哈希留底、
  磁盘空间确认、设备可见性确认（当前无设备挂载）。
- 电脑下周四前不可用不阻塞主机侧工作；首启等真机步骤本来就等用户针对
  那一步明确确认，届时再插线复核 adb/fastboot 可见性。
- 研究包攒批，本文随下一批打包。
