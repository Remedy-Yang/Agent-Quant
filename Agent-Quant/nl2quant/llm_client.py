import os
import json
from openai import OpenAI
from typing import Optional, Dict, Any

class LLMClient:
    def __init__(self):
        # 硅基流动 (SiliconFlow) 的 API 配置
        self.api_key = "sk-vvosczbfhisjruprahncsrinlcpmqftumiwhebxjqnhvuvff"
        self.base_url = "https://api.siliconflow.cn/v1"
        # 根据刚才拉取的硅基流动最新模型列表，MiniMax 2.5 对应名称为 Pro/MiniMaxAI/MiniMax-M2.5
        self.default_model = "Pro/MiniMaxAI/MiniMax-M2.5" 

        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )

    def generate_response(self, prompt: str, system_prompt: str = "你是一个强大的量化金融和 Python 编程助手。", temperature: float = 0.3) -> str:
        """
        向大模型发送请求并获取文字回复
        """
        try:
            response = self.client.chat.completions.create(
                model=self.default_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=2048
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"LLM 调用失败: {e}")
            return f"Error: {e}"

if __name__ == "__main__":
    print("正在测试与硅基流动 (MiniMax) 的连通性...")
    llm = LLMClient()
    
    test_prompt = "请用一句话解释什么是『量化交易中的网格策略』？"
    print(f"User: {test_prompt}")
    
    reply = llm.generate_response(test_prompt)
    print(f"MiniMax: {reply}")
