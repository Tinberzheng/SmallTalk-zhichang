# -*- coding: utf-8 -*-
"""统一配置读取：Streamlit secrets → 环境变量 / .env。

优先级说明：
1. Streamlit Community Cloud 上，密钥配置在网页后台的 Secrets 里，运行时通过
   ``st.secrets`` 读取；
2. 本地开发时，沿用原来的 ``.env``（python-dotenv 会加载它）或系统环境变量；
3. 两处都没有时返回默认值，不会因为缺少 secret 文件而抛异常。

这样同一份代码在本地和云端都能跑，且不需要改动任何业务逻辑。
"""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# 本地开发：直接解析 .env 文件，不写回 os.environ。
# 这样即使 Streamlit 把 secrets.toml 的占位值注入环境变量，也不会覆盖本地真实配置。
# 云端没有 .env，字典为空，自然回落到 st.secrets。
try:
    from dotenv import dotenv_values

    _DOTENV = {
        key: value
        for key, value in dotenv_values(BASE_DIR / ".env").items()
        if value is not None
    }
except Exception:  # pragma: no cover - dotenv 缺失时按环境变量处理
    _DOTENV = {}

# 模板里常见的占位值，遇到就当作「没填」，避免把示例文字当成真钥匙。
_PLACEHOLDERS = {
    "",
    "填入你的密钥",
    "your-key-here",
    "sk-xxxxxxxxxxxxxxxx",
    "sk-xxx",
}

# Streamlit 在首次读取 st.secrets 时会把 secrets 写进 os.environ，
# 这会覆盖本地 .env 的值。这里在导入时先留一份快照，保证本地配置不被占位值冲掉。
_ENV_SNAPSHOT = dict(os.environ)


def _clean(value: object) -> str:
    text = "" if value is None else str(value).strip()
    if text in _PLACEHOLDERS or text.startswith("填入") or text.startswith("your-"):
        return ""
    return text


def _secrets():
    """只在 Streamlit 运行时返回 st.secrets，命令行脚本里返回空字典。"""
    try:
        import streamlit as st

        return st.secrets
    except Exception:
        return {}


def get(name: str, default: str = "") -> str:
    """按 secrets → .env → 启动时环境变量 → 默认值 的顺序取配置。"""
    try:
        secrets = _secrets()
        if name in secrets:
            value = _clean(secrets[name])
            if value:
                return value
    except Exception:
        # 没有 secrets.toml / 不在 Streamlit 运行时，直接走本地配置
        pass

    value = _clean(_DOTENV.get(name, ""))
    if value:
        return value

    return _clean(_ENV_SNAPSHOT.get(name, "")) or default
