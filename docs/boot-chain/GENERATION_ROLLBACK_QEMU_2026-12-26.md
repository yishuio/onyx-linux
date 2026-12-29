# NixOS generation 更新与回滚 QEMU 演练（2026-12-26）

主机侧，零真机写入、未上机、产物 UNVERIFIED 禁刷。
避开 SSH 线（仅只读借用其 QEMU 8.2.2 deb 解包二进制）。
研究包攒批，未重打包。

## 方法

- 镜像：closure2 镜像稀疏副本
  `artifacts/generation-rollback-qemu-UNVERIFIED/rootfs-gen-drill-UNVERIFIED.img`
  （副本初始 SHA256 与原件一致
  `253dfe1b2a8e62e12c8d80d626b3d3a86f023d604ea96cf03e4e7f2b4889988c`；
  演练后已写入 generation 链接/marker/machine-id，不再等同原件）。
- 内核：既有 systemd 冒烟 Image（781 =y，PL011/VIRTIO，
  只主机用）；initrd 为 rootfs initrd 副本加 generation 判据，
  SHA256
  `b2edc3318976980a097e25bcdb4a8b66172f62cb206cddc5a148d710a088465b`
  （VM 重启后 cpio 缺失，改 python 写 newc+`gzip -n`，
  mtime=0）。
- initrd 新增（演练设计，非变体原件）：
  - cmdline `onyx.generation=N` 选代：initrd 内（rootfs rw
    已挂载）`ln -sf system-N-link
    /nix/var/nix/profiles/system`、写 `/onyx-generation`
    marker、`sync`，串口 echo `ONYX-GENERATION-SELECT`。
    gen2 链接首次选择时创建，指向与 gen1 相同的 toplevel
    ——**同 toplevel stand-in**，只证 profile 切换/回滚
    机制，不证新 toplevel 内容差异。
  - 判据（switch_root 前）：profile 链接存在、目标
    `init` 可执行、`/sbin/init` 目标与 profile 目标
    `/init` 一致；任一不过进救援分页，不进 systemd。
  - switch_root 改 exec
    `/nix/var/nix/profiles/system/init`，即实际启动所选
    generation，而非固定 `/sbin/init`。
- 启动脚本 `run-qemu.sh`（SHA256
  `a774c57c455c6b9d441103441d045aa6247b4e9f645f6d67ae096711fcd87c3b`）：
  virt/cortex-a57/2 GiB/virtio-blk-device 直挂，
  `-nic none`（缺 efi-virtio.rom 的绕法）。

## 结果（四启动）

1. **gen2 切换+持久化 PASS**（`serial-gen2.log`）：
   `onyx.generation=2` 选择后无参数重启动，
   `ONYX-GENERATION profile=system-2-link …
   marker=generation-2`、CHECK ok、switch_root、
   Reached Multi-User，Startup 37.482s（TCG 与并行线
   竞争，时长不作判据）。
2. **回滚 gen1 PASS**（`serial-rollback-gen1.log`）：
   `onyx.generation=1`，profile=system-1-link、
   marker=generation-1、CHECK ok、Multi-User，
   Startup 5.868s。
3. **负例 gen99 正确拦截**
   （`serial-negative-gen99.log`）：profile 指向不存在的
   system-99-link，`ONYX-ROOTFS-RESCUE
   fail=generation-profile-missing`，systemd 未启动
   （Multi-User 计数 0），救援分页正常。
4. **救援后恢复 PASS**（`serial-recovery-gen1.log`）：
   负例后 `onyx.generation=1` 重新选代，
   profile=system-1-link、Multi-User，Startup 6.842s。
   即坏 profile 不砖：下一次启动显式选已知好代即可。

## 抓到的坑

- **离线 debugfs 改 journaled ext4 不可靠**：guest
  timeout 强杀后 journal 未回放，debugfs 新建的
  system-2-link/system 链接被 guest journal replay
  冲成 mode 0，profile 读为空。结论：generation 切换
  必须在 guest/initrd 内由内核写（或干净关机+fsck 后
  离线改），不得在未干净卸载的镜像上 debugfs 直改。
  本演练已改 initrd 内切换并复测通过。
- debugfs `symlink` 参数序为 `symlink <linkname>
  <target>`，反写会试图创建 target 名文件。

## 判据（更新/回滚签字项）

- 更新：新 generation 链接与 toplevel 先完整落盘
  （closure 校验过）再 repoint profile；repoint 与
  marker 同步 `sync`；下一次启动串口须见
  `ONYX-GENERATION profile=system-N-link` + CHECK ok
  + Multi-User，三者缺一判更新失败、回滚上一代。
- 回滚：显式选上一已知好代（cmdline 或 bootloader
  菜单），判据同上；坏代不删链接先保留取证，
  确认回滚成功后再清理。
- 真 toplevel 变更时 `/sbin/init` 绝对链接会与新
  profile 不一致触发 `generation-init-mismatch`：
  真机更新流程须二选一签字——同步更新 `/sbin/init`
  指向新 toplevel，或去掉该一致性检查、只认 profile
  （本演练 exec 已认 profile）。未签字前不做真更新。
- 本演练不证明：新 toplevel 构建/closure 增量导入、
  switch-to-configuration 热切换、bootloader 菜单选代、
  真机 USB/UFS 上 profile 写入持久性。执行仍 no-go，
  UNVERIFIED 禁刷。
