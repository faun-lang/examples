"""Measure only while the rest of the machine is quiet.

Load averages lag by a minute and count the measurement itself, so this reads
/proc/stat: how much processor time went to anything else while a sample ran.
A sample that was disturbed is thrown away and taken again once the machine
has been quiet for a while."""

import os
import sys
import time
from pathlib import Path

# How many threads' worth of other work a sample can stand, anywhere on the
# machine: a desktop doing nothing much is under one. More than this slows a
# sample through the shared cache, memory and clock speed.
MACHINE_LIMIT = 1.5
# The same on the core a program is pinned to, both its threads together,
# where other work slows it directly.
CORE_LIMIT = 0.05
# /proc/stat counts in hundredths of a second, too coarse to judge a short
# sample by. The machine is watched for at least this long around each one,
# and given a few hundredths before it is called disturbed.
WATCH_SECONDS = 0.5
SLACK_SECONDS = 0.05

WINDOW_SECONDS = 2
QUIET_WINDOWS = 5
TICKS = os.sysconf("SC_CLK_TCK")


def busy_seconds(stat, cpus=None):
    """The seconds of work in /proc/stat's text, on `cpus` or on every one."""
    names = {"cpu"} if cpus is None else {f"cpu{cpu}" for cpu in cpus}
    total = 0
    for line in stat.splitlines():
        name, *fields = line.split()
        if name in names:
            # user, nice, system, idle, iowait, irq, softirq, steal
            ticks = [int(field) for field in fields[:8]]
            total += sum(ticks) - ticks[3] - ticks[4]
    return total / TICKS


def core_of(cpu):
    """Every thread of `cpu`'s core, itself among them."""
    path = f"/sys/devices/system/cpu/cpu{cpu}/topology/thread_siblings_list"
    threads = set()
    for part in Path(path).read_text().strip().split(","):
        first, _, last = part.partition("-")
        threads |= set(range(int(first), int(last or first) + 1))
    return threads


def last_core():
    """The first thread of the last core. Desktops and interrupts settle on
    the first few cores, so the last is the likeliest to be idle."""
    return max(min(core_of(cpu)) for cpu in os.sched_getaffinity(0))


def disturbed(elapsed, machine, core):
    """Whether others' seconds of work, on the machine and on the core, were
    too many for a sample of `elapsed` seconds."""
    return (
        machine > MACHINE_LIMIT * elapsed + SLACK_SECONDS
        or core > CORE_LIMIT * elapsed + SLACK_SECONDS
    )


class Activity:
    """What the machine does from here on, on `cpu`'s core and altogether."""

    def __init__(self, cpu=None):
        self.core = set() if cpu is None else core_of(cpu)
        self.start = time.monotonic()
        self.before = Path("/proc/stat").read_text()

    def others(self, own_seconds=0.0):
        """The threads' worth of work that was not the sample's own, which
        took `own_seconds`, on the machine and on the core, and whether it was
        enough to disturb it."""
        elapsed = time.monotonic() - self.start
        after = Path("/proc/stat").read_text()

        def used(cpus=None):
            spent = busy_seconds(after, cpus) - busy_seconds(self.before, cpus)
            return max(0.0, spent - own_seconds)

        machine, core = used(), used(self.core)
        return machine / elapsed, core / elapsed, disturbed(elapsed, machine, core)


class Guard:
    """Takes samples, waiting up to `patience` seconds in all for quiet, or
    taking them however busy the machine is where that is None."""

    def __init__(self, patience):
        self.patience = patience
        self.waited = 0.0
        self.discarded = 0
        self.said = float("-inf")

    def wait(self, cpu=None):
        """Return once the machine has been quiet for a while."""
        if self.patience is None:
            return
        quiet = 0
        while quiet < QUIET_WINDOWS:
            if self.waited >= self.patience:
                raise SystemExit(
                    f"gave up after waiting {self.waited / 3600:.1f} hours for a "
                    "quiet machine. The samples taken are kept: run "
                    "again to go on from there"
                )
            activity = Activity(cpu)
            time.sleep(WINDOW_SECONDS)
            others, core, noisy = activity.others()
            self.waited += WINDOW_SECONDS
            quiet = 0 if noisy else quiet + 1
            if noisy and time.monotonic() - self.said > 60:
                self.said = time.monotonic()
                print(
                    f"waiting for quiet: {others:.1f} threads busy, "
                    f"{core:.2f} on the core to use",
                    file=sys.stderr,
                    flush=True,
                )

    def sample(self, take, cpu=None):
        """What `take` measured, taken again until nothing disturbed it."""
        while True:
            activity = Activity(cpu)
            taken = take()
            time.sleep(max(0.0, activity.start + WATCH_SECONDS - time.monotonic()))
            others, _, noisy = activity.others(taken["cpu_ns"] / 1e9)
            taken["others"] = round(others, 2)
            if self.patience is None or not noisy:
                return taken
            self.discarded += 1
            self.wait(cpu)
