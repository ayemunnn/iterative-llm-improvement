import math
from collections import Counter
from statistics import mean

from .common import rng
from .policy import key, probs
from .verify import correct, parse


def evaluate(policy, rows):
    predictions = []
    for r in rows:
        p = probs(policy[key(r)])
        answer = r["answer"]
        choice = str(max(range(10), key=p.__getitem__))
        predictions.append(
            dict(
                id=r["id"],
                answer=answer,
                prediction=choice,
                difficulty=r["difficulty"],
                correct=correct(choice, answer),
                probability=p[int(answer)],
            )
        )
    return predictions


def metrics(rows, predictions):
    by_id = {p["id"]: p for p in predictions}
    if len(by_id) != len(predictions) or by_id.keys() - {r["id"] for r in rows}:
        raise ValueError("Duplicate or unknown prediction")
    hits = Counter()
    counts = Counter()
    valid = 0
    for r in rows:
        s = by_id.get(r["id"], {}).get("prediction")
        valid += parse(s) is not None
        counts[r["difficulty"]] += 1
        hits[r["difficulty"]] += correct(s, r["answer"])
    return dict(
        n=len(rows),
        missing=len(rows) - len(by_id),
        validity=valid / len(rows),
        accuracy=sum(hits.values()) / len(rows),
        by_difficulty={k: hits[k] / n for k, n in counts.items()},
        nll=mean(-math.log(max(p["probability"], 1e-300)) for p in predictions)
        if len(predictions) == len(rows)
        else None,
    )


def paired(left, right, repeats):
    """Bootstrap items after averaging the paired differences over shared seeds."""
    ids = [x["id"] for x in left[0]]
    if not ids or len(set(ids)) != len(ids) or len(left) != len(right):
        raise ValueError("Invalid paired samples")
    if any([x["id"] for x in arm] != ids for arm in left + right):
        raise ValueError("Unaligned item IDs")
    diffs = [
        mean(a[i]["correct"] - b[i]["correct"] for a, b in zip(left, right, strict=True))
        for i in range(len(ids))
    ]
    g = rng("bootstrap", repeats, len(ids))
    draws = sorted(sum(g.choices(diffs, k=len(ids))) / len(ids) for _ in range(repeats))
    return [mean(diffs), draws[int(0.025 * repeats)], draws[int(0.975 * repeats)]]
