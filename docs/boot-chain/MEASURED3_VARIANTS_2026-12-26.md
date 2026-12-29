# 实测更新变体三（2026-12-26）

依据 `GAP_COLLECT_2026-12-26.md` 缺口定版（本机实测双采），把相机/音频两变体
measured2 的「未判别」标注升级为装配定版，重组装静态验收。零写入、未上机，
产物 UNVERIFIED 禁刷，研究包攒批未重打包。原变体与 measured2 未改，新产物
`artifacts/measured3-20261226-UNVERIFIED/`（两份 `*-measured3.dtsfrag` +
各变体 boot.img/DTB/manifest）。Image/initrd 复用原变体只换 DTB，组装走
`firstboot-dryrun.py --allow-borrowed --dts-append`。

## 更新内容

- **相机装配定版**：主摄 Ofilm **IMX882**（`onyx_ofilm_imx882_wide`）、
  超广 AAC **OV08F**、前摄 AAC **OV20B40**，模组 id back_main=0x80 /
  back_ultra=0x370 / front_main=0x71。measured2 的「装配厂家未判别」关闭，
  LYT-600 猜测作废。节点仍 disabled，驱动硬阻塞（ACK 零命中、camss 无
  SM8735）不变。仅注释变更，DTB 与 measured2 逐字相同。
- **音频 codec 定版**：装配 **WCD9378**（`wcd9378_codec` 已绑定、DT
  status=okay）；`wcd939x-codec`/`wcd939x_i2c` 为 disabled 未启用备选，
  measured3 删除 wcd939x 节点（DTB 反读 0 命中）。aw882xx@0x34/0x35
  已绑定、sia91xx 未绑定保留 disabled 不变，H-PD-2 BLOCKED 不变。

## 验收（两变体均 19/19，布局候选 SAFE）

| 变体 | DTB | boot.img | SHA256 前缀 |
|---|---|---|---|
| camera | 5,228 B | 8,435,712 B | `4fc062e7…97c`（与 measured2 相同） |
| audio | 5,510 B | 7,124,992 B | `619685a1…264` |

驱动/固件门禁与首启 no-go 不变；未判别项只剩 sia91xx 装配。
