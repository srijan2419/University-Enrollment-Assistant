# Decision trail | verify against the team's original record

The items below restate commitments already present in the group's Assignment 3 proposal. **Source transcribed on December 10, 2026. The original decision dates are unknown.** The transcription date is not evidence these decisions were made on December 10. Fill date, framework question, alternatives, reasoning, owner and original commit/issue/document link from genuine records. Add any real post-proposal decisions separately. Keep actual dates.

| Original date | Documented proposal commitment | Proposal page | Phase / corroborating implementation | Alternatives, deciding question and owner (team) |
|---|---|---|---|---|
| Nov 12 | Focus on registration, tuition, aid and related policies | 1 | 1 · [corpus](../data/policies.json) | ____ |
| Nov 16 | Use public policies and synthetic student scenarios | 1 | 1, 6 · [fixtures](../data/evaluation.json) | ____ |
| Nov 10 | Serve through FastAPI | 1 | 4 · [API](../app/main.py) | ____ |
| Nov 10 | Use a simple web interface | 1 | 3 · [interface](../app/index.html) | ____ |
| Nov 16 | Check personal-record questions before retrieval | 1 | 5 · [engine](../app/engine.py) | ____ |
| Nov 10 | Retrieve embedded passages for a pretrained language model | 1 | 3 · [model](../app/model.py) | ____ |
| Nov 17 | Link answers to original policies | 1 | 6 · [synthetic request transcript](../evidence/requests.txt) | ____ |
| Nov 16 | Refer unsupported or ambiguous questions to an advisor | 1 | 6 · [model card](model-card.md) | ____ |
| Nov 10 | Package the application with Docker | 1–2 | 4 · [Dockerfile](../Dockerfile) | ____ |
| Nov 24 | Target Google Cloud Run, with controlled testing if scaling is impractical | 1–3 | 2, 7 · [cloud deployment](cloud-run.md) | ____ |
| Nov 24 | Evaluate roughly 40–50 questions of multiple kinds | 3 | 6 · [48 scenarios](../evidence/evaluation.json) | ____ |
| Dec 05 | Simulate up to 20 concurrent users | 3 | 7 · [load results](../evidence/load.json) | ____ |

**Dated build observations (December 10, 2026).** The assisted development baseline exposed Q47. The source was changed to split full stops; a dedicated regression check was added. The packaged retest matched Q47. See [baseline](../evidence/development-baseline.json), [test](../tests/test_app.py) and [packaged evaluation](../evidence/evaluation.json). Two additional misses are recorded in [the eight-case challenge](../evidence/challenge.json). These are implementation observations; members should document their own decisions about them.

| Actual date | New team decision | Alternatives and reason | Framework and deciding question | Owner and immutable link |
|---|---|---|---|---|
| | | | | |
