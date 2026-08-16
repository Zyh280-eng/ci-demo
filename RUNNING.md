# RUNNING — 本地运行指南（无需安装 Allure CLI）

> 本指南说明如何在 VSCode 里运行本项目。
> **运行测试本身不需要安装 Allure 命令行工具**：`allure-pytest` 只是
> `requirements.txt` 里的一个 Python 包，`pip install -r requirements.txt` 时
> 就一起装好了，测试过程会自动产出 Allure 原始结果。
> 只有「在本地生成漂亮的 HTML 报告」才需要独立的 Allure CLI（Java 工具），
> 本指南不依赖它，并提供了零安装的替代方案（见第 4 节）。

---

## 1. 环境要求

- Windows / macOS / Linux 均可
- Python 3.10 及以上
- VSCode（可选：不用 VSCode，终端里也能跑）

---

## 2. 快速开始（VSCode）

### 2.1 打开项目

VSCode → `File` → `Open Folder...` → 选择本项目目录 `E:\ci-demo`

### 2.2 创建虚拟环境并安装依赖

打开终端：菜单 `Terminal` → `New Terminal`（默认 PowerShell），然后执行：

```powershell
# 1) 创建虚拟环境（推荐，避免污染全局 Python）
python -m venv .venv

# 2) 激活虚拟环境
.\.venv\Scripts\Activate.ps1

# 3) 安装依赖
pip install -r requirements.txt
```

> Mac / Linux 激活命令不同：`source .venv/bin/activate`
>
> 如果提示 `python` 不是内部或外部命令：改用 `py -m venv .venv`（Windows 的
> Python 启动器），或先安装 Python 并勾选 **Add Python to PATH**。
>
> Windows 下激活时报「禁止运行脚本」？这是 PowerShell 执行策略限制，见第 5 节 FAQ。

### 2.3 配置 VSCode（一次即可）

1. 左侧扩展栏搜索并安装 **Python**（微软官方扩展，含 Pylance）。
2. `Ctrl+Shift+P` → 输入 `Python: Select Interpreter` → 选择刚创建的 `.venv`。
3. 项目里自带 `pytest.ini`，VSCode 会自动识别 pytest。点击左侧 **测试面板**
   （试管图标），即可看到 `tests/` 下的全部用例。

---

## 3. 运行测试

### 方式 A：VSCode 测试面板（推荐）

- 测试面板里能看到所有用例，支持：单个用例 ▶、整个文件、全部运行；
- 支持断点调试：在用例行号左侧点红点，然后点调试按钮。

### 方式 B：命令行

```powershell
pytest                                          # 全量跑（26 个用例）
pytest -m smoke                                 # 只跑冒烟用例（6 个核心用例）
pytest --cov=app --cov=core --cov-report=term-missing --cov-fail-under=80
                                                # 带覆盖率门禁（与 CI 一致，≥80%）
```

说明：

- 测试运行时会**自动启动一个本地 Demo API**（`tests/conftest.py` 里自动启停），
  不需要手动起服务、不需要联网、不需要数据库。
- 每次运行会在 `reports/allure-results/` 生成 Allure 原始结果
  （JSON + 请求/响应明文附件）。该目录已在 `.gitignore` 中，不会污染 git。

---

## 4. 查看结果（不用装 Allure）

| 想看什么 | 怎么做 |
|---|---|
| 每个用例通过/失败 | pytest 终端输出直接看，绿=通过，红=失败，失败会打印断言详情 |
| 每个请求/响应详情 | 打开 `reports/allure-results/` 下的 `*-attachment.txt`，就是每个请求/响应的明文附件 |
| **漂亮的 HTML 报告（推荐，零安装）** | 推送到 GitHub → 仓库 **Actions** 页面 → 最新一次运行 → 底部 **Artifacts** → 下载 `allure-report` → 解压后双击打开 `index.html` |

> 第 4 节第三行的 HTML 报告由 GitHub Actions 自动生成并上传为产物，
> 本地完全不需要安装 Allure 就能看。

（可选，将来想本地直接生成 HTML 报告时再看）
如果之后你改变主意愿意装 Allure CLI，两条命令即可：

```powershell
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report
```

---

## 5. 常见问题（FAQ）

**Q0：激活虚拟环境时报「无法加载 Activate.ps1，因为在此系统上禁止运行脚本」？**

这是 Windows PowerShell 默认执行策略（Restricted）禁止运行 `.ps1` 脚本所致，
不是命令写错。任选一种解决：

```powershell
# 方案 A（推荐，只对当前终端窗口生效）
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1

# 方案 B（永久放行，仅当前用户，无需管理员权限）
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# 方案 C（不激活，直接用虚拟环境里的 Python，零报错）
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest
```

> 在 VSCode 里用 `Python: Select Interpreter` 选中 `.venv` 后，直接点测试面板
> 运行即可，不需要手动激活。

**Q1：提示 `python` 不是内部或外部命令？**
用 `py -m venv .venv` 代替 `python -m venv .venv`；或者重装 Python 时勾选
"Add Python to PATH"。

**Q2：测试跑完覆盖率 < 80%？**
覆盖率门禁只在带 `--cov-fail-under=80` 参数时生效。`pytest -m smoke` 只跑
6 个核心用例，覆盖率低于 80% 是**预期现象**，不代表出错；全量 `pytest`
时才是 94%+。

**Q3：提示端口被占用？**
不会。本地 Demo API 默认自动选择空闲端口，无需手动指定。

**Q4：想测我自己部署的服务？**
不改代码，运行前设置环境变量即可：

```powershell
$env:API_BASE_URL = "https://your-api.example.com"
pytest
```

**Q5：`reports/` 目录里一堆 JSON 文件是什么？**
是 Allure 原始结果（测试步骤 + 请求/响应附件），由 `pytest.ini` 的
`--alluredir=reports/allure-results` 自动生成，已 gitignore，可随时删除。

---

## 6. 常用命令速查

| 目的 | 命令 |
|---|---|
| 全量测试 | `pytest` |
| 冒烟测试 | `pytest -m smoke` |
| 带覆盖率门禁（同 CI） | `pytest --cov=app --cov=core --cov-report=term-missing --cov-fail-under=80` |
| 代码风格检查 | `flake8 app core tests --max-line-length=100` |
| 静态检查（可选） | `pylint app core tests --disable=C0114,C0115,C0116` |
| 单独启动 Demo API 调试 | `python app/server.py`（浏览器打开 http://127.0.0.1:8000/api/health） |
| 删除本地测试产物 | `Remove-Item -Recurse -Force reports, .pytest_cache, .coverage` |
