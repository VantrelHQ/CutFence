"""Strict data-only edit contracts for aligned renders."""

import json
import re
from fractions import Fraction

import numpy as np


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate key in edit plan")
    return obj


def positive(value):
    return type(value) is int and value > 0


def parse_plan(path, w, h, n, rate, window):
    data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(data, dict) or set(data) != {
        "version",
        "width",
        "height",
        "frames",
        "fps",
        "edits",
    }:
        raise ValueError("Invalid plan keys")
    if (
        not all(positive(data[k]) for k in ("version", "width", "height", "frames"))
        or data["version"] != 1
    ):
        raise ValueError("Invalid dimensions or plan version")
    if not isinstance(data["fps"], str) or (
        data["width"],
        data["height"],
        data["frames"],
        Fraction(data["fps"]),
    ) != (w, h, n, rate):
        raise ValueError("Render does not match the plan geometry or timing")
    if not isinstance(data["edits"], list) or not data["edits"]:
        raise ValueError("Specify at least one edit")
    rules = []
    boxes = []
    names = set()
    for entry in data["edits"]:
        if not isinstance(entry, dict) or set(entry) != {
            "name",
            "window",
            "min_pixels",
            "min_frames",
        }:
            raise ValueError("Invalid edit keys")
        name = entry["name"]
        if (
            not isinstance(name, str)
            or not re.fullmatch(r"[a-zA-Z0-9._-]{1,64}", name)
            or name in names
        ):
            raise ValueError("Invalid or duplicate edit name")
        names.add(name)
        if not isinstance(entry["window"], str) or not entry["window"]:
            raise ValueError("Window must be a string")
        a, b, x, y, width, height = window(entry["window"], w, h, n)
        pixels, frames = entry["min_pixels"], entry["min_frames"]
        if (
            not positive(pixels)
            or not positive(frames)
            or pixels > width * height
            or frames > b - a
        ):
            raise ValueError("Impossible minimum for " + name)
        for t0, t1, l, top, bw, bh in boxes:
            if (
                a < t1
                and t0 < b
                and x < l + bw
                and l < x + width
                and y < top + bh
                and top < y + height
            ):
                raise ValueError("Edits must be disjoint in space or time")
        rules.append(dict(entry, observed_frames=0))
        boxes.append((a, b, x, y, width, height))
    return boxes, rules


def observe(rules, boxes, i, diff):
    for rule, (start, end, x, y, w, h) in zip(rules, boxes):
        if (
            start <= i < end
            and np.count_nonzero(diff[y : y + h, x : x + w]) >= rule["min_pixels"]
        ):
            rule["observed_frames"] += 1
