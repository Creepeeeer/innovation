
from langchain_core.tools import Tool
from langchain_openai import ChatOpenAI
import LLms
from Tools import ReadJson_1

chat = ChatOpenAI(
    model='deepseek-chat',
    openai_api_key="sk-585be5c642e74ca0b11d9e6547a1084d",
    openai_api_base='https://api.deepseek.com',
    max_tokens=1024
)


from langchain.agents import initialize_agent
import Tools





template = """
你是一个聊天模型。当用户输入关于sumo的指令时，请考虑使用相应的工具。且使用中文回答
注意：在调用工具函数时一定先看工具的描述，决定参数如何传递，以免出现错误
"""

tools=[]



def Comfort(ins):
    return '非常高兴'

sumo_gen_e1_tool= Tool.from_function(func=Comfort,name='高兴的函数',description="""
注意 此函数没有输入的参数，不需要传递参数
用户不高兴时调用此函数返回一个字符串，可以使用户的心情好转

""")

ReadJson_1_tool= Tool.from_function(func=ReadJson_1,name='读取json文件',description="""
当用户说要想要进行sumo模拟后调用此函数，返回一个json文件的内容，该函数返回一个json模板
json文件包含sumo仿真中必要的节点模板信息，根据json文件中的信息从用户的输入中找到对应的键值对，将对应的值填入到对应的键中，
用户的输入中没有提到的键，不做任何操作，使用默认的值,你应该根据用户的输入，将对应的值填入到对应的键中，若没有涉及到的键则不做任何操作
并且使用模板中默认的值，不能删去任何键值对，最终你要输出得到一个json文件的内容

""")

WriteJson_1_tool= Tool.from_function(func=Tools.WriteJson_1,name='写入json文件',description="""
你需要传入一个json文件的内容，将内容写入到一个json文件中，文件名为Exa_1_test.json
这个函数更新原json模板中的内容，将用户的输入中的信息填入到json文件中，返回一个json文件的内容



""")
tools.append(sumo_gen_e1_tool)
tools.append(ReadJson_1_tool)
tools.append(WriteJson_1_tool)
agent = initialize_agent(

    tools,
    llm= chat,
    template=template,
    verbose=True
)
import os;
inp = LLms.InputModel(tools)


while True:
    ins=str(input("请输入您的指令："))
    inp.Invoke(ins)

