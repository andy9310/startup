import json
import logging
from typing import Any, Dict, Optional

from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain_core.messages import HumanMessage
from trado.utils.config.llm import LLMSettings
from trado.data.worker import Worker 
# Setup simple logger
logger = logging.getLogger(__name__)
class Controller:
    def __init__( self, llmAgent ):
        self.agent = Worker(llmAgent)

    def InitCompanyList(self):
        """  """
        self.agent.InitProduct()
        return self.agent.GenerateCompanyList()

    def QualifyCompanyList(self):
        """ """
        return self.agent.FilterCompanyList()

    def RunAll(self):
        self.InitCompanyList()
        self.QualifyCompanyList()

