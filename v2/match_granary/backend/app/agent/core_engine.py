import asyncio
from datetime import datetime
import json
import dashscope
from dashscope import Generation
from app.core.config import settings

dashscope.api_key = settings.DASHSCOPE_API_KEY

class AIArchitect:
    def __init__(self, llm_config: dict = None):
        self.prompt_template = """
        你是一个粮仓管理专家智能体。
        观察数据: {observation}
        请按照 Thought -> Action -> Observation -> Final Answer 的步骤思考。
        请在 Thought 阶段分析现状。
        如果你需要预测虫害，请使用 Action: PestPrediction(bin_id=1)
        如果没有工具需要调用，请直接给出最终结论，以 "Final Answer: " 开头。
        """

    def construct_prompt(self, current_data: dict):
        return self.prompt_template.format(observation=json.dumps(current_data, ensure_ascii=False))

    def _build_feedback_prompt(self, prompt: str, llm_response: str, observation: str) -> str:
        return f"{prompt}\n模型输出: {llm_response}\n工具返回: {observation}\n请基于工具返回给出最终决策，以 'Final Answer: ' 开头。"

    async def reasoning_loop(self, initial_data: dict):
        steps = []
        prompt = self.construct_prompt(initial_data)
        
        # 1. 真实调用大模型 (使用 DashScope)
        response = Generation.call(
            model="qwen-turbo", # 可根据需要替换为 qwen-max 等
            prompt=prompt,
            result_format='text'
        )
        
        if response.status_code == 200:
            llm_response = response.output.text
        else:
            llm_response = f"Thought: 模型调用失败，错误信息: {response.message}\nFinal Answer: 无法提供决策。"
            
        steps.append({"step": "LLM Output", "content": llm_response})
        
        # 2. 拦截与解析逻辑 (Interception Logic)
        if "Action:" in llm_response:
            # 提取工具名称
            try:
                tool_call = llm_response.split("Action:")[1].split("\n")[0].strip()
                tool_name = tool_call.split("(")[0]
                
                steps.append({"step": "Thought", "content": "检测到工具调用请求，正在拦截并分发..."})
                
                # 3. 分发给对应工具执行
                observation = await self.call_tool(tool_name, initial_data)
                steps.append({"step": "Observation", "content": observation})
                
                final_prompt = self._build_feedback_prompt(prompt, llm_response, observation)
                final_response = Generation.call(
                    model="qwen-turbo",
                    prompt=final_prompt,
                    result_format='text'
                )
                if final_response.status_code == 200:
                    final_decision_text = final_response.output.text
                else:
                    final_decision_text = "Final Answer: 工具执行后模型调用失败。"
                    
            except Exception as e:
                final_decision_text = f"Final Answer: 工具解析或执行异常: {str(e)}"
        else:
            final_decision_text = llm_response

        # 提取最终决策
        final_decision = final_decision_text.split("Final Answer:")[-1].strip() if "Final Answer:" in final_decision_text else final_decision_text
        print(f"AI 决策已生成：{final_decision}")
            
        return {"chain": steps, "final_answer": final_decision}

    async def call_tool(self, tool_name, params):
        await asyncio.sleep(0.5) 
        if "PestPrediction" in tool_name:
            return "预测结果显示 72 小时内虫害爆发概率为 0.85，建议介入。"
        return f"未找到工具: {tool_name}"
