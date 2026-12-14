"""Shared deterministic serialization and configuration checks."""

import hashlib
import json
import math
import os
import random
import tempfile
from pathlib import Path

SPLITS = ("train", "validation", "test", "challenge")


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(obj):
    return hashlib.sha256(encode(obj).encode()).hexdigest()


def rng(*parts):
    return random.Random(int(digest(parts), 16))


def atomic(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, path)


def save(path, obj):
    atomic(path, encode(obj) + "\n")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def config(path):
    # JSON is a subset of YAML 1.2. Accept only the machine-readable subset.
    c = read(path)
    fields = set("mode task data_seed seeds sizes k steps beta lr bootstrap".split())
    if c.get("mode") == "main":
        fields.update(["model", "revision"])
    if set(c) != fields or c["mode"] not in ("smoke", "cpu", "main"):
        raise ValueError("Unexpected configuration keys or mode")
    if c["task"] != ("exact" if c["mode"] == "main" else "digit"):
        raise ValueError("Wrong task for mode")
    if not isinstance(c["seeds"], list) or not c["seeds"] or len(c["seeds"]) > 20:
        raise ValueError("Provide 1–20 seeds")
    if set(c["sizes"]) != set(SPLITS):
        raise ValueError("Expected four named splits")
    for v in [
        *c["seeds"],
        c["data_seed"],
        *c["sizes"].values(),
        c["k"],
        c["steps"],
        c["bootstrap"],
    ]:
        if type(v) is not int or not 1 <= v <= 1000000:
            raise ValueError("Expected bounded positive integers")
    if (
        len(set(c["seeds"])) != len(c["seeds"])
        or max(c["sizes"].values()) > 10000
        or not 2 <= c["k"] <= 32
    ):
        raise ValueError("Check seeds, sizes and candidate count")
    for x in (c["lr"], c["beta"]):
        if type(x) not in (int, float) or not math.isfinite(x) or not 0 < x <= 10:
            raise ValueError("Invalid learning rate or beta")
    return c
