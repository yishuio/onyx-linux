# sign-file 往返完整性合成验证（2026-12-25）

主机侧合成，未碰设备/专有二进制。为签名选项 (c)（本地重签 system_dlkm）预备证据。

## 方法

- 工具：`research/ack-kmi/build-fragment-r510928/scripts/sign-file`，SHA256 `e937e23b…b67cd3c`；OpenSSL 3.0.13。
- 合成模块：ELF 魔数 + 确定性载荷，2,064 B，SHA256 `e6bf8cab…18467c`。
- 两把临时自签 RSA 钥（key1/key2），`sign-file sha256` 分别签名；临时物验后删除。

## 结果（全部符合预期）

| 检查 | 结果 |
|---|---|
| 签名后大小 | 2,509 B（尾 = PKCS#7 405 + struct 12 + magic 28 = 445 B） |
| 尾结构 | magic `~Module signature appended~\n`，`id_type=2`（PKEY_ID_PKCS7），sig_len 大端解析正确 |
| 剥尾还原 | 按 sig_len 剥尾后与原文件**逐字节相等**，SHA256 回到原值（两把钥均然） |
| 验签 | `openssl smime -verify -inform DER`（PKCS#7 detached，须 `-certfile` 供 signer 证书，签名内不嵌证书）两件均 OK |
| 篡改负例 | 翻转剥尾体 1 字节后验签拒绝 |
| 交叉负例 | key1 签名用 key2 证书验签拒绝 |
| 重签往返 | synth1 剥尾后用 key2 重签，与直接用 key2 签原文件**逐字节相等** |
| 哈希变化 | 同体不同钥 → 整文件 SHA256 不同；剥尾体哈希不变。即哈希登记须双记（原厂件/重签件），与 OE 代价核算一致 |
| 未剥尾直接再签 | sign-file 不拒绝，产生双 magic 叠加（2,954 B）——重签流程**必须先剥尾**，否则尾结构叠加、内核只认最后一层 |

## 对选项 (c) 的含义

- 剥尾→重签在文件层无损可逆：模块本体字节不变，CRC/vermagic 不受影响，变的只有签名尾与整文件哈希。
- 原厂 system_dlkm 签名尾约 681 B（OE 记录），大于合成 445 B，差在证书/钥参数；剥尾须按每件 sig_len 解析，不得写死长度。
- 本验证只证文件层往返；候选内核 keyring 是否信任新钥、protected 交集是否如 NZ 预期消失、运行时加载，仍未证。选项 (c) 未定版，工作假设仍为 (a) 保留。
