#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""supply_chain_audit.py — 微小型 LiDAR/深度相机供应链可及性审计器。

来源：garden-feasibility cases 05，路线 R4（只审计不选型）。
立项书三硬约束（洞穴跳跃机器人挂载）：**≤50 g、<5 W、能真实交付**。

预注册判据（冻结）：
  J1  负对照：三约束全满足 + 来源齐备的条目判 PASS。
  J2  重量 > 50 g 或功耗 >= 5 W -> 约束违规（不得进候选清单）。
  J3  lead time / 小批量价格缺登记 -> UNVERIFIED（可及性未证实，不得当「能交付」）。
  J4  厂商自报的客户使用证据分级：E2（真实机器人客户）> E1（声称）> E0（无）；
      汇总只允许 E1/E2 条目，E0 显式排除。
"""

import argparse
import csv
import os
import sys

REQUIRED = ["vendor", "product", "weight_g", "power_w", "price_usd",
            "lead_time_weeks", "customer_evidence", "source"]
MAX_WEIGHT_G = 50.0
MAX_POWER_W = 5.0     # 判据写「< 5 W」，实现取 >=5 违规
BUDGET_LO, BUDGET_HI = 500.0, 2000.0


def audit_row(row):
    violations, notes = [], []
    row = {k: (v.strip() if isinstance(v, str) else v) for k, v in row.items()}

    def num(key):
        try:
            return float(row.get(key) or "")
        except ValueError:
            return None

    w, p = num("weight_g"), num("power_w")
    price, lead = num("price_usd"), num("lead_time_weeks")
    ev = row.get("customer_evidence", "E0")
    excluded = ev == "E0"
    unverified = False

    if w is None:
        violations.append("重量缺登记 -> E0")
        excluded = True
    elif w > MAX_WEIGHT_G:
        violations.append("重量 %.0f g > 50 g -> 违反挂载约束" % w)
    if p is None:
        violations.append("功耗缺登记 -> E0")
        excluded = True
    elif p >= MAX_POWER_W:
        violations.append("功耗 %.1f W >= 5 W -> 违反挂载约束" % p)
    if price is None or not (BUDGET_LO <= price <= BUDGET_HI):
        unverified = True
        notes.append("价格 %s 不在 $500-2000 小批量区间 -> 采购口径未证实"
                     % (row.get("price_usd") or "缺"))
    if lead is None:
        unverified = True
        notes.append("lead time 缺登记 -> 交付可及性 UNVERIFIED")

    ok = (not violations) and (not excluded) and (not unverified)
    return {"vendor": row.get("vendor", "?"), "product": row.get("product", "?"),
            "weight_g": w, "power_w": p, "evidence": ev,
            "excluded": excluded, "unverified": unverified,
            "pass": ok, "violations": violations, "notes": notes}


def main(argv=None):
    ap = argparse.ArgumentParser(description="微小型雷达供应链可及性审计")
    ap.add_argument("--ledger", default=os.path.join(
        os.path.dirname(__file__), "..", "ledger", "datasheets.csv"))
    args = ap.parse_args(argv)
    with open(args.ledger, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError("空台账")
    missing = [c for c in REQUIRED if c not in rows[0].keys()]
    if missing:
        raise ValueError("缺列: %s" % missing)
    results = [audit_row(r) for r in rows]
    for r in results:
        flag = ("PASS" if r["pass"] else
                "EXCLUDED(E0)" if r["excluded"] else
                "VIOLATION" if r["violations"] else "UNVERIFIED")
        print("%-10s %-16s %-11s w=%s p=%s" % (
            r["vendor"], r["product"], flag, r["weight_g"], r["power_w"]))
        for v in r["violations"]:
            print("      !", v)
        for n in r["notes"]:
            print("      -", n)
    print("---")
    print("rows=%d pass=%d violations=%d unverified=%d excluded=%d" % (
        len(results),
        sum(1 for r in results if r["pass"]),
        sum(1 for r in results if r["violations"]),
        sum(1 for r in results if r["unverified"]),
        sum(1 for r in results if r["excluded"])))
    # J1 负对照：至少一条 PASS
    assert any(r["pass"] for r in results), "J1 负对照失败"
    return 0


if __name__ == "__main__":
    sys.exit(main())
