# 职场老姐姐 · RAG 内测版 v1.0.1

把 190 条视频/播客文案变成可对话的「职场与个人发展 AI 导师」。

## 目录结构

```
career-rag/
├── 01_clean_chunk.py      # 阶段一：清洗 + 切片 → clean_chunks.jsonl
├── 02_build_db.py         # 阶段二：向量化 → career_rag_db/
├── rag_core.py            # 检索 + Prompt + DeepSeek 生成
├── app.py                 # 阶段三：Streamlit 网页
├── start.bat              # 一键启动（网页 + 公网隧道）
├── requirements.txt
├── .env                   # 密钥与口令（不进 git）
├── clean_chunks.jsonl     # 191 个切片
└── career_rag_db/         # ChromaDB 持久化目录
```

## 启动

```bat
start.bat          :: 网页 + Cloudflare 隧道（推荐，无提示页）
start-serveo.bat   :: 网页 + Serveo 隧道（备用，访问者需点一次提示页）
```

或手动：

```bash
python -m streamlit run app.py --server.port 8501
tools\cloudflared.exe tunnel --url http://localhost:8501
```

## 数据更新流程

```bash
# 1. 新的转写稿进入 wechat-batch/results.json 后
python 01_clean_chunk.py
python 02_build_db.py --reset
# 2. 重启网页
```

## 环境变量（.env）

| 变量 | 说明 |
|---|---|
| `SILICONFLOW_API_KEY` | 硅基流动，用于 bge-m3 向量化 |
| `SILICONFLOW_EMBED_MODEL` | 默认 `BAAI/bge-m3` |
| `DEEPSEEK_API_KEY` | DeepSeek，用于生成回答 |
| `DEEPSEEK_MODEL` | 默认 `deepseek-chat` |
| `APP_PASSWORD` | 访问口令；留空则无需口令（公网暴露时务必设置） |

## 参数调整

| 位置 | 参数 | 默认 |
|---|---|---|
| `01_clean_chunk.py` | `CHUNK_SIZE` / `CHUNK_OVERLAP` | 1000 / 100 |
| `rag_core.py` | `TOP_K` | 3（侧边栏可调 1–5） |
| `rag_core.py` | `MAX_HISTORY_TURNS` | 6 |
| `rag_core.py` | `SYSTEM_PROMPT` | 见文件 |

## 注意事项

- 公网隧道是 Cloudflare Quick Tunnel：**免费、无需账号，但重启后地址会变**，且没有 SLA，适合内测。
- 长期对外使用建议换成固定域名（Cloudflare Named Tunnel）或部署到 Streamlit Cloud / 云服务器。
- 检索到的片段只作为背景知识喂给模型，不在网页上展示（相似度、来源列表均已移除）。
- 每条回答由模型自然引出参考内容，不含期数编号（期数为整理编号，与实际更新顺序不一致）。
- 成本：每次提问 ≈ 1 次 bge-m3 向量化（几乎免费）+ 1 次 DeepSeek 调用（约 ¥0.001–0.003）。
