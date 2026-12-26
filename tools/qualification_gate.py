#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""qualification_gate.py — 车规传感器资格证据门（实施方案 §5.3）。

原仓只做"三硬约束"（重量/功耗/交期）台账，那是**可及性**审计。
文档要求升级为**车规资格证据表**：规格漂亮不等于能上车。核心纪律三条：

  1. 每个产品 × 16 个维度必须有一行。没有信息就写 `UNKNOWN`，
     **禁止留空**——留空会被下游读成"这项没要求"，比写 UNKNOWN 危险得多。
  2. 证据分级：`E1` 第三方独立实测/认证报告（含报告编号）、
     `E2` 厂商官方公开声称、`E3` 二手转述、`UNKNOWN` 无信息。
     **只有 E1 计入资格**：厂商页面写 IP67 不叫资格，叫声称。
  3. 判定只有三种：`QUALIFIED`（16 维全 E1）、
     `CLAIM_ONLY`（有声称但无独立证据）、`INSUFFICIENT_EVIDENCE`（存在 UNKNOWN）。

用法：python tools/qualification_gate.py [--csv path]
退出码：结构违规 1，仅证据不足 0（证据不足是**结论**，不是错误）。
"""
from __future__ import annotations
import argparse
import csv
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_CSV = os.path.join(ROOT, "ledger", "automotive_qualification.csv")

DIMENSIONS = (
    "range_reflectivity", "fov", "angular_resolution", "frame_rate", "latency_ms",
    "pointcloud_completeness", "sunlight_performance", "rain_fog_dust", "temperature",
    "vibration_shock", "ip_rating", "emc", "lifetime_hours", "change_control",
    "functional_safety_docs", "data_license",
)
GRADES = ("E1", "E2", "E3", "UNKNOWN")


def load(path):
    with open(path, encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def audit(rows):
    problems = []
    by_product = defaultdict(dict)
    for i, r in enumerate(rows, 2):
        key = (r["vendor"], r["product"])
        dim = r["dimension"]
        if dim not in DIMENSIONS:
            problems.append("第%d行：未知维度 %r（不在 16 维清单内，不得自行加项）" % (i, dim))
            continue
        if dim in by_product[key]:
            problems.append("重复行：%s %s %s" % (key, dim, ""))
            continue
        by_product[key][dim] = r
        for col in ("vendor", "product", "dimension", "value", "evidence_grade"):
            if not (r.get(col) or "").strip():
                problems.append("第%d行 %s/%s：%s 留空（缺证据必须写 UNKNOWN）"
                                % (i, key[0], key[1], col))
        g = (r.get("evidence_grade") or "").strip()
        if g not in GRADES:
            problems.append("第%d行：证据等级 %r 非法（可用 %s）" % (i, g, GRADES))
        if g == "UNKNOWN" and (r.get("value") or "").strip() != "UNKNOWN":
            problems.append("第%d行：等级 UNKNOWN 但 value 写了实测值——自相矛盾" % i)
        if g == "E1" and not (r.get("source") or "").strip():
            problems.append("第%d行：E1 必须带第三方报告出处，否则降级" % i)

    verdicts = {}
    for key, dims in by_product.items():
        missing = [d for d in DIMENSIONS if d not in dims]
        if missing:
            problems.append("%s %s 缺维度行: %s" % (key[0], key[1], missing))
            continue
        grades = {d: dims[d]["evidence_grade"].strip() for d in DIMENSIONS}
        unknown = [d for d, g in grades.items() if g == "UNKNOWN"]
        e1 = [d for d, g in grades.items() if g == "E1"]
        if unknown:
            verdict = "INSUFFICIENT_EVIDENCE"
            why = "%d/16 维无证据" % len(unknown)
        elif len(e1) == len(DIMENSIONS):
            verdict = "QUALIFIED"
            why = "16/16 维有第三方实测或认证证据"
        else:
            verdict = "CLAIM_ONLY"
            why = "存在声称但缺独立证据（E1 仅 %d 维）" % len(e1)
        verdicts[key] = {"verdict": verdict, "why": why,
                         "e1_count": len(e1), "unknown_count": len(unknown)}
    return verdicts, problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=DEFAULT_CSV)
    a = ap.parse_args()
    rows = load(a.csv)
    verdicts, problems = audit(rows)

    for (vendor, product), v in sorted(verdicts.items()):
        print("   %-8s %-10s %-22s %s" % (vendor, product, v["verdict"], v["why"]))
    for p in problems:
        print("   [FAIL]", p)

    # 本表存在的主要意义：证明"公开规格"远不够格谈车规资格
    qual = [k for k, v in verdicts.items() if v["verdict"] == "QUALIFIED"]
    print("\n   覆盖产品 %d 个；判定 QUALIFIED 的 %d 个" % (len(verdicts), len(qual)))
    if problems:
        return 1
    print("   资格门 = 结构合规。注意：QUALIFIED 需要 16 维全 E1，"
          "E2（厂商页面声称）一律不计入资格。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
