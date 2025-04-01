from langchain_core.tools import Tool
from langchain_openai import ChatOpenAI

from Tools import ReadJson_1, generate_edge, generate_connection, generate_net, add_route_file, generate_route, \
    generate_flow, generate_vtype, add_add_file, generate_traffic_light, generate_bus_stop, generate_sumocfg
import Tools
Tools.clear_file("(test/try.con.xml)")
Tools.clear_file("(test/try.edg.xml)")
Tools.clear_file("(test/try.net.xml)")
Tools.clear_file("(test/try.nod.xml)")
Tools.clear_file("(test/try.rou.xml)")
chat = ChatOpenAI(
    model='deepseek-chat',
    openai_api_key="sk-3bd8ada756be4b9b9ae9df26b99a1a45",
    openai_api_base='https://api.deepseek.com',
    max_tokens=1024
)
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
tools = []
def Comfort(ins):
    return '非常高兴'
sumo_gen_e1_tool = Tool.from_function(func=Comfort, name='高兴的函数', description="""
注意 此函数没有输入的参数，不需要传递参数
用户不高兴时调用此函数返回一个字符串，可以使用户的心情好转

""")
ReadJson_1_tool = Tool.from_function(func=ReadJson_1, name='读取json文件', description="""
当用户说要想要进行sumo模拟后调用此函数，返回一个json文件的内容，该函数返回一个json模板
json文件包含sumo仿真中必要的节点模板信息，根据json文件中的信息从用户的输入中找到对应的键值对，将对应的值填入到对应的键中，
用户的输入中没有提到的键，不做任何操作，使用默认的值,你应该根据用户的输入，将对应的值填入到对应的键中，若没有涉及到的键则不做任何操作
并且使用模板中默认的值，不能删去任何键值对，最终你要输出得到一个json文件的内容

""")
WriteJson_1_tool = Tool.from_function(func=Tools.WriteJson_1, name='写入json文件', description="""
你需要传入一个json文件的内容，将内容写入到一个json文件中，文件名为Exa_1_test.json
这个函数更新原json模板中的内容，将用户的输入中的信息填入到json文件中，返回一个json文件的内容

""")

add_net_file_tool = Tool.from_function(func=Tools.add_net_file, name='添加net文件', description=Tools.ADD_NET_FILES)
generate_node_tool = Tool.from_function(func=Tools.generate_node, name='生成节点', description=Tools.GENERATE_NODE)
generate_edge_tool = Tool.from_function(func=generate_edge, name='生成边', description=Tools.GENERATE_EDGE)
generate_connection_tool = Tool.from_function(func=generate_connection, name='生成连接',
                                              description=Tools.GENERATE_CONNECTION)
generate_net_tool = Tool.from_function(func=generate_net, name='生成net文件', description=Tools.GENERATE_NET)
add_route_file_tool = Tool.from_function(func=add_route_file, name='添加route文件', description=Tools.ADD_ROUTE_FILES)
generate_route_tool = Tool.from_function(func=generate_route, name='生成route文件', description=Tools.GENERATE_ROUTE)
generate_vehicle_tool = Tool.from_function(func=Tools.generate_vehicle, name='生成vehicle文件',
                                           description=Tools.GENERATE_VEHICLE)

generate_flow_tool = Tool.from_function(func=generate_flow, name='生成flow文件', description=Tools.GENERATE_FLOW)
generate_vtype_tool = Tool.from_function(func=generate_vtype, name='生成vtype文件', description=Tools.GENERATE_VTYPE)
add_add_file_tool = Tool.from_function(func=add_add_file, name='添加add文件', description=Tools.ADD_ADD_FILES)
generate_traffic_light_tool = Tool.from_function(func=generate_traffic_light, name='生成traffic_light文件',
                                                 description=Tools.GENERATE_TRAFFIC_LIGHT)
generate_bus_stop_tool = Tool.from_function(func=generate_bus_stop, name='生成bus_stop文件',
                                            description=Tools.GENERATE_BUS_STOP)
start_sumo_gui_tool = Tool.from_function(func=Tools.start_sumo_gui, name='启动sumo_gui',
                                         description=Tools.START_SUMO_GUI)
generate_sumocfg_tool = Tool.from_function(func=generate_sumocfg, name='生成sumocfg文件',
                                           description=Tools.GENERATE_SUMOCFG)

tools.append(add_net_file_tool)
tools.append(generate_node_tool)
tools.append(generate_edge_tool)
tools.append(generate_connection_tool)
tools.append(generate_net_tool)
tools.append(add_route_file_tool)
tools.append(generate_route_tool)
tools.append(generate_vehicle_tool)
tools.append(generate_flow_tool)
tools.append(generate_vtype_tool)
tools.append(add_add_file_tool)
tools.append(generate_traffic_light_tool)
tools.append(generate_bus_stop_tool)
tools.append(start_sumo_gui_tool)
tools.append(generate_sumocfg_tool)
agent = initialize_agent(

    tools,
    llm=chat,
    template=template,
    verbose=True,
    handle_parsing_errors=True
)
Tools.generate_sumocfg("test/try.sumocfg")
ins = """“我打算设计一个交通仿真场景，模拟一个小型城市区域的交通状况。这个区域有一个主要的十字路口，周围有几个次要路口，路口之间的距离大约在200到400米之间。
    每个方向的道路都有两条车道，车辆行驶速度大约在每小时30到50公里之间。"""
cor = """[template]注意，你不需要生成节点，不需要生成边和连接，你不需要任何多余的操作
最终你只需要返回用户的输入和你准备生成节点的id以及对应的x，y
 你不需要生成节点，不需要生成边和连接，你不需要任何多余的操作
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
ins += cor
ans = agent.invoke(ins)
usrinput = ans['input'].split('[template]')[0]
nodeinfo = ans['output']
chat_2 = ChatOpenAI(
    model='deepseek-reasoner',
    openai_api_key="sk-3bd8ada756be4b9b9ae9df26b99a1a45",
    openai_api_base='https://api.deepseek.com',
    max_tokens=4096
)
template_2 = """
你需要接受用户的输入，和一些节点信息,你不需要生成节点，你只需要检查输入的节点信息是否满足用户的需求
你需要从用户的输入中提取构建路网的节点信息，然后去和你接受的节点进行比对
你需要从用户的输入中提取要生成路网的描述，例如这个路网包含怎样的路口类型，比如十字路口或者是单行道等，并且返回给用户
查看是否输入的这些节点信息和你从用户中提取的节点信息是否一致
你需要比对输入的节点信息和这个路网的类型，判断这些节点信息是否满足用户的需求，如路网的类型等
比如十字路口类型显然需要5个节点，而单行道类型只需要2个节点，等等，你需要自己根据类型来判断
如果可以满足用户的需求，你需要原封不动地返回这些节点信息，按照输入的格式进行返回
如果不能满足用户的需求，你需要根据提取的路网信息如路口类型等进行思考，获得修改的节点信息，并且自己根据输入的节点信息和
修改的节点信息一起构成新的节点信息，按照输入节点格式一起返回给用户
1是完全的节点信息，格式和输入的格式一致，
一起返回的格式是
【节点信息】
nodes:{

node_1:{    
            id:
            x:
            y:

        }
{
具体的内容你需要自己填充
"""
agent_2 = initialize_agent(

    tools,
    llm=chat_2,
    template=template_2,
    verbose=True,
    handle_parsing_errors=True
)
Input = f"此为用户的输入{usrinput}，此为生成的节点信息{nodeinfo}"
Input = template_2 + Input
ans = agent_2.invoke(Input)
ins = f"""你现在已经节点信息你需要根据这些信息重新生成节点 节点信息{ans['output']}"""
nodeinfo = ans['output']
agent.invoke(ins)
chat_3 = ChatOpenAI(
    model='deepseek-reasoner',
    openai_api_key="sk-3bd8ada756be4b9b9ae9df26b99a1a45",
    openai_api_base='https://api.deepseek.com',
    max_tokens=4096
)
template_3 = """现在你会得到一些节点信息和用户的输入，你需要从用户的输入提取路网的信息，如路网的类型（十字路口，单行道等）等，根据这些信息和你得到的节点信息来确定主要的路口，并生成边的信息，最后输出的格式,你不需要调用任何工具函数，只需要返回边的信息
【边的连接信息】
edges:{
edge_1:{
            id:
            from:
            to:
            numLanes:
            speed:
            }

}
等等
"""
agent_3 = initialize_agent(
    tools,
    llm=chat_3,
    template=template_3,
    verbose=True,
    handle_parsing_errors=True
)
ins = f"""此为用户的输入{usrinput}，此为生成的节点信息{nodeinfo}"""
ins = template_3 + ins
ans = agent_3.invoke(ins)
edgeinfo = ans['output']
chat_4 = ChatOpenAI(
    model='deepseek-chat',
    openai_api_key="sk-3bd8ada756be4b9b9ae9df26b99a1a45",
    openai_api_base='https://api.deepseek.com',
    max_tokens=4096
)
edgeinfo = ans['output']
template_4 = f"""你会接受点与点之间如何连接构成边的信息{edgeinfo}，根据这些信息生成边，需要符合十字路口的特点，注意，你是生成边，不是生成边与边的连接"""
agent_4 = initialize_agent(
    tools,
    llm=chat_4,
    template=template_4,
    verbose=True,
    handle_parsing_errors=True
)
ans = agent_4.invoke(template_4)
res = "Error"
while res == "Error":
    Tools.clear_file("(test/try.con.xml)")
    # 生成连接
    ins = f"""
    你接收到了边的连接信息{edgeinfo}，用户的输入{usrinput}，节点信息{nodeinfo}，你需要根据这些信息
    生成边与边连接的信息，from 是起始边，to是终止边，
    边之间的连接要满足用户的输入，你只需要返回边的连接信息，而不是生成边之间的连接,你需要保证边与边的连接中的，from边（起点边）与to边（终点边）都是存在的，都是可以在{edgeinfo}查到的，不允许出现不存在的边
    例如edgeinfo中没有edge1_4,那么你就不能生成，如果edgeinfo中有edge1_4，你才可以生成
    """
    # print(edgeinfo)
    ans = agent_2.invoke(ins)
    connectinfo = ans['output']
    ins = f"""你接收了边的连接信息{connectinfo}，现在你需要根据边的连接信息调用对应的工具
你需要比对{edgeinfo}中，如果没有在{edgeinfo}中的边，你就不能生成这个边的连接，你需要保证边与边的连接中的，from边（起点边）与to边（终点边）都是存在的，都是可以在{edgeinfo}查到的，不允许出现不存在的边"""
    ans = agent_4.invoke(ins)
    res = Tools.generate_net("asdasd")
ins = f"""你现在获得了边与边之间的连接信息{connectinfo}，你需要根据这些信息生成路由，也就是路线，路线不用太长，
和connection一样有两条边就行，请不要重复生成同一个路由，确保要有多条路线，不要生成太少的路线，目前不需要车辆等元素，
请确保参数输入符合用户的需求,逗号后面要有空格,请确保rou里的每条的边都是存在的，且是可以在{edgeinfo}查到的，例如如果edgeinfo里面只有edge_4_7，那么你就不能生成edge_7_4的路线，这是不可以的，
或者没有edge_4_7，你就不能生成edge_4_7的路线，这是不可以的，你需要保证路由之间的id是唯一的，不允许重复
，不允许出现不存在的边,比如只有edge_4_7,却给出了edge_7_4的路线，这是不可以的。你需要保证路由之间的id是唯一的，不允许重复
例如route1...而再生成route1是不允许的，因为这样会导致重复，所以此请况下要route2等
所以在命名route时你需要考虑你自己曾经的输入检查不能重复"""
ans = agent_2.invoke(ins)
from langchain_community.chat_models import ChatZhipuAI
from langchain_core.tools import Tool
from langchain_openai import ChatOpenAI
from sspicon import ASC_REQ_FRAGMENT_SUPPLIED
import Tools
chat = ChatOpenAI(
    model='deepseek-chat',
    openai_api_key="sk-3bd8ada756be4b9b9ae9df26b99a1a45",
    openai_api_base='https://api.deepseek.com',
    max_tokens=1024
)
rou_File="test/try.rou.xml"
edg_File="test/try.edg.xml"
rouInfo=Tools.ReadFile(rou_File)
edgInfo=Tools.ReadFile(edg_File)
from langchain_openai import ChatOpenAI
from sspicon import ASC_REQ_FRAGMENT_SUPPLIED
import Tools
from Tools import ReadJson_1, generate_edge, generate_connection, generate_net, add_route_file, generate_route, generate_flow, generate_vtype, add_add_file, generate_traffic_light, generate_bus_stop, generate_sumocfg
chat = ChatOpenAI(
    model='deepseek-chat',
    openai_api_key="sk-3bd8ada756be4b9b9ae9df26b99a1a45",
    openai_api_base='https://api.deepseek.com',
    max_tokens=1024
)
rou_File="test/try.rou.xml"
edg_File="test/try.edg.xml"
rouInfo=Tools.ReadFile(rou_File)
edgInfo=Tools.ReadFile(edg_File)
agent = initialize_agent(
    tools,
    llm= chat,
    template="你拥有很多工具，你根据自己的需求选择工具完成用户的需求。",
    verbose=True,
    handle_parsing_errors = True
)
generate_vtype("(BUS, bus)")
ins=f"""
现在你拥有{rouInfo}sumo的路由文件信息和{edgInfo}sumo的边文件信息，你先帮我分析出路由文件中有多少个路由,然后你需要
生成车辆，这个工具如何使用都已经在描述中了，注意，你需要保证车辆的路由是存在与{rouInfo}sumo的路由文件中的。例如参数的传入可以是(vehicle2, route2)，
具体的参数根据你的需求来传入，你需要保证车辆的路由是存在与{rouInfo}sumo的路由文件中的，名字必须要和sumo的路由文件中的名字一致
"""
ans = agent.run(ins)
ins=f"""
你现在拥有{edgInfo}sumo的边文件信息，你需要生成车流信息，
你需要保证车流信息的边是存在于{edgInfo}sumo的边文件中的，你可以使用工具生成车流信息，具体的参数根据你的需求来传入
列如(flow1, edge5, edge2)，具体的参数根据你的需求来传入，你需要保证车流信息的边是存在于{edgInfo}sumo的边文件中的
名称必须要和sumo的边文件中的名字一致
"""
ans = agent.run(ins)
Tools.start_sumo_gui("(test/try.sumocfg)")
agent = initialize_agent(

    tools,
    llm= chat,
    template="你拥有很多工具，你根据自己的需求选择工具完成用户的需求。",
    verbose=True,
    handle_parsing_errors = True
)
generate_vtype("(BUS, bus)")
ins=f"""
现在你拥有{rouInfo}sumo的路由文件信息和{edgInfo}sumo的边文件信息，你先帮我分析出路由文件中有多少个路由,然后你需要
生成车辆，这个工具如何使用都已经在描述中了，注意，你需要保证车辆的路由是存在与{rouInfo}sumo的路由文件中的。例如参数的传入可以是(vehicle2, route2)，具体的参数根据你的需求来传入
你传入的route的id必须要在{rouInfo}sumo的路由文件中存在，名字必须要和sumo的路由文件中的名字一致
"""
ans = agent.run(ins)
ins=f"""
你现在拥有{edgInfo}sumo的边文件信息，你需要生成车流信息，
你需要保证车流信息的边是存在于{edgInfo}sumo的边文件中的，你可以使用工具生成车流信息，具体的参数根据你的需求来传入
列如(flow1, edge5, edge2)，具体的参数根据你的需求来传入
"""
ans = agent.run(ins)
Tools.start_sumo_gui("(test/try.sumocfg)")
