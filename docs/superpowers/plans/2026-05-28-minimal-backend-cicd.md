# Minimal Backend CI/CD Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a minimal FastAPI task API with SQLite storage, automated tests, Docker deployment, and GitHub Actions CI/CD suitable for CI/CD learning.

**Architecture:** Keep the application intentionally small: a FastAPI app exposes health and task CRUD endpoints, SQLite persists data through SQLAlchemy, and pytest verifies the API behavior. Local development runs inside the user's `conda` environment, while deployment uses Docker Compose on the Tencent Cloud server with GitHub Actions handling CI and SSH-triggered CD.

**Tech Stack:** Python 3.12, FastAPI, SQLAlchemy, pytest, Docker, Docker Compose, GitHub Actions

---

## File Structure

- `requirements.txt`: Python runtime and test dependencies.
- `app/main.py`: FastAPI entrypoint and route registration.
- `app/api/routes.py`: Health and task CRUD endpoints.
- `app/db.py`: SQLAlchemy engine, session factory, and metadata.
- `app/models.py`: Task ORM model.
- `app/schemas.py`: Pydantic request and response schemas.
- `app/crud.py`: Small database helpers to keep routes lean.
- `tests/conftest.py`: Test app and temporary database wiring.
- `tests/test_health.py`: Health endpoint regression test.
- `tests/test_tasks.py`: Task CRUD behavior tests.
- `Dockerfile`: Container image build.
- `docker-compose.yml`: Server runtime definition and persistent volume mapping.
- `.env.example`: Runtime environment template.
- `.github/workflows/ci.yml`: Push/PR test workflow.
- `.github/workflows/deploy.yml`: Main-branch deployment workflow over SSH.
- `README.md`: Local run, test, and deployment setup notes.

### Task 1: Prepare Dependencies and Failing Health Test

**Files:**
- Modify: `requirements.txt`
- Create: `tests/test_health.py`

- [ ] **Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint_returns_ok_status():
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

- [ ] **Step 2: Run test to verify it fails**

Run: `conda run -n ci-cd-learn pytest tests/test_health.py -v`
Expected: FAIL because `app.main` does not exist yet.

- [ ] **Step 3: Write minimal implementation**

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `conda run -n ci-cd-learn pytest tests/test_health.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add requirements.txt app/main.py tests/test_health.py
git commit -m "feat: add health check endpoint"
```

### Task 2: Add Failing Task CRUD Tests and Persistence

**Files:**
- Create: `app/db.py`
- Create: `app/models.py`
- Create: `app/schemas.py`
- Create: `app/crud.py`
- Create: `app/api/routes.py`
- Create: `tests/conftest.py`
- Create: `tests/test_tasks.py`
- Modify: `app/main.py`

- [ ] **Step 1: Write the failing tests**

```python
def test_create_task_returns_persisted_task(client):
    response = client.post("/tasks", json={"title": "Learn CI/CD"})

    assert response.status_code == 201
    assert response.json()["title"] == "Learn CI/CD"
    assert response.json()["completed"] is False


def test_list_tasks_returns_created_items(client):
    client.post("/tasks", json={"title": "First"})
    client.post("/tasks", json={"title": "Second"})

    response = client.get("/tasks")

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["First", "Second"]


def test_update_task_completion_changes_status(client):
    created = client.post("/tasks", json={"title": "Ship API"}).json()

    response = client.put(f"/tasks/{created['id']}", json={"completed": True})

    assert response.status_code == 200
    assert response.json()["completed"] is True


def test_delete_task_removes_item(client):
    created = client.post("/tasks", json={"title": "Remove me"}).json()

    response = client.delete(f"/tasks/{created['id']}")

    assert response.status_code == 204
    assert client.get("/tasks").json() == []
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `conda run -n ci-cd-learn pytest tests/test_tasks.py -v`
Expected: FAIL because task routes and database code do not exist yet.

- [ ] **Step 3: Write minimal implementation**

```python
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    completed = Column(Boolean, nullable=False, default=False)
```

```python
@router.post("/tasks", response_model=TaskRead, status_code=201)
def create_task(payload: TaskCreate, session: Session = Depends(get_session)) -> Task:
    return crud.create_task(session, payload.title)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `conda run -n ci-cd-learn pytest tests/test_tasks.py -v`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add app tests
git commit -m "feat: add task crud api"
```

### Task 3: Add Containerization and Runtime Configuration

**Files:**
- Create: `Dockerfile`
- Create: `docker-compose.yml`
- Create: `.env.example`
- Modify: `app/db.py`
- Modify: `README.md`

- [ ] **Step 1: Write the failing runtime check**

```bash
docker compose config
```

Expected: FAIL until the compose file and env template exist.

- [ ] **Step 2: Run check to verify it fails**

Run: `docker compose config`
Expected: non-zero exit because `docker-compose.yml` is missing.

- [ ] **Step 3: Write minimal implementation**

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
services:
  api:
    build: .
    ports:
      - "${APP_PORT:-8000}:8000"
    volumes:
      - ./data:/app/data
    env_file:
      - .env
```

- [ ] **Step 4: Run check to verify it passes**

Run: `docker compose config`
Expected: rendered compose configuration with exit code 0

- [ ] **Step 5: Commit**

```bash
git add Dockerfile docker-compose.yml .env.example README.md app/db.py
git commit -m "chore: add container runtime setup"
```

### Task 4: Add GitHub Actions CI and CD Workflows

**Files:**
- Create: `.github/workflows/ci.yml`
- Create: `.github/workflows/deploy.yml`
- Modify: `README.md`

- [ ] **Step 1: Write the failing workflow check**

```bash
rg "name:" .github/workflows
```

Expected: no results until the workflow files exist.

- [ ] **Step 2: Run check to verify it fails**

Run: `rg "name:" .github/workflows`
Expected: non-zero exit because workflow files are missing.

- [ ] **Step 3: Write minimal implementation**

```yaml
name: CI
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt
      - run: pytest
```

```yaml
name: Deploy
on:
  push:
    branches: [main]
```

- [ ] **Step 4: Run check to verify it passes**

Run: `rg "name:" .github/workflows`
Expected: workflow names found in both files

- [ ] **Step 5: Commit**

```bash
git add .github/workflows README.md
git commit -m "ci: add test and deploy workflows"
```

### Task 5: Final Verification and Documentation

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Run the full test suite**

Run: `conda run -n ci-cd-learn pytest -v`
Expected: all tests pass

- [ ] **Step 2: Run the compose validation**

Run: `docker compose config`
Expected: exit code 0

- [ ] **Step 3: Review required GitHub secrets and server bootstrap steps**

```text
SSH_HOST
SSH_USER
SSH_PRIVATE_KEY
SSH_PORT
SERVER_APP_DIR
```

- [ ] **Step 4: Update the README with local run, test, and deploy instructions**

```markdown
1. Create `.env` from `.env.example`
2. Run `conda run -n ci-cd-learn uvicorn app.main:app --reload`
3. Run `conda run -n ci-cd-learn pytest -v`
4. Push to GitHub and configure Actions secrets
```

- [ ] **Step 5: Commit**

```bash
git add README.md
git commit -m "docs: add project usage instructions"
```
