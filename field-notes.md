# Field notes

These are decisions from my own projects. The release links show how they affected the products. The performance figures come from one laptop. The raw logs stay private.

## A passing test for the wrong build

Two tasks can start from the same revision. One adds a behavior. The other fixes a bug and produces a newer package. Its version number tells me very little about whether the package includes both changes.

I now ask for the last accepted build, the changes accepted since then and any earlier changes still waiting for that channel. For each affected area I want one observable result on the candidate or a reason the earlier result still applies.

The [transit example](demo/) reconstructs this failure mode with fictional inputs. The report contains a passing result for airplane mode. The digest shows it belongs to another build. The [candidate text](demo/examples/build-42.txt) gives the reviewer a second clue.

**What changed in review.** I can ask for one missing check while keeping the other results. If the feature is absent, I keep the previous build as the reference until the change is recovered or explicitly withdrawn.

## Three downloads for three different jobs

Someone installing Media Actions for the first time needs a different file from someone moving profiles out of a preview. A watch owner testing the companion has a third goal. A list sorted by release date leaves the visitor to work out which file to trust.

I separated the paths on the [product page](https://github.com/brenopoubel0324/media-actions-for-routines-app).

| User's goal | Destination | Detail that matters |
| --- | --- | --- |
| Install the phone app | [Stable phone release](https://github.com/brenopoubel0324/media-actions-for-routines-app/releases/tag/v0.36) | Start with the supported phone package. |
| Recover settings from Preview | [Migration release](https://github.com/brenopoubel0324/media-actions-for-routines-app/releases/tag/v0.27-preview-migration) | Keep Preview installed until the import is verified. Importing replaces the destination profile library. |
| Try the watch companion | [Experimental Wear OS release](https://github.com/brenopoubel0324/media-actions-for-routines-app/releases/tag/wear-v0.9-experimental) | Keep experimental status visible at the download. |

**What changed in validation.** I check what a signed-out visitor can download, recalculate the checksum and inspect the archive for each public tag. That verifies distribution. An upgrade with existing data still needs its own test.

## Where a device claim should stop

WatchReserve opens Samsung's confirmation screen for Watch only mode. I can verify that the shortcut reaches the screen without committing the owner to the change.

The [compatibility record](https://github.com/brenopoubel0324/watchreserve-app/blob/main/COMPATIBILITY.md) identifies the tested watch and firmware, then lists the broader target range separately. An emulator helps me review the layout. A physical watch lets me check what the manufacturer's software actually opens.

**What changed in the copy.** I describe the shortcut by the screen it reaches. The owner still makes the final choice.

## A slow laptop before the emulator started

I suspected an Android emulator was responsible for lag while typing. During a later episode I checked the timeline against a build monitor. The emulator had not started yet.

| Observation on one laptop | Result |
| --- | ---: |
| Samples in a six-minute window during the build | 38 |
| Samples with total CPU utilization at or above 85% | 21 |
| Samples with less than 4 GiB of available memory | 36 |
| Median total CPU utilization | 85% |

The window included a local Gradle build and other applications. One reading after the build and before emulator startup showed 23% CPU utilization. These measurements establish resource pressure before emulation. They cannot isolate the cause of typing lag or quantify an improvement.

**What changed in scheduling.** I separate focused tests, packaging and device checks. That creates a natural point to reassess available resources. When a task can use a prepared cloud machine, I keep the laptop free for work that depends on a physical connection.

## A tool update in the middle of a test

A plugin update landed while an emulator was starting. The runner had already recorded the path to a helper script in the previous plugin version. Synchronization replaced that version before the runner called the script. The first test stopped before it could assess the app.

The retry passed using the current path. I then changed the runner to copy the helper into the run's evidence directory before startup and verify its digest. Isolated checks on two PowerShell versions covered the copy, the digest, unrelated arguments and a missing source file.

**What changed in the diagnosis.** The successful retry confirmed the app scenario. The isolated checks covered the runner change. A future live update during startup would provide a stronger test of the race itself.

[Back to the playbook](README.md)
