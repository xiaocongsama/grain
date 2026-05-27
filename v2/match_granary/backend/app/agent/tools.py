from typing import Dict, Any
import random

class GrainAgentTools:
    @staticmethod
    def pest_prediction(bin_id: int) -> Dict[str, Any]:
        """基于 LSTM 模型的虫害预测工具"""
        # 模拟 LSTM 预测逻辑
        prob_72h = random.uniform(0.1, 0.9)
        risk_level = "high" if prob_72h > 0.7 else "medium" if prob_72h > 0.4 else "low"
        return {
            "bin_id": bin_id,
            "pest_probability_72h": prob_72h,
            "risk_level": risk_level,
            "trend": "rising" if prob_72h > 0.5 else "stable"
        }

    @staticmethod
    def quality_diagnosis(bin_id: int, env_data: Dict[str, Any]) -> Dict[str, Any]:
        """品质诊断工具"""
        temp = env_data.get("avg_temp", 25.0)
        humi = env_data.get("avg_humi", 65.0)
        
        score = 100 - (temp - 20) * 2 - (humi - 60) * 1
        score = max(min(score, 100), 0)
        
        return {
            "bin_id": bin_id,
            "quality_score": score,
            "status": "excellent" if score > 90 else "good" if score > 75 else "warning"
        }

    @staticmethod
    def disposal_decision(bin_id: int, risk_level: str) -> Dict[str, Any]:
        """处置决策工具"""
        if risk_level == "high":
            return {
                "action": "start_ventilation",
                "params": {"speed": "high", "duration": 240},
                "reason": "Risk level is high, need urgent cooling."
            }
        elif risk_level == "medium":
            return {
                "action": "start_ventilation",
                "params": {"speed": "medium", "duration": 120},
                "reason": "Medium risk detected, prophylactic ventilation recommended."
            }
        else:
            return {"action": "none", "reason": "Environment is stable."}
