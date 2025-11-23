import json
import logging
from typing import Any, Dict, Optional

from langchain_openai import ChatOpenAI, AzureChatOpenAI
from langchain_core.messages import HumanMessage
from trado.utils.config.llm import LLMSettings
from trado.data.worker import Worker 
# Setup simple logger
logger = logging.getLogger(__name__)
class Scraper:
    def __init__( self, llmAgent ):
        self.llmagent = llmAgent
        self.user_agent_title = "TRADO-Intelligence"

    def url_scraper(self,url):
        with httpx.Client(follow_redirects=True, headers={"User-Agent": self.user_agent_title}) as client:
            response = client.get(url, timeout=timeout)
            if response.status_code >= 400: # bad url 
                return None
            soup = BeautifulSoup(response.text, "lxml")

    def InitProduct(self):
        "init product config"
        result = self.llmagent()
        if product_config:
            with open(config_file, "w", encoding="utf-8") as f:
                json.dump(product_config, f, ensure_ascii=False, indent=2)
            print(f"Saved configuration : {config_file}")
        return 

    def GenerateCompanyList(self):
        "use product config to generate brands(competitors) and distributors"
        with open(brand_file_path, "r", encoding="utf-8") as f:
            brand_content = f.read()
        result = self.llmagent(brand_content)
        for :
            product_info = self.llmagent()
            "inject product info into company list"

        return

    def FilterCompanyList(self):
        ""
        return