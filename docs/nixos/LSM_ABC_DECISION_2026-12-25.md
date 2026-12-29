# LSM A/B/C 决策材料（一页纸，2026-12-25，未定版）

性质：主机侧收尾材料，汇总 [CMDLINE_DEFAULTS_MR_2026-12-24.md](CMDLINE_DEFAULTS_MR_2026-12-24.md)
实证，不改构建输入、不碰设备。拍板前维持现状，但**不得宣称隐式默认无害**。

## 问题一句话

NixOS 合并 cmdline 带隐式默认 `lsm=landlock,yama,bpf`；样本内核实编 LSM
只有 selinux+bpf（landlock/yama 未编译、静默忽略），净效果 = **仅 bpf
初始化、SELinux 被禁用**。pin 升级时 nixpkgs 默认名单变化会静默改安全形态，
必须显式定版。探针 UKI v3 cmdline 不含 `lsm=`，即探针实际形态是
selinux(permissive)+bpf——与 stage2 现行净效果**不一致**，两套形态并存。

## 三选一

| 候选 | 写法 | 净效果 | 代价/风险 |
|---|---|---|---|
| **A 显式 bpf-only（推荐）** | `security.lsm = lib.mkForce [ "bpf" ];` | stage2 与现行逐字等效；探针须同步加 `lsm=bpf` 才一致 | SELinux 关闭成显式安全取舍，须记 DECISION_LOG；vendor 模块对 SELinux hook 缺席反应未知；systemd landlock/yama 沙箱项静默降级（现行已如此） |
| B 回退内建序 | `security.lsm = lib.mkForce [ ];` | 不生成 token，selinux(permissive)+bpf，与探针 v3 一致 | NixOS 无 SELinux policy：AVC 噪声、无标签、systemd 加载 policy 行为未知；意图不显式，`CONFIG_LSM` 串变化即漂移 |
| C 显式 selinux+bpf | `security.lsm = lib.mkForce [ "selinux" "bpf" ];` | 同 B 净效果、意图显式、与探针一致 | 同 B 的无 policy 未知；多一个维护 token |

## 推荐与理由

**推荐 A，探针与 stage2 同选。** 理由：NixOS 侧没有 SELinux policy 供给，
permissive 只记 AVC 不拦截，保留它不带来实际防护、只带来噪声与未知
（systemd 行为、文件标签）；A 改动最小、与现行 stage2 净效果一致、
意图显式。唯一新增动作是探针 UKI 下次重组时加 `lsm=bpf` 并重新登记
哈希（v3 已授权的第一段是 FD、不跑内核，不受影响；第二段 UKI 授权前
定版即可）。若日后要 SELinux enforcing，须单独立项做 policy，不在本项内。

## 拍板后落地批（任一选项）

1. `nixos/modules/onyx-hardware.nix` 显式 `security.lsm` + 注释改口径。
2. 探针 cmdline 与 stage2 同步定版；contract 草案剔除 `root=` 整表复制口径。
3. 求值复验合并 kernelParams；DECISION_LOG 登记取舍。
4. 探针判读核对 dmesg `initializing lsm=` 行与定版名单一致。

## 未知（不预判）

vendor 模块对 SELinux 禁用/ permissive 的反应、systemd 在无 policy
permissive 下启动行为、landlock/yama 缺席的沙箱降级逐项清单——均待
真机/构建实证。fragment 加 LANDLOCK/YAMA 须走 KMI/CRC 流程，不建议
为对齐 nixpkgs 默认而动。探针 NO-GO、UNVERIFIED 禁刷不变。
