# CI Demo

A minimal demo project showing **lint → test → build** pipeline with GitHub Actions.

## Project Structure

```
.
├── app/               # Application code
│   ├── __init__.py
│   └── calculator.py
├── tests/             # Test suite
│   ├── __init__.py
│   └── test_calculator.py
├── .github/workflows/ # CI pipeline definitions
│   └── ci.yml
├── setup.py           # Package build config
├── requirements.txt   # Dev dependencies
└── README.md
```

## CI Pipeline

| Stage | Tool | Gate |
|-------|------|------|
| Lint  | flake8 + pylint | Syntax & style check |
| Test  | pytest + pytest-cov | Coverage ≥ 80% |
| Build | build (PyPA) | Package as wheel + sdist |

## Quick Start

```bash
pip install -r requirements.txt
pytest tests/ -v --cov=app
```

## Pipeline Flow

```
push/PR → Lint → (pass) → Test → (pass) → Build → artifact
                     ↑ fail → ❌
