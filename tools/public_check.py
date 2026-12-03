# -*- coding: utf-8 -*-
"""公网链接验收：口令门 → 示例提问 → 回答，并检查横向溢出。

用法：
    python tools/public_check.py https://xxx.tunnelmole.net
"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

CHROME = Path(r"D:\playwright-browsers\chromium-1255\chrome-win64\chrome.exe")
PASSWORD = "laojiejie2026"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        raise SystemExit("请把公网地址作为第一个参数传入")
    url = sys.argv[1]

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=str(CHROME))
        page = browser.new_context(viewport={"width": 1440, "height": 1000}).new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=180_000)

        # Serveo 之类会有提示页；tunnelmole 通常没有。
        btn = page.get_by_role("button", name="Continue to Site")
        if btn.count():
            btn.click()
            page.wait_for_timeout(2500)
            print("warning page passed")

        page.wait_for_selector('input[type="password"]', timeout=180_000)
        print("gate title:", page.title())
        page.fill('input[type="password"]', PASSWORD)
        page.press('input[type="password"]', "Enter")
        page.wait_for_selector('[data-testid="stChatInput"]', timeout=180_000)
        page.wait_for_timeout(1500)
        print("logged in")

        page.locator('[data-testid="stButton"] button').first.click()
        page.wait_for_function(
            """() => {
              const input = document.querySelector('[data-testid="stChatInput"]');
              const thinking = document.querySelector('.thinking');
              const nodes = [...document.querySelectorAll('[data-testid="stChatMessageContent"]')];
              return input && !thinking && nodes.length >= 2 && nodes[1].innerText.length > 80;
            }""",
            timeout=240_000,
        )
        page.wait_for_timeout(600)
        info = page.evaluate(
            """() => ({
              messages: document.querySelectorAll('[data-testid="stChatMessage"]').length,
              user: document.querySelector('[data-role="user"]')?.closest('[data-testid="stChatMessage"]')?.innerText.slice(0, 40),
              answer: document.querySelectorAll('[data-testid="stChatMessageContent"]')[1]?.innerText.slice(0, 60),
              overflow: document.documentElement.scrollWidth > window.innerWidth + 2,
              font: getComputedStyle(document.body).fontFamily,
            })"""
        )
        print("result:", info)
        browser.close()


if __name__ == "__main__":
    main()
