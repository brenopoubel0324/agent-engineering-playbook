# Check Handoff

The [skill](skills/check-handoff/SKILL.md) asks an agent to interpret evidence. The [Python checker](skills/check-handoff/scripts/check.py) handles the comparisons that should give the same answer every time.

## Ask an agent

From this directory, give a coding agent that can read local files the following request.

> Follow the instructions in skills/check-handoff/SKILL.md. Review examples/accepted.json, examples/review-42.json and examples/build-42.txt. What can I reuse? Which claim needs a new check? Inspect the candidate text for anything the checker missed. Leave the files unchanged.

A useful response keeps the update check, flags the old offline observation and points out that the supplied sample actually requires a connection. The next test should open the saved route in airplane mode on the corrected candidate.

## Three inputs

| Input | Author | Meaning |
| --- | --- | --- |
| [Accepted scope](examples/accepted.json) | Reviewer | A cut identifier and the behaviors agreed for that cut |
| [Report](examples/review-42.json) | Tester | A revision label and one observation per checked behavior |
| [Candidate](examples/build-42.txt) | Builder | The actual bytes being reviewed |

Each observation has a lowercase SHA-256 digest, a result (`pass` or `fail`) and a short note. An omitted observation is a gap. Keep the cut fixed during the review. Give a changed scope a new cut identifier.

## Reading the result

| Exit | Result | Next action |
| --- | --- | --- |
| 0 | `COVERED` | Review the substance of the notes before making a release decision. |
| 1 | `STALE` or `MISSING` | Obtain the affected observation on these bytes. |
| 1 | `FAIL` | Investigate the observed failure and verify the fix. |
| 1 | `MISMATCH` | Reconcile the scope identifiers before using the report. |
| 2 | Invalid or unreadable input | Fix the input. Duplicate keys and unrecognized check IDs are rejected. |

The checker computes the candidate digest locally. It trusts the supplied scope and the reporter's claims. A person who changes the report could attach an invented observation to the correct digest. The tool cannot authenticate a tester, prove a build came from a revision or decide whether an app is safe to publish.

## Run from the demo directory

```sh
python skills/check-handoff/scripts/check.py examples/accepted.json examples/review-43.json examples/build-43.txt
python -m unittest discover -s tests -v
```

The files in this directory are available under the [MIT license](LICENSE).
