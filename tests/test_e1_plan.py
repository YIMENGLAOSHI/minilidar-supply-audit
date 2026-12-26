# -*- coding: utf-8 -*-
"""test_e1_plan.py — E1 取证方案的完整性锁。

这里锁的不是"方案写得好"，而是三条**防止方案变成自欺工具**的纪律：
  1. 行动表必须覆盖台账里每一个非 E1 维度（漏一项 = 那一项目光性地被遗忘）。
  2. 周期/费用是估算，必须带 `估算-未询价` 状态，且**不得出现已询价措辞**。
  3. 方案的存在不得改变资格判定：没拿到 E1 就仍然是 0 款合格。
"""
import csv
import io
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import qualification_gate as G      # noqa: E402

QUAL = os.path.join(ROOT, "ledger", "automotive_qualification.csv")
ACTIONS = os.path.join(ROOT, "ledger", "e1_actions.csv")
PLAN = os.path.join(ROOT, "docs", "E1-EVIDENCE-PLAN.md")


def _rows(path):
    with io.open(path, encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


class TestCoverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qual = _rows(QUAL)
        cls.act = _rows(ACTIONS)

    def test_every_non_e1_dimension_has_an_action(self):
        need = {r["dimension"] for r in self.qual if r["evidence_grade"] != "E1"}
        have = {r["dimension"] for r in self.act}
        self.assertEqual(set(), need - have, "这些维度没有取证动作: %s" % sorted(need - have))

    def test_action_rows_are_complete(self):
        for r in self.act:
            for col in ("dimension", "test_method", "reference_standard", "sample_plan",
                        "lead_time_weeks_est", "cost_band_cny_est", "closes_when",
                        "price_status"):
                self.assertTrue(r[col].strip(), "%s 缺 %s" % (r["dimension"], col))
            self.assertIn(r["blocking"], ("yes", "partial", "no"), r["dimension"])

    def test_closes_when_requires_e1_record(self):
        """闭环判据必须落在"E1 记录出现"，不能是"做完了"这种无法验证的说法。"""
        for r in self.act:
            self.assertIn("E1", r["closes_when"], r["dimension"])

    def test_extra_dimensions_are_declared_as_suggestions(self):
        known = {r["dimension"] for r in self.qual}
        for r in self.act:
            if r["dimension"] not in known:
                self.assertIn("不在现", r["closes_when"],
                              "%s 是新增项却没声明自己不在现有维度表内" % r["dimension"])


class TestEstimateHonesty(unittest.TestCase):
    def setUp(self):
        self.act = _rows(ACTIONS)

    def test_all_costs_marked_unquoted(self):
        for r in self.act:
            self.assertTrue(r["price_status"].startswith("估算"),
                            "%s 的费用状态不是估算口径: %s" % (r["dimension"], r["price_status"]))

    def test_cost_bands_parse_and_ordered(self):
        for r in self.act:
            lo, hi = r["cost_band_cny_est"].replace(",", "").split("-")
            self.assertLessEqual(int(lo), int(hi), r["dimension"])
            self.assertGreater(int(lo), 0, r["dimension"])

    def test_lead_times_positive(self):
        for r in self.act:
            self.assertGreater(int(r["lead_time_weeks_est"]), 0, r["dimension"])

    def test_plan_doc_carries_the_three_disclaimers(self):
        with io.open(PLAN, encoding="utf-8") as fh:
            doc = fh.read()
        self.assertIn("未询价", doc)
        self.assertIn("五件套", doc)
        # 标准适用性必须逐条声明，尤其 AEC-Q102 的器件级/模组级混淆
        self.assertIn("AEC-Q102", doc)
        self.assertIn("模组", doc)
        self.assertIn("待确认", doc)


class TestGateUnmoved(unittest.TestCase):
    """最关键的一条：写了方案不等于拿到证据。"""

    def test_qualification_still_zero_after_planning(self):
        verdicts, problems = G.audit(G.load(QUAL))
        self.assertEqual([], problems, "台账本身有未决问题: %s" % problems)
        self.assertTrue(verdicts, "三款产品应有判定，实际为空")
        bad = {k: v["verdict"] for k, v in verdicts.items() if v["verdict"] == "QUALIFIED"}
        self.assertEqual({}, bad,
                         "仅新增取证方案就出现 QUALIFIED，说明资格判定被绕开了")

    def test_evidence_counts_match_ledger(self):
        """判定必须与台账逐维统计一致——防止 gate 与 ledger 各说各话。"""
        verdicts, _ = G.audit(G.load(QUAL))
        manual = {}
        for r in _rows(QUAL):
            manual.setdefault((r["vendor"], r["product"]), []).append(r["evidence_grade"])
        for key, grades in manual.items():
            self.assertEqual(grades.count("E1"), verdicts[key]["e1_count"], key)
            self.assertEqual(grades.count("UNKNOWN"), verdicts[key]["unknown_count"], key)

    def test_no_e1_rows_exist(self):
        grades = {r["evidence_grade"] for r in _rows(QUAL)}
        self.assertNotIn("E1", grades,
                         "台账里出现了 E1——必须附报告编号与原始数据才允许存在")


if __name__ == "__main__":
    unittest.main()
