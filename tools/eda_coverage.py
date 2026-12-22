#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""eda_coverage.py — 国产 EDA 功能覆盖率评分器 + 「全球领先」主张限定条件审计。

来源：garden-feasibility portfolio 17（工业软件 CAE/EDA），路线 R4。

评分口径（0–5，冻结）：
  0 = 无公开产品
  1 = 点工具原型，无客户部署
  2 = 点工具可用，单一工艺节点验证
  3 = 多节点验证 / 中芯等国内产线公开采用
  4 = 全流程覆盖 + 先进节点（<=14nm 级）公开验证
  5 = 与 Synopsys 同代对标（全球头部产线采用，公开证据）

预注册判据：
  J1  负对照：score>0 且 source 齐全 + evidence E1/E2 的条目必须判 VALID。
  J2  score>0 但缺 source 或 evidence=E0 -> 判 INVALID（E0），不得进任何汇总。
  J3  「全球领先/国内第一」类主张必须声明限定条件（工艺节点 + 代工厂/客户范围），
      缺限定条件 -> 违规（不可比）。
  J4  汇总排行只允许 VALID 条目参与；任一厂商覆盖率均分必须附带
      valid_n（有效条目数），valid_n < 5 时均分标记 UNRELIABLE。
"""

import argparse
import csv
import os
import sys

SCORE_BASIS = ["无公开产品", "点工具原型", "点工具单节点",
               "多节点/国内产线", "全流程+先进节点", "全球同代对标"]

REQUIRED_COV = ["tool", "vendor", "score", "source", "evidence", "scope"]
REQUIRED_CLAIM = ["id", "vendor", "claim", "scope_declared", "evidence", "source"]


def audit_coverage_row(row):
    violations = []
    row = {k: (v.strip() if isinstance(v, str) else v) for k, v in row.items()}
    try:
        score = int(row["score"])
    except (ValueError, KeyError):
        score = None
    source = row.get("source", "")
    evidence = row.get("evidence", "E0")
    valid = True
    if score is None or score < 0 or score > 5:
        violations.append("score 必须是 0-5 整数")
        valid = False
    if score is not None and score > 0:
        if not source:
            violations.append("score>0 缺 source -> INVALID")
            valid = False
        if evidence == "E0":
            violations.append("score>0 但 evidence=E0 -> INVALID")
            valid = False
    return {"tool": row.get("tool", "?"), "vendor": row.get("vendor", "?"),
            "score": score, "valid": valid, "evidence": evidence,
            "violations": violations}


def audit_claim_row(row):
    violations = []
    row = {k: (v.strip() if isinstance(v, str) else v) for k, v in row.items()}
    scope = row.get("scope_declared", "")
    claim = row.get("claim", "")
    lead_words = ("全球领先", "国内第一", "国内唯一", "世界级")  # J3 原文：领先/第一/唯一类
    if any(w in claim for w in lead_words):
        if "节点" not in scope and "工艺" not in scope:
            violations.append("领先类主张缺工艺节点限定 -> 不可比")
        if not any(w in scope for w in ("代工", "客户", "产线", "覆盖")):
            violations.append("领先类主张缺客户/产线范围限定 -> 不可比")
    return {"id": row.get("id", "?"), "vendor": row.get("vendor", "?"),
            "claim": claim, "scope": scope or "未声明",
            "evidence": row.get("evidence", "E0"),
            "excluded": row.get("evidence", "E0") == "E0",
            "violations": violations}


def load_csv(path, required):
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError("空台账: %s" % path)
    missing = [c for c in required if c not in rows[0].keys()]
    if missing:
        raise ValueError("缺列 %s in %s" % (missing, path))
    return rows


def summarize(cov_results):
    """J4：按厂商汇总，只用 VALID 条目，valid_n<5 标 UNRELIABLE。"""
    by_vendor = {}
    for r in cov_results:
        by_vendor.setdefault(r["vendor"], []).append(r)
    out = {}
    for vendor, rows in by_vendor.items():
        valid = [r for r in rows if r["valid"]]
        mean = sum(r["score"] for r in valid) / len(valid) if valid else 0.0
        out[vendor] = {
            "mean_score": round(mean, 2),
            "valid_n": len(valid),
            "total_n": len(rows),
            "flag": "UNRELIABLE" if len(valid) < 5 else "OK",
        }
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="国产 EDA 覆盖率评分审计")
    base = os.path.join(os.path.dirname(__file__), "..", "ledger")
    ap.add_argument("--coverage", default=os.path.join(base, "coverage.csv"))
    ap.add_argument("--claims", default=os.path.join(base, "claims.csv"))
    args = ap.parse_args(argv)

    cov_rows = load_csv(args.coverage, REQUIRED_COV)
    cov = [audit_coverage_row(r) for r in cov_rows]
    claim_rows = load_csv(args.claims, REQUIRED_CLAIM)
    claims = [audit_claim_row(r) for r in claim_rows]

    print("== 覆盖率条目 ==")
    n_bad = 0
    for r in cov:
        flag = "VALID" if r["valid"] else "INVALID"
        if not r["valid"]:
            n_bad += 1
        print("%-8s %-8s score=%s %s" % (r["tool"], r["vendor"], r["score"], flag))
        for v in r["violations"]:
            print("      !", v)
    print("-- 汇总（J4）--")
    for vendor, s in summarize(cov).items():
        print("%-8s mean=%s valid=%d/%d %s" % (
            vendor, s["mean_score"], s["valid_n"], s["total_n"], s["flag"]))

    print("== 领先类主张 ==")
    for r in claims:
        flag = "VIOLATION" if r["violations"] else ("EXCLUDED(E0)" if r["excluded"] else "OK")
        print("%-5s %-8s %s" % (r["id"], r["vendor"], flag))
        for v in r["violations"]:
            print("      !", v)

    # 负对照 J1：应存在至少一条 VALID
    assert any(r["valid"] for r in cov), "J1 负对照失败：无 VALID 条目"
    print("---")
    print("coverage rows=%d invalid=%d claims=%d violations=%d" % (
        len(cov), n_bad, len(claims),
        sum(1 for r in claims if r["violations"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
