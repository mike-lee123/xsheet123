# -*- coding: utf-8 -*-
"""猴硐貓村 — 三集動畫的線上播放網站（Streamlit Community Cloud）。

本機執行：
    pip install -r projects/houtong-cats/web/requirements.txt
    streamlit run projects/houtong-cats/web/streamlit_app.py

部署：在 share.streamlit.io 選這個 repo、分支，Main file path 填
    projects/houtong-cats/web/streamlit_app.py
"""
import json
from pathlib import Path

import streamlit as st

WEB = Path(__file__).resolve().parent
PROJECT = WEB.parent  # projects/houtong-cats
VIDEOS = WEB / "videos"

EPISODES = [
    {"id": "s1", "no": "第一集", "video": "ep1_toll.mp4", "place": "猴硐貓橋・晴天"},
    {"id": "s2", "no": "第二集", "video": "ep2_taro.mp4", "place": "九份老街・雨天"},
    {"id": "s3", "no": "第三集", "video": "ep3_night.mp4", "place": "猴硐礦坑・夜晚"},
]

CAST = [
    ("boss", "花花礦長", "猴硐貓村的三花貓老大，自封礦長，專收「罐罐通行稅」。"),
    ("tourist", "小佑", "第一次來貓村的大學生觀光客，背著地圖到處亂逛。"),
    ("ama", "阿嬤", "橋邊攤子的老闆娘，芋圓和貓的消息她都知道。"),
    ("stray", "路過的虎斑貓", "每集都會從後面慢慢走過去的路人（路貓）。"),
]

NAMES = {"boss": "花花礦長", "tourist": "小佑", "ama": "阿嬤", "stray": "虎斑貓"}


@st.cache_data
def load_scripts():
    """從 variants.json 讀出三集的標題、簡介和台詞。"""
    data = json.loads((PROJECT / "variants.json").read_text(encoding="utf-8"))
    slot = next(s for s in data["slots"] if s["id"] == "script")
    out = {}
    for opt in slot["options"]:
        patch = opt.get("patch", {})
        name, desc = opt.get("name"), opt.get("desc")
        zh = lambda v: (v.get("zh") if isinstance(v, dict) else v) or ""
        out[opt["id"]] = {
            "title": zh(name) or patch.get("title") or opt["id"],
            "desc": zh(desc),
            "duration": patch.get("duration"),
            "lines": [(d.get("char"), d.get("text", ""), d.get("t", 0.0)) for d in patch.get("dialogue", [])],
        }
    return out


def mmss(t):
    t = int(t or 0)
    return f"{t // 60}:{t % 60:02d}"


st.set_page_config(page_title="猴硐貓村動畫", page_icon="🐱", layout="wide")

st.title("🐱 猴硐貓村")
st.caption("三集短篇動畫：花花礦長、小佑和阿嬤在猴硐貓橋、九份老街與礦坑的故事。用 xsheet-studio 製作。")

scripts = load_scripts()

tabs = st.tabs([f"{ep['no']}" for ep in EPISODES] + ["登場角色"])

for tab, ep in zip(tabs, EPISODES):
    info = scripts.get(ep["id"], {"title": ep["no"], "desc": "", "duration": None, "lines": []})
    with tab:
        st.subheader(info["title"])
        st.caption(f"📍 {ep['place']}" + (f"　⏱ {mmss(info['duration'])}" if info["duration"] else ""))

        left, right = st.columns([3, 2], gap="large")
        with left:
            path = VIDEOS / ep["video"]
            if path.exists():
                st.video(str(path))
            else:
                st.warning(f"找不到影片檔：videos/{ep['video']}")
        with right:
            st.markdown("**台詞**")
            with st.container(height=420):
                for char, text, t in info["lines"]:
                    st.markdown(f"`{mmss(t)}` **{NAMES.get(char, char)}**：{text}")

with tabs[-1]:
    cols = st.columns(len(CAST))
    for col, (cid, name, about) in zip(cols, CAST):
        with col:
            folder = PROJECT / "assets" / "characters" / cid
            img = folder / "stand_closed.png"
            if not img.exists():
                img = next(iter(sorted(folder.glob("*.png"))), None) if folder.exists() else None
            if img:
                st.image(str(img), width="stretch")
            st.markdown(f"**{name}**")
            st.caption(about)

st.divider()
st.caption("圖：Gemini 生成後手工合成　・　配音：MiniMax speech-2.8-hd　・　動畫：xsheet-studio")
