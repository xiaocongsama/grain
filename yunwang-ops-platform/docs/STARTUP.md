# 启动与环境

## 前置条件

- Docker Desktop（用于 Neo4j）
- Python 3.10+
- Node.js 18+（前端）
- 可选：本地 [Ollama](https://ollama.com/)（未配置百炼时作推理备用）
- 赛场推荐：阿里云百炼 API Key（环境变量 `DASHSCOPE_API_KEY`）

## 1. Neo4j

在 `**yunwang-ops-platform**` 根目录：

```powershell
docker compose up -d
```

默认账号：`neo4j` / `changeme`（可在 `docker-compose.yml` 修改，并与 `.env` 保持一致）。

浏览器控制台：`http://localhost:7474`。

## 2. 环境变量

```powershell
copy .env.example .env
```

编辑 `.env`：

- `DASHSCOPE_API_KEY`：百炼平台密钥（embedding + 对话均走 DashScope）
- `NEO4J_*`：与 Docker 中配置一致

## 3. 后端 FastAPI

```powershell
cd backend
py -3 -m pip install -r requirements.txt
$env:PYTHONPATH = "."
py -3 -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

健康检查：`http://127.0.0.1:8000/health`。

若启动时日志提示 Neo4j 未就绪，请先确认容器已运行且密码一致。

## 4. gRPC 告警服务（5G 网关 / 采tab控侧模拟）

**新终端**，仍在 `backend` 目录：

```powershell
$env:PYTHONPATH = "."
py -3 -m app.grpc_server.alert_stream_server
```

默认监听 `0.0.0.0:50051`。

### 若提示缺少 gRPC 生成代码

在 `backend` 目录执行：

```powershell
py -3 -m grpc_tools.protoc -I proto --python_out=app/grpc_gen --grpc_python_out=app/grpc_gen proto/alert_gateway.proto
```

将 `app/grpc_gen/alert_gateway_pb2_grpc.py` 顶部改为相对导入：

```python
from . import alert_gateway_pb2 as alert__gateway__pb2
```

（`protoc` 默认生成 `import alert_gateway_pb2`，在 `app.grpc_gen` 包内会 **ModuleNotFoundError**，服务端误报「缺少生成代码」。）

或直接在仓库根目录执行 `**scripts/gen_proto.ps1`**，会在生成后自动替换该行。

### 推送测试告警

```powershell
$env:PYTHONPATH = "."
py -3 tools/grpc_client_demo.py
```

写入成功后，可通过 REST `GET http://127.0.0.1:8000/api/alerts/recent` 查看。

## 5. 前端

```powershell
cd frontend
npm install
npm run dev
```

浏览器打开 `http://127.0.0.1:5173`。Vite 已将 `/api` 代理到 `8000`。

## 6. 联调清单


| 步骤       | 验证                                   |
| -------- | ------------------------------------ |
| Neo4j up | `7474` / `7687` 端口可访问                |
| FastAPI  | `/health`、`/api/servers` 有数据         |
| gRPC     | 运行 demo 后 `/api/alerts/recent` 出现新告警 |
| 百炼       | 配置 Key 后 `/api/rag/search` 返回非占位推理文本 |


## 7. 生产注意（赛场外）

- gRPC 需 TLS 与鉴权；切勿将 `.env` 提交仓库
- Neo4j 默认口令必须修改；限制仅内网访问

## 8. Neo4j 认证失败（AuthError）

若出现 `Neo.ClientError.Security.Unauthorized` / `authentication failure`：

1. 在 `**yunwang-ops-platform/.env**` 或 `**backend/.env**` 中设置 `**NEO4J_PASSWORD=**` 为**当前数据库真实密码**（程序会依次读取这两处，后者覆盖前者）。
2. 使用本仓库 `docker-compose` 时，默认用户 `**neo4j`**、密码 `**changeme`**（与 `docker-compose.yml` 里 `NEO4J_AUTH` 一致）。
3. 若曾用 Neo4j Browser **首次登录改过密码**，或 Neo4j Desktop 自建实例，密码不是 `changeme` 时，必须在 `.env` 里写成你设的那一串。

