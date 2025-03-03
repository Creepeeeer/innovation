

import os
import traci
import xml.etree.ElementTree as ET
import logging
import sumolib
def ReadJson_1(ins):
    with open('Config/Exa_1.json','r') as f:
        json_example = f.read()
        print(json_example)
    return json_example

def WriteJson_1(ins):
    with open('Config/Exa_1_test.json','w') as f:
        f.write(ins)
    return ins


def add_net_file(config_file_path, net_file_value):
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


def generate_node(id, x=0, y=0, type='priority',file='test/try.nod.xml'):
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

GENERATE_NODE='''参数id是节点名称，x和y是坐标，type是节点类型，file是节点文件地址,作用是在节点文件中生成节点'''

def generate_edge(id, from_node, to_node, file='test/try.edg.xml'):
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

    #写入修改后的XML到新文件中（或者覆盖原文件）
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info('Edge generated.')
    return "Edge generated successfully."

GENERATE_EDGE='''参数id是边名称，from_node是起点，to_node是终点，file是边文件地址,作用是在边文件中生成边'''


def generate_connection(from_edge, to_edge,file='test/try.con.xml'):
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

GENERATE_CONNECTION='''参数from_edge是起点边，to_edge是终点边，file是连接文件地址,作用是在连接文件中生成连接'''

def generate_net(output_file='test/try.net.xml',node_files='none',edge_files='none',connection_files='none',type_files='none'):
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
    os.system(command)
    logging.info('Net generated.')
    add_net_file('test/try.sumocfg',output_file)
    return "Net generated successfully."
GENERATE_NET='''参数output_file是生成的net文件地址，node_files是节点文件地址，edge_files是边文件地址，connection_files是连接文件地址，type_files是类型文件地址,作用是生成net文件，并在sumocfg文件中添加net文件'''


def add_route_file(config_file_path, route_file_value):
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

ADD_ROUTE_FILES='''参数config_file_path是sumocfg文件地址，route_file_value是route文件名称,作用是在sumocfg文件中添加route文件'''

def generate_route(id,edges,color='1,1,0',repeat='0',file='test/try.rou.xml'):
    #确保文件存在,不存在则创建,并写入<routes>标签
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<routes>\n</routes>')
            add_route_file('test/try.sumocfg',file)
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
    route_element.set('color', color)
    route_element.set('edges', edges)
    route_element.set('repeat', repeat)

    #写入修改后的XML到新文件中（或者覆盖原文件）
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info('Route generated.')
    return "Route generated successfully."

GENERATE_ROUTE='''参数id是路由名称，edges是边名称，color是颜色，repeat是重复次数，file是路由文件地址,作用是在路由文件中生成路由'''


def generate_vehicle(id,route,depart='0',color='1,1,0',file='test/try.rou.xml'):
    #确保文件存在,不存在则创建,并写入<routes>标签
    if not os.path.exists(file):
        with open(file, 'w') as f:
            f.write('<routes>\n</routes>')
            add_route_file('test/try.sumocfg',file)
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

    #写入修改后的XML到新文件中（或者覆盖原文件）
    output_file_path = file
    with open(output_file_path, 'wb') as f:
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info('Vehicle generated.')
    return "Vehicle generated successfully."

GENERATE_VEHICLE='''参数id是车辆名称，route是路由名称，depart是出发时间，color是颜色，file是路由文件地址,作用是在路由文件中生成车辆'''



if __name__ == '__main__':
    generate_node('node1', '0', '0')
    generate_node('node2', '100', '0')
    generate_node('node3', '0', '100')
    generate_edge('edge1', 'node2', 'node1')
    generate_edge('edge2', 'node1', 'node3')
    generate_connection('edge1', 'edge2')
    generate_net('test/try.net.xml', 'test/try.nod.xml', 'test/try.edg.xml', 'test/try.con.xml')
    generate_route('route1', 'edge1 edge2')
    generate_vehicle('vehicle1', 'route1')
    print("done")