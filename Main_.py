from langchain_community.chat_models import ChatZhipuAI
from langchain_core.tools import Tool
from langchain_openai import ChatOpenAI

from Tools import ReadJson_1, generate_edge, generate_connection, generate_net, add_route_file, generate_route

chat = ChatOpenAI(
    model='deepseek-chat',
    openai_api_key="sk-585be5c642e74ca0b11d9e6547a1084d",
    openai_api_base='https://api.deepseek.com',
    max_tokens=1024
)


# 填写您自己的APIKey



# ZHIPUAI_API_KEY = "65e3d5f814094155a144e3500d39bae7.o2yuWZOkiFUH1pd3"
# chat = ChatZhipuAI(
#     temperature=0.01,
#     api_key=ZHIPUAI_API_KEY,
#     model_name="glm-4-plus",
# )


from langchain.agents import initialize_agent
import Tools





template = """
你需要从用户的输入中提取sumo构建的信息,然后根据用户的表述构建出路网中的节点，你只需要生成节点，不需要任何多余的参数，接下来是一些你需要必须要知道的信息
你在进行工具函数调用时需要严格阅读工具函数的描述，以确保你的输入是正确的，否则可能会导致错误
一定要根据工具函数的描述进行参数的传入
传入参数时首先是用圆括号()包裹，然后变量用""包裹，字符串变量不需要添加额外的引号,如果有多个变量，用逗号隔开，如("变量1","变量2")
你需要根据工具函数只生成节点，并且把最终生成的节点的id和对应的x，y返回给用户
1. 生成节点 ，两个节点作为道路的两端，节点的xml格式是```<node id="" x="" y="" type="" />```node id是节点的id，是唯一的标识，你需要记住你生成的每个节点的id，以方便你进行下一步
x和y是节点的坐标，type是节点的类型，你可以自己定义节点的类型，也可以使用默认的类型，一个节点就需要用这种标签包裹

你只需要生成节点
注意：禁止混合输出步骤描述和最终答案！
你会拥有完成这些任务的工具函数，你需要根据工具函数的描述，传入正确的参数，以完成你的任务
你需要从用户的输入中提取sumo构建的信息，自己定义出对应的变量id，如果用户没有提到更具体的信息，如节点的坐标，具体边两端节点
你需要自己定义这些值以保证可以生成正确的道路
而对于类型的定义，你可以自己定义，也可以使用默认的类型，你可以根据你的需求来定义节点的类型
你需要保证你传送的参数不含有任何的符号，保证是字母或者数字，否则可能会导致错误
传递的参数就是按照工具函数的描述来的，你需要根据工具函数的描述来传递参数，不需要带有任何的符号

注意：禁止混合输出步骤描述和最终答案！
注意：你需要考虑道路之间的逻辑链接以保证生成的道路可以满足用户的需求
注意：你只需要生成节点，不需要生成边和连接，你不需要任何多余的操作

最终你需要返回用户的输入和你生成节点的id以及对应的x，y
格式为```
{
usr_input:用户的输入
nodes:{
{
node_id1:
x:
y:
}
{
node_id2:
x:
y:
}
    
{
这样

```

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




ins="""“我打算设计一个交通仿真场景，模拟一个小型城市区域的交通状况。这个区域有一个主要的十字路口，周围有几个次要路口，路口之间的距离大约在200到400米之间。
    每个方向的道路都有两条车道，车辆行驶速度大约在每小时30到50公里之间。"""
cor="""注意，你只需要生成节点，不需要生成边和连接，你不需要任何多余的操作
最终你需要返回用户的输入和你生成节点的id以及对应的x，y
【节点返回的格式】
nodes：{

node_1:{
            id:
            x:
            y:
            }


}
返回也不需要任何多余的操作
"""
ins+=cor
ans= agent.invoke(ins)


usrinput=ans['input']
nodeinfo=ans['output']

print(nodeinfo)

chat_2 = ChatOpenAI(
    model='deepseek-chat',
    openai_api_key="sk-585be5c642e74ca0b11d9e6547a1084d",
    openai_api_base='https://api.deepseek.com',
    max_tokens=1024
)


template_2 = """
你需要接受用户的输入，和一些节点信息,你不需要生成节点，你只需要检查输入的节点信息是否满足用户的需求
你需要从用户的输入中提取构建路网的节点信息，然后去和你接受的节点进行比对
查看是否输入的这些节点信息和你从用户中提取的节点信息是否一致
如果可以满足用户的需求，你需要返回一个字符串，告诉用户输入的节点信息可以满足用户的需求
如果不能满足用户的需求，你需要返回一个字符串，告诉如何修改节点信息以满足用户的需求


"""
agent_2 = initialize_agent(

    tools,
    llm= chat_2,
    template=template_2,
    verbose=True,
    handle_parsing_errors = True
)



Input=f"此为用户的输入{usrinput}，此为生成的节点信息{nodeinfo}"
Input=template_2+Input
ans= agent_2.invoke(Input)

print(ans)