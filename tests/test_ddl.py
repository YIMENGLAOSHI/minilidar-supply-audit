# -*- coding: utf-8 -*-
"""test_ddl.py — 尽调函的覆盖与"不奖励写函"两条纪律。

最容易被做坏的地方：写了索取函就当成"取证已在推进"，甚至把台账从 UNKNOWN 改成
"已申请"。本测试专门堵这条路：函件存在时资格判定必须**一字不变**。
"""
import csv
import io
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import ddl_gate as D          # noqa: E402
import qualification_gate as G  # noqa: E402

LETTERS = {
    "Hesai": os.path.join(ROOT, "external", "letters", "DDL-HESAI-JT16.md"),
    "Livox": os.path.join(ROOT, "external", "letters", "DDL-LIVOX-MID360-HAPMINI.md"),
}


class TestGate(unittest.TestCase):
    def test_gate_passes_on_current_ledger(self):
        problems, _ = D.check(D.load(D.REQ), D.load(D.ACTIONS))
        self.assertEqual([], problems, problems)

    def test_all_three_doc_dimensions_requested(self):
        dims = {r["e1_dimension"] for r in D.load(D.REQ)}
        for d in D.DOC_DIMENSIONS:
            self.assertIn(d, dims)

    def test_received_without_evidence_ref_is_rejected(self):
        reqs = D.load(D.REQ)
        reqs[0]["status"] = "RECEIVED"
        reqs[0]["evidence_ref"] = ""
        problems, _ = D.check(reqs, D.load(D.ACTIONS))
        self.assertTrue(any("RECEIVED" in p and "evidence_ref" in p for p in problems),
                        problems)

    def test_draft_with_evidence_ref_is_contradiction(self):
        reqs = D.load(D.REQ)
        reqs[1]["status"] = "DRAFT"
        reqs[1]["evidence_ref"] = "artifacts/vendor/x.pdf"
        problems, _ = D.check(reqs, D.load(D.ACTIONS))
        self.assertTrue(any("自相矛盾" in p for p in problems), problems)

    def test_illegal_status_rejected(self):
        reqs = D.load(D.REQ)
        reqs[2]["status"] = "已申请"
        problems, _ = D.check(reqs, D.load(D.ACTIONS))
        self.assertTrue(any("状态" in p and "非法" in p for p in problems), problems)

    def test_dropping_a_dimension_fails_gate(self):
        reqs = [r for r in D.load(D.REQ) if r["e1_dimension"] != "data_license"]
        problems, _ = D.check(reqs, D.load(D.ACTIONS))
        # 必须断言到**具体那条**消息：check() 里还有一条"行动表交叉核对"的冗余检查，
        # 只断言 problems 非空的话，删掉维度覆盖循环也照样"通过"（实测漏抓过一次）。
        self.assertTrue(any("没有任何一条请求" in p for p in problems),
                        "维度覆盖循环未生效，只剩冗余检查在兜底: %s" % problems)


class TestLetters(unittest.TestCase):
    def test_letters_exist_for_both_vendors(self):
        for v, p in LETTERS.items():
            self.assertTrue(os.path.isfile(p), "%s 函件缺失: %s" % (v, p))

    def test_letters_marked_draft(self):
        for v, p in LETTERS.items():
            with io.open(p, encoding="utf-8") as fh:
                head = fh.read(400)
            self.assertIn("DRAFT", head, "%s 函件未标注未发出状态" % v)

    def test_letters_cover_doc_dimensions(self):
        for d in D.DOC_DIMENSIONS:
            hits = 0
            for p in LETTERS.values():
                with io.open(p, encoding="utf-8") as fh:
                    if d in fh.read():
                        hits += 1
            self.assertEqual(2, hits, "%s 未被两封函覆盖" % d)

    def test_letters_refuse_see_website_answers(self):
        """许可条款不接受"见官网"——页面会变，无法归档即无法复核。"""
        for v, p in LETTERS.items():
            with io.open(p, encoding="utf-8") as fh:
                self.assertIn("见官网", fh.read(), "%s 函缺该约束" % v)

    def test_livox_letter_requires_per_model_docs(self):
        with io.open(LETTERS["Livox"], encoding="utf-8") as fh:
            s = fh.read()
        self.assertIn("两款型号需分别提供资料", s)


class TestQualificationUnmoved(unittest.TestCase):
    """核心：函件写完，资格判定必须还是 0 款合格。"""

    def test_zero_qualified_with_letters_present(self):
        for v, p in LETTERS.items():
            self.assertTrue(os.path.isfile(p))
        verdicts, problems = G.audit(G.load(G.__dict__.get("LEDGER", os.path.join(
            ROOT, "ledger", "automotive_qualification.csv"))))
        self.assertEqual([], problems)
        self.assertEqual([], [k for k, v in verdicts.items() if v["verdict"] == "QUALIFIED"],
                         "仅写了索取函就出现 QUALIFIED —— 资格门被函件绕开了")

    def test_ledger_has_no_e1_rows(self):
        with io.open(os.path.join(ROOT, "ledger", "automotive_qualification.csv"),
                     encoding="utf-8-sig", newline="") as fh:
            grades = [r["evidence_grade"] for r in csv.DictReader(fh)]
        self.assertNotIn("E1", grades)


if __name__ == "__main__":
    unittest.main()
