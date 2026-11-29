#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
第三阶段：带 RAG 的聊天网页（Streamlit）

启动：
    streamlit run app.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

import rag_core

APP_PASSWORD = os.getenv("APP_PASSWORD", "").strip()

st.set_page_config(page_title="跟职场老姐姐聊聊吧", page_icon="☕", layout="centered")

# ---------------------------------------------------------------- 样式
st.markdown(
    """
    <style>
      .block-container { max-width: 780px; padding-top: 2.2rem; }
      .hero { text-align: center; margin-bottom: 1.2rem; }
      .hero h1 { font-size: 1.9rem; margin-bottom: .3rem; letter-spacing: .5px; }
      .hero p  { color: #7a7a7a; font-size: .92rem; margin: 0; }
      .stChatMessage { border-radius: 14px; }
      [data-testid="stSidebar"] { background: #faf9f7; }
      .src { font-size: .82rem; color: #666; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- 访问口令
if APP_PASSWORD and not st.session_state.get("auth_ok"):
    st.markdown(
        """
        <div class="hero">
          <h1>跟职场老姐姐聊聊吧</h1>
          <p>内测中 · 请输入访问口令</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    pwd = st.text_input("访问口令", type="password", label_visibility="collapsed", placeholder="访问口令")
    if pwd:
        if pwd.strip() == APP_PASSWORD:
            st.session_state.auth_ok = True
            st.rerun()
        else:
            st.error("口令不对，再试一次")
    st.stop()

# ---------------------------------------------------------------- 缓存
@st.cache_resource(show_spinner=False)
def _collection():
    return rag_core.get_collection()


# ---------------------------------------------------------------- 侧边栏
with st.sidebar:
    st.markdown("### ☕ 设置")
    top_k = st.slider("每次参考几段经验", 1, 5, 3)
    show_src = st.checkbox("显示参考原文", value=False)
    st.divider()
    st.caption("模型：DeepSeek · 向量：BAAI/bge-m3 · 本地库：191 条")
    if st.button("🧹 清空对话", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
    st.divider()
    st.caption("这里的话都来自真实踩坑经验，不保证对，但保证不是鸡汤。")

# ---------------------------------------------------------------- 主体
st.markdown(
    """
    <div class="hero">
      <h1>跟职场老姐姐聊聊吧</h1>
      <p>不灌鸡汤，只讲我踩过的坑 · 聊聊你现在的卡点</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if "messages" not in st.session_state:
    st.session_state.messages = []

# 开场引导
if not st.session_state.messages:
    with st.chat_message("assistant", avatar="☕"):
        st.markdown(
            "来了啊。\n\n"
            "别客气，直接说事儿——**是领导让你难受了，还是同事、还是你自己心里那关过不去？**\n\n"
            "比如可以这样问我：\n"
            "- 领导总否定我，是我真不行还是他在打压？\n"
            "- 想跟大领导搭上话，又怕被说谄媚，怎么办？\n"
            "- 干了三年没起色，该不该跳槽？"
        )

# 历史消息
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="☕" if msg["role"] == "assistant" else "🙋"):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("hits"):
            with st.expander(f"📚 这次参考了 {len(msg['hits'])} 段经验"):
                for h in msg["hits"]:
                    st.markdown(f"**《{h['title']}》** · 相似度 {h['score']}")
                    if show_src:
                        st.caption(h["content"][:300] + ("…" if len(h["content"]) > 300 else ""))

# ---------------------------------------------------------------- 输入
question = st.chat_input("说说你现在卡在哪儿…")

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user", avatar="🙋"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="☕"):
        try:
            with st.spinner("翻翻以前的稿子…"):
                hits = rag_core.retrieve(question, k=top_k)
                history = [
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.messages[:-1]
                ]
                msgs = rag_core.build_messages(question, hits, history)
            answer = st.write_stream(rag_core.stream_answer(msgs))
        except Exception as e:                     # noqa: BLE001
            st.error(f"出错了：{e}")
            answer, hits = "", []

        if hits:
            with st.expander(f"📚 这次参考了 {len(hits)} 段经验"):
                for h in hits:
                    st.markdown(f"**《{h['title']}》** · 相似度 {h['score']}")
                    if show_src:
                        st.caption(h["content"][:300] + ("…" if len(h["content"]) > 300 else ""))

    st.session_state.messages.append({"role": "assistant", "content": answer, "hits": hits})
