import requests
import math
import subprocess
import tempfile
import os
import sys
import re
import time
import shutil
import xml.etree.ElementTree as ET


LIVE_SUMMARY_FILE = "live_summary.xml"
LIVE_QUEUE_FILE = "live_queue.xml"

class SUMORoadNetworkGenerator:
    # ... 保持原有所有方法不变，仅替换 generate_random_trips 和 update_sumocfg_route_file ...
    
    # ================= 修正后的随机车流生成函数 =================
    def generate_random_trips(self, net_file, output_rou_file, num_vehicles=200, period=2,
                              begin=0, end=None, min_distance=300, max_distance=None):
        """
        使用 SUMO 的 randomTrips.py + duarouter 生成可直接运行的车辆路线文件。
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

        net_abs = os.path.abspath(net_file)
        out_abs = os.path.abspath(output_rou_file)

        try:
            work_dir = os.path.dirname(out_abs)
            tmp_net = os.path.join(work_dir, "_network_ascii.net.xml")
            tmp_trip = os.path.join(work_dir, "_random_trips.tmp.xml")
            tmp_route = os.path.join(work_dir, "_random_routes.tmp.rou.xml")
            shutil.copy2(net_abs, tmp_net)

            cmd = [
                sys.executable,
                random_trips_script,
                "-n", os.path.basename(tmp_net),
                "-o", os.path.basename(tmp_trip),
                "-r", os.path.basename(tmp_route),
                "-e", str(end),
                "-p", str(period),
                "--begin", str(begin),
                "--min-distance", str(min_distance),
                "--vehicle-class", "passenger",
                "--prefix", "veh",
                "--allow-fringe",
                "--fringe-factor", "max",
                "--lanes",
                "--validate",
                "--remove-loops",
                "--random-depart",
                "--random-routing-factor", "2",
                "--random",
            ]
            if max_distance is not None and max_distance > 0:
                cmd.extend(["--max-distance", str(max_distance)])

            print(f"正在生成随机车流: {' '.join(cmd)}")
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=120,
                    cwd=work_dir,
                )
            except subprocess.TimeoutExpired:
                print("生成随机车流超时")
                return False

            if result.returncode != 0:
                print("生成随机车流失败，返回码:", result.returncode)
                print("stderr:", result.stderr)
                if result.stdout:
                    print("stdout:", result.stdout)
                return False

            if not os.path.exists(tmp_route):
                print(f"错误：临时 route 文件 {tmp_route} 未生成")
                return False

            with open(tmp_route, 'r', encoding='utf-8', errors='replace') as f:
                content = f.read()
            vehicle_count = content.count("<vehicle ")
            flow_count = content.count("<flow ")
            route_count = content.count("<route ")
            if vehicle_count == 0 and flow_count == 0:
                print("警告：生成的 route 文件不包含任何 vehicle 或 flow 元素")
                if os.path.exists(tmp_trip):
                    with open(tmp_trip, 'r', encoding='utf-8', errors='replace') as f:
                        trip_content = f.read()
                    print(f"trip 文件中包含 {trip_content.count('<trip ')} 条 trip，但尚未成功路由为车辆。")
                return False

            shutil.copy2(tmp_route, out_abs)
            print(f"随机车流文件成功生成: {out_abs}")
            print(f"已生成 {vehicle_count} 辆车、{flow_count} 个 flow、{route_count} 条 route")
        except Exception as e:
            print(f"生成随机车流时发生异常: {e}")
            return False
        finally:
            for temp_path in (locals().get("tmp_net"), locals().get("tmp_trip"), locals().get("tmp_route")):
                if temp_path and os.path.exists(temp_path):
                    try:
                        os.remove(temp_path)
                    except OSError:
                        pass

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


def generate_sumo_network(lat=None, lon=None, area_size=None):
    """Return an existing local SUMO scenario packaged with the project."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.path.join(base_dir, "sumo_simulation"),
        os.path.join(base_dir, "sumo_simulation_test"),
    ]

    for scenario_dir in candidates:
        config_file = os.path.join(scenario_dir, "simulation.sumocfg")
        if not os.path.exists(config_file):
            continue

        tree = ET.parse(config_file)
        root = tree.getroot()
        input_elem = root.find("input")
        if input_elem is None:
            continue

        net_file_elem = input_elem.find("net-file")
        route_file_elem = input_elem.find("route-files")
        if net_file_elem is None or route_file_elem is None:
            continue

        net_file = os.path.join(scenario_dir, net_file_elem.get("value", ""))
        route_file = os.path.join(scenario_dir, route_file_elem.get("value", ""))
        if not os.path.exists(net_file):
            continue

        return {
            "scenario_dir": scenario_dir,
            "config_file": config_file,
            "net_file": net_file,
            "route_file": route_file,
            "source": "local_packaged_scenario",
            "lat": lat,
            "lon": lon,
            "area_size": area_size,
        }

    raise FileNotFoundError("未找到可用的本地 SUMO 场景文件。")


def _resolve_sumo_gui_executable():
    sumo_home = os.environ.get("SUMO_HOME")
    absolute_candidates = []
    if sumo_home:
        absolute_candidates.extend([
            os.path.join(sumo_home, "bin", "sumo-gui.exe"),
            os.path.join(sumo_home, "bin", "sumo-gui"),
        ])

    for candidate in absolute_candidates:
        if os.path.exists(candidate):
            return candidate

    for command_name in ("sumo-gui.exe", "sumo-gui"):
        resolved = shutil.which(command_name)
        if resolved:
            return resolved

    raise FileNotFoundError("未找到 sumo-gui 可执行文件，请检查 SUMO_HOME 配置。")

def Osm1():
    """封装整个OSM功能的函数，包含随机车流生成和仿真启动"""
    print("SUMO路网生成器 - 北京交通大学南门")
    print("=" * 50)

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
        num_vehicles=1200,  # 期望车辆数（实际由 end/period 决定）
        period=0.5,         # 发车间隔 0.5 秒
        begin=0,
        end=600,            # 结束时间 600 秒，实际车辆数 = 600/0.5 = 1200
        min_distance=150,
        max_distance=None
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
        scenario_dir = os.path.dirname(config_abs)
        live_summary = os.path.join(scenario_dir, LIVE_SUMMARY_FILE)
        live_queue = os.path.join(scenario_dir, LIVE_QUEUE_FILE)
        for live_file in (live_summary, live_queue):
            if os.path.exists(live_file):
                try:
                    os.remove(live_file)
                except OSError:
                    pass
        sumo_gui_executable = _resolve_sumo_gui_executable()
        creationflags = 0
        if os.name == "nt":
            creationflags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        subprocess.Popen(
            [
                sumo_gui_executable,
                "-c",
                config_abs,
                "--start",
                "--delay",
                "50",
                "--summary-output",
                live_summary,
                "--summary-output.period",
                "5",
                "--queue-output",
                live_queue,
                "--queue-output.period",
                "5",
            ],
            cwd=scenario_dir,
            creationflags=creationflags,
        )
        print("SUMO-GUI 已在后台启动，并设置为自动运行。")
        print(f"实时摘要输出: {live_summary}")
        print(f"实时排队输出: {live_queue}")
    except Exception as e:
        print(f"启动 SUMO-GUI 失败: {e}")
        print(f"请手动运行: sumo-gui -c {config_abs}")

    return result

if __name__ == "__main__":
    Osm1()
