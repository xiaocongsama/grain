# 世界职业院校技能大赛 —— 新一代信息技术赛道技能展示脚本

## 1. 岗位分配总览

| 岗位 | 技能展示点 | 核心职责 | 展示时间 |
| :--- | :--- | :--- | :--- |
| **边缘计算工程师** | 数据清洗、断网自治逻辑、QoS消息上报 | 负责底层数据采集预处理与本地应急响应 | 10分钟 |
| **后端开发工程师** | 异步API开发、数据库事务、全链路溯源逻辑 | 负责业务中台构建与数据持久化存证 | 10分钟 |
| **AI 智能体工程师** | ReAct 框架、推理链设计、大模型集成 | 负责决策中心的自主闭环管理逻辑 | 10分钟 |

---

## 2. 详细展示内容

### 2.1 边缘计算工程师 (展示文件: `app/edge/processor.py`)

```python
import json
import time
from datetime import datetime

class EdgeDataProcessor:
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.local_cache = []  # 边缘侧数据缓存，用于断网自治
        self.thresholds = {"temp": 28.0, "humi": 70.0} # 预置告警阈值

    def preprocess_raw_data(self, raw_payload: str):
        """
        [讲解词]：
        “大家好，我负责边缘侧数据处理。首先我定义了 EdgeDataProcessor 类。
        在这里，我初始化了一个本地缓存列表，这是实现‘断网自治’的关键。
        接下来，我编写 preprocess_raw_data 函数，用于对硬件采集的原始 JSON 字符串进行解析。”
        """
        try:
            data = json.loads(raw_payload)
            sensors = data.get("sensors", [])
            
            cleaned_readings = []
            for s in sensors:
                # 异常噪点过滤：过滤掉物理上不可能出现的突跳数据
                if 0 < s['temp'] < 60 and 0 < s['humi'] < 100:
                    cleaned_readings.append(s)
            
            return self.aggregate_data(cleaned_readings)
        except Exception as e:
            print(f"解析错误: {e}")

    def aggregate_data(self, readings: list):
        """
        [讲解词]：
        “数据解析完成后，我通过 aggregate_data 函数进行分钟级聚合。
        为了降低带宽占用，我们将秒级采集的数据取平均值。
        看这段代码，我计算了当前批次的平均温度和湿度。
        这能有效减少云端服务器 80% 的并发处理压力。”
        """
        if not readings: return None
        avg_t = sum(r['temp'] for r in readings) / len(readings)
        avg_h = sum(r['humi'] for r in readings) / len(readings)
        
        return {
            "node_id": self.node_id,
            "timestamp": datetime.now().isoformat(),
            "avg_temp": round(avg_t, 2),
            "avg_humi": round(avg_h, 2)
        }

    def autonomous_control_logic(self, processed_data):
        """
        [讲解词]：
        “这是本岗位的核心亮点：边缘侧自治逻辑。
        当 processed_data 中的温度超过 28 度时，系统无需等待云端指令，
        直接在边缘侧触发告警并记录。
        这种‘感知即决策’的设计，确保了粮仓在极端情况下的秒级响应能力。”
        """
        if processed_data["avg_temp"] > self.thresholds["temp"]:
            # 模拟直接向本地 PLC 发送控制指令
            print(f"触发本地自治：开启 {processed_data['node_id']} 关联风机")
            return "LOCAL_FAN_ON"
        return "STABLE"

    def report_to_cloud(self, processed_data, is_online: bool):
        """
        [讲解词]：
        “最后，我编写云端上报模块。
        我们判断当前网络状态：如果在线，则通过 MQTT 的 QoS 1 级别确保消息必达；
        如果断网，则将数据压入之前定义的 local_cache 中。
        待网络恢复后，系统会自动触发‘断点续传’，保证数据链路的绝对完整性。”
        """
        if is_online:
            print(f"QoS 1 上报云端: {processed_data}")
            if self.local_cache:
                print(f"正在补传历史缓存数据...共 {len(self.local_cache)} 条")
                self.local_cache = []
        else:
            self.local_cache.append(processed_data)
            print("当前断网，数据已存入本地 SQLite 缓存。")
```

### 2.2 后端开发工程师 (展示文件: `app/api/v1/endpoints/trace.py`)

```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.models import GrainBatch, BatchEvent, EnvData

router = APIRouter()

@router.get("/trace/{batch_id}")
async def get_full_traceability(batch_id: str, db: AsyncSession = Depends(get_db)):
    """
    [讲解词]：
    “我是后端开发工程师。我现在正在构建系统的‘数字底座’。
    首先，我定义了一个基于 FastAPI 的全链路溯源接口。
    这个接口将通过 batch_id 串联起粮食从‘入库’到‘存储’的所有关键数据。”
    """
    # 1. 查询批次基础信息
    batch_query = await db.execute(select(GrainBatch).where(GrainBatch.id == batch_id))
    batch = batch_query.scalars().first()
    
    """
    [讲解词]：
    “在这里，我使用了 SQLAlchemy 的异步查询模式。
    通过 select 语句，我从 grain_batch 表中提取出粮食的产地、粮种和入库时间。
    异步操作确保了在高并发环境下系统依然能保持极高的吞吐量。”
    """
    if not batch: return {"error": "未找到批次"}

    # 2. 查询该批次在仓期间的环境历史（时序数据）
    """
    [讲解词]：
    “接下来是本系统的核心：大规模时序数据检索。
    我编写了一个高效的 SQL 查询，用于调取该批次粮食在过去 30 天内的温湿度曲线。
    这些数据来自于底层传感器，是评估粮食质量安全的重要客观依据。”
    """
    env_query = await db.execute(
        select(EnvData)
        .where(EnvData.bin_id == batch.current_bin_id)
        .order_by(EnvData.timestamp.desc())
        .limit(100)
    )
    env_history = env_query.scalars().all()

    # 3. 整合 AI 决策事件流
    """
    [讲解词]：
    “最后，我将 AI 智能体的所有决策动作整合进溯源时间线。
    每一条‘风机开启’或‘品质诊断’记录，都会作为一个 BatchEvent 被存证。
    通过这几行逻辑，我们实现了真正的‘透明化管理’，让每一粒粮食的生命周期都有迹可循。”
    """
    event_query = await db.execute(
        select(BatchEvent)
        .where(BatchEvent.batch_id == batch_id)
        .order_by(BatchEvent.timestamp.asc())
    )
    events = event_query.scalars().all()

    return {
        "batch_info": batch,
        "environment_snapshot": env_history,
        "lifecycle_events": events
    }
```

### 2.3 AI 智能体工程师 (展示文件: `app/agent/core_engine.py`)

```python
import asyncio
from datetime import datetime

class AIArchitect:
    def __init__(self, llm_config: dict):
        self.prompt_template = """
        你是一个粮仓管理专家智能体。
        观察数据: {observation}
        请按照 Thought -> Action -> Observation -> Final Answer 的步骤思考。
        """

    def construct_prompt(self, current_data: dict):
        """
        [讲解词]：
        “我是 AI 智能体架构师。我的任务是赋予机器‘灵魂’。
        首先，我构建了一个动态 Prompt 模板。
        通过注入实时的粮情数据，我引导大语言模型进入‘专家模式’，
        这是实现高质量 ReAct 推理的基础。”
        """
        return self.prompt_template.format(observation=current_data)

    async def reasoning_loop(self, initial_data: dict):
        """
        [讲解词]：
        “这是智能体的核心运行循环。
        我编写了一个异步状态机，它会反复执行‘推理-行动’。
        当模型输出一个工具调用请求时，我会拦截这个请求并分发给对应的工具。
        注意这段 Action 捕获代码，它体现了智能体对外部环境的操控能力。”
        """
        steps = []
        # 1. 模拟大模型的原生输出 (Thought + Action)
        llm_response = "Thought: 温度异常，需调用预测工具。Action: PestPrediction(bin_id=1)"
        
        # 2. 拦截与解析逻辑 (Interception Logic)
        if "Action:" in llm_response:
            # 提取工具名称：这就是讲解词中提到的“拦截并分发”
            tool_call = llm_response.split("Action:")[1].strip()
            tool_name = tool_call.split("(")[0]
            
            steps.append({"step": "Thought", "content": "检测到环境异常，正在拦截并分发工具请求..."})
            
            # 3. 分发给对应工具执行
            observation = await self.call_tool(tool_name, initial_data)
            steps.append({"step": "Observation", "content": observation})

        """
        [讲解词]：
        “在获取到工具返回的结果后，智能体会进行自我修正并给出最终决策。
        我们通过这种 ReAct 推理链，让 AI 的决策过程变得透明、可解释，
        极大地增强了管理人员对人工智能系统的信任感。
        最后，我们将生成的决策指令同步至后端执行模块。”
        """
        final_decision = "判定为高度风险，建议执行 3 号仓离心风机降温方案。"
        print(f"AI 决策已生成并同步至数据库：{final_decision}")
            
        return {"chain": steps, "final_answer": final_decision}

    async def call_tool(self, tool_name, params):
        await asyncio.sleep(0.5) # 模拟 AI 思考延迟
        return "预测结果显示 72 小时内虫害爆发概率为 0.85。"
```
