# 开发手册

## 角色分工（建议）


| 角色         | 主要职责                                                      |
| ---------- | --------------------------------------------------------- |
| 前端开发工程师    | Three.js / R3F 大屏、与服务端联调、可视化交互与性能                         |
| 大模型应用开发工程师 | 百炼与 Ollama 统一封装、RAG、Neo4j schema、Prompt、gRPC 与 FastAPI 编排 |


## 环境变量约定

详见根目录 `.env.example`。代码通过 `pydantic-settings` 读取，字段名为小写加下划线，对应环境变量大写，例如 `neo4j_uri` ← `NEO4J_URI`。

## REST API 摘要


| 方法   | 路径                       | 说明                                                                   |
| ---- | ------------------------ | -------------------------------------------------------------------- |
| GET  | `/health`                | 存活探测                                                                 |
| GET  | `/api/servers`           | 服务器列表（驱动大屏机架）                                                        |
| GET  | `/api/alerts/recent`     | 最近 gRPC 入库告警                                                         |
| POST | `/api/rag/search`        | Body: `{ "symptom": "...", "top_k": 5 }`                             |
| POST | `/api/knowledge/deposit` | Body: `server_id`, `symptom_text`, `root_cause`, `solution`, `tags?` |


## Neo4j 模型（当前）

- `Server(id)`：机柜内节点
- `Alert`：`TARGETS`→`Server`
- `FaultRecord`：`OCCURRED_ON`→`Server`，属性含 `symptom_text`、`embedding_json` 等

后续可在 `neo4j_store.py` 中增加 `:DEPENDS_ON`、`:SAME_RACK` 等关系以强化图检索。

## gRPC

- 修改 `proto/alert_gateway.proto` 后重新运行 `grpc_tools.protoc`，并修复相对导入（见 STARTUP.md）。
- 生产环境：`add_secure_port` + 令牌或 mTLS。

## 前端代理

`vite.config.ts` 中将 `/api` 转发到 `127.0.0.1:8000`，避免 CORS 困扰；部署生产时改为同域 Nginx 反代。

## 代码风格

- Python：类型注解、FastAPI 依赖注入可逐步引入
- TS：`strict` 已开启，禁止 `any` 扩散（现有 `matches: unknown[]` 可在迭代中细化类型）

## 测试建议

- gRPC：`tools/grpc_client_demo.py`
- RAG：先 `deposit` 一条与现象高度相似的历史工单，再 `search` 验证排序与 synthesis