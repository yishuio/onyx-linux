# OTA payload 参考名单（OS3.0.303.0.WOLCNXM，2026-12-24 并行 DR）

主机侧备齐 [OTA_PAYLOAD_2026-12-24.md](../OTA_PAYLOAD_2026-12-24.md)
§4 三张交叉对照表所需的 `--reference` 名单，供
`scripts/parse-ota-payload.py` 在真实官方 Recovery 全量包样本
解析时直接引用。未下载 OTA 包、未接触设备、未触发 OTA；
名单备齐不关闭 L-006、不满足 PL-04，探针 NO-GO 不变。

解析器参考文件格式为一行一个名字、无注释支持（空行忽略），
故三份 `.txt` 只含名字本身，口径与溯源全部登记在本文件。

## 名单与派生口径

| 文件 | 条数 | SHA256 | 派生 |
|---|---:|---|---|
| `fastboot-image-stems-os3.0.303.0-wolcnxm.txt` | 98 | `22aa6b699e9c0db2ff816b4f607474bb8b1fc3e38c4b517574153fe65860b243` | 官方同版本 Fastboot 包成员清单 `firmware/tar-list.txt`（109 成员，SHA256 `469d676d…49b0`）中 `images/` 下 98 个文件（另有 `images/` 目录项 1 个，合计 99 项）的文件名去扩展名（stem），大小写原样保留、排序去重（无重名 stem） |
| `vbmeta-chain-os3.0.303.0-wolcnxm.txt` | 15 | `e4e92f590d194ec1d5e09d41b59ce24e1b75311ab74d281a1264584cf9296b21` | [VBMETA_CHAIN_2026-12-24.md](../VBMETA_CHAIN_2026-12-24.md) §1 链覆盖 15 分区（boot/recovery 内嵌链 + vbmeta_system hashtree 3 + 顶层 hash 5 + 顶层 hashtree 5），排序 |
| `super-logical-os3.0.303.0-wolcnxm.txt` | 8 | `e25d6327d8f10f670f99c0341ed15e43d46fe818fc6db89ac01b75aa041052bd` | 官方样本 `firmware/lp-metadata.json`（SHA256 `5dab794f…bbe`）16 条逻辑分区（8 名 × `_a`/`_b`）去槽后缀去重，排序 |

样本绑定：三份名单均源自国行 `OS3.0.303.0.WOLCNXM` 官方
Fastboot 样本（包 SHA256 见 `firmware/PROVENANCE.md`），与
POCO 全球 `WOLMIXM` 无关、永不混用。样本 ≠ 本机逐字节
等同（U1 未证）：本机 super metadata 声明域/分区大小与
官方样本不同（见
[SUPER_METADATA_2026-12-24.md](../../hardware/SUPER_METADATA_2026-12-24.md)），
名单只承载名字集合，不承载大小/属性等同结论。OTA 样本若
为邻近版本，差异表须按世代差解释，不得默认名单仍逐项成立。

## 语义防线（差异表读法）

- **Fastboot stem ≠ 分区名**。98 个 stem 混含真分区镜像
  （boot/dtbo/super/userdata 等）、固件文件（abl/tz/uefi/
  NON-HLOS/BTFM/MODEM-FW/dspso 等，OTA 侧分区名可能不同，
  如 modem/bluetooth 类命名在本名单中无对应实证）、GPT/
  rawprogram/patch 等线刷工件（gpt_* 24 项、rawprogram*/
  patch* 12 项）与文本/说明文件。故 `reference_only` 预期
  很大，逐项归类解释（工件/改名/线刷独有），不许把
  「stem 不在 OTA 清单」读作「OTA 不更新该固件」，也不许
  把 stem 命中读作分区等同已证。
- **vbmeta 名单不含容器本身**：15 分区不含 `vbmeta` 与
  `vbmeta_system`（二者是链结构载体）；OTA 清单若含此二名，
  在 vbmeta 对照中记 `payload_only` 属预期形态，结合
  OTA_PAYLOAD §4.2 单独判定描述符同步，不作异常。
- **super 名单去槽**：OTA 动态组分区名预期为无槽后缀形态，
  故名单去 `_a`/`_b`；若样本出现带槽名，差异表会如实
  显示，不得事后改名单凑齐。8 名全部在 vbmeta 15 名内；
  与 Fastboot stem 交集为 0（逻辑分区在 `super.img` 内，
  线刷包无同名文件），此为预期而非缺失。
- **负对照七名**（linux/linux-boot/esp/userdata/persist/
  metadata/misc）：vbmeta/super 名单零命中；Fastboot stem
  含 userdata/persist/metadata/misc 四名（线刷包确有此
  四镜像），linux/linux-boot/esp 三名三份名单全零。负对照
  判定对象是 OTA manifest 本身（解析器 W4），参考名单
  含名不触发停审。
- 名单缺席 ≠ 运行时不触碰（OTA_PAYLOAD §0.3 不变）；
  W5 清单外机制恒为理论兼容。

## 执行批调用形态（样本到手后，本文未执行）

```text
parse-ota-payload.py --zip <ota_full.zip> --out-dir <out> \
  --reference fastboot=docs/recovery/ota-reference/fastboot-image-stems-os3.0.303.0-wolcnxm.txt \
  --reference vbmeta=docs/recovery/ota-reference/vbmeta-chain-os3.0.303.0-wolcnxm.txt \
  --reference super=docs/recovery/ota-reference/super-logical-os3.0.303.0-wolcnxm.txt
```

A 档区段样本把 `--zip` 换 `--payload-head` 并保留
`RANGE_ONLY` 标注；档位不得混报。真实样本解析不进静态
回归（样本不进研究包），回归只接解析器 `--self-test` 与
本目录名单完整性检查（条数/排序/唯一/交集口径）。
