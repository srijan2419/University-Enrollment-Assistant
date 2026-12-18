# One-page incident runbook | incorrect advice, broken release or latency spike

**Trigger.** A citation is wrong, personal-record content is answered, the model fails integrity checks, or the group’s adopted SLO is breached. Record time, release ID, aggregate symptom and synthetic reproducer. Keep student text and identifiers out of tickets.

1. **Identify.** Run `docker compose ps` and `docker compose exec -T app python -m tools.demo version`. Inspect `docker compose exec -T app python -m tools.demo metrics`. Capture counts and rolling p95. Compare the same workload and version; a small latency window can fluctuate.
2. **Contain.** For a suspected bad index, switch to the previous version with `docker compose exec -T app python -m tools.release 1.0`. Run `docker compose exec -T app python -m tools.demo permit`. Expected: release 1.0 and a referral. For an application defect shared by both releases, stop serving with `docker compose down`; a model rollback alone cannot fix that defect. Refer users to The Centre through the official site.
3. **Recover.** Validate the corpus and hashes, run pytest, verify the affected synthetic scenario, then run the subgroup check. Have the named policy owner sign off on a corrected release. Only in a rehearsal or after approval, restore 1.1 with `docker compose exec -T app python -m tools.release 1.1` and rerun the permission question. Expected: an answer with a Waterloo source.
4. **Verify and record.** Run a supported question and a personal-record question, confirm the right release, and inspect counters. Add the time, actions, owner, evidence and follow-up to the incident log. Keep a separate immutable image for application-level rollback.

**Cloud target.** If a real Cloud Run rollout is involved, route traffic to a previously validated revision using the instructions in cloud-run.md. Local model pointers are per replica and reset on restart. A cloud revision rollback has not been exercised here.

**Project contact.** For a demo incident, contact Srijan Choudhary with the release ID, time and a synthetic example. Before any student pilot, a university policy reviewer and backup must be assigned. The local rollback is recorded in evidence/showcase.txt.
