# btqca WCN7750 草案编译验证（2026-12-25）

主机侧，独立副本，未碰设备，主候选产物未动（主树
`research/ack-kmi/kernel-common` git status 干净）。

## 做法

- 独立 worktree `research/ack-btqca/kernel-src`（detach
  HEAD `4a507830d8909940399dbc711cc4d0bf54f4069b`，ACK r15），
  与主树共享 git 对象、工作树独立。
- 从 [btqca-wcn7750-orn.md](../../patches-draft/btqca-wcn7750-orn.md)
  §5 提取 diff 为 `research/ack-btqca/btqca-wcn7750-orn.patch`
  （SHA256 `4fbc380e…4934d`；草案原文 `0c4f702d…b586`），
  `git apply --check` + `git apply` 成功：4 文件
  +82/−1（btqca.c +10、btqca.h +1、hci_qca.c +41/−1、
  binding yaml +31）；`git diff` SHA256 `da57e0a5…70ab`。
  应用后文件哈希：btqca.c `bea8bca0…a383`、btqca.h
  `23c59649…fcb1`、hci_qca.c `184f3154…c736e`、yaml
  `aa4d209f…8298`。
- 构建：O=`research/ack-btqca/build`，.config 拷自主候选
  fragment-r510928（`b5eb0737…efea`，BT/BT_QCA/BT_HCIUART
  均为 =m，CFI/BTF 开）；工具链官方 clang r510928
  （18.0.0，bid 11368308）+ 本地 tools/root，`LLVM=1
  CROSS_COMPILE=aarch64-linux-gnu- KCFLAGS=-Wno-error -j2`，
  另需 `BISON_PKGDATADIR`/`M4` 指向 tools/root（前两次
  modules_prepare 因 bison/m4 数据路径失败，属环境非代码）。
- `modules_prepare` rc=0；`W=1 drivers/bluetooth/btqca.o
  drivers/bluetooth/hci_qca.o` **rc=0**，两文件无编译警告
  （日志中警告仅 genksyms parse.y 既有冲突）。
  btqca.o 255,960 B `c8036bc5…846d`；hci_qca.o
  349,544 B `50bc1fd5…17bc`。strings 实证
  `qca/ornbtfw%02x.tlv`、`qca/ornnv%02x.bin`、
  `qcom,wcn7750-bt`、八轨名（含 vddrfa1/vddipa2p2）、
  `qca_soc_data_wcn7750` 均入目标文件。
  `scripts/check-btqca-wcn7750-draft.py --self-test` PASS。

## 边界

- 只证**编译通过**（.o 级，未做 modpost/.ko 链接、未跑
  dt_binding_check）；不证 probe/setup/固件加载/运行时。
- load_uA=0 的 TODO(onyx/NL) 仍在，构建启用（进候选
  镜像）前须定版投票值；本验证不解除该阻塞。
- 草案仍未进主候选树/产物，L2 蓝牙、hmt20 禁用、探针
  NO-GO、UNVERIFIED 禁刷不变。副本与构建目录在
  `research/ack-btqca/`（不入研究包）。

## 补：modpost/.ko 与 dt_binding_check（2026-12-25）

主机侧独立副本 `research/ack-btqca/`，主候选未动
（主树 git status 干净；仅只读 symlink 主候选
fragment-r510928 的 vmlinux/vmlinux.o/vmlinux.a/
System.map/vmlinux.symvers 与拷贝其 Module.symvers
`1a51dd9c…8b10` 进副本 build 目录）。

### modpost/.ko

- kbuild `single_modules` 路径因副本无完整 vmlinux
  构建图（.vmlinux.objs 拖 built-in.a）走不通，改同
  参数手动 modpost：`scripts/mod/modpost -m -a -o
  modules-only.symvers -i Module.symvers vmlinux.o
  net/bluetooth/bluetooth.o drivers/bluetooth/btqca.o
  drivers/bluetooth/hci_uart.o`，**rc=0、零 undefined**
  （日志 `research/ack-btqca/modpost-manual.log`，空）。
  注：hci_qca 是 hci_uart 复合件，无独立 .ko。
- .mod.o 以修正的 KBUILD_MODNAME/-DMODULE 重编，
  `ld.lld -r -T scripts/module.lds` 链接：
  - btqca.ko 470,736 B `b82a71fa…88b7`，
    depends=bluetooth，license=GPL
  - hci_uart.ko 2,112,952 B `6a8b648b…020`，
    depends=bluetooth,btbcm,btqca，
    alias `of:N*T*Cqcom,wcn7750-bt`
  - bluetooth.ko（对照件）9,135,288 B `7143c5e5…113`
  - vermagic `6.6.77-4k-g4a507830d890-dirty SMP
    preempt mod_unload modversions aarch64`
    （-dirty 因草案 patch；与主候选 clean vermagic
    的 same_magic 口径见既有记录）
- __versions CRC 对 fragment symvers 逐条核：
  btqca 25 条、hci_uart 175 条，mismatch/缺失均 0。
- 未做：BTF resolve_btfids、模块签名（手动链接
  未签）、运行时加载。load_uA TODO 阻塞不变。

### dt_binding_check

- venv `research/ack-btqca/venv-dt` 装 dtschema
  2026.12（pip，主机侧）；`make dt_binding_check
  DT_SCHEMA_FILES=Documentation/devicetree/bindings/
  net/bluetooth/qualcomm-bluetooth.yaml` **rc=0**，
  example dts 提取 + DTC_CHK 通过，yaml 含
  `qcom,wcn7750-bt` 两处（compatible 枚举 +
  条件分支），文件哈希 `aa4d209f…8298` 与应用后
  记录一致。日志 `dt-binding-check.log`
  `c91f9db3…12e`；其中警告均为全树 schema 处理的
  既有项（duplicate compatible 等，dtschema 版本
  新于内核），无 qualcomm-bluetooth 相关错误；
  yamllint 未装跳过，pahole libdw 警告与本检查无关。

边界不变：只证 modpost/链接与 binding schema 静态
通过，不证 probe/setup/固件/运行时；草案未进主
候选，L2 蓝牙、hmt20 禁用、探针 NO-GO、
UNVERIFIED 禁刷不变。
