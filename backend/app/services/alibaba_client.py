from typing import Dict, List, Any
import httpx
from app.services.llm_client_base import LLMClient


class AlibabaClient(LLMClient):
    def __init__(self, api_key: str):
        self.api_key = api_key

    async def chat(self, model: str, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": messages,
                    **kwargs
                }
            )
            response.raise_for_status()
            return response.json()

    async def get_models(self) -> List[str]:
        return ["qwen-turbo", "qwen-plus", "qwen-max"]
