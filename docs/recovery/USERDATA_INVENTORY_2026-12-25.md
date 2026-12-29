# userdata 不可替代集清单（2026-12-25，只读统计）

经 Termux SSH + su 只读 `du/find -type f | wc -l`，未采内容、未回传文件名明细。Termux 用户无 /sdcard 权限（FUSE 空视图），须 su。

| 目录 | 大小 | 文件数 |
|---|---|---|
| DCIM | 4,863,017 KiB（4.64 GiB） | 3,646 |
| Pictures | 265,064 KiB（259 MiB） | 2,412 |
| Documents | 3,413 KiB | 235 |
| Movies | 1,483 KiB | 34 |
| Music | 11 KiB | 2 |
| Download | 10,706,096 KiB（10.21 GiB） | 180 |

核心不可替代集（DCIM+Pictures+Documents+Movies+Music）= 5,132,988 KiB ≈ 4.89 GiB，6,329 文件。
含 Download = 15.10 GiB，6,509 文件。Download 多为可重下内容，建议单列可选。

顶层其他：Android 44,155,878 KiB（42.1 GiB，应用数据/缓存，默认排除）、MIUI 543 MiB、MT 147 MiB、_旧杂项 58 MiB。/data 已用约 235 GiB，大头在应用私有数据，不属文件级不可替代集口径。

## 采集方案（建议）

- 核心集 tar 流式经 SSH 到 VM，逐文件清单+整包 SHA256，断点以文件为单位重采；不落手机临时文件。
- Download 先只登记清单大小，用户勾选后再采。
- 耗时估算（推断，relay 速率未实测）：按 5–20 MiB/s，核心集约 4–17 分钟；含 Download 约 13–52 分钟。实测速率以首批传输为准。
- 内容含个人照片/文档，落 VM 后应加密存放、不入研究包、不上传未加密。

边界：清单统计不等于备份完成；★门 userdata 项仍未齐，探针 NO-GO 不变。
