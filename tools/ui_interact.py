# -*- coding: utf-8 -*-
"""键盘、触屏、重复操作、空输入与 reduced-motion 检查。"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from ui_check import shot, wait_intro

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "screenshots"
CHROME = Path(r"D:\playwright-browsers\chromium-1255\chrome-win64\chrome.exe")
URL = "http://localhost:8501"
PASSWORD = "laojiejie2026"


def login(page) -> None:
    page.goto(URL, wait_until="domcontentloaded", timeout=60_000)
    page.wait_for_selector('input[type="password"]', timeout=60_000)
    page.fill('input[type="password"]', PASSWORD)
    page.press('input[type="password"]', "Enter")
    page.wait_for_selector('[data-testid="stChatInput"]', timeout=60_000)
    wait_intro(page)
    page.wait_for_timeout(1000)


def counts(page) -> dict:
    return page.evaluate(
        """() => ({
          messages: document.querySelectorAll('[data-testid="stChatMessage"]').length,
          users: document.querySelectorAll('[data-role="user"]').length,
          assistants: document.querySelectorAll('[data-role="assistant"]').length,
          welcome: document.querySelectorAll('.welcome').length,
          thinking: document.querySelectorAll('.thinking').length,
          composer: document.querySelectorAll('[data-testid="stChatInput"]').length,
        })"""
    )


def wait_answer(page, expect_messages: int) -> None:
    page.wait_for_function(
        """(n) => {
          const input = document.querySelector('[data-testid="stChatInput"]');
          const thinking = document.querySelector('.thinking');
          const msgs = document.querySelectorAll('[data-testid="stChatMessage"]');
          return input && !thinking && msgs.length >= n;
        }""",
        arg=expect_messages,
        timeout=180_000,
    )
    page.wait_for_timeout(400)


def tab_to_card(page) -> dict:
    page.evaluate("() => document.body.focus()")
    seen = []
    for _ in range(60):
        page.keyboard.press("Tab")
        info = page.evaluate(
            """() => {
              const el = document.activeElement;
              const cs = getComputedStyle(el);
              return {
                tag: el.tagName,
                text: (el.innerText || el.getAttribute('aria-label') || '').trim().slice(0, 32),
                outline: cs.outlineWidth + ' ' + cs.outlineStyle + ' ' + cs.outlineColor,
                shadow: cs.boxShadow.slice(0, 40),
              };
            }"""
        )
        seen.append(info)
        if info["text"].startswith("领导总否定"):
            return {"found": info, "steps": len(seen), "path": [s["text"][:14] for s in seen]}
    return {"found": None, "steps": len(seen), "path": [s["text"][:14] for s in seen]}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    report = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=str(CHROME))

        # ---------------- 桌面：键盘与状态 ----------------
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        page = ctx.new_page()
        login(page)
        report["initial"] = counts(page)

        report["tab"] = tab_to_card(page)
        page.keyboard.press("Enter")
        wait_answer(page, 2)
        report["after_enter_card"] = counts(page)

        # 空输入回车
        page.locator('[data-testid="stChatInputTextArea"]').click()
        page.keyboard.press("Enter")
        page.wait_for_timeout(900)
        report["after_empty_enter"] = counts(page)

        # 输入问题 + 回车
        page.locator('[data-testid="stChatInputTextArea"]').fill("怎么跟领导提加薪？")
        page.keyboard.press("Enter")
        wait_answer(page, 4)
        report["after_typed_enter"] = counts(page)
        shot(page, "desktop-two-turns.png")

        # hover 抬升
        first = page.locator('[data-testid="stButton"] button').first
        before = first.evaluate("(el) => getComputedStyle(el.closest('.st-key-pc0')).transform")
        first.hover()
        page.wait_for_timeout(700)
        after = first.evaluate("(el) => getComputedStyle(el.closest('.st-key-pc0')).transform")
        report["hover_transform"] = {"before": before, "after": after}

        # reduced motion
        page.emulate_media(reduced_motion="reduce")
        page.wait_for_timeout(200)
        report["reduced_motion"] = page.evaluate(
            """() => {
              const card = document.querySelector('.st-key-pc0');
              const btn = document.querySelector('.btn-coral');
              const probe = document.createElement('div');
              probe.className = 'thinking';
              document.body.appendChild(probe);
              const before = getComputedStyle(probe, '::before');
              const out = {
                cardTransition: getComputedStyle(card).transitionDuration,
                btnTransition: getComputedStyle(btn).transitionDuration,
                thinkingAnimation: before.animationName,
                runningAnimations: document.getAnimations().filter(a => a.playState === 'running').length,
              };
              probe.remove();
              return out;
            }"""
        )
        page.emulate_media(reduced_motion="no-preference")

        # 清空对话
        page.locator('[data-testid="stExpander"] summary').first.click()
        page.wait_for_timeout(400)
        page.get_by_role("button", name="🧹 清空对话").click()
        page.wait_for_timeout(1200)
        report["after_clear"] = counts(page)
        ctx.close()

        # ---------------- 手机：触屏 ----------------
        ctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            is_mobile=True,
            has_touch=True,
        )
        page = ctx.new_page()
        login(page)
        page.screenshot(path=str(OUT / "mobile-hero.png"), full_page=False)
        card = page.locator('[data-testid="stButton"] button').first
        card.tap()
        wait_answer(page, 2)
        report["mobile_tap"] = counts(page)
        report["mobile_tapped_text"] = page.evaluate(
            """() => document.querySelector('[data-role="user"]')?.closest('[data-testid="stChatMessage"]')?.innerText.slice(0, 40)"""
        )
        ctx.close()

        browser.close()

    for key, value in report.items():
        print(key, "=>", value)


if __name__ == "__main__":
    main()
