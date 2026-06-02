# Fly.io Low-Cost Deployment Runbook

This runbook keeps the Paper Recommender MVP within a small monthly budget. It
is intentionally conservative: one public API app, one small Machine, one small
volume, and no managed services.

## Cost Guardrails

- Use exactly one `shared-cpu-1x` Machine with 1GB RAM.
- Keep `min_machines_running = 0` and `auto_stop_machines = "stop"` so the
  Machine can stop when idle.
- Use one 5GB volume named `paper_recommender_data`.
- Do not run `fly ips allocate-v4`; the shared IPv4 and Anycast IPv6 addresses
  are enough for this MVP.
- Do not enable metrics-based autoscaling.
- Do not create Managed Postgres, Redis, Tigris, or other managed services.
- Do not create extra regions, extra Machines, GPUs, Kubernetes, or support
  plans.
- Do not use a remote builder for this small deployment; use local Docker with
  `--local-only` to avoid builder resources.
- Check Fly Dashboard > Billing before and after every deploy session.

As of 2026-06-02, Fly's public pricing lists persistent volumes at
`$0.15/GB/month`, prorated hourly. The current 5GB volume therefore has a
`$0.75/month` list price before account-specific credits. This is not a hard
billing cap. Treat the Fly dashboard's current-month usage as the source of
truth.

## Local Inputs

The Docker image contains only app code. The serving artifacts stay outside the
image and are uploaded to the Fly volume:

- `data/paper_recommender_1m.db`
- `data/vectors_1m_int8_mmap/`

For the no-new-resource load optimization, convert the int8 index locally to
`data/vectors_1m_int8_mmap/` and upload that directory instead. The current
serving target is `PAPER_RECOMMENDER_INDEX_KIND=ivf_int8_mmap`, which reuses
those mmap arrays and adds IVF metadata plus clustered int8 mmap arrays:
`centroids.npy`, `cluster_ids.npy`, `cluster_offsets.npy`,
`clustered_vector_ids.npy`, `clustered_codes.npy`, and
`clustered_row_norms.npy`.

USearch and other ANN indexes are local evaluation candidates only. Do not
upload an ANN artifact or add `usearch` to the production image unless a larger
evaluation shows that it fits the reviewed volume budget and preserves recall.
The first local 50k USearch f16 candidate was fast but projected to about
2.75GB for 3M vectors by itself, before SQLite and the existing int8 mmap files.

The deployed clustered 3M artifact is about 3.78GB including SQLite, base int8
mmap arrays, and clustered IVF arrays. On 2026-06-02, the existing
`paper_recommender_data` volume was extended in place from 4GB to 5GB. No new
Machine or volume was created. Fly volumes can be extended but cannot be shrunk,
so a larger backfill still requires an explicit volume-size review before
upload.

Before any larger upload, run:

```powershell
.\.venv\Scripts\python.exe scripts\preflight_artifacts.py `
  --db-path data\paper_recommender_1m.db `
  --index-path data\vectors_1m_int8_mmap `
  --index-kind ivf_int8_mmap `
  --min-indexed-papers 3000000 `
  --target-indexed-papers 3000000 `
  --max-volume-gb 5
```

This checks DB/index consistency, verifies the indexed category lookup table,
and estimates whether the target corpus fits the reviewed volume budget.

## Daily Local Sync

Run daily OAI updates on a local build machine, not on the small Fly Machine.
The sync resumes from `last_successful_oai_datestamp`, embeds only changed
records, rebuilds the serving artifact only when vectors changed, rebuilds IVF
cluster files only when needed, and runs artifact preflight:

```powershell
.\.venv\Scripts\python.exe scripts\run_daily_update.py `
  --db-path data\paper_recommender_1m.db `
  --exact-index-path data\vectors_1m.npz `
  --serving-index-path data\vectors_1m_int8_mmap `
  --device cuda `
  --embedding-batch-size 512 `
  --checkpoint-every-records 10000 `
  --request-delay-seconds 3 `
  --fetch-retries 10 `
  --min-indexed-papers 3000000 `
  --target-indexed-papers 3000000 `
  --max-volume-gb 5
```

Use `--target-vector-count` only for controlled catch-up backfills. After a
successful local daily update, review the preflight output before uploading the
updated SQLite database and mmap directory to Fly. The daily command does not
run `fly sftp`, `fly deploy`, or any other production mutation automatically.
This keeps production cheap: the deployed app serves files and does not need
GPU, background workers, or a managed vector database.

The first small catch-up smoke run used target 1,000,050, processed 987 OAI
records from `2016-01-27`, embedded 50 new records on CUDA, and passed preflight
with a 3M projection still below the reviewed 4GB artifact budget. The completed
local 3M catch-up later reached 3,000,000 indexed papers, advanced the OAI cursor
to `2026-04-23`, and passed preflight with 2,469,075,200 total artifact bytes
before adding clustered IVF arrays. The clustered IVF preflight later measured
3,702,979,208 total artifact bytes under the same 4GB review limit.

The first unrestricted local daily update after the 3M deployment processed
61,303 OAI records, embedded 59,426 papers, advanced the local cursor to
`2026-05-29`, rebuilt `ivf_int8_mmap`, and passed preflight with 3,058,361
indexed papers and 3,775,515,858 total artifact bytes. This still fits the 4GB
volume, but with limited headroom. Review the volume budget before uploading
larger future daily updates.

The local daily sync is incremental, but production promotion remains a manual
reviewed artifact replacement. If this portfolio service needs frequent
production updates, the next serving design should use a base index plus delta segments, tombstones, and periodic compaction
so each promotion uploads only changed vectors and deletion markers.

The daily wrapper runs the following IVF build automatically when vectors
changed. Run it manually only when rebuilding IVF outside the daily flow:

```powershell
.\.venv\Scripts\python.exe scripts\build_ivf_int8_index.py `
  --index-path data\vectors_1m_int8_mmap `
  --n-clusters 512 `
  --train-sample-size 100000 `
  --iterations 6
```

Then evaluate:

```powershell
.\.venv\Scripts\python.exe scripts\evaluate_ivf_int8_index.py `
  --index-path data\vectors_1m_int8_mmap `
  --top-k 10 `
  --sample-size 50 `
  --nprobe 32
```

## Safe Preparation

These commands should not create paid Fly resources:

```powershell
fly auth login
fly version
```

Install `flyctl` first if `fly` is not on `PATH`.

## Cost-Incurring Commands

Run these only after confirming the app name, region, and current Fly pricing.
Use `--ha=false`; plain `fly launch` defaults to creating spare Machines for
availability.

```powershell
fly apps create paper-recommender-72yh
fly volumes create paper_recommender_data --app paper-recommender-72yh --region sjc --size 5
fly deploy --app paper-recommender-72yh --ha=false --local-only
```

After deploy, confirm there is one Machine and one volume:

```powershell
fly status --app paper-recommender-72yh
fly machine list --app paper-recommender-72yh
fly volumes list --app paper-recommender-72yh
```

## Artifact Upload

Upload the artifacts into the mounted `/app/data` volume:

```powershell
fly sftp put data/paper_recommender_1m.db /app/data/paper_recommender_1m.db --app paper-recommender-72yh
```

Optional mmap int8 upload after local conversion:

```powershell
fly sftp shell --app paper-recommender-72yh
```

Then create `/app/data/vectors_1m_int8_mmap` and upload `vector_ids.npy`,
`codes.npy`, `scales.npy`, and `row_norms.npy` into that directory. Keep the
existing `.npz` file on the volume until the mmap path has passed preflight and
smoke tests.

If direct `put` does not work on the installed `flyctl`, use an interactive
session instead:

```powershell
fly sftp shell --app paper-recommender-72yh
```

Then run the same two `put` operations inside the SFTP shell.

Machine may auto-stop during long SFTP uploads. If an upload disconnects near
the end, verify the file size on the volume before retrying. During the 1M proof
deployment, the database upload completed, the vector upload needed a retry, and
a lightweight `/health` keepalive helped keep the Machine available during the
second upload.

For a full-corpus upload, direct SFTP of a large SQLite file is not reliable
enough. Use a resumable chunked archive transfer instead. The 2026-06-01
promotion packed the 3,058,361-paper artifact into a 2,554,821,139-byte archive
and uploaded 39 chunks:

1. Create a local compressed archive containing `paper_recommender_1m.db` and
   `vectors_1m_int8_mmap/`.
2. Split the archive into 64MB chunks.
3. Stop and restart the Machine to release old mmap file handles. Remove the
   old serving artifacts, create a fresh `/app/data/upload_chunks/` directory,
   and accept the resulting deployment downtime.
4. Keep the Machine awake with lightweight `/health` requests while uploading
   chunks. If an upload is interrupted, remove only the incomplete chunk and
   resume from that chunk. `fly sftp put` intentionally refuses to overwrite
   an existing remote file.
5. Before extraction, verify the remote chunk count, total byte count, and
   SHA-256 against the local archive:

```sh
cd /app/data/upload_chunks
du -cb part_* | tail -1
find . -maxdepth 1 -type f -name 'part_*' | wc -l
cat part_* | sha256sum
```

6. During the verified 4GB promotion, there was not enough room to keep every
   uploaded chunk while also extracting the full artifact. Keep the same
   conservative procedure on the current 5GB volume: after the checksum passes,
   stream chunks into `tar` and delete each consumed chunk immediately:

```sh
cd /app/data/upload_chunks
for part in part_*; do
  cat "$part"
  rm -f "$part"
done | tar -xzf - -C /app/data
cd /app/data
rmdir upload_chunks
```

7. Restart the Machine so the API opens the new DB and mmap files.
8. Run the deployment smoke test and collect evidence before stopping the
   Machine again.
9. Add the deployed SQLite status index if the uploaded database does not
   already have it:

```sql
CREATE INDEX IF NOT EXISTS idx_papers_status_count ON papers(active, vector_id);
```

For an IVF update, upload only the new `centroids.npy` and `cluster_ids.npy`
files into `/app/data/vectors_1m_int8_mmap/` if only centroids changed. If the
base mmap arrays changed, regenerate or upload all clustered IVF files:
`cluster_offsets.npy`, `clustered_vector_ids.npy`, `clustered_codes.npy`, and
`clustered_row_norms.npy`. For large full-corpus updates, generating the
clustered mmap arrays directly on the Fly volume can avoid a very slow SFTP
upload of `clustered_codes.npy`.

## Verification

Use the deployment smoke test against the Fly URL:

```powershell
.\.venv\Scripts\python.exe scripts\smoke_deployment.py `
  --base-url https://paper-recommender-72yh.fly.dev `
  --query-url https://arxiv.org/abs/0704.0004 `
  --expected-index-kind ivf_int8_mmap `
  --min-indexed-papers 3000000 `
  --timeout-seconds 180
```

Then check billing again:

```powershell
fly dashboard --app paper-recommender-72yh
```

The first recommendation requests can load the index from the mounted volume.
The 3M exact `int8_mmap` baseline was correct but slow on the current 1GB
`shared-cpu-1x` Machine: measured filtered and unfiltered requests were about
60-70s. The deployed clustered `ivf_int8_mmap` path reduced an unfiltered
`0704.0004` production recommendation to 0.572s. The same query filtered to
`cs.CL + cs.LG` initially took 8.405s. After replacing repeated per-cluster
candidate membership checks with a one-time candidate ID lookup, the filtered
production request took 1.880s and the unfiltered request took 0.617s.

The 2026-06-01 daily-catch-up promotion deployed 3,058,361 indexed papers
through OAI datestamp `2026-05-29`. The smoke test passed with
`index_kind=ivf_int8_mmap`. A warm unfiltered top-10 request returned in 0.787s,
and the same request filtered to `cs.CL + cs.LG` returned in 2.322s.

## Cleanup

If the bill estimate looks wrong, stop before experimenting further. Stopping
the Machine reduces compute usage but does not delete the volume:

```powershell
fly machine stop 2872010f093248 --app paper-recommender-72yh
```

To remove the deployment and its recoverable volume, delete the app only after
explicit approval and confirm no volumes or managed services remain in the Fly
dashboard:

```powershell
fly apps destroy paper-recommender-72yh
```
