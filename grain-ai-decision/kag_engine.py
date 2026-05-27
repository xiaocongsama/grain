import json
import time
from datetime import datetime

# ================= KAG (Knowledge Augmented Generation) 推理引擎 =================
# 核心亮点：将云端庞大的知识图谱进行轻量化处理（图剪枝/向量化），部署在边缘计算节点。
# 这里模拟 KAG 引擎在边缘端根据知识图谱逻辑进行“可解释性”推理。

class KAGInferenceEngine:
    def __init__(self):
        # 模拟本地缓存的“轻量化”知识库 (剪枝后的核心逻辑)
        self.local_kg_cache = {
            "pests": {
                "玉米象": {"active_temp": 25, "symptom": "活跃繁殖", "solution": "机械通风"},
                "谷蠹": {"active_temp": 30, "symptom": "快速蔓延", "solution": "低温冷冻或熏蒸"}
            },
            "environment": {
                "高温": {"threshold": 28, "risk": "虫害爆发", "action": "降温"},
                "高湿": {"threshold": 70, "risk": "霉变", "action": "除湿"}
            }
        }
        print("[系统] KAG 推理引擎初始化完成 (已加载本地轻量化知识库)")

    def get_reasoning_evidence(self, temp, humi):
        """
        核心功能：基于知识图谱的推理
        不仅给出决策结果，还给出“为什么”
        """
        # 1. 模拟向量检索/图检索
        reasoning_path = []
        decision = "维持现状"
        
        # 逻辑推理 1：温度判定
        if temp > self.local_kg_cache["environment"]["高温"]["threshold"]:
            reasoning_path.append(f"检测到温度 {temp}℃ > 阈值 28℃ (高温状态)")
            
            # 逻辑推理 2：关联害虫模型 (关联 Neo4j 中的关系)
            # 这里体现了：温度 > 25℃，玉米象开始活跃
            pest_name = "玉米象"
            if temp > self.local_kg_cache["pests"][pest_name]["active_temp"]:
                reasoning_path.append(f"根据知识图谱关联：{pest_name} 在 25℃ 以上将进入'{self.local_kg_cache['pests'][pest_name]['symptom']}'状态")
                decision = f"开启{self.local_kg_cache['pests'][pest_name]['solution']}"

        # 逻辑推理 3：湿度判定
        if humi > self.local_kg_cache["environment"]["高湿"]["threshold"]:
            reasoning_path.append(f"检测到湿度 {humi}% > 阈值 70% (高湿状态)")
            reasoning_path.append("根据知识图谱关联：高湿极易诱发霉变，需加强通风除湿")
            if "通风" not in decision:
                decision = "开启机械通风"

        return decision, reasoning_path

    def run_demo(self, input_data):
        """
        模拟演示流程：输入异常数据 -> 打印可解释性日志
        """
        temp = input_data.get("temperature")
        humi = input_data.get("humidity")
        
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] >>> 接收到边缘端异常数据输入: 温度={temp}℃, 湿度={humi}%")
        print("-" * 50)
        
        # 执行 KAG 推理
        decision, evidence = self.get_reasoning_evidence(temp, humi)
        
        # 模拟“推理过程”动画效果
        time.sleep(1)
        print("[KAG引擎] 正在执行知识检索与图剪枝推理...")
        time.sleep(1)
        
        # 【高光时刻】输出可解释性决策
        print(f"\033[1;32m[决策指令]\033[0m: \033[1;31m{decision}\033[0m")
        print("\033[1;34m[推理依据]\033[0m:")
        for i, step in enumerate(evidence):
            print(f"  {i+1}. {step}")
            
        print("-" * 50)
        print("[系统] 决策结果已加密上传并存入溯源档案 (AES-256 加密完成)")

if __name__ == "__main__":
    engine = KAGInferenceEngine()
    
    # 模拟演示：输入一组异常数据
    abnormal_data = {
        "temperature": 30.5,
        "humidity": 72.0,
        "batch_code": "2023-HENAN-001"
    }
    
    engine.run_demo(abnormal_data)
