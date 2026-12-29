# stage-1 草案 — UNVERIFIED / NOT BUILT / NOT RUN

2026-12-24 并行线 A 新增。设计依据 `../../docs/nixos/INITRAMFS_USB_DESIGN.md`。

- `onyx-stage1-init.sh`：busybox 探针形态 (c) init 草案。顺序 T0–T6：
  cmdline 开关 → 伪文件系统 → pstore 收割/S1 → authorized_keys
  fail-closed 门 → UDC 等待（15 s 草案值）→ dropbear 密钥登录
  :2222 → gadget 组装绑定 → NCM 静态 172.16.42.1/24 → S2 →
  RAM-only 停留。持久 rootfs/switch_root 未实现，落 emergency 并明示。
- `onyx-usb-gadget.sh`：configfs NCM+ACM 组装，ACM 在前、绑定最后、
  已绑定则接管不重建、无 UDC 可见失败。与 stage-2
  `../modules/usb-gadget.nix` 同契约（VID/PID/MAC/IP/顺序一致）。
- pstore 证据（KX，KI-4..KI-7 草案）：T2 挂载后复制 residue 到
  tmpfs 并生成 `pstore-manifest.tsv`（文件名/大小/SHA256/复制结果，
  原件不删除），`pstore-evidence.txt` 回报 DT ramoops 节点原始
  hex、ramoops 参数、cmdline exact-token 计数与 dmesg 后端注册
  判读（`backend_evidence=`；`pstore.backend` 参数值本身不作证）；
  每阶段 `mark` 另写 `/dev/pmsg0`（阶段码+uptime），失败记录到
  `pmsg-failures.log` 且不阻断主流程。busybox 须含 `sha256sum`、
  `od` applet，否则清单哈希与 DT hex 均记 `UNAVAILABLE` 明示
  （LK；hex 另区分 `MISSING`/`EMPTY`，不再空串静默）。
- PATH 与通道降级（LK，关闭 LG 三缺口）：两脚本顶部显式
  `PATH=/bin:/usr/bin:/sbin:/usr/sbin`，不押 ash 编译期默认；
  staging 须含 `/bin/ip`（busybox `ip` 首选，冒烟失败才换
  iproute2 精简集，见接线 §4.1）。dropbear 缺失/启动失败打
  `S1-NOSSH` 后继续 gadget（ACM 诊断）；T6b 配址后以
  `ip addr show` 回读校验，未验得地址不打 plain `S2`，改打
  `S2-NOIP`/`S2-NOSSH`/`S2-NOSSH-NOIP`，RAM-only 停留标记保留
  降级后缀，`$STATE/channel-status.txt` 记录 `ssh_ok/ip_ok`。
- 静态检查：`../../scripts/test-stage1-synthetic.py`（sh -n + 文本
  不变量 + 抽取 KX 函数块在假 proc/sys/pstore 树合成实跑；init
  本体从不执行）。通过不等于可启动。
- 未知/待定：模块闭包（H-2/KMI）、UDC/ADSP（D-USB-1）、ttyGS0
  节点与 ACM getty 认证、序列号持久化、dropbear authorized_keys
  路径细节（`-D` 语义须构建期核）、看门狗喂狗。
- 红线：无私钥/密码/telnet；emergency 无认证 shell 仅显式开关或
  失败路径；任何上机须单独授权。
