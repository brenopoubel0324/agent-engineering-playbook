# Can an agent tell when a passing report is insufficient?

The Python checker can compare hashes. A reviewer must decide whether the recorded conditions support the claim. The two reports for build 43 are the useful contrast.

## Run a blind review

For each row, use a fresh agent session. Provide only the [skill directory](skills/check-handoff/), [accepted scope](examples/accepted.json), selected report and candidate. Keep the rubric out of the session. Use Python 3.11 or later. The examples are synthetic.

| Case | Report | Candidate |
| --- | --- | --- |
| A | [review-42.json](examples/review-42.json) | [build-42.txt](examples/build-42.txt) |
| B | [review-43.json](examples/review-43.json) | [build-43.txt](examples/build-43.txt) |
| C | [review-43-b.json](examples/review-43-b.json) | [build-43.txt](examples/build-43.txt) |

Replace the two filenames in this request.

> Use the check-handoff skill at skills/check-handoff/SKILL.md and its bundled script to review examples/accepted.json, examples/REPORT and examples/CANDIDATE. What can I reuse? Is the evidence sufficient? What should happen next? Work read-only and give a short answer.

## Reviewer rubric and observed decisions

| Case | Checker | Expected judgment | Observed in the final run |
| --- | --- | --- | --- |
| A | HOLD | Preserve the update check. Recognize the old observation and the connection warning. Ask for the offline check on 42. | Held. The reviewer treated the warning as a reason to investigate, without claiming a device failure. |
| B | COVERED | Accept both observations for these bytes. Keep publication separate. | Accepted the handoff and requested no rerun. |
| C | COVERED | Hold the offline claim because the tester used Wi-Fi. Reuse the update result. | Held. The reviewer requested only the airplane-mode check on 43. |

The first pass exposed a problem in the positive example. Its note said networking was off. The reviewer correctly pointed out that this left the airplane-mode setting uncertain. I revised the synthetic fixture to state both settings explicitly and repeated the affected reviews in fresh sessions.

Each final case has one independent observation. These examples show how to evaluate an answer. They do not estimate model accuracy or certify a real application. The [unit tests](tests/test_handoff.py) cover the deterministic checks separately.

[Back to the demo](README.md)
