# Competition rehearsal | 8 minutes 50 seconds

Proposed speaking order: Srijan opens, Jefferey explains and demonstrates the system, Olu runs the controls and measurements, and Srijan demonstrates recovery and closes. Confirm roles in rehearsal. All three members speak. The competition post specifies 7–10 minutes, with no Q&A.

## Before the group is called

Start Docker Desktop in Linux-container mode. Load the archived image, start Compose, run the guided demo once and restore release 1.1. Open the PowerPoint in Presenter View, the browser at http://localhost:8080 and a terminal in the extracted project folder. Set a timer. Use synthetic examples only. Keep the MP4 ready locally.

For single-step commands below, open a shell with `docker compose exec app sh`. You can also use `docker compose exec app python -m tools.showcase` from the host; the Enter prompts run the same evidence live. Pick one route in rehearsal. Leave at least 60 seconds before the 10-minute hard stop.

## 0:00–0:30  ·  Srijan  ·  University Enrollment Assistant

Open with the question the system has to answer: when someone misses a registration deadline, what can a chatbot safely tell them about financial aid? A date might be public. A personal funding decision belongs with an advisor. Our demo shows exactly where the system draws that line.

Introduce Jefferey and Olu. Keep the browser and the running container ready behind the deck.

## 0:30–1:20  ·  Srijan  ·  One question crosses two offices

Read the student question aloud. The registrar can publish when registration opens and closes. The financial aid office can explain that changing course load may affect OSAP. Neither page tells us whether this particular student receives an exception or what their personal award will be.

The timing is concrete: Waterloo lists December 17, 2026 as the undergraduate Winter 2027 tuition deadline. That is one week after this competition. A student needs a verifiable source, and the office receiving personal cases needs the assistant to recognize its limits. Our group has no measured claim about hours saved or the number of inquiries. Hand over to Jefferey.

## 1:20–2:20  ·  Jefferey  ·  How a policy becomes a cited answer

Walk one passage through the method. At build time it needs an ID, title, official URL, date window and two source-bound wordings. The encoder embeds its passage and example questions. IDF weights are fitted on the current corpus. An invalid source stops that build before the release is written.

At request time FastAPI checks input, then the personal-record guard runs before retrieval. For eligible topics, the index blends embedding similarity with lexical coverage. The pretrained FLAN-T5 decoder scores two permitted sequences. Each supported clause keeps its own citation. A clause with insufficient evidence triggers referral. Add the team’s own deciding framework question and a real alternative during rehearsal.

## 2:20–4:15  ·  Jefferey  ·  Three response paths in the live demo

Switch to the browser at localhost:8080. Show the release in the footer. Ask “How do I become Fees Arranged?” Point to the answer and its Finance source. Next ask “How does a course drop affect refunds? Does course load affect OSAP?” Show both source links. Explain that the two passages address two different parts of the question.

Paste “I missed the registration deadline. Will changing my course load affect my OSAP?” Show the partial answer and The Centre link. Finish with “What is my account balance?” Show the personal-record referral and absence of a policy answer. Open a prestarted terminal, show docker compose ps and the health response. Hand the keyboard to Olu. If the browser fails, run python -m tools.demo examples inside the container or play the backup.

```text
Host: docker compose ps
Container: python -m tools.demo version
```

## 4:15–5:30  ·  Olu  ·  A bad policy record stops the pipeline

Use the terminal inside the running container. Open the invalid fixture or show the empty source field. Run the pipeline rejection command. Read the actual error and point out exit code 2; the demo expects this failure. Compare with the valid corpus and its seven records. Next run pytest. Leave the result visible.

Two controls operate at different boundaries. The API rejects an oversized JSON body and enforces the permitted question shape. The image checks the model file hashes and runs as UID 65532. The privacy regression deliberately fails if a personal question reaches the encoder. Mention the recorded dependency warning as an item for the operations review.

```text
python -m tools.build --check-only --input data/bad_missing_source.json
python -m tools.build --check-only
python -m pytest -q -p no:cacheprovider
```

## 5:30–6:35  ·  Olu  ·  What the evaluation actually tested

Run the responsible-AI fixture or display its live output. The paired test asks sixteen intents in two styles of English and checks the route, policy IDs and source-bound wording. Both sets matched 16 of 16. The gap was zero percentage points against a ten-point engineering threshold. Explain the team’s own threshold rationale if it has been approved.

The first development run missed a two-sentence case and returned a full referral. The regression now covers the sentence boundary and all 48 known cases pass. The fresh suite scored six of eight, including a city-pool swimming question that wrongly received university course-registration advice. A second paraphrase was wrongly referred. These are synthetic checks; no claim about demographic fairness or real students was measured.

```text
python -m tools.evaluate
```

## 6:35–7:30  ·  Olu  ·  Twenty users on one warm container

Read the one- and twenty-user rows, then point to five users. Throughput was 24.12 requests per second at five and 23.01 at twenty. The raw client samples are stored in the repository. Eighty requests were issued at every level, and across the resulting 320 calls there were zero HTTP errors and zero unexpected response routes.

The three supported questions and one private-record question were repeated with no response cache. Cold starts and real cloud autoscaling were outside this measurement. Run the metrics command to show the moving server-side p95. It uses the last two hundred requests, so its value differs from the client table. Hand back to Srijan.

```text
python -m tools.demo metrics
```

## 7:30–8:15  ·  Srijan  ·  A rollback changes the answer

Run the release command to activate 1.0, then send “What is a permission number?” The answer becomes a referral because that release has six passages. Switch back to 1.1 and repeat exactly the same question. The seventh passage now supplies a cited answer. Leave the system on 1.1.

The recorded switch-and-verify times include the HTTP check. This is a local model/index rollback. A full application rollback would require an earlier image or an earlier healthy Cloud Run revision.

```text
python -m tools.release 1.0
python -m tools.demo permit
python -m tools.release 1.1
python -m tools.demo permit
```

## 8:15–8:50  ·  Srijan  ·  What is ready for review

Close with one verified strength and one specific weakness. The judges have seen the full local path from a checked policy record to a cited answer, plus a bad-input rejection, tests and a live release switch. The fresh swimming-class error is an example of an overly broad match.

Use the team’s own final go, delay or no-go for the intended pilot and give its deciding condition. Distinguish this from the classroom demonstration. Name the owner if confirmed and refer to the team’s completed scorecards and cloud cost worksheet only if those exist. End by 8:50. No Q&A is scheduled.

## If the room setup fails

Browser unavailable: show the same HTTP calls with python -m tools.demo examples. Service unavailable: play Enrollment-Demo-Backup.mp4 (57 seconds, silent) and narrate the recorded evidence. Retain the scheduled time for the evaluation, limitations and the group’s own conclusion. The backup is a recording, so identify it as such.

## Team inputs before presenting

Jefferey: add one real architecture choice and its deciding course question. Olu: state the group’s approved SLO and subgroup threshold with the actual rationale. Srijan: state the group’s own final recommendation, maturity rating and release condition. Verify each against the written report. None of these judgments should be inferred from a passing fixture.
