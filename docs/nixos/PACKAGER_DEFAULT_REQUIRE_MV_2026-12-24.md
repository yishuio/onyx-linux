# ONYX-LINUX 打包器默认 require 钥修复（线 MV，2026-12-24）

- 性质：主机侧脚本修复 + 合成自测。未碰设备、未改共享看板、
  未注入真实公钥、未产出任何镜像。
- 承接：[STAGE1_STAGING_TRIAL_MT_2026-12-24.md](STAGE1_STAGING_TRIAL_MT_2026-12-24.md)
  §0.2/§3 D 例残余与 §4 关闭路径 (b)「打包脚本新增探针形态
  默认 require 开关并同步自测」。

## 0. 结论

MT D 例残余已在打包层关闭：**钥登录是默认要求，不是 opt-in**。
`assemble-initrd` / `assemble-uki` / `accept-uki` 三个入口在
未给 `--authorized-keys <唯一钥源>` 时一律 rc=2 REJECT 且不
产出文件；不存在无钥 opt-out 开关，不以占位钥绕过。

## 1. 修复前形态（MT 实测）

- 两旗标都不给：rc=0 产出无钥镜像（manifest
  `authorized_keys: null`），仅靠 init 运行时 `S1-NOKEY` 停泊
  兜底——「构建期断言为首要防线」靠调用纪律而非脚本默认。
- 附带同源缺口（本线审查确认）：只给
  `--require-authorized-keys` 而 staging 预置手抄
  `authorized_keys` 时，旧 product-only 检查只验存在/非空，
  手抄第二钥源可绕过唯一钥源注入与 L1/L3 字节对账。

## 2. 修复内容（`scripts/package-probe-image.py`）

1605→1693 行，SHA256
`cb3e988e…0522` → `d3ec2b607f35f9ce642fc1ab7d4df23238afbd48c8d565a38e7a199d2670224a`。

1. 新增 `KEY_SOURCE_REQUIRED` 统一拒绝文案；三入口在任何
   读入/写出之前先验 `--authorized-keys` 非空，缺失即
   `fail()` rc=2。文案明示：`--require-authorized-keys` 单独
   不供钥、预置手抄钥不满足唯一钥源、无 no-key opt-out。
2. `assemble-initrd` / `assemble-uki` 内 `key_login` 定版为
   恒真，删除「无钥源时只查目录」的降级分支；登录前置
   （passwd/shells/root/bin-sh）与 L3 字节对账无条件执行，
   manifest `authorized_keys` / `login_prerequisites` 不再
   可能为 null。
3. `accept-uki` 同步：验收即探针验收，无钥 UKI 或钥无法
   绑定唯一钥源者不可接受；新增
   `--require-authorized-keys` 显式拼写与另两入口对齐。
4. `--require-authorized-keys` 保留为显式冗余拼写（既有
   调用点不破），help 文案改述为「默认的显式拼写、单独
   不供钥」；`--authorized-keys` help 标注 REQUIRED。
5. 头部注释同步改口径，登记 MT D 残余与本线关闭方式。

兼容性：既有带钥调用（`--authorized-keys`，可带可不带
`--require-authorized-keys`）行为不变；唯一被拒的新增形态
是无钥源调用——这正是要关闭的残余。回归接线
`probe-packaging:synthetic` 只锚定 rc=0 与
`"self_test": "PASS"`、不锚定计数，无需改接线。

## 3. 自测（合成，主机侧）

`python3 scripts/package-probe-image.py --self-test`：
**79/79 PASS**（原 75，新增 4 例 CLI 负例）：

| 新增例 | 断言 |
|---|---|
| `cli-assemble-initrd-no-flags-no-key-refused` | 两旗标都不给 → rc=2、无产物、文案含 `required by default` |
| `cli-assemble-initrd-require-alone-handcopy-refused` | 只给 `--require` 且 staging 预置手抄钥 → rc=2、无产物 |
| `cli-assemble-uki-no-key-refused` | UKI 组装无钥源 → rc=2、无产物 |
| `cli-accept-uki-no-key-refused` | UKI 验收无钥源 → rc=2 |

变异校验（/tmp 副本，未入仓）：摘除 `assemble-initrd` 入口
检查并恢复旧 `key_login` 表达式后自测 77/79 FAIL，
`no-flags` 例复现 MT D 的 rc=0 产出无钥镜像——证明新负例
真能失败、非摆设。

## 4. 边界与未关闭

- 证据等级：主机侧合成/静态。未运行 aarch64 dropbear、未验
  登录、真实唯一钥源未注入（用户动作，双钥建议不变）；
  本修复只保证「无钥镜像在打包层产不出、验不过」，不证明
  带钥镜像能上机登录。
- derivation/组装入口（T4）仍须无条件传钥源——现在传漏了
  会在打包层响亮失败而非静默产出，MT 关闭路径 (a) 的
  manifest 非 null 断言可保留作纵深防御，非必需。
- 探针 NO-GO、L0 冻结、UNVERIFIED 禁刷、空钥 fail-closed
  （运行时门）均不变；索引/证据登记待集成线（脚本哈希已
  变更，登记漂移按 R-072 由集成批同步）。
