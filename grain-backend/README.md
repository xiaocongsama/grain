# Grain Backend - AI 记忆增强服务

该服务是粮食仓储智能监测系统的一部分，负责从数据库中检索粮食批次的静态特征和历史记录，并为 AI 模型提供增强的上下文数据。

## 功能特性

- **粮食溯源接口**：查询特定批次粮食的品种、产地、入库时间等静态信息。
- **AI 特征增强接口**：将实时传感器数据与历史记录、静态特征结合，构建完整的 AI 推理上下文。
- **历史日志记录**：支持添加和记录粮食在储存过程中的异常事件（如虫害、高温等）。
- **演示数据初始化**：首次启动时自动创建数据库表并注入演示数据。

## 技术栈

- **Python 3.x**
- **Flask**: Web 框架
- **Flask-SQLAlchemy**: ORM 数据库管理
- **PyMySQL**: MySQL 驱动

## 运行要求

1. **数据库**：
   - 需要一个运行中的 MySQL 数据库。
   - 默认数据库名为 `grain_intelligence_db`。
   - 默认连接字符串为 `mysql+pymysql://root:password@localhost/grain_intelligence_db`（请根据实际情况修改 [ai_memory_service.py](file:///f:/code/grain/grain-backend/ai_memory_service.py) 第 10 行）。

2. **安装依赖**：
   ```bash
   pip install flask flask-sqlalchemy pymysql
   ```

## 启动服务

在 `grain-backend` 目录下执行：
```bash
python ai_memory_service.py
```

服务将默认运行在 `http://localhost:5000`。

## API 接口示例

### 1. 溯源查询
- **URL**: `GET /api/v1/traceability/<batch_code>`
- **示例**: `GET /api/v1/traceability/2023-HENAN-001`

### 2. AI 特征增强（供 AI 模型调用）
- **URL**: `POST /api/v1/ai/inference_input`
- **Payload**:
  ```json
  {
    "batch_code": "2023-HENAN-001",
    "sensor_temp": 28.5,
    "sensor_humi": 65.0
  }
  ```

### 3. 添加历史记录
- **URL**: `POST /api/v1/logs/add`
- **Payload**:
  ```json
  {
    "batch_id": 1,
    "event_type": "PEST",
    "description": "发现少量玉米象"
  }
  ```
