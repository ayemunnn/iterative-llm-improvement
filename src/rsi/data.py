"""Generate split-local synthetic tasks without fetching any training data."""

import argparse
from fractions import Fraction
from pathlib import Path

from .common import SPLITS, atomic, config, digest, encode, rng, save


def make_row(task, a, b, kind, challenge):
    if task == "digit":
        symbol, value = ("+", a + b) if kind == 0 else ("-", a - b)
        family = "sum" if kind == 0 else "difference"
        question = f"Return only the nonnegative remainder of ({a} {symbol} {b}) modulo 10."
        answer = str(value % 10)
    else:
        if challenge:
            family = "affine_fraction"
            expr, value = f"({a} * 3 - {b}) / 7", Fraction(3 * a - b, 7)
        else:
            family, expr, value = [
                ("sum", f"{a} + {b}", a + b),
                ("difference", f"{a} - {b}", a - b),
                ("product", f"{a} * {b}", a * b),
                ("ratio", f"{a} / {b}", Fraction(a, b)),
            ][kind]
        question = f"Compute {expr}. Return only an integer or an exact fraction."
        answer = str(value)
    return {
        "id": digest(question)[:20],
        "a": a,
        "b": b,
        "family": family,
        "prompt": question,
        "answer": answer,
        "difficulty": "challenge" if challenge else ("two-digit" if a < 100 else "three-digit"),
    }


def split(c, name):
    if name not in SPLITS:
        raise ValueError(name)
    seed = c["data_seed"]
    g = rng("split", seed, name)
    rows = []
    seen = set()
    n = c["sizes"][name]
    for _ in range(100 * n):
        # Canonicalize operands even for noncommutative operations.
        bounds = (10, 100) if len(rows) % 2 == 0 else (100, 1000)
        a, b = sorted(g.sample(range(*bounds), 2), reverse=True)
        if (a, b) in seen:
            continue
        reserved = (a % 10 + 3 * (b % 10)) % 5 == 0
        if c["task"] == "digit" and reserved != (name == "challenge"):
            continue
        # Fixed independent partition, so changing another split's size has no effect.
        bucket = int(digest([seed, a, b])[:8], 16) % 10
        target = (
            "train"
            if bucket < 6
            else "validation"
            if bucket < 8
            else "test"
            if bucket == 8
            else "challenge"
        )
        if c["task"] == "digit":
            target = (
                "challenge"
                if reserved
                else ("train" if bucket < 6 else "validation" if bucket < 8 else "test")
            )
        if target != name:
            continue
        seen.add((a, b))
        kind = g.randrange(2 if c["task"] == "digit" else 4)
        rows.append(make_row(c["task"], a, b, kind, name == "challenge"))
        if len(rows) == n:
            return rows
    raise ValueError(f"Insufficient distinct operands for {name}. Reduce sample size.")


def disjoint(parts):
    ids = set()
    operands = set()
    for rows in parts.values():
        for row in rows:
            key = tuple(sorted([row["a"], row["b"]]))
            if row["id"] in ids or key in operands:
                raise ValueError("Duplicate prompt or operand pair")
            ids.add(row["id"])
            operands.add(key)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    c = config(args.config)
    parts = {name: split(c, name) for name in SPLITS[:2]}
    disjoint(parts)
    args.out.mkdir(parents=True, exist_ok=False)
    for name, rows in parts.items():
        atomic(args.out / (name + ".jsonl"), "".join(encode(r) + "\n" for r in rows))
    save(
        args.out / "manifest.json",
        {"config": c, "hashes": {k: digest(v) for k, v in parts.items()}},
    )
    print("Wrote training and validation only.", {k: len(v) for k, v in parts.items()})


if __name__ == "__main__":
    main()
