# Check Handoff and decision simulations

## Decision simulations

Run these commands **inside the demo directory** with Python 3.11 or later. The [script](decisions.py) uses synthetic data. It makes no network requests, starts no jobs and reads no devices.

```sh
python decisions.py
python decisions.py recovery
python decisions.py recovery --conflict
python decisions.py battery
python decisions.py capacity --free 36
python decisions.py capacity --free 38
python -m unittest discover -s tests -v
```

| Experiment | What to look for | Change one input |
| --- | --- | --- |
| Recovery | The caller times out at tick 5. The original reply arrives at tick 6. Its replay at tick 7 leaves one result. | Use `--conflict` to inject a different reply, replay the original and then record an explicit choice. Neither reply is available while the conflict is open. |
| Battery | Each two-hour interval loses 24 mAh. Both average 12 mA. Energy remains unknown. | In a local copy, replace `Interval(2,` with `Interval(1 if label == 'A' else 2,`. At the same charge loss its average rises to 24 mA. |
| Capacity | With 36 GiB free the first job waits. At 38 GiB it fits and reserves 8 GiB. | Try 40 GiB to see both a workspace conflict and a device conflict. |

[Try it in the browser](https://brenopoubel0324.github.io/agent-engineering-playbook/). Choose **Send a conflicting reply** and select A or B to reconcile. Changing the inputs starts a fresh scenario. No history is stored between sessions.

The recovery model assumes one logical operation per task and revision in one process. A simulated timeout keeps that operation pending even if the caller changes the attempt number. Real systems need durable records, authenticated responses and coordination across workers and restarts.

The battery example assumes one uninterrupted discharge interval and one tracked lock. The optional pair of energy readings uses nWh. An absent counter stays unknown. The scheduler models a single wave in input order on one volume. It checks a disk margin and exclusive workspaces and devices. Only explicitly read-only jobs with a zero reservation bypass the disk margin. They still respect resource locks. It cannot predict CPU load or enforce a machine-wide reservation.

[Inspect the boundary tests](tests/test_decisions.py) · [Read the cases](../engineering-cases.md)

## Automated checks

The [test workflow](../.github/workflows/test.yml) runs Python on Linux and Windows. From the repository root, run `node demo/tests/browser.cjs` with Node 20+ and Python on PATH to compare the [browser rules](../docs/engine.js) with Python across 244 scheduling and 196 battery inputs. It also checks the recovery rules. These tests cover the logic, not browser rendering.

## Check Handoff

The [skill](skills/check-handoff/SKILL.md) asks an agent to interpret evidence. The [Python checker](skills/check-handoff/scripts/check.py) handles the comparisons that should give the same answer every time.

## Ask an agent

From this directory, give a coding agent that can read local files the following request.

> Follow the instructions in skills/check-handoff/SKILL.md. Review examples/accepted.json, examples/review-42.json and examples/build-42.txt. What can I reuse? Which claim needs a new check? Inspect the candidate text for anything the checker missed. Leave the files unchanged.

A useful response keeps the update check, flags the old offline observation and points out that the supplied sample says it requires a connection. Check airplane mode on this candidate before diagnosing a failure. The earlier [build 41 file](examples/build-41.txt) is included so you can reproduce the stale digest.

Try the same question with the [three evaluation cases](evaluations.md). Two reports produce the same automated result but warrant different review decisions.

## Three inputs

| Input | Author | Meaning |
| --- | --- | --- |
| [Accepted scope](examples/accepted.json) | Reviewer | A cut identifier and the behaviors agreed for that cut |
| [Report](examples/review-42.json) | Tester | The agreed cut, its scope digest, a revision label and one observation per checked behavior |
| [Candidate](examples/build-42.txt) | Builder | The actual bytes being reviewed |

Each observation has the tested file's lowercase SHA-256 digest, a result (`pass` or `fail`) and a short note. An omitted observation is a gap.

## Bind a report to its requirements

At acceptance time, give the agreed scope a cut identifier and record the following output in the report's `scope_sha256` field.

```sh
python skills/check-handoff/scripts/check.py --scope-digest examples/accepted.json
```

The checker hashes the cut, check IDs and behavior text together. It serializes the parsed object as UTF-8 JSON with sorted keys, compact separators and unescaped Unicode. Reordering keys or changing indentation has no effect.

If a requirement changes, agree on a new cut and review the evidence again. Reusing the old cut name with new wording still produces `MISMATCH`. Keep the original report intact. Reports from the first version of this demo lack the scope digest and return exit 2. Recover the original accepted scope before creating a replacement report.

## Reading the result

| Exit | Result | Next action |
| --- | --- | --- |
| 0 | `COVERED` | Review the substance of the notes before making a release decision. |
| 1 | `STALE` or `MISSING` | Obtain the affected observation on these bytes. |
| 1 | `FAIL` | Investigate the observed failure and verify the fix. |
| 1 | `MISMATCH` | Reconcile the cut or the accepted behavior list before using any observations. |
| 2 | Invalid or unreadable input | Fix the input. Duplicate keys and unrecognized check IDs are rejected. |

The checker computes the candidate digest locally. It trusts the supplied scope and the reporter's claims. A person who changes the report could attach an invented observation to the correct digest. The tool cannot authenticate a tester, prove a build came from a revision or decide whether an app is safe to publish.

## Run from the demo directory

```sh
python skills/check-handoff/scripts/check.py examples/accepted.json examples/review-43.json examples/build-43.txt
python -m unittest discover -s tests -v
```

The files in this directory are available under the [MIT license](LICENSE).
