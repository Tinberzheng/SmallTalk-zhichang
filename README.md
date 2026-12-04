# 职场老姐姐 · RAG 内测版 v1.3.0

把 190 条视频/播客文案变成可对话的「职场与个人发展 AI 导师」。

当前界面为「风之邮便局」视觉：天空蓝与草木绿做氛围，奶油纸面承载信息，少量暖红强调操作。

## 目录结构

```
career-rag/
├── 01_clean_chunk.py      # 阶段一：清洗 + 切片 → clean_chunks.jsonl
├── 02_build_db.py         # 阶段二：向量化 → career_rag_db/
├── rag_core.py            # 检索 + Prompt + DeepSeek 生成
├── app.py                 # 阶段三：Streamlit 网页
├── settings.py            # 配置读取：st.secrets → .env → 环境变量
├── ui_theme.py            # 界面样式、原创 hero SVG、页头/页脚片段
├── assets/                # 本地生成的头像（姐 / 你）
├── tools/                 # 截图、交互验收脚本
├── screenshots/           # 桌面 / 平板 / 手机验收截图
├── .streamlit/            # secrets.toml.example（真正的 secrets.toml 不进 git）
├── start.bat              # 一键启动（网页 + 公网隧道）
├── requirements.txt       # 云端运行时依赖
├── requirements-dev.txt   # 本地验收工具依赖（Playwright / Pillow）
├── .env                   # 本地密钥与口令（不进 git）
├── clean_chunks.jsonl     # 191 个切片
└── career_rag_db/         # ChromaDB 持久化目录（需随仓库一起提交）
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

## 界面说明

- **首屏**：原创 SVG 插画（蓝天、草坡、红色邮筒、纸飞机）+ 一句主文案 + 「先挑一张明信片」入口，手机端文字在前、插画在后。
- **三张示例明信片**：领导关系、同事边界、自我怀疑。点一下就开始对话，也可以直接在下方输入框写。
- **回信区**：用户消息用天蓝纸面，老姐姐回信用奶油纸面；头像为本地生成的 PNG（`姐` / `你`），不依赖 emoji 字体。
- **写信框**：内联在回信区下方，回答后仍可见；空输入不会提交，Enter 发送。
- **行囊**：折叠面板里可调参考段数（1–5）、清空对话。设置只影响下一次提问。
- **口令门**：设置 `APP_PASSWORD` 后先验证口令；口令只用于内测访问，不保存。
- **开场动画**：口令通过后，先用全屏云层遮住主视觉，纸飞机从左下飞向右上，云层同时向四周散开，约 3.6 秒后遮罩淡出、露出首页。动画只在本次会话第一次进入时播放（`st.session_state.played_intro`），之后的聊天、点卡片、调设置都不会重播；`prefers-reduced-motion` 下直接跳过。
- **无障碍**：Tab 顺序可达示例卡与输入框，焦点有 3px 棕色描边；`prefers-reduced-motion` 下关闭过渡、加载呼吸动画和开场动画。

页面不展示检索相似度或参考来源，检索结果只作为模型背景。页面里的「寄信」是比喻，不产生真实投递、预约或交易。

## 截图

`screenshots/` 下为 Playwright + 本机 Chromium 的验收截图：

| 文件 | 内容 |
|---|---|
| `gate-desktop.png` | 口令门（1440px） |
| `desktop-empty.png` | 桌面首屏（1440px） |
| `desktop-answer.png` | 桌面一轮回答，含内联写信框与页脚 |
| `desktop-two-turns.png` | 桌面两轮对话 |
| `tablet-empty.png` | 中间宽度（820px） |
| `mobile-empty.png` | 手机首屏（390px） |
| `mobile-hero.png` / `mobile-answer.png` | 手机首屏与回答 |
| `intro-desktop.png` | 开场动画定格（桌面，云层散开 + 纸飞机） |
| `intro-mobile.png` | 开场动画定格（手机） |

重新生成：

```bash
python tools/ui_check.py        # 三尺寸截图 + 横向溢出检查
python tools/ui_interact.py     # Tab / Enter / 触屏 / 空输入 / 重复操作 / reduced-motion
python tools/ui_intro_check.py  # 开场动画：只播一次、结束后隐藏、rerun 不重播
python tools/public_check.py https://xxx.trycloudflare.com   # 公网链路验收
```

## 数据更新流程

```bash
# 1. 新的转写稿进入 wechat-batch/results.json 后
python 01_clean_chunk.py
python 02_build_db.py --reset
# 2. 重启网页
```

## 环境变量与 Secrets

配置读取顺序：**Streamlit `st.secrets` → 本地 `.env` → 系统环境变量 → 默认值**，统一由 `settings.py` 处理。

| 变量 | 说明 |
|---|---|
| `SILICONFLOW_API_KEY` | 硅基流动，用于 bge-m3 向量化 |
| `SILICONFLOW_BASE_URL` | 默认 `https://api.siliconflow.cn/v1` |
| `SILICONFLOW_EMBED_MODEL` | 默认 `BAAI/bge-m3` |
| `DEEPSEEK_API_KEY` | DeepSeek，用于生成回答 |
| `DEEPSEEK_BASE_URL` | 默认 `https://api.deepseek.com/v1` |
| `DEEPSEEK_MODEL` | 默认 `deepseek-chat` |
| `APP_PASSWORD` | 访问口令；留空则无需口令（公网暴露时务必设置） |

本地开发任选一种：

- 继续用根目录 `.env`（推荐，原有方式不变）；
- 或复制 `.streamlit/secrets.toml.example` 为 `.streamlit/secrets.toml` 并填真实值。

模板里的 `填入你的密钥` 等占位值会被自动忽略，不会覆盖 `.env`。

## 部署到 Streamlit Community Cloud

1. 把仓库推到 GitHub。**确认 `career_rag_db/chroma.sqlite3` 一起提交**（约 4.5 MB），否则云端启动时找不到 collection。
2. 打开 <https://share.streamlit.io> → New app → 选仓库 → Main file path 填 `app.py`。
3. 在 Advanced settings 里选 Python 3.12（或 3.13），不用改启动命令。
4. 部署后进入 App → Settings → Secrets，粘贴下面内容并替换成真实密钥：

```toml
DEEPSEEK_API_KEY = "sk-..."
DEEPSEEK_BASE_URL = "https://api.deepseek.com/v1"
DEEPSEEK_MODEL = "deepseek-chat"

SILICONFLOW_API_KEY = "sk-..."
SILICONFLOW_BASE_URL = "https://api.siliconflow.cn/v1"
SILICONFLOW_EMBED_MODEL = "BAAI/bge-m3"

APP_PASSWORD = "换成你的口令"
```

注意事项：

- `.streamlit/secrets.toml` 已在 `.gitignore` 里，**不要提交真实密钥**；云端只认网页后台的 Secrets。
- `requirements.txt` 只放运行时依赖；`playwright`、`Pillow` 等本地工具依赖在 `requirements-dev.txt`，云端不会安装。
- `tools/cloudflared.exe`（约 53 MB）是本地隧道工具，云端用不到，可自行删除后再推，减小仓库体积。
- 云端文件系统是临时的：对话只存在当前会话，`career_rag_db` 以仓库里的快照为准；更新数据后需重新 `02_build_db.py --reset` 并提交新的 `chroma.sqlite3`。

## 参数调整

| 位置 | 参数 | 默认 |
|---|---|---|
| `01_clean_chunk.py` | `CHUNK_SIZE` / `CHUNK_OVERLAP` | 1000 / 100 |
| `rag_core.py` | `TOP_K` | 3（行囊里可调 1–5） |
| `rag_core.py` | `MAX_HISTORY_TURNS` | 6 |
| `rag_core.py` | `SYSTEM_PROMPT` | 见文件 |

## 界面参考与许可

- 视觉方向参考公开的吉卜力风格示例页面（`heydreamie.com/style-explore`）与 StyleKit 的 Ghibli Style 设计说明；本项目按自身内容重新组织布局与文案，未复制其页面插画或图片。
- 组件设计核对过 [Anime UI](https://github.com/a10x-dev/anime-ui)（固定提交 `39f063956452b8511aae9b1a5a3373f0316fc647`，MIT，Copyright (c) 2023 Anime UI Team）。**本项目是纯 Streamlit，只做原生 HTML/CSS 换肤，没有接入 Anime UI 的 React 组件，也没有新增 React 工程。**
- npm 上的 `anime-ui` 是另一位维护者的不同包；Anime UI 仓库 `package.json` 为 `"private": true`，README 里的 `npm install anime-ui` 不能视为本项目可直接安装。
- `ui_theme.py` 中的 hero SVG 为本项目原创；`assets/avatar-*.png` 由 `tools/make_avatars.py` 用系统字体本地生成。
- 字体使用系统自带的中文无衬线字体（微软雅黑、苹方等）并回退到 `sans-serif`，不分发许可未知的字体或图片。

## 注意事项

- 公网隧道优先用 Cloudflare Quick Tunnel：**免费、无需账号、无提示页，但重启后地址会变**，且没有 SLA，适合内测。
- Cloudflare 的 Quick Tunnel 偶尔会返回 `429: [10000] Tunnelstore request failed`（临时限流）。此时改用 `start-serveo.bat`：地址形如 `https://xxx.serveousercontent.com`，**访问者第一次打开需点一次「Continue to Site」**，之后才能进入口令页。
- Serveo 免费匿名隧道的转发会在数分钟后过期（提示 `Port forwarding ... expired`），只适合临时演示；需要稳定地址时优先等 Cloudflare 恢复，或改用 Cloudflare Named Tunnel / 云服务器。
- 长期对外使用建议换成固定域名（Cloudflare Named Tunnel）或部署到 Streamlit Cloud / 云服务器。
- 检索到的片段只作为背景知识喂给模型，不在网页上展示（相似度、来源列表均已移除）。
- 每条回答由模型自然引出参考内容，不含期数编号（期数为整理编号，与实际更新顺序不一致）。
- 成本：每次提问 ≈ 1 次 bge-m3 向量化（几乎免费）+ 1 次 DeepSeek 调用（约 ¥0.001–0.003）。
- 已验证：Chromium 1440 / 820 / 390 三档无横向滚动，Tab 焦点、Enter 提交、手机触屏、空输入、清空对话、reduced-motion 均正常；开场动画只播一次、结束隐藏、rerun 不重播、手机全屏覆盖；公网经 Cloudflare Quick Tunnel 与 Serveo 均实测可完成「口令 → 示例提问 → 回答」。
- 未验证：真实 iOS / Android 手机、微信内置浏览器、Safari / Firefox，以及真实网络下的 DeepSeek 超时与限流表现；免费隧道的长期稳定性未验证。
