from pathlib import Path


DESIGN_DOC = Path("docs/superpowers/specs/2026-05-18-paper-recommender-design.md")
REAL_OAI_PLAN = Path("docs/superpowers/plans/2026-05-19-real-oai-index-proof.md")
FLY_RUNBOOK = Path("docs/deployment/fly-low-cost.md")
CURRENT_STATE = Path("docs/operations/current-state.md")
PORTFOLIO_CASE_STUDY = Path("docs/portfolio/case-study.md")
USER_FRIENDLY_UI_DESIGN = Path("docs/superpowers/specs/2026-06-01-user-friendly-ui-design.md")


def test_design_doc_reflects_current_mvp_decisions() -> None:
    design = DESIGN_DOC.read_text(encoding="utf-8")

    assert "The UI does not expose a Top K control" in design
    assert "always requests 10 recommendations" in design
    assert "multi-select category filter" in design
    assert "OR semantics" in design
    assert "Fly.io low-cost deployment" in design
    assert "FAISS and USearch are not deployed in the current MVP" in design
    assert "ivf_int8_mmap" in design
    assert "NumPy full-scan" in design
    assert "score only that filtered vector subset" in design
    assert "USearch has a local" in design
    assert "USearch i8 is smaller but currently loses too much recall" in design
    assert "scripts/run_daily_update.py" in design
    assert "daily wrapper should not call Fly commands automatically" in design
    assert "do not rewrite the large exact vector index" in design
    assert "sync command should use `--serving-index-kind int8_mmap`" in design
    assert "Use `--target-vector-count` during catch-up backfills" in design
    assert "paper_categories" in design
    assert "4GB volume" in design
    assert "3,058,361 indexed papers" in design
    assert "idx_papers_status_count" in design
    assert "clustered int8 mmap" in design
    assert "0.572s" in design
    assert "1.880s" in design
    assert "links directly to the corresponding arXiv page" in design


def test_real_oai_plan_tracks_current_followup_tasks() -> None:
    plan = REAL_OAI_PLAN.read_text(encoding="utf-8")

    assert "Task 6: Container And Fly Deployment" in plan
    assert "Task 7: Current Serving Performance Baseline" in plan
    assert "Task 8: ANN Serving Index Evaluation" in plan
    assert "Task 9: Incremental int8_mmap Serving Sync" in plan
    assert "Task 10: Controlled Full-Corpus Catch-Up" in plan
    assert "- [x] Build a benchmark harness over the existing 1M proof artifacts." in plan
    assert "--serving-index-kind int8_mmap" in plan
    assert "--target-vector-count" in plan
    assert "Small catch-up result" in plan
    assert "3M catch-up result" in plan
    assert "3M local API smoke" in plan
    assert "Task 11: 3M Fly Deployment Baseline" in plan
    assert "Task 12: IVF int8_mmap Serving Index" in plan
    assert "3M Fly smoke" in plan
    assert "Production clustered IVF result" in plan
    assert "Task 13: Filtered IVF Candidate Lookup" in plan
    assert "Task 14: Daily Local Update Orchestration" in plan
    assert "Task 15: Full Local Daily Catch-Up" in plan
    assert "scripts/run_daily_update.py" in plan
    assert "production mutations remain manual and reviewed" in plan
    assert "Daily smoke result" in plan
    assert "`--max-records 50` processed 50 unchanged records" in plan
    assert "processed 61,303 OAI records" in plan
    assert "3,058,361 indexed papers" in plan
    assert "daily-full-20260529" in plan
    assert "3702979208" in plan
    assert "3775515858" in plan
    assert "Task 16: One-Time Current Production Proof" in plan
    assert "Task 17: 5GB Volume Headroom Extension" in plan
    assert "2,554,821,139-byte archive" in plan
    assert "0.787s" in plan
    assert "2.322s" in plan
    assert "0.572s" in plan
    assert "1.880s" in plan
    assert "1,000,050" in plan
    assert "3,000,000" in plan
    assert "2469075200" in plan
    assert "scripts/evaluate_ann.py" in plan
    assert "recall@10 `0.9980`" in plan


def test_fly_runbook_documents_current_operational_lessons() -> None:
    runbook = FLY_RUNBOOK.read_text(encoding="utf-8")

    assert "--local-only" in runbook
    assert "Do not use a remote builder" in runbook
    assert "--target-indexed-papers 3000000" in runbook
    assert "--max-volume-gb 5" in runbook
    assert "USearch and other ANN indexes are local evaluation candidates only" in runbook
    assert "Daily Local Sync" in runbook
    assert "scripts\\run_daily_update.py" in runbook
    assert "--target-vector-count" in runbook
    assert "does not" in runbook
    assert "`fly sftp`, `fly deploy`" in runbook
    assert "first small catch-up smoke run used target 1,000,050" in runbook
    assert "local 3M catch-up later reached 3,000,000 indexed papers" in runbook
    assert "2,469,075,200 total artifact bytes" in runbook
    assert "first unrestricted local daily update" in runbook
    assert "3,058,361" in runbook
    assert "3,775,515,858 total artifact bytes" in runbook
    assert "Run daily OAI updates on a local build machine" in runbook
    assert "Machine may auto-stop during long SFTP uploads" in runbook
    assert "chunked archive transfer" in runbook
    assert "--timeout-seconds 180" in runbook
    assert "idx_papers_status_count" in runbook
    assert "ivf_int8_mmap" in runbook
    assert "build_ivf_int8_index.py" in runbook
    assert "clustered_codes.npy" in runbook
    assert "3,702,979,208 total artifact bytes" in runbook
    assert "0.572s" in runbook
    assert "1.880s" in runbook
    assert "first recommendation requests can load the index" in runbook
    assert "delete each consumed chunk immediately" in runbook
    assert "2,554,821,139-byte archive" in runbook
    assert "0.787s" in runbook
    assert "2.322s" in runbook


def test_current_state_doc_records_faiss_and_latency_status() -> None:
    current_state = CURRENT_STATE.read_text(encoding="utf-8")

    assert "FAISS and USearch are not currently deployed" in current_state
    assert "Local serving benchmark harness" in current_state
    assert "Local USearch f16 ANN evaluation" in current_state
    assert "recall@10 0.9980" in current_state
    assert "USearch i8 is smaller" in current_state
    assert "Daily OAI update orchestration now has a local wrapper" in current_state
    assert "scripts/run_daily_update.py" in current_state
    assert "intentionally stops" in current_state
    assert "Fly upload or deploy step" in current_state
    assert "--serving-index-kind int8_mmap" in current_state
    assert "accepts `--target-vector-count`" in current_state
    assert "Local controlled catch-up smoke run" in current_state
    assert "1,000,050" in current_state
    assert "projected_total_artifact_bytes=2421512213" in current_state
    assert "Local full catch-up run" in current_state
    assert "3,000,000" in current_state
    assert "total_artifact_bytes=2469075200" in current_state
    assert "Local serving benchmark after the 3M catch-up" in current_state
    assert "Local 3M API smoke test" in current_state
    assert "`last_oai_datestamp=2026-04-23`" in current_state
    assert "int8_mmap" in current_state
    assert "prefilter candidate `vector_id`s" in current_state
    assert "3M Budget Path" in current_state
    assert "Production 3M deployment" in current_state
    assert "idx_papers_status_count" in current_state
    assert "Local 3M IVF int8 evaluation" in current_state
    assert "recall@10 0.9920" in current_state
    assert "ivf_int8_mmap" in current_state
    assert "Production clustered IVF deployment" in current_state
    assert "clustered_codes.npy" in current_state
    assert "total_artifact_bytes=3702979208" in current_state
    assert "0.572s" in current_state
    assert "8.405s" in current_state
    assert "1.880s" in current_state
    assert "filtered IVF candidate lookup fix" in current_state
    assert "Local daily wrapper no-op check" in current_state
    assert "Local daily OAI smoke run" in current_state
    assert "processed 50 unchanged OAI records" in current_state
    assert "do" in current_state
    assert "not rewrite large vector artifacts" in current_state
    assert "Current local artifact after daily update" in current_state
    assert "Local full daily update" in current_state
    assert "processed 61,303 OAI records" in current_state
    assert "3,058,361 indexed papers" in current_state
    assert "daily-full-20260529" in current_state
    assert "0.9910" in current_state
    assert "Local API smoke after the full daily update" in current_state
    assert "Production now matches this reviewed local artifact" in current_state
    assert "Production daily-catch-up smoke" in current_state
    assert "2,554,821,139-byte archive" in current_state
    assert "0.787s" in current_state
    assert "2.322s" in current_state
    assert "Cold start" in current_state
    assert "Warm recommendation" in current_state


def test_portfolio_case_study_records_verified_production_proof() -> None:
    case_study = PORTFOLIO_CASE_STUDY.read_text(encoding="utf-8")
    normalized_case_study = " ".join(case_study.split())

    assert "3,058,361" in case_study
    assert "2026-05-29" in case_study
    assert "ivf_int8_mmap" in case_study
    assert "2,554,821,139" in case_study
    assert "0.787s" in case_study
    assert "2.322s" in case_study
    assert "screenshots/01-home-desktop.png" in case_study
    assert "screenshots/02-filtered-results-desktop.png" in case_study
    assert "screenshots/03-status-json.png" in case_study
    assert "screenshots/04-filtered-results-mobile.png" in case_study
    assert "fly machine stop 2872010f093248 --app paper-recommender-72yh" in case_study
    assert "Destroy the app only after explicit approval" in case_study
    assert "Open on arXiv" in case_study
    assert "does not fetch" in case_study
    assert "or persist abstract previews" in case_study
    assert "Verified UI Refresh" in case_study
    assert "updated the existing Machine `2872010f093248` to version 11" in normalized_case_study
    assert "returned 176 named categories" in case_study
    assert "stopped again after verification" in case_study
    assert "Verified Readability Polish" in case_study
    assert "updated the existing Machine `2872010f093248` to version 14" in normalized_case_study
    assert "`?v=20260602-readability2`" in case_study
    assert "two-line category options" in case_study
    assert "`Similarity` labels" in case_study


def test_current_state_doc_records_verified_ui_refresh() -> None:
    current_state = CURRENT_STATE.read_text(encoding="utf-8")
    normalized_current_state = " ".join(current_state.split())

    assert "Production direct-link UI refresh" in current_state
    assert "updated the existing Machine `2872010f093248` from version 10 to 11" in current_state
    assert "returned 176 named categories" in current_state
    assert "Machine was stopped again after verification" in current_state
    assert "Production static UI cache fix" in current_state
    assert "updated the existing Machine `2872010f093248` from version 11 to 12" in current_state
    assert "`Cache-Control: no-cache, must-revalidate`" in normalized_current_state
    assert "`?v=20260601-cache1`" in current_state
    assert "Production readability polish" in current_state
    assert "updated the existing Machine `2872010f093248` from version 12 to 14" in normalized_current_state
    assert "`?v=20260602-readability2`" in current_state
    assert "two-line category options" in current_state
    assert "`Similarity` labels" in current_state


def test_user_friendly_ui_design_documents_direct_arxiv_links() -> None:
    design = USER_FRIENDLY_UI_DESIGN.read_text(encoding="utf-8")
    normalized_design = " ".join(design.lower().split())

    assert "Open on arXiv" in design
    assert "[ ] cs.CL (123,456)" in design
    assert "  Computation and Language" in design
    assert "Machine Learning (cs.LG) · 2026-04-07" in design
    assert "Similarity 0.909" in design
    assert "Do not fetch or persist abstract previews" in design
    assert "not affiliated with or endorsed by arXiv" in design
    assert "historical archive aliases still present in oai records" in normalized_design


def test_readme_documents_direct_arxiv_links() -> None:
    readme = Path("README.md").read_text(encoding="utf-8")

    assert "추천 결과 링크" in readme
    assert "Open on arXiv" in readme
    assert "abstract preview" in readme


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


def test_readme_uses_problem_solving_narrative_and_dated_snapshot() -> None:
    readme = Path("README.md").read_text(encoding="utf-8")

    assert readme.startswith("# Paper Recommender: arXiv 메타데이터 기반 논문 추천 시스템")
    assert "[arXiv](https://arxiv.org/)" in readme
    assert readme.index("## 프로젝트 개요") < readme.index("## 추천 시스템 설계")
    assert readme.index("## 추천 시스템 설계") < readme.index("## 메타데이터 수집과 갱신")
    assert readme.index("## 규모 확장에서 발생한 문제") < readme.index("## 저장 공간 최적화")
    assert readme.index("## 폴더 구조") < readme.index("## 한계와 다음 개선안")
    assert readme.index("## 한계와 다음 개선안") < readme.index("## 실행 및 재현")
    assert "2026-05-29 OAI datestamp 기준 3,058,361편" in readme
    assert "언어 모델" in readme
    assert "src/paper_recommender/" in readme
    assert "scripts/" in readme
    assert "docs/" in readme
    assert "tests/" in readme


def test_readme_documents_user_design_role_and_codex_implementation_role() -> None:
    readme = Path("README.md").read_text(encoding="utf-8")
    normalized_readme = " ".join(readme.split())

    assert "대학원" not in readme
    assert "100명" not in readme
    assert "이 프로젝트의 문제 정의와 핵심 기술 방향은 직접 설계했습니다." in normalized_readme
    assert "차원 축소와 양자화를 비교하는 실험 방향을 제시했습니다." in normalized_readme
    assert "[Codex](https://openai.com/index/introducing-the-codex-app/)" in readme
    assert "백엔드 API, 메타데이터 수집·저장 파이프라인, 벡터 검색 경로," in normalized_readme
    assert "프론트엔드 UI, Fly.io 배포·운영 구성을 구현하고 검증했습니다." in normalized_readme
    assert (
        "`BAAI/bge-small-en-v1.5`\n"
        "([Hugging Face](https://huggingface.co/BAAI/bge-small-en-v1.5))"
    ) in readme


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
