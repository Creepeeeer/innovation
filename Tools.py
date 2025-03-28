

import os
import traci
import xml.etree.ElementTree as ET
import logging
import sumolib
import sys
import time


if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
    # print(sys.path)
    # print('SUMO_HOME is In Environment!')
else:
    sys.exit("please declare environment variable 'SUMO_HOME'")
# print(tools)
from sumolib import checkBinary


def ReadJson_1(ins):
    with open('Config/Exa_1.json','r') as f:
        json_example = f.read()
        print(json_example)
    return json_example

def WriteJson_1(ins):
    with open('Config/Exa_1_test.json','w') as f:
        f.write(ins)
    return ins


def add_net_file(ins):

    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
    config_file_path=inputs[0]
    net_file_value=inputs[1]


    #将net_file_value与sumocfg文件的共同根目录删除
    net_file_value = net_file_value.split('/')[-1]

    # 解析 .sumocfg 文件
    tree = ET.parse(config_file_path)
    root = tree.getroot()

    # 确保 <input> 标签存在
    input_element = root.find('input')
    if input_element is None:
        input_element = ET.SubElement(root, 'input')

    # 查找或创建 <net-files> 标签
    net_files_element = input_element.find('net-file')
    if net_files_element is None:
        net_files_element = ET.SubElement(input_element, 'net-file')

    # 设置 <net-files> 标签的值
    net_files_element.set('value', net_file_value)

    # 写入修改后的 XML 到新文件中（或者覆盖原文件）
    output_file_path = config_file_path
    with open(output_file_path, 'wb') as f:  # 使用 'wb' 模式打开文件
        tree.write(f, encoding='utf-8', xml_declaration=True)

ADD_NET_FILES='''参数config_file_path是sumocfg文件地址，net_file_value是net文件名称,作用是在sumocfg文件中添加net文件'''


def generate_node(ins):
    #初始化参数
    x=y=0
    type='priority'
    file='test/try.nod.xml'


    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
    id=inputs[0]
    x=inputs[1]
    y=inputs[2]
    if len(inputs)>3:
        type=inputs[3]


    #确保文件存在,不存在则创建,并写入<nodes>标签
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<nodes>\n</nodes>')
            pass


    logging.info('Generating node {}'.format(id))

    tree = ET.parse(file)
    root = tree.getroot()

    #确保root是<nodes>标签
    if root.tag != 'nodes':
        root = ET.Element('nodes')

    #生成node
    node_element = ET.SubElement(root, 'node')
    node_element.set('id', id)
    node_element.set('x', x)
    node_element.set('y', y)
    node_element.set('type', type)

    #写入修改后的XML到新文件中（或者覆盖原文件）
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info('Node generated.')
    return "Node generated successfully."

GENERATE_NODE='''参数id是节点名称，x和y是坐标，type是节点类型，file是节点文件地址,作用是在节点文件中生成节点，请把参数分开填入，不要把参数当作一句话填入,你需要传入三个三个参数
第一个是节点的名称，第二个是节点的x坐标，第三个是节点的y坐标，第四个是节点的类型，你需要根据你的需求来定义节点的类型,注意你需要分开传入三个参数否则会报错,
并且你需要用 ()将参数包裹起来并且参数不需要用""包裹，直接传入  注意：禁止混合输出步骤描述和最终答案！'''


def generate_edge(ins):

    #初始化参数
    from_node=0
    to_node=0
    line_num=0
    speed='13.9'
    file='test/try.edg.xml'

    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
    id=inputs[0]
    if len(inputs)>1:
        from_node=inputs[1]
    if len(inputs)>2:
        to_node=inputs[2]
    if len(inputs)>3:
        line_num=inputs[3]
    if len(inputs)>4:
        speed=inputs[4]

    #确保文件存在,不存在则创建,并写入<edges>标签
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<edges>\n</edges>')
            pass


    logging.info('Generating edge {}'.format(id))

    tree = ET.parse(file)
    root = tree.getroot()

    #确保root是<edges>标签
    if root.tag != 'edges':
        root = ET.Element('edges')

    #生成edge
    edge_element = ET.SubElement(root, 'edge')
    edge_element.set('id', id)
    edge_element.set('from', from_node)
    edge_element.set('to', to_node)
    edge_element.set('numLanes', line_num)
    edge_element.set('speed', speed)

    #写入修改后的XML到新文件中（或者覆盖原文件）
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info('Edge generated.')
    return "Edge generated successfully."

GENERATE_EDGE='''参数id是边名称，from_node是起点节点，to_node是终点节点，line_num是车道数量，speed是车道速度，file是边文件地址,作用是在边文件中生成边
注意！！
1.如果用户没有明确说生成单向的道路，你在调用此工具函数时你需要调用两次这个函数，第一次是from到to，第二次是to到from，两次之间交换from和to的值。
2.并且你需要用 ()将参数包裹起来
3.并且参数不需要用""包裹，直接传入
注意：禁止混合输出步骤描述和最终答案！'''


def generate_connection(ins):
    #初始化参数
    file='test/try.con.xml'

    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
    from_edge=inputs[0]
    to_edge=inputs[1]

    #确保文件存在,不存在则创建,并写入<connections>标签
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<connections>\n</connections>')
            pass

    logging.info('Generating connection from {} to {}'.format(from_edge, to_edge))

    tree = ET.parse(file)
    root = tree.getroot()

    #确保root是<connections>标签
    if root.tag != 'connections':
        root = ET.Element('connections')

    #生成connection
    connection_element = ET.SubElement(root, 'connection')
    connection_element.set('from', from_edge)
    connection_element.set('to', to_edge)

    #写入修改后的XML到新文件中（或者覆盖原文件）
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info('Connection generated.')
    return "Connection generated successfully."

GENERATE_CONNECTION='''参数from_edge是起点边，to_edge是终点边，file是连接文件名称,作用是在连接文件中生成连接
注意！！
1.连接要有直行，左转，右转的连接，所以你需要调用三次这个函数，分别是直行，左转，右转
2.并且你需要用 ()将参数包裹起来
3.并且参数不需要用""包裹，直接传入'''

def generate_net(ins):
    #初始化参数
    output_file='test/try.net.xml'
    node_files='test/try.nod.xml'
    edge_files='test/try.edg.xml'
    connection_files='test/try.con.xml'
    type_files='none'

    #参数处理
    # inputs=ins[1:-1]
    # if len(inputs)>0:
    #     inputs=inputs.split(", ")
    # output_file=inputs[0]
    # if len(inputs)>1:
    #     node_files=inputs[1]
    # if len(inputs)>2:
    #     edge_files=inputs[2]
    # if len(inputs)>3:
    #     connection_files=inputs[3]
    # if len(inputs)>4:
    #     type_files=inputs[4]

    #对每个不是none的文件使用netconvert像os.system('netconvert --node-files=net.nod.xml --edge-files=net.edg.xml --output-file=map.net.xml')转换
    command='netconvert'
    if node_files!='none':
        command+=' --node-files='+node_files
    if edge_files!='none':
        command+=' --edge-files='+edge_files
    if connection_files!='none':
        command+=' --connection-files='+connection_files
    if type_files!='none':
        command+=' --type-files='+type_files
    command+=' --output-file='+output_file
    res=os.popen(command)
    str=res.read()
    print(str[:7])
    if str[:7]!='Success':
        return "Error"
    logging.info('Net generated.')
    name='test/try.sumocfg'
    name="("+name+", "+output_file+")"
    add_net_file(name)
    return "Success"
GENERATE_NET='''参数output_file是生成的net文件地址，node_files是节点文件地址，edge_files是边文件地址，connection_files是连接文件地址，type_files是类型文件地址,作用是生成net文件，并在sumocfg文件中添加net文件
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.如果你没有传入参数，那么默认使用test/try.net.xml文件'''


def add_route_file(ins):
    #初始化参数
    route_file_value='test/try.rou.xml'
    config_file_path='test/try.sumocfg'

    #参数处理

    # config_file_path=inputs[0]
    # route_file_value=inputs[1]

    #将route_file_value与sumocfg文件的共同根目录删除
    route_file_value = route_file_value.split('/')[-1]

    # 解析 .sumocfg 文件
    tree = ET.parse(config_file_path)
    root = tree.getroot()

    # 确保 <input> 标签存在
    input_element = root.find('input')
    if input_element is None:
        input_element = ET.SubElement(root, 'input')

    # 查找或创建 <route-files> 标签
    route_files_element = input_element.find('route-files')
    if route_files_element is None:
        route_files_element = ET.SubElement(input_element, 'route-files')

    # 设置 <route-files> 标签的值
    route_files_element.set('value', route_file_value)

    # 写入修改后的 XML 到新文件中（或者覆盖原文件）
    output_file_path = config_file_path
    with open(output_file_path, 'wb') as f:  # 使用 'wb' 模式打开文件
        tree.write(f, encoding='utf-8', xml_declaration=True)

ADD_ROUTE_FILES='''参数config_file_path是sumocfg文件名称，route_file_value是route文件名称,作用是在sumocfg文件中添加route文件
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
'''

def generate_route(ins):
    #初始化参数
    repeat='0'
    file='test/try.rou.xml'

    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
    id=inputs[0]
    edges=inputs[1]
    # if len(inputs)>2:
    #     file=inputs[2]

    #确保文件存在,不存在则创建,并写入<routes>标签
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<routes>\n</routes>')
            name='test/try.sumocfg'
            name="("+name+", "+file+")"
            add_route_file(name)
            pass

    logging.info('Generating route {}'.format(id))

    tree = ET.parse(file)
    root = tree.getroot()

    #确保root是<routes>标签
    if root.tag != 'routes':
        root = ET.Element('routes')

    #生成route
    route_element = ET.SubElement(root, 'route')
    route_element.set('id', id)
    route_element.set('edges', edges)

    #写入修改后的XML到新文件中（或者覆盖原文件）
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info('Route generated.')
    return "Route generated successfully."

GENERATE_ROUTE='''参数id是路由名称，edges是边名称，作用是在路由文件中生成路由
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.edges是一条路由中经过的所有边，你需要用空格分开，按照经过的顺序来传入，如edge1 edge2 edge3 edge4意味着这条
路由的路线是从edge1到edge2再到edge3最后到edge4，你需要确保你传入的边是连通的，也就是边与边之间是在connect文件中连接的
如(route1,edge1 edge2 edge3 edge4)'''


def generate_vehicle(ins):
    #初始化参数
    type='none'
    stop='none'
    depart='0'
    color='1,1,0'
    file='test/try.rou.xml'

    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
    id=inputs[0]
    route=inputs[1]
    if len(inputs)>2:
        type=inputs[2]
    if len(inputs)>3:
        stop=inputs[3]
    if len(inputs)>4:
        depart=inputs[4]
    if len(inputs)>5:
        color=inputs[5]
    # if len(inputs)>6:
    #     file=inputs[6]

    #确保文件存在,不存在则创建,并写入<routes>标签
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<routes>\n</routes>')
            name='test/try.sumocfg'
            name="("+name+","+file+")"
            add_route_file(name)
            pass

    logging.info('Generating vehicle {}'.format(id))

    tree = ET.parse(file)
    root = tree.getroot()

    #确保root是<routes>标签
    if root.tag != 'routes':
        root = ET.Element('routes')

    #生成vehicle
    vehicle_element = ET.SubElement(root, 'vehicle')
    vehicle_element.set('id', id)
    vehicle_element.set('route', route)
    vehicle_element.set('depart', depart)
    vehicle_element.set('color', color)
    if(type!='none'):
        vehicle_element.set('type', type)
    if(stop!='none'):
        duration = '20'
        vehicle_stop=ET.SubElement(vehicle_element, 'stop', attrib={'busStop': stop, 'duration': duration})

    #写入修改后的XML到新文件中（或者覆盖原文件）
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info('Vehicle generated.')
    return "Vehicle generated successfully."

GENERATE_VEHICLE='''参数id是车辆名称，route是路由名称，depart是出发时间，color是颜色，file是路由文件地址,作用是在路由文件中生成车辆
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.你需要指定车辆的路由，也就是车辆的行驶路线，你需要传入路由的名称
4.你需要指定车辆的出发时间，你需要传入一个数字，代表出发时间
例如参数的传入可以是(vehicle2, route2)，具体的参数根据你的需求来传入
'''


def generate_flow(ins):
    #初始化参数
    begin='0'
    end='1000'
    vehsPerHour='300'
    file='test/try.rou.xml'

    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
    id=inputs[0]
    from_edge=inputs[1]
    to_edge=inputs[2]
    if len(inputs)>3:
        begin=inputs[3]
    if len(inputs)>4:
        end=inputs[4]
    if len(inputs)>5:
        vehsPerHour=inputs[5]
    # if len(inputs)>6:
    #     file=inputs[6]

    #确保文件存在,不存在则创建,并写入<routes>标签
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<routes>\n</routes>')
            name='test/try.sumocfg'
            name="("+name+","+file+")"
            add_route_file(name)
            pass

    logging.info('Generating flow {}'.format(id))

    tree = ET.parse(file)
    root = tree.getroot()

    #确保root是<routes>标签
    if root.tag != 'routes':
        root = ET.Element('routes')

    #生成flow
    flow_element = ET.SubElement(root, 'flow')
    flow_element.set('id', id)
    flow_element.set('from', from_edge)
    flow_element.set('to', to_edge)
    flow_element.set('begin', begin)
    flow_element.set('end', end)
    flow_element.set('vehsPerHour', vehsPerHour)

    #写入修改后的XML到新文件中（或者覆盖原文件）
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info('Flow generated.')
    return "Flow generated successfully."

GENERATE_FLOW='''参数id是流名称，from_edge是起点边，to_edge是终点边，begin是开始时间，end是结束时间，vehsPerHour是每小时车辆数，file是路由文件地址,作用是在路由文件中生成流
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.你需要指定车流的起点和终点，这个车流中的所有车辆，都会从起点边行驶到终点边
4.你需要指定车流的开始时间和结束时间，你需要传入两个数字，代表第一辆车的出发时间和最后一辆车结束时间
'''

def generate_vtype(ins):
    #初始化参数
    file='test/try.rou.xml'

    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
    id=inputs[0]
    vClass=inputs[1]
    # if len(inputs)>2:
    #     file=inputs[2]


    #确保文件存在,不存在则创建,并写入<routes>标签
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<routes>\n</routes>')
            name='test/try.sumocfg'
            name="("+name+","+file+")"
            add_route_file(name)
            pass

    logging.info('Generating vtype {}'.format(id))

    tree = ET.parse(file)
    root = tree.getroot()

    #确保root是<routes>标签
    if root.tag != 'routes':
        root = ET.Element('routes')

    #生成vtype
    vtype_element = ET.SubElement(root, 'vType')
    vtype_element.set('id', id)
    vtype_element.set('vClass', vClass)

    #写入修改后的XML到新文件中（或者覆盖原文件）
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info('Vtype generated.')
    return "Vtype generated successfully."

GENERATE_VTYPE='''参数id是车辆类型名称，vClass是车辆类型，file是路由文件地址,作用是在路由文件中生成车辆类型
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.车辆类型有很多种，你需要根据你的需求来定义车辆类型，比如小车，大车，自行车，公交车等等
4.你需要传入车辆类型的名称和车辆类型的具体类型，分别是id和vClass
'''

def add_add_file(ins):

    #初始化参数
    config_file_path='test/try.sumocfg'
    add_file_value='test/try.add.xml'


    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
    # config_file_path=inputs[0]
    # add_file_value=inputs[1]


    #将add_file_value与sumocfg文件的共同根目录删除
    add_file_value = add_file_value.split('/')[-1]

    # 解析 .sumocfg 文件
    tree = ET.parse(config_file_path)
    root = tree.getroot()

    # 确保 <input> 标签存在
    input_element = root.find('input')
    if input_element is None:
        input_element = ET.SubElement(root, 'input')

    # 查找或创建 <add-files> 标签
    add_files_element = input_element.find('additional-files')
    if add_files_element is None:
        add_files_element = ET.SubElement(input_element, 'additional-files')

    # 设置 <add-files> 标签的值
    add_files_element.set('value', add_file_value)

    # 写入修改后的 XML 到新文件中（或者覆盖原文件）
    output_file_path = config_file_path
    with open(output_file_path, 'wb') as f:  # 使用 'wb' 模式打开文件
        tree.write(f, encoding='utf-8', xml_declaration=True)

ADD_ADD_FILES='''参数config_file_path是sumocfg文件地址，add_file_value是add文件名称,作用是在sumocfg文件中添加add文件
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.如果你没有传入参数，那么默认使用test/try.add.xml文件'''

def generate_traffic_light(ins):
    #初始化参数
    offset='0'
    file='test/try.add.xml'

    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
    id=inputs[0]
    type=inputs[1]
    if len(inputs)>2:
        offset=inputs[2]
    # if len(inputs)>3:
    #     file=inputs[3]


    #确保文件存在,不存在则创建,并写入<additional>标签
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<additional>\n</additional>')
            name='test/try.sumocfg'
            name="("+name+", "+file+")"
            add_add_file(name)
            pass

    logging.info('Generating traffic light {}'.format(id))

    tree = ET.parse(file)
    root = tree.getroot()

    #确保root是<additional>标签
    if root.tag != 'additional':
        root = ET.Element('additional')

    #生成traffic light,标签名为tlLogic，有尾标签</tlLogic>
    traffic_light_element = ET.SubElement(root, 'tlLogic', attrib={'id': id, 'type': type, 'offset': offset})
    #设置子标签phase
    phase_element = ET.SubElement(traffic_light_element, 'phase', attrib={'duration': '31', 'state': 'rrrrGGGGrrrrGGGG'})
    phase_element = ET.SubElement(traffic_light_element, 'phase', attrib={'duration': '6', 'state': 'yyyyGGGGyyyyGGGG'})
    phase_element = ET.SubElement(traffic_light_element, 'phase', attrib={'duration': '31', 'state': 'rrrryyyyrrrryyyy'})
    phase_element = ET.SubElement(traffic_light_element, 'phase', attrib={'duration': '6', 'state': 'GGGGrrrrGGGGrrrr'})

    #写入修改后的XML到新文件中（或者覆盖原文件）
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info('Traffic light generated.')
    return "Traffic light generated successfully."

GENERATE_TRAFFIC_LIGHT='''参数id是交通灯名称，type是交通灯类型，offset是偏移量，file是add文件地址,作用是在add文件中生成交通灯
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.你需要指定交通灯的类型，一般默认static
4.你需要指定交通灯的偏移量，你需要传入一个数字，代表偏移量，一般都是0
'''

def generate_bus_stop(ins):
    #初始化参数
    file='test/try.add.xml'

    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
    id=inputs[0]
    edge=inputs[1]
    startPos=inputs[2]
    endPos=inputs[3]
    # if len(inputs)>4:
    #     file=inputs[4]

    #确保文件存在,不存在则创建,并写入<additional>标签
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<additional>\n</additional>')
            name='test/try.sumocfg'
            name="("+name+","+file+")"
            add_add_file(name)
            pass

    logging.info('Generating bus stop {}'.format(id))

    tree = ET.parse(file)
    root = tree.getroot()

    #确保root是<additional>标签
    if root.tag != 'additional':
        root = ET.Element('additional')

    #生成bus stop,先获取边上的车道
    lane = sumolib.net.readNet('test/try.net.xml').getEdge(edge).getLane(0).getID()
    #生成bus stop
    bus_stop_element = ET.SubElement(root, 'busStop', attrib={'id': id, 'lane': lane, 'startPos': startPos, 'endPos': endPos})

    #写入修改后的XML到新文件中（或者覆盖原文件）
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info('Bus stop generated.')
    return "Bus stop generated successfully."

GENERATE_BUS_STOP='''参数id是车站名称，edge是边名称，startPos是起始位置，endPos是结束位置，file是add文件地址,作用是在add文件中生成车站
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.你需要指定车站的位置，你需要传入边的名称，表面车站会在这个边上，并且你需要传入起始位置和结束位置，表示车站在
这条边上的位置与长度
'''



class Sim(object):
    def __init__(self, sumo_config, GUI=True):
        self.sumo_config = sumo_config  # sumo config 文件
        self.launch_env_flag = False
        self.GUI = GUI

    def launchEnv(self):
        """开始模拟(通过traci来获得其中数据)
        """
        if self.GUI:
            sumo_gui = 'sumo-gui'
        else:
            sumo_gui = 'sumo'

        traci.start([
            sumo_gui,
            "-c", self.sumo_config, "--start", "--quit-on-end"
        ])  # "-v" 显示仿真详细信息
        self.launch_env_flag = True

    def close(self):
        """关闭实验环境
        """
        traci.close()
        self.launch_env_flag = False
        sys.stdout.flush()

    def reset(self):
        """关闭当前环境, 并开启一个新的环境
        """
        self.close()
        self.launchEnv()

    def step(self):
        """一直进行仿真，直到结束
        """
        steps = 0
        assert self.launch_env_flag
        while traci.simulation.getMinExpectedNumber() > 0:  # 当路网里面还有车。traci.simulation.getMinExpectedNumber() 函数获取当前正在活动的车辆以及准备活动的车辆数。表示路网中车辆数。如果车辆数为 0，说明所有车辆已经离开路网。仿真可以停止了。
            traci.simulationStep()  # traci.simulationStep()函数可以使整个仿真向后运行1s
            steps = steps + 1
            time.sleep(0.1)
        # print(steps)


    def runSim(self):
        """开始模拟
        """

        start=time.time()
        self.launchEnv()  # 初始化环境
        try:
            self.step()  # 进行模拟
        except Exception as e:
            print(e)
        self.close()  # 关闭环境


def start_sumo_gui(ins):

    #初始化参数
    sumo_config = "test/try.sumocfg"

    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
  
    # if len(inputs)>0:
    #     sumo_config=inputs[0]
    sumo_sim = Sim(sumo_config)
    sumo_sim.runSim()

START_SUMO_GUI='''参数sumo_config是sumocfg文件地址,作用是启动sumo-gui
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.如果你没有传入参数，那么默认使用test/try.sumocfg文件
'''

def generate_sumocfg(ins):
    #初始化参数
    file='test/try.sumocfg'

    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
    # if len(inputs)>0:
    #     file=inputs[0]

    #确保文件存在,不存在则创建,并写入<configuration>标签
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<configuration>\n</configuration>')
            pass

    logging.info('Generating sumocfg')

    tree = ET.parse(file)
    root = tree.getroot()

    #确保root是<configuration>标签
    if root.tag != 'configuration':
        root = ET.Element('configuration')

    #设置input标签块
    input_element = ET.SubElement(root, 'input')
    #设置time标签
    time_element = ET.SubElement(root, 'time')
    time_element.set('begin', '0')
    time_element.set('end', '1000')

    #写入修改后的XML到新文件中（或者覆盖原文件）
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info('Sumocfg generated.')
    return "Sumocfg generated successfully."

GENERATE_SUMOCFG='''参数file是sumocfg文件地址,作用是在sumocfg文件中生成sumocfg
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.如果你没有传入参数，那么默认使用test/try.sumocfg文件'''

def clear_file(ins):
    #参数处理
    inputs=ins[1:-1]
    inputs=inputs.split(", ")
    file=inputs[0]

    #删除文件
    if os.path.exists(file):
        os.remove(file)
        return "File cleared successfully."
    else:
        return "File not found."

CLEAR_FILE='''参数file是文件地址,作用是删除你指定的文件
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入'''




def ReadFile(file):
    with open(file, 'r') as f:
        return f.read()



if __name__ == '__main__':
    # clear_file("(test/try.net.xml)")
    # clear_file("(test/try.nod.xml)")
    # clear_file("(test/try.edg.xml)")
    # clear_file("(test/try.con.xml)")
    # clear_file("(test/try.rou.xml)")
    # clear_file("(test/try.add.xml)")
    # clear_file("(test/try.sumocfg)")
    # generate_sumocfg("(test/try.sumocfg)")
    # generate_node("(node1, 0, 0, traffic_light)")
    # generate_node("(node2, 100, 0)")
    # generate_node("(node3, 0, 100)")
    # generate_node("(node4, -100, 0)")
    # generate_node("(node5, 0, -100)")
    #
    # generate_edge("(edge1, node1, node2, 2)")
    # generate_edge("(edge2, node1, node3, 2)")
    # generate_edge("(edge3, node1, node4, 2)")
    # generate_edge("(edge4, node1, node5, 2)")
    # generate_edge("(edge5, node2, node1, 2)")
    # generate_edge("(edge6, node3, node1, 2)")
    # generate_edge("(edge7, node4, node1, 2)")
    # generate_edge("(edge8, node5, node1, 2)")
    #
    # generate_connection("(edge5, edge2)")
    # generate_connection("(edge5, edge3)")
    # generate_connection("(edge5, edge4)")
    # generate_connection("(edge6, edge1)")
    # generate_connection("(edge6, edge3)")
    # generate_connection("(edge6, edge4)")
    # generate_connection("(edge7, edge1)")
    # generate_connection("(edge7, edge2)")
    # generate_connection("(edge7, edge4)")
    # generate_connection("(edge8, edge1)")
    # generate_connection("(edge8, edge2)")
    # generate_connection("(edge8, edge3)")

    # aas = generate_net("(test/try.net.xml, test/try.nod.xml, test/try.edg.xml, test/try.con.xml)")
    # print('=-----='+aas)
    # generate_route("(route1, edge5 edge2)")
    # generate_route("(route2, edge5 edge3)")
    # generate_route("(route3, edge5 edge4)")
    # generate_route("(route4, edge8 edge1)")



    # generate_vtype("(BUS, bus)")
    # generate_vehicle("(vehicle2, route2)")
    # generate_vehicle("(vehicle3, route3)")
    # generate_vehicle("(vehicle4, route4)")
    # generate_flow("(flow1, edge5, edge2)")
    # generate_flow("(flow2, edge7, edge3)")
    # generate_traffic_light("(node1, static)")
    # generate_bus_stop("(stop1, edge5, 50, 70)")
    # generate_vehicle("(vehicle1, route1, BUS, stop1)")
    start_sumo_gui("(test/try.sumocfg)")
    print("done")