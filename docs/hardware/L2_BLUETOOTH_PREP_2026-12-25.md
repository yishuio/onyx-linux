# L2 蓝牙预备核查（2026-12-25）

主机侧只读，未碰设备。L2 未立项，本文只备证据。

## 1. btqca 草案状态

`patches-draft/btqca-wcn7750-orn.md`（LL 起草、NL 填轨）：
新增 `QCA_WCN7750=11` + orn 模板
（`qca/ornbtfw%02x.tlv` / `qca/ornnv%02x.bin`），
OF `qcom,wcn7750-bt` 与 dtbo 实测 compatible 一致；
八轨填下游 DT 实测值。**未应用、未构建**，diff 曾
`git apply --check` 通过、checker PASS_STATIC_ONLY。
协议族同构（disable-soc-logging、fw build info 等分支）
为推断，setup 失败即可证伪，须 L2 实测。

## 2. 候选 config / 模块闭包（实测）

fragment-r510928 config：`BT=m`、`BT_QCA=m`、
`BT_HCIUART=m` + `BT_HCIUART_QCA=y`、`RFKILL=m`、
`CRYPTO_LIB_ARC4=m` 全开。候选 symvers 导出面：
bluetooth 49、btqca 5、btbcm 6、rfkill 8（rfkill 仅
部分替代，缺 7 个白名单外符号，OJ 已核）。
即蓝牙栈可由**候选自建模块**提供，不必依赖原厂
system_dlkm 件。固件供给已闭：BTFM 内
`ornbtfw10.mbn`/`ornnv10.bin`（btqca TLV 路径用
`.tlv` 件，勿混 `.mbn`）；hmt*20 禁用不变。

## 3. protected 交集与假设 (a) 影响

NZ 实测：原厂 `bluetooth.ko` 54 个 protected 导出、
`btqca.ko` 5 个，假设 (a) 保留表时降级加载被拒
（-EACCES）；导入侧 `bluetooth.ko` 还卡
`device_find_any_child`（22 导入面之一），故选项 (b)
清 protected 也救不回原厂蓝牙全链。
**处置**：L2 用候选自建 bluetooth/btqca/hci_uart
（候选钥签名、身份为 signed），绕开拒载面；
rfkill 用候选件（8/15 覆盖 vendor 链实际需要面）。
此路不依赖签名三选一定版，(a) 下即可推进；
代价是蓝牙栈与原厂件行为差异须 L2 实测，
且候选模块本体尚未单独留存/验收（仅 symvers 证据）。

## 4. 八轨 load 投票未知处置

下游 DT config 与 btpower 表默认 load 全为 0；
上游 hci_qca 轨表 load_uA 是 RPMh 模式投票量，
填 0 与填同类值行为差异未证（LR §5）。
**推荐处置**：L2 首版按下游值填 0 并保留 TODO，
理由是下游出货即 0、轨由 RPMh regulator 框架
按 retention/fmd 管理，load 投票大概率非功能门；
若 setup 失败或电源异常，再以 6750/7850 同类值
做对照实验定版。不发明数值先行。
同批未决：关断序列 retention/fmd 对应、bt_rf_clk1
与 susclk 不是同一时钟（勿填 susclk 位）、UART
oper speed、BD 地址来源。

## 5. L2 启动清单（待立项）

1. 应用 btqca 草案到候选树副本并构建，留存模块本体+哈希。
2. 固件布局：orn tlv/nvm 入 /lib/firmware/qca/。
3. DT：bt 节点八轨 supply + GPIO/UART 按 LR 实测，
   max-speed/BD 地址待采集定版。
4. 实测 setup 分支推断项与 load=0 处置。

探针 NO-GO、UNVERIFIED 禁刷不变。
