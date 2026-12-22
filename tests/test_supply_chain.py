#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""minilidar-supply-audit 测试（零第三方依赖）。"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))

import supply_chain_audit as sc


class TestAudit(unittest.TestCase):
    def _row(self, **kw):
        base = {"vendor": "V", "product": "P", "weight_g": "45", "power_w": "4.2",
                "price_usd": "1200", "lead_time_weeks": "6",
                "customer_evidence": "E2", "source": "s"}
        base.update(kw)
        return base

    def test_negative_control_j1(self):
        r = sc.audit_row(self._row())
        self.assertTrue(r["pass"])

    def test_weight_violation_j2(self):
        r = sc.audit_row(self._row(weight_g="200"))
        self.assertFalse(r["pass"])
        self.assertTrue(any("50 g" in v for v in r["violations"]))

    def test_power_violation_j2(self):
        r = sc.audit_row(self._row(power_w="10"))
        self.assertFalse(r["pass"])
        self.assertTrue(any("5 W" in v for v in r["violations"]))

    def test_lead_time_unverified_j3(self):
        r = sc.audit_row(self._row(lead_time_weeks=""))
        self.assertFalse(r["pass"])
        self.assertTrue(r["unverified"])
        self.assertFalse(r["violations"])

    def test_e0_excluded_j4(self):
        r = sc.audit_row(self._row(customer_evidence="E0"))
        self.assertTrue(r["excluded"])

    def test_ledger_file(self):
        """台账整体：负对照合成行 PASS；真实产品无一全过（核心结论）。"""
        import csv
        path = os.path.join(HERE, "..", "ledger", "datasheets.csv")
        with open(path, encoding="utf-8-sig") as f:
            rows = [sc.audit_row(r) for r in csv.DictReader(f)]
        neg = [r for r in rows if r["product"] == "理想候选 A"]
        self.assertTrue(neg[0]["pass"])
        real = [r for r in rows if r["product"] != "理想候选 A"]
        self.assertFalse(any(r["pass"] for r in real))


if __name__ == "__main__":
    unittest.main()
