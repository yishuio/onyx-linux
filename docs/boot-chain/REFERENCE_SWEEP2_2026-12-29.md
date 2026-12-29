# 第二轮参考扫荡（国内社区）2026-12-29

范围：linux.do、酷安、知乎/B站/4PDA（公开索引可达部分）。关键词 SM8735/tuna/onyx/红米Turbo4Pro Linux、骁龙8sGen4 主线、USB gadget枚举未知设备、eUSB2 repeater、双系统合体BOOT。避开已评估清单。

## 结论
**无改变 V42 直发的新证据。** onyx 原生 Linux 社区仍空白（除 HakiOS 自述与 XDA 征集）；国内社区新帖多为老芯片/平板形态参考。

## 条目
| 链接 | 价值 | 证据 |
|---|---|---|
| https://linux.do/t/topic/247272 | 小米平板5 nabu Arch+HyperOS 双系统记录，正文链接 Guide-Linux-Nabu/lon-tool；形态参考，SM8150 老地基 | C |
| https://github.com/Remoparrot/skyward-onyx | onyx 第三方 recovery：触摸 NT38771、WLAN WCN7750、AW8697 已真机（旧版）；远期 recovery 形态/器件拉起顺序参考，本版未上机 | B |
| https://learn.microsoft.com/zh-cn/windows-hardware/drivers/usbcon/case-study--troubleshooting-an-unknown-usb-device-by-using-etw-and-netmon | 未知设备枚举失败分类：复位超时/设址失败/描述符失败；主机侧 ETW 判读方法 | A |
| https://git.ti.com/cgit/ti-linux-kernel/ti-linux-kernel/tree/Documentation/devicetree/bindings/phy/qcom,snps-eusb2-repeater.yaml?id=d26935690c03fe8159d42358bed1c56252700cd1 | binding 已含 qcom,pm7550ba-eusb2-repeater compatible，与 live 节点对位 | A |
| https://unixnu.com/devices/onyx | UniXNU onyx 页自称 planned、无真机启动声称 | C |

酷安/知乎/B站/4PDA 公开索引未检出 SM8735 原生 Linux 新成果；4PDA 只有 onyx 定制 ROM 线。
