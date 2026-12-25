# 听记 · BiliLocal

Windows 本地 B 站视频笔记工具。粘贴 BV 链接或使用浏览器扩展，优先提取可用字幕，缺少字幕时用 Paraformer 在本机转写中文音轨。支持时间戳、Markdown 笔记和树形导图。

## 从源码启动

使用 Windows x64、Python 3.12 和系统自带的 curl。在项目根目录运行以下命令。

```powershell
py -3.12 setup_runtime.py
.\启动.cmd
```

首次配置会从 PyPI 安装依赖，并从 ModelScope 下载中文模型及词表。已有完整本地版可直接运行启动脚本。浏览器访问 http://127.0.0.1:17863/ 。

网页模型通过剪贴板手动交换内容。自动总结需要本机运行 Ollama 并预先下载模型。运行环境、缓存、个人笔记和转写保存在本地，Git 忽略这些文件。换电脑时请单独迁移 notes 目录。

[操作指南和浏览器扩展安装](使用说明.md) · [字幕选择代码许可](extension/LICENSE-subtitles.txt) · [字幕解析代码许可](extension/LICENSE-dsh.txt)
