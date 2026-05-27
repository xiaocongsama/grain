# 项目结构

```
yunwang-ops-platform/
├── README.md
├── docker-compose.yml          # Neo4j 单机编排
├── .env.example
├── backend/
│   ├── requirements.txt
│   ├── proto/
│   │   └── alert_gateway.proto # 网关 gRPC 契约（流式告警）
│   ├── app/
│   │   ├── main.py             # FastAPI 入口、CORS、启动种子数据
│   │   ├── config.py           # 环境变量（百炼、Neo4j、gRPC）
│   │   ├── api/                # REST 路由
│   │   │   ├── ops_view.py     # /api/servers 拓扑
│   │   │   ├── alerts.py       # /api/alerts/recent
│   │   │   ├── rag.py          # /api/rag/search
│   │   │   └── knowledge.py    # /api/knowledge/deposit 知识沉淀
│   │   ├── services/
│   │   │   ├── neo4j_store.py  # 图库读写、告警入库
│   │   │   ├── llm_service.py  # DashScope / Ollama、向量
│   │   │   └── rag_service.py   # RAG 编排
│   │   ├── grpc_server/
│   │   │   └── alert_stream_server.py
│   │   └── grpc_gen/           # protoc 生成（勿手改逻辑）
│   └── tools/
│       └── grpc_client_demo.py # 模拟网关推流
├── frontend/
│   ├── vite.config.ts           # 开发代理到 FastAPI
│   └── src/
│       ├── App.tsx               # 大屏布局：三维场景 + 知识侧栏
│       ├── scene/
│       │   └── DataCenterScene.tsx  # 机架、巡检智能体（红点）
│       └── ui/
│           └── KnowledgePanel.tsx   # 检索与闭环入库
└── docs/                        # 赛事与工程文档
```

## 数据流简述

1. **发现**：`AlertIngest.StreamAlerts`（gRPC 双向流）→ `neo4j_store.insert_alert_event` → 图上的 `Alert`→`Server`。
2. **定位**：前端拉取 `/api/servers`，在三维场景中绑定机架；选手点击机架 → 智能体移动 → 侧栏展示该节点并触发 RAG。
3. **协同**：处置完成后 `POST /api/knowledge/deposit` → `FaultRecord` 节点 + embedding → 后续 `POST /api/rag/search` 综合向量与 Cypher 文本召回。

## 扩展建议（真实网元）

- 将 `RACK_LAYOUT` 改为后端字段（`Server.x / y / z`），由 CMDB 或采集程序写入 Neo4j
- gRPC 网关拆分为独立进程，与采控/5G 网管对接真实 Topic

