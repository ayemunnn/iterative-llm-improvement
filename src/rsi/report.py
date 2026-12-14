"""Generate a Markdown report and a dependency-free SVG from measured results."""

import argparse
from pathlib import Path
from statistics import mean, stdev

from .common import atomic, digest, read, save
from .evaluate import paired

LABELS = ("B0", "B2.1", "B3.1", "B3.2", "B4.1", "B4.2", "B5.1", "B5.2")


def plot(summary):
    body = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 390" role="img">',
        "<title>CPU policy performance and candidate reward</title>",
        '<rect width="760" height="390" fill="white"/>',
        '<g font-family="sans-serif" font-size="13" fill="#17324c">',
    ]
    for panel, title in enumerate(
        ["Greedy test accuracy", "Correct sampled digits · training"]
    ):
        x = 52 + panel * 380
        body.append(f'<text x="{x}" y="30" font-size="17" font-weight="bold">{title}</text>')
        for i in range(5):
            y = 300 - 60 * i
            body.append(
                f'<path d="M{x} {y}h290" stroke="#d8e1e6"/><text x="{x - 39}" y="{y + 5}">{i * 25}%</text>'
            )
        for i, (arm, color) in enumerate(
            [("B3", "#036c74"), ("B4", "#b65e17"), ("B5", "#7344a5")]
        ):
            points = []
            if not panel:
                points.append((x, 300 - 240 * summary["test"]["B0"]["mean"]))
            for rd in (1, 2):
                label = f"{arm}.{rd}"
                value = (
                    summary["sampling"][label]["reward"]
                    if panel
                    else summary["test"][label]["mean"]
                )
                points.append((x + rd * 135, 300 - 240 * value))
            path = " ".join(f"{a},{b:.3f}" for a, b in points)
            dash = ["", "6 3", "2 4"][i] or "none"
            body.append(
                f'<polyline points="{path}" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}" fill="none"/>'
            )
            for a, b in points:
                body.append(
                    f'<circle cx="{a}" cy="{b:.3f}" r="{6 - i * 1.6}" fill="white" stroke="{color}" stroke-width="2"/>'
                )
        for i, t in enumerate(["Start", "Round 1", "Round 2"]):
            if i or not panel:
                body.append(f'<text x="{x + 135 * i}" y="326" text-anchor="middle">{t}</text>')
    body.append(
        '<text x="52" y="365" fill="#036c74">B3 · refreshed</text><text x="260" y="365" fill="#b65e17">B4 · frozen sampler</text><text x="500" y="365" fill="#7344a5">B5 · vote on B3 samples</text></g></svg>'
    )
    return "".join(body)


def report(out):
    meta = read(out / "manifest.json")
    c = meta["identity"]["config"]
    seeds = c["seeds"]
    finished = read(out / "evaluated.json")
    if finished["run"] != meta["run_id"]:
        raise ValueError("Evaluation ID mismatch")
    lines = [
        f"# Digit policy · {meta['run_id']}",
        "",
        f"CPU {c['mode']} run with seeds {seeds}. All percentages below describe a categorical model. No language model was used.",
        "",
        "![Policy accuracy and training reward](curves.svg)",
        "",
        "B3 and B5 share candidate pools. Their sampled rewards overlap exactly. Reward measures the fraction of sampled digits that match the answer before each update.",
        "",
    ]
    summary = {}
    all_scores = {}
    for name in ["validation", "test", "challenge"]:
        if digest(read(out / (name + ".json"))) != finished["hashes"][name]:
            raise ValueError("Dataset changed")
        scores = [read(out / str(s) / (name + ".json")) for s in seeds]
        if any(
            digest(v) != finished["results"][f"{seed}/{name}"]
            for seed, v in zip(seeds, scores, strict=True)
        ):
            raise ValueError("Predictions changed")
        all_scores[name] = scores
        table = summary[name] = {}
        lines.extend(
            [
                f"## {name.title()} · {c['sizes'][name]} items per seed",
                "",
                "| Model | Accuracy by seed | Mean | Seed SD | Mean negative log likelihood |",
                "|---|---|---:|---:|---:|",
            ]
        )
        for label in LABELS:
            ms = [v[label]["metrics"] for v in scores]
            acc = [m["accuracy"] for m in ms]
            table[label] = {"mean": mean(acc), "per_seed": ms}
            sd = f"{stdev(acc):.2%}" if len(acc) > 1 else "—"
            lines.append(
                f"| {label} | {', '.join(format(a, '.2%') for a in acc)} | {mean(acc):.2%} | {sd} | {mean(m['nll'] for m in ms):.4f} |"
            )
        lines.append("")
        if name == "validation":
            continue
        for x, y in [("B3.2", "B0"), ("B3.2", "B4.2"), ("B5.2", "B3.2")]:
            diff = paired(
                [v[x]["predictions"] for v in scores],
                [v[y]["predictions"] for v in scores],
                c["bootstrap"],
            )
            table[x + "-" + y] = diff
            lines.append(
                f"- {x} minus {y} in percentage points, {100 * diff[0]:+.2f} (95% paired item interval {100 * diff[1]:+.2f} to {100 * diff[2]:+.2f})."
            )
        lines.append("")
    summary["sampling"] = {}
    lines.extend(
        [
            "## Candidate audit across seeds",
            "",
            "| Round | Correct draws | Pairs / prompts | Unique per pool | Vote ties | Wrong vote winners / votes | Vote wins when gold present |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for label in LABELS[1:]:
        ds = [read(out / str(s) / (label + ".json"))["payload"]["diagnostics"] for s in seeds]
        reward = mean(v["sampled_accuracy"] for v in ds)
        summary["sampling"][label] = {"reward": reward, "per_seed": ds}

        def total(k, ds=ds):
            return sum(v[k] for v in ds)

        lines.append(
            f"| {label} | {reward:.2%} | {sum(v['reasons'].get('accepted', 0) for v in ds)} / {len(ds) * c['sizes']['train']} | {mean(v['unique_per_prompt'] for v in ds):.2f} | {total('vote_ties')} | {total('wrong_winners')} / {total('votes')} | {total('agree')} / {total('comparable')} |"
        )
    lines += ["", "## First success and failure in test order", ""]
    rows = read(out / "test.json")
    for match in (True, False):
        for r, b, p in zip(
            rows,
            all_scores["test"][0]["B0"]["predictions"],
            all_scores["test"][0]["B3.2"]["predictions"],
            strict=True,
        ):
            if p["correct"] == match:
                lines.append(
                    f"- Seed {seeds[0]}, {r['id']} · {r['prompt']} Expected {r['answer']}, baseline {b['prediction']}, B3.2 {p['prediction']}."
                )
                break
        else:
            lines.append(f"- No example with correct = {match} on seed {seeds[0]}.")
    save(out / "summary.json", summary)
    atomic(out / "curves.svg", plot(summary))
    atomic(out / "results.md", "\n".join(lines) + "\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-dir", required=True, type=Path)
    report(parser.parse_args().run_dir)
