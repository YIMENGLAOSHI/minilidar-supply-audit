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

本仓两条 claim 的数值都是 `0`，但两个 0 的口径完全不同：一个是物理约束下无人满足，一个是证据不足未获资格。它们一旦被合并表述，可分辨性即丢失。本节专门锁定这一点。

**5.1 两个 0 不可互替、不可合并。** `zero-products-meet-3-hard-constraints` 是「同时满足 ≤50 g、<5 W、可交付」三条件的款数为 0，属物理/规格层面的排除；`zero-products-qualified-cargrade` 是「QUALIFIED 车规资格」款数为 0，属证据层面的缺失。禁止合并写成「0 款产品可用」或「0 款合格产品」。

**5.2 引用 0 必须写明是哪一类 0 与条件组合。** 三硬约束必须三条件同时列出，不得只写「超重 0 款」。车规资格的 0 必须同时说明资质口径为「仅 E1（第三方实测/认证）计入」。

**5.3 `INSUFFICIENT_EVIDENCE` 不等于不合格。** 3 款产品全部为证据不足、每款 10–11 个维度无证据。此状态只能表述为「未取得可核验证据、资格未成立」，不得写成「不达标」「不合格」「质量差」。证据缺失与指标不满足是两种事实，须分开陈述。

**5.4 结论范围必须随结论给出。** 本仓结论基于公开域台账中的 6 条真实产品，须写明该覆盖范围，不得表述为对全市场的穷举统计，也不得据此推断「行业内不存在满足条件的产品」。

**5.5 单项极值须带比较基准。** 「最轻 95 g 仍超 50 g 预算 90%」是单项对比，须写明比较对象与基准（50 g 预算），不得作为整类产品都不合格的证据。

**5.6 0 不是负面结论的同义词。** 本仓两条 0 分别支持「现有公开产品未满足规格」与「现有公开证据未支持车规资格」，不支持任何关于技术路线可行性的判断。
