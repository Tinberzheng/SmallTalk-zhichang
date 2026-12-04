#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
第一阶段：数据清洗 + 切片

输入：wechat-batch/results.json（190 条视频转写稿，与 career-rag 同级目录）
输出：career-rag/clean_chunks.jsonl

两个路径都可以用 --src / --out 覆盖，不依赖任何本机绝对路径。

用法：
    python 01_clean_chunk.py            # 正常生成
    python 01_clean_chunk.py --dry-run  # 只看清洗前后对比，不写文件
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter

sys.stdout.reconfigure(encoding="utf-8")

# ---------------------------------------------------------------- 路径
# 以本文件所在目录为基准，保证换机器 / 上云后路径依然成立
BASE = Path(__file__).resolve().parent
SRC = BASE.parent / "wechat-batch" / "results.json"
OUT_DIR = BASE
OUT_FILE = OUT_DIR / "clean_chunks.jsonl"

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 100

# ---------------------------------------------------------------- 清洗规则
# 纯语气词：只在「句首 + 逗号」或「逗号 + 逗号」这类明显是填充的位置删除，
# 避免误伤「就是」「然后」在正文里的正常用法
FILLERS = r"(?:嗯+|呃+|啊|哎|哎呀|诶|那个|然后呢|就是说|所以说)"

RE_LEAD_FILLER = re.compile(rf"^\s*{FILLERS}[，,、]\s*")
RE_MID_FILLER = re.compile(rf"[，,]\s*{FILLERS}[，,、]\s*")
# 句号后面的语气词开头："。啊，体力非常重要" → "。体力非常重要"
RE_SENT_FILLER = re.compile(r"([。！？；])\s*(?:嗯+|呃+|啊|哎|诶|哎呀|那个|就是说|所以说|然后呢|然后|就是)[，,、]\s*")
# 句尾语气助词："一个人啊，" → "一个人，"
RE_PARTICLE = re.compile(r"(?<=[\u4e00-\u9fff])[啊呀呢吧嘛](?=[，。！？])")
# 紧贴实词后的语气词："一些呃，好像" / "标尺的话，嗯。你"
RE_INLINE_PARTICLE = re.compile(r"(?<=[\u4e00-\u9fff])(?:呃+|嗯+|哦|噢)(?=[，,。！？])")
RE_TAIL_TAG = re.compile(r"[，,]\s*(?:你知道吧|你懂吧|你懂吗|对吧|是吧|对不对|好不好|知道吗)[。！？]?")
RE_MULTI_PUNCT = [
    (re.compile(r"[，,]{2,}"), "，"),
    (re.compile(r"[。.]{2,}"), "。"),
    (re.compile(r"[！!]{2,}"), "！"),
    (re.compile(r"[？?]{2,}"), "？"),
    (re.compile(r"[、]{2,}"), "、"),
]
RE_REPEAT_CHAR = re.compile(r"(.)\1{2,}")          # 我我我 → 我
RE_SPACES = re.compile(r"[ \t\u3000]+")
RE_EMPTY_PAREN = re.compile(r"[（(]\s*[）)]")
# 无意义过场话（整句命中就删）
BOILERPLATE = [
    re.compile(r"^(大家好|哈喽|hello)[^。！？]{0,20}[。！？]?$", re.I),
    re.compile(r"^(欢迎|记得)(点赞|关注|转发|收藏)[^。！？]{0,20}[。！？]?$"),
    re.compile(r"^(我们|那)?(下期|下个视频|今天就)(见|聊到这里|到这里)[^。！？]{0,10}[。！？]?$"),
    re.compile(r"^[^\u4e00-\u9fff]{0,6}$"),      # 纯符号/表情
]


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？；!?;])", text)
    return [p for p in parts if p.strip()]


def clean_paragraph(para: str) -> str:
    s = para.strip()
    if not s:
        return ""

    # 1) 反复剥离开头的语气词（"嗯，那个，我觉得…"）
    for _ in range(4):
        new = RE_LEAD_FILLER.sub("", s)
        if new == s:
            break
        s = new

    # 2) 句中夹着的语气词
    s = RE_MID_FILLER.sub("，", s)
    # 2.1) 紧贴实词的语气词（"就是呃，" → "就是，"），必须先做，否则下面的规则匹配不到
    s = RE_INLINE_PARTICLE.sub("", s)
    # 2.2) 句尾口头禅（"对吧""是吧"），必须在语气助词之前
    s = RE_TAIL_TAG.sub("。", s)
    # 2.3) 句首语气词（句号后）
    s = RE_SENT_FILLER.sub(r"\1", s)
    # 2.4) 句尾语气助词
    s = RE_PARTICLE.sub("", s)
    # 4) 重复标点 / 重复字 / 多余空格
    for pat, rep in RE_MULTI_PUNCT:
        s = pat.sub(rep, s)
    s = RE_REPEAT_CHAR.sub(r"\1", s)
    s = RE_SPACES.sub("", s)
    s = RE_EMPTY_PAREN.sub("", s)

    # 5) 去掉相邻重复句（口播稿里很常见）
    sentences = split_sentences(s)
    deduped: list[str] = []
    for sent in sentences:
        if deduped and sent.strip() == deduped[-1].strip():
            continue
        deduped.append(sent)
    s = "".join(deduped)

    # 6) 过场话整句丢弃
    if any(p.match(s) for p in BOILERPLATE):
        return ""

    s = s.strip("，、；; ")
    if len(s) < 4:
        return ""
    if not s.endswith(("。", "！", "？", "…")):
        s += "。"
    return s


def clean_document(body: str) -> str:
    paras = [clean_paragraph(p) for p in re.split(r"\n+", body)]
    paras = [p for p in paras if p]
    # 段内合并：太短的段（<20 字）并到上一段，避免切片时出现碎片
    merged: list[str] = []
    for p in paras:
        if merged and len(p) < 20:
            merged[-1] = merged[-1] + p
        else:
            merged.append(p)
    return "\n\n".join(merged)


def ensure_overlap(pieces: list[str], overlap: int) -> list[str]:
    """langchain 在段落级分隔符处切分时不会真的产生 overlap（整段被弹出），
    这里补一次：把上一块的结尾（从句子边界起）接到本块开头，保证上下文连续"""
    if overlap <= 0:
        return pieces
    out: list[str] = []
    for i, p in enumerate(pieces):
        if i > 0:
            tail = pieces[i - 1][-overlap:]
            m = re.search(r"[。！？；\n]", tail)
            if m:
                tail = tail[m.end():]
            tail = tail.strip()
            if tail and not p.startswith(tail[:20]):
                p = tail + p
        out.append(p)
    return out


def merge_small_tail(pieces: list[str], min_len: int = 200, max_len: int = 1200) -> list[str]:
    """把过短的切片（多为段落尾巴）并进上一块，避免检索到只有半句话的碎片"""
    out: list[str] = []
    for p in pieces:
        if out and len(p) < min_len and len(out[-1]) + len(p) <= max_len:
            out[-1] = out[-1] + p
        else:
            out.append(p)
    return out


def build_prefix(rec: dict) -> str:
    title = (rec.get("title") or rec.get("short_title") or "").strip()
    title = re.sub(r"[#＃].*$", "", title).strip()   # 去掉话题标签
    title = title[:24]
    label = f"第{rec['index']:02d}期视频"
    return f"[出处：{label}《{title}》]" if title else f"[出处：{label}]"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="只打印对比，不写文件")
    ap.add_argument("--src", default=str(SRC))
    ap.add_argument("--out", default=str(OUT_FILE))
    ap.add_argument("--size", type=int, default=CHUNK_SIZE)
    ap.add_argument("--overlap", type=int, default=CHUNK_OVERLAP)
    args = ap.parse_args()

    records = json.loads(Path(args.src).read_text(encoding="utf-8"))
    records = [r for r in records if r.get("status") == "ok" and r.get("body")]
    print(f"📥 读取 {len(records)} 条文案")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=args.size,
        chunk_overlap=args.overlap,
        length_function=len,
        separators=["\n\n", "\n", "。", "！", "？", "；", "，", ""],
        keep_separator=True,
    )

    chunks: list[dict] = []
    before_chars = after_chars = 0
    samples: list[tuple[str, str]] = []

    for rec in sorted(records, key=lambda x: x["index"]):
        raw = rec["body"]
        before_chars += len(raw)
        cleaned = clean_document(raw)
        after_chars += len(cleaned)
        if len(samples) < 3:
            samples.append((raw, cleaned))

        if not cleaned:
            continue

        prefix = build_prefix(rec)
        pieces = [p.strip() for p in splitter.split_text(cleaned)]
        pieces = ensure_overlap(pieces, args.overlap)
        pieces = merge_small_tail(pieces)
        for i, piece in enumerate(pieces):
            if len(piece) < 30:          # 丢掉切片残渣
                continue
            chunks.append(
                {
                    "id": f"v{rec['index']:03d}_c{i:02d}",
                    "text": f"{prefix}{piece}",
                    "content": piece,
                    "source_index": rec["index"],
                    "source_label": f"第{rec['index']:02d}期视频",
                    "title": re.sub(r"[#＃].*$", "", rec.get("title") or "").strip(),
                    "author": rec.get("author") or "",
                    "duration": rec.get("duration_text") or "",
                    "chunk_index": i,
                    "chunk_chars": len(piece),
                }
            )

    # ------------------------------------------------------------ 报告
    print("\n" + "=" * 60)
    print("清洗效果")
    print("=" * 60)
    print(f"字符数：{before_chars} → {after_chars}（减少 {before_chars - after_chars}，"
          f"{(before_chars - after_chars) / before_chars * 100:.1f}%）")
    print(f"切片数：{len(chunks)}，平均 {sum(c['chunk_chars'] for c in chunks) / max(len(chunks), 1):.0f} 字")
    lens = [c["chunk_chars"] for c in chunks]
    print(f"切片长度：最短 {min(lens)}，最长 {max(lens)}")
    print(f"覆盖视频：{len({c['source_index'] for c in chunks})} 条")

    if samples:
        print("\n" + "-" * 60)
        print("样例对比（原文 → 清洗后）")
        print("-" * 60)
        for raw, cleaned in samples[:2]:
            print("\n【原文】", raw[:180].replace("\n", " "))
            print("【清洗】", cleaned[:180].replace("\n", " "))
        print("\n【切片样例】", chunks[0]["text"][:200])

    if args.dry_run:
        print("\n--dry-run 结束，未写入文件")
        return 0

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    print(f"\n💾 已写入：{out}")
    print(f"   共 {len(chunks)} 行")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
