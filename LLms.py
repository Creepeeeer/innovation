from langchain.agents import initialize_agent
from langchain_core.tools import Tool
from langchain_openai import ChatOpenAI
import TEMPLATE
from TEMPLATE import INPUTMODEL


class InputModel:
    def __init__(self,tools):
        self.chat = ChatOpenAI(
            model='deepseek-chat',
            openai_api_key="sk-585be5c642e74ca0b11d9e6547a1084d",
            openai_api_base='https://api.deepseek.com',
            max_tokens=1024
        )
        self.tools = tools
        self.agent = initialize_agent(
                    tools,
                    llm= self.chat,
                        template=INPUTMODEL,
                         verbose=True
                        )

    def Invoke(self,Ins):
        ans=self.agent.invoke(Ins)
        return ans