import logging
import optparse  # optparse的描述是:一个强大的,扩展性强的,易用的命令行参数解析工具。
import os
import sys

import re
import xml.etree.ElementTree as ET

if 'SUMO_HOME' in os.environ:
    tools = os.path.join(os.environ['SUMO_HOME'], 'tools')
    sys.path.append(tools)
    # print('SUMO_HOME is In Environment!')
else:
    sys.exit("please declare environment variable 'SUMO_HOME'")

import sumolib


def add_additional_files(config_file_path, additional_files_value):
    # 解析 .sumocfg 文件
    tree = ET.parse(config_file_path)
    root = tree.getroot()

    # 确保 <input> 标签存在
    input_element = root.find('input')
    if input_element is None:
        input_element = ET.SubElement(root, 'input')

    # 查找或创建 <additional-files> 标签
    additional_files_element = input_element.find('additional-files')
    if additional_files_element is None:
        additional_files_element = ET.SubElement(input_element, 'additional-files')

    # 设置 <additional-files> 标签的值
    additional_files_element.set('value', additional_files_value)

    # 写入修改后的 XML 到新文件中（或者覆盖原文件）
    output_file_path = config_file_path
    with open(output_file_path, 'wb') as f:  # 使用 'wb' 模式打开文件
        tree.write(f, encoding='utf-8', xml_declaration=True)

#  e1_lane = '-E0_1', e2_lane = '-E0_2', e3_enlane = '-E0_0', e3_exlane = '-E3_0'

def generate_detector(user, e1_lane = '-E0_1', e2_lane = '-E0_2', e3_enlane = '-E0_0', e3_exlane = '-E3_0'):
    # basepath 需要修改
    base_path = "D:\Study\college_com\中期展示成果\store_dector"
    # .add.xml的路径
    e1_path = os.path.join(base_path, "E1.add.xml")
    e2_path = os.path.join(base_path, "E2.add.xml")
    e3_path = os.path.join(base_path, "E3.add.xml")
    #output的路径
    e1_output_path = os.path.join(base_path, "E1.output.xml")
    e2_output_path = os.path.join(base_path, "E2.output.xml")
    e3_output_path = os.path.join(base_path, "E3.output.xml")

    # E1探测器
    logging.info("Generating E1 detector...")
    detectors_xml = sumolib.xml.create_document("additional")
    detector_xml = detectors_xml.addChild("inductionLoop")
    detector_xml.setAttribute("id", "myLoop1")
    detector_xml.setAttribute("lane", e1_lane)
    detector_xml.setAttribute("pos", "50")
    detector_xml.setAttribute("file", "E1.output.xml")
    detector_xml.setAttribute("friendlyPos", "true")

    with open(e1_path, 'w') as detector_file:
        detector_file.write(detectors_xml.toXML())
    with open(e1_output_path, 'w') as file:
        pass  # 不执行任何写入操作
    logging.info("E1 detector generated.")

    # E2探测器
    logging.info("Generating E2 detector...")
    detectors_xml = sumolib.xml.create_document("additional")
    detector_xml = detectors_xml.addChild("laneAreaDetector")
    detector_xml.setAttribute("id", "myLanearea1")
    detector_xml.setAttribute("lane", e2_lane)
    detector_xml.setAttribute("file", "E2.output.xml")

    with open(e2_path, 'w') as detector_file:
        detector_file.write(detectors_xml.toXML())
    with open(e2_output_path, 'w') as file:
        pass  # 不执行任何写入操作
    logging.info("E2 detector generated.")

    # E3探测器
    logging.info("Generating E3 detector...")
    detectors_xml = sumolib.xml.create_document("additional")
    detector_xml = detectors_xml.addChild("entryExitDetector")
    detector_xml.setAttribute("id", "myEntryexit1")
    detector_xml.setAttribute("file", "E3.output.xml")
    detector_xml.setAttribute("timeThreshold", "1")
    detector_xml.setAttribute("speedThreshold", "3.6")

    det_entry_xml = detector_xml.addChild("detEntry")
    det_entry_xml.setAttribute("lane", e3_enlane)
    det_entry_xml.setAttribute("pos", "50")
    det_entry_xml.setAttribute("friendlyPos", "true")

    det_exit_xml = detector_xml.addChild("detExit")
    det_exit_xml.setAttribute("lane", e3_exlane)
    det_exit_xml.setAttribute("pos", "50")
    det_exit_xml.setAttribute("friendlyPos", "true")

    with open(e3_path, 'w') as detector_file:
        detector_file.write(detectors_xml.toXML())
    with open(e3_output_path, 'w') as file:
        pass  # 不执行任何写入操作
    logging.info("E3 detector generated.")

    # 把三个探测器.add.xml文件添加到.sumocfg文件中
    # 此处修改 .sumocfg 文件路径
    config_file_path = r'D:/Study/college_com/中期展示成果/store_dector/helloWorld.sumocfg'

    # 要添加的 additional-files,input_additional.add.xml 是我添加公交车和卡车的, 去掉就行
    additional_files_value = "E1.add.xml,E2.add.xml,E3.add.xml"
    add_additional_files(config_file_path, additional_files_value)
    return "Detectors generated successfully."

if __name__ == "__main__":
    logging.basicConfig(level="INFO")
    generate_detector("111");






def generate_detector_e1(user, e1_lane = '-E0_1'):
    # basepath 需要修改
    base_path = "D:\Study\college_com\中期展示成果\store_dector"
    # .add.xml的路径
    e1_path = os.path.join(base_path, "E1.add.xml")
    #output的路径
    e1_output_path = os.path.join(base_path, "E1.output.xml")
    # E1探测器
    logging.info("Generating E1 detector...")
    detectors_xml = sumolib.xml.create_document("additional")
    detector_xml = detectors_xml.addChild("inductionLoop")
    detector_xml.setAttribute("id", "myLoop1")
    detector_xml.setAttribute("lane", e1_lane)
    detector_xml.setAttribute("pos", "50")
    detector_xml.setAttribute("file", "E1.output.xml")
    detector_xml.setAttribute("friendlyPos", "true")

    with open(e1_path, 'w') as detector_file:
        detector_file.write(detectors_xml.toXML())
    with open(e1_output_path, 'w') as file:
        pass  # 不执行任何写入操作
    logging.info("E1 detector generated.")

    config_file_path = r'D:/Study/college_com/中期展示成果/store_dector/helloWorld.sumocfg'

    # 要添加的 additional-files,input_additional.add.xml 是我添加公交车和卡车的, 去掉就行
    additional_files_value = "E1.add.xml"
    add_additional_files(config_file_path, additional_files_value)
    return "E1 detector generated successfully."



def generate_detector_e2(user, e2_lane = '-E0_2'):
    # basepath 需要修改
    base_path = "D:\Study\college_com\中期展示成果\store_dector"
    # .add.xml的路径
    e2_path = os.path.join(base_path, "E2.add.xml")
    #output的路径
    e2_output_path = os.path.join(base_path, "E2.output.xml")
    # E2探测器
    logging.info("Generating E2 detector...")
    detectors_xml = sumolib.xml.create_document("additional")
    detector_xml = detectors_xml.addChild("laneAreaDetector")
    detector_xml.setAttribute("id", "myLanearea1")
    detector_xml.setAttribute("lane", e2_lane)
    detector_xml.setAttribute("file", "E2.output.xml")

    with open(e2_path, 'w') as detector_file:
        detector_file.write(detectors_xml.toXML())
    with open(e2_output_path, 'w') as file:
        pass  # 不执行任何写入操作
    logging.info("E2 detector generated.")

    config_file_path = r'D:/Study/college_com/中期展示成果/store_dector/helloWorld.sumocfg'

    # 要添加的 additional-files,input_additional.add.xml 是我添加公交车和卡车的, 去掉就行
    additional_files_value = "E2.add.xml"
    add_additional_files(config_file_path, additional_files_value)
    return "E2 detector generated successfully."


def generate_detector_e3(user,  e3_enlane1 = '-E0_0', e3_enlane2 = '-E0_1', e3_exlane1 = '-E3_0', e3_exlane2 = '-E3_1'):
    # basepath 需要修改
    base_path = "D:\Study\college_com\中期展示成果\store_dector"
    # .add.xml的路径
    e3_path = os.path.join(base_path, "E3.add.xml")
    #output的路径
    e3_output_path = os.path.join(base_path, "E3.output.xml")
    logging.info("Generating E3 detector...")
    detectors_xml = sumolib.xml.create_document("additional")
    detector_xml = detectors_xml.addChild("entryExitDetector")
    detector_xml.setAttribute("id", "myEntryexit1")
    detector_xml.setAttribute("file", "E3.output.xml")
    detector_xml.setAttribute("timeThreshold", "1")
    detector_xml.setAttribute("speedThreshold", "3.6")

    det_entry_xml = detector_xml.addChild("detEntry")
    det_entry_xml.setAttribute("lane", e3_enlane1)
    det_entry_xml.setAttribute("pos", "50")
    det_entry_xml.setAttribute("friendlyPos", "true")

    det_exit_xml = detector_xml.addChild("detExit")
    det_exit_xml.setAttribute("lane", e3_exlane1)
    det_exit_xml.setAttribute("pos", "50")
    det_exit_xml.setAttribute("friendlyPos", "true")

    det_entry_xml = detector_xml.addChild("detEntry")
    det_entry_xml.setAttribute("lane", e3_enlane2)
    det_entry_xml.setAttribute("pos", "50")
    det_entry_xml.setAttribute("friendlyPos", "true")

    det_exit_xml = detector_xml.addChild("detExit")
    det_exit_xml.setAttribute("lane", e3_exlane2)
    det_exit_xml.setAttribute("pos", "50")
    det_exit_xml.setAttribute("friendlyPos", "true")

    with open(e3_path, 'w') as detector_file:
        detector_file.write(detectors_xml.toXML())
    with open(e3_output_path, 'w') as file:
        pass  # 不执行任何写入操作

    config_file_path = r'D:/Study/college_com/中期展示成果/store_dector/helloWorld.sumocfg'

    # 要添加的 additional-files,input_additional.add.xml 是我添加公交车和卡车的, 去掉就行
    additional_files_value = "E3.add.xml"
    add_additional_files(config_file_path, additional_files_value)
    return "E3 detector generated successfully."