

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

#ADD_NET_FILES 参数config_file_path是sumocfg文件地址，net_file_value是net文件名称
#作用是在sumocfg文件中添加net文件


def generate_node(id, x=0, y=0, type='priority',file='try.net.xml'):
    # basepath 需要修改
    base_path = "D:/python_code/LangChainAgain/test"
    # .net.xml的路径
    net_path = os.path.join(base_path, file)
    #确保文件存在,不存在则创建,并写入net标签
    if not os.path.exists(net_path):
        with open(net_path, 'w') as f:
            f.write('<net>\n</net>')
            pass

    logging.info("Generating node...")

    tree = ET.parse(net_path)
    root = tree.getroot()


    # 确保 <nodes>标签存在
    nodes_element = root.find('nodes')
    if nodes_element is None:
        nodes_element = ET.SubElement(root, 'nodes')

    # 生成node
    node_element = ET.SubElement(nodes_element, 'node')
    node_element.set('id', id)
    node_element.set('x', x)
    node_element.set('y', y)
    node_element.set('type', type)

    # 写入修改后的 XML 到新文件中（或者覆盖原文件）
    output_file_path = net_path
    with open(output_file_path, 'wb') as f:  # 使用 'wb' 模式打开文件
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info("node generated.")

    config_file_path = r'D:/python_code/LangChainAgain/test/try.sumocfg'
    net_file_value = 'try.net.xml'
    add_net_file(config_file_path, net_file_value)
    return "node generated successfully."
#GENERATE_NODE函数参数id是节点的id，x是节点的x坐标，y是节点的y坐标，type是节点的类型，file是net文件名称
#作用是在net文件中生成一个节点

def generate_edge(id, from_node, to_node, file='try.net.xml'):
    # basepath 需要修改
    base_path = "D:/python_code/LangChainAgain/test"
    # .net.xml的路径
    net_path = os.path.join(base_path, file)
    #确保文件存在,不存在则创建,并写入net标签
    if not os.path.exists(net_path):
        with open(net_path, 'w') as f:
            f.write('<net>\n</net>')
            pass

    logging.info("Generating edge...")

    tree = ET.parse(net_path)
    root = tree.getroot()

    # 确保 <edges>标签存在
    edges_element = root.find('edges')
    if edges_element is None:
        edges_element = ET.SubElement(root, 'edges')

    # 生成edge
    edge_element = ET.SubElement(edges_element, 'edge')
    edge_element.set('id', id)
    edge_element.set('from', from_node)
    edge_element.set('to', to_node)

    # 写入修改后的 XML 到新文件中（或者覆盖原文件）
    output_file_path = net_path
    with open(output_file_path, 'wb') as f:  # 使用 'wb' 模式打开文件
        tree.write(f, encoding='utf-8', xml_declaration=True)

    logging.info("edge generated.")

    config_file_path = r'D:/python_code/LangChainAgain/test/try.sumocfg'
    net_file_value = 'try.net.xml'
    add_net_file(config_file_path, net_file_value)
    return "edge generated successfully."
#GENERATE_EDGE函数参数id是边的id，from_node是边的起始节点，to_node是边的终止节点，file是net文件名称
#作用是在net文件链接两个点生成一条边

if __name__ == '__main__':
    generate_node('node1', '0', '0')
    generate_node('node2', '100', '0')
    generate_edge('edge1', 'node1', 'node2')
    print("done")