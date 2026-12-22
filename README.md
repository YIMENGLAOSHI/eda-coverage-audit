# eda-coverage-audit — 国产 EDA 覆盖率分级审计（garden-feasibility 17 号执行线）

零第三方依赖（Python 3.8+）。评分口径 0–5 冻结，每分带来源 + 证据级；
「全球领先/国内第一」类主张强制限定条件审计。

## 一键复现

```
python tools/eda_coverage.py          # J1-J4
python -m unittest discover tests     # 11 tests
```

## 核心结论（docs/RESULTS.md）

- **E-01/E-02 违规**：「模拟全流程全球领先」「存储/射频国内第一、唯一」
  缺工艺节点 + 客户/产线限定 → 不可比。
- **差距集中在数字后端与 DFT**：布局布线/STA/形式验证 2 分 vs Synopsys 5 分；
  DFT 无公开来源（INVALID）。模拟（SPICE/存储/射频）4 分是相对强项。
- 均分：华大九天 2.91 vs Synopsys 4.75；中望/Ansys 条目不足 → UNRELIABLE。

## 目录

- `tools/eda_coverage.py` — 评分器 + 主张限定条件审计
- `ledger/coverage.csv` — 26 条评分（13 工具 × 厂商）
- `ledger/claims.csv` — 8 条主张（含负对照 E-08）
- `external/` — C-EA2 外协五件套（逐工具 benchmark，EXTERNAL_NOT_RUN）
- `tests/` — 11 项 unittest
