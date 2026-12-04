#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
第二阶段：向量化 + 建库

输入：career-rag/clean_chunks.jsonl
输出：career-rag/career_rag_db/（ChromaDB 持久化目录）

用法：
    python 02_build_db.py            # 增量写入（已存在的 id 会跳过）
    python 02_build_db.py --reset    # 清空重建
    python 02_build_db.py --test "怎么跟领导提加薪"
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import chromadb

import settings

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(__file__).resolve().parent

# 读配置：云端走 st.secrets，本地走 .env / 环境变量（见 settings.py）
API_KEY = settings.get("SILICONFLOW_API_KEY")
BASE_URL = settings.get("SILICONFLOW_BASE_URL", "https://api.siliconflow.cn/v1").rstrip("/")
MODEL = settings.get("SILICONFLOW_EMBED_MODEL", "BAAI/bge-m3")

CHUNKS_FILE = BASE / "clean_chunks.jsonl"
DB_DIR = BASE / "career_rag_db"
COLLECTION = "career_advice"
BATCH = 16
DIM = 1024          # BAAI/bge-m3 输出维度


def embed(texts: list[str]) -> list[list[float]]:
    """调用硅基流动 embeddings 接口，失败自动重试 4 次"""
    payload = json.dumps(
        {"model": MODEL, "input": texts, "encoding_format": "float"}, ensure_ascii=False
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{BASE_URL}/embeddings",
        data=payload,
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        method="POST",
    )
    last = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return [item["embedding"] for item in sorted(data["data"], key=lambda x: x["index"])]
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:300]
            last = f"HTTP {e.code}: {body}"
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(last) from None
        except Exception as e:                      # 网络抖动
            last = str(e)
            time.sleep(2 ** attempt)
    raise RuntimeError(f"向量化失败：{last}")


def load_chunks() -> list[dict]:
    rows = []
    with CHUNKS_FILE.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--reset", action="store_true", help="删除已有 collection 后重建")
    ap.add_argument("--test", default="", help="建库后跑一次检索验证")
    args = ap.parse_args()

    if not API_KEY:
        sys.exit("缺少 SILICONFLOW_API_KEY：云端请配置 Secrets，本地请检查 .env")

    rows = load_chunks()
    print(f"📥 读取切片 {len(rows)} 条")

    client = chromadb.PersistentClient(path=str(DB_DIR))
    if args.reset:
        try:
            client.delete_collection(COLLECTION)
            print("🗑  已删除旧 collection")
        except Exception:
            pass

    col = client.get_or_create_collection(
        name=COLLECTION, metadata={"hnsw:space": "cosine", "model": MODEL}
    )
    existing = set(col.get(include=[])["ids"])
    todo = [r for r in rows if r["id"] not in existing]
    print(f"🧮 待向量化 {len(todo)} 条（已有 {len(existing)} 条）")

    done = 0
    for i in range(0, len(todo), BATCH):
        batch = todo[i : i + BATCH]
        vectors = embed([r["text"] for r in batch])
        col.add(
            ids=[r["id"] for r in batch],
            embeddings=vectors,
            documents=[r["text"] for r in batch],
            metadatas=[
                {
                    "source_index": r["source_index"],
                    "source_label": r["source_label"],
                    "title": r["title"][:80],
                    "author": r["author"],
                    "duration": r["duration"],
                    "chunk_index": r["chunk_index"],
                }
                for r in batch
            ],
        )
        done += len(batch)
        print(f"   ✅ {done}/{len(todo)}")

    total = col.count()
    print(f"\n📦 数据库：{DB_DIR}")
    print(f"   collection：{COLLECTION}，共 {total} 条向量")

    if args.test:
        qv = embed([args.test])[0]
        res = col.query(query_embeddings=[qv], n_results=3, include=["documents", "metadatas", "distances"])
        print(f"\n🔍 测试检索：{args.test}")
        for rank, (doc, meta, dist) in enumerate(
            zip(res["documents"][0], res["metadatas"][0], res["distances"][0]), 1
        ):
            print(f"\n  [{rank}] 相似度 {1 - dist:.3f}  {meta['source_label']}《{meta['title'][:20]}》")
            print("      " + doc[:120].replace("\n", " "))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
