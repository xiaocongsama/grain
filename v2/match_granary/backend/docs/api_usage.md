# 粮食仓储智能感知与安全管控平台 —— 接口使用说明

## 1. 基础信息
*   **基础 URL**: `http://localhost:8000/api/v1`
*   **文档地址 (Swagger)**: `http://localhost:8000/docs`
*   **Redoc**: `http://localhost:8000/redoc`

## 2. 核心接口说明

### 2.1 仓位管理 (`/bin`)
*   `GET /bin/{bin_id}`: 获取单个仓位详情（含当前粮食、设备及传感器状态）。
*   `GET /warehouse/{warehouse_id}/bins`: 获取指定粮库的所有仓位列表。

### 2.2 数据获取 (`/data`)
*   `POST /data/env/history`: 查询历史温湿度数据（支持仓位 ID 与时间范围）。
*   `POST /data/gas/history`: 查询历史气体数据（CO₂/PH₃）。

### 2.3 智能体接口 (`/agent`)
*   `GET /agent/status`: 查看智能体运行状态。
*   `GET /agent/decisions/latest`: 获取最新的 AI 决策记录及推理链。
*   `POST /agent/trigger`: 手动触发一次针对特定仓位的 AI 分析。

### 2.4 告警接口 (`/alert`)
*   `GET /alert/list`: 查询历史及活跃告警。
*   `POST /alert/{alert_id}/handle`: 确认处理告警，记录处理状态。

### 2.5 溯源接口 (`/trace`)
*   `GET /trace/{batch_id}`: 获取指定批次粮食的全链路事件时间轴。

## 3. 测试指南 (Apifox)
1.  **导入 OpenAPI**: 在 Apifox 中导入 `http://localhost:8000/api/v1/openapi.json`。
2.  **设置环境**: 将 Base URL 设置为 `http://localhost:8000/api/v1`。
3.  **运行测试**: 依次测试仓位列表 -> 实时数据上报 -> AI 触发分析 -> 告警查看流程。
