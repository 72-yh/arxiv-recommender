from pathlib import Path
import re

from fastapi.testclient import TestClient

from paper_recommender.app import create_app


STATIC_DIR = Path("src/paper_recommender/static")


def test_static_ui_uses_required_english_labels() -> None:
    html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")

    for label in [
        "arXiv URL",
        "Category",
        "Date range",
        "Find similar papers",
        "Similar papers",
        "Open on arXiv",
        "Index status unavailable",
        "No results",
    ]:
        assert label in html

    assert "Top K" not in html
    assert 'name="top_k"' not in html
    assert 'name="category"' not in html
    assert 'id="category-search"' in html
    assert 'id="category-options"' in html
    assert 'id="selected-categories"' in html


def test_static_ui_posts_to_recommend_endpoint() -> None:
    javascript = (STATIC_DIR / "app.js").read_text(encoding="utf-8")

    assert 'fetch("/api/recommend"' in javascript
    assert "top_k: 10" in javascript
    assert "categories: Array.from(selectedCategories)" in javascript
    assert 'formData.get("top_k")' not in javascript
    assert 'formData.get("category")' not in javascript


def test_static_ui_prevents_duplicate_recommendation_submits() -> None:
    javascript = (STATIC_DIR / "app.js").read_text(encoding="utf-8")

    assert "const submitButton = form.querySelector" in javascript
    assert "submitButton.disabled = true" in javascript
    assert "submitButton.disabled = false" in javascript


def test_static_ui_fetches_index_status() -> None:
    javascript = (STATIC_DIR / "app.js").read_text(encoding="utf-8")

    assert 'fetch("/api/status")' in javascript
    assert "formatIndexStatus" in javascript
    assert "Updated through" in javascript
    assert "papers indexed" in javascript
    assert " · " in javascript
    assert "OAI through" not in javascript
    assert "status.index_kind" not in javascript


def test_static_ui_fetches_and_renders_category_options() -> None:
    javascript = (STATIC_DIR / "app.js").read_text(encoding="utf-8")

    assert 'fetch("/api/categories")' in javascript
    assert "loadCategories" in javascript
    assert "renderCategoryOptions" in javascript
    assert "selectedCategories" in javascript
    assert "category.title" in javascript
    assert "category.title.toLowerCase().includes(query)" in javascript


def test_static_ui_renders_readable_two_line_category_options() -> None:
    javascript = (STATIC_DIR / "app.js").read_text(encoding="utf-8")
    stylesheet = (STATIC_DIR / "styles.css").read_text(encoding="utf-8")

    assert 'text.className = "category-option-text"' in javascript
    assert 'code.className = "category-option-code"' in javascript
    assert "code.textContent = formatCategoryCode(category)" in javascript
    assert 'title.className = "category-option-title"' in javascript
    assert "title.textContent = category.title" in javascript
    assert ".category-option-text" in stylesheet
    assert ".category-option-title" in stylesheet
    assert "grid-auto-rows: max-content" in stylesheet


def test_static_ui_renders_named_result_metadata_and_similarity_label() -> None:
    javascript = (STATIC_DIR / "app.js").read_text(encoding="utf-8")

    assert "categoryTitles" in javascript
    assert "categoryTitles.set(category.category, category.title)" in javascript
    assert "`Similarity ${score.toFixed(3)}`" in javascript
    assert "formatResultCategory(result.primary_category)" in javascript


def test_static_ui_uses_arxiv_compatible_theme() -> None:
    stylesheet = (STATIC_DIR / "styles.css").read_text(encoding="utf-8")

    assert "--arxiv-burgundy: #b31b1b" in stylesheet
    assert "--warm-wash: #f7f3f0" in stylesheet
    assert "--link-blue: #005e9d" in stylesheet


def test_static_ui_versions_static_assets() -> None:
    html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")

    assert 'href="/static/styles.css?v=20260602-readability2"' in html
    assert 'src="/static/app.js?v=20260602-readability2"' in html


def test_static_ui_uses_arxiv_links_without_preview_requests() -> None:
    html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")
    javascript = (STATIC_DIR / "app.js").read_text(encoding="utf-8")

    assert "Open on arXiv" in html
    assert "Show abstract" not in html
    assert "/api/previews" not in javascript
    assert "loadPreview" not in javascript


def test_static_ui_displays_arxiv_attribution_and_resource_notice() -> None:
    html = (STATIC_DIR / "index.html").read_text(encoding="utf-8")

    assert "Thank you to arXiv for use of its open access interoperability." in html
    assert "This independent portfolio project is not affiliated with or endorsed by arXiv." in html
    assert "It is operated with limited resources" in html


def test_static_ui_normalizes_non_success_error_details() -> None:
    javascript = (STATIC_DIR / "app.js").read_text(encoding="utf-8")

    assert re.search(
        r"async function parseJsonOrNull\(response\)\s*{.*?catch\s*{\s*return null;\s*}",
        javascript,
        re.DOTALL,
    )
    assert re.search(
        r"function normalizeErrorDetail\(detail\)\s*{"
        r".*?typeof detail === \"string\""
        r".*?return detail;"
        r".*?Array\.isArray\(detail\)"
        r".*?const itemWithMessage = detail\.find"
        r".*?typeof item\.msg === \"string\""
        r".*?return itemWithMessage\.msg;"
        r".*?return \"Invalid request\";",
        javascript,
        re.DOTALL,
    )


def test_static_ui_uses_request_failure_status_for_non_success_responses() -> None:
    javascript = (STATIC_DIR / "app.js").read_text(encoding="utf-8")
    non_ok_branch = re.search(
        r"if \(!response\.ok\)\s*{(?P<body>.*?)\n\s*}",
        javascript,
        re.DOTALL,
    )

    assert non_ok_branch is not None
    assert "errorStatusText(body)" in non_ok_branch.group("body")
    assert "No results" not in non_ok_branch.group("body")
    assert 'setStatus("Request failed")' in javascript


def test_root_serves_static_ui_without_shadowing_api_routes(tmp_path) -> None:
    client = TestClient(
        create_app(
            db_path=tmp_path / "papers.db",
            index_path=tmp_path / "vectors.npz",
        )
    )

    root_response = client.get("/")
    static_response = client.get("/static/app.js")
    health_response = client.get("/health")

    assert root_response.status_code == 200
    assert "text/html" in root_response.headers["content-type"]
    assert "Paper Recommender" in root_response.text
    assert root_response.headers["cache-control"] == "no-cache, must-revalidate"
    assert static_response.status_code == 200
    assert static_response.headers["cache-control"] == "no-cache, must-revalidate"
    assert health_response.status_code == 200
    assert health_response.json() == {"status": "ok"}
    assert "cache-control" not in health_response.headers
