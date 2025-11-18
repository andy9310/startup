import json
import logging
from typing import Any, Dict, Optional

from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain_core.messages import HumanMessage
from trado.utils.config.llm import LLMSettings
# Setup simple logger
logger = logging.getLogger(__name__)

class BaseAgent:
    def __init__(self, model: Optional[str] = None):
        self.model_name = model or LLMSettings.LLM_MODEL
        self.llm = self._initialize_llm()

    def _initialize_llm(self):
        """Initialize the correct LLM backend based on config."""
        common_args = {
            "temperature": 0,
            "model_name": self.model_name,
        }

        if LLMSettings.LLM_PROVIDER.lower() == "azure":
            return AzureChatOpenAI(
                azure_deployment=self.model_name, # Azure often uses deployment name as model
                api_version=LLMSettings.AZURE_OPENAI_API_VERSION,
                azure_endpoint=LLMSettings.AZURE_OPENAI_ENDPOINT,
                api_key=LLMSettings.AZURE_OPENAI_API_KEY,
                **common_args
            )
        else:
            return ChatOpenAI(
                api_key=LLMSettings.OPENAI_API_KEY,
                **common_args
            )

    def _prepare_json_chain(self):
        """
        Binds the JSON format instruction to the LLM.
        Equivalent to response_format={"type": "json_object"}
        """
        return self.llm.bind(response_format={"type": "json_object"})

    def invoke(self, prompt: str) -> Dict[str, Any]:
        """Synchronous invocation returning a parsed Dictionary"""
        try:
            chain = self._prepare_json_chain()
            messages = [HumanMessage(content=prompt)]
            
            response = chain.invoke(messages)
            
            # Parse the JSON string content into a Python Dict
            return json.loads(response.content)
            
        except Exception as e:
            logger.error(f"⚠️ LLM Invoke Error: {e}")
            return {}

    async def ainvoke(self, prompt: str) -> Dict[str, Any]:
        """Asynchronous invocation returning a parsed Dictionary"""
        try:
            chain = self._prepare_json_chain()
            messages = [HumanMessage(content=prompt)]
            
            response = await chain.ainvoke(messages)
            
            return json.loads(response.content)
            
        except Exception as e:
            logger.error(f"⚠️ LLM Async Invoke Error: {e}")
            return {}