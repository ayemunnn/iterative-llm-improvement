"""CPU experiment. A committed round is an atomic, checksummed JSON record."""

import argparse
import platform
import subprocess
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from statistics import mean

from .common import SPLITS, config, digest, read, save
from .data import disjoint, split
from .evaluate import evaluate, metrics
from .policy import initialize, sample, select, train, vote

ARMS = ("B2", "B3", "B4", "B5")


def git_revision():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            cwd=Path(__file__).parent,
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=6,
        ).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def source_hash():
    return digest({p.name: p.read_text() for p in sorted(Path(__file__).parent.glob("*.py"))})


def budget(c):
    return {
        "per_two_round_arm_per_seed": {
            "training_prompts": c["sizes"]["train"] * 2,
            "candidate_slots": c["k"] * c["sizes"]["train"] * 2,
            "optimizer_steps": 2 * c["steps"],
        },
        "seeds": c["seeds"],
        "mode": c["mode"],
        "estimated_gpu_time": None,
    }


def stats(rows, pools, log):
    votes = [(vote(pool)[0], r["answer"], pool) for r, pool in zip(rows, pools, strict=True)]
    selected = [(pair, y) for pair, y, _ in votes if pair]
    comparable = [(pair, y) for pair, y, pool in votes if pair and y in pool]
    return dict(
        reasons=dict(Counter(x["reason"] for x in log)),
        slots=sum(map(len, pools)),
        sampled_accuracy=mean(pool.count(y) / len(pool) for _, y, pool in votes),
        unique_per_prompt=mean(len(set(p)) for p in pools),
        votes=len(selected),
        wrong_winners=sum(pair[0] != y for pair, y in selected),
        comparable=len(comparable),
        agree=sum(pair[0] == y for pair, y in comparable),
        vote_ties=sum(vote(p)[1] == "vote_tie" for p in pools),
    )


def record(path, expected, build):
    if path.exists():
        doc = read(path)
        if doc.get("lineage") != expected or doc.get("hash") != digest(doc["payload"]):
            raise ValueError(f"Invalid round or checkpoint lineage in {path}")
        return doc["payload"]
    payload = build()
    save(path, dict(lineage=expected, hash=digest(payload), payload=payload))
    return payload


def run(c, out, final=False):
    if c["mode"] == "main":
        raise ValueError(
            "Main mode supports data generation and dry-run only. No LLM backend installed."
        )
    out = Path(out)
    parts = {s: split(c, s) for s in SPLITS[:2]}
    disjoint(parts)
    meta = {
        "config": c,
        "data": {k: digest(v) for k, v in parts.items()},
        "source": source_hash(),
        "python": platform.python_version(),
        "machine": platform.machine(),
        "platform": platform.system(),
        "device": "cpu",
        "dependencies": "stdlib",
    }
    manifest = out / "manifest.json"
    if manifest.exists():
        if read(manifest)["identity"] != meta:
            raise ValueError(
                "Configuration, source, data or runtime changed. Use a fresh output directory."
            )
    else:
        if out.exists() and any(out.iterdir()):
            raise ValueError("Refusing to mix an existing folder with a new run")
        save(
            manifest,
            {
                "identity": meta,
                "run_id": c["mode"] + "-" + digest(meta)[:12],
                "utc": datetime.now(UTC).isoformat(),
                "git": git_revision(),
                "budget": budget(c),
            },
        )
    outputs = {}
    for seed in c["seeds"]:
        base = initialize(seed)
        d = out / str(seed)
        initial = record(d / "B0.json", {"base": digest(base)}, lambda base=base: base)
        if initial != base:
            raise ValueError("Initial checkpoint mismatch")
        policies = {"B0": base}
        train_rows = parts["train"]
        for arm in ARMS:
            previous = base
            for rd in range(1, 2 if arm == "B2" else 3):
                source = (
                    base
                    if arm == "B4"
                    else policies[f"B3.{rd - 1}"]
                    if arm == "B5" and rd > 1
                    else previous
                )
                label = f"{arm}.{rd}"
                lineage = {
                    "seed": seed,
                    "label": label,
                    "parent": digest(previous),
                    "generator": digest(source),
                    "reference": digest(base),
                    "run": digest(meta),
                }
                pools = sample(source, train_rows, seed, rd, c["k"])
                lineage["pools"] = digest(pools)

                def build(
                    previous=previous,
                    rd=rd,
                    arm=arm,
                    pools=pools,
                    seed=seed,
                    base=base,
                    train_rows=train_rows,
                ):
                    log, pairs = select(train_rows, pools, arm == "B5")
                    policy, loss = train(previous, base, pairs, c, seed, rd)
                    predictions = evaluate(policy, parts["validation"])
                    return dict(
                        policy=policy,
                        log=log,
                        steps=c["steps"],
                        loss=loss,
                        diagnostics=stats(train_rows, pools, log),
                        validation=metrics(parts["validation"], predictions),
                    )

                payload = record(d / (label + ".json"), lineage, build)
                previous = payload["policy"]
                policies[label] = previous
        outputs[seed] = policies
    if final:
        # No test/challenge generation occurs above this line.
        parts.update({s: split(c, s) for s in SPLITS[2:]})
        disjoint(parts)
        results = {}
        for name in SPLITS[1:]:
            rows = parts[name]
            save(out / (name + ".json"), rows)
            for seed, policies in outputs.items():
                scores = {}
                for label, policy in policies.items():
                    predictions = evaluate(policy, rows)
                    scores[label] = {
                        "predictions": predictions,
                        "metrics": metrics(rows, predictions),
                    }
                results[f"{seed}/{name}"] = digest(scores)
                save(out / str(seed) / (name + ".json"), scores)
        save(
            out / "evaluated.json",
            dict(
                results=results,
                run=read(manifest)["run_id"],
                hashes={k: digest(v) for k, v in parts.items()},
            ),
        )
    return read(manifest)["run_id"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--out", type=Path)
    p.add_argument("--final", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()
    c = config(a.config)
    if a.dry_run:
        print(budget(c))
        return
    if not a.out:
        p.error("Specify --out")
    try:
        print(run(c, a.out, a.final))
    except ValueError as exc:
        sys.exit(str(exc))


if __name__ == "__main__":
    main()
