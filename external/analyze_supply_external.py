#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyze_supply_external.py — 外协样品实测一键汇总（E-J1/E-J2）。

用法: python analyze_supply_external.py external/data.csv
EXTERNAL_NOT_RUN：数据未到时打印状态并退出码 2。
"""
import csv
import os
import sys
from collections import defaultdict


def main(argv=None):
    argv = argv or sys.argv[1:]
    if not argv:
        print("（EXTERNAL_NOT_RUN：样品实测数据未到）")
        return 2
    with open(argv[0], encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    by = defaultdict(list)
    for r in rows:
        try:
            by[(r["product"], r["test"])].append(float(r["value"]))
        except (KeyError, ValueError):
            continue
    for (prod, test), vals in sorted(by.items()):
        m = sum(vals) / len(vals)
        print("%-12s %-26s mean=%.3f (n=%d)" % (prod, test, m, len(vals)))
        if test == "hot_drift" and m > 2.0:
            print("      ! E-J2: 45C 漂移 > 2x 常温 -> 可接受阈超")
    return 0


if __name__ == "__main__":
    sys.exit(main())
