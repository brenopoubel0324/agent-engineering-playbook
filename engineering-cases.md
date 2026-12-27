# What I check before I run a task again

When a command times out, I look for its result before I send it again. These three cases show how I decide what to repeat and what to keep.

[Agent handoffs](#agent-handoffs) · [Android battery diagnostics](#android-battery-diagnostics) · [Build scheduling](#build-scheduling)

## Agent handoffs

**The command timed out. Did the work finish?** In a batch of four delegated requests, the first command stopped waiting just before its result arrived. The time limit included a preliminary check. The agent matched the saved response to the original request and recovered it without submitting a duplicate. All four requests had corresponding responses. That established delivery. The proposed changes still needed review.

```mermaid
flowchart TD
    A[Caller times out] --> B{Can I match the original request?}
    B -->|Result and receipt match| C[Recover the result for review]
    B -->|Still running| D[Wait for the same attempt]
    B -->|Unclear| E[Pause and reconcile]
    B -->|Confirmed unsent| F[Check scope and budget before retrying]
```

### How I split the work

I use Codex and OpenCode for different parts of a task. I give one agent ownership of the edit and let a second reviewer prepare checks against the same acceptance criteria. I keep the personal session separate from delegated work. Before accepting a result I check the project, revision, intended change and attempt. A valid response from a different task is still the wrong response.

My plugins turn repeated decisions into small checks. A check needs explicit inputs, a reason to stop and a result a person can inspect. The [public Python skill](demo/skills/check-handoff/) illustrates that pattern with a different question. Does this passing test cover the build we plan to ship?

**Try the review** · Open [the three synthetic cases](demo/evaluations.md). Compare the two reports for build 43. Both refer to the right build. Only one establishes the required network conditions. That is where I want an independent reviewer to challenge the evidence.

### When a stronger model is worth testing

For a bounded change with a reproducible test, I start with the lower-cost option that can run the task. I consider a stronger model when independent checks stall on the same diagnosis or a wrong decision would put user data at risk. If the missing input is a device measurement, I get the measurement.

I compare similar tasks using the same acceptance criteria. I count failed attempts, corrections and review calls in the total, then divide by accepted deliveries. I record elapsed time, human review minutes and regressions separately. With zero accepted deliveries I report the failed batch. This is my comparison method. I have no controlled model ranking to publish.

## Android battery diagnostics

**Why was the phone awake with the screen off?** In one investigation, location activity overlapped screen-off time and a system wake lock remained active. A whole-cycle breakdown also included radio use while the phone was in use. Those observations justified checking whether location tracking had stopped. They could not tell me how much battery a change would save.

### A comparison I would run

1. On one phone, record firmware, signal conditions, screen state, charging state and battery temperature. Keep the existing history. Take readings at both ends of each interval.
2. Compare equal unplugged, screen-off intervals after the same activity. In A, use the normal exit path. In B, explicitly end tracking first. Keep other settings fixed and reverse the order on the next pair.
3. Compare charge lost per hour when a charge counter is available. Record wake-lock duration and time asleep over the same interval. Flag interruptions, missing readings and coarse percentage changes.
4. If wake time falls but discharge stays within the variation between repeats, report the change in wake time. Leave the energy question open.

| Illustrative readings | A | B |
| --- | ---: | ---: |
| Duration | 2 h | 2 h |
| Charge lost | 24 mAh | 24 mAh |
| Wake-lock time | 18 min | 4 min |
| Average loss | 12 mAh/h | 12 mAh/h |

These numbers are synthetic. They show why I keep activity and energy in separate columns.

A related boundary comes up in [WatchReserve](https://github.com/brenopoubel0324/watchreserve-app/blob/main/COMPATIBILITY.md). The physical watch reached Samsung’s confirmation screen. The test stopped before activation. It answers a navigation question and leaves battery life unmeasured.

## Build scheduling

**Would closing the emulator have fixed the slowdown?** The [build timeline](field-notes.md#a-slow-laptop-before-the-emulator-started) showed pressure before the emulator started. Available memory was below 4 GiB in 36 of 38 samples. I separated build, packaging and device checks so I could decide which stage actually needed the laptop.

| Change under review | First useful check | When I need more |
| --- | --- | --- |
| Routing rule | [Focused Kotlin tests](https://github.com/brenopoubel0324/finder-to-google/blob/main/app/src/test/java/br/com/findertogoogle/routing/LinkRouterIntegrationTest.kt) | The outcome depends on installed apps or device settings |
| Layout on a round screen | Inspect a circular emulator preview | The action opens a manufacturer-specific screen |
| Upgrade with existing data | Rehearse on an isolated installation with synthetic data | A device-specific migration still lacks evidence |

I reuse CI results when the revision, artifact and conditions cover the behavior. I keep mandatory checks in place. For a shared machine I serialize heavy jobs on the same workspace and reserve a device only for the unresolved question.

**Try the capacity check** · The [PowerShell example](https://github.com/brenopoubel0324/windows-disk-space-playbook#comece-pela-verifica%C3%A7%C3%A3o) uses a 30 GiB margin and an 8 GiB peak. With 36 GiB free, the job would leave 28 GiB. I would defer or move that job and continue independent review. At 38 GiB the example meets the disk threshold. CPU, memory and competing work still matter.

[Back to the playbook](README.md) · [How I assign work](orchestration.md)
