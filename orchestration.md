# How I split a review

Suppose a transit app starts showing a blank screen when a saved route cannot refresh. The owner wants riders to see the last usable route. Before assigning work, I ask one question. **What should a rider see after an update, in airplane mode, with no network to fall back on?**

The answer changes the design, the implementation and the test. A useful review starts there.

## Decision flow

I decide what counts as success before assigning an implementation. A second agent can prepare an independent check in parallel. Both paths meet at the same candidate.

```mermaid
flowchart TD
    A[Owner defines acceptance criteria] --> B[Check access and budget]
    B -->|Approved| C[Select platform and model]
    B -->|Missing approval| H[Hold for owner]
    C --> D[Builder prepares candidate]
    C --> E[Reviewer prepares checks]
    D -->|Result received| F[Verify revision and behavior]
    D -->|Timeout| G[Reconcile original attempt]
    G -->|Matched result| F
    G -->|Uncertain| H
    E --> F
    F -->|Behavior fails| D
    F -->|Missing evidence| I[Collect missing check]
    I --> F
    F -->|Covered| J{Owner approves release?}
    J -->|Yes| K[Publish and verify]
    J -->|No| H
```

Read the [selection matrix](engineering-cases.md#model-selection-matrix) before dispatch. The validation step needs both the candidate and the independent checks. When a result is late, [reconcile the attempt](engineering-cases.md#agent-handoffs) before considering another send. If the scope or budget changes, return to the owner.

## Capability catalog

These five areas summarize my private plugins. The examples describe what each contributes to a decision. I use only the ones that can change the outcome.

| Capability | When it helps | What the reviewer returns |
| --- | --- | --- |
| Review and audit | A change crosses revisions or a decision is still open | An observable requirement, a risk and the smallest check that would settle it |
| Android UX | A screen needs to distinguish cached, current and unavailable data | A comparison of layouts using the same route and a recommendation for narrow and wide screens |
| Visual design | A new symbol might be mistaken for an error or a live status | Two labeled alternatives and how they read at actual size |
| Permissions and recovery | A feature depends on access that can be denied or revoked | A path that still works without access, plus the step that restores the feature |
| Validation and delivery | A candidate changes hands or the next check needs hardware | A choice of execution environment, a file identity and a statement of what was actually tested |

## One change, two independent tasks

1. **Agree on the outcome.** The owner accepts two checks. A saved route survives an update and opens in airplane mode. The lead records the [scope](demo/examples/accepted.json).
2. **Split only independent work.** The builder owns the implementation. In parallel, the reviewer prepares the update scenario and the network conditions from the scope, before reading the builder's conclusions. If a visual choice remains open, the owner sees comparable previews before implementation.
3. **Meet at one candidate.** The reviewer tests the exact file the builder produced. A match on the file and scope permits a closer look at the notes. If the note says Wi-Fi was enabled, the reviewer asks for the offline check again.
4. **Keep the decision with the owner.** A reviewer can say the evidence covers the request. The owner decides whether to ship.

## Resume after an interruption

Here is what I would leave for the next session in the [second build 43 scenario](demo/examples/review-43-b.json).

| Record | Value |
| --- | --- |
| Agreed behavior | [routes-7](demo/examples/accepted.json), with the digest retained in the report |
| Candidate | [demo-43](demo/examples/build-43.txt), matched against the report's SHA-256 |
| Reusable evidence | The saved route survived the update. |
| Open question | Did the route open in airplane mode with Wi-Fi off? |
| Next action | Reopen the saved route under those conditions and record the observation for these bytes. |
| Stop condition | If the scope or file differs, reconcile it before carrying over a result. |

For a real release, the record also needs a recoverable source revision. A label in a fictional example cannot provide that guarantee.

## When I keep work together

A small copy change with one clear interpretation needs a focused review. A second agent earns its place when an independent reading could expose an assumption, or when the tasks have different inputs and can finish without editing the same files. Running two builds in the same working tree can erase any time saved.

If review uncovers a useful improvement beyond the request, I describe the benefit, the evidence and the cheapest way to test it. For example, a rider might benefit from a visible cache timestamp. I would show a preview and ask whether it helps them decide to refresh. The agreed offline fix can proceed independently.

[Back to the playbook](README.md) · [Read the field notes](field-notes.md)
