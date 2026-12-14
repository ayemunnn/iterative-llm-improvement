"""Exact answer grammar. No expression interpretation or float tolerances."""

import re
from fractions import Fraction

NUMBER = re.compile(r"[+-]?(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,8}|/[1-9][0-9]{0,11})?")


def parse(value):
    if not isinstance(value, str) or len(value) > 32 or not NUMBER.fullmatch(value):
        return None
    return Fraction(value)


def correct(value, answer):
    expected = parse(answer)
    if expected is None:
        raise ValueError("Invalid reference")
    return parse(value) == expected


def preference(candidates, answer):
    """Choose first valid positive and negative. Ignore duplicates and malformed text."""
    pos, neg = [], []
    seen = set()
    for s in candidates:
        v = parse(s)
        if v is None or v in seen:
            continue
        seen.add(v)
        (pos if correct(s, answer) else neg).append(s)
    if len(seen) < 2:
        return None, "too_few_distinct"
    if not pos:
        return None, "no_correct"
    if not neg:
        return None, "no_negative"
    return (pos[0], neg[0]), "accepted"
