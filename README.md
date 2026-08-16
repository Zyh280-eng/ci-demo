# CI Demo — Python + requests + pytest + Allure

一个「接口测试框架」演示项目：基于 **requests** 封装 HTTP 客户端，使用 **pytest** 组织用例，
并接入 **Allure** 生成测试报告，配套 GitHub Actions CI 流水线。

内置一个基于 Python 标准库的本地 Demo API（`app/server.py`，复用 `app/calculator.py` 的计算逻辑），
因此测试**无需外部服务 / 网络**即可运行；也可以通过环境变量指向外部被测服务。

## 项目结构

```
.
├── app/                    # 被测服务：业务代码 + 本地 Demo API
│   ├── calculator.py       #   计算器业务逻辑
│   └── server.py           #   标准库实现的 REST API（health / users / calculate）
├── core/                   # 测试框架核心
│   ├── config.py           #   配置（支持环境变量覆盖）
│   └── http_client.py      #   requests 封装：统一入口 + Allure 请求/响应附件
├── data/                   # 测试数据
│   └── users.json          #   用户用例的数据驱动数据源
├── tests/                  # pytest 用例
│   ├── conftest.py         #   夹具：启动/关闭 Demo API、构造 client
│   ├── test_health_api.py  #   健康检查
│   ├── test_users_api.py   #   用户管理（数据驱动）
│   ├── test_calculate_api.py  # 计算接口
│   └── test_calculator.py  #   业务逻辑单元测试
├── reports/                # Allure 产物（已 gitignore）
├── .github/workflows/ci.yml
├── pytest.ini              # pytest 配置（coverage、Allure、markers）
├── requirements.txt
└── setup.py
```

## 快速开始

```bash
pip install -r requirements.txt

# 跑全量测试（自动启动本地 Demo API，输出 Allure 结果）
pytest

# 带覆盖率门禁全量测试（CI 使用的方式，覆盖率 >= 80%）
pytest --cov=app --cov=core --cov-report=term-missing --cov-fail-under=80

# 只跑冒烟用例
pytest -m smoke

# 指定外部被测服务（默认 http://127.0.0.1:8000）
export API_BASE_URL=https://your-api.example.com
```

### 生成 Allure 报告

```bash
# 方式一：本地生成并打开静态报告
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report

# 方式二：直接启动本地服务查看
allure serve reports/allure-results
```

> 需要先安装 Allure 命令行工具（[安装指引](https://allurereport.org/docs/install/)），或使用项目内置 CI 自动生成的报告产物。

## CI 流水线

| Stage | Tool | Gate |
|-------|------|------|
| Lint  | flake8 + pylint | 语法与风格检查 |
| Test  | pytest + pytest-cov | 覆盖率 ≥ 80%，并产出 Allure results |
| Allure Report | allure-report-action | 生成并上传 HTML 报告 |
| Build | build (PyPA) | 打包 wheel + sdist |

```
push/PR → Lint → Test → Allure Report + Build → artifact
```

## 设计要点

- **requests 封装**（`core/http_client.py`）：统一请求入口，自动把请求/响应以附件形式写入 Allure，便于失败定位。
- **数据驱动**（`tests/test_users_api.py`）：用例参数从 `data/users.json` 读取，新增数据即新增用例。
- **配置化**（`core/config.py`）：通过环境变量 `API_BASE_URL` / `API_TIMEOUT` 切换被测环境。
- **自包含**：本地 Demo API 基于标准库，无第三方服务依赖，CI 与本地行为一致。
