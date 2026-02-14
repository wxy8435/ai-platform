from typing import Dict, List, Any
import httpx
from app.services.llm_client_base import LLMClient


class TencentClient(LLMClient):
    def __init__(self, secret_id: str, secret_key: str):
        self.secret_id = secret_id
        self.secret_key = secret_key

    async def chat(self, model: str, messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "https://hunyuan.cloud.tencent.com/hunyuan/v1/chatcompletion",
                headers={
                    "Content-Type": "application/json"
                },
                json={
                    "Model": model,
                    "Messages": messages,
                    **kwargs
                }
            )
            response.raise_for_status()
            data = response.json()
            return {
                "id": data.get("id", ""),
                "object": "chat.completion",
                "created": data.get("created", 0),
                "model": model,
                "choices": data.get("Choices", []),
                "usage": data.get("Usage", {})
            }

    async def get_models(self) -> List[str]:
        return ["hunyuan-pro", "hunyuan-standard"]
