# README Narrative Restructure Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reorganize the Korean README into a clear problem-solving narrative while preserving technical evidence and reproducibility commands.

**Architecture:** Keep the README as the public portfolio entry point and keep detailed operational procedures in the linked English runbook. Update documentation contract tests before rewriting the README so the new title, top attribution, narrative order, dated production snapshot, repository tree, and preserved commands are enforced.

**Tech Stack:** Markdown, pytest documentation contract tests, Git

---

### Task 1: Add README Narrative Contract Tests

**Files:**
- Modify: `tests/test_documentation.py`
- Modify: `tests/test_deployment_packaging.py`

- [ ] **Step 1: Replace the old README contract with the new narrative contract**

Add assertions for:

```python
assert readme.startswith("# Paper Recommender: arXiv 메타데이터 기반 논문 추천 시스템")
assert "[arXiv](https://arxiv.org/)" in readme
assert readme.index("## 프로젝트 개요") < readme.index("## 추천 시스템 설계")
assert readme.index("## 추천 시스템 설계") < readme.index("## 메타데이터 수집과 갱신")
assert readme.index("## 규모 확장에서 발생한 문제") < readme.index("## 저장 공간 최적화")
assert readme.index("## 폴더 구조") < readme.index("## 한계와 다음 개선안")
assert readme.index("## 한계와 다음 개선안") < readme.index("## 실행 및 재현")
assert "2026-05-29 OAI datestamp 기준 3,058,361편" in readme
assert "src/paper_recommender/" in readme
assert "scripts/" in readme
assert "docs/" in readme
assert "tests/" in readme
```

Keep the existing command assertions in
`tests/test_deployment_packaging.py::test_readme_documents_container_deployment`.
Update section-label assertions only where the README heading changes.

- [ ] **Step 2: Run the focused tests to verify they fail**

Run:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\test_documentation.py tests\test_deployment_packaging.py -v
```

Expected: FAIL because the README still uses the old title and section order.

### Task 2: Rewrite README Narrative

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Replace the title and move attribution to the top**

Use:

```markdown
# Paper Recommender: arXiv 메타데이터 기반 논문 추천 시스템

> 이 프로젝트는 [arXiv](https://arxiv.org/)와 제휴하거나 arXiv의 보증을 받은
> 서비스가 아닙니다. arXiv가 제공하는 공개 상호운용성 인터페이스를 사용합니다.
```

Remove the duplicate bottom attribution section.

- [ ] **Step 2: Reorder the explanatory sections**

Use this order:

```text
프로젝트 개요
추천 시스템 설계
메타데이터 수집과 갱신
임베딩 모델 선택
규모 확장에서 발생한 문제
저장 공간 최적화
검색 속도 최적화
배포 구조와 검증 결과
폴더 구조
한계와 다음 개선안
실행 및 재현
```

In `프로젝트 개요`, start from related-paper discovery and introduce cost
reduction only as a secondary constraint at the end. Do not mention an
estimated daily-user count. Add separate paragraphs for:

```markdown
이 프로젝트의 문제 정의와 핵심 기술 방향은 직접 설계했습니다. 언어 모델로
논문 메타데이터를 벡터화해 유사 논문을 추천하는 아이디어를 세우고, 제한된
비용 안에서 운영하기 위해 차원 축소와 양자화를 비교하는 실험 방향을
제시했습니다.

구현 과정에서는 개발 에이전트인
[Codex](https://openai.com/index/introducing-the-codex-app/)를 활용했습니다.
Codex와 협업해 백엔드 API, 메타데이터 수집·저장 파이프라인, 벡터 검색 경로,
프론트엔드 UI, Fly.io 배포·운영 구성을 구현하고 검증했습니다.
```

In `추천 시스템 설계`, state explicitly that a language model turns
`title + abstract + categories` into vectors.

In `임베딩 모델 선택`, add:

```markdown
`BAAI/bge-small-en-v1.5`
([Hugging Face](https://huggingface.co/BAAI/bge-small-en-v1.5))
```

In `배포 구조와 검증 결과`, label corpus coverage as:

```text
2026-05-29 OAI datestamp 기준 3,058,361편
```

- [ ] **Step 3: Add a concise repository tree**

Add:

```text
src/paper_recommender/   # API, recommendation logic, storage, vector search
scripts/                 # indexing, compression, evaluation, deployment checks
docs/                    # operational notes, evaluation records, screenshots
tests/                   # regression and documentation contract tests
Dockerfile               # API container image
docker-compose.yml       # local container verification
fly.toml                 # low-cost Fly.io deployment configuration
```

Mention representative source and script files in short Korean prose below the
tree.

- [ ] **Step 4: Move command blocks into the final section**

Under `## 실행 및 재현`, preserve:

```text
scripts\run_daily_update.py
docker compose up --build
scripts\verify_container_deployment.py
scripts\preflight_artifacts.py
scripts\convert_int8_mmap.py
scripts\build_ivf_int8_index.py
scripts\evaluate_ivf_int8_index.py
scripts\smoke_deployment.py
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe -m ruff check .
```

- [ ] **Step 5: Run focused tests to verify the README passes**

Run:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\test_documentation.py tests\test_deployment_packaging.py -v
```

Expected: PASS.

### Task 3: Verify And Commit

**Files:**
- Modify: `README.md`
- Modify: `tests/test_documentation.py`
- Modify: `tests/test_deployment_packaging.py`

- [ ] **Step 1: Run the full test suite**

Run:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Expected: PASS.

- [ ] **Step 2: Run Ruff**

Run:

```powershell
.\.venv\Scripts\python.exe -m ruff check .
```

Expected: `All checks passed!`

- [ ] **Step 3: Check whitespace**

Run:

```powershell
git diff --check
```

Expected: no output.

- [ ] **Step 4: Commit and push**

Run:

```powershell
git add README.md tests/test_documentation.py tests/test_deployment_packaging.py
git commit -m "Restructure README narrative"
git push origin main
```
