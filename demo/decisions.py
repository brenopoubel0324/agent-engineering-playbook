"""Three deterministic teaching examples. No network, device access or real jobs."""

import argparse
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Attempt:
    task: str
    revision: str
    number: int


class Inbox:
    """Model one in-memory session. A timeout never authorizes a new send."""

    def __init__(self):
        self.pending = {}
        self.results = {}
        self.conflicts = {}
        self.resolutions = []

    def start(self, attempt):
        for key in self.pending.keys() | self.results.keys() | self.conflicts.keys():
            if (key.task, key.revision) == (attempt.task, attempt.revision):
                return False
        self.pending[attempt] = "running"
        return True

    def timeout(self, attempt):
        if attempt in self.pending:
            self.pending[attempt] = "uncertain"
            return "Timeout. Keep the original attempt pending."
        return "No pending attempt."

    def receive(self, attempt, result):
        if not result.strip():
            return "HOLD: empty result"
        if attempt in self.conflicts:
            self.conflicts[attempt].add(result)
            return "HOLD: unresolved conflict"
        if attempt in self.results:
            if self.results[attempt] == result:
                return "DUPLICATE: keep first result"
            self.conflicts[attempt] = {self.results.pop(attempt), result}
            return "HOLD: conflicting result"
        if attempt not in self.pending:
            return "HOLD: unknown attempt"
        del self.pending[attempt]
        self.results[attempt] = result
        return "RECOVERED: ready for review"


    def reconcile(self, attempt, chosen):
        """Explicitly accept one observed reply for review."""
        if chosen not in self.conflicts.get(attempt, set()):
            raise ValueError("Choose a recorded reply for an open conflict.")
        replies = self.conflicts.pop(attempt)
        self.resolutions.append((attempt, frozenset(replies), chosen))
        self.results[attempt] = chosen


def recovery(conflict=False):
    inbox = Inbox()
    key = Attempt("review", "build-43", 1)
    sends = int(inbox.start(key))
    print("t=0  Sent review for build-43")
    print("t=5 ", inbox.timeout(key))
    sends += int(inbox.start(Attempt("review", "build-43", 2)))
    print("t=6 ", inbox.receive(key, "Review text"))
    print("t=7 ", inbox.receive(key, "Review text"))
    if conflict:
        print("t=8 ", inbox.receive(key, "Different reply"))
        print("t=9 ", inbox.receive(key, "Review text"))
        print("Held results:", len(inbox.conflicts), "| available:", len(inbox.results))
        inbox.reconcile(key, "Review text")
        print("t=10 Explicit decision: keep original for review")
    print(f"Simulated sends: {sends} | results: {len(inbox.results)}")


def nonnegative(*values):
    if any(not isfinite(x) or x < 0 for x in values):
        raise ValueError("Use finite, nonnegative measurements.")


@dataclass(frozen=True)
class Interval:
    hours: float
    start_uah: int
    end_uah: int
    wake_minutes: float
    energy_nwh: tuple[int, int] | None = None

    def summarize(self):
        nonnegative(self.hours, self.start_uah, self.end_uah, self.wake_minutes)
        if self.hours == 0 or self.wake_minutes > self.hours * 60:
            raise ValueError("Invalid duration for a single wake lock.")
        if self.end_uah > self.start_uah:
            raise ValueError("Charge increased. Check the discharge interval.")
        charge_mah = (self.start_uah - self.end_uah) / 1000
        energy_wh = None
        if self.energy_nwh is not None:
            start, end = self.energy_nwh
            nonnegative(start, end)
            if end > start:
                raise ValueError("Energy increased. Check the discharge interval.")
            energy_wh = (start - end) / 1_000_000_000
        return charge_mah, charge_mah / self.hours, energy_wh


def battery():
    for label, minutes in [("A", 18), ("B", 4)]:
        sample = Interval(2, 3_000_000, 2_976_000, minutes)
        charge, current, energy = sample.summarize()
        value = "unknown" if energy is None else f"{energy:g} Wh"
        print(f"{label} | lock: {minutes} min | charge: {charge:g} mAh | "
              f"mean discharge current: {current:g} mA | energy: {value}")


@dataclass(frozen=True)
class Job:
    name: str
    peak_gib: int
    workspace: str = ""
    device: str = ""
    read_only: bool = False


def schedule(jobs, free_gib, margin_gib):
    """Plan one wave on one volume, in input order. Reserve only admitted jobs."""
    nonnegative(free_gib, margin_gib)
    workspaces, devices = set(), set()
    for job in jobs:
        nonnegative(job.peak_gib)
        if job.read_only and job.peak_gib:
            raise ValueError("Read-only jobs must have zero disk reservation.")
        if job.workspace and job.workspace in workspaces:
            reason = "WAIT: workspace busy"
        elif job.device and job.device in devices:
            reason = "WAIT: device busy"
        elif not job.read_only and free_gib - job.peak_gib < margin_gib:
            reason = "WAIT: disk margin"
        else:
            free_gib -= job.peak_gib
            if job.workspace:
                workspaces.add(job.workspace)
            if job.device:
                devices.add(job.device)
            reason = "ADMIT"
        yield job.name, reason, free_gib


def capacity(free):
    jobs = [
        Job("package", 8, "mobile"),
        Job("lint", 1, "mobile"),
        Job("watch test", 2, "wear", "watch"),
        Job("tile test", 2, "tiles", "watch"),
        Job("review existing report", 0, read_only=True),
    ]
    for name, decision, remaining in schedule(jobs, free, 30):
        print(f"{name:24} {decision:22} {remaining:g} GiB left after reservations")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["all", "recovery", "battery", "capacity"],
                        default="all", nargs="?")
    parser.add_argument("--free", type=int, default=40, help="simulated free GiB")
    parser.add_argument("--conflict", action="store_true", help="simulate a conflicting reply and reconciliation")
    args = parser.parse_args()
    if args.free < 0:
        parser.error("--free must be nonnegative")
    for name, run in [("recovery", lambda: recovery(args.conflict)), ("battery", battery),
                      ("capacity", lambda: capacity(args.free))]:
        if args.case in ("all", name):
            print(f"\n[{name}] synthetic inputs")
            run()


if __name__ == "__main__":
    main()
