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
