# LOOM — 里程碑开发计划

> 本文档是 Loom 项目的**可执行开发蓝图**。  
> 它建立在 `Loom_Project_Brief_v1.md`（功能设计）之上，补充了**工程纪律、分阶段节奏和 agent 协作规范**。  
> 阅读对象：Hermes（编排 agent）+ Claude Code（编码 agent）。

---

## 目录

1. [项目路线图](#1-项目路线图)
2. [工程硬约束](#2-工程硬约束)
3. [里程碑详细设计](#3-里程碑详细设计)
4. [任务卡片规范](#4-任务卡片规范)
5. [Agent 协作规范](#5-agent-协作规范)
6. [进度记录模板](#6-进度记录模板)
7. [附录：ADR 模板](#7-附录adr-模板)

---

## 1. 项目路线图

### 1.1 愿景（不变）

Loom 是面向 A 股低频交易者的**多 Agent 产业链穿透交易决策辅助系统**。  
核心理念：将独立投资者的研究质量逼近专业研究员水平。

### 1.2 分阶段节奏

| 阶段 | 里程碑 | 核心目标 | 预计周期 |
|------|--------|----------|----------|
| **Phase A：地基** | **M0 — 项目脚手架** | 目录结构、配置、日志、数据库连接、Claude API 封装、测试框架、ADR 模板 | **3–5 天** |
| | **M1 — 数据层 + Scout** | 能入库的原始数据 + 事实抽取闭环 + 第一个可运行 demo | 1–2 周 |
| **Phase B：分析师** | **M2 — Analyst + 假设管理** | 核心分析引擎、假设生命周期、Scout↔Analyst 联动 | 2–3 周 |
| **Phase C：对抗** | **M3 — 图数据库 + Red Team** | 产业链图谱上线、对抗式论证 | 2–3 周 |
| **Phase D：闭环** | **M4 — 编排层 + 全链路调度** | 状态机调度、配额控制、可观测性 | 2–3 周 |
| | **M5 — Auditor + 自我进化** | 质量审计、认知档案、持续改进闭环 | 2–3 周 |
| **Phase E：交付** | **M6 — 用户层 + 生产化** | CLI、Web UI、容器化部署 | 2–4 周 |

### 1.3 里程碑依赖关系

```
M0 ──→ M1 ──→ M2 ──→ M3 ──→ M4 ──→ M5 ──→ M6
      ↗
  （M0 完成后 M1 和部分基础设施可并行）
```

**硬规则**：未通过里程碑验收，不得开始下一个里程碑。

---

## 2. 工程硬约束

### 2.1 开发顺序

**绝对不允许跳过里程碑**。每个里程碑必须通过验收（checklist 全部完成 + smoke test 通过）才能进入下一个。

**里程碑内的任务按编号顺序执行**。任务卡片中标注 `depends: [T-xxx]` 的任务必须等依赖完成。

### 2.2 目录结构规范

```
loom/
├── src/loom/                  # 所有业务代码
│   ├── __init__.py
│   ├── config.py              # 配置管理（M0）
│   ├── exceptions.py          # 统一异常层次（M0）
│   ├── log.py                 # 结构化日志 + trace_id（M0）
│   ├── api/                   # Claude API 封装（M0）
│   │   ├── __init__.py
│   │   └── claude_client.py
│   ├── data/                  # 数据层（M1 起）
│   │   ├── __init__.py
│   │   ├── models/            # Pydantic schemas
│   │   ├── db/                # 数据库连接和 ORM
│   │   │   ├── __init__.py
│   │   │   ├── connection.py
│   │   │   └── migrations/    # 数据库迁移脚本
│   │   └── ingestion/         # 数据采集器
│   ├── agents/                # Agent 实现（M1 起）
│   │   ├── __init__.py
│   │   ├── base.py            # BaseAgent 抽象基类
│   │   ├── scout.py
│   │   ├── analyst.py
│   │   ├── red_team.py
│   │   └── auditor.py
│   ├── orchestrator/          # 编排层（M4）
│   │   ├── __init__.py
│   │   ├── state_machine.py
│   │   ├── scheduler.py
│   │   └── quota.py
│   ├── graph/                 # 图数据库（M3）
│   │   ├── __init__.py
│   │   ├── schema.py
│   │   └── queries.py
│   └── api_server/            # FastAPI 服务（M6）
│       ├── __init__.py
│       └── main.py
├── tests/                     # 测试代码
│   ├── conftest.py            # 全局 fixtures
│   ├── unit/                  # 单元测试
│   ├── integration/           # 集成测试
│   └── smoke/                 # 冒烟测试
├── scripts/                   # 运维脚本
│   ├── init_db.py             # 数据库初始化
│   └── seed_graph.py          # 图谱种子数据
├── docs/                      # 项目文档
│   ├── ARCHITECTURE.md        # 架构决策记录
│   ├── CONVENTIONS.md         # 编码规范
│   ├── adr/                   # 架构决策记录
│   │   ├── ADR-001-sqlite-mvp.md
│   │   ├── ADR-002-pydantic-schemas.md
│   │   └── ADR-003-claude-api-wrapper.md
│   └── milestones/            # 里程碑进度记录
│       ├── M0-progress.md
│       └── ...
├── pyproject.toml
├── docker-compose.yml         # M3+ 阶段引入
├── .env.example
├── .gitignore
└── README.md
```

### 2.3 代码规范

- **类型注解**：所有公开函数必须有完整的类型注解
- **Docstring**：Google 风格，公开 API 必须有
- **异常处理**：使用统一的异常层次（`loom.exceptions`）
- **日志**：使用 `loguru`，所有日志必须包含 `trace_id`
- **配置**：所有配置通过 `pydantic-settings` 管理，不允许硬编码
- **测试**：每个任务完成后必须有对应的测试

### 2.4 Git 规范

```
feat: 新功能
fix: 修复
refactor: 重构
test: 测试
docs: 文档
chore: 构建/工具
```

每个任务完成后一个 commit，commit message 格式：`[M0-T001] feat: 项目初始化脚手架`

---

## 3. 里程碑详细设计

---

### M0 — 项目脚手架

> **目标**：搭建一个**可运行、可测试、可扩展**的项目骨架。  
> **完成后**：`pytest` 能跑通，`smoke_test` 能调通 Claude API，日志能看到 trace_id。

#### M0-验收清单

| # | 检查项 | 验收方式 |
|---|--------|----------|
| 1 | `pytest tests/ -v` 全部通过 | 终端输出 |
| 2 | `python tests/smoke/test_smoke.py` 能调通 Claude API | 返回非空响应 |
| 3 | 日志输出包含 `trace_id` 字段 | 日志文件/控制台 |
| 4 | `docs/ARCHITECTURE.md` 存在且描述当前架构 | 文件检查 |
| 5 | `docs/CONVENTIONS.md` 存在且描述编码规范 | 文件检查 |
| 6 | 3 篇 ADR 存在 | 文件检查 |

#### M0-依赖清单

```
# 仅 M0 阶段需要的依赖，不多不少
anthropic          # Claude API
pydantic           # 数据校验
pydantic-settings  # 配置管理
loguru             # 日志
pytest             # 测试框架
pytest-asyncio     # 异步测试
httpx              # HTTP 客户端（Claude API 底层）
```

#### M0-任务列表

##### T-000：项目初始化脚手架

```
状态: [ ] 未开始
预计: 0.5 天
前置: 无
```

**要做**：
1. 创建完整目录结构（见 §2.2）
2. 初始化 `pyproject.toml`（hatchling 构建，依赖见 M0-依赖清单）
3. 创建 `.env.example`（仅 M0 阶段需要的变量）
4. 创建 `.gitignore`
5. 初始化 git 仓库
6. 创建 `README.md`（项目简介 + 快速开始）

**不允许做**：
- 安装非 M0 阶段的依赖
- 创建未来里程碑的实现文件（空文件可以，实现代码不行）

**完成标准**：
- `uv sync` 成功
- `pytest` 能发现测试文件（即使 0 个测试）

---

##### T-001：配置管理

```
状态: [ ] 未开始
预计: 0.5 天
前置: [T-000]
```

**要做**：
1. 实现 `src/loom/config.py`：使用 `pydantic-settings` 的 `BaseSettings`
2. 管理以下配置项：
   - `ANTHROPIC_API_KEY` — 必填
   - `ANTHROPIC_BASE_URL` — 可选，默认 `https://api.anthropic.com`
   - `CLAUDE_MODEL` — 默认 `claude-sonnet-4-20250514`
   - `CLAUDE_MAX_TOKENS` — 默认 `4096`
   - `LOG_LEVEL` — 默认 `INFO`
   - `LOG_FILE` — 可选，日志文件路径
   - `TRACE_ENABLED` — 默认 `True`
   - `DB_PATH` — SQLite 数据库路径，默认 `data/loom.db`
3. 编写单元测试：`tests/unit/test_config.py`

**不允许做**：
- 硬编码任何配置值
- 使用 `os.environ` 直接读取（必须通过 pydantic-settings）

**完成标准**：
- `pytest tests/unit/test_config.py -v` 通过
- 缺少 `ANTHROPIC_API_KEY` 时有清晰的错误提示

---

##### T-002：日志与追踪

```
状态: [ ] 未开始
预计: 0.5 天
前置: [T-001]
```

**要做**：
1. 实现 `src/loom/log.py`：
   - 基于 `loguru` 的结构化日志
   - 自动注入 `trace_id`（UUID4）到每条日志
   - 支持控制台输出（开发模式）和文件输出（生产模式）
   - 日志格式包含：时间、级别、trace_id、模块、消息
2. 实现 trace context 管理：
   - `set_trace_id(trace_id: str)` — 设置当前 trace
   - `get_trace_id() -> str` — 获取当前 trace
   - 使用 `contextvars` 实现异步安全
3. 编写单元测试：`tests/unit/test_log.py`

**不允许做**：
- 使用 `print()` 输出日志
- 全局变量管理 trace 状态（必须用 contextvars）

**完成标准**：
- `pytest tests/unit/test_log.py -v` 通过
- 日志输出示例：`2026-05-11 08:30:00 | INFO | trace_id=abc123 | loom.config | Config loaded`

---

##### T-003：Claude API 封装

```
状态: [ ] 未开始
预计: 1 天
前置: [T-001, T-002]
```

**要做**：
1. 实现 `src/loom/api/claude_client.py`：
   - 封装 `anthropic` SDK 的同步和异步调用
   - 自动注入 trace_id 到请求 metadata
   - 统一的错误处理和重试逻辑（指数退避，最多 3 次）
   - 请求/响应日志记录
   - 支持流式和非流式调用
2. 定义统一的响应模型（Pydantic）：
   - `ClaudeResponse`：包含 `content`, `model`, `usage`, `trace_id`
3. 编写单元测试：`tests/unit/test_claude_client.py`
   - Mock Anthropic API，不真实调用
4. 编写冒烟测试：`tests/smoke/test_smoke.py`
   - 真实调用 Claude API，验证连通性
   - 使用 `@pytest.mark.smoke` 标记，默认跳过

**不允许做**：
- 在业务代码中直接使用 `anthropic.Anthropic()`
- 静默吞掉 API 错误
- 硬编码 model 名称（从配置读取）

**完成标准**：
- `pytest tests/unit/test_claude_client.py -v` 通过
- `pytest tests/smoke/ -v -m smoke` 能调通 Claude API

---

##### T-004：测试基础设施

```
状态: [ ] 未开始
预计: 0.5 天
前置: [T-000]
```

**要做**：
1. 配置 `tests/conftest.py`：
   - 全局 fixtures（临时目录、mock 配置等）
   - 自动加载 `.env.test`（如果存在）
2. 配置 `pyproject.toml` 中的 pytest 设置：
   - 测试路径：`tests/`
   - 异步模式：`asyncio_mode = "auto"`
   - 标记注册：`smoke`, `integration`
3. 创建 `.env.example` 的测试版本说明

**完成标准**：
- `pytest --co` 能正确发现所有测试
- `pytest -v` 运行不报配置错误

---

##### T-005：冒烟测试与文档

```
状态: [ ] 未开始
预计: 0.5 天
前置: [T-003, T-004]
```

**要做**：
1. 完善 `tests/smoke/test_smoke.py`：
   - 测试 Claude API 连通性
   - 测试配置加载
   - 测试日志 trace_id 注入
2. 创建 `docs/ARCHITECTURE.md`：描述当前架构和设计决策
3. 创建 `docs/CONVENTIONS.md`：编码规范和最佳实践
4. 创建 3 篇 ADR：
   - `ADR-001-sqlite-mvp.md`：为什么 MVP 用 SQLite
   - `ADR-002-pydantic-schemas.md`：为什么用 Pydantic 管理所有 schema
   - `ADR-003-claude-api-wrapper.md`：为什么封装 Claude API
5. 创建 `docs/milestones/M0-progress.md`：记录 M0 的完成情况

**完成标准**：
- 所有冒烟测试通过
- 所有文档存在且内容完整
- M0 验收清单全部勾选

---

## 4. 任务卡片规范

每个任务必须包含以下字段：

```markdown
##### T-XXX：任务标题

状态: [ ] 未开始 / [~] 进行中 / [x] 完成
预计: X 天
前置: [T-xxx]（依赖的任务）
分支: feat/M0-TXXX-简短描述

要做：
1. 具体步骤 1
2. 具体步骤 2

不允许做：
- 限制条件 1
- 限制条件 2

完成标准：
- 验收条件 1
- 验收条件 2
```

---

## 5. Agent 协作规范

### 5.1 Hermes（编排 Agent）职责

- 分配任务给 Claude Code
- 监控任务进度
- 验收任务完成情况
- 维护里程碑进度记录
- 协调多个 Claude Code 实例（如果并行）

### 5.2 Claude Code（编码 Agent）职责

- 按任务卡片执行编码
- 遵守"不允许做"约束
- 编写测试
- 提交代码（遵循 Git 规范）
- 报告完成状态

### 5.3 必须遵守的规则

1. **任务未完成不得提交**：每个任务必须通过所有完成标准
2. **依赖未满足不得开始**：严格按照前置依赖执行
3. **约束必须遵守**：任务卡片中的"不允许做"是硬约束
4. **代码必须测试**：没有测试的代码不算完成
5. **文档必须同步**：代码变更必须同步更新文档

### 5.4 不允许的行为

1. 跳过里程碑
2. 未经验收开始下一个任务
3. 违反"不允许做"约束
4. 提交未测试的代码
5. 硬编码配置值
6. 使用 print 代替日志
7. 静默吞掉错误
