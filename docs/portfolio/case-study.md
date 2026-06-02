# Paper Recommender: Low-Cost Full-Corpus Recommendation Service

## Summary

Paper Recommender is an English-language web service that accepts an arXiv URL
and returns 10 similar papers. The recommendation input is metadata, not PDF
full text: each active paper keeps one latest embedding derived from
`title + abstract + categories`.

The production proof was deployed once on Fly.io, verified against a real
3,058,361-paper corpus, documented, and then stopped to reduce compute usage.
The app and volume remain recoverable until an explicitly approved destroy
step.

## Verified Production Snapshot

| Item | Verified value |
| --- | --- |
| Verification date | 2026-06-02 |
| Fly app | `paper-recommender-72yh` |
| Region | `sjc` |
| Runtime | One `shared-cpu-1x` Machine, 1GB RAM |
| Storage | One 5GB Fly volume |
| Indexed papers | 3,058,361 |
| OAI cursor | `2026-05-29` |
| Serving index | `ivf_int8_mmap` |
| Vector index bytes | 2,429,131,986 |
| DB plus index bytes | 3,775,515,858 |
| Historical free space after extraction on 4GB volume | About 177MiB |

No managed database, managed vector database, Redis, object store, GPU
runtime, extra Machine, extra region, or dedicated IPv4 is part of this
deployment.

## Recommendation Result Links

Recommendation cards expose an `Open on arXiv` link. The service does not fetch
or persist abstract previews. This keeps the low-cost runtime independent from
additional arXiv metadata requests while still giving users a direct path to
the official paper page, abstract, and PDF.

## Verified UI Refresh

On 2026-06-01, a code-only local Docker deployment updated the existing Machine
`2872010f093248` to version 11 with `fly deploy --ha=false --local-only`. It did
not create an extra Machine, volume, region, managed service, or remote builder.
The production smoke test still returned 3,058,361 indexed papers through OAI
datestamp `2026-05-29`, and `/api/categories` returned 176 named categories,
including historical archive aliases. The screenshots below were refreshed
from the production URL, and the Machine was stopped again after verification.

A follow-up code-only deployment updated the same Machine from version 11 to
12 after a stale-browser report. Root HTML and `/static/*` responses now return
`Cache-Control: no-cache, must-revalidate`, and HTML references versioned CSS
and JavaScript URLs. This keeps later code-only UI deployments visible without
requiring users to force-refresh cached assets.

## Verified Readability Polish

On 2026-06-02, two code-only deployments updated the existing Machine
`2872010f093248` to version 14. Browser screenshot review caught compressed
category rows in the first attempt, and the final CSS keeps each scrollable row
at its content height. The HTML now references `?v=20260602-readability2`.
Category filters use readable two-line category options, while recommendation
cards show friendly category titles and `Similarity` labels. The screenshots
below were refreshed from production, no Fly resource was added, and the
Machine was stopped again after verification.

## Product Screenshots

### Search Form

![Desktop search form](screenshots/01-home-desktop.png)

### Filtered Top-10 Results

The UI supports a searchable multi-select category filter. This proof used
`cs.CL + cs.LG`.

![Desktop filtered recommendations](screenshots/02-filtered-results-desktop.png)

### Production Status

![Production status JSON](screenshots/03-status-json.png)

### Mobile Results

![Mobile filtered recommendations](screenshots/04-filtered-results-mobile.png)

## Architecture

```mermaid
flowchart LR
    A["arXiv OAI-PMH metadata"] --> B["Local incremental sync by oai_datestamp"]
    B --> C["Embed changed title + abstract + categories only"]
    C --> D["One latest vector per active paper"]
    D --> E["Scalar int8 mmap arrays"]
    E --> F["IVF cluster selection"]
    F --> G["Int8 cosine re-ranking"]
    H["SQLite metadata and indexed filters"] --> G
    G --> I["FastAPI recommendation API"]
    I --> J["English web UI"]
```

The expensive pipeline runs locally. The low-cost Fly Machine only serves
reviewed SQLite and mmap files. Daily updates stay manual at the production
boundary: local sync may rebuild artifacts, but it never uploads to Fly
automatically. This is a deliberate portfolio-scale trade-off rather than a
production-scale incremental promotion design.

## Storage And Search Decisions

The service started with exact vector search and then kept int8 quantization
while improving read behavior:

1. `int8_mmap` avoided unpacking one large compressed index at process start.
2. `ivf_int8_mmap` selected nearby clusters before scoring candidates.
3. Clustered mmap arrays stored int8 rows in cluster order, avoiding scattered
   volume reads on the small Fly Machine.
4. A one-time candidate ID lookup reduced repeated work for filtered searches.

FAISS and USearch were evaluated as possible future paths but are not deployed.
The current design avoids adding a managed vector service or a second float32
vector copy.

## Measured Production Behavior

After the 2026-05-29 OAI catch-up was promoted:

| Request | Result count | Time | Self excluded |
| --- | ---: | ---: | --- |
| Unfiltered recommendation for `0704.0004` | 10 | 0.787s | Yes |
| `cs.CL + cs.LG` filtered recommendation for `0704.0004` | 10 | 2.322s | Yes |

The deployment smoke test also verified:

```text
indexed_papers=3058361
index_kind=ivf_int8_mmap
last_oai_datestamp=2026-05-29
query_arxiv_id=0704.0004
```

## Resumable Deployment Procedure

The verified promotion happened while the volume was still 4GB, so the
full-corpus upload used a resumable archive:

1. Pack the SQLite DB and mmap directory locally.
2. Split the archive into 64MB chunks.
3. Upload chunks to a temporary directory on the existing Fly volume.
4. Resume from only the first incomplete chunk after interruption.
5. Compare remote chunk count, byte total, and SHA-256 with the local archive.
6. Extract as a stream while deleting each consumed chunk.
7. Restart the existing Machine and run smoke tests.

For the verified promotion, the archive was `2,554,821,139` bytes across 39
chunks. Remote SHA-256 matched the local archive before extraction:

```text
63e5610b50ca7e960dd6f00789ab42504e9614ecf168f9b94e01f7d881d08aed
```

## Cost Guardrails

- Keep exactly one small Machine and one 5GB volume.
- Keep `min_machines_running = 0` and auto-stop enabled.
- Run initial and incremental embedding work locally.
- Do not create new Fly resources without reviewing cost first.
- Stop the Machine after proof collection.
- Destroy the app only after explicit approval when recoverability is no longer
  needed. A stopped Machine still leaves storage charges for the volume.

## Reproduce The Production Smoke Test

Start the existing Machine, then run:

```powershell
.\.venv\Scripts\python.exe scripts\smoke_deployment.py `
  --base-url https://paper-recommender-72yh.fly.dev `
  --query-url https://arxiv.org/abs/0704.0004 `
  --expected-index-kind ivf_int8_mmap `
  --min-indexed-papers 3058361 `
  --timeout-seconds 180
```

Stop compute after evidence collection:

```powershell
fly machine stop 2872010f093248 --app paper-recommender-72yh
```

## Known Limit

On 2026-06-02, the existing Fly volume was extended in place from 4GB to 5GB.
No Machine or volume was added. Fly volumes cannot be shrunk after extension.
The local OAI sync and embedding path are incremental, but production promotion
still uses manual reviewed artifact replacement.

A production-scale extension would use a base index plus delta segments,
tombstones, and periodic compaction. That would upload changed vectors and
deletion markers during daily promotion and merge them into the base index only
when a threshold is reached.
