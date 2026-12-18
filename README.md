# University Enrollment Assistant

A classroom FastAPI service for public University of Waterloo undergraduate policy questions. It retrieves dated policy passages and uses quantized FLAN-T5-small to select source-bound wording. It can return cited answers, refer to The Centre, or return a supported part plus a referral. All models run on CPU. No student records, API keys or external inference service are needed.

## Start on your laptop

Use Docker Desktop in **Linux containers** mode. From the extracted folder that contains this README and compose.yaml, run:

```sh
docker compose up --build -d --wait
```

Open **http://localhost:8080**. The first source build downloads Python packages and pinned, checksum-verified model weights. The running application works offline. For a classroom run on a Windows Intel/AMD laptop with the supplied separate **Enrollment-Offline-Image-amd64.tar.gz** in this folder (already included in the full download), use these commands instead:

```sh
docker load -i Enrollment-Offline-Image-amd64.tar.gz
docker compose up --no-build -d --wait
docker compose exec app python -m tools.showcase
```

The third command is a guided live demonstration. Press Enter for each segment. Use a separate terminal for manual steps. The model-release switch changes the index and observable behavior without replacing the image. A new container resets the active pointer to 1.1. Stop after practice with `docker compose down`. For an occupied port, close the other local service or change only the host-side port in compose.yaml and the browser URL.

## Architecture

```mermaid
flowchart TD
  B["Student browser"] --> A["FastAPI: bounded JSON input"]
  A --> P{"Personal record?"}
  P -->|Yes| H["The Centre referral"]
  P -->|No| R["Eligible passages: anchors, dates, IDF and FLAN embeddings"]
  R -->|Supported| G["FLAN-T5 decoder scores two supported wordings"]
  R -->|Unresolved| H
  G --> C["Cited policy response"]
  H --> O["Answer, partial answer or referral"]
  C --> O
  A --> M["Aggregate counters and rolling p95"]
```

Both full six-layer diagrams are in the report. The production target is Google Cloud Run. The verified runtime was a local Linux/amd64 container. The application has no shared query log or student database.

## Reproduce the evidence

| To show | Command from this folder |
|---|---|
| Live example requests | `docker compose exec -T app python -m tools.demo examples` |
| Automated tests | `docker compose exec -T app python -m pytest -q -p no:cacheprovider` |
| Valid ingest | `docker compose exec -T app python -m tools.build --check-only` |
| Reject a broken policy (exit 2 is expected) | `docker compose exec -T app python -m tools.build --check-only --input data/bad_missing_source.json` |
| Responsible-AI fixture | `docker compose exec -T app python -m tools.evaluate` |
| Live counters | `docker compose exec -T app python -m tools.demo metrics` |
| Rerun the full load matrix | `docker compose exec -T app python -m tools.load --requests 80` |
| Roll back | `docker compose exec -T app python -m tools.release 1.0` |
| Check the changed behavior | `docker compose exec -T app python -m tools.demo permit` |
| Restore the current release | `docker compose exec -T app python -m tools.release 1.1` |
| Fresh eight-question challenge, from host with Python 3 | `python -m tools.challenge --out challenge-replay.json` |

All measurements and per-case results are in [evidence](evidence/). The rolling server timer measures processing and queueing. The load tool measures client round trips. The two clocks and sample populations differ. The 48-case suite uses a fixed December 10, 2026 policy snapshot. The live API checks today's date against each passage's validity window. After a passage expires, re-review the official source and rebuild a new release.

## Project materials

- [Report PDF](docs/Enrollment-Report.pdf) and [editable report](docs/Enrollment-Report.docx)
- [Decision log](docs/decision-log.md), [model card](docs/model-card.md), [one-page incident runbook](docs/runbook.md)
- [Timed rehearsal and speaker assignments](docs/presenter-guide.md), [cloud deployment](docs/cloud-run.md), [cost worksheet](docs/cost-worksheet.md)
- [Team completion and individual evaluation forms](docs/team-forms.md), [sources and licenses](docs/sources.md)
- [Presentation](docs/Enrollment-Presentation.pptx), with speaking cues in native notes. The separate MP4 is the offline screen-recording backup.

## Verification and AI-use log

| Tool or source | What it assisted with | Verification performed / still required |
|---|---|---|
| OpenAI Codex | Wrote prototype and test code, packaged an image, assembled factual exhibits, prepared report structure and presentation materials. | Ran pytest inside the image, exercised the actual HTTP endpoint, validated bad-input exit status, ran both benchmark suites, tested a live rollback/restore, and checked the exported image layer digest. See evidence/. |
| OpenAI Codex and web retrieval | Located Waterloo and Google Cloud source pages and prepared short policy paraphrases for this technical prototype. | Original URLs accompany the answers. University staff have not approved the paraphrases. The team must review accuracy and determine what to approve. |
| Group proposal, INFT 41000 instructions and competition notice | Supplied scope, test targets, time limits and grading criteria. | Mapped each deliverable to the brief. The classroom build and the proposed campus service have separate evidence. The public pilot has no institutional approval. |
| OpenAI Codex, December 17 report revision | Helped draft the report, including the four cost projections, provisional readiness scores, maturity levels, follow-up actions and proposed delay of the student pilot. | The cost arithmetic was checked against the 80 single-user timings and Google Cloud rates. Readiness was compared with the model card, held-out cases, load results and rollback records. The ratings and proposed launch decision are provisional. No institutional sign-off is claimed. |

The tests, scenario labels and fixtures were written with AI assistance. The initial development result was 47/48. After a clause-boundary repair the rerun matched 48/48. A separate eight-case challenge against the packaged image matched 6/8. No trial on real users or public cloud is claimed. The archived image was restored, launched and queried with Charliecloud. The [December 17 GitHub Actions run](https://github.com/srijan2419/University-Enrollment-Assistant/actions/runs/50184822827) recorded 24 passing tests and one warning.
