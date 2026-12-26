#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ddl_gate.py — 尽调函（Due Diligence Letter）覆盖门。

只回答一个问题：**E1 行动表里那三项"文件审查类"取证，是否每一项都落到了一份
可发出的具体请求上？** 而不是停留在"应该去要资料"。

刻意设计成**不奖励写函**：
  · 函件状态只有 `DRAFT` / `SENT` / `RECEIVED`。本仓当前全是 `DRAFT`（没有发出过）。
  · 本门**从不**因为存在 DRAFT 而给资格加分——资格只由
    `ledger/automotive_qualification.csv` 里出现 E1 行决定（见 qualification_gate.py）。
  · 只有 `RECEIVED` 且带 `evidence_ref`（收到件的仓内路径或文档编号）的行，
    才允许被人工据此把台账某维改成 E1；本门会检查这种行有没有真的附证据。
"""
from __future__ import annotations
import argparse
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQ = os.path.join(ROOT, "ledger", "ddl_requests.csv")
ACTIONS = os.path.join(ROOT, "ledger", "e1_actions.csv")

DOC_DIMENSIONS = ("change_control", "functional_safety_docs", "data_license")
STATUSES = ("DRAFT", "SENT", "RECEIVED", "REFUSED")


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def check(reqs, actions):
    problems = []
    vendors = sorted({a["dimension"] for a in actions}) if actions else []
    by_dim = {}
    for r in reqs:
        by_dim.setdefault(r["e1_dimension"], []).append(r)
        st = r["status"].strip().upper()
        if st not in STATUSES:
            problems.append("%s/%s: 状态 %r 非法（可用 %s）"
                            % (r["vendor"], r["item"], r["status"], STATUSES))
        if st == "RECEIVED" and not r.get("evidence_ref", "").strip():
            problems.append("%s/%s: 标记 RECEIVED 却没附 evidence_ref —— "
                            "没有可复核出处的收到件不算证据" % (r["vendor"], r["item"]))
        if st in ("DRAFT", "SENT") and r.get("evidence_ref", "").strip():
            problems.append("%s/%s: 尚未收到却填了 evidence_ref（自相矛盾）"
                            % (r["vendor"], r["item"]))
    for d in DOC_DIMENSIONS:
        if d not in by_dim:
            problems.append("文件审查维度 %s 没有任何一条请求（E1 行动表要求它闭环）" % d)
        elif not any(r["vendor"].strip() for r in by_dim[d]):
            problems.append("维度 %s 的请求缺 vendor，发不出去" % d)
    # 行动表里的每个文件类维度都必须出现在请求表里
    for a in actions:
        if a["dimension"] in DOC_DIMENSIONS and a["dimension"] not in by_dim:
            problems.append("e1_actions 有 %s，但请求表没落地" % a["dimension"])
    return problems, vendors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true", help="有 DRAFT 即视为未闭环")
    a = ap.parse_args()
    reqs, actions = load(REQ), load(ACTIONS)
    problems, _v = check(reqs, actions)
    for p in problems:
        print("   [X] %s" % p)
    n_draft = sum(1 for r in reqs if r["status"].strip().upper() == "DRAFT")
    n_recv = sum(1 for r in reqs if r["status"].strip().upper() == "RECEIVED")
    print("   请求条数 = %d ｜ DRAFT = %d ｜ RECEIVED = %d" % (len(reqs), n_draft, n_recv))
    if a.strict and n_recv < len(reqs):
        print("   [X] --strict：仍有 %d 条未收到，取证未闭环" % (len(reqs) - n_recv))
        return 1
    if problems:
        return 1
    print("   [OK] 文件审查三项均已落到具体请求；注意 DRAFT 不计入资格（只有 E1 计入）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
