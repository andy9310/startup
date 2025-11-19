import json
import logging
from typing import Any, Dict, Optional

from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain_core.messages import HumanMessage
from trado.utils.config.llm import LLMSettings
from trado.data.worker import Worker 
# Setup simple logger
logger = logging.getLogger(__name__)
class Worker:
    def __init__( self, llmAgent ):
        self.agent = llmAgent

    def InitProduct(self):
        ""
        return 

    def GenerateCompanyList(self):
        ""
        return

    def FilterCompanyList(self):
        ""
        return

