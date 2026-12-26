# minilidar-supply-audit — 微小型雷达供应链可及性审计（garden-feasibility 05 号执行线）

> [!NOTE]
> **📌 仓库状态** · 🟢 活跃 · `Python` · 最近推送 2026-12-24 · 提交历史见 [commits](https://github.com/YIMENGLAOSHI/minilidar-supply-audit/commits/main) · **research-os 方法与执行线**
> 🏠 [账户主页](https://github.com/YIMENGLAOSHI) ｜ 🗂 [全目录 garden-index](https://github.com/YIMENGLAOSHI/garden-index) ｜ 📜 [运营登记 garden-registry](https://github.com/YIMENGLAOSHI/garden-registry)

三硬约束（≤50 g / <5 W / 可交付）台账审计器。零第三方依赖（Python 3.8+）。

## 一键复现

```
python tools/supply_chain_audit.py     # J1-J4
python -m unittest discover tests      # 6 tests
```

## 核心结论（docs/RESULTS.md）

- **公开域无一产品同时满足三硬约束**：6 条真实产品全被抓（最轻 95 g 也超限 90%）。
- 重量是第一杀手 → 50 g 预算须放宽（100–200 g 级）或接受自研定制。
- lead time 全线 UNVERIFIED（厂商声称无统一数据，立项书 G3 缺口确认）。

## 目录

- `tools/supply_chain_audit.py` — 审计器
- `ledger/datasheets.csv` — 7 条规格台账（含负对照）
- `docs/` — 方法与结论
- `external/` — C-SC2 外协五件套（三件样品实测，EXTERNAL_NOT_RUN）
- `tests/` — 6 项 unittest


## 车规资格证据表（实施方案 §5.3）

本仓原本只审"三硬约束"（≤50 g / <5 W / 可交付）——那是**可及性**。
文档要求升级为**车规资格**：规格漂亮不等于能上车。

```
python tools/qualification_gate.py        # 16 维 × 产品，逐格判证据
```

| 文件 | 作用 |
|---|---|
| `ledger/automotive_qualification.csv` | 16 维资格证据表（量程/FOV/分辨率/帧率/时延/完整率/阳光/雨雾灰尘/温度/振动冲击/IP/EMC/寿命/变更控制/功能安全文档/数据许可） |
| `tools/qualification_gate.py` | 资格门：留空即错、只有 E1 计入资格 |
| `tests/test_qualification.py` | 10 项回归锁 |

**证据分级（关键）**：`E1` 第三方实测或认证报告（须带出处）｜ `E2` 厂商官方声称
｜ `E3` 二手转述 ｜ `UNKNOWN` 无信息。**只有 E1 计入资格**——厂商页面写 IP67
不叫资格，叫声称。

**当前结论（公开域）**：3 款产品全部 `INSUFFICIENT_EVIDENCE`，
每款有 **10–11 个维度完全没有证据**（时延口径、点云完整率、阳光/雨雾性能、
振动冲击、EMC 编号、寿命、变更控制、功能安全文档、数据许可）。
`QUALIFIED` 数量 = 0。

也就是说：**本轮无法从公开资料判断任何一款微小型 LiDAR 具备车规资格**。
这不是产品不好，而是证据面缺失——要往前走只能走 AEC-Q102 / ISO 16750 / CISPR 25
实测报告或自测，而不是继续读厂商主页。

与原有三硬约束结论并列看：重量/功耗超预算是**物理不可行**，
资格证据缺失是**未知**，两者不能混为一谈，也不能互相顶替。


## E1 取证方案（把 QUALIFIED=0 变成动作，而不是口号）

上面那句「只能走实测报告」如果没有排期与预算，等于没结论。现已落地：

- [docs/E1-EVIDENCE-PLAN.md](docs/E1-EVIDENCE-PLAN.md) — 执行顺序、外协必须收齐的五件套、
  标准适用性的诚实声明（AEC-Q102 是**器件级**，不得引用为模组认证）
- [ledger/e1_actions.csv](ledger/e1_actions.csv) — 17 行行动表：方法 / 标准 / 样品 /
  周期 / 费用 / **闭环判据（closes_when 一律要求台账出现 E1 记录）**
- [tests/test_e1_plan.py](tests/test_e1_plan.py) — 11 项锁：覆盖完整性 + 估算不得冒充报价 +
  **方案存在不得改变资格判定**（四条变异对照已验：删覆盖行/改已询价/伪造 E1/删新增项声明均被抓）

量级（**估算-未询价**）：预算合计 31.7 万 ~ 79.6 万元；串行 99 周，
并行外协关键路径 26 周（由加速寿命 HTOL 支配）。这些数字只用于判断「做不做」，
不得当报价引用；询价后新增 quoted_* 列，不就地覆盖估算。


## 尽调函（E1 行动表第一批：文件审查三项）

行动表里最便宜、也最可能**直接否决**的一条路径是先要文件而不是先做试验：
`change_control`、`functional_safety_docs`、`data_license` 三项若供应商不给，
测得再好也不能晋级。现落成可发出的函与机器可读跟踪表：

| 文件 | 作用 |
|---|---|
| `external/letters/DDL-HESAI-JT16.md` | 致 Hesai（含 IEC 60825-1 人眼安全索取项） |
| `external/letters/DDL-LIVOX-MID360-HAPMINI.md` | 致 Livox（**两款型号各一份**，不接受集团通用件覆盖） |
| `ledger/ddl_requests.csv` | 9 条请求：vendor / 维度 / 索取文件清单 / 状态 / evidence_ref / 收到后落盘位置 |
| `tools/ddl_gate.py` | 覆盖门 + 状态自洽门 |

### 两条刻意的限制（防止"写了函=有进展"）

1. **函件状态全是 `DRAFT`，一封都没发出。** `ddl_gate.py` 只在
   `RECEIVED` 且带 `evidence_ref` 时才承认收到；`DRAFT`/`SENT` 填了
   `evidence_ref` 直接判自相矛盾。
2. **资格判定完全不受影响。** 测试 `TestQualificationUnmoved` 直接断言：
   两封函存在时 `QUALIFIED` 仍为 0、台账仍无 E1 行。
   （这与 `docs/E1-EVIDENCE-PLAN.md` 的原则一致：方案与请求都不是证据。）

函里写死了两条容易被供应商绕过的口子：许可条款**不接受"见官网"**（页面会变，
无法归档即无法复核）；未标注适用范围的 PPT 摘要按 E3 记录而**不是**证据。

### CI 里补了一条硬门

原 `ci.yml` 的测试步骤在"未声明依赖"时把失败降级成 `::warning::`——那是假门。
新增步骤直接跑 `unittest discover` + `qualification_gate.py` + `ddl_gate.py`，
`set -euo pipefail`，不接受降级。

测试：新增 13 项（`tests/test_ddl.py`），全量 **40 项 OK**；五条变异对照全被抓
（删 RECEIVED 出处检查 / 删 DRAFT 矛盾检查 / 删维度覆盖循环 / 放开状态白名单 /
台账伪造 RECEIVED）。其中"删维度覆盖循环"首轮**漏抓**——因为 `check()` 里还有一条
与行动表交叉核对的冗余检查在兜底，测试只断言 `problems` 非空就看不出来；
已改成断言具体消息，并把这条教训写在测试注释里。
