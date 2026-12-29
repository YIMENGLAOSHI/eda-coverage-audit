# 协议引用（PROTOCOLS）

本仓是 `frontier-watch` 协议体系的**被审计方**，不是协议定义方。协议正文与版本历史在
[frontier-watch](https://github.com/YIMENGLAOSHI/frontier-watch)，本文件只做两件事：声明本仓适用哪些协议、声明本仓对外数字在哪里。

## 1. 适用协议

| 协议 | 名称 | 对本仓的约束力 |
|---|---|---|
| [REPRO-004](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/40-repro-audit.md) | 复现双门 | **强制**。任何"复现/重现"结论须 `reproduced = numeric_match AND execution_audit_passed`；只对数字不对执行，记 `numeric_only`，不得称复现 |
| [STAT-006](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/60-stat-integrity.md) | 统计完整性 | **强制**。多指标对比须报校正方法（Bonferroni/Holm/FDR）；阴性结论须给 MDE；合并结果须报 `I²`；置信度须报 ECE 与分箱 |
| [EVAL-005](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/50-agent-eval.md) | Agent 评估 | **条件强制**。本仓若使用 LLM/Agent 做抽取、判定、评级，须同时报 `pass@k` 与 `pass^k` 及 95% CI |
| [FA-001](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/10-formal-acceptance.md) | 形式化接受 | **条件强制**。本仓若出现形式化验证/机器证明宣称，须给三证与 `trust_anchor` |
| [DATA-003](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/30-synthetic-data-admission.md) | 合成数据准入 | **条件强制**。本仓若引入合成数据，须过六件套准入，禁止未声明用途的合成样本混入评测 |
| [SIM-002](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/20-residual-attribution.md) | 残差三分解 | **条件强制**。本仓若做仿真/外推，须把误差拆为模型形式、参数、状态漂移三层 |

「条件强制」= 触发即强制，未触发须在 `protocols/claims.json` 里显式写 `not_applicable` 及理由；不写视为未声明。

## 2. 对外数字的声明入口

本仓所有对外宣称的量化结论登记在 [protocols/claims.json](protocols/claims.json)。未登记的数字按描述性信息处理，不构成结论。

字段定义见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)。

## 3. CI 门禁

`.github/workflows/protocols.yml` 在每次 push / PR 时调用 `frontier-watch/tools/protocol_check.py`
校验声明文件。退出码 0 通过、1 有警告、2 存在 unsupported。

本地复现：

```bash
python .frontier-watch/tools/protocol_check.py --claims protocols/claims.json --docs .
```

## 4. 反面证据

本仓若产出了被推翻的宣称，须同时登记到 [counter-evidence](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/70-counter-evidence.md) 的格式中：具体数字、可追溯来源、明确失效机制。三者缺一不入库。

## 5. 本仓专属条款

本仓的分值是「公开年报自述口径的分级均分」，两个对象证据强度不对称，另有一条百分比主张被判不可核实。本节把「分数能说什么」与「不可核实主张怎么表述」分开写。

**5.1 分值必须带口径全称。** `2.91` 与 `4.75` 是「5 分制功能覆盖率分级均分」，且来自公开年报自述口径、未经第三方验证。禁止简写为「综合评分」「技术评分」「产品质量分」，也不得省略「分级均分」这一限定。

**5.2 对比双方证据强度不对称必须披露。** 华大九天 `2.91` 有年报自述支撑；Synopsys `4.75` 中「全线 5 分」来自「全球头部产线采用」的公开常识，未逐条挂 SHA。引用该对比时必须同时说明这一点，禁止表述为同等证据下的对标结论。

**5.3 分数差不得换算为技术代差。** `2.91 vs 4.75` 的差值是同一分级表内的均分差，不得换算为「落后 N 年」「相当于某代工艺水平」，也不得据此推导游市场份额或客户数结论。

**5.4 `60%` 替代率不可引用，可引用的是「无法核实」。** `zw-cae-60pct-ansys` 被定为 E0（无统一独立审计），`reconciled=false` 且 `can_be_quoted=false`。本仓只能陈述「该替代率主张目前无法核实」，不得把它当作事实，也不得反向推成「未达到 60%」——不可核实与不成立是两种结论。

**5.5 不可比宣称不进入评分体系。** 缺工艺节点与客户范围限定的宣称（如「模拟全流程全球领先」）判为不可比，属判据结论，不登记为 claim。本仓禁止为此类宣称打分、排序或给出「领先/落后」结论。

**5.6 自述口径不得冒充独立评测。** 本仓全部分值不构成产品优劣定论。对外引用时须同时出现「自述口径」「未经第三方验证」两项限定；缺任一项不得引用。
