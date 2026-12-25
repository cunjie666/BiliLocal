# 开发与发布手册

## 准备工作区

已有项目直接在包含 `app.py` 的仓库根目录工作。首次使用另一台 Windows x64 电脑时，登录有仓库权限的 GitHub 账号，准备 Git、Python 3.12 x64 和 curl，再运行以下 PowerShell 命令。

```powershell
git clone https://github.com/cunjie666/BiliLocal.git
Set-Location BiliLocal
py -3.12 setup_runtime.py
.\启动.cmd
```

安装脚本会把虚拟环境和模型放入 runtime。若手头已有随附 Python 的本地版，可双击启动。打开 http://127.0.0.1:17863/ 检查首页。结束时在对应服务窗口按 Ctrl+C。个人数据单独备份，迁移时先关闭服务再复制 notes。

## 从任务到合并

1. 在 [Issues](https://github.com/cunjie666/BiliLocal/issues) 搜索相近问题，使用需求或缺陷模板，写明验收标准。为近期任务选择里程碑。状态和复现结果集中记在 Issue。
2. 检查工作区。若有未提交修改，先确认归属并保留。下例适用于干净的工作区，分支名中的 2 对应自动标点任务。

```powershell
git status -sb
git switch main
git pull --ff-only origin main
git switch -c feat/2-punctuation
```

3. 分支前缀使用 feat、fix 或 docs。一次提交聚焦一件事。按实际文件选择暂存路径，检查 `git diff --cached --stat`、`git diff --cached` 和 `git diff --cached --check`，确认没有个人数据和运行文件。
4. 提交后用 `git push -u origin HEAD` 推送开发分支，提交 PR 到 main。部分实现使用 `Refs #2`，全部验收通过才使用 `Closes #2`。记录验证结果和未测范围。合并后同步 main 并核对远程提交。

## 最小验证

在根目录执行。下面的检查只加载依赖和校验文件，实际音轨、扩展和模型仍需按变更范围测试。

```powershell
$python = '.\runtime\python\python.exe'
if (!(Test-Path $python)) { $python = '.\runtime\venv\Scripts\python.exe' }
& $python -E -s -B -c "import app, transcribe, json, pathlib; json.loads(pathlib.Path('extension/manifest.json').read_text('utf8')); print('OK')"
git diff --check
```

启动后另开 PowerShell，运行 `Invoke-RestMethod http://127.0.0.1:17863/history` 检查历史接口。首次启动允许为空。测试写入使用独立工作副本和自制样本。

| 变更范围 | 操作 | 预期结果 |
| --- | --- | --- |
| 字幕与链接 | 输入 BV 号、完整链接、第二分 P、无效链接 | 编号正确，分 P 隔离，无效输入可纠正 |
| 无字幕与转写 | 测试短音频及一次断网，恢复后再试 | 时间单调递增，尾部有原稿，失败后可重试 |
| 笔记与缓存 | 连续保存两版不同笔记并重启 | 旧稿可恢复，新稿可见，原稿复用 |
| 网页模型 | 检查剪贴板，手动贴回示例回答 | 标题、原链接、时间戳完整，导图列表可读 |
| 扩展与 Ollama | 按 [#4](https://github.com/cunjie666/BiliLocal/issues/4) 和 [#5](https://github.com/cunjie666/BiliLocal/issues/5) 验收 | 记录浏览器、模型、异常和恢复结果 |
| 文档 | 检查文件链接、示例命令与版本号 | 入口可达，已发布和候选功能区分明确 |

安装失败先核对 Python 版本与下载连通性。模型校验失败时核查来源和哈希。历史列表为空时检查当前目录及所用端口是否指向预期实例，保留已有 TXT 文件。

## 发布与恢复

- 修复版本递增补丁号，兼容的新功能递增次版本号。发布前检查里程碑、验收记录和用户迁移说明，将 CHANGELOG 未发布条目移入对应版本。
- 在已确认发布的 main 提交上建立带说明的标签。例如发布 v0.2.0 时运行 `git tag -a v0.2.0 -m "听记 v0.2.0"`，再运行 `git push origin refs/tags/v0.2.0`。用 `git ls-remote origin refs/heads/main 'refs/tags/v0.2.0^{}'` 核对提交。
- 发现回归时先保全 notes，在独立目录检出最近稳定标签，用副本验证兼容性。共享主分支通过修复提交或 `git revert` 恢复，发布新的补丁版本，保留旧标签。
- 恢复单篇笔记时关闭服务，先复制当前 Markdown 到安全位置，再复制所需历史副本并改成原始记录键对应的文件名。重启核对内容。
