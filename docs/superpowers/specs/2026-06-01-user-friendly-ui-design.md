# User-Friendly UI Design

## Summary

Improve the Paper Recommender UI without changing its low-cost deployment
shape. The page uses a restrained arXiv-compatible visual theme, explains index
freshness in user-facing language, shows clear arXiv attribution and
portfolio-project limitations, labels arXiv category codes with subject names,
and sends users to the official arXiv page when they want to inspect a
recommended paper.

## Goals

- Use an arXiv-compatible burgundy, warm neutral, and link-blue visual palette
  without copying the arXiv logo or presenting Paper Recommender as an official
  arXiv product.
- Replace technical serving details with a friendly index summary.
- Display the required arXiv acknowledgement and non-endorsement wording.
- State that this independent portfolio project has limited resources and index
  updates may occasionally be delayed.
- Display each category code with its human-readable subject name.
- Preserve searchable multi-select category filtering.
- Keep recommendation cards compact and link directly to the official paper
  page.

## Non-Goals

- Do not add a managed cache, database, queue, or background worker.
- Do not store titles or abstracts for the full corpus.
- Do not fetch or persist abstract previews.
- Do not use the arXiv logo.
- Do not change embedding, vector storage, ANN search, or OAI ingestion
  behavior.

## User Interface

### Index Summary

Replace the technical summary:

```text
3,058,361 papers | ivf_int8_mmap | OAI through 2026-05-29
```

with:

```text
Updated through May 29, 2026 · 3,058,361 papers indexed
```

The existing `/api/status` endpoint retains operational fields such as
`index_kind` and `index_bytes`; the page simply stops displaying them.

### Category Names

The always-visible category picker displays each option on two lines so long
official titles remain readable. The first line contains the checkbox, code,
and paper count. The indented second line contains the official category title:

```text
[ ] cs.CL (123,456)
    Computation and Language
[ ] cs.LG (234,567)
    Machine Learning
```

Search matches either the code or the title. Selected chips remain compact and
display the code. Current categories use the official
[arXiv category taxonomy](https://arxiv.org/category_taxonomy). Historical
archive aliases still present in OAI records use checked-in human-readable
legacy names. Unexpected values fall back to their code so the UI remains
usable if the corpus contains a new value.

### Recommendation Cards

Each result keeps its compact metadata, labels the similarity score, and shows
the friendly category title before its code:

```text
2604.06336                         Similarity 0.909
Machine Learning (cs.LG) · 2026-04-07
Open on arXiv
```

The service does not fetch or persist abstract previews. Users open the
official paper page when they want to read the abstract or continue to the PDF.

### Attribution And Resource Notice

Display this footer text:

```text
Thank you to arXiv for use of its open access interoperability.
This independent portfolio project is not affiliated with or endorsed by arXiv.
It is operated with limited resources, so index updates may occasionally be delayed.
```

This follows the acknowledgement and non-endorsement guidance in the official
[arXiv API Terms of Use](https://info.arxiv.org/help/api/tou.html).

## Storage And Serving

No new persistent storage, outbound metadata request path, or background worker
is required. The existing `preview_cache` table is a legacy unused schema
artifact. It can remain empty because removing an empty table from deployed
SQLite databases does not improve the user-facing result.

The root HTML and `/static/*` responses use `Cache-Control: no-cache,
must-revalidate`. The HTML references versioned CSS and JavaScript URLs so a
browser session does not keep stale UI assets after a code-only deployment.

## Testing

Add automated coverage for:

- Friendly index-status formatting without `index_kind`.
- Attribution and limited-resource notice.
- Named category API fields and frontend search by title.
- Compact recommendation cards with direct arXiv links and no preview requests.

Run the full test suite and Ruff. Then verify the page in a browser and capture
desktop and mobile screenshots.
