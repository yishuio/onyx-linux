# AnyLaySys 三仓参考评估（2026-12-28）

零真机、主机侧只读。uefi 仓 shallow 克隆到 `research/anylaysys/uefi_oneplus_ace5_pro`（HEAD 8347aef，235M，未运行任何代码）；woa / wsl-gunyah 因克隆内容执行风险检查拦截，改读 GitHub 页面文本，未克隆、未运行。

## 三仓是什么

- **uefi_oneplus_ace5_pro**：OnePlus Ace 5 Pro（hummer，PKR110，SM8750-AB，16GB）Mu UEFI。产出 Android boot 镜像 `hummer.img`，Boot Menu 有 General/EFR/Mass/USB/FFU/Exit。General 启 Windows，EFR 启内嵌 Linux payload（含 REC，`build.py -ow` 打包，linux 仓不在本次三仓内），Mass 是 USB 大容量存储。需 `Binaries/hummer` 设备固件文件（闭源 DXE 驱动集）。
- **woa_oneplus_ace5_pro**：同机 Windows 11 ARM64 驱动/固件/应用仓（AGPL-3.0），配合 UEFI 用。支持清单几乎全绿（屏/触控/相机/音频/指纹/NFC/无线/蜂窝/GPU/NPU/快充等）。安装会格式化目标分区、测试签名、DISM 注入驱动。USB 侧有内核 MTP、qcom_usbfn 服务、网络共享 TAP。
- **wsl-gunyah**：微软 WSL 的 Gunyah 后端移植（MIT），在 WoA Windows 里用高通 Gunyah hypervisor 跑 ARM64 WSL2，VirtIO vsock 连接。依赖 Gunyah VMM + WSL 内核/DT + 微软 ARM64 WSL。

## 重点项核查

### BootShim 打包格式
`BootShim/BootShim.S` 极小汇编垫片：可选 ARM64 kernel header（text_offset=FD_BASE、image_size=FD_SIZE、ARM\x64 magic），把紧跟其后的 FD payload 拷贝到 FD_BASE（hummer 为 0xA7100000，size 0x300000）再跳转。`build_uefi.py`：BootShim.bin + UEFI FD 拼接 → gzip 压缩 → 作 Android boot 镜像 kernel 段（hummer header_version=4、append_dtb=false、ramdisk 用占位 `Resources/ramdisk`）。

与 onyx 对照：同族手法（gzip 载荷进 kernel 段骗 ABL），但 onyx 是 header v1 + gzip(U-Boot)+原厂 DTB 拼接、ramdisk 段装 HKUB 三件套，且已真机实证到内核启动。BootShim 的价值不在格式本身（我们已有等价且更适配的链），在**常驻形态参考**：若将来走 Mu UEFI 常驻，BootShim+FD+gzip+header v4 是 SM8750 上已跑通的打包配方，onyx 需实测 ABL 对 v4/gzip/FD 基址的接受度，不能照搬地址与版本。

### EFR embedded Linux payload
EFR 是 Boot Menu 里一个以 GUID（HUMMER_LINUX_BOOT_FILE_GUID）注册的内嵌 Linux 启动项，General 失败或 ESP 有 EFR.once 标记时走它；payload 由外部 linux 仓 build.py 打进镜像。思路与我们 HKUB 容器同构（固件内嵌 Linux 三件套、失败回退），但实现细节（容器格式、DTB 交接）不在本仓，无法直接借代码；可借的是产品形态：Boot Menu + 一次性标记 + 失败自动落 Linux，是双系统常驻的成熟交互设计。

### USB / mass storage 初始化
UEFI 侧 USB 全靠闭源 Qcom DXE：UsbPwrCtrlDxe、UsbfnDwc3Dxe、UsbMsdDxe、UsbDeviceDxe、UsbConfigDxe、UsbInitDxe（`Binaries/hummer/QcomPkg/Drivers/`），开源侧只有 MassStorage 应用把 BlockIo 绑到 EFI_USB_MSD_PROTOCOL 后 StartDevice/EventHandler 轮询。**对当前 V42 USB 枚举卡点无直接帮助**：没有开源的 DWC3/PHY/clock 初始化序列可对照，SM8750 的 gcc/PHY 寄存器布局也与 SM8735 tuna 不同。唯一可借的是验证思路——UEFI 阶段 mass storage 能枚举即证明 PHY/控制器/供电链在固件层可通；onyx 若将来上 Mu，可用同法把 Linux 枚举问题与硬件链问题分开。

### PIL firmware 加载
WindowsBoot 内有完整开源 PIL loader（Adsp.c）：读 .mdt/.bNN 分段 → SCM TZ_PIL_INIT/MEM → 逐段拷贝 → TZ_PIL_AUTH_RESET，PAS ID 分别 ADSP、GPU ZAP=13、CDSP dtb=0x25/CDSP=18，固件从 Windows DriverStore 注册包路径读取，认证元数据保留到完成，失败不阻断启动、节点隐藏/状态上报。**这是三仓里对 onyx 远期最有价值的代码参考**：NixOS 侧将来加载 ADSP/CDSP/GPU zap 时，PIL 序列、PAS 认证、失败降级模式都可对照（onyx 的 PAS ID、保留区地址、固件来源须按 SM8735 原厂包重核，不可照搬 hummer 地址）。当前 L0（USB/SSH/UFS/fb）用不到。

### 与 onyx SM8735 差异
- SoC：SM8750-AB（hummer）vs SM8735（tuna/onyx），gcc/PHY/GDSC/PAS/内存图全不同，寄存器级不可移植。
- 目标系统：WoA Windows + ACPI vs NixOS + DTB；ACPI 表、Windows 驱动、注册表读固件路径整套与我们无关。
- 形态：常驻 UEFI + 格式化分区装 Windows vs 我们 RAM-only 不写分区；其安装路径与我们的安全边界冲突，不可借。
- 闭源依赖：UEFI 仓依赖 Binaries/hummer 闭源 DXE 与设备固件，onyx 无对应包，整仓不可直接构建上机。

## 结论

**可借（现在）**：几乎没有直接解 V42 卡点的东西。BootShim/EFR 只作形态对照，我们的链已实证且更适配；USB 初始化闭源无序列可抄。

**可借（远期）**：① Mu UEFI 常驻时的 BootShim 打包配方与 Boot Menu/EFR.once 交互；② PIL loader 序列与失败降级（ADSP/CDSP/GPU 固件加载阶段）；③ UEFI mass storage 作为硬件链独立验证手段。

**不可借**：SM8750 寄存器/地址/PAS ID、ACPI/WoA 驱动、格式化分区安装、闭源 Binaries、wsl-gunyah（依赖 WoA+Gunyah，与 NixOS 双系统路线无关，仅当将来在 onyx 跑 Windows+WSL 时才有意义）。

一句话：这三仓证明了同代高通平台上「ABL→UEFI→双系统」能做到很完整，是远期常驻形态的好参照；但对当前 USB 枚举关键路径无增量，不改变直发 V42 计划。
