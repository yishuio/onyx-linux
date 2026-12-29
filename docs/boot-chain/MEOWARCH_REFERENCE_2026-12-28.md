# MeowArch-open 参考评估（2026-12-28）

零真机、只读公开仓，未运行其代码、未下载镜像。来源：github.com/MeowArch-open 组织页及 Manifest / Project_Mu / common_rootfs / Android_Tools 仓（shallow 克隆只读核对），sm8550 四仓与 sm8650 Display 仓页面。

## 先纠正设备定性

- MeowArch 当前唯一成形目标是 **zorn / SM8650**（Manifest 与 common_rootfs README 明示），不是天玑平台；帖子里的 mu_zorn 即此。SM8650 与 onyx 的 SM8735 同为高通近世代，但寄存器/DT/固件不可移植。
- sm8550AB 的 Wifi/Bluetooth/Touch/Power 四仓**均为空仓**，只有组织页描述（ath12k WCN785x、hci_uart+btqca、Goodix GT9916、qcom_battmgr）。描述可作远期子系统选型线索，无代码可借；onyx 无线是 WCN7750 集成式、触控 NT38771，器件也不同。
- sm8650AB Display 仓有 dts/firmware/patches/services/source 结构，README 实为 GPL 全文，无使用说明；仅结构参考。

## Android_Tools adbd FunctionFS（重点）

- 形态：AOSP adbd 用 CMake 独立构建为 glibc aarch64 二进制，TCP 5555 + USB FunctionFS；补丁 0003 摘掉 `usb_init()` 的 `__ANDROID__` 守卫，daemon 检测 `/dev/usb-ffs/adb/ep0` 后启用 USB 传输，需内核 CONFIG_AIO。CI 有 TCP smoke test 与「补丁真编译进去」的断言（曾因补丁静默失败导致 USB 从未启用，他们加了 objdump 断言——这条纪律值得借）。
- **但 USB 路径按现仓脚本走不通（静态核对）**：打包的 `adbd-usb` helper 把 functionfs 挂在 `/dev/ffs-adbd`，daemon 却只认 `/dev/usb-ffs/adb/ep0`，路径对不上；helper 注释自承 USB 是 best-effort、未自动化。且 helper 在 daemon 打开 ep0 写描述符之前就把 gadget 绑 UDC，时序亦可疑。故该仓证明的是「adbd 可在 glibc 上编译运行（TCP 已 CI 实证）」，**不证明 USB FunctionFS 枚举已通**。
- 对 ONYX 的定位：我们的卡点在 UDC/枚举面（EP0 不应答），在 gadget function 层之下；换 FunctionFS/adbd 解决不了当前卡点。枚举通之后，adbd 可作为 ACM 串口/ECM+SSH 之外的第三条调试通道候选（adb shell/push/pull），届时须自写正确的 configfs 序列：挂 `/dev/usb-ffs/adb`、daemon 先开 ep0、再绑 UDC，并处理 NO_AUTH 安全面（默认无 RSA 认证，网络可见即任意 shell，不可原样进常驻系统）。

## rootfs 组织

- common_rootfs 只管 Arch 用户空间与包策略，内核/UEFI/子系统仓分离，运行时产物以 component 接口注入（common/display/audio/touch/modem/wifi 目录契约）；`--public-no-modem` 公开版契约显式剔除私有 Modem 的补丁/固件/服务。
- 包保护：IgnorePkg + pacman hook 双重拒绝升级内核/firmware，protected 版本锁文件 + check 脚本，镜像源缺版本则构建失败不静默换版。AUR 以 lock 文件钉 commit。构建顺序六步写死，base DT 随 profile 走。
- 对 NixOS 的等价借鉴：我们天然有 flake.lock 与 generation，纪律已更强；可借的是「公开版显式剔除私有组件」的契约写法与 component 目录接口，用于远期研究包/公开构建边界。

## UEFI 构建与支持设备

- Project_Mu 为 Mu-Silicium fork，Platforms 只有 Xiaomi/zornPkg 与 Qualcomm/qrd8550Pkg；构建 `build_uefi.py -d zorn -m 0/1 -c` 出 Mu-zorn-0/1.img。`build_active_devices.sh` 引用的 Status.md 已被最新提交删除，脚本现已失效——支持设备清单以 Manifest 的 zorn 单设备为准。
- Manifest 用 repo 工具全仓钉 commit、分组 default/private/uefi，UEFI 嵌套路径复刻 Mu workspace 替代 gitmodules；三产物契约 ESP.img（FAT32，GRUB+Image+dtb）/ UEFI / rootfs.img，builder 不得静默换 DTB/内核。月度 CI 出 public-no-modem 版传 Azure。
- 内核仓为 Arch 内核 fork，Manifest 钉 v7.2.7-meowarch1 单 commit「fully-baked」含全部子系统驱动，靠 blob SHA 验证 rebase 无冲突。SM8650 有主线地基，SM8735 没有，驱动不可借。

## 分级结论

- 现在可借：无。不改变直发 V42（备选 V43/V44）。
- 枚举通后可借：adbd glibc 构建配方作第三调试通道（须自写 configfs 序列、关 NO_AUTH 默认）；补丁生效断言纪律。
- 远期可借：Manifest 钉版分组、三产物契约、public-no-modem 公开边界、rootfs 包保护等价纪律、ESP/GRUB 形态。
- 不可借：SM8650/SM8550 驱动与 DT、空仓描述当实现、adbd-usb helper 原样、Mu zorn 平台代码。
