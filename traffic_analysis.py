import os
import xml.etree.ElementTree as ET
from collections import Counter

import pandas as pd


ROAD_TYPE_LABELS = {
    "highway.residential": "居住道路",
    "highway.secondary": "次干道",
    "highway.secondary_link": "次干道连接",
    "highway.service": "服务道路",
    "highway.tertiary": "支路",
    "highway.tertiary_link": "支路连接",
    "highway.trunk": "主干道",
    "highway.trunk_link": "主干道连接",
    "highway.unclassified": "普通道路",
    "unknown": "未分类",
}

LIVE_SUMMARY_FILE = "live_summary.xml"
LIVE_QUEUE_FILE = "live_queue.xml"


def _safe_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _safe_int(value, default=0):
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _safe_parse_xml(file_path):
    if not file_path or not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
        return None
    try:
        return ET.parse(file_path).getroot()
    except (ET.ParseError, OSError):
        return None


def _road_type_label(value):
    if not value:
        return ROAD_TYPE_LABELS["unknown"]
    return ROAD_TYPE_LABELS.get(value, value.replace("highway.", "").replace("_", " "))


def _short_label(value, limit=12):
    value = str(value or "-")
    return value if len(value) <= limit else f"{value[:limit]}..."


def _edge_display_label(edge_id, road_name=None, from_node=None, to_node=None):
    if road_name:
        return road_name
    if from_node and to_node:
        return f"{from_node}->{to_node}"
    return edge_id


def _normalize_lane_edge_id(lane_id):
    lane_id = str(lane_id or "")
    if "_" not in lane_id:
        return lane_id
    return lane_id.rsplit("_", 1)[0]


def _resolve_config_path(base_dir):
    candidates = [
        os.path.join(base_dir, "sumo_simulation", "simulation.sumocfg"),
        os.path.join(base_dir, "sumo_simulation_test", "simulation.sumocfg"),
        os.path.join(base_dir, "output", "try.sumocfg"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None


def _read_config(config_path):
    tree = ET.parse(config_path)
    root = tree.getroot()
    input_elem = root.find("input")
    if input_elem is None:
        raise ValueError("SUMO 配置文件缺少 <input> 节点。")

    net_elem = input_elem.find("net-file")
    route_elem = input_elem.find("route-files")
    if net_elem is None or route_elem is None:
        raise ValueError("SUMO 配置文件缺少 net-file 或 route-files。")

    scenario_dir = os.path.dirname(config_path)
    net_file = os.path.join(scenario_dir, net_elem.get("value", ""))
    route_file = os.path.join(scenario_dir, route_elem.get("value", ""))
    return {
        "scenario_dir": scenario_dir,
        "config_file": config_path,
        "net_file": net_file,
        "route_file": route_file,
        "summary_file": os.path.join(scenario_dir, LIVE_SUMMARY_FILE),
        "queue_file": os.path.join(scenario_dir, LIVE_QUEUE_FILE),
    }


def _analyze_network(net_file):
    if not os.path.exists(net_file):
        raise FileNotFoundError(f"未找到路网文件：{net_file}")

    root = ET.parse(net_file).getroot()
    edges = []
    for edge in root.findall("edge"):
        edge_id = edge.get("id", "")
        if edge.get("function") == "internal" or edge_id.startswith(":"):
            continue

        lanes = edge.findall("lane")
        lane_count = _safe_int(edge.get("numLanes"), len(lanes) or 1)
        speed = _safe_float(edge.get("speed"))
        if speed == 0 and lanes:
            speed = _safe_float(lanes[0].get("speed"))

        lengths = [_safe_float(lane.get("length")) for lane in lanes if lane.get("length") is not None]
        length = sum(lengths) / len(lengths) if lengths else _safe_float(edge.get("length"))

        road_name = edge.get("name", "").strip()
        edges.append(
            {
                "edge_id": edge_id,
                "from": edge.get("from"),
                "to": edge.get("to"),
                "lanes": lane_count,
                "speed_kmh": round(speed * 3.6, 2),
                "length_m": round(length, 2),
                "road_type": edge.get("type", "unknown"),
                "road_name": road_name,
                "display_name": _edge_display_label(edge_id, road_name, edge.get("from"), edge.get("to")),
            }
        )

    junction_count = sum(1 for junction in root.findall("junction") if junction.get("type") != "internal")
    connection_count = len(root.findall("connection"))
    network_df = pd.DataFrame(edges)
    if network_df.empty:
        return {
            "metrics": {
                "edge_count": 0,
                "junction_count": junction_count,
                "connection_count": connection_count,
                "total_lanes": 0,
                "avg_speed_kmh": 0.0,
                "total_road_length_km": 0.0,
                "avg_edge_length_m": 0.0,
            },
            "lane_distribution": pd.DataFrame(columns=["车道数", "道路数量", "车道标签"]),
            "speed_by_type": pd.DataFrame(columns=["道路类型", "平均限速(km/h)", "道路类型标签"]),
            "longest_edges": pd.DataFrame(columns=["道路ID", "长度(m)"]),
            "edge_lookup": {},
        }

    lane_distribution = (
        network_df.groupby("lanes")
        .size()
        .reset_index(name="道路数量")
        .rename(columns={"lanes": "车道数"})
        .sort_values("车道数")
    )
    lane_distribution["车道标签"] = lane_distribution["车道数"].astype(str) + "车道"

    speed_by_type = (
        network_df.groupby("road_type", as_index=False)["speed_kmh"]
        .mean()
        .rename(columns={"road_type": "道路类型", "speed_kmh": "平均限速(km/h)"})
        .sort_values("平均限速(km/h)", ascending=False)
        .head(8)
    )
    speed_by_type["道路类型标签"] = speed_by_type["道路类型"].map(_road_type_label)
    speed_by_type["平均限速(km/h)"] = speed_by_type["平均限速(km/h)"].round(0).astype(int)

    longest_edges = (
        network_df[["display_name", "length_m"]]
        .rename(columns={"display_name": "道路ID", "length_m": "长度(m)"})
        .sort_values("长度(m)", ascending=False)
        .head(10)
    )
    longest_edges["长度(m)"] = longest_edges["长度(m)"].round(0).astype(int)

    return {
        "metrics": {
            "edge_count": int(len(network_df)),
            "junction_count": int(junction_count),
            "connection_count": int(connection_count),
            "total_lanes": int(network_df["lanes"].sum()),
            "avg_speed_kmh": round(float(network_df["speed_kmh"].mean()), 1),
            "total_road_length_km": round(float(network_df["length_m"].sum()) / 1000, 2),
            "avg_edge_length_m": round(float(network_df["length_m"].mean()), 1),
        },
        "lane_distribution": lane_distribution,
        "speed_by_type": speed_by_type,
        "longest_edges": longest_edges,
        "edge_lookup": dict(zip(network_df["edge_id"], network_df["display_name"])),
    }


def _route_map(route_root):
    route_lookup = {}
    for route in route_root.findall("route"):
        route_id = route.get("id")
        edges = (route.get("edges") or "").split()
        if route_id:
            route_lookup[route_id] = edges
    return route_lookup


def _estimate_flow_vehicles(flow):
    begin = _safe_float(flow.get("begin"))
    end = _safe_float(flow.get("end"))
    number = flow.get("number")
    vehs_per_hour = _safe_float(flow.get("vehsPerHour"))
    probability = _safe_float(flow.get("probability"))
    period = _safe_float(flow.get("period"))
    duration = max(end - begin, 0)

    if number is not None:
        return max(_safe_int(number), 1)
    if vehs_per_hour > 0 and duration > 0:
        return max(int(round(vehs_per_hour * duration / 3600)), 1)
    if period > 0 and duration > 0:
        return max(int(round(duration / period)), 1)
    if probability > 0 and duration > 0:
        return max(int(round(probability * duration)), 1)
    return 1


def _analyze_routes(route_file):
    if not os.path.exists(route_file):
        raise FileNotFoundError(f"未找到路线文件：{route_file}")

    root = ET.parse(route_file).getroot()
    route_lookup = _route_map(root)
    departures = []
    source_edges = Counter()
    target_edges = Counter()
    route_lengths = []
    vehicle_count = 0
    trip_count = 0
    flow_count = 0
    estimated_flow_vehicles = 0

    for trip in root.findall("trip"):
        trip_count += 1
        depart = _safe_float(trip.get("depart"))
        departures.append(depart)
        if trip.get("from"):
            source_edges[trip.get("from")] += 1
        if trip.get("to"):
            target_edges[trip.get("to")] += 1

    for vehicle in root.findall("vehicle"):
        vehicle_count += 1
        depart = _safe_float(vehicle.get("depart"))
        departures.append(depart)

        route_ref = vehicle.get("route")
        vehicle_edges = []
        if route_ref and route_ref in route_lookup:
            vehicle_edges = route_lookup[route_ref]
        else:
            route_child = vehicle.find("route")
            if route_child is not None:
                vehicle_edges = (route_child.get("edges") or "").split()

        if vehicle_edges:
            source_edges[vehicle_edges[0]] += 1
            target_edges[vehicle_edges[-1]] += 1
            route_lengths.append(len(vehicle_edges))

    for flow in root.findall("flow"):
        flow_count += 1
        estimated_flow_vehicles += _estimate_flow_vehicles(flow)
        departures.append(_safe_float(flow.get("begin")))
        if flow.get("from"):
            source_edges[flow.get("from")] += 1
        if flow.get("to"):
            target_edges[flow.get("to")] += 1

    for route_edges in route_lookup.values():
        if route_edges:
            route_lengths.append(len(route_edges))

    if departures:
        depart_df = pd.DataFrame({"depart": departures})
        depart_df["时间窗口(秒)"] = (depart_df["depart"] // 60 * 60).astype(int)
        departures_by_window = (
            depart_df.groupby("时间窗口(秒)")
            .size()
            .reset_index(name="车辆数")
            .sort_values("时间窗口(秒)")
        )
        departures_by_window["时间窗口"] = departures_by_window["时间窗口(秒)"].map(
            lambda x: f"{int(x)}-{int(x + 60)}秒"
        )
    else:
        departures_by_window = pd.DataFrame(columns=["时间窗口(秒)", "时间窗口", "车辆数"])

    top_sources = pd.DataFrame(source_edges.most_common(10), columns=["入口道路", "车辆数"])
    top_targets = pd.DataFrame(target_edges.most_common(10), columns=["出口道路", "车辆数"])
    if not top_sources.empty:
        top_sources["入口标签"] = top_sources["入口道路"].map(lambda x: _short_label(x, 14))
    if not top_targets.empty:
        top_targets["出口标签"] = top_targets["出口道路"].map(lambda x: _short_label(x, 14))

    demand_count = trip_count + vehicle_count + estimated_flow_vehicles
    peak_depart_count = int(departures_by_window["车辆数"].max()) if not departures_by_window.empty else 0

    return {
        "metrics": {
            "trip_count": int(trip_count),
            "vehicle_count": int(vehicle_count),
            "flow_count": int(flow_count),
            "estimated_flow_vehicles": int(estimated_flow_vehicles),
            "demand_count": int(demand_count),
            "route_count": int(len(route_lookup)),
            "peak_depart_window": (
                f"{int(departures_by_window.iloc[departures_by_window['车辆数'].idxmax()]['时间窗口(秒)'])}s"
                if not departures_by_window.empty
                else "-"
            ),
            "peak_depart_count": peak_depart_count,
            "avg_route_edges": round(sum(route_lengths) / len(route_lengths), 1) if route_lengths else 0.0,
            "busiest_source": top_sources.iloc[0]["入口道路"] if not top_sources.empty else "-",
            "busiest_source_count": int(top_sources.iloc[0]["车辆数"]) if not top_sources.empty else 0,
            "busiest_target": top_targets.iloc[0]["出口道路"] if not top_targets.empty else "-",
            "busiest_target_count": int(top_targets.iloc[0]["车辆数"]) if not top_targets.empty else 0,
        },
        "departures_by_window": departures_by_window,
        "top_sources": top_sources,
        "top_targets": top_targets,
    }


def _parse_summary(summary_file):
    empty_history = pd.DataFrame(columns=["时间(秒)", "平均速度(km/h)", "运行车辆", "停车车辆", "等待车辆", "时间标签"])
    root = _safe_parse_xml(summary_file)
    if root is None:
        return {
            "available": False,
            "metrics": {
                "time_s": 0,
                "mean_speed_kmh": 0.0,
                "running": 0,
                "halting": 0,
                "waiting": 0,
                "mean_waiting_time_s": 0.0,
            },
            "history": empty_history,
        }

    rows = []
    for step in root.findall("step"):
        rows.append(
            {
                "时间(秒)": int(_safe_float(step.get("time"))),
                "平均速度(km/h)": round(_safe_float(step.get("meanSpeed")) * 3.6, 1),
                "运行车辆": _safe_int(step.get("running")),
                "停车车辆": _safe_int(step.get("halting")),
                "等待车辆": _safe_int(step.get("waiting")),
                "平均等待时间(秒)": round(_safe_float(step.get("meanWaitingTime")), 1),
            }
        )

    if not rows:
        return {
            "available": False,
            "metrics": {
                "time_s": 0,
                "mean_speed_kmh": 0.0,
                "running": 0,
                "halting": 0,
                "waiting": 0,
                "mean_waiting_time_s": 0.0,
            },
            "history": empty_history,
        }

    history = pd.DataFrame(rows).sort_values("时间(秒)")
    history["时间标签"] = history["时间(秒)"].map(lambda value: f"{int(value)}s")
    latest = history.iloc[-1]
    return {
        "available": True,
        "metrics": {
            "time_s": int(latest["时间(秒)"]),
            "mean_speed_kmh": float(latest["平均速度(km/h)"]),
            "running": int(latest["运行车辆"]),
            "halting": int(latest["停车车辆"]),
            "waiting": int(latest["等待车辆"]),
            "mean_waiting_time_s": float(latest["平均等待时间(秒)"]),
        },
        "history": history.tail(8).reset_index(drop=True),
    }


def _parse_queue(queue_file, edge_lookup):
    empty_df = pd.DataFrame(columns=["道路ID", "道路", "道路标签", "排队长度(米)", "排队时间(秒)", "拥堵车道数"])
    root = _safe_parse_xml(queue_file)
    if root is None:
        return {
            "available": False,
            "latest_time": 0,
            "top_congested": empty_df,
        }

    snapshots = []
    for data in root.findall("data"):
        timestep = int(_safe_float(data.get("timestep")))
        lanes_elem = data.find("lanes")
        rows = []
        if lanes_elem is not None:
            for lane in lanes_elem.findall("lane"):
                lane_id = lane.get("id", "")
                edge_id = _normalize_lane_edge_id(lane_id)
                display_name = edge_lookup.get(edge_id, edge_id)
                rows.append(
                    {
                        "道路ID": edge_id,
                        "道路": display_name,
                        "排队长度(米)": round(_safe_float(lane.get("queueing_length")), 1),
                        "排队时间(秒)": round(_safe_float(lane.get("queueing_time")), 1),
                        "拥堵车道数": 1,
                    }
                )
        snapshots.append((timestep, rows))

    if not snapshots:
        return {
            "available": False,
            "latest_time": 0,
            "top_congested": empty_df,
        }

    latest_time, latest_rows = snapshots[-1]
    if not latest_rows:
        return {
            "available": True,
            "latest_time": latest_time,
            "top_congested": empty_df,
        }

    queue_df = pd.DataFrame(latest_rows)
    top_congested = (
        queue_df.groupby(["道路ID", "道路"], as_index=False)[["排队长度(米)", "排队时间(秒)", "拥堵车道数"]]
        .sum()
        .sort_values(["排队长度(米)", "排队时间(秒)"], ascending=False)
        .head(8)
    )
    top_congested["道路标签"] = top_congested["道路"].map(lambda value: _short_label(value, 10))

    return {
        "available": True,
        "latest_time": latest_time,
        "top_congested": top_congested,
    }


def _analyze_runtime(config_data, edge_lookup):
    summary_data = _parse_summary(config_data["summary_file"])
    queue_data = _parse_queue(config_data["queue_file"], edge_lookup)

    worst_edge = "-"
    worst_queue_length = 0.0
    worst_queue_time = 0.0
    if not queue_data["top_congested"].empty:
        worst_row = queue_data["top_congested"].iloc[0]
        worst_edge = worst_row["道路"]
        worst_queue_length = float(worst_row["排队长度(米)"])
        worst_queue_time = float(worst_row["排队时间(秒)"])

    sample_time = max(summary_data["metrics"]["time_s"], queue_data["latest_time"])
    halting = summary_data["metrics"]["halting"]
    if worst_queue_length >= 30 or halting >= 15:
        status = "拥堵"
    elif worst_queue_length >= 12 or halting >= 6:
        status = "缓行"
    else:
        status = "基本畅通"

    return {
        "available": summary_data["available"] or queue_data["available"],
        "status": status,
        "metrics": {
            "sample_time_s": sample_time,
            "mean_speed_kmh": summary_data["metrics"]["mean_speed_kmh"],
            "running": summary_data["metrics"]["running"],
            "halting": halting,
            "waiting": summary_data["metrics"]["waiting"],
            "mean_waiting_time_s": summary_data["metrics"]["mean_waiting_time_s"],
            "worst_edge": worst_edge,
            "worst_queue_length_m": round(worst_queue_length, 1),
            "worst_queue_time_s": round(worst_queue_time, 1),
        },
        "history": summary_data["history"],
        "top_congested": queue_data["top_congested"],
    }


def load_dashboard_data(base_dir=None):
    if base_dir is None:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    config_path = _resolve_config_path(base_dir)
    if config_path is None:
        return None

    config_data = _read_config(config_path)
    network_data = _analyze_network(config_data["net_file"])
    route_data = _analyze_routes(config_data["route_file"])
    runtime_data = _analyze_runtime(config_data, network_data["edge_lookup"])

    return {
        "config": config_data,
        "network": network_data,
        "routes": route_data,
        "runtime": runtime_data,
    }
