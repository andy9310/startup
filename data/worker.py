import json
import logging
from trado.data.prompts.data import EXTRACT_PRODUCT_CONFIG
# Setup simple logger
logger = logging.getLogger(__name__)
class Worker:
    def __init__( self, llmAgent ):
        self.llmagent = llmAgent
        self.product_config_file = "trado/data/output/product_config.json" # revise

    def InitProduct(self):
        "init product config"
        # load brand files 
        with open("trado/documents/Brand.md", "r", encoding="utf-8") as f:
            brand_content = f.read()
        prompt = EXTRACT_PRODUCT_CONFIG.format(brand_content=brand_content)
        # start llm extracting
        result = self.llmagent.invoke(prompt)
        print(result)
        if result:
            with open(self.product_config_file, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            print(f"Saved configuration : { self.product_config_file }")
        return 

    def GenerateCompanyList(self):
        # "use product config to generate brands(competitors) and distributors"
        # with open(brand_file_path, "r", encoding="utf-8") as f:
        #     brand_content = f.read()
        # result = self.llmagent(brand_content)
        # for :
        #     product_info = self.llmagent()
        #     "inject product info into company list"
        return

    def FilterCompanyList(self):
        ""
        return

