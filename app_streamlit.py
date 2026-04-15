import streamlit as st
import subprocess
import sys

st.set_page_config(page_title="SUMO仿真系统", layout="wide")
st.title("SUMO仿真系统")

col1, col2 = st.columns([2, 1])

with col1:
    st.header("仿真控制")
    user_input = st.text_area("输入SUMO构建要求:", height=100, key="user_input")
    run_button = st.button("开始运行仿真")

with col2:
    st.header("实时输出")
    output_text = st.empty()

if run_button and user_input:
    st.info("仿真运行中...")

    # 启动 main 仿真脚本，把输入传给 stdin
    # 假设你的主脚本名为 Main_.py
    process = subprocess.Popen(
        [sys.executable, "Main_.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    # 把输入写入主脚本
    process.stdin.write(user_input + "\n")
    process.stdin.flush()

    chat_log = ""
    # 实时读取主脚本输出并刷新聊天框
    for line in iter(process.stdout.readline, ''):
        chat_log += line
        output_text.text_area("仿真过程", chat_log, height=400)
        if not line:
            break

    process.stdout.close()
    process.stdin.close()
    process.wait()
    st.success("仿真已完成！可以在SUMO GUI中查看结果。")