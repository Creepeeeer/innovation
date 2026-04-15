import os
import subprocess
# sumo-gui.exe 路径（已根据你的实际安装位置设置）
#sumo_gui_path = r"G:\\sumo\\bin\\sumo-gui.exe"

import traci
import xml.etree.ElementTree as ET
import logging
import sumolib
import sys
import time

if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
else:
    sys.exit("please declare environment variable 'SUMO_HOME'")
def ReadJson_1(ins):
    with open('Config/Exa_1.json', 'r') as f:
        json_example = f.read()
        print(json_example)
    return json_example
def WriteJson_1(ins):
    with open('Config/Exa_1_test.json', 'w') as f:
        f.write(ins)
    return ins
def add_net_file(ins):
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    config_file_path = inputs[0]
    net_file_value = inputs[1]
    net_file_value = net_file_value.split('/')[-1]
    tree = ET.parse(config_file_path)
    root = tree.getroot()
    input_element = root.find('input')
    if input_element is None:
        input_element = ET.SubElement(root, 'input')
    net_files_element = input_element.find('net-file')
    if net_files_element is None:
        net_files_element = ET.SubElement(input_element, 'net-file')
    net_files_element.set('value', net_file_value)
    output_file_path = config_file_path
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)


ADD_NET_FILES = '''参数config_file_path是sumocfg文件地址，net_file_value是net文件名称,作用是在sumocfg文件中添加net文件'''
def generate_node(ins):
    x = y = 0
    type = 'priority'
    file = 'output/try.nod.xml'
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    id = inputs[0]
    x = inputs[1]
    y = inputs[2]
    if len(inputs) > 3:
        type = inputs[3]
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<nodes>\n</nodes>')
            pass
    logging.info('Generating node {}'.format(id))
    tree = ET.parse(file)
    root = tree.getroot()
    if root.tag != 'nodes':
        root = ET.Element('nodes')
    node_element = ET.SubElement(root, 'node')
    node_element.set('id', id)
    node_element.set('x', x)
    node_element.set('y', y)
    node_element.set('type', type)
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)
    logging.info('Node generated.')
    return "Node generated successfully."
GENERATE_NODE = '''参数id是节点名称，x和y是坐标，type是节点类型，file是节点文件地址,作用是在节点文件中生成节点，请把参数分开填入，不要把参数当作一句话填入,你需要传入三个三个参数
第一个是节点的名称，第二个是节点的x坐标，第三个是节点的y坐标，第四个是节点的类型，你需要根据你的需求来定义节点的类型,注意你需要分开传入三个参数否则会报错,
并且你需要用 ()将参数包裹起来并且参数不需要用""包裹，直接传入  注意：禁止混合输出步骤描述和最终答案！'''
def generate_edge(ins):
    from_node = 0
    to_node = 0
    line_num = 0
    speed = '13.9'
    file = 'output/try.edg.xml'
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    id = inputs[0]
    if len(inputs) > 1:
        from_node = inputs[1]
    if len(inputs) > 2:
        to_node = inputs[2]
    if len(inputs) > 3:
        line_num = inputs[3]
    if len(inputs) > 4:
        speed = inputs[4]
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<edges>\n</edges>')
            pass
    logging.info('Generating edge {}'.format(id))
    tree = ET.parse(file)
    root = tree.getroot()
    if root.tag != 'edges':
        root = ET.Element('edges')
    edge_element = ET.SubElement(root, 'edge')
    edge_element.set('id', id)
    edge_element.set('from', from_node)
    edge_element.set('to', to_node)
    edge_element.set('numLanes', line_num)
    edge_element.set('speed', speed)
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)
    logging.info('Edge generated.')
    return "Edge generated successfully."
GENERATE_EDGE = '''参数id是边名称，from_node是起点节点，to_node是终点节点，line_num是车道数量，speed是车道速度，file是边文件地址,作用是在边文件中生成边
注意！！
1.如果用户没有明确说生成单向的道路，你在调用此工具函数时你需要调用两次这个函数，第一次是from到to，第二次是to到from，两次之间交换from和to的值。
2.并且你需要用 ()将参数包裹起来
3.并且参数不需要用""包裹，直接传入
注意：禁止混合输出步骤描述和最终答案！'''
def generate_connection(ins):
    file = 'output/try.con.xml'
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    from_edge = inputs[0]
    to_edge = inputs[1]
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<connections>\n</connections>')
            pass
    logging.info('Generating connection from {} to {}'.format(from_edge, to_edge))
    tree = ET.parse(file)
    root = tree.getroot()
    if root.tag != 'connections':
        root = ET.Element('connections')
    connection_element = ET.SubElement(root, 'connection')
    connection_element.set('from', from_edge)
    connection_element.set('to', to_edge)
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)
    logging.info('Connection generated.')
    return "Connection generated successfully."
GENERATE_CONNECTION = '''参数from_edge是起点边，to_edge是终点边，file是连接文件名称,作用是在连接文件中生成连接
注意！！
1.连接要有直行，左转，右转的连接，所以你需要调用三次这个函数，分别是直行，左转，右转
2.并且你需要用 ()将参数包裹起来
3.并且参数不需要用""包裹，直接传入'''
def generate_net(ins):
    output_file = 'output/try.net.xml'
    node_files = 'output/try.nod.xml'
    edge_files = 'output/try.edg.xml'
    connection_files = 'output/try.con.xml'
    type_files = 'none'
    command = 'netconvert'
    if node_files != 'none':
        command += ' --node-files=' + node_files
    if edge_files != 'none':
        command += ' --edge-files=' + edge_files
    if connection_files != 'none':
        command += ' --connection-files=' + connection_files
    if type_files != 'none':
        command += ' --type-files=' + type_files
    command += ' --output-file=' + output_file
    res = os.popen(command)
    str = res.read()
    print(str[:7])
    if str[:7] != 'Success':
        return str
    logging.info('Net generated.')
    name = 'output/try.sumocfg'
    name = "(" + name + ", " + output_file + ")"
    add_net_file(name)
    return "OK"
GENERATE_NET = '''参数output_file是生成的net文件地址，node_files是节点文件地址，edge_files是边文件地址，connection_files是连接文件地址，type_files是类型文件地址,作用是生成net文件，并在sumocfg文件中添加net文件
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.如果你没有传入参数，那么默认使用test/try.net.xml文件'''
def add_route_file(ins):
    route_file_value = 'output/try.rou.xml'
    config_file_path = 'output/try.sumocfg'
    route_file_value = route_file_value.split('/')[-1]
    tree = ET.parse(config_file_path)
    root = tree.getroot()
    input_element = root.find('input')
    if input_element is None:
        input_element = ET.SubElement(root, 'input')
    route_files_element = input_element.find('route-files')
    if route_files_element is None:
        route_files_element = ET.SubElement(input_element, 'route-files')
    route_files_element.set('value', route_file_value)
    output_file_path = config_file_path
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)
ADD_ROUTE_FILES = '''参数config_file_path是sumocfg文件名称，route_file_value是route文件名称,作用是在sumocfg文件中添加route文件
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
'''
def generate_route(ins):
    repeat = '0'
    file = 'output/try.rou.xml'
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    id = inputs[0]
    edges = inputs[1]
    if edges[-1]==')':
        edges=edges[:-1]
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<routes>\n</routes>')
            name = 'output/try.sumocfg'
            name = "(" + name + ", " + file + ")"
            add_route_file(name)
            pass
    logging.info('Generating route {}'.format(id))
    tree = ET.parse(file)
    root = tree.getroot()
    if root.tag != 'routes':
        root = ET.Element('routes')
    route_element = ET.SubElement(root, 'route')
    route_element.set('id', id)
    route_element.set('edges', edges)
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)
    logging.info('Route generated.')
    return "Route generated successfully."
GENERATE_ROUTE = '''参数id是路由名称，edges是边名称，作用是在路由文件中生成路由
注意！！命名route时你需要考虑你自己曾经的输入检查不能重复
例如你需要查询自己之前的参数传递，如果包含了id 为route1，那么你接下来都不可以再使用route1作为id
你必须要使用route2或者其他的id，否则会报错，必须保证id的唯一性
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.edges是一条路由中经过的所有边，你需要用空格分开，按照经过的顺序来传入，如edge1 edge2 edge3 edge4意味着这条
路由的路线是从edge1到edge2再到edge3最后到edge4，你需要确保你传入的边是连通的，也就是边与边之间是在connect文件中连接的
如(route1,edge1 edge2 edge3 edge4)'''
def generate_vehicle(ins):
    type = 'none'
    stop = 'none'
    depart = '0'
    color = '1,1,0'
    file = 'output/try.rou.xml'
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    id = inputs[0]
    route = inputs[1]
    if len(inputs) > 2:
        type = inputs[2]
    if len(inputs) > 3:
        stop = inputs[3]
    if len(inputs) > 4:
        depart = inputs[4]
    if len(inputs) > 5:
        color = inputs[5]
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<routes>\n</routes>')
            name = 'output/try.sumocfg'
            name = "(" + name + "," + file + ")"
            add_route_file(name)
            pass
    logging.info('Generating vehicle {}'.format(id))
    tree = ET.parse(file)
    root = tree.getroot()
    if root.tag != 'routes':
        root = ET.Element('routes')
    vehicle_element = ET.SubElement(root, 'vehicle')
    vehicle_element.set('id', id)
    vehicle_element.set('route', route)
    vehicle_element.set('depart', depart)
    vehicle_element.set('color', color)
    if (type != 'none'):
        vehicle_element.set('type', type)
    if (stop != 'none'):
        duration = '20'
        vehicle_stop = ET.SubElement(vehicle_element, 'stop', attrib={'busStop': stop, 'duration': duration})
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)
    logging.info('Vehicle generated.')
    return "Vehicle generated successfully."
GENERATE_VEHICLE = '''参数id是车辆名称，route是路由名称
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.你需要指定车辆的路由，也就是车辆的行驶路线，你需要传入路由的名称
4.你需要指定车辆的出发时间，你需要传入一个数字，代表出发时间
例如参数的传入可以是(vehicle2, route2)，具体的参数根据你的需求来传入
'''
def generate_flow(ins):
    begin = '0'
    end = '1000'
    vehsPerHour = '300'
    file = 'output/try.rou.xml'
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    id = inputs[0]
    from_edge = inputs[1]
    to_edge = inputs[2]
    if len(inputs) > 3:
        begin = inputs[3]
    if len(inputs) > 4:
        end = inputs[4]
    if len(inputs) > 5:
        vehsPerHour = inputs[5]
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<routes>\n</routes>')
            name = 'output/try.sumocfg'
            name = "(" + name + "," + file + ")"
            add_route_file(name)
            pass
    logging.info('Generating flow {}'.format(id))
    tree = ET.parse(file)
    root = tree.getroot()
    if root.tag != 'routes':
        root = ET.Element('routes')
    flow_element = ET.SubElement(root, 'flow')
    flow_element.set('id', id)
    flow_element.set('from', from_edge)
    flow_element.set('to', to_edge)
    flow_element.set('begin', begin)
    flow_element.set('end', end)
    flow_element.set('vehsPerHour', vehsPerHour)
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)
    logging.info('Flow generated.')
    return "Flow generated successfully."
GENERATE_FLOW = '''参数id是流名称，from_edge是起点边，to_edge是终点边，begin是开始时间，end是结束时间，vehsPerHour是每小时车辆数，file是路由文件地址,作用是在路由文件中生成流
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.你需要指定车流的起点和终点，这个车流中的所有车辆，都会从起点边行驶到终点边
4.你需要指定车流的开始时间和结束时间，你需要传入两个数字，代表第一辆车的出发时间和最后一辆车结束时间
例如(flow1, edge5, edge2)
'''
def generate_vtype(ins):
    file = 'output/try.rou.xml'
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    id = inputs[0]
    vClass = inputs[1]
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<routes>\n</routes>')
            name = 'output/try.sumocfg'
            name = "(" + name + "," + file + ")"
            add_route_file(name)
            pass
    logging.info('Generating vtype {}'.format(id))
    tree = ET.parse(file)
    root = tree.getroot()
    if root.tag != 'routes':
        root = ET.Element('routes')
    vtype_element = ET.SubElement(root, 'vType')
    vtype_element.set('id', id)
    vtype_element.set('vClass', vClass)
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)
    logging.info('Vtype generated.')
    return "Vtype generated successfully."
GENERATE_VTYPE = '''参数id是车辆类型名称，vClass是车辆类型，file是路由文件地址,作用是在路由文件中生成车辆类型
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.车辆类型有很多种，你需要根据你的需求来定义车辆类型，比如小车，大车，自行车，公交车等等
4.你需要传入车辆类型的名称和车辆类型的具体类型，分别是id和vClass
'''
def add_add_file(ins):
    config_file_path = 'output/try.sumocfg'
    add_file_value = 'output/try.add.xml'
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    add_file_value = add_file_value.split('/')[-1]
    tree = ET.parse(config_file_path)
    root = tree.getroot()
    input_element = root.find('input')
    if input_element is None:
        input_element = ET.SubElement(root, 'input')
    add_files_element = input_element.find('additional-files')
    if add_files_element is None:
        add_files_element = ET.SubElement(input_element, 'additional-files')
    add_files_element.set('value', add_file_value)
    output_file_path = config_file_path
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)
ADD_ADD_FILES = '''参数config_file_path是sumocfg文件地址，add_file_value是add文件名称,作用是在sumocfg文件中添加add文件
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.如果你没有传入参数，那么默认使用test/try.add.xml文件'''
def generate_traffic_light(ins):
    offset = '0'
    file = 'output/try.add.xml'
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    id = inputs[0]
    type = inputs[1]
    if len(inputs) > 2:
        offset = inputs[2]
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<additional>\n</additional>')
            name = 'output/try.sumocfg'
            name = "(" + name + ", " + file + ")"
            add_add_file(name)
            pass
    logging.info('Generating traffic light {}'.format(id))
    tree = ET.parse(file)
    root = tree.getroot()
    if root.tag != 'additional':
        root = ET.Element('additional')
    traffic_light_element = ET.SubElement(root, 'tlLogic', attrib={'id': id, 'type': type, 'offset': offset})
    phase_element = ET.SubElement(traffic_light_element, 'phase',
                                  attrib={'duration': '31', 'state': 'rrrrGGGGrrrrGGGG'})
    phase_element = ET.SubElement(traffic_light_element, 'phase', attrib={'duration': '6', 'state': 'yyyyGGGGyyyyGGGG'})
    phase_element = ET.SubElement(traffic_light_element, 'phase',
                                  attrib={'duration': '31', 'state': 'rrrryyyyrrrryyyy'})
    phase_element = ET.SubElement(traffic_light_element, 'phase', attrib={'duration': '6', 'state': 'GGGGrrrrGGGGrrrr'})
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)
    logging.info('Traffic light generated.')
    return "Traffic light generated successfully."
GENERATE_TRAFFIC_LIGHT = '''参数id是交通灯名称，type是交通灯类型，offset是偏移量，file是add文件地址,作用是在add文件中生成交通灯
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.你需要指定交通灯的类型，一般默认static
4.你需要指定交通灯的偏移量，你需要传入一个数字，代表偏移量，一般都是0
'''
def generate_bus_stop(ins):
    file = 'output/try.add.xml'
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    id = inputs[0]
    edge = inputs[1]
    startPos = inputs[2]
    endPos = inputs[3]
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<additional>\n</additional>')
            name = 'output/try.sumocfg'
            name = "(" + name + "," + file + ")"
            add_add_file(name)
            pass
    logging.info('Generating bus stop {}'.format(id))
    tree = ET.parse(file)
    root = tree.getroot()
    if root.tag != 'additional':
        root = ET.Element('additional')
    lane = sumolib.net.readNet('output/try.net.xml').getEdge(edge).getLane(0).getID()
    bus_stop_element = ET.SubElement(root, 'busStop',
                                     attrib={'id': id, 'lane': lane, 'startPos': startPos, 'endPos': endPos})
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)
    logging.info('Bus stop generated.')
    return "Bus stop generated successfully."
GENERATE_BUS_STOP = '''参数id是车站名称，edge是边名称，startPos是起始位置，endPos是结束位置，file是add文件地址,作用是在add文件中生成车站
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.你需要指定车站的位置，你需要传入边的名称，表面车站会在这个边上，并且你需要传入起始位置和结束位置，表示车站在
这条边上的位置与长度
'''
class Sim(object):
    def __init__(self, sumo_config, GUI=True):
        self.sumo_config = sumo_config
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
        ])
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
        while traci.simulation.getMinExpectedNumber() > 0:
            traci.simulationStep()
            steps = steps + 1
            time.sleep(0.1)
    def runSim(self):
        start = time.time()
        self.launchEnv()
        try:
            self.step()
        except Exception as e:
            print(e)
        self.close()
def start_sumo_gui(ins):
    sumo_config = "output/try.sumocfg"
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    sumo_sim = Sim(sumo_config)
    sumo_sim.runSim()
    sumo_gui_path=r"G:\sumo\bin\sumo-gui.exe"
    subprocess.Popen([sumo_gui_path, "-c", sumo_config])
START_SUMO_GUI = '''参数sumo_config是sumocfg文件地址,作用是启动sumo-gui
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.如果你没有传入参数，那么默认使用test/try.sumocfg文件
'''
def generate_sumocfg(ins):
    file = 'output/try.sumocfg'
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<configuration>\n</configuration>')
            pass
    logging.info('Generating sumocfg')
    tree = ET.parse(file)
    root = tree.getroot()
    if root.tag != 'configuration':
        root = ET.Element('configuration')
    input_element = ET.SubElement(root, 'input')
    time_element = ET.SubElement(root, 'time')
    time_element.set('begin', '0')
    time_element.set('end', '1000')
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)
    logging.info('Sumocfg generated.')
    return "Sumocfg generated successfully."
GENERATE_SUMOCFG = '''参数file是sumocfg文件地址,作用是在sumocfg文件中生成sumocfg
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入
3.如果你没有传入参数，那么默认使用test/try.sumocfg文件'''
def clear_file(ins):
    inputs = ins[1:-1]
    inputs = inputs.split(", ")
    file = inputs[0]
    if os.path.exists(file):
        os.remove(file)
        return "File cleared successfully."
    else:
        return "File not found."
CLEAR_FILE = '''参数file是文件地址,作用是删除你指定的文件
注意！！
1.你需要用 ()将参数包裹起来
2.并且参数不需要用""包裹，直接传入'''
def ReadFile(file):
    with open(file, 'r') as f:
        return f.read()