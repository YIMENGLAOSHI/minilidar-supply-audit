# -*- coding: utf-8 -*-
"""test_qualification_gate.py — 资格证据门的回归锁。

要钉住的不是"能跑"，而是三件容易被绕过去的事：
  1. 留空必须报错（空值会被下游读成"这项没要求"）；
  2. E2（厂商页面声称）永远不得判成 QUALIFIED；
  3. 只有 16 维全 E1 才算 QUALIFIED，少一维都不行。
"""
import copy
import os
import unittest

import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "tools"))
import qualification_gate as Q        # noqa: E402


def full_rows(grade="E1", unknown_dims=()):
    rows = []
    for d in Q.DIMENSIONS:
        g = "UNKNOWN" if d in unknown_dims else grade
        rows.append({"vendor": "V", "product": "P", "dimension": d,
                     "value": "UNKNOWN" if g == "UNKNOWN" else "x",
                     "evidence_grade": g,
                     "source": "" if g == "UNKNOWN" else "third-party report #1"})
    return rows


class TestGate(unittest.TestCase):

    def test_all_e1_qualifies(self):
        v, p = Q.audit(full_rows("E1"))
        self.assertEqual([], p)
        self.assertEqual("QUALIFIED", list(v.values())[0]["verdict"])

    def test_vendor_claims_do_not_qualify(self):
        """E2 满表也只能是 CLAIM_ONLY——规格漂亮不等于能上车。"""
        v, p = Q.audit(full_rows("E2"))
        self.assertEqual([], p)
        self.assertEqual("CLAIM_ONLY", list(v.values())[0]["verdict"])

    def test_single_missing_evidence_downgrades(self):
        v, _ = Q.audit(full_rows("E1", unknown_dims=["emc"]))
        self.assertEqual("INSUFFICIENT_EVIDENCE", list(v.values())[0]["verdict"])

    def test_one_e2_among_e1_not_qualified(self):
        rows = full_rows("E1")
        for r in rows:
            if r["dimension"] == "ip_rating":
                r["evidence_grade"] = "E2"
        v, problems = Q.audit(rows)
        self.assertEqual([], problems)
        self.assertEqual("CLAIM_ONLY", list(v.values())[0]["verdict"])

    def test_blank_value_rejected(self):
        rows = full_rows("E1")
        rows[3]["value"] = ""
        _, problems = Q.audit(rows)
        self.assertTrue(any("留空" in p for p in problems), problems[:2])

    def test_missing_dimension_row_rejected(self):
        rows = [r for r in full_rows("E1") if r["dimension"] != "emc"]
        _, problems = Q.audit(rows)
        self.assertTrue(any("缺维度行" in p for p in problems), problems[:2])

    def test_unknown_grade_with_real_value_contradicts(self):
        rows = full_rows("E1")
        rows[0]["evidence_grade"] = "UNKNOWN"
        _, problems = Q.audit(rows)
        self.assertTrue(any("自相矛盾" in p for p in problems), problems[:2])

    def test_e1_without_source_rejected(self):
        rows = full_rows("E1")
        rows[0]["source"] = ""
        _, problems = Q.audit(rows)
        self.assertTrue(any("E1 必须带第三方报告出处" in p for p in problems), problems[:2])

    def test_invented_dimension_rejected(self):
        rows = full_rows("E1")
        rows[0]["dimension"] = "vibes"
        _, problems = Q.audit(rows)
        self.assertTrue(any("未知维度" in p for p in problems), problems[:2])

    def test_shipped_csv_is_structurally_clean(self):
        """仓内正式表必须无结构违规；且当前公开数据下不得出现 QUALIFIED。"""
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "ledger", "automotive_qualification.csv")
        rows = Q.load(path)
        verdicts, problems = Q.audit(rows)
        self.assertEqual([], problems[:3])
        self.assertGreaterEqual(len(verdicts), 3)
        for key, v in verdicts.items():
            self.assertNotEqual("QUALIFIED", v["verdict"],
                                "%s 被判 QUALIFIED，说明有人把声称当证据了" % (key,))


if __name__ == "__main__":
    unittest.main()
