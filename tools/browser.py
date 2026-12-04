# -*- coding: utf-8 -*-
"""Playwright 启动辅助。

优先使用环境变量 CHROME_PATH 指定的浏览器；否则尝试本机常见的 Playwright 安装目录；
都不存在时交给 Playwright 自带的 Chromium，避免把某台机器的绝对路径写死在代码里。
"""

from __future__ import annotations

import os
from pathlib import Path

_CANDIDATES = [
    os.getenv("CHROME_PATH", ""),
    r"D:\playwright-browsers\chromium-1255\chrome-win64\chrome.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]


def chrome_path() -> str | None:
    for path in _CANDIDATES:
        if path and Path(path).exists():
            return str(path)
    return None


def launch(p, headless: bool = True):
    """用可用的 Chromium 启动浏览器；找不到自定义路径就用 Playwright 默认浏览器。"""
    return p.chromium.launch(headless=headless, executable_path=chrome_path())
