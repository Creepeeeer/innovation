import requests
import math
import subprocess
import tempfile
import os
import sys
import re
import time
import xml.etree.ElementTree as ET

class SUMORoadNetworkGenerator:
    # ... 保持原有所有方法不变，仅替换 generate_random_trips 和 update_sumocfg_route_file ...
    
    # ================= 修正后的随机车流生成函数 =================
    def generate_random_trips(self, net_file, output_rou_file, num_vehicles=200, period=2,
                              begin=0, end=None, min_distance=2, max_distance=8):
        """
        使用 SUMO 的 randomTrips.py 生成随机车流（生成<trip>元素）。
        返回 True 表示成功生成有效车辆文件；False 表示失败。
        """
        sumo_home = os.environ.get("SUMO_HOME")
        if not sumo_home:
            print("错误：未设置 SUMO_HOME 环境变量")
            return False

        random_trips_script = os.path.join(sumo_home, "tools", "randomTrips.py")
        if not os.path.exists(random_trips_script):
            print(f"错误：未找到 randomTrips.py，路径: {random_trips_script}")
            return False

        # 如果未指定结束时间，则根据车辆数和间隔计算
        if end is None:
            end = num_vehicles * period
            print(f"自动设置结束时间: {end} 秒")
        else:
            estimated = int(end / period)
            print(f"根据 end={end}, period={period}，预计生成车辆数: {estimated}")

        # 使用绝对路径确保正确
        net_abs = os.path.abspath(net_file)
        out_abs = os.path.abspath(output_rou_file)

        cmd = [
            sys.executable,  # 使用当前 Python 解释器，避免路径问题
            random_trips_script,
            "-n", net_abs,
            "-o", out_abs,
            "-e", str(end),
            "-p", str(period),
            "--begin", str(begin),
            "--min-distance", str(min_distance),
            "--max-distance", str(max_distance),
            "--vehicle-class", "passenger",
            "--prefix", "veh",
            "--random"
        ]

        print(f"正在生成随机车流: {' '.join(cmd)}")
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        except subprocess.TimeoutExpired:
            print("生成随机车流超时")
            return False

        if result.returncode != 0:
            print("生成随机车流失败，返回码:", result.returncode)
            print("stderr:", result.stderr)
            return False

        # 检查输出文件是否存在
        if not os.path.exists(out_abs):
            print(f"错误：输出文件 {out_abs} 未生成")
            return False

        # 检查文件内容是否包含有效的 trip 或 vehicle
        try:
            with open(out_abs, 'r', encoding='utf-8') as f:
                content = f.read()
            if '<trip' not in content and '<vehicle' not in content:
                print(f"警告：生成的车辆文件 {out_abs} 不包含任何 trip 或 vehicle 元素")
                return False
        except Exception as e:
            print(f"无法读取生成的车辆文件: {e}")
            return False

        print(f"随机车流文件成功生成: {out_abs}")
        return True

    def update_sumocfg_route_file(self, config_file, new_rou_file):
        """更新 .sumocfg 文件中的 <route-files> 值。"""
        config_abs = os.path.abspath(config_file)
        if not os.path.exists(config_abs):
            print(f"配置文件 {config_abs} 不存在，跳过更新")
            return False

        tree = ET.parse(config_abs)
        root = tree.getroot()
        input_elem = root.find("input")
        if input_elem is None:
            input_elem = ET.SubElement(root, "input")

        route_files_elem = input_elem.find("route-files")
        if route_files_elem is None:
            route_files_elem = ET.SubElement(input_elem, "route-files")

        route_files_elem.set("value", os.path.basename(new_rou_file))
        tree.write(config_abs, encoding="utf-8", xml_declaration=True)
        print(f"已更新配置文件 {config_abs} 中的 route-files 为 {os.path.basename(new_rou_file)}")
        return True
# ========================================================


# ... 保留其他所有方法不变 ...
_generator = SUMORoadNetworkGenerator()

def Osm1():
    """封装整个OSM功能的函数，包含随机车流生成和仿真启动"""
    print("SUMO路网生成器 - 北京交通大学南门")
    print("=" * 50)

    if "generate_sumo_network" not in globals():
        raise RuntimeError("osm.py 缺少 generate_sumo_network() 的实现，当前无法生成 SUMO 路网。")

    # 1. 生成路网（包含简单车辆文件）
    result = generate_sumo_network(
        lat=39.9525,
        lon=116.3412,
        area_size=3000
    )

    if not result:
        print("路网生成失败")
        return None

    print("路网生成完成。")

    # 2. 基于生成的路网生成随机车流
    net_file = result['net_file']
    config_file = result['config_file']
    # 新车辆文件命名为 random_trips.rou.xml
    new_rou_file = os.path.join(os.path.dirname(net_file), "random_trips.rou.xml")

    success = _generator.generate_random_trips(
        net_file=net_file,
        output_rou_file=new_rou_file,
        num_vehicles=200,   # 期望车辆数（实际由 end/period 决定）
        period=2,           # 发车间隔 2 秒
        begin=0,
        end=400,            # 结束时间 400 秒，实际车辆数 = 400/2 = 200
        min_distance=2,
        max_distance=8
    )

    if success:
        # 更新配置文件使用新的车辆文件
        _generator.update_sumocfg_route_file(config_file, new_rou_file)
        print("已启用随机车流文件")
    else:
        print("随机车流生成失败，将使用原有简单车辆文件继续仿真")

    # 3. 启动 SUMO-GUI
    try:
        print("正在启动 SUMO-GUI...")
        config_abs = os.path.abspath(config_file)
        creationflags = 0
        if os.name == "nt":
            creationflags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        subprocess.Popen(["sumo-gui", "-c", config_abs], creationflags=creationflags)
        print("SUMO-GUI 已在后台启动。")
    except Exception as e:
        print(f"启动 SUMO-GUI 失败: {e}")
        print(f"请手动运行: sumo-gui -c {config_abs}")

    return result

if __name__ == "__main__":
    Osm1()
