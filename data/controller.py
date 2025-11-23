import logging
from trado.data.worker import Worker 
# Setup simple logger
logger = logging.getLogger(__name__)
class Controller:
    def __init__( self, llmAgent ):
        self.agent = Worker(llmAgent)

    def InitCompanyList(self):
        """  """
        self.agent.InitProduct()
        # return self.agent.GenerateCompanyList()

    def QualifyCompanyList(self):
        """ """
        self.agent.FilterCompanyList()

    def RunAll(self):
        self.InitCompanyList()
        # self.QualifyCompanyList()

