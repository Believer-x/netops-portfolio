# M00 · 环境准备

**目标**：装好 Git、Python、VS Code，创建 GitHub 作品集仓库；WSL2 + Docker 为后续容器实验室做准备。

**预计**：1.5–3 小时（WSL2 可能需要重启电脑；若卡住超过 30 分钟先跳过，继续 M01）

---

## 任务 1：安装工具（PowerShell）

```powershell
winget install --id Git.Git -e --accept-source-agreements --accept-package-agreements
winget install --id Python.Python.3.12 -e --accept-source-agreements --accept-package-agreements
winget install --id Microsoft.VisualStudioCode -e --accept-source-agreements --accept-package-agreements
```

装完**关闭并重新打开** PowerShell，验证：

```powershell
git --version
py -3.12 --version
code --version
```

- 如果 `python` 命令打开了 Microsoft Store，这是 Windows 自带别名；后续用 `py -3.12`，并在“设置 → 应用 → 应用执行别名”关闭 `python.exe` / `python3.exe` 别名即可。
- 任何一步报错，不要反复重试，把完整报错发我。

## 任务 2：创建 GitHub 仓库并推送

1. 注册/登录 GitHub，新建仓库：名称 `netops-portfolio`，类型 **Public**，**不要**勾选 README / .gitignore / license（本地已有文件）。
2. 配置 Git 身份（换成你自己的）：

```powershell
git config --global user.name "你的名字拼音"
git config --global user.email "你注册 GitHub 用的邮箱"
```

3. 在作品集目录初始化并推送（把 `<你的GitHub用户名>` 换成你的）：

```powershell
cd C:\Users\15866\Documents\deepseek-harness\default-workspace\netops-portfolio
git init
git add .
git commit -m "chore: init portfolio scaffold"
git branch -M main
git remote add origin https://github.com/<你的GitHub用户名>/netops-portfolio.git
git push -u origin main
```

首次 push 会弹浏览器登录 GitHub，按提示授权即可。如果 GitHub 一直连不上，告诉我，我们改用 Gitee 或换时间再来。

## 任务 3：Python 冒烟测试

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe --version
```

之后项目统一用 `.venv\Scripts\python.exe`，暂时不用管激活脚本。

## 任务 4：WSL2 + Docker Desktop（可稍后进行，M08 前必须完成）

1. **以管理员身份**打开 PowerShell，执行 `wsl --install`，按提示重启电脑。
2. 重启后验证：`wsl --list --verbose`（Ubuntu 应为 VERSION 2）。
3. 安装 Docker Desktop：

```powershell
winget install --id Docker.DockerDesktop -e --accept-source-agreements --accept-package-agreements
```

4. 首次启动 Docker Desktop，使用 WSL2 后端；在 Settings → Resources → WSL Integration 中启用 Ubuntu。
5. 验证：`docker run hello-world`。

说明：本机 16GB 内存 / 8 核 16 线程足够跑少量容器。若 `wsl --install` 报虚拟化未开启，需要进 BIOS 打开 SVM（AMD Virtualization）；把截图发我。

---

## 证据与提交

1. 记录工具版本到 `evidence/M00/environment.txt`：

```powershell
New-Item -ItemType Directory -Force evidence\M00 | Out-Null
$lines = @(
  "date: $(Get-Date -Format 'yyyy-MM-dd HH:mm')",
  "git: $(git --version 2>&1)",
  "python: $(py -3.12 --version 2>&1)",
  "python(exe): $(Get-Command python -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Source 2>$null)",
  "vscode: $(code --version 2>&1 | Select-Object -First 1)",
  "docker: $(docker --version 2>&1)",
  "wsl: $(wsl --list --verbose 2>&1 | Out-String)"
)
$lines | Out-File -Encoding utf8 evidence\M00\environment.txt
```

2. 填好 `PROGRESS.md`：M00 状态、日期、证据路径、GitHub 仓库链接。
3. 提交并推送：

```powershell
git add -A
git commit -m "chore(env): complete M00"
git push
```

4. 回我：

> **M00 完成**
> 仓库：https://github.com/<你的用户名>/netops-portfolio
> Docker/WSL 状态：已完成 / 进行中 / 报错（贴报错）

## 通关标准

- [ ] `git --version`、`py -3.12 --version`、`code --version` 均正常
- [ ] GitHub 仓库可公开访问且首次 push 成功
- [ ] `evidence/M00/environment.txt` 已提交
- [ ] `PROGRESS.md` 已更新
- [ ] Docker 状态明确（已完成，或有报错记录，可延后）
