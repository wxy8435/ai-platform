from typing import Dict, List, Any, Optional
from app.services.llm_client_base import LLMClient
from app.services.openai_client import OpenAIClient
from app.services.ollama_client import OllamaClient
from app.services.zhipu_client import ZhipuClient
from app.services.alibaba_client import AlibabaClient
from app.services.tencent_client import TencentClient
from app.services.moonshot_client import MoonshotClient
from app.config import get_settings

settings = get_settings()


class LLMGateway:
    PROVIDER_CLIENTS = {
        "openai": lambda cfg: OpenAIClient(cfg.get("api_key"), cfg.get("api_base")),
        "ollama": lambda cfg: OllamaClient(cfg.get("base_url", "http://localhost:11434")),
        "zhipu": lambda cfg: ZhipuClient(cfg.get("api_key")),
        "alibaba": lambda cfg: AlibabaClient(cfg.get("api_key")),
        "tencent": lambda cfg: TencentClient(cfg.get("secret_id"), cfg.get("secret_key")),
        "moonshot": lambda cfg: MoonshotClient(cfg.get("api_key")),
    }

    def __init__(self):
        self._clients: Dict[str, LLMClient] = {}
        self._init_default_clients()

    def _init_default_clients(self):
        if settings.OPENAI_API_KEY:
            self._clients["openai"] = OpenAIClient(settings.OPENAI_API_KEY)
        if settings.OLLAMA_BASE_URL:
            self._clients["ollama"] = OllamaClient(settings.OLLAMA_BASE_URL)
        if settings.ZHIPU_API_KEY:
            self._clients["zhipu"] = ZhipuClient(settings.ZHIPU_API_KEY)
        if settings.ALIBABA_API_KEY:
            self._clients["alibaba"] = AlibabaClient(settings.ALIBABA_API_KEY)
        if settings.TENCENT_SECRET_ID and settings.TENCENT_SECRET_KEY:
            self._clients["tencent"] = TencentClient(settings.TENCENT_SECRET_ID, settings.TENCENT_SECRET_KEY)
        if settings.MOONSHOT_API_KEY:
            self._clients["moonshot"] = MoonshotClient(settings.MOONSHOT_API_KEY)

    def get_client(self, provider_type: str, config: Optional[Dict] = None) -> Optional[LLMClient]:
        if provider_type in self._clients:
            return self._clients[provider_type]

        if config and provider_type in self.PROVIDER_CLIENTS:
            client = self.PROVIDER_CLIENTS[provider_type](config)
            self._clients[provider_type] = client
            return client

        return None

    async def chat(
        self,
        provider_type: str,
        model: str,
        messages: List[Dict[str, str]],
        **kwargs
    ) -> Dict[str, Any]:
        client = self.get_client(provider_type)
        if not client:
            raise ValueError(f"No client found for provider: {provider_type}")

        return await client.chat(model, messages, **kwargs)

    async def get_models(self, provider_type: str) -> List[str]:
        client = self.get_client(provider_type)
        if not client:
            return []
        return await client.get_models()


llm_gateway = LLMGateway()
