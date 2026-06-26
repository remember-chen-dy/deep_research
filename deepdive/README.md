# DeepDive — 多 Agent 协作深度研究系统

基于 deepagents 框架和 LangGraph 编排引擎，构建了一个多场景深度研究平台。系统支持通用研究、学术论文分析、技术选型对比、市场行业分析等多种研究场景，通过主-子 Agent 协作架构自动拆分任务、并行检索、对抗审查，输出带引用的结构化研究报告。

## 功能特性

### Agent 架构
- 主-子 Agent 协作架构，支持动态任务拆分和 LLM 驱动的智能路由
- 迭代式自我纠错，Critique Agent 审查后触发补充研究闭环
- 可配置 Agent 平台，支持通过 API 动态管理 Agent、工具和研究模板

### 检索与缓存
- 多源检索策略，根据查询语义自动路由至最优数据源
- 基于 Qdrant 的语义缓存，相似查询命中缓存直接返回

### 工程能力
- FastAPI 异步服务 + SSE 流式输出
- PostgreSQL 持久化存储
- LangSmith 全链路可观测
- Docker Compose 一键部署

## 技术栈

| 组件 | 技术 |
|------|------|
| Agent 框架 | deepagents、LangGraph |
| 后端 | FastAPI、SSE |
| 主数据库 | PostgreSQL |
| 向量数据库 | Qdrant |
| 可观测 | LangSmith |
| 部署 | Docker Compose |

## 快速开始

### 环境要求
- Python 3.11+
- Docker & Docker Compose

### 安装

```bash
# 克隆项目
git clone <repo-url>
cd deepdive

# 安装依赖
uv sync

# 配置环境变量
cp .env.example .env
# 编辑 .env 填入你的 API Key
```

### 启动服务

```bash
# 启动数据库和向量数据库
docker-compose up -d postgres qdrant

# 启动 API 服务
uv run python main.py
```

访问 http://localhost:8000/docs 查看 API 文档。

### Docker Compose 一键部署

```bash
docker-compose up -d
```

## 项目结构

```
deepdive/
├── main.py                  # uvicorn 入口
├── config.py                # 环境变量配置
├── pyproject.toml           # 依赖管理
├── docker-compose.yml       # 容器编排
│
├── api/
│   ├── main.py              # FastAPI app
│   ├── schemas.py           # 请求/响应模型
│   ├── sse.py               # SSE 流式事件
│   └── routes/
│       ├── research.py      # 研究接口
│       └── models.py        # 模型接口
│
├── agent/
│   ├── core.py              # Agent 构建与执行
│   ├── prompts.py           # 提示词模板
│   ├── tools.py             # 搜索工具
│   ├── cache.py             # 语义缓存
│   ├── metrics.py           # 指标统计
│   └── callbacks.py         # LangGraph 回调
│
└── db/
    └── models.py            # 数据库模型
```

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/research` | 提交研究任务 |
| GET | `/api/research/{id}/stream` | SSE 流式进度 |
| GET | `/api/research/{id}` | 获取研究结果 |
| GET | `/api/research` | 研究历史列表 |
| DELETE | `/api/research/{id}` | 删除研究记录 |
| GET | `/api/models` | 可用模型列表 |
| GET | `/api/agents` | Agent 配置列表 |
| POST | `/api/agents` | 创建 Agent |
| GET | `/api/templates` | 研究模板列表 |
| POST | `/api/templates` | 创建研究模板 |
| GET | `/health` | 健康检查 |

## License

MIT
