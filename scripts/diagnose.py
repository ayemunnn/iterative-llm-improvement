"""Post hoc coverage and uncertainty checks using the recorded CPU run."""

import json
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

from rsi.common import read, rng
from rsi.data import split
from rsi.policy import key

out = Path(sys.argv[1])
c = read(out / "manifest.json")["identity"]["config"]
train = split(c, "train")
test = read(out / "test.json")
states = {key(r): int(r["answer"]) for r in train}
groups = defaultdict(list)
coverage = []
for seed in c["seeds"]:
    d = out / str(seed)
    scores = read(d / "test.json")
    for r, a, b in zip(
        test, scores["B3.2"]["predictions"], scores["B4.2"]["predictions"], strict=True
    ):
        assert r["id"] == a["id"] == b["id"]
        groups[key(r)].append(a["correct"] - b["correct"])
    before = read(d / "B3.1.json")["payload"]["policy"]
    wrong = {k for k, y in states.items() if before[k].index(max(before[k])) != y}
    for arm in ("B3", "B4"):
        payload = read(d / (arm + ".2.json"))["payload"]
        pairs = [key(r) for r, x in zip(train, payload["log"], strict=True) if x["pair"]]
        g = rng("train", seed, 2)
        assert len(pairs) >= c["steps"]
        g.shuffle(pairs)
        used = pairs[-c["steps"] :]
        changed = {k for k in states if before[k] != payload["policy"][k]}
        assert set(used) == changed
        coverage.append(
            dict(
                seed=seed,
                arm=arm,
                wrong_before=len(wrong),
                updates_on_wrong=sum(k in wrong for k in used),
                unique_wrong_updated=len(changed & wrong),
                unique_states_updated=len(changed),
            )
        )
g = rng("posthoc-cluster-bootstrap")
values = [(sum(v), len(v)) for v in groups.values()]
draws = []
for _ in range(5000):
    sample = g.choices(values, k=len(values))
    draws.append(sum(x for x, _ in sample) / sum(n for _, n in sample))
draws.sort()
print(
    json.dumps(
        dict(
            coverage=coverage,
            train_states=len(states),
            test_states=len(groups),
            unseen_test_states=len(groups.keys() - states.keys()),
            cluster_interval=[draws[125], draws[4875]],
            average_updates_on_wrong={
                a: mean(v["updates_on_wrong"] for v in coverage if v["arm"] == a)
                for a in ["B3", "B4"]
            },
        ),
        indent=2,
    )
)
