# PABL-FB 主机侧添功能（2026-12-29）

状态：只主机侧构建验证，产物 UNVERIFIED 禁刷，未动真机。
许可：PABL-FB 非商业个人使用许可，自用不分发；增量修改不并入发行物。
改动位置：本地工作克隆 `~/workspace/pabl-fb-eval/work/repo`（src_overlay），未推送。

## 1. ESP 自动发现 UKI（新增，已落代码+构建）

`LinuxLoader.c` BootFromEsp 前新增：扫描全部 SimpleFileSystem 卷的
`\EFI\Linux\*.efi`（上限 16，只读不写 ESP），按文件名降序（最新代在前，
UKI 命名须零填充代号如 `nixos-gen0042.efi`），菜单列出多代，
3 秒超时默认启动第一项，数字键选代，Enter 默认，Esc 回退
`\EFI\BOOT\BOOTAA64.EFI`；UKI LoadImage 失败自动回退 BOOTAA64，不黑屏。
验证：EDK2 构建 Success，`LinuxLoader.efi` 内含新菜单字符串；
整镜像 `uefi_onyx_nosb_v4.img` 2,686,976 B，
SHA256 `749116848a8e4b966284a03a150f3893813586185243086dc7c37e79986779e0`
（基线 a9224a5c…64fe）。构建尾步 update.json 因浅克隆失败，与镜像无关。
工具链注记：本机 llvm-14/aarch64-gcc 已不在，用 clang-23 构建；
no_avb_preinit 复用缓存 elf（源码未变）。

附带修复：`BootLinux.c` ShouldStripFirstStageAvb 悬垂指针
（`GetCurrentSlotSuffix().Suffix` 临时量地址），clang-23 -Wdangling 报错，
改存 Slot 结构体，真 bug。

## 2. 默认启动项记忆（已有，核对通过）

misc 分区 offset 0x1000、magic PABL、CRC32、32B 结构；
PrimaryBootEsp 0=fastboot/1=ESP/2=Android，读时钳位、写时钳位，
缓存+持久化齐。未改代码。

## 3. 菜单中文化（已有，核对通过）

`gen_pabl_i18n.py --check` 通过：280 条字符串、407 个非 ASCII 码点，
en/zh 双语表齐，UiLanguage misc 持久化。未改代码。
注：UKI 菜单新字符串暂英文，入 i18n 表待下轮。

## 4. next-boot 请求页（已有地基+设计）

已有 one-shot：misc OneShotAction 0=无/1=fastboot菜单/2=Android/3=ESP，
消费后清零（ConsumePostAblOneShotAndInitCfg），RequestPostAblOneShotAction
可写。设计增量（未落代码）：借 elish 双页 generation+CRC 形态，
在 misc 保留区加 2×4KiB 请求页，优先级 请求页>菜单>默认项，
充电/recovery 不消费；安卓侧模块按钮与 Linux CLI 双入口写请求页，
PABL 消费后只清一页。等 USB 通后与常驻形态一起落。

## 5. UKI 菜单字符串入 i18n 表（2026-12-29 晚，主机侧）

第 3 节注记的「UKI 菜单新字符串暂英文」已清：4 条入
`pabl_i18n.json` en/zh 双语表（追加表尾，既有 ID 不变）——
`STR_UKI_MENU_HDR`（ESP UKI 条目（最新代在前），3 秒超时启动 [1]：）、
`STR_UKI_MENU_HINT`（数字键=选择 Enter=默认 Esc=回退 BOOTAA64）、
`STR_UKI_BOOTING_FMT`（正在启动 UKI %s ...）、
`STR_UKI_LOADIMAGE_FAIL_FMT`（UKI LoadImage 失败：%r（正在回退）），
格式符 %s/%r 与英文一致。`gen_pabl_i18n.py --check` 通过：
284 条（原 280）、408 个非 ASCII 码点（原 407，新字仅 +1，
其余已在字体子集内）；生成 95+95 ASCII + 408 CJK AA 字形，
pool 265,997 B。`PablI18nIds.h`/`PablI18nData.h` 已重新生成。

接入方式：`LinuxLoader.inf` LibraryClasses 加 `PablI18nLib`
（BootLib 本已依赖该库，平台 DSC 映射现成）；`LinuxLoader.c`
新增 `PablUkiStr16()` 把 `PablStr()` 的 UTF-8 CHAR8 解码为
CHAR16 供控制台 `Print` 作格式串，4 处 Print 改走译文接口，
UiLanguage=EN 时英文回退不变，语言仍由 misc 持久化载入。

构建：PakalaPkg DEBUG nosb、clang-23 增量重编 Success
（no_avb_preinit 复用缓存 elf，源码未变；尾步 update.json
因浅克隆失败，与镜像无关）。新整镜像 `uefi_onyx_nosb_v4.img`
2,691,072 B（较上版 +4,096 B），
SHA256 `7ed25f27d40723b0cf569d0ba4b7f63ba13ffce706c91086d96fe2e9aa9caf29`
（上版 74911684…79e0）。`LinuxLoader.efi`（844,800 B）内
4 条中文与英文原文均以 UTF-8 表形式确认存在。

未验证项：控制台 SimpleTextOut 字体能否渲染 CJK 未上机确认，
中文模式下菜单中文可能显示为缺字/问号（英文模式不受影响）；
真机验证前产物仍 UNVERIFIED 禁刷。PABL 代码改动只留在本地
工作克隆，未推送。

## 6. 5 秒超时 + 英文默认 + 菜单标签（2026-12-29 晚，用户批准重编）

用户定：UKI 菜单超时 3 秒太快改 5 秒；启动菜单改英文默认；
菜单项 Android / NixOS / NixOS Rollback / Fastboot（不标

代码（本地工作克隆，未推送）：`LinuxLoader.c` 等待循环
30→50（100ms×50=5s），第一项标 `NixOS`、第二项标
`NixOS Rollback`；i18n en/zh 文案同步 5s/5 秒。英文默认
核对：`PABL_UI_LANG_EN=0`，缓存初值、misc 读取失败与钳位
回退均为 EN，仅 misc 持久化选过中文才显示中文，无需改代码。

构建：用户批准后 PakalaPkg DEBUG nosb、clang-23 增量重编
Success（no_avb_preinit 复用缓存 elf；尾步 update.json 因
浅克隆失败，与镜像无关）。新整镜像 `uefi_onyx_nosb_v4.img`
2,691,072 B，SHA256
`6ecc897c20a2638879be5e2332baf16eae243c1643073663d0f8838d63073a16`
（上版 7ed25f27…caf29）。`LinuxLoader.efi` 内确认
`NixOS Rollback`（UTF-16）与 `5s timeout`（i18n 表）存在。

产物 UNVERIFIED 禁刷，真机验证前不刷写。
