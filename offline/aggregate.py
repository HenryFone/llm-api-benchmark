import math
import statistics
from collections import defaultdict


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        group = row["group"]
        if not isinstance(group, str) or not group.strip():
            raise ValueError("group")
        status = row["http_status"]
        if status is not None and (type(status) is not int or not 100 <= status <= 599):
            raise ValueError("http_status")
        duration = row.get("latency_s")
        if duration is not None and (
            type(duration) not in (int, float)
            or not math.isfinite(duration)
            or duration < 0
        ):
            raise ValueError("latency_s")
        reached = status is not None and 200 <= status < 300
        completed = reached and row.get("completed") is True and not row.get("error")
        groups[group].append((reached, completed, duration))

    report = []
    for group, records in sorted(groups.items()):
        ok = [t for _, done, t in records if done and t is not None]
        total = len(records)
        done_count = sum(done for _, done, _ in records)
        report.append({
            "group": group,
            "requests": total,
            "http_2xx": sum(reached for reached, _, _ in records),
            "completed": done_count,
            "completion_rate": done_count / total,
            "timed_completions": len(ok),
            "median_s": statistics.median(ok) if ok else None,
        })
    return report


if __name__ == "__main__":
    import json
    from pathlib import Path
    fixture = Path(__file__).with_name("synthetic.json")
    print(json.dumps(summarize(json.loads(fixture.read_text(encoding="utf-8"))), indent=2))
