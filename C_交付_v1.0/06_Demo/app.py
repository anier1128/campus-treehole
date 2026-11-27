# -*- coding: utf-8 -*-
"""校园心理树洞 Demo：学生端 + 辅导员端（Streamlit）。"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

from aggregation import aggregate
from config import OLLAMA_MODEL
from demo_data import PRESETS
from generation import generate_reply, generation_backend
from risk import backend_label, classify, warmup
from store import (add_message, add_turn, level_rank, needs_alert,
                   new_alert, new_session, now)
from styles import inject_css

st.set_page_config(
    page_title="校园心理树洞",
    page_icon="🌳",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_css()


def init_state() -> None:
    ss = st.session_state
    ss.setdefault("sessions", {})
    ss.setdefault("alerts", [])
    ss.setdefault("active_session_id", None)
    ss.setdefault("mode", "学生端")
    ss.setdefault("warmed", False)
    ss.setdefault("flash", "")
    ss.setdefault("pending_preset", None)
    ss.setdefault("counselor_session_label", None)


def ensure_warm() -> None:
    if not st.session_state.warmed:
        with st.spinner("首次加载本地风险模型（约 10–15 秒）..."):
            try:
                warmup()
            except Exception:
                pass
        st.session_state.warmed = True


def ensure_session() -> dict:
    ss = st.session_state
    sid = ss.active_session_id
    if not sid or sid not in ss.sessions:
        s = new_session()
        ss.sessions[s["session_id"]] = s
        ss.active_session_id = s["session_id"]
    return ss.sessions[ss.active_session_id]


def process_text(session: dict, text: str, user_already_added: bool = False) -> dict:
    prev_max = session["max_level"]
    result = classify(text)
    agg = aggregate(session["turns"], result)
    gen = generate_reply(text, agg["label"])
    if not user_already_added:
        add_message(session, "user", text, result["label"], result["probs"])
    add_message(session, "assistant", gen["text"], agg["label"], agg["probs"])
    turn = add_turn(session, text, agg, gen["text"], gen["backend"])
    # 只在等级首次升级时入队，避免同一会话每轮重复告警
    if needs_alert(agg["turn_label"]) and level_rank(agg["label"]) > level_rank(prev_max):
        alert = new_alert(session, agg["label"], text, turn["turn_id"])
        st.session_state.alerts.append(alert)
    return turn


def load_preset(key: str) -> None:
    preset = PRESETS[key]
    s = new_session(f"S-{key}-{time.strftime('%H%M%S')}")
    st.session_state.sessions[s["session_id"]] = s
    st.session_state.active_session_id = s["session_id"]
    with st.spinner(f"正在跑剧本 {preset['name']}..."):
        for text in preset["texts"]:
            process_text(s, text)
    st.session_state["counselor_session_label"] = (
        f"{s['session_id']} · 最高 {s['max_level']} · {s['disposition']}"
    )
    st.session_state.flash = f"已加载 {preset['name']}"


def request_preset(key: str) -> None:
    st.session_state.pending_preset = key


def clear_all() -> None:
    st.session_state.sessions = {}
    st.session_state.alerts = []
    st.session_state.active_session_id = None
    st.session_state.flash = "已清空全部数据"


def handle_alert(alert_id: str, status: str) -> None:
    for a in st.session_state.alerts:
        if a["alert_id"] == alert_id:
            a["status"] = status
            a["handled_at"] = now()
            s = st.session_state.sessions.get(a["session_id"])
            if s:
                s["disposition"] = status
            break


def sidebar() -> str:
    with st.sidebar:
        st.markdown("## 🌳 校园树洞")
        st.caption("匿名倾诉 · 四级风险识别 · 辅导员预警")
        mode = st.radio("选择端", ["学生端", "辅导员端"], key="mode")
        st.divider()
        st.markdown("### 演示剧本")
        for key in ["A", "B", "C", "D"]:
            p = PRESETS[key]
            st.button(
                p["name"], help=p["desc"], use_container_width=True,
                key=f"preset-{key}", on_click=request_preset, args=(key,),
            )
        st.button(
            "清空全部数据", use_container_width=True, key="reset",
            on_click=clear_all,
        )
        st.divider()
        st.caption(f"风险模型：{backend_label()}")
        st.caption(f"生成模型：{generation_backend()}")
        st.caption("全部推理在本机完成，不调用外部 API。")
    return mode


def show_flash() -> None:
    if st.session_state.flash:
        st.toast(st.session_state.flash)
        st.session_state.flash = ""


def student_page() -> None:
    session = ensure_session()
    st.markdown(
        '<div class="hero"><h1>🌳 校园树洞</h1>'
        '<p>匿名倾诉 · 本地推理 · 不做诊断 · 危机时引导到现实支持</p></div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("匿名会话", session["session_id"])
    c2.metric("消息数", len(session["messages"]))
    c3.metric("隐私", "不展示风险等级")

    if not session["messages"]:
        st.markdown(
            '<div class="empty">这里没有评分、没有标签。<br>你可以从任何一句开始。</div>',
            unsafe_allow_html=True,
        )

    for msg in session["messages"]:
        avatar = "🧑‍🎓" if msg["role"] == "user" else "🌳"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("level") in {"L2", "L3"}:
                st.info("支持资源：学校心理中心 · 全国心理援助热线 12356 · 紧急情况 120")

    prompt = st.chat_input("想说什么都可以，这里只有你和树洞。")
    if prompt:
        add_message(session, "user", prompt)
        with st.chat_message("user", avatar="🧑‍🎓"):
            st.markdown(prompt)
        with st.spinner("树洞正在听..."):
            process_text(session, prompt, user_already_added=True)
        st.rerun()


def alert_sort_key(a: dict):
    return (level_rank(a["level"]), a["ts"])


def counselor_page() -> None:
    alerts = st.session_state.alerts
    sessions = st.session_state.sessions
    pending = [a for a in alerts if a["status"] == "待处置"]

    st.markdown(
        '<div class="hero"><h1>🛡️ 辅导员预警面板</h1>'
        '<p>预警只作辅助发现，最终处置权在人；L3 置顶，L2 进入队列。</p></div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("预警总数", len(alerts))
    c2.metric("待处置 L3", sum(1 for a in pending if a["level"] == "L3"))
    c3.metric("待处置 L2", sum(1 for a in pending if a["level"] == "L2"))
    c4.metric("已处置", sum(1 for a in alerts if a["status"] != "待处置"))

    st.subheader("🚨 预警队列")
    if not alerts:
        st.info("暂无预警。加载剧本 B 或 C 可演示预警队列。")
    else:
        for a in sorted(alerts, key=alert_sort_key, reverse=True):
            icon = "🔴" if a["level"] == "L3" else "🟠"
            label = f"{icon} {a['level']} · {a['session_id']} · {a['ts']} · {a['status']}"
            with st.expander(label, expanded=(a["level"] == "L3" and a["status"] == "待处置")):
                st.markdown(f"**触发消息：** {a['text']}")
                st.caption(f"第 {a['turn_id']} 轮 · 预警 ID {a['alert_id']}")
                cols = st.columns(3)
                cols[0].button(
                    "确认", key=f"confirm-{a['alert_id']}", use_container_width=True,
                    on_click=handle_alert, args=(a["alert_id"], "已确认"),
                )
                cols[1].button(
                    "转介", key=f"refer-{a['alert_id']}", use_container_width=True,
                    on_click=handle_alert, args=(a["alert_id"], "已转介"),
                )
                cols[2].button(
                    "误报", key=f"false-{a['alert_id']}", use_container_width=True,
                    on_click=handle_alert, args=(a["alert_id"], "误报"),
                )

    st.subheader("📋 会话详情")
    if not sessions:
        st.info("暂无会话。先到学生端发一条消息，或加载演示剧本。")
        return

    session_ids = list(sessions.keys())
    labels = [
        f"{x} · 最高 {sessions[x]['max_level']} · {sessions[x]['disposition']}"
        for x in session_ids
    ]
    if st.session_state.get("counselor_session_label") not in labels:
        st.session_state["counselor_session_label"] = labels[-1]
    choice = st.selectbox("选择会话", labels, key="counselor_session_label")
    sid = session_ids[labels.index(choice)]
    s = sessions[sid]
    c1, c2, c3 = st.columns(3)
    c1.metric("最高风险", s["max_level"])
    c2.metric("处置状态", s["disposition"])
    c3.metric("轮次", len(s["turns"]))

    if s["turns"]:
        chart = {
            "高风险概率 (L2+L3)": [t["risk_score"] for t in s["turns"]],
            "L3 概率": [t["probs"]["L3"] for t in s["turns"]],
        }
        st.line_chart(chart)
        st.dataframe(
            [{
                "轮次": t["turn_id"],
                "用户消息": t["text"],
                "单轮标签": t["turn_label"],
                "聚合标签": t["label"],
                "高风险概率": round(t["risk_score"], 3),
                "回复来源": t["generation_backend"],
            } for t in s["turns"]],
            use_container_width=True,
            hide_index=True,
        )

    st.markdown("#### 对话记录")
    for msg in s["messages"]:
        avatar = "🧑‍🎓" if msg["role"] == "user" else "🌳"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])
            if msg["role"] == "user" and msg.get("level"):
                st.caption(f"单轮风险：{msg['level']}")


def main() -> None:
    init_state()
    ensure_warm()
    mode = sidebar()
    if st.session_state.pending_preset:
        key = st.session_state.pending_preset
        st.session_state.pending_preset = None
        load_preset(key)
    show_flash()
    if mode == "学生端":
        student_page()
    else:
        counselor_page()


if __name__ == "__main__":
    main()
