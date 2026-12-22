#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyze_eda_external.py — 外协 benchmark 数据一键对账（E-J1/E-J2/E-J3）。

用法: python analyze_eda_external.py external/data.csv
EXTERNAL_NOT_RUN：数据未到时打印状态并退出码 2。
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import eda_coverage as ec  # noqa: E402


def main(argv=None):
    argv = argv or sys.argv[1:]
    if not argv:
        print("（EXTERNAL_NOT_RUN：benchmark 数据未到）")
        return 2
    with open(argv[0], encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    base_dir = os.path.join(HERE, "..", "ledger")
    base = {}
    for r in ec.load_csv(os.path.join(base_dir, "coverage.csv"), ec.REQUIRED_COV):
        base[(r["vendor"], r["tool"])] = int(r["score"])
    ok = []
    for r in rows:
        if not r.get("spec_url") or not r.get("pdk_sha256"):
            print("拒收（缺溯源）:", r.get("vendor"), r.get("tool"))
            continue
        ok.append(r)
    # E-J2 双评一致性
    seen = {}
    for r in ok:
        key = (r["vendor"], r["tool"], r.get("reviewer", ""))
        seen[key] = int(r["score"])
    by_item = {}
    for (vendor, tool, _rev), s in seen.items():
        by_item.setdefault((vendor, tool), []).append(s)
    for item, scores in by_item.items():
        if len(scores) == 2 and abs(scores[0] - scores[1]) > 1:
            print("E-J2 双评分差 >1 -> 仲裁:", item, scores)
    # E-J3 与基准对账
    for (vendor, tool), scores in by_item.items():
        b = base.get((vendor, tool))
        s = sum(scores) / len(scores)
        if b is not None and abs(s - b) >= 2:
            print("E-J3 与基准差 >=2:", vendor, tool, "外协", s, "基准", b)
    print("有效条目: %d" % len(ok))
    return 0


if __name__ == "__main__":
    sys.exit(main())
