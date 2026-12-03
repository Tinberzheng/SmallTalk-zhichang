# -*- coding: utf-8 -*-
"""纸飞机开场动画验收：只播一次、覆盖全屏、结束后隐藏、rerun 不重播。"""

from __future__ import annotations

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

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
    page.wait_for_selector(".intro-veil", timeout=30_000)


def freeze_at(page, seconds: float) -> None:
    """把开场动画定格在指定秒数，便于截图取证。"""
    page.evaluate(
        """(t) => {
          document.getAnimations().forEach(a => {
            a.pause();
            try { a.currentTime = t * 1000; } catch (e) {}
          });
        }""",
        seconds,
    )


def resume(page) -> None:
    page.evaluate("() => document.getAnimations().forEach(a => a.play())")


def veil_state(page) -> dict:
    return page.evaluate(
        """() => {
          const veil = document.querySelector('.intro-veil');
          if (!veil) return {present: false};
          const cs = getComputedStyle(veil);
          const r = veil.getBoundingClientRect();
          const plane = document.querySelector('.intro-plane');
          const pcs = plane ? getComputedStyle(plane) : null;
          return {
            present: true,
            position: cs.position,
            zIndex: cs.zIndex,
            opacity: cs.opacity,
            visibility: cs.visibility,
            rect: {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.width), h: Math.round(r.height)},
            viewport: {w: window.innerWidth, h: window.innerHeight},
            clouds: document.querySelectorAll('.intro-cloud').length,
            plane: pcs ? {animation: pcs.animationName, running: pcs.animationPlayState} : null,
            veilAnimation: cs.animationName,
            animations: document.getAnimations().map(a => a.animationName).filter(Boolean),
          };
        }"""
    )


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, executable_path=str(CHROME))

        # ---------------- 桌面：播放、结束、rerun 不重播 ----------------
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        page = ctx.new_page()
        login(page)
        page.wait_for_timeout(400)
        freeze_at(page, 1.05)
        print("desktop playing =>", veil_state(page))
        page.screenshot(path=str(OUT / "intro-desktop.png"))
        resume(page)

        page.wait_for_timeout(3600)
        print("desktop finished =>", veil_state(page))

        # 点一张示例卡，触发 rerun
        page.locator('[data-testid="stButton"] button').first.click()
        page.wait_for_function(
            """() => {
              const input = document.querySelector('[data-testid="stChatInput"]');
              const thinking = document.querySelector('.thinking');
              const msgs = document.querySelectorAll('[data-testid="stChatMessage"]');
              return input && !thinking && msgs.length >= 2;
            }""",
            timeout=180_000,
        )
        page.wait_for_timeout(600)
        print("desktop after rerun =>", veil_state(page))
        print("desktop rerun messages =>", page.evaluate(
            "() => document.querySelectorAll('[data-testid=\"stChatMessage\"]').length"
        ))
        print("desktop overflow =>", page.evaluate(
            "() => document.documentElement.scrollWidth > window.innerWidth + 2"
        ))
        ctx.close()

        # ---------------- 手机：覆盖全屏 ----------------
        ctx = browser.new_context(
            viewport={"width": 390, "height": 844},
            device_scale_factor=2,
            is_mobile=True,
            has_touch=True,
        )
        page = ctx.new_page()
        login(page)
        page.wait_for_timeout(400)
        freeze_at(page, 1.05)
        print("mobile playing =>", veil_state(page))
        page.screenshot(path=str(OUT / "intro-mobile.png"))
        resume(page)
        page.wait_for_timeout(3600)
        print("mobile finished =>", veil_state(page))
        ctx.close()

        # ---------------- reduced motion：不播 ----------------
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000})
        page = ctx.new_page()
        page.emulate_media(reduced_motion="reduce")
        page.goto(URL, wait_until="domcontentloaded", timeout=60_000)
        page.wait_for_selector('input[type="password"]', timeout=60_000)
        page.fill('input[type="password"]', PASSWORD)
        page.press('input[type="password"]', "Enter")
        page.wait_for_selector('[data-testid="stChatInput"]', timeout=60_000)
        page.wait_for_timeout(800)
        print("reduced motion =>", page.evaluate(
            """() => {
              const veil = document.querySelector('.intro-veil');
              return {
                present: !!veil,
                display: veil ? getComputedStyle(veil).display : null,
                hero: !!document.querySelector('.hero'),
                running: document.getAnimations().filter(a => a.playState === 'running').length,
              };
            }"""
        ))
        ctx.close()

        browser.close()


if __name__ == "__main__":
    main()
