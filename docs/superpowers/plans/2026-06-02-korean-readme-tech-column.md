# Korean README Tech Column Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the GitHub landing-page README with an accessible Korean technical column and update English operational documents to reflect the verified 5GB Fly volume and the deliberate manual production-promotion boundary.

**Architecture:** This is a documentation-only change. Keep historical measurements labeled with the 4GB budget under which they were collected, but update current-state language and commands to the verified 5GB volume. Use checked-in benchmark evidence and screenshots; do not invent claims or change application behavior.

**Tech Stack:** Markdown, pytest documentation-contract tests, existing checked-in benchmark reports

---

### Task 1: Add Documentation Contract Tests

**Files:**
- Modify: `tests/test_documentation.py`

- [ ] **Step 1: Write failing README and current-state tests**

Add assertions that require the Korean README to explain the project and its
technical decisions in context:

```python
def test_readme_is_an_accessible_korean_tech_column() -> None:
    readme = Path("README.md").read_text(encoding="utf-8")

    assert "300만 편" in readme
    assert "OAI-PMH" in readme
    assert "PCA" in readme
    assert "int8 quantization" in readme
    assert "mmap" in readme
    assert "IVF" in readme
    assert "Autoencoder" in readme
    assert "delta segment" in readme
    assert "tombstone" in readme
    assert "compaction" in readme
    assert "Open on arXiv" in readme


def test_docs_record_current_5gb_volume_and_manual_promotion_boundary() -> None:
    runbook = FLY_RUNBOOK.read_text(encoding="utf-8")
    current_state = CURRENT_STATE.read_text(encoding="utf-8")
    case_study = PORTFOLIO_CASE_STUDY.read_text(encoding="utf-8")

    assert "--max-volume-gb 5" in runbook
    assert "extended in place from 4GB to 5GB" in runbook
    assert "cannot be shrunk" in runbook
    assert "base index plus delta segments, tombstones, and periodic compaction" in runbook
    assert "Volume: `paper_recommender_data`, 5GB" in current_state
    assert "manual reviewed artifact replacement" in current_state
    assert "One 5GB Fly volume" in case_study
```

Update the existing direct-link README test so it checks the Korean narrative
while preserving the `Open on arXiv` behavior contract:

```python
def test_readme_documents_direct_arxiv_links() -> None:
    readme = Path("README.md").read_text(encoding="utf-8")

    assert "추천 결과 링크" in readme
    assert "Open on arXiv" in readme
    assert "abstract preview" in readme
```

- [ ] **Step 2: Run tests to verify they fail**

Run:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\test_documentation.py -v
```

Expected: FAIL because the README is still an English command-oriented page
and current operational docs still describe the 4GB reviewed limit.

### Task 2: Rewrite The GitHub README

**Files:**
- Modify: `README.md`

- [ ] **Step 1: Replace the README with the Korean technical column**

Write a Korean landing page with these sections:

```markdown
# Paper Recommender
## 300만 편의 논문을 월 1달러 안팎의 저장소로 검색하기
## 한눈에 보는 결과
## 사용자가 논문 URL을 입력하면 무슨 일이 일어나는가
## PDF 대신 메타데이터를 임베딩한 이유
## OAI-PMH와 datestamp: 전체 재수집을 피하는 방법
## 저장 공간 실험: PCA를 거쳐 int8 quantization으로
## 검색 속도 실험: mmap과 IVF
## 저비용 Fly.io 배포
## 로컬 Daily Update
## 측정 결과
## 포트폴리오 스크린샷
## 한계와 다음 개선안
## 상세 문서
```

Explain terminology at first use in plain Korean:

- embedding: text converted into coordinates so similarity is measurable;
- OAI-PMH datestamp: the archive-side change timestamp used as the incremental
  cursor;
- PCA: dimension reduction that compresses vectors by keeping major axes;
- int8 quantization: storing vector values as 8-bit integers instead of
  32-bit floats;
- mmap: allowing the OS to map files into memory on demand;
- IVF: scoring nearby vector clusters instead of scanning all vectors;
- delta segment, tombstone, compaction: the future production-update path.

Use measured evidence from `docs/evaluations/compression-runs.md`:

```text
10k PCA256 recall@10 0.7800
10k full-dimension int8 recall@10 0.9929
1M full-dimension int8 recall@10 0.9913
3,058,361-paper daily artifact recall@10 0.9910
```

Include the verified production evidence:

```text
3,058,361 indexed papers
OAI datestamp 2026-05-29
unfiltered 0.787s
cs.CL + cs.LG filtered 2.322s
one shared-cpu-1x Machine with 1GB RAM
one 5GB Fly volume
```

State limitations directly:

- Autoencoder compression was considered but not implemented because its model
  training, evaluation, and maintenance cost were not justified here.
- Local OAI ingestion and embedding are incremental, but Fly promotion still
  uses manual reviewed artifact replacement.
- A production-scale extension would use a base index, delta segments,
  tombstones, and periodic compaction.

- [ ] **Step 2: Run README contract tests**

Run:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\test_documentation.py::test_readme_is_an_accessible_korean_tech_column tests\test_documentation.py::test_readme_documents_direct_arxiv_links -v
```

Expected: PASS.

### Task 3: Update English Operational Documentation

**Files:**
- Modify: `docs/deployment/fly-low-cost.md`
- Modify: `docs/operations/current-state.md`
- Modify: `docs/portfolio/case-study.md`
- Modify: `docs/superpowers/specs/2026-05-18-paper-recommender-design.md`

- [ ] **Step 1: Update current Fly runbook statements**

In `docs/deployment/fly-low-cost.md`:

- change current daily-update command examples to `--max-volume-gb 5`;
- state that `paper_recommender_data` was extended in place from 4GB to 5GB on
  2026-06-02 and cannot be shrunk;
- preserve historical paragraphs describing earlier 4GB measurements;
- add a future-improvement paragraph explaining base index plus delta segments,
  tombstones, and periodic compaction;
- keep production promotion manual and reviewed.

- [ ] **Step 2: Update current operational state**

In `docs/operations/current-state.md`:

- update `Last updated` to `2026-06-02`;
- update the current volume to 5GB;
- preserve the historical `177MiB free on the mounted 4GB volume` evidence;
- add the verified in-place expansion and the `$0.15/month` list-price
  increase;
- change the local wrapper budget text to 5GB;
- add the deliberate `manual reviewed artifact replacement` limitation and
  the segment-based future path;
- replace stale next-step text that asks for a 4GB headroom review.

- [ ] **Step 3: Update the portfolio case study**

In `docs/portfolio/case-study.md`:

- update the current snapshot and guardrails to one 5GB volume;
- preserve the historical 4GB upload explanation;
- record the in-place extension;
- add the manual-promotion trade-off and future segment path.

- [ ] **Step 4: Update the primary design document**

In `docs/superpowers/specs/2026-05-18-paper-recommender-design.md`:

- update the current deployment budget to 5GB where it describes the present
  state;
- preserve historical 4GB proof measurements;
- add the manual reviewed artifact-replacement boundary and future
  delta-segment direction.

- [ ] **Step 5: Run operational documentation tests**

Run:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\test_documentation.py -v
```

Expected: PASS.

### Task 4: Verify The Documentation Refresh

**Files:**
- Verify: `README.md`
- Verify: `docs/deployment/fly-low-cost.md`
- Verify: `docs/operations/current-state.md`
- Verify: `docs/portfolio/case-study.md`
- Verify: `docs/superpowers/specs/2026-05-18-paper-recommender-design.md`
- Verify: `tests/test_documentation.py`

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

Expected: no whitespace errors.

- [ ] **Step 4: Review the staged diff**

Run:

```powershell
git status --short
git diff --stat
git diff -- README.md docs tests/test_documentation.py
```

Expected: documentation-focused changes only.

- [ ] **Step 5: Commit and push**

Run:

```powershell
git add README.md docs tests/test_documentation.py
git commit -m "Document low-cost recommendation architecture"
git push origin codex/real-oai-index-proof
```
