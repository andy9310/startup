"""
Main agent and work flow controller
"""
from trado.utils.services.llm import BaseAgent
from trado.data.controller import Controller

def main():
    llmAgent = BaseAgent()
    controller = Controller(llmAgent)
    controller.RunAll()

if __name__ == "__main__":
    main()

