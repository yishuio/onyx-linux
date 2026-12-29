# onyx FD 云端构建结果（2026-12-24）

用户主对话确认放行后执行。未碰设备、未 fastboot/adb、未刷写。产物 UNVERIFIED、禁止刷写，静态验收不等于真机可启动。

## 构建
- 源码 Mu-Silicium HEAD 96d84defd36bc14748b9d5655cdb9aa9ac7e8035，子模块浅拉取完成（EXIT 0）
- venv pip 依赖安装成功；系统工具 gcc-aarch64/nasm/mono 已就绪
- 首次构建失败：mu_nasm nuget 源 pkgs.dev.azure.com 超时（100s×多轮）；本地补丁禁用 nasm_ext_dep.yaml（系统 nasm 替代，AARCH64 不用 x86 nasm），日志 artifacts/build-logs/07-build.log
- 二次构建成功（RELEASE，taskset 2 核，约 73s）：日志 08-build2.log
  - SILICIUM_UEFI.fd 3145728 B SHA256 e71ae14f1cad74f9f86a3677490082d68c25222465f4ccdb47f9af076fda7944
  - 上游默认 Mu-onyx.img 1622016 B SHA256 946fe75ea05bb1069b1e12fa697219f55a082943e309ef8ddef50729ce260970
  - 静态验收 REJECT（gzip + BootShim header 缺陷，预期）：artifacts/onyx-fd-UNVERIFIED/acceptance.json
- 本地补丁后重构建成功（日志 09-build-patched.log）：BootShim text_offset=0、image_size=FD+112，onyx.toml kernel_compression=none
  - Mu-onyx-patched-UNVERIFIED.img 3645440 B SHA256 7bed0fa4ae806c8f77ace1dbaf038e01fed497abcf3c8c663015aa6e5b91661e
  - FD 哈希不变（补丁只影响 shim/打包）
  - 静态验收 ACCEPT_STATIC_ONLY（14/14 PASS）：acceptance-patched.json

## 产物位置
artifacts/onyx-fd-UNVERIFIED/（FD、上游 img、补丁 img、两份验收 JSON、SHA256SUMS、README-UNVERIFIED）

## 下一步门禁
探针仍需：备份门禁、样本/KMI、用户单独授权 RAM-only fastboot boot、电量与恢复预案。静态通过不证明 UEFI 能执行、GOP/菜单、DT 交接。
