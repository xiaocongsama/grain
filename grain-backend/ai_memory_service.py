from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import json

# ================= 初始化应用 =================
app = Flask(__name__)
# 配置 MySQL 数据库连接 (请修改为您自己的数据库地址、用户名、密码)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:password@localhost/grain_intelligence_db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ================= 数据库模型（AI的长期记忆） =================
class GrainBatch(db.Model):
    """粮食批次表：存储粮食的静态特征和历史档案"""
    __tablename__ = 'grain_batches'  # 显式指定表名
    id = db.Column(db.Integer, primary_key=True)
    batch_code = db.Column(db.String(50), unique=True, nullable=False) # 批次号（如：2023-HENAN-001）
    origin = db.Column(db.String(100))       # 产地
    variety = db.Column(db.String(50))       # 品种（如：小麦、玉米）
    storage_date = db.Column(db.DateTime)    # 入库时间
    initial_moisture = db.Column(db.Float)   # 入库水分（关键特征）
    current_age_days = db.Column(db.Integer) # 当前储存天数
    
    # 关联记录
    history_logs = db.relationship('HistoryLog', backref='batch', lazy=True)

class HistoryLog(db.Model):
    """历史处置记录表：存储过去的虫害和处置情况"""
    __tablename__ = 'history_logs'
    id = db.Column(db.Integer, primary_key=True)
    batch_id = db.Column(db.Integer, db.ForeignKey('grain_batches.id'), nullable=False)
    event_type = db.Column(db.String(50))    # 事件类型（如：虫害、高温）
    description = db.Column(db.String(200))  # 描述
    occurred_at = db.Column(db.DateTime, default=datetime.now)

# ================= 核心服务：AI特征检索引擎 =================
class AIRetriever:
    """
    AI检索器：模拟RAG（检索增强生成）的数据准备过程
    它的作用是从数据库中提取“上下文”，喂给2号工程师的AI模型
    """
    
    def get_context_for_ai(self, batch_code, current_sensor_data):
        """
        :param batch_code: 粮仓批次号
        :param current_sensor_data: 1号工程师传来的实时数据（如当前温度）
        :return: 一个包含“实时数据+历史特征”的完整JSON，供AI推理使用
        """
        # 1. 检索静态特征
        batch = GrainBatch.query.filter_by(batch_code=batch_code).first()
        if not batch:
            return None
            
        # 2. 检索动态历史（最近的一条虫害记录）
        last_pest_log = HistoryLog.query.filter_by(batch_id=batch.id, event_type='PEST')\
                                        .order_by(HistoryLog.occurred_at.desc()).first()
        
        # 3. 构建“AI上下文特征包”
        # 这里体现了：AI不仅看温度，还看“入库水分”和“历史虫害”
        ai_context = {
            "realtime": current_sensor_data, # 实时感知数据
            "static_features": {             # 长期记忆数据
                "variety": batch.variety,
                "storage_age": batch.current_age_days,
                "initial_moisture": batch.initial_moisture, # 高水分粮更敏感
                "origin": batch.origin
            },
            "historical_context": {          # 历史事件数据
                "has_pest_history": True if last_pest_log else False,
                "last_pest_date": str(last_pest_log.occurred_at) if last_pest_log else None
            }
        }
        
        return ai_context

# 初始化检索器
retriever = AIRetriever()

# ================= API 路由演示 =================

@app.route('/api/v1/traceability/<batch_code>', methods=['GET'])
def get_traceability(batch_code):
    """
    【演示接口1】：溯源查询
    用于展示界面：展示粮食的完整档案
    """
    batch = GrainBatch.query.filter_by(batch_code=batch_code).first()
    if not batch:
        return jsonify({"error": "批次不存在"}), 404
        
    return jsonify({
        "batch_code": batch.batch_code,
        "origin": batch.origin,
        "variety": batch.variety,
        "storage_date": batch.storage_date.strftime('%Y-%m-%d'),
        "initial_moisture": f"{batch.initial_moisture}%",
        "current_age_days": f"{batch.current_age_days} 天"
    })

@app.route('/api/v1/ai/inference_input', methods=['POST'])
def feed_ai_model():
    """
    【演示接口2】：AI特征增强接口（核心高光时刻）
    模拟2号工程师的AI模型调用此接口，获取增强后的数据
    请求体示例: {"batch_code": "2023-HENAN-001", "sensor_temp": 28.5, "sensor_humi": 65.0}
    """
    data = request.get_json()
    batch_code = data.get('batch_code')
    sensor_data = {
        "temperature": data.get('sensor_temp'),
        "humidity": data.get('sensor_humi'),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # 调用检索器，获取增强的上下文
    ai_input = retriever.get_context_for_ai(batch_code, sensor_data)
    
    if not ai_input:
        return jsonify({"error": "无法找到批次信息"}), 404

    # 【高光时刻】返回给AI的最终输入数据
    response_data = {
        "status": "success",
        "message": "AI上下文特征已构建完成",
        "ai_input": ai_input
    }
    return jsonify(response_data), 200

@app.route('/api/v1/logs/add', methods=['POST'])
def add_log():
    """
    【演示接口3】：添加历史记录
    用于演示“业务闭环”中的人工反馈
    """
    data = request.get_json()
    new_log = HistoryLog(
        batch_id=data.get('batch_id'),
        event_type=data.get('event_type'),
        description=data.get('description')
    )
    db.session.add(new_log)
    db.session.commit()
    return jsonify({"status": "success", "id": new_log.id}), 201

# ================= 应用启动入口 =================
if __name__ == '__main__':
    # 创建数据库表（如果不存在）
    with app.app_context():
        db.create_all()
        
        # --- 初始化演示数据 ---
        # 检查是否存在演示数据，避免重复插入
        demo_batch = GrainBatch.query.filter_by(batch_code="2023-HENAN-001").first()
        if not demo_batch:
            print("初始化演示数据...")
            demo_batch = GrainBatch(
                batch_code="2023-HENAN-001",
                origin="河南省周口市",
                variety="优质小麦",
                storage_date=datetime(2023, 10, 1),
                initial_moisture=13.5,
                current_age_days=(datetime.now() - datetime(2023, 10, 1)).days
            )
            db.session.add(demo_batch)
            db.session.flush() # 获取ID以便关联日志
            
            log1 = HistoryLog(
                batch_id=demo_batch.id,
                event_type='PEST',
                description='发现少量玉米象，已熏蒸处理'
            )
            db.session.add(log1)
            db.session.commit()
            print("演示数据初始化完成。")

    # 启动Flask应用
    app.run(debug=True, host='0.0.0.0', port=5000)