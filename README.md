# Agent Engineering Playbook

**A reply arrives after a timeout. Should the agent try again?**

In the Decision Lab, change the reply and see when a result can be recovered, when a duplicate can be ignored and when a conflict needs review.

**[Try the Decision Lab](https://brenopoubel0324.github.io/agent-engineering-playbook/)** · [Python code](https://github.com/brenopoubel0324/agent-engineering-playbook/blob/main/demo/decisions.py) · [Tests](https://github.com/brenopoubel0324/agent-engineering-playbook/blob/main/demo/tests/test_decisions.py)

*Three browser simulations use synthetic data. No account or API key required.*

## Can I trust a passing test?

Two tasks run in parallel. One passes its tests while the other produces a newer build. I check which results still apply before handing it over.

[Compare three agent evaluations](https://github.com/brenopoubel0324/agent-engineering-playbook/blob/main/demo/evaluations.md) · [Explore the decision flow](https://github.com/brenopoubel0324/agent-engineering-playbook/blob/main/orchestration.md#decision-flow) · [Read the field notes](https://github.com/brenopoubel0324/agent-engineering-playbook/blob/main/field-notes.md)

## Run three simulations offline

From the repository root, use Python 3.11 or later. The examples use synthetic inputs and the standard library.

```sh
python demo/decisions.py
```

Look for one simulated send despite a timeout, two identical discharge currents with different wake-lock times, and a review that can proceed while other jobs wait.

[Change the inputs](demo/README.md#decision-simulations) · [Choose a model](engineering-cases.md#model-selection-matrix) · [Follow the agent workflow](orchestration.md#decision-flow)

| What happened | How I handled it |
| --- | --- |
| A delegated command timed out | [Recover the original result before retrying](engineering-cases.md#agent-handoffs) |
| A phone stayed awake with the screen off | [Compare wake-lock duration and charge loss](engineering-cases.md#android-battery-diagnostics) |
| A laptop slowed down during a build | [Decide which checks need the machine](engineering-cases.md#build-scheduling) |

## One feature, two builds

Imagine a transit app. We agreed that saved routes must survive an update and open in airplane mode. An agent builds version 42 and hands me two passing observations. One of them came from [build 41](demo/examples/build-41.txt).

| Accepted behavior | Build 42 | Build 43 |
| --- | --- | --- |
| Keep saved routes after an update | Verified on 42 | Verified on 43 |
| Open a route in airplane mode | Only verified on 41 | Verified on 43 |
| **Handoff** | **Hold for one check** | **Both checks covered** |

Open the [build 42 sample](demo/examples/build-42.txt). The text says the route needs a connection. The checker detects the stale evidence. A human can go one step further and spot the regression.

## Try it in a minute

Use Python 3.11 or later. The demo runs offline with the standard library. It reads synthetic text files, so there is no app to install or API key to supply.

```sh
git clone https://github.com/brenopoubel0324/agent-engineering-playbook.git
cd agent-engineering-playbook/demo
python skills/check-handoff/scripts/check.py examples/accepted.json examples/review-42.json examples/build-42.txt
```

The first command that runs the checker **intentionally exits with code 1**. After the file digest, it prints these lines.

```text
PASS     restore  The Central to Harbor route remained after the update.
STALE    offline  A saved route opens in airplane mode.
HOLD
```

Now try the corrected handoff, then run the tests.

```sh
python skills/check-handoff/scripts/check.py examples/accepted.json examples/review-43.json examples/build-43.txt
python -m unittest discover -s tests -v
```

The second report returns `COVERED` and exit code 0. Swap in `build-42.txt` while keeping the report for 43. Both observations become stale.

**Can a passing report still fall short?** Try [a second report for build 43](demo/examples/review-43-b.json). It has the right hashes, yet the tester used Wi-Fi. [See what the reviewers caught](demo/evaluations.md).

[Explore the data format and try the agent prompt →](demo/README.md)

## How I work with agents

[View the decision flow from requirements to release](orchestration.md#decision-flow)

I keep the acceptance list separate from the agent's report. The [checker](demo/skills/check-handoff/scripts/check.py) compares the report's scope digest with the agreed requirements, then matches each observation to the candidate bytes. The [review skill](demo/skills/check-handoff/SKILL.md) asks whether the test conditions actually match the claim.

I split work when an independent check can change the decision. A single reviewer can handle a small change. The [capability catalog and worked handoff](orchestration.md) explain when I split work and what a new session needs to resume it.

| Stage | Question I ask | What I want back |
| --- | --- | --- |
| Triage | What changes for the person using it? | A concrete task and the smallest useful improvement |
| Design | How do other apps handle the same decision? | A comparison and a preview before implementation |
| Planning | Who owns the state, and what survives interruption? | A failure case and a way to recover |
| Implementation | Which tasks can proceed independently? | One owner per change and a recoverable revision |
| Validation | What can we reuse, and what needs an actual device? | Evidence tied to the candidate, with limits |
| Handoff | Which accepted behaviors still lack evidence? | A short decision and the next check, if any |

The [field notes](field-notes.md) show how these questions changed real decisions in mobile development, release distribution and test infrastructure.

## Scope and licensing

The [demo](demo/) contains a standalone skill, a Python checker, three simulations, tests and synthetic examples. I wrote it for this public walkthrough. My production plugins and project-specific automation stay private.

The [MIT license](demo/LICENSE) applies only to files under `demo/`. I reserve the rights to the rest of this repository, including this playbook and the field notes.
