
from langchain_core.tools import Tool
from langchain_openai import ChatOpenAI

from Tools import ReadJson_1, generate_edge, generate_connection, generate_net, add_route_file, generate_route

chat = ChatOpenAI(
    model='deepseek-chat',
    openai_api_key="sk-585be5c642e74ca0b11d9e6547a1084d",
    openai_api_base='https://api.deepseek.com',
    max_tokens=1024
)


from langchain.agents import initialize_agent
import Tools





template = """
你需要从用户的输入中提取sumo构建的信息，接下来是一些你需要必须要知道的信息
你在进行工具函数调用时需要严格阅读工具函数的描述，以确保你的输入是正确的，否则可能会导致错误
一定要根据工具函数的描述进行参数的传入

SUMO构建一条道路需要二个步骤
1. 生成节点 ，两个节点作为道路的两端，节点的xml格式是```<node id="" x="" y="" type="" />```node id是节点的id，是唯一的标识，你需要记住你生成的每个节点的id，以方便你进行下一步
x和y是节点的坐标，type是节点的类型，你可以自己定义节点的类型，也可以使用默认的类型，一个节点就需要用这种标签包裹
2  生成边，边的xml格式是```<edge id="" from="" to="" numLanes="" speed="" /> ```edge id是车道的唯一标识，from是边的起始节点的id，to是边的终止节点的id，numLanes是车道的数量，speed是车道的速度
注意，生成边是单向的，若想生成双向的边，需要生成两条边，一条是from到to，另一条是to到from

你会拥有完成这些任务的工具函数，你需要根据工具函数的描述，传入正确的参数，以完成你的任务
你需要从用户的输入中提取sumo构建的信息，自己定义出对应的变量id，如果用户没有提到更具体的信息，如节点的坐标，具体边两端节点
你需要自己定义这些值以保证可以生成正确的道路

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

add_net_file_tool= Tool.from_function(func=Tools.add_net_file,name='添加net文件',description=Tools.ADD_NET_FILES)

generate_node_tool= Tool.from_function(func=Tools.generate_node,name='生成节点',description=Tools.GENERATE_NODE)

generate_edge_tool= Tool.from_function(func=generate_edge,name='生成边',description=Tools.GENERATE_EDGE)

generate_connection_tool= Tool.from_function(func=generate_connection,name='生成连接',description=Tools.GENERATE_CONNECTION)

generate_net_tool= Tool.from_function(func=generate_net,name='生成net文件',description=Tools.GENERATE_NET)

add_route_file_tool= Tool.from_function(func=add_route_file,name='添加route文件',description=Tools.ADD_ROUTE_FILES)

generate_route_tool= Tool.from_function(func=generate_route,name='生成route文件',description=Tools.GENERATE_ROUTE)

generate_vehicle_tool= Tool.from_function(func=Tools.generate_vehicle,name='生成vehicle文件',description=Tools.GENERATE_VEHICLE)









tools.append(add_net_file_tool)
tools.append(generate_node_tool)
tools.append(generate_edge_tool)
tools.append(generate_connection_tool)
tools.append(generate_net_tool)
tools.append(add_route_file_tool)
tools.append(generate_route_tool)
tools.append(generate_vehicle_tool)
agent = initialize_agent(

    tools,
    llm= chat,
    template=template,
    verbose=True
)
import os;



while True:
    ins=str(input("请输入您的指令："))
    ans= agent.invoke(ins)

