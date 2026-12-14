"""Small conditional categorical policy, with one output token per digit."""

import math
from collections import Counter

from .common import rng
from .verify import preference


def key(row):
    return f"{row['family']}:{row['a'] % 10}:{row['b'] % 10}"


def initialize(seed):
    g = rng("init", seed)
    return {
        f"{op}:{a}:{b}": [g.gauss(0, 0.16) for _ in range(10)]
        for op in ("sum", "difference")
        for a in range(10)
        for b in range(10)
    }


def probs(logits):
    m = max(logits)
    w = [math.exp(x - m) for x in logits]
    total = sum(w)
    return [x / total for x in w]


def sample(policy, rows, seed, rd, k):
    g = rng("sample", seed, rd)
    return [g.choices("0123456789", weights=probs(policy[key(row)]), k=k) for row in rows]


def vote(pool):
    """Self-consistency proxy. No reference answer is available here."""
    counts = Counter(pool)
    if len(counts) < 2:
        return None, "too_few_distinct"
    (top, n), (_, next_n) = counts.most_common(2)
    if n == next_n:
        return None, "vote_tie"
    return (top, min(counts, key=counts.get)), "accepted"


def select(rows, pools, use_vote):
    log = []
    pairs = []
    for row, pool in zip(rows, pools, strict=True):
        pair, reason = vote(pool) if use_vote else preference(pool, row["answer"])
        if pair:
            pairs.append((key(row), int(pair[0]), int(pair[1])))
        log.append({"id": row["id"], "pool": pool, "pair": pair, "reason": reason})
    return log, pairs


def margin(w, ref, i, j, beta):
    # Log normalizers cancel in each difference of two log probabilities.
    return beta * ((w[i] - w[j]) - (ref[i] - ref[j]))


def loss(z):
    return max(-z, 0) + math.log1p(math.exp(-abs(z)))


def update(w, ref, i, j, beta, lr):
    if i == j:
        raise ValueError("Identical preference")
    z = margin(w, ref, i, j, beta)
    delta = lr * beta * math.exp(-loss(-z))
    w[i] += delta
    w[j] -= delta
    return loss(z)


def train(previous, base, pairs, c, seed, rd):
    if not pairs:
        raise ValueError("No valid pairs. Cannot meet matched update budget.")
    policy = {k: v.copy() for k, v in previous.items()}
    g = rng("train", seed, rd)
    order = []
    losses = []
    for _ in range(c["steps"]):
        if not order:
            order = pairs.copy()
            g.shuffle(order)
        state, i, j = order.pop()
        losses.append(update(policy[state], base[state], i, j, c["beta"], c["lr"]))
    return policy, sum(losses) / len(losses)
