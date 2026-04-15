import os
from collections import Counter

import pandas as pd
import requests

from runtime_state import load_runtime_state

try:
    from openai import OpenAI
except Exception:
    OpenAI = None


AMAP_GEOCODE_URL = "https://restapi.amap.com/v3/geocode/geo"
AMAP_RECTANGLE_TRAFFIC_URL = "https://restapi.amap.com/v3/traffic/status/rectangle"
AMAP_CIRCLE_TRAFFIC_URL = "https://restapi.amap.com/v3/traffic/status/circle"

STATUS_MAP = {
    "0": "未知",
    "1": "畅通",
    "2": "缓行",
    "3": "拥堵",
    "4": "严重拥堵",
    "unknown": "未知",
}

STATUS_SCORE = {
    "畅通": 0,
    "缓行": 1,
    "拥堵": 2,
    "严重拥堵": 3,
    "未知": 0,
}


def _safe_float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _status_label(value):
    value = str(value or "").strip()
    return STATUS_MAP.get(value, value or "未知")


def _short_label(value, limit=12):
    value = str(value or "-")
    return value if len(value) <= limit else f"{value[:limit]}..."


def _amap_key():
    return (
        os.getenv("AMAP_API_KEY")
        or os.getenv("GAODE_API_KEY")
        or "fd28a8a746f2375660c6b11c10cfd48d"
    )


def _request_json(url, params, timeout=12):
    response = requests.get(url, params=params, timeout=timeout)
    response.raise_for_status()
    return response.json()


def _geocode_location(location_name, amap_key):
    data = _request_json(
        AMAP_GEOCODE_URL,
        {"key": amap_key, "address": location_name},
    )
    geocodes = data.get("geocodes") or []
    if data.get("status") != "1" or not geocodes:
        raise ValueError(data.get("info") or "地点解析失败")

    location = geocodes[0].get("location", "")
    if "," not in location:
        raise ValueError("地点坐标缺失")

    lng_str, lat_str = location.split(",", 1)
    return {
        "longitude": _safe_float(lng_str),
        "latitude": _safe_float(lat_str),
        "formatted_address": geocodes[0].get("formatted_address", location_name),
        "city": geocodes[0].get("city") or geocodes[0].get("province") or "",
    }


def _rectangle_from_center(longitude, latitude, delta=0.015):
    return (
        f"{longitude - delta:.6f},{latitude - delta:.6f};"
        f"{longitude + delta:.6f},{latitude + delta:.6f}"
    )


def _fetch_live_traffic(location_name, amap_key):
    geo = _geocode_location(location_name, amap_key)
    rectangle = _rectangle_from_center(geo["longitude"], geo["latitude"])
    rectangle_params = {
        "key": amap_key,
        "rectangle": rectangle,
        "extensions": "all",
        "level": 6,
    }
    data = _request_json(AMAP_RECTANGLE_TRAFFIC_URL, rectangle_params)
    if data.get("status") != "1":
        circle_params = {
            "key": amap_key,
            "location": f'{geo["longitude"]:.6f},{geo["latitude"]:.6f}',
            "radius": 1500,
            "extensions": "all",
            "level": 6,
        }
        circle_data = _request_json(AMAP_CIRCLE_TRAFFIC_URL, circle_params)
        if circle_data.get("status") != "1":
            error_text = circle_data.get("info") or data.get("info") or "实时路况获取失败"
            error_code = circle_data.get("infocode") or data.get("infocode") or ""
            if error_code:
                error_text = f"{error_text} ({error_code})"
            raise ValueError(error_text)
        data = circle_data

    traffic_info = data.get("trafficinfo") or {}
    roads = traffic_info.get("roads") or []
    evaluation = traffic_info.get("evaluation") or {}
    return {
        "location": geo,
        "roads": roads,
        "evaluation": evaluation,
        "description": traffic_info.get("description", ""),
    }


def _build_traffic_frames(live_data):
    rows = []
    for road in live_data["roads"]:
        road_name = road.get("name") or road.get("polyline") or "未命名道路"
        status = _status_label(road.get("status"))
        speed = _safe_float(road.get("speed"))
        direction = road.get("direction", "")
        rows.append(
            {
                "道路": road_name,
                "道路标签": _short_label(road_name, 10),
                "状态": status,
                "拥堵指数": STATUS_SCORE.get(status, 0),
                "速度(km/h)": round(speed, 1),
                "方向": direction or "-",
            }
        )

    roads_df = pd.DataFrame(rows)
    if roads_df.empty:
        return {
            "roads_df": pd.DataFrame(columns=["道路", "道路标签", "状态", "拥堵指数", "速度(km/h)", "方向"]),
            "status_dist": pd.DataFrame(columns=["状态", "道路数"]),
            "top_congested": pd.DataFrame(columns=["道路", "道路标签", "状态", "拥堵指数", "速度(km/h)", "方向"]),
        }

    top_congested = (
        roads_df.sort_values(["拥堵指数", "速度(km/h)"], ascending=[False, True])
        .drop_duplicates(subset=["道路"])
        .head(8)
        .reset_index(drop=True)
    )
    status_counter = Counter(roads_df["状态"])
    status_dist = pd.DataFrame(
        [{"状态": status, "道路数": count} for status, count in status_counter.items()]
    ).sort_values("道路数", ascending=False)

    return {
        "roads_df": roads_df,
        "status_dist": status_dist,
        "top_congested": top_congested,
    }


def _fallback_advice(location_name, top_congested, status_dist, evaluation_text):
    if top_congested.empty:
        return f"{location_name} 周边暂未获取到明确拥堵道路，可以先按常规路线出行，出发前再刷新一次。"

    worst = top_congested.iloc[0]
    blocked_count = 0
    if not status_dist.empty:
        blocked_count = int(
            status_dist[status_dist["状态"].isin(["拥堵", "严重拥堵"])]["道路数"].sum()
        )

    suggestions = [
        f"当前最需要避开的路段是 {worst['道路']}，状态为{worst['状态']}，速度约 {worst['速度(km/h)']:.1f} km/h。",
        f"如果现在出发，建议优先绕开拥堵程度最高的 {blocked_count} 条道路，尽量从支路或校内次入口离开。",
        "如果不是必须立即出发，可以错峰 15 到 30 分钟再走，通常会比直接排队更稳定。",
    ]
    if evaluation_text:
        suggestions.append(f"路况摘要：{evaluation_text}")
    return " ".join(suggestions)


def _llm_advice(location_name, top_congested, status_dist, evaluation_text):
    deepseek_key = os.getenv("DEEPSEEK_API_KEY", "sk-e5686376b9fb4adab036c0f5e85bfb9a")
    openai_key = os.getenv("OPENAI_API_KEY")
    if OpenAI is None or (not deepseek_key and not openai_key):
        return None

    if deepseek_key:
        client = OpenAI(
            api_key=deepseek_key,
            base_url=os.getenv("LIVE_LLM_BASE_URL", "https://api.deepseek.com"),
        )
        model = os.getenv("LIVE_LLM_MODEL", "deepseek-chat")
    else:
        client = OpenAI(api_key=openai_key)
        model = os.getenv("LIVE_LLM_MODEL", "gpt-4.1-mini")

    roads_text = "；".join(
        f"{row['道路']}({row['状态']}, {row['速度(km/h)']:.1f}km/h)"
        for _, row in top_congested.head(5).iterrows()
    ) or "暂无重点拥堵路段"
    status_text = "；".join(
        f"{row['状态']} {int(row['道路数'])}条" for _, row in status_dist.iterrows()
    ) or "暂无状态统计"

    prompt = (
        f"地点：{location_name}\n"
        f"路况摘要：{evaluation_text or '暂无'}\n"
        f"重点道路：{roads_text}\n"
        f"状态分布：{status_text}\n"
        "请用中文给出3条简短、直接的出行建议，不要分点，不要寒暄，总字数控制在120字以内。"
    )
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except Exception:
        return None


def load_live_place_data(base_dir=None):
    state = load_runtime_state(base_dir)
    if not state or not state.get("location_name"):
        return {
            "enabled": False,
            "message": "识别出地点后，这里会显示外部实时路况。",
        }

    location_name = state["location_name"]
    amap_key = _amap_key()
    if not amap_key:
        return {
            "enabled": False,
            "message": "已识别地点，但未配置 AMAP_API_KEY，暂时无法获取外部实时路况。",
            "location_name": location_name,
        }

    try:
        live_data = _fetch_live_traffic(location_name, amap_key)
        frames = _build_traffic_frames(live_data)
        top_congested = frames["top_congested"]
        status_dist = frames["status_dist"]

        severe_count = 0
        if not status_dist.empty:
            severe_count = int(
                status_dist[status_dist["状态"].isin(["拥堵", "严重拥堵"])]["道路数"].sum()
            )

        worst_road = top_congested.iloc[0]["道路"] if not top_congested.empty else "-"
        llm_advice = _llm_advice(
            location_name,
            top_congested,
            status_dist,
            live_data.get("description", ""),
        )
        advice = llm_advice or _fallback_advice(
            location_name,
            top_congested,
            status_dist,
            live_data.get("description", ""),
        )

        return {
            "enabled": True,
            "location_name": location_name,
            "address": live_data["location"]["formatted_address"],
            "metrics": {
                "road_count": int(len(frames["roads_df"])),
                "congested_count": severe_count,
                "worst_road": worst_road,
                "status_text": live_data["evaluation"].get("status")
                or live_data["evaluation"].get("description")
                or live_data.get("description")
                or "已获取",
            },
            "description": live_data.get("description", ""),
            "top_congested": top_congested,
            "status_distribution": status_dist,
            "advice": advice,
        }
    except Exception as exc:
        return {
            "enabled": False,
            "message": f"外部实时路况获取失败：{str(exc)}。如果识别地点正确，通常是高德接口权限、配额或该地点交通态势接口暂时不可用。",
            "location_name": location_name,
        }
