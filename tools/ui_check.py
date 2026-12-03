# -*- coding: utf-8 -*-
"""用本机 Chromium 渲染 Streamlit 页面，做桌面 / 中间宽度 / 手机截图与溢出检查。"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "screenshots"
OUT.mkdir(exist_ok=True)

CHROME = Path(r"D:\playwright-browsers\chromium-1255\chrome-win64\chrome.exe")
URL = "http://localhost:8501"
PASSWORD = "laojiejie2026"


def wait_intro(page) -> None:
    """等开场动画结束（遮罩隐藏），保证截图拿到的是主页面。"""
    try:
        page.wait_for_function(
            """() => {
              const v = document.querySelector('.intro-veil');
              if (!v) return true;
              const cs = getComputedStyle(v);
              return cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0';
            }""",
            timeout=20_000,
        )
    except Exception:
        pass


def login(page) -> None:
    page.goto(URL, wait_until="domcontentloaded", timeout=60_000)
    page.wait_for_selector('input[type="password"]', timeout=60_000)
    page.fill('input[type="password"]', PASSWORD)
    page.press('input[type="password"]', "Enter")
    page.wait_for_selector('[data-testid="stChatInput"]', timeout=60_000)
    wait_intro(page)
    page.wait_for_timeout(1200)


def shot(page, name: str) -> None:
    """把视口临时拉高到内容高度，截取完整页面，再恢复。

    Streamlit 的滚动发生在其内部容器里，直接截元素会丢掉未进入视口的部分；
    拉高视口可以让布局和固定背景都按真实比例渲染。
    """
    vp = page.viewport_size
    height = page.evaluate(
        """() => {
          const el = document.querySelector('.block-container');
          return Math.ceil((el ? el.getBoundingClientRect().height : document.body.scrollHeight) + 40);
        }"""
    )
    page.set_viewport_size({"width": vp["width"], "height": min(height, 8000)})
    page.wait_for_timeout(350)
    page.evaluate(
        """() => {
          const main = document.querySelector('[data-testid="stMain"]');
          if (main) main.scrollTop = 0;
          window.scrollTo(0, 0);
        }"""
    )
    page.wait_for_timeout(200)
    page.screenshot(path=str(OUT / name), full_page=False, animations="disabled")
    page.set_viewport_size(vp)
    page.wait_for_timeout(200)


def overflow_report(page, name: str) -> dict:
    return page.evaluate(
        """() => {
        const doc = document.documentElement;
        const main = document.querySelector('[data-testid="stMain"]');
        const wide = [...document.querySelectorAll('body *')]
          .filter(el => {
            if (el.closest('.hero')) return false;
            if (el.closest('.intro-veil')) return false;
            const r = el.getBoundingClientRect();
            return r.width > 0 && (r.right > window.innerWidth + 2 || r.left < -2);
          })
          .slice(0, 8)
          .map(el => ({
            tag: el.tagName,
            cls: (el.className || '').toString().slice(0, 70),
            left: Math.round(el.getBoundingClientRect().left),
            right: Math.round(el.getBoundingClientRect().right),
          }));
        return {
          viewport: window.innerWidth,
          scrollWidth: doc.scrollWidth,
          mainScrollWidth: main ? main.scrollWidth : null,
          mainScrollLeft: main ? main.scrollLeft : null,
          overflow: doc.scrollWidth > window.innerWidth + 2,
          wide,
          bodyFont: getComputedStyle(document.body).fontFamily,
          heroHeight: Math.round((document.querySelector('.hero')?.getBoundingClientRect().height) || 0),
          cardWidths: [...document.querySelectorAll('.st-key-pc0,.st-key-pc1,.st-key-pc2')]
            .map(el => Math.round(el.getBoundingClientRect().width)),
          chatInputWidth: Math.round((document.querySelector('[data-testid="stChatInput"]')?.getBoundingClientRect().width) || 0),
        };
      }"""
    )


def ask_first(page) -> None:
    buttons = page.locator('[data-testid="stButton"] button')
    # 第一张明信片的问题按钮
    buttons.first.click()
    page.wait_for_selector('[data-testid="stChatMessage"]', timeout=60_000)
    page.wait_for_function(
        """() => {
          const nodes = [...document.querySelectorAll('[data-testid="stChatMessageContent"]')];
          const input = document.querySelector('[data-testid="stChatInput"]');
          const thinking = document.querySelector('.thinking');
          if (!input || thinking || nodes.length < 2) return false;
          return nodes[1].innerText.trim().length > 120;
        }""",
        timeout=180_000,
    )
    page.wait_for_timeout(600)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    results = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=str(CHROME))

        # 口令门
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
        page = ctx.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_selector('input[type="password"]', timeout=60_000)
        page.wait_for_timeout(800)
        shot(page, "gate-desktop.png")
        page.fill('input[type="password"]', PASSWORD)
        page.press('input[type="password"]', "Enter")
        page.wait_for_selector('[data-testid="stChatInput"]', timeout=60_000)
        wait_intro(page)
        page.wait_for_timeout(1200)
        shot(page, "desktop-empty.png")
        results["desktop-empty"] = overflow_report(page, "desktop-empty")

        ask_first(page)
        shot(page, "desktop-answer.png")
        results["desktop-answer"] = overflow_report(page, "desktop-answer")
        ctx.close()

        # 中间宽度
        ctx = browser.new_context(viewport={"width": 820, "height": 1000}, device_scale_factor=1)
        page = ctx.new_page()
        login(page)
        shot(page, "tablet-empty.png")
        results["tablet-empty"] = overflow_report(page, "tablet-empty")
        ctx.close()

        # 手机
        ctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            is_mobile=True,
            has_touch=True,
        )
        page = ctx.new_page()
        login(page)
        shot(page, "mobile-empty.png")
        results["mobile-empty"] = overflow_report(page, "mobile-empty")
        ask_first(page)
        shot(page, "mobile-answer.png")
        results["mobile-answer"] = overflow_report(page, "mobile-answer")
        ctx.close()

        browser.close()

    for key, value in results.items():
        print(key, "=>", value)


if __name__ == "__main__":
    main()
