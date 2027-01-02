# claims 待登记清单（自动扫描，非结论）

本文件由 `frontier-watch/tools/claim_scan.py` **v0.8.3** 生成，扫描日 2027-01-02。
本次参数：`max_files=14, max_tables=20, schema=on`
**它不是结论，也不判定真伪**——只是把带数字的表述摆出来，让作者决定哪些要登记。

> 版本行的用途：扫描规则变更会改变候选集合（v0.8.2 补量级信号时 13 仓 131 → 160）。
> 清单若由旧版生成，它列出的候选就不完整，而**未列出的数字无法被审阅**。

## 为什么要有这一步

`protocols/claims.json` 为空时，CI 门禁必然通过。这意味着**接入不等于受约束**：
真正的约束从第一条 claim 登记开始。本清单是那个起点。

规则：**未登记进 `claims.json` 的量化表述，对外不构成结论。**

## 扫描范围

本次扫描 9 个 Markdown 文件、5 个表格/JSON 台账文件，共命中 13 条量化表述候选
（Markdown 9 条，台账 4 条）。

台账也算候选，是因为**宣称为不因换了文件格式就不算宣称**。把数字写进 `ledger/*.csv`
或 `registry/*.json` 不会让它消失，只会让只扫 Markdown 的工具漏掉它。

| 位置 | 来源 | 建议 kind | 信号 | 摘录 |
|---|---|---|---|---|
| `README.md:18` | Markdown | stat_test | pct | - **公开域无一产品同时满足三硬约束**：6 条真实产品全被抓（最轻 95 g 也超限 90%）。 |
| `README.md:50` | Markdown | stat_test | magnitude | **当前结论（公开域）**：3 款产品全部 `INSUFFICIENT_EVIDENCE`， |
| `README.md:74` | Markdown | stat_test | money,magnitude | 量级（**估算-未询价**）：预算合计 31.7 万 ~ 79.6 万元；串行 99 周， |
| `docs/RESULTS.md:9` | Markdown | stat_test | pct | 2. **重量是第一杀手**：最轻的奥比中光 Gemini 345Lg（95 g）也超限 90%， |
| `docs/RESULTS.md:10` | Markdown | stat_test | mult | Hesai JT16（200 g）超 4 倍。跳跃机挂载预算 50 g 意味着 |
| `docs/RESULTS.md:16` | Markdown | stat_test | mult,money | JT128 $1499 在区间但超约束 10 倍重量。 |
| `docs/审计方法.md:8` | Markdown | stat_test | money,magnitude | **≤ 50 g、< 5 W、能真实交付**（小批量 ≤500 台、$500–2000、lead time 有登记）。 |
| `external/BUDGET.md:10` | Markdown | stat_test | magnitude | 无渠道判 EXTERNAL_NOT_RUN，保留 C-SC1 台账结论。 |
| `external/PREREGISTRATION.md:15` | Markdown | stat_test | mult | \| E-J2 \| 45°C 精度漂移 \| ≤2× 常温漂移为可接受（预注册阈） \| |
| `ledger/automotive_qualification.csv:2` | 台账 | stat_test | pct | vendor=Hesai \| product=JT16 \| dimension=range_reflectivity \| value=200 m @10% 反射率 \| evide... |
| `ledger/automotive_qualification.csv:18` | 台账 | stat_test | pct | vendor=Livox \| product=HAP mini \| dimension=range_reflectivity \| value=90 m @10% \| eviden... |
| `ledger/automotive_qualification.csv:34` | 台账 | stat_test | pct | vendor=Livox \| product=Mid-360 \| dimension=range_reflectivity \| value=40 m @10% \| evidenc... |
| `ledger/e1_actions.csv:10` | 台账 | stat_test | pct | dimension=range_reflectivity \| blocking=partial \| test_method=多反射率靶标（10%/50%/90%）实测 50% 概率探... |


## 怎么处理每一条

三种处置，选一种写进 `protocols/claims.json`：

| 处置 | 含义 | 示例 |
|---|---|---|
| 登记为 claim | 这是对外结论，需满足协议字段 | `{"id": "...", "kind": "stat_test", "evidence": "docs/RESULTS.md", ...}` |
| 标 `kind: general` | 是描述性数字，不构成结论 | 阈值、预算、参数设定 |
| 从文档删除 | 既不是结论又不该保留 | 无来源的漂亮数字 |

字段要求见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)，
阈值依据见 [docs/91-field-calibration.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/91-field-calibration.md)。

**来自台账的候选**多一道工序：台账是自有权威记录，`protocols/claims.json` 只是门禁桥接。
桥接时不要复制台账全文，只登记那些**对外会被人引用**的行；台账其余行留在原地，
但它们同样受这条约束：未桥接 = 对外不构成结论。

## 建议 kind 的局限

自动给出的 `agent_eval` / `stat_test` 只是按上下文词猜的：

- 猜成 `agent_eval` 但本仓没有 k 次重复试验 → 应改 `stat_test` 或 `general`
- 猜成 `stat_test` 但其实是预注册阈值 → 应改 `general`

## 扫描器的已知漏报与误报

- **漏**：中文数字（"三倍""一半"）、区间表述（"60 到 80"）、表格跨行的数值
- **漏**：纯数值列（如 `energy_density_wh_kg=400`）没有百分号或倍数时抓不到，需人工看台账
- **误**：预注册判据表里的阈值、预算表里的金额、审计判据（如 `≥20%` 是判据不是结果）
- **误**：`data/*.json` 类原始采集数据里的统计量，不是本仓宣称

清单里出现不等于有问题；清单里不出现也不等于没问题。

**位置带 ⚠ 前缀的**：该路径在仓库文件树里不存在。登记前必须换成仓库内真实路径，否则 `evidence` 会指向不存在的文件，门禁无法核对。

## 当前状态

13 条候选，**均未登记**。在登记之前，本仓的量化结论对外不成立。

