#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
第三阶段：带 RAG 的聊天网页（Streamlit · 吉卜力风格界面）

启动：
    streamlit run app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

import rag_core
import settings
import ui_theme

# 口令同样支持云端 Secrets（APP_PASSWORD）与本地 .env
APP_PASSWORD = settings.get("APP_PASSWORD")
AVATAR_SISTER = str(Path(__file__).resolve().parent / "assets" / "avatar-sister.png")
AVATAR_YOU = str(Path(__file__).resolve().parent / "assets" / "avatar-you.png")

st.set_page_config(
    page_title="风之邮便局 · 跟职场老姐姐聊聊吧",
    page_icon="🕊️",
    layout="centered",
)

ui_theme.inject_css()

# ---------------------------------------------------------------- 访问口令
if APP_PASSWORD and not st.session_state.get("auth_ok"):
    st.markdown(
        """
        <div class="gate-wrap">
          <div class="gate-mark" aria-hidden="true">✉</div>
          <h1>风之邮便局</h1>
          <p>内测中。请输入邀请人给你的口令，推门进来坐坐。</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    with st.container(key="gate"):
        with st.form("gate_form"):
            pwd = st.text_input(
                "访问口令",
                type="password",
                label_visibility="collapsed",
                placeholder="访问口令",
            )
            submitted = st.form_submit_button("推门进去", use_container_width=True)

        if submitted:
            if pwd.strip() == APP_PASSWORD:
                st.session_state.auth_ok = True
                st.session_state.gate_error = ""
                st.rerun()
            else:
                st.session_state.gate_error = "口令不对，再试一次。"

        if st.session_state.get("gate_error"):
            st.error(st.session_state.gate_error)

    st.markdown(
        '<p class="gate-foot">口令只用于内测访问，不会被保存。<br>'
        "页面里的回答由 AI 生成，不是真人回复。</p>",
        unsafe_allow_html=True,
    )
    st.stop()

# ---------------------------------------------------------------- 开场动画
# 只在本次会话第一次进入主页面时播放；后续聊天、点卡片、调设置都不会重播。
if not st.session_state.get("played_intro"):
    st.session_state.played_intro = True
    ui_theme.render_intro()

# ---------------------------------------------------------------- 缓存
@st.cache_resource(show_spinner=False)
def _collection():
    return rag_core.get_collection()


# ---------------------------------------------------------------- 状态
if "messages" not in st.session_state:
    st.session_state.messages = []
if "top_k" not in st.session_state:
    st.session_state.top_k = 3

# 点示例明信片或输入框提交后，把问题放进队列，重跑一次再统一处理
question = st.session_state.pop("pending_q", None)

if question:
    st.session_state.messages.append({"role": "user", "content": question})

# ---------------------------------------------------------------- 页头 / 首屏
ui_theme.render_head()
ui_theme.render_hero()

# ---------------------------------------------------------------- 示例明信片
ui_theme.render_section_head(
    "postcards",
    "先挑一张明信片",
    "不知道从哪说起？点一句最像你的，老姐姐顺着这句往下聊。",
    stamp="示例",
)

CARDS = [
    ("领导关系", "领导总否定我，是我真不行，还是他在打压？"),
    ("同事边界", "同事总把活推给我，怎么拒绝又不撕破脸？"),
    ("自我怀疑", "干了三年没起色，该不该跳槽？"),
]

cols = st.columns(3, gap="medium")
for i, (tag, prompt) in enumerate(CARDS):
    with cols[i]:
        with st.container(key=f"pc{i}"):
            st.markdown(f'<div class="pc-tag">{tag}</div>', unsafe_allow_html=True)
            if st.button(prompt, key=f"prompt_{i}", use_container_width=True):
                st.session_state.pending_q = prompt
                st.rerun()

# ---------------------------------------------------------------- 对话
asked = sum(1 for m in st.session_state.messages if m["role"] == "user")
ui_theme.render_section_head(
    "letters",
    "风里的回信",
    "你写一句，老姐姐回一封。说得越具体，回得越有用。",
    count=asked,
)

if not st.session_state.messages:
    ui_theme.render_welcome()

for msg in st.session_state.messages:
    avatar = AVATAR_SISTER if msg["role"] == "assistant" else AVATAR_YOU
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(f'<span data-role="{msg["role"]}"></span>', unsafe_allow_html=True)
        st.markdown(msg["content"])

if question:
    with st.chat_message("assistant", avatar=AVATAR_SISTER):
        st.markdown('<span data-role="assistant"></span>', unsafe_allow_html=True)
        status = st.empty()
        status.markdown('<div class="thinking">正在翻旧信…</div>', unsafe_allow_html=True)
        answer = ""
        try:
            hits = rag_core.retrieve(question, k=st.session_state.top_k)
            history = [
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages[:-1]
            ]
            msgs = rag_core.build_messages(question, hits, history)
            answer = st.write_stream(rag_core.stream_answer(msgs))
            status.empty()
        except Exception as e:  # noqa: BLE001
            status.empty()
            st.error("风有点大，回信没寄出去。请稍后再试一次。")
            print(f"[answer error] {e}", file=sys.stderr)

    if answer:
        st.session_state.messages.append({"role": "assistant", "content": answer})

# ---------------------------------------------------------------- 写信（内联输入框）
with st.container(key="composer"):
    typed = st.chat_input("把卡在心里的话写下来…")
    if typed:
        st.session_state.pending_q = typed.strip()
        st.rerun()

# ---------------------------------------------------------------- 行囊 / 设置
with st.container(key="bag"):
    with st.expander("🎒 行囊 · 每次带几段经验", expanded=False):
        top_k = st.slider(
            "参考经验段数",
            1,
            5,
            key="top_k",
            help="段数越多，能参考的旧信越多，但回答也会慢一点。",
        )
        st.caption(f"这次带上 {top_k} 段旧信上路。段数越多，视角越广，也越慢。")
        if st.button("🧹 清空对话", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
        st.caption("设置只影响下一次提问；对话只保存在当前浏览器会话。")

# ---------------------------------------------------------------- 页脚
ui_theme.render_footer()
