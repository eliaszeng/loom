# M1 — 数据层 + Scout

> **目标**：原始数据能入库，Scout 能抽取事实，第一个可运行 demo。  
> **完成后**：运行 `python scripts/demo_m1.py` 能看到：akshare 拉数据 → 入库 → Scout 抽取事实 → 输出结果。

## M1-依赖清单

在 M0 基础上新增：
```
sqlalchemy>=2.0      # ORM（替代直接 SQL）
aiosqlite            # 异步 SQLite 驱动
akshare              # A 股数据源
pandas               # 数据处理（akshare 依赖）
```

## M1-验收清单

| # | 检查项 | 验收方式 |
|---|--------|----------|
| 1 | `pytest tests/ -v` 全部通过（含新增测试） | 终端输出 |
| 2 | `python scripts/init_db.py` 能创建 SQLite 数据库和所有表 | 文件存在 + 表结构正确 |
| 3 | Scout agent 能从原始文本抽取结构化事实 | 单元测试 + demo 脚本 |
| 4 | ImportanceScorer 能对事件评分 | 单元测试 |
| 5 | akshare 采集器能拉取 A 股数据 | 集成测试（mock） |
| 6 | 端到端 demo 跑通 | `python scripts/demo_m1.py` 输出非空 |

## M1-任务列表

### T-100：Pydantic 数据模型

```
状态: [ ] 未开始
预计: 1 天
前置: M0 完成
```

**要做**：
1. 实现 `src/loom/data/models/raw_event.py` — RawEvent 模型
   - 字段：event_id, source_type, source_url, source_credibility, raw_content, raw_title, published_at, ingested_at, processing_status, metadata
   - source_type 枚举：announcement, news, research, policy, overseas
   - processing_status 枚举：pending, scout_done, analyst_done, archived
2. 实现 `src/loom/data/models/extracted_fact.py` — ExtractedFact 模型
   - 字段：fact_id, event_id, subject, predicate, object, fact_time, confidence, raw_quote, matched_graph_nodes, extracted_at
3. 实现 `src/loom/data/models/hypothesis.py` — Hypothesis 模型
   - 字段：hypothesis_id, title, narrative_chain, hypothesis_type, status, confidence, confidence_history, created_at, activated_at, closed_at, time_window_days, key_observations, falsification_conditions, target_pool, related_graph_nodes
   - status 枚举：observing, active, falsified, expired, fulfilled
   - hypothesis_type 枚举：fundamental, speculative, macro, event_driven
4. 实现 `src/loom/data/models/hypothesis_signal.py` — HypothesisSignal 模型
5. 实现 `src/loom/data/models/audit_record.py` — AuditRecord 模型
6. 实现 `src/loom/data/models/__init__.py` — 统一导出
7. 编写测试 `tests/unit/test_models.py`

**不允许做**：
- 使用 SQLAlchemy ORM 模型（M1 只用 Pydantic，ORM 在 T-101）
- 实现 Analyst/RedTeam/Auditor 的输入输出模型（后续里程碑）

**完成标准**：
- 所有模型可实例化、序列化、校验
- 测试覆盖必填字段缺失、类型错误、默认值

---

### T-101：SQLite 数据库连接与 ORM

```
状态: [ ] 未开始
预计: 1 天
前置: [T-100]
```

**要做**：
1. 实现 `src/loom/data/db/connection.py`：
   - `Database` 类，管理 SQLAlchemy async engine + session
   - `init_db()` — 创建所有表
   - `get_session()` — async context manager 获取 session
2. 实现 `src/loom/data/db/orm_models.py`：
   - SQLAlchemy ORM 模型，对应 Pydantic 模型的表结构
   - 表名：raw_events, extracted_facts, hypotheses, hypothesis_signals, audit_records
3. 实现 `src/loom/data/db/repositories.py`：
   - `RawEventRepository` — CRUD 操作
   - `ExtractedFactRepository` — CRUD 操作
   - `HypothesisRepository` — CRUD + 状态查询
4. 编写测试 `tests/unit/test_db.py`（使用内存 SQLite）

**不允许做**：
- 使用 PostgreSQL（M1 用 SQLite）
- 实现迁移工具（M1 用 init_db 直接建表）

**完成标准**：
- 内存 SQLite 测试通过
- Repository 的增删改查操作正确

---

### T-102：数据库初始化脚本

```
状态: [ ] 未开始
预计: 0.5 天
前置: [T-101]
```

**要做**：
1. 实现 `scripts/init_db.py`：
   - 读取配置中的 DB_PATH
   - 创建数据库文件和所有表
   - 输出建表结果
2. 编写测试验证脚本可执行

**完成标准**：
- `python scripts/init_db.py` 成功创建 `data/loom.db`
- 表结构与 ORM 模型一致

---

### T-103：akshare 数据采集器

```
状态: [ ] 未开始
预计: 1.5 天
前置: [T-100]
```

**要做**：
1. 实现 `src/loom/data/ingestion/base.py`：
   - `BaseCollector` 抽象基类
   - 定义 `collect() -> List[RawEvent]` 接口
2. 实现 `src/loom/data/ingestion/akshare_collector.py`：
   - `AkshareCollector(BaseCollector)`
   - 采集 A 股新闻（akshare stock_news_em）
   - 采集个股公告（akshare stock_notice_report）
   - 转换为 RawEvent 格式
   - 错误处理和日志
3. 编写测试 `tests/unit/test_akshare_collector.py`（mock akshare API）

**不允许做**：
- 真实调用 akshare API（单元测试必须 mock）
- 实现 tushare 采集器（后续里程碑）

**完成标准**：
- mock 测试通过
- 采集器能返回正确格式的 RawEvent 列表

---

### T-104：ImportanceScorer

```
状态: [ ] 未开始
预计: 0.5 天
前置: [T-100]
```

**要做**：
1. 实现 `src/loom/data/scorer.py`：
   - `ImportanceScorer` 类
   - `score(event: RawEvent) -> float` 方法
   - 评分规则（来自 Project Brief §4.3.1）：
     - 来源信誉 × 0.3
     - 关键词匹配（命中关注实体）+0.3
     - 来源类型加权（announcement 0.25, policy 0.2, research 0.15, overseas 0.15, news 0.1）
     - 数值密度 +0.15
   - `THRESHOLD_HIGH = 0.6`, `THRESHOLD_LOW = 0.3`
2. 编写测试 `tests/unit/test_scorer.py`

**完成标准**：
- 不同类型事件的评分符合预期
- 高重要性事件得分 > 0.6

---

### T-105：Scout Agent 实现

```
状态: [ ] 未开始
预计: 2 天
前置: [T-100, T-101, T-103, T-104]
```

**要做**：
1. 实现 `src/loom/agents/base.py`：
   - `BaseAgent` 抽象基类
   - 定义 `process(input_data) -> output_data` 接口
   - 集成 ClaudeClient、日志、trace_id
2. 实现 `src/loom/agents/scout.py`：
   - `ScoutAgent(BaseAgent)`
   - `ScoutInput` / `ScoutOutput` Pydantic 模型
   - System Prompt（来自 Project Brief §3.1.4）
   - 事实抽取逻辑
   - 输出校验（确保符合 Schema）
3. 编写测试 `tests/unit/test_scout.py`：
   - mock Claude API
   - 测试正常抽取、空内容、格式错误等边界情况

**不允许做**：
- 在 Scout 中做分析判断（只抽取事实）
- 硬编码 system prompt（从配置或常量读取）

**完成标准**：
- mock 测试通过
- Scout 能从原始文本输出结构化的 ExtractedFact 列表

---

### T-106：端到端 Demo

```
状态: [ ] 未开始
预计: 1 天
前置: [T-102, T-103, T-105]
```

**要做**：
1. 实现 `scripts/demo_m1.py`：
   - 初始化数据库
   - 用 akshare 拉取一条真实新闻
   - 转换为 RawEvent
   - ImportanceScorer 评分
   - 如果通过阈值，调用 Scout 抽取事实
   - 输出结果
2. 编写集成测试 `tests/integration/test_m1_pipeline.py`

**完成标准**：
- `python scripts/demo_m1.py` 能跑通并输出结果
- 集成测试通过
