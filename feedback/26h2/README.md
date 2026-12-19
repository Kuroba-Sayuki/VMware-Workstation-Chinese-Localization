# Windows Workstation 26H2 简中消息补译

本目录仅提供增量和离线生成器。目标为 26.5.0 build 25993741。适配范围和仍显示英文的控件见[实测记录](../26H2-zh-CN.md)。

## 本地生成

需要 Python 3.9 或更新版本，仅使用标准库。请自行从签名有效的官方 17.6.4 build 24832109 安装介质准备原装简中 vmware.vmsg，并提供 26H2 原始 messages 目录下的 es 和 fr 文本。保持原始字节和换行。脚本按 SHA-256 核对版本。

在本目录运行下列 PowerShell 命令，将示例输入路径换成本地路径。输出请放在仓库和安装目录之外。

```powershell
python .\build.py --zh 'D:\local\17.6.4\zh_CN\vmware.vmsg' --messages 'C:\Program Files\VMware\VMware Workstation\messages' --out "$env:TEMP\vmware-26H2-zh_CN.vmsg"
```

脚本不联网，不安装资源，不修改偏好，不覆盖已有文件。生成前后均有校验，输入不符或生成内容与实测版不同会在写入前停止。输出为 7,038 个消息键，SHA-256 为 `cb5c98bd5fcdcae39467f87fff952ebba32bfab3ff106cba3411c700c838c255`。仅供本地验证，请勿提交生成文件。

## 差异

以 26H2 西语文件的键顺序为准。6,858 条沿用本地简中值。其余 180 条由 delta.json 描述，含 137 条补译或修订、12 条本地键引用、23 条系统名称格式转换、7 条整数参数修正和 1 条 USB 版本修正。另跳过 17 条空白或格式存疑消息。覆盖数不代表全部界面均已汉化。
