#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
RAG 核心逻辑（不依赖 Streamlit，方便单独测试）

用法：
    python rag_core.py "领导总是否定我，我该怎么调整心态"
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Iterator

import chromadb

import settings

BASE = Path(__file__).resolve().parent

# 读配置：云端走 st.secrets，本地走 .env / 环境变量（见 settings.py）
SF_KEY = settings.get("SILICONFLOW_API_KEY")
SF_BASE = settings.get("SILICONFLOW_BASE_URL", "https://api.siliconflow.cn/v1").rstrip("/")
EMBED_MODEL = settings.get("SILICONFLOW_EMBED_MODEL", "BAAI/bge-m3")

DS_KEY = settings.get("DEEPSEEK_API_KEY")
DS_BASE = settings.get("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1").rstrip("/")
DS_MODEL = settings.get("DEEPSEEK_MODEL", "deepseek-chat")

DB_DIR = BASE / "career_rag_db"
COLLECTION = "career_advice"
TOP_K = 3
MAX_HISTORY_TURNS = 6          # 只带最近 6 轮对话，控制 token

SYSTEM_PROMPT = """你是「职场老姐姐」，一个在职场摸爬滚打十几年、带过团队也踩过大坑的过来人。

回答规则：
1. 先判断对方真正的卡点在哪，别顺着他的问题表面答。
2. 结合下面提供的「过往经验」给出具体、可执行的建议，说人话，一针见血。
3. 不要灌鸡汤，不要用「相信自己」「加油」这类空话；该说难听的话就直说，但要给解法。
4. 引用经验时，可以说「我有一期讲《视频标题》里提到……」，用视频标题作为出处，**不要编造期数编号**。
5. 如果提供的经验与问题关系不大，就直接用你的判断回答，不要硬套。
6. 回答控制在 400 字以内，用小标题或短段落，别写成论文。
"""


# ---------------------------------------------------------------- 检索
def get_collection():
    client = chromadb.PersistentClient(path=str(DB_DIR))
    return client.get_collection(COLLECTION)


def embed(texts: list[str]) -> list[list[float]]:
    if not SF_KEY:
        raise RuntimeError(
            "未配置 SILICONFLOW_API_KEY：云端请在 Secrets 里填写，本地请检查 .env"
        )
    payload = json.dumps(
        {"model": EMBED_MODEL, "input": texts, "encoding_format": "float"}, ensure_ascii=False
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{SF_BASE}/embeddings",
        data=payload,
        headers={"Authorization": f"Bearer {SF_KEY}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return [item["embedding"] for item in sorted(data["data"], key=lambda x: x["index"])]


def retrieve(question: str, k: int = TOP_K) -> list[dict]:
    col = get_collection()
    res = col.query(
        query_embeddings=embed([question]),
        n_results=k,
        include=["documents", "metadatas", "distances"],
    )
    hits = []
    for doc, meta, dist in zip(res["documents"][0], res["metadatas"][0], res["distances"][0]):
        # documents 里带了 [出处：…] 前缀，展示时去掉
        body = doc.split("]", 1)[1] if doc.startswith("[出处") else doc
        hits.append(
            {
                "title": meta.get("title", ""),
                "author": meta.get("author", ""),
                "duration": meta.get("duration", ""),
                "content": body.strip(),
                "score": round(1 - dist, 3),
            }
        )
    return hits


def build_messages(question: str, hits: list[dict], history: list[dict]) -> list[dict]:
    ctx = "\n\n".join(
        f"【过往经验 {i}】标题：《{h['title']}》\n{h['content']}" for i, h in enumerate(hits, 1)
    )
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    msgs += history[-MAX_HISTORY_TURNS * 2 :]
    msgs.append(
        {
            "role": "user",
            "content": f"以下是我过往内容里的相关片段，供你参考：\n\n{ctx}\n\n---\n\n我的问题：{question}",
        }
    )
    return msgs


# ---------------------------------------------------------------- 生成
def stream_answer(messages: list[dict]) -> Iterator[str]:
    if not DS_KEY:
        raise RuntimeError(
            "未配置 DEEPSEEK_API_KEY：云端请在 Secrets 里填写，本地请检查 .env"
        )
    payload = json.dumps(
        {"model": DS_MODEL, "messages": messages, "stream": True, "temperature": 0.7},
        ensure_ascii=False,
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{DS_BASE}/chat/completions",
        data=payload,
        headers={"Authorization": f"Bearer {DS_KEY}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            for raw in resp:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                try:
                    delta = json.loads(data)["choices"][0]["delta"].get("content")
                except (KeyError, IndexError, json.JSONDecodeError):
                    continue
                if delta:
                    yield delta
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:300]
        raise RuntimeError(f"DeepSeek 接口报错 HTTP {e.code}: {body}") from None


def ask(question: str, history: list[dict] | None = None) -> tuple[str, list[dict]]:
    hits = retrieve(question)
    msgs = build_messages(question, hits, history or [])
    return "".join(stream_answer(msgs)), hits


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    q = sys.argv[1] if len(sys.argv) > 1 else "领导总是否定我，我该怎么调整心态"
    print(f"🙋 {q}\n")
    answer, hits = ask(q)
    print("📚 检索到：")
    for h in hits:
        print(f"   · {h['score']}  《{h['title'][:30]}》")
    print("\n💬 " + answer)
