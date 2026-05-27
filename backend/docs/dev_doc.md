# 粮食仓储智能感知与安全管控平台 —— 开发文档

## 1. 技术栈说明
*   **Web 框架**: [FastAPI](https://fastapi.tiangolo.com/) (Python 3.9+)
*   **数据库**: MySQL (通过 [SQLAlchemy](https://www.sqlalchemy.org/) + [aiomysql](https://github.com/aio-libs/aiomysql))
*   **AI 引擎**: ReAct 推理框架（模拟实现）
*   **数据模型**: [Pydantic v2](https://docs.pydantic.dev/) (数据验证与转换)
*   **部署**: Uvicorn (ASGI 服务器)

## 2. 核心架构设计

### 2.1 数据流架构
1.  **感知上报**：边缘模拟层通过 `/api/v1/edge/report` 上报环境、气体及 LSTM 预测结果。
2.  **持久化**：后端接收数据，存入时序表（`env_data`, `gas_data`）。
3.  **智能体处理**：
    *   接收数据后，智能体触发 ReAct 推理引擎。
    *   调用 `PestPredictionTool`, `QualityDiagnosisTool` 等工具。
    *   生成决策建议（如：建议开启 3 号风机）。
4.  **业务响应**：
    *   如果置信度高且符合策略，自动下发控制指令。
    *   如果不符合，生成告警供人工审批。

### 2.2 ReAct 推理逻辑
*   **Observation**: 监测温湿度持续上升。
*   **Thought**: "检测到温度异常，可能存在虫害风险，需调用虫害预测工具。"
*   **Action**: `call PestPredictionTool(bin_id=3)`。
*   **Result**: 72 小时内虫害概率 0.85。
*   **Final Action**: 开启通风机，生成风险报告。

## 3. 注意事项
*   **数据模拟**：项目启动前，请确保本地或远程有 MySQL 实例运行。
*   **数据库配置**：在 `app/core/config.py` 文件中，请将 `DATABASE_URL` 修改为您的实际 MySQL 连接字符串，并预先在 MySQL 中创建对应的数据库（如 `grain_management`）。然后运行 `python app/db/init_db.py` 进行数据初始化。
*   **扩展性**：如需接入真实设备，只需将边缘上报的 HTTP 请求替换为真实的 MQTT 接入。
*   **安全提示**：在生产环境中，请务必开启认证（如 OAuth2）及数据库加密。


$env:PYTHONPATH="."; E:\soft\anaconda\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000