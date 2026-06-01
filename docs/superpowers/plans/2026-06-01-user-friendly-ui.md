# User-Friendly UI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Deliver an arXiv-compatible English UI with friendly status text,
named category filters, required attribution, and compact direct links to the
official arXiv paper pages.

**Architecture:** Keep recommendation search unchanged. Add a static
category-title mapping, return titles from the existing category endpoint, and
update the vanilla HTML/CSS/JavaScript surface. Do not add abstract previews,
outbound metadata requests, or persistent storage.

**Tech Stack:** Python 3.11+, FastAPI, vanilla HTML/CSS/JavaScript, pytest, Ruff

---

## Scope Revision

An on-demand abstract preview was initially considered. It was removed before
completion because a user who chooses to inspect a paper can use the existing
official arXiv link directly. The smaller direct-link design avoids an
additional external request path and keeps the low-cost runtime simpler.

## File Map

- Create `src/paper_recommender/category_taxonomy.py`: checked-in current and
  legacy category title mapping with fallback helper.
- Modify `src/paper_recommender/app.py`: add category titles to
  `/api/categories`.
- Modify `src/paper_recommender/static/index.html`: add header styling hooks,
  attribution, and limited-resource notice.
- Modify `src/paper_recommender/static/app.js`: show friendly status and named
  categories.
- Modify `src/paper_recommender/static/styles.css`: use the arXiv-compatible
  palette.
- Create `tests/test_category_taxonomy.py`: mapping and fallback tests.
- Modify `tests/test_app.py`: named category response tests.
- Modify `tests/test_static_ui.py`: markup, attribution, status, category
  search, and no-preview tests.
- Modify `README.md`: document direct arXiv result links.
- Modify `docs/portfolio/case-study.md`: record the user-facing link boundary.

### Task 1: Official Category Titles

- [x] Add failing mapping and category API response tests.
- [x] Generate and review a complete static map from
  `https://arxiv.org/category_taxonomy`.
- [x] Add `category_title()` with code fallback.
- [x] Add human-readable names for historical archive aliases still present in
  OAI records.
- [x] Return `title` from `/api/categories`.
- [x] Verify focused tests pass.

### Task 2: User-Friendly Static UI

- [x] Add failing static UI tests.
- [x] Format status as
  `Updated through May 29, 2026 | 3,058,361 papers indexed`.
- [x] Search and display category titles alongside codes.
- [x] Apply an arXiv-compatible burgundy, warm neutral, and link-blue palette.
- [x] Add arXiv acknowledgement, non-endorsement, and limited-resource text.
- [x] Keep compact `Open on arXiv` result links without abstract previews.
- [x] Verify focused tests pass.

### Task 3: Documentation And Verification

- [x] Record the direct-link decision in the design, README, and portfolio case
  study.
- [x] Run the full pytest suite.
- [x] Run Ruff.
- [x] Run `git diff --check`.
- [x] Capture and inspect desktop and mobile screenshots in a normal browser.
- [x] Commit and push the completed change.
