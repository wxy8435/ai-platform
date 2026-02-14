from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional


class LLMClient(ABC):
    @abstractmethod
    async def chat(
        self,
        model: str,
        messages: List[Dict[str, str]],
        **kwargs
    ) -> Dict[str, Any]:
        pass

    @abstractmethod
    async def get_models(self) -> List[str]:
        pass
