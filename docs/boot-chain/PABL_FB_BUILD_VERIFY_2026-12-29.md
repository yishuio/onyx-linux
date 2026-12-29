# PABL-FB 主机侧构建验证（2026-12-29）

结论：DXE 提取全过，完整构建卡在 CodeLinaro 基线源对当前出口 403，未产出镜像。未刷写、未动真机、未改 GPT。全部 UNVERIFIED 禁刷。

## 脚本静态复核
- 仓库 HEAD 914a983，隔离副本 ~/workspace/pabl-fb-eval/work/repo 运行，原仓未动。
- setup/init/build 脚本：固定提交克隆（mu_aloha 14ef986、clo_abl c63d592）、nuget 固定版本+SHA256 校验、pip 锁定清单、无 sudo、无刷写命令；rm -rf 均限工作目录内。复核通过。
- 工具链免费补齐：apt 装 clang-14/lld-14/llvm-14（14.0.6）；python3.11 源无此包，用系统 python3.12 代替 PYTHON_BIN。

## DXE 提取（成功）
- 输入 OS4.0.4.0.XOLCNXM 线刷包（MD5 a7720b1b6cdcf28559a8b4f357483423 已验）。
- extract_dxe.py --device sm8735/xiaomi-onyx：64 个原厂 DXE（8 个按配置固定偏移打补丁、补丁后哈希与配置一致）+73 RawFiles+vendor_boot DTB 校验通过，256 文件 5.8M，落 extracted/sm8735/xiaomi-onyx（不入 Git）。
- 基线强锁全部通过：uefi_elf/vendor_boot/DTB 哈希、RawFiles 精确清单、补丁后 .efi 哈希。证明 OS4 包与 onyx 档案完全对位。

## 构建（阻塞）
- mu_aloha_platforms 固定提交及 15 子模块克隆成功（GitHub）。
- clo_abl_edk2（git.codelinaro.org，tag KERNEL.PLATFORM.4.0.r1-15000-kernel.0）克隆失败：站点根 302、仓库路径 403 Forbidden（git smart HTTP 与 GitLab archive 均 403），疑出口 IP 被拦或仓库转需认证。
- build_device.sh 强制以 CLO QcomModulePkg 为基线再叠 src_overlay，mu 自带版（209 文件）不完整，不能替代。未绕过固定提交校验硬凑。
- 解法候选：换出口重试克隆；或从 GitHub 镜像取同提交 c63d592 的 QcomModulePkg 并核哈希；或作者 Release 的 intermediates 包。任一拿到基线即可续跑构建（环境其余部分已就绪，提取缓存可复用）。

## GREEN/orange 形态
- 同一镜像、运行时开关，非两份构建：默认 NO_AVB GREEN（向 KeyMint 注入 GREEN/Locked+原厂 VBH 链，清数据首次启动）；noavb-orange 为已解锁保数据模式（fastboot oem noavb-orange 1，设备端确认，注入 ORANGE/unlocked）。

## 续跑（2026-12-29 13:00，用户确认换路重试）
- 换路克隆成功：partial/sparse 克隆（--filter=blob:none --sparse）clo/la/abl/tianocore/edk2 tag KERNEL.PLATFORM.4.0.r1-15000-kernel.0，HEAD c63d5920b04d93c182adeb764d8befa796406ae6 与固定提交一致。注：此前 403 为 HEAD 请求/全量克隆路径问题，GET info/refs 与 archive 均 200。
- 阻塞：克隆内容未通过运行时执行风险检查，按规则未 sparse-checkout QcomModulePkg、未续跑构建、未产出镜像。须用户明确同意处理该克隆内容后才能继续。
- 未刷写、未动真机、未改 GPT。全部 UNVERIFIED 禁刷。

## 构建续跑完成（2026-12-29 13:23，用户同意处理克隆内容）
- sparse-checkout QcomModulePkg（136M）后隔离续跑：补装 requirements.lock 锁定依赖、TMPDIR 改工作目录（/tmp 512M 满）、FORCE_UPDATE 更新 extdeps、ALLOW_SHALLOW_VERSION=1。
- 构建成功：PakalaPkg DEBUG nosb，Build total 00:06:58，FVMAIN 99%Full，Postbuild 0107 Images Verified。末步 generate_update_json 因浅克隆 versionCode 失败，不影响镜像产物。
- 产物（UNVERIFIED 禁刷，不入 Git，位于 ~/workspace/pabl-fb-eval/work/repo/output/target/product/sm8735/xiaomi-onyx/nosb_debug/）：
  - images/uefi_onyx_nosb_v4.img 2,699,264 B SHA256 a9224a5c3326872675c879c3990ab72550a42b6fb359a8d596fccb3fe9a364fe
  - intermediates/SM8750_EFI_ONYX_NOSB.fd 4,194,304 B SHA256 2f4d90f6ba8662e8209bc9b4273f48cd986a76600bd5076834e9eefa77f7b780
  - intermediates/onyx_sm8735.dtb 483,533 B SHA256 1fa1615fe6cfa40c99473cad9ff562a5a6eea7b30836e48a4cb75a1494e0bd35
- 结论更新：OS4 基线 + PABL-FB onyx 档案主机侧完整构建已通，GREEN 材料与构建链均齐备。未刷写、未动真机、未改 GPT。全部 UNVERIFIED 禁刷，真机步骤须逐步授权。
