# QA Automation Portfolio — Selenium + Pytest + Jenkins

A full-stack test automation project demonstrating UI testing, API testing, and CI/CD pipeline configuration — built to showcase skills relevant to a Client QA Engineer role.

---

## Project Structure

```
pytest_practice/
├── selenium_tests/          # Selenium UI tests (SauceDemo)
│   ├── pages/               # Page Object Model
│   │   ├── base_page.py
│   │   ├── login_page.py
│   │   ├── inventory_page.py
│   │   ├── cart_page.py
│   │   └── checkout_page.py
│   ├── tests/
│   │   ├── test_login.py          # Login validation (7 tests)
│   │   └── test_shopping_flow.py  # End-to-end cart & checkout (12 tests)
│   └── conftest.py
├── api_tests/               # Pytest API tests (TodoMVC REST API)
│   ├── tests/
│   │   └── test_todo_api.py  # CRUD + ordering (14 tests)
│   └── conftest.py
├── scripts/
│   └── generate_summary.py  # Combined test summary report
├── reports/                 # Generated HTML & JUnit XML reports
├── Jenkinsfile              # Declarative Jenkins pipeline
├── pytest.ini
└── requirements.txt
```

---

## Test Coverage

### UI Tests — SauceDemo (`selenium_tests/`)

Tests the complete shopping flow on [saucedemo.com](https://www.saucedemo.com) using the **Page Object Model** pattern.

| Test File | Scenarios |
|-----------|-----------|
| `test_login.py` | Valid login, locked-out user, invalid credentials, empty fields, parametrized multiple users |
| `test_shopping_flow.py` | Add/remove items, sort by price/name, full checkout flow, form validation, continue shopping |

**Key techniques:**
- Page Object Model (POM) for maintainability
- `WebDriverWait` for reliable element interaction
- Parametrized tests with `@pytest.mark.parametrize`
- Session-scoped fixtures for efficient browser setup

### API Tests — TodoMVC REST API (`api_tests/`)

Tests a self-built [FastAPI](todo_api/main.py) TodoMVC-spec backend using `httpx` (via FastAPI `TestClient`), covering full CRUD operations. Building the backend myself ensures the tests are reproducible and not dependent on third-party service availability.

| Test Class | Scenarios |
|-----------|-----------|
| `TestTodoCreate` | 201 response, title/completed defaults, URL assignment, missing title validation |
| `TestTodoRead` | Empty list, list with items, get by URL |
| `TestTodoUpdate` | Mark complete, update title, partial PATCH preserves fields |
| `TestTodoDelete` | Delete single item, delete all |
| `TestTodoOrdering` | Create with order, update order |

**Key techniques:**
- `requests.Session` for reusable HTTP client
- `autouse` fixtures for test isolation (cleanup before/after each test)
- Grouped test classes for logical organization
- Custom markers (`@pytest.mark.api`)

---

## Running Tests Locally

### Prerequisites

- Python 3.11+
- Google Chrome (for Selenium tests)
- `pip install -r requirements.txt`

### Run All Tests

```bash
pytest
```

### Run UI Tests Only (with headless Chrome)

```bash
pytest selenium_tests/tests/ --headless -v
```

### Run API Tests Only

```bash
pytest api_tests/tests/ -m api -v
```

### View HTML Report

After running, open `reports/test_report.html` in your browser.

---

## Jenkins CI Pipeline

The `Jenkinsfile` defines a declarative pipeline with three stages:

```
Setup → API Tests → UI Tests → Combined Report
```

| Stage | Description |
|-------|-------------|
| **Setup** | Creates virtualenv, installs dependencies |
| **API Tests** | Runs API suite, publishes JUnit XML + HTML report |
| **UI Tests** | Runs UI suite in headless Chrome, publishes reports |
| **Combined Report** | Generates pass/fail summary across both suites |

### Pipeline Features
- `publishHTML` plugin for browsable reports in Jenkins
- JUnit XML output for build trend graphs
- `archiveArtifacts` for report persistence
- `timeout` and `buildDiscarder` options for production-grade config
- Non-blocking test failures (`|| true`) so reports always publish

### Setting Up in Jenkins

1. Create a new **Pipeline** job in Jenkins
2. Set **Pipeline script from SCM** → Git → your repo URL
3. Install plugins: **HTML Publisher**, **JUnit**
4. Run the pipeline — reports appear under **Build Artifacts**

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.11 | Primary language |
| pytest 8.x | Test runner & framework |
| Selenium 4.x | Browser automation |
| webdriver-manager | Automatic ChromeDriver management |
| requests | HTTP client for API tests |
| pytest-html | HTML test reports |
| Jenkins | CI/CD pipeline |

---

## Design Decisions

**Why Page Object Model?**
POM separates test logic from UI selectors. When SauceDemo changes a button ID, only the page class needs updating — not every test.

**Why build the API rather than use a public backend?**
Public TodoMVC backends (e.g., Heroku free tier) are unreliable and can disappear. Building a minimal FastAPI server keeps the test suite self-contained, always green, and independent of network conditions — a property that matters in CI pipelines.

**Why FastAPI TestClient instead of `requests`?**
`TestClient` bypasses the network layer entirely (runs ASGI in-process), so tests run in ~50ms total with zero flakiness from network or DNS. Real HTTP tests against a deployed instance are also supported by simply swapping `TestClient` for `requests` and pointing to the server URL.

**Why separate API and UI stages in Jenkins?**
Running them in separate stages allows independent pass/fail status, targeted reruns, and cleaner report separation. API tests are faster and can catch backend regressions before slower UI tests run.
