#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""eda-coverage-audit 测试（零第三方依赖）。"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))

import eda_coverage as ec


class TestCoverageAudit(unittest.TestCase):
    def _row(self, **kw):
        base = {"tool": "T", "vendor": "V", "score": "3",
                "source": "src", "evidence": "E1", "scope": "多节点"}
        base.update(kw)
        return base

    def test_negative_control_j1(self):
        """J1：score>0 + source + E1 -> VALID。"""
        r = ec.audit_coverage_row(self._row())
        self.assertTrue(r["valid"])
        self.assertEqual(r["violations"], [])

    def test_missing_source_invalid_j2(self):
        """J2：score>0 缺 source -> INVALID。"""
        r = ec.audit_coverage_row(self._row(source=""))
        self.assertFalse(r["valid"])

    def test_e0_invalid_j2(self):
        """J2：score>0 但 E0 -> INVALID。"""
        r = ec.audit_coverage_row(self._row(evidence="E0"))
        self.assertFalse(r["valid"])

    def test_score_zero_without_source_ok(self):
        """口径：score=0（无产品）不需要 source。"""
        r = ec.audit_coverage_row(self._row(score="0", source="", evidence="E0"))
        self.assertTrue(r["valid"])

    def test_bad_score_value(self):
        r = ec.audit_coverage_row(self._row(score="9"))
        self.assertFalse(r["valid"])

    def test_summary_unreliable_j4(self):
        """J4：valid_n < 5 标 UNRELIABLE。"""
        rows = [ec.audit_coverage_row(self._row(tool="T%d" % i)) for i in range(3)]
        s = ec.summarize(rows)["V"]
        self.assertEqual(s["flag"], "UNRELIABLE")
        self.assertEqual(s["valid_n"], 3)
        rows5 = [ec.audit_coverage_row(self._row(tool="U%d" % i)) for i in range(5)]
        s5 = ec.summarize(rows5)["V"]
        self.assertEqual(s5["flag"], "OK")

    def test_summary_excludes_invalid(self):
        """汇总均分只用 VALID 条目。"""
        rows = [ec.audit_coverage_row(self._row(score="5")),
                ec.audit_coverage_row(self._row(score="0", source="", evidence="E0")),
                ec.audit_coverage_row(self._row(score="1", source=""))]  # INVALID
        s = ec.summarize(rows)["V"]
        self.assertEqual(s["valid_n"], 2)  # 5 与 0 分两条 VALID
        self.assertEqual(s["mean_score"], 2.5)


class TestClaimAudit(unittest.TestCase):
    def test_lead_claim_missing_scope_j3(self):
        r = ec.audit_claim_row({"id": "C", "vendor": "V", "claim": "全球领先",
                                "scope_declared": "", "evidence": "E1", "source": "s"})
        self.assertEqual(len(r["violations"]), 2)

    def test_lead_claim_full_scope_ok(self):
        r = ec.audit_claim_row({"id": "C", "vendor": "V", "claim": "3DIC 全流程国内唯一",
                                "scope_declared": "工艺=2.5D/3D；覆盖=国内产线",
                                "evidence": "E1", "source": "s"})
        self.assertEqual(r["violations"], [])

    def test_e0_excluded(self):
        r = ec.audit_claim_row({"id": "C", "vendor": "V", "claim": "替代比例 60%",
                                "scope_declared": "未声明", "evidence": "E0", "source": ""})
        self.assertTrue(r["excluded"])

    def test_ledger_files(self):
        """整体台账可审计：负对照 E-08 无违规且 VALID。"""
        base = os.path.join(HERE, "..", "ledger")
        cov = [ec.audit_coverage_row(r) for r in
               ec.load_csv(os.path.join(base, "coverage.csv"), ec.REQUIRED_COV)]
        self.assertTrue(any(r["valid"] for r in cov))
        claims = [ec.audit_claim_row(r) for r in
                  ec.load_csv(os.path.join(base, "claims.csv"), ec.REQUIRED_CLAIM)]
        neg = [r for r in claims if r["id"] == "E-08"]
        self.assertEqual(neg[0]["violations"], [])
        self.assertFalse(neg[0]["excluded"])


if __name__ == "__main__":
    unittest.main()
