"""Summarize Chromehounds timings without emitting player IDs or URLs."""
import argparse
import re
import statistics
from collections import defaultdict
from pathlib import Path


def summarize(lines):
    pending = None
    deleted = globe = None
    trial = False
    requests = defaultdict(list)
    for line in lines:
        stamp, _, message = line.partition(" ")
        if not stamp.isdigit():
            continue
        now = int(stamp)
        if message.strip().endswith(" XSessionLeave"):
            pending = now
            trial = False
            deleted = globe = None
        elif "CH match session deleted after reporting" in message and pending is not None:
            deleted = now
        elif "CH trial return delay 1 of 2" in message:
            pending = now
            deleted = globe = None
            trial = True
        elif pending is not None and globe is None and (
                r"\mapdata\map\m99_025)" in message or
                "CH garage native=true" in message and "globe=true" in message):
            globe = now
        elif message.strip().endswith(" XSessionJoin"):
            if pending is not None and globe is not None and pending <= globe <= now:
                if deleted is not None and pending <= deleted <= globe:
                    yield (f"Match leave to join {now-pending} ms "
                           f"(delete {deleted-pending}, delete to globe {globe-deleted}, "
                           f"globe to join {now-globe} ms)")
                elif trial:
                    yield (f"Trial first delay to join {now-pending} ms "
                           f"(globe to join {now-globe} ms)")
            pending = deleted = globe = None
            trial = False
        elif "CH http " in message:
            values = dict(re.findall(r"(\w+)=([\w.-]+)", message))
            if values.get("result") != "0":
                continue
            try:
                ms = float(values["total_ms"])
                kind = "new" if int(values["new_connections"]) else "reused"
            except (KeyError, ValueError):
                continue
            requests[kind].append(ms)
    for kind, samples in sorted(requests.items()):
        yield (f"HTTP {kind} connection, {len(samples)} transfers, "
               f"median {statistics.median(samples):.1f} ms")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    with parser.parse_args().log.open(encoding="utf-8", errors="replace") as log:
        for summary in summarize(log):
            print(summary)
