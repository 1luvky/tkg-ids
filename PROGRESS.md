# PROGRESS

Spec: `report/chapters/04_decisions.tex`, `05_design.tex`, `06_protocol.tex` (report wins over the prompt).
Repo created at `~/tkg-ids`; report copied from `~/Downloads/report` into `report/`.

## M0 — Scaffold — DONE (2026-12-08)

**Done**
- `docker-compose.yml`: Kafka 3.9.1 (KRaft, single broker, heap 1 GB, container 1.5 GB) and
  Neo4j 5.26 Community (heap 2 GB, page cache 2 GB, container 4.5 GB), both with healthchecks.
- `make up` starts both with `--wait` and creates `events.normalised` (3 partitions, auto-create off).
- `configs/default.yaml` (all tunables) + `src/tkg/config.py` (merge, `a.b=v` overrides, canonical hash).
- `src/tkg/runs.py`: run dir `runs/<exp>/<run_id>/meta.json` with run ID, config hash, git commit + dirty flag, seed.
- `src/tkg/schema.py`: pydantic `Event` exactly per prompt §3 (`extra="forbid"`, conn-only fields enforced).
- `src/tkg/util/disk.py` + `make check-disk` (rule 5).
- Makefile: `setup up down topics test test-services check-disk results report`.
- Pinned `requirements.txt` (pip freeze of `requirements.in`; Python 3.11.13; torch 2.15.0 CPU, PyG 2.8.1).

**Verified**
- `make up`: both containers report Healthy; topic described with PartitionCount 3.
- Neo4j reports heap.max_size 2.00GiB, pagecache.size 2.00GiB.
- `make test`: 12 passed. `make test-services`: 2 passed (Neo4j 5.x community; topic has 3 partitions).
- `tests/test_label_isolation.py` guards the Event schema; to be extended in M2 to mapping output + schema.cypher.

**Open issues / environment**
1. **Disk: 29.7 GB free; rule 5 requires 80 GB.** `make check-disk` fails. CIC-IDS2017 PCAPs for
   Mon/Tue/Thu/Fri are roughly 37 GB before Zeek logs and Parquet. Blocks M1 download.
2. Download is > 10 GB → needs explicit user approval (working style §5).
3. No LaTeX (`latexmk`/`pdflatex`) installed → `make report` will fail until installed (e.g. `brew install --cask mactex-no-gui` or BasicTeX + `tlmgr install latexmk`). Needed by M7 only.
4. Zeek not installed natively → will use Docker image `zeek/zeek` (tag to be verified in M1).
5. Docker Desktop VM has 8.2 GB RAM; Neo4j + Kafka limits total 6.1 GB, leaving ~2 GB headroom in the VM.
   Detector/trainer runs on the host (16 GB), outside the VM.
6. Nothing committed yet. Run metadata records the git commit, so an initial commit is needed before any logged run.
7. Python Neo4j driver resolved to 6.x; verified compatible with the 5.26 server (services test).

## M1 — plan (not started; waiting on issues 1–2)
1. Obtain PCAPs (Mon, Tue, Thu, Fri) into `data/pcaps/`; checksum and record sizes.
2. `zeek/run_zeek.py`: Docker Zeek, `LogAscii::use_json=T`, one output dir per day.
3. `zeek/normalise.py` → `data/events/<day>.parquet`; unit tests on hand-made Zeek JSON lines.
4. `configs/cicids2017_schedule.yaml` from the UNB page; `labels/cicids2017.py` finds the observed attacker IP
   per attack and the clock offset empirically (Tuesday SSH burst to 192.168.10.50:22), asserts the same
   offset on all days, labels with ±60 s slack, separate episode for Thursday infiltration stage 2
   (192.168.10.8 scanning). Labels → `data/labels/<day>.parquet` only.
5. `report/results/label_check.tex` (Engelen et al. 2021 proportions, or `n/a` + NOTES.md).

## Migration note (2026-12-09)
Work moves to a second Mac with a 1 TB disk, which resolves open issue 1 (disk). On the new machine:
`make setup && make up && make test`, copy `.env` by hand (git-ignored), then "Continue from PROGRESS.md".
The > 10 GB PCAP download still needs explicit approval before M1 starts.
