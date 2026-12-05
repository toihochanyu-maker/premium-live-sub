"""Evaluate JSONL events: id, stage (audio/asr/translated/render), t_ms.
Each id is a reference segment; render events may include text.
No device integration or production telemetry in this tool.
"""
import json, sys, math
from collections import defaultdict

def evaluate(events):
    segments = defaultdict(lambda: defaultdict(list))
    for e in events:
        segments[e["id"]][e["stage"]].append(e)
    latencies = []
    missing = dict(asr=0, translated=0, render=0)
    duplicate = 0
    renders = []
    for sid, stages in segments.items():
        if not stages["audio"]:
            continue
        start = min(e["t_ms"] for e in stages["audio"])
        for stage in missing:
            missing[stage] += not stages[stage]
        duplicate += max(0, len(stages["translated"])-1)
        if stages["render"]:
            first = min(e["t_ms"] for e in stages["render"])
            if first < start:
                raise ValueError("render precedes audio")
            latencies.append(first-start)
            renders.extend((e["t_ms"], sid) for e in stages["render"])
    renders.sort()
    short = sum(b[0]-a[0]<1000 and a[1]!=b[1] for a,b in zip(renders,renders[1:]))
    latencies.sort()
    return {"reference_segments":sum(bool(s["audio"]) for s in segments.values()),
            "missing":missing,"extra_translation_events":duplicate,
            "short_display_intervals":short,
            "p95_ms":latencies[math.ceil(.95*len(latencies))-1] if latencies else None}

def self_test():
    e=[dict(id=1,stage=s,t_ms=t) for s,t in zip(["audio","asr","translated","render"],[0,100,200,300])]
    e += [dict(id=2,stage="audio",t_ms=500)]
    r=evaluate(e)
    assert r["missing"]==dict(asr=1,translated=1,render=1)
    assert r["p95_ms"]==300
    assert evaluate([])["p95_ms"] is None
    print("self-test passed")

if __name__=="__main__":
    if sys.argv[1:]==["--self-test"]: self_test()
    else:
        with open(sys.argv[1],encoding="utf-8") as f:
            print(json.dumps(evaluate(json.loads(l) for l in f if l.strip()),indent=2))
