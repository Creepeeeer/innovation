import os
import time
import hashlib

import altair as alt
import streamlit as st
from PIL import Image

from Main_ import main
from Main_ import recognize_location_from_input
from live_traffic import load_live_place_data
from runtime_state import clear_runtime_state
from runtime_state import load_runtime_state
from runtime_state import save_runtime_state
from traffic_analysis import load_dashboard_data

try:
    from streamlit.runtime.scriptrunner import get_script_run_ctx
except Exception:
    try:
        from streamlit.runtime.scriptrunner_utils.script_run_context import get_script_run_ctx
    except Exception:
        get_script_run_ctx = None

if get_script_run_ctx is not None and get_script_run_ctx() is None:
    raise SystemExit("请使用以下命令启动页面：streamlit run ui.py")


st.set_page_config(page_title="sumo仿真系统", layout="wide")


def apply_styles():
    st.markdown(
        """
        <style>
        header[data-testid="stHeader"],
        [data-testid="stSidebarCollapsedControl"],
        [data-testid="stToolbar"],
        #MainMenu,
        footer {
            display: none !important;
        }

        .block-container {
            padding-top: 1.1rem;
            padding-bottom: 0.8rem;
            max-width: 1520px;
        }

        .stApp {
            background: linear-gradient(180deg, #f4f9fc 0%, #edf4f8 100%);
        }

        .app-title {
            text-align: center;
            font-size: 2.2rem;
            font-weight: 800;
            color: #203645;
            margin: 0 0 0.75rem 0;
        }

        .section-title {
            font-size: 1.05rem;
            font-weight: 800;
            color: #203645;
            margin-bottom: 0.45rem;
        }

        .tag {
            background: #eef8fc;
            border: 1px solid rgba(23, 125, 178, 0.14);
            color: #1c5972;
            border-radius: 999px;
            padding: 0.55rem 0.85rem;
            margin-bottom: 0.75rem;
            font-size: 0.92rem;
        }

        .advice-box {
            background: linear-gradient(180deg, #ffffff 0%, #f5fbff 100%);
            border: 1px solid rgba(23, 125, 178, 0.12);
            border-radius: 18px;
            padding: 0.95rem 1rem;
            color: #23404f;
            line-height: 1.7;
            min-height: 118px;
        }

        [data-testid="stMetric"] {
            background: linear-gradient(180deg, #ffffff 0%, #f5fbfd 100%);
            border: 1px solid rgba(20, 105, 133, 0.10);
            border-radius: 18px;
            padding: 0.55rem 0.8rem;
        }

        [data-baseweb="tab-list"] {
            gap: 0.5rem;
        }

        [data-baseweb="tab"] {
            height: 38px;
            border-radius: 999px;
            background: rgba(23, 125, 178, 0.08);
            padding: 0 14px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def make_thumb(image_file, max_size=(700, 320)):
    image = Image.open(image_file)
    thumb = image.copy()
    thumb.thumbnail(max_size)
    return thumb


def render_bar_chart(df, x_col, y_col, title, color, height=235, x_angle=0, fmt=".0f"):
    base = alt.Chart(df).encode(
        x=alt.X(
            f"{x_col}:N",
            sort=None,
            axis=alt.Axis(title=None, labelAngle=x_angle, labelLimit=120),
        ),
        y=alt.Y(f"{y_col}:Q", axis=alt.Axis(title=None, grid=True)),
        tooltip=[alt.Tooltip(f"{x_col}:N"), alt.Tooltip(f"{y_col}:Q")],
    )
    bars = base.mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, color=color)
    labels = base.mark_text(dy=-8, color="#203645", fontSize=12).encode(
        text=alt.Text(f"{y_col}:Q", format=fmt)
    )
    st.altair_chart((bars + labels).properties(height=height, title=title), use_container_width=True)


def render_advice_box(title, text):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="advice-box">{text}</div>', unsafe_allow_html=True)


def short_metric(text, limit=10):
    text = str(text or "已获取")
    return text if len(text) <= limit else f"{text[:limit]}..."


def file_signature_from_bytes(data):
    return hashlib.md5(data).hexdigest()


def file_signature_from_path(path):
    if not path or not os.path.exists(path):
        return ""
    with open(path, "rb") as file_obj:
        return hashlib.md5(file_obj.read()).hexdigest()


apply_styles()
st.markdown('<div class="app-title">sumo仿真系统</div>', unsafe_allow_html=True)

dashboard = None
live_place = None
runtime_state = None
recognized_state = None
try:
    dashboard = load_dashboard_data()
except Exception as exc:
    st.error(f"SUMO 数据加载失败：{exc}")
runtime_state = load_runtime_state()
file_path = st.session_state.get("uploaded_image_path", "")
current_signature = st.session_state.get("uploaded_image_signature", "")
trigger_signature = st.session_state.get("analysis_trigger_signature", "")
current_upload_id = st.session_state.get("uploaded_image_upload_id", "")

left, right = st.columns([0.78, 1.22], gap="large")

with left:
    st.markdown('<div class="section-title">输入</div>', unsafe_allow_html=True)

    upload_dir = "uploaded_images"
    os.makedirs(upload_dir, exist_ok=True)
    photo = st.file_uploader("上传图片", type=["jpg", "png", "jpeg"], label_visibility="collapsed")

    preview = None
    if photo is not None:
        photo_bytes = photo.getvalue()
        new_signature = file_signature_from_bytes(photo_bytes)
        new_upload_id = str(getattr(photo, "file_id", "")) or f"{photo.name}:{len(photo_bytes)}"
        file_path = os.path.join(upload_dir, photo.name)
        with open(file_path, "wb") as file_obj:
            file_obj.write(photo_bytes)
        if st.session_state.get("uploaded_image_upload_id") != new_upload_id:
            clear_runtime_state()
            st.session_state.pop("uploaded_image_path", None)
            st.session_state.pop("analysis_trigger_signature", None)
        st.session_state.uploaded_image_path = file_path
        st.session_state.uploaded_image_signature = new_signature
        st.session_state.uploaded_image_upload_id = new_upload_id
        current_signature = new_signature
        current_upload_id = new_upload_id
        preview = make_thumb(photo)
        st.markdown('<div class="tag">图片已载入</div>', unsafe_allow_html=True)
    elif file_path and os.path.exists(file_path):
        if not current_signature:
            current_signature = file_signature_from_path(file_path)
            st.session_state.uploaded_image_signature = current_signature
        if not current_upload_id:
            current_upload_id = f"{os.path.basename(file_path)}:{os.path.getsize(file_path)}"
            st.session_state.uploaded_image_upload_id = current_upload_id
        preview = Image.open(file_path)
        st.markdown('<div class="tag">已使用上一次图片</div>', unsafe_allow_html=True)

    if preview is not None:
        try:
            st.image(preview, width=520)
        except TypeError:
            st.image(preview)

    text = st.text_area(
        "补充描述",
        placeholder="可选：补充一句路网描述",
        label_visibility="collapsed",
        height=90,
        max_chars=200,
    )

    if (
        runtime_state
        and runtime_state.get("source_input") == file_path
        and runtime_state.get("source_signature") == current_signature
        and runtime_state.get("source_upload_id") == current_upload_id
        and trigger_signature == current_signature
        and runtime_state.get("recognition_ready")
        and runtime_state.get("simulation_started")
        and runtime_state.get("location_name")
    ):
        recognized_state = runtime_state
        st.markdown(
            f'<div class="tag">当前地点：{runtime_state["location_name"]}</div>',
            unsafe_allow_html=True,
        )

    if st.button("开始仿真", use_container_width=True):
        simulation_input = file_path or text.strip()
        if not simulation_input:
            st.error("请先上传图片或输入描述")
        else:
            result_box = st.empty()
            location_name = ""
            try:
                if file_path:
                    with st.spinner("正在识别地点..."):
                        location_name = recognize_location_from_input(file_path)
                    if location_name:
                        st.session_state.analysis_trigger_signature = current_signature
                        save_runtime_state(
                            location_name=location_name,
                            source_input=file_path,
                            prompt_text=location_name,
                            source_signature=current_signature,
                            source_upload_id=current_upload_id,
                            recognition_ready=True,
                            simulation_started=False,
                            simulation_message="",
                        )
                        st.success(f"识别结果：{location_name}")
                    else:
                        st.warning("地点识别失败，外部路况可能无法生成。")

                with st.spinner("正在启动仿真..."):
                    result = main(simulation_input)
                    time.sleep(1)
                if result == 0:
                    st.session_state.analysis_trigger_signature = current_signature
                    save_runtime_state(
                        source_input=file_path,
                        source_signature=current_signature,
                        source_upload_id=current_upload_id,
                        recognition_ready=bool(location_name),
                        simulation_started=True,
                        simulation_message="仿真已启动",
                    )
                    result_box.success("识别与仿真已启动")
                elif isinstance(result, dict) and result.get("status") == "recognized_only":
                    st.session_state.analysis_trigger_signature = current_signature
                    save_runtime_state(
                        source_input=file_path,
                        source_signature=current_signature,
                        source_upload_id=current_upload_id,
                        recognition_ready=bool(location_name),
                        simulation_started=False,
                        simulation_message=result.get("message", ""),
                    )
                    result_box.info(result.get("message", "已识别地点，但未启动新的本地仿真。"))
                else:
                    result_box.error("仿真失败")
                st.rerun()
            except Exception as exc:
                result_box.error(f"执行失败：{exc}")

current_source = file_path if file_path and os.path.exists(file_path) else ""
if (
    runtime_state
    and runtime_state.get("source_input") == current_source
    and runtime_state.get("source_signature") == current_signature
    and runtime_state.get("source_upload_id") == current_upload_id
    and trigger_signature == current_signature
    and runtime_state.get("recognition_ready")
    and runtime_state.get("simulation_started")
    and runtime_state.get("location_name")
):
    recognized_state = runtime_state
    try:
        live_place = load_live_place_data()
    except Exception as exc:
        st.error(f"实时路况加载失败：{exc}")

with right:
    title_col, button_col = st.columns([0.84, 0.16])
    with title_col:
        st.markdown('<div class="section-title">交通分析</div>', unsafe_allow_html=True)
    with button_col:
        st.button("刷新", key="refresh_dashboard", use_container_width=True)

    tab_live, tab_sumo = st.tabs(["外部路况", "SUMO"])

    with tab_live:
        if not recognized_state:
            st.info("上传图片后，点“开始仿真”，系统会先识别当前图片地点，再生成这里的交通信息。")
        elif not live_place or not live_place.get("enabled"):
            fallback_message = "已识别地点，但暂时还没有成功拉到外部实时路况。"
            if live_place:
                fallback_message = live_place.get("message", fallback_message)
            st.info(fallback_message)
        else:
            st.markdown(
                f'<div class="tag">地点：{live_place["location_name"]}　{live_place.get("address", "")}</div>',
                unsafe_allow_html=True,
            )

            metrics = live_place["metrics"]
            live_metrics = st.columns(4)
            live_metrics[0].metric("道路总数", metrics["road_count"])
            live_metrics[1].metric("拥堵道路", metrics["congested_count"])
            live_metrics[2].metric("最堵路段", short_metric(metrics["worst_road"], 12))
            live_metrics[3].metric("路况摘要", short_metric(metrics["status_text"]))

            chart_left, chart_right = st.columns(2, gap="medium")
            with chart_left:
                if not live_place["top_congested"].empty:
                    render_bar_chart(
                        live_place["top_congested"],
                        "道路标签",
                        "拥堵指数",
                        "实时拥堵路段",
                        "#177db2",
                        height=235,
                        x_angle=-10,
                    )
                else:
                    st.info("当前没有可展示的拥堵道路")

            with chart_right:
                if not live_place["status_distribution"].empty:
                    render_bar_chart(
                        live_place["status_distribution"],
                        "状态",
                        "道路数",
                        "路况分布",
                        "#f08a24",
                        height=235,
                    )
                else:
                    st.info("当前没有状态分布数据")

            render_advice_box("出行建议", live_place["advice"])

    with tab_sumo:
        if not recognized_state or not recognized_state.get("simulation_started"):
            info_text = "上传图片并点击“开始仿真”后，这里才显示当前这次任务的 SUMO 结果。"
            if recognized_state and recognized_state.get("simulation_message"):
                info_text = recognized_state.get("simulation_message")
            st.info(info_text)
        elif dashboard is None:
            st.info("运行仿真后，这里会显示 SUMO 实时结果。")
        else:
            routes = dashboard["routes"]
            runtime = dashboard["runtime"]
            runtime_metrics = runtime["metrics"]
            runtime_ready = runtime_metrics["sample_time_s"] > 0

            sumo_metrics = st.columns(4)
            sumo_metrics[0].metric("运行车辆", runtime_metrics["running"])
            sumo_metrics[1].metric("平均速度", f'{runtime_metrics["mean_speed_kmh"]:.1f} km/h')
            sumo_metrics[2].metric("停车车辆", runtime_metrics["halting"])
            sumo_metrics[3].metric("需求量", routes["metrics"]["demand_count"])

            if not runtime_ready:
                st.info("SUMO 已启动，但还没有采到实时数据。等 5-10 秒后点一次“刷新”。")
            elif runtime_metrics["worst_edge"] != "-":
                st.markdown(
                    (
                        f'<div class="tag">当前最堵：{runtime_metrics["worst_edge"]}'
                        f'　排队 {runtime_metrics["worst_queue_length_m"]:.1f} 米'
                        f'　排队时间 {runtime_metrics["worst_queue_time_s"]:.1f} 秒</div>'
                    ),
                    unsafe_allow_html=True,
                )

            if runtime_ready:
                row_top, row_bottom = st.columns(2, gap="medium")
                with row_top:
                    if not runtime["top_congested"].empty:
                        render_bar_chart(
                            runtime["top_congested"],
                            "道路标签",
                            "排队长度(米)",
                            "仿真拥堵路段",
                            "#167db2",
                            height=240,
                            x_angle=-10,
                            fmt=".1f",
                        )
                    else:
                        st.info("当前没有明显拥堵路段")

                with row_bottom:
                    if not runtime["history"].empty:
                        render_bar_chart(
                            runtime["history"],
                            "时间标签",
                            "平均速度(km/h)",
                            "仿真速度",
                            "#24a06b",
                            height=240,
                            fmt=".1f",
                        )
                    else:
                        st.info("等待仿真采样")
